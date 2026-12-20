"""Run one serial first-answer study in a private directory. See cases/README.md."""
import argparse
from decimal import Decimal
import json
from pathlib import Path
import subprocess
import time

from study import (ROOT, MODEL, EFFORT, append, database_hash, digest, fingerprint, initial_snapshot, isolated,
                   peak_cost, public_input, questions, read, rows, seed, usage_counts, write)
from polymer_mechanism_agent import calculations, connection, evidence, jobs, provider, session
from polymer_mechanism_agent.store import lock

# 1 Mi input and 384 Ki output at full peak prices, rounded up.
RESERVE = Decimal('5.25')
ENDPOINT = 'https://api.deepseek.com'


class Halt(Exception):
    pass


def settings():
    cfg, key = connection.api_settings()
    actual = (cfg.get('model'),cfg.get('reasoning_effort'),cfg.get('api_format'),cfg.get('base_url'))
    if actual != (MODEL,EFFORT,'chat',ENDPOINT) or connection.extra_body(cfg) != {'thinking':{'type':'enabled'}}:
        raise Halt('Expected Flash low on the official chat endpoint')
    return cfg, key


def balance():
    """Read only. Retry balance reads, never a paid request."""
    import httpx
    _, key = settings()
    with httpx.Client(timeout=12,follow_redirects=False) as client:
        for attempt in range(4):
            if attempt:
                time.sleep(2**attempt)
            try:
                res = client.get(ENDPOINT+'/user/balance',headers={'Authorization':'Bearer '+key})
                if res.status_code == 200:
                    amount = Decimal(next(row['total_balance'] for row in res.json()['balance_infos']
                                          if row['currency']=='CNY'))
                    if amount.is_finite():
                        return amount
            except (httpx.HTTPError,ValueError,StopIteration,KeyError):
                continue
    raise Halt('Balance could not be verified')


def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT,encoding='utf8').strip()


def freeze(work, live, cap):
    if work.is_relative_to(ROOT):
        raise Halt('Keep private study data outside the repository')
    work.mkdir(exist_ok=True,parents=True)
    if live and (git('status','--porcelain') or not calculations.available()):
        raise Halt('Use a clean frozen checkout and a working DFT environment')
    version = git('rev-parse','HEAD') if live else 'offline'
    with isolated(work):
        config = dict(commit=version, live=live, limit=str(cap), snapshot=initial_snapshot(),
                      language='en', max_calls=provider.DEFAULT_MAX_CALLS)
    path = work/'batch.json'
    if path.exists():
        existing = read(path)
        if any(existing[k]!=v for k,v in config.items()):
            raise Halt('Study version, snapshot or budget changed')
        return existing
    if any(f.name!='.agent.lock' for f in work.iterdir()):
        raise Halt('Use a new private directory')
    first = balance() if live else cap
    config.update(started=time.time(), initial=str(first))
    write(path, config)
    return config


class Budget:
    def __init__(self, work, config):
        self.live = config['live']
        self.cap = Decimal(config['limit'])
        self.first = Decimal(config['initial'])
        self.log = work/'ledger.jsonl'
        events = rows(self.log)
        self.peak = sum((peak_cost(e['tokens']) for e in events if e['event']=='response'),Decimal(0))
        self.spent = sum((Decimal(e['drop']) for e in events if e['event']=='balance'),Decimal(0))
        self.balance = Decimal(next((e['amount'] for e in reversed(events) if e['event']=='balance'),str(self.first)))
        self.calls = sum(e['event']=='response' for e in events)
        self.last = Decimal(next((e['peak'] for e in reversed(events) if e['event']=='balance'),'0'))

    def check(self, n):
        current = balance() if self.live else self.first-self.peak
        drop = max(Decimal(0),self.balance-current)
        self.spent += drop
        self.balance = current
        self.last = self.peak
        append(self.log,'balance',case=n,amount=str(current),drop=str(drop),peak=str(self.peak))

    def allow(self):
        pending = self.peak - self.last
        # Deposits do not increase the approved cap. Other debits are counted conservatively.
        remaining = min(self.cap-max(self.peak,self.spent+pending),self.balance-pending)
        if remaining < RESERVE:
            raise Halt('Budget or available credit too small for another worst-case request')

    def account(self, n, call, data):
        self.peak += peak_cost(data['tokens'])
        self.calls += 1
        append(self.log,'response',case=n,call=call,**data)


def rehearsal(messages):
    """One synthetic exchange in each fresh database. No assessment information."""
    previous = [m for m in messages if m['role']=='assistant']
    if not previous:
        args = dict(action='gap',template='Offline rehearsal',question='Can this be read only in this study?')
        call = dict(id='rehearse',type='function',function=dict(name='evidence',arguments=json.dumps(args)))
        msg = dict(role='assistant',content='',tool_calls=[call])
    else:
        msg = dict(role='assistant',content='Offline rehearsal.')
    return msg,dict(response_model=MODEL,reasoning_effort=EFFORT,
                    usage=dict(total_tokens=12,prompt_tokens=10,prompt_cache_hit_tokens=0,completion_tokens=2))


class Exchange:
    """Persist each answer before handing it to the engine. A recorded reply is never repurchased."""
    def __init__(self, folder, budget, config, question):
        self.folder, self.budget, self.question = folder,budget,question
        self.config = config
        self.path = folder/'session/session.json'
        self.spool = folder/'last-reply.json'
        self.halt = None
        self.n = folder.name
        self.history = [e for e in rows(budget.log) if e['case']==self.n and e['event'] in ('send','response')]
        self.count = sum(e['event']=='response' for e in self.history)
        pending = read(self.spool) if self.spool.is_file() else {}
        if self.history and self.history[-1]['event']=='send':
            if pending.get('call') != self.count+1 or pending['receipt']['input_hash'] != self.history[-1]['input_hash']:
                raise Halt('An issued request has no saved reply. Check the private ledger before proceeding.')
            self.count += 1
            self.budget.account(self.n,self.count,pending['receipt'])
        state = read(self.path) if self.path.exists() else {}
        delivered = sum(m['role']=='assistant' for m in state.get('messages', []))
        self.recover = None
        if delivered != self.count:
            if self.count != delivered+1 or pending.get('call')!=self.count:
                raise Halt('Mismatch between journal and request ledger')
            self.recover = pending

    def __call__(self, messages, tools):
        try:
            return self.invoke(messages,tools)
        except Exception as exc:
            self.halt = exc if isinstance(exc,Halt) else Halt(f'Provider or journal error ({type(exc).__name__})')
            raise provider.ModelStopped('Study suspended') from None

    def invoke(self, messages, tools):
        stamp = public_input(messages, tools, self.question)
        if self.recover:
            saved,self.recover = self.recover,None
            if stamp != saved['receipt']['input_hash']:
                raise Halt('Outstanding reply belongs to a different request')
            return saved['message'],saved['metadata']
        if (self.folder.parent/'pause').exists():
            raise Halt('Pause requested')
        if self.count>=self.config['max_calls']:
            raise Halt('The study request limit was reached')
        if self.count and self.count%8==0:
            self.budget.check(self.n)
        self.budget.allow()
        call = self.count + 1
        if self.budget.live:
            from openai import OpenAI
            cfg,secret = settings()
            client = OpenAI(api_key=secret,base_url=ENDPOINT,**provider.model_client_kwargs())
        append(self.budget.log,'send',case=self.n,call=call,input_hash=stamp)
        if self.budget.live:
            with client:
                message,meta=provider.invoke(client,{**cfg,'_defer_public_reply':True},messages,tools)
        else:
            message,meta=rehearsal(messages)
        # Save an unexpected but billable response for reconciliation before pausing.
        if meta.get('response_model')!=MODEL or meta.get('reasoning_effort')!=EFFORT:
            write(self.folder/'unreconciled.json',dict(call=call,input_hash=stamp,message=message,metadata=meta))
            raise Halt('Provider model or effort changed')
        try:
            tokens=usage_counts(meta['usage'])
        except (KeyError,TypeError,ValueError):
            write(self.folder/'unreconciled.json',dict(call=call,input_hash=stamp,message=message,metadata=meta))
            raise Halt('Response missing usage data') from None
        receipt = dict(input_hash=stamp,tokens=tokens,
                       tools=[c['function']['name'] for c in message.get('tool_calls',[])])
        write(self.spool,dict(call=call,receipt=receipt,message=message,metadata=meta))
        self.budget.account(self.n,call,receipt)
        self.count=call
        return message,meta

def active_jobs(folder):
    with isolated(folder), evidence.inbox() as db:
        evidence.recover_interrupted(db)
        return [tuple(r) for r in db.execute("SELECT id,state FROM evidence WHERE state IN ('queued','running')")]


def case(work, n, question, config, budget):
    folder = work/n
    end = folder/'done.json'
    target = folder/'session'
    path = target/'session.json'
    if end.exists():
        done=read(end)
        if done['session_hash']!=digest(read(path)) or done['question_hash']!=digest(question):
            raise Halt('Completed case changed')
        return
    if config['live'] and fingerprint()!=config['snapshot']['files']:
        raise Halt('Runtime changed during study')
    if (work/'pause').exists():
        raise Halt('Pause requested')
    with isolated(folder):
        if not folder.is_dir():
            folder.mkdir()
            if seed()!=config['snapshot']['evidence']:
                raise Halt('Initial evidence mismatch')
            write(folder/'start.json',dict(question_hash=digest(question),started=time.time()))
        if not (folder/'evidence.sqlite3').is_file() or not (folder/'start.json').exists():
            raise Halt('Incomplete private case folder')
        start = read(folder/'start.json')
        if start['question_hash']!=digest(question):
            raise Halt('Input changed')
        if not path.exists():
            with evidence.inbox() as db:
                if database_hash(db)!=config['snapshot']['evidence']:
                    raise Halt('Unexpected records before first request')
        if not budget.calls or path.exists():
            budget.check(n)
        print(n,'starting',budget.balance,'CNY',flush=True)
        transport = Exchange(folder,budget,config,question)
        prior = read(path) if path.exists() else {}
        state = prior
        if prior.get('status') not in ('reported','not_achievable','needs_attention'):
            left = config['max_calls']-transport.count+int(bool(transport.recover))
            if left <= 0:
                raise Halt('Unresolved final request')
            def observe(event):
                if event['kind'] in ('calculation_wait','calculation_result','tool_end','tool_error'):
                    append(budget.log,event['kind'],case=n,call=transport.count,
                           **{k:event[k] for k in ('call_id','tool','job','state') if k in event})
            token = provider.progress_sink.set(observe)
            try:
                session.ask('' if prior else question,target,language='en',origin='research',custom_rules=[],
                            exchange=transport,local_sources=True,max_calls=left)
            finally:
                provider.progress_sink.reset(token)
            if transport.halt:
                raise transport.halt
            state=read(path)
        if state.get('status') not in ('reported','not_achievable','needs_attention'):
            raise Halt('Unexpected nonterminal state')
        if (digest(state['expert_notes'])!=config['snapshot']['notes'] or
                digest(state['evidence'])!=config['snapshot']['cards'] or
                state['rule_library_hash']!=config['snapshot']['rules'] or state['custom_rules']):
            raise Halt('Session snapshot drift')
        if transport.count!=sum(m['role']=='assistant' for m in state['messages']):
            raise Halt('Lost response in journal')
        completed = time.time()
        budget.check(n)
        done = dict(**start,finished=completed,status=state['status'],session_hash=digest(state),
                    requests=transport.count)
        write(end,done)
        append(budget.log,'done',case=n,status=state['status'],calls=transport.count)
        steps=sum(op['kind']=='step' for op in state.get('exploration_log',[]))
        print(n,state['status'],steps,'steps',transport.count,'requests',budget.balance,'CNY',
              'drop',budget.spent,'peak',round(budget.peak,4),flush=True)


def drain(work):
    """Only jobs actually requested during the study. Never resume a model after a late result."""
    for n in questions():
        folder = work/n
        for key, state in active_jobs(folder):
            if state == 'queued':
                with isolated(folder):
                    child=jobs.launch(key)
                    if not child or child.wait() not in (0,1):
                        raise Halt('Queued work could not be dispatched')
            while any(i==key and st=='running' for i,st in active_jobs(folder)):
                time.sleep(5)
            if any(i==key for i,_ in active_jobs(folder)):
                raise Halt('Unfinished computation')


def run(work, live, cap):
    work = work.resolve()
    if work.is_relative_to(ROOT) or not cap.is_finite() or cap<=0:
        raise Halt('Specify a positive budget and a private work directory outside the repository')
    work.mkdir(exist_ok=True,parents=True)
    with lock(work):
        config=freeze(work,live,cap)
        budget=Budget(work,config)
        for n,question in questions().items():
            case(work,n,question,config,budget)
        drain(work)
        if not (work/'complete.json').exists():
            budget.check('all')
            write(work/'complete.json',dict(finished=time.time(),requests=budget.calls,
                                           balance_drop=str(budget.spent),peak_bound=str(budget.peak)))
        print('Finished',len(questions()),'cases',budget.calls,'requests',flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=['rehearse','run','balance'])
    parser.add_argument('work',type=Path,nargs='?')
    parser.add_argument('--budget',type=Decimal,help='Aggregate CNY ceiling. Required for paid requests.')
    args=parser.parse_args()
    if args.mode=='balance':
        print('CNY',balance())
        return
    if not args.work or args.mode=='run' and args.budget is None:
        parser.error('Supply a new or resumable work directory, and --budget for run')
    run(args.work,args.mode=='run',args.budget if args.budget is not None else Decimal(10))


if __name__=='__main__':
    try:
        main()
    except Halt as exc:
        raise SystemExit('Paused: '+str(exc)) from None
