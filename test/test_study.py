"""Exercise the benchmark and public export without a provider, account, or solver."""
from collections import Counter
from decimal import Decimal
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import time
from unittest import TestCase
from unittest.mock import patch, Mock

from test_session import CHECK, CONFIRM, DECIDE, START, snapshot, quoted_target
from validate_dft import PROBES
from study import initial_snapshot, isolated, read, rows, write
from polymer_mechanism_agent import evidence, jobs
from benchmark import Budget, case, Exchange, Halt, rehearsal, RESERVE
from archive import export_case
from cases.assess import evidence_use
from case_report import report, chemical_prose
from verify_archive import replay


class Study(TestCase):
    def test_source_version_matches_citation_and_workbench(self):
        from study import ROOT, __version__
        front = ROOT/'workbench/frontend'
        self.assertIn('version: '+__version__, (ROOT/'CITATION.cff').read_text(encoding='utf8').splitlines())
        self.assertEqual(read(front/'package.json')['version'], __version__)
        lock = read(front/'package-lock.json')
        self.assertEqual(lock['version'], __version__)
        self.assertEqual(lock['packages']['']['version'], __version__)

    def setUp(self):
        root=TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.work=Path(root.name)
        self.q='Consider an ether. Show a bond cleavage.'
        self.n='01'
        self.folder=self.work/self.n
        with isolated(self.work):
            self.config=dict(live=False,limit='10',initial='12',max_calls=64,language='en',
                             snapshot=initial_snapshot())
        self.budget=Budget(self.work,self.config)

    def run_case(self, actions):
        seq=iter(enumerate(actions))
        def response(messages):
            msg,meta=rehearsal(messages)
            item=next(seq,None)
            msg=dict(role='assistant',content='My first answer.',reasoning_content='Private placeholder')
            if item:
                number,(name,arguments)=item
                if callable(arguments):
                    arguments=arguments(messages)
                if name=='define_structure':
                    arguments=dict(arguments,endpoint=quoted_target(arguments['endpoint'],self.q))
                if name=='commit_step':
                    arguments=dict(arguments,check_id=snapshot(messages)['check_id'])
                if name=='confirm_path':
                    arguments=dict(arguments,path_id=snapshot(messages)['path']['path_id'])
                call=dict(id=f'item{number}',type='function',
                          function=dict(name=name,arguments=json.dumps(arguments)))
                msg.update(content='',tool_calls=[call])
            return msg,meta
        with patch('benchmark.rehearsal',side_effect=response):
            case(self.work,self.n,self.q,self.config,self.budget)

    def publish(self, batch=None):
        dest=(batch or self.work/'public')/self.n
        record=export_case(self.folder,dest,self.q,rows(self.budget.log))
        text=(dest/'record.json').read_text(encoding='utf8')
        self.assertNotIn('Private placeholder',text)
        self.assertNotIn(str(self.work),text)
        self.exposure = Counter()
        self.replayed = replay(dest,read(dest/'record.json'),self.q,self.config,exposure=self.exposure)
        return record

    def test_publication_cannot_override_the_agent_or_the_input_set(self):
        from archive import publication_sources
        config = dict(self.config, commit='offline')
        original = config['snapshot']['files']
        renderer = 'workbench/polymer_pathway_ui/transition_state.py'
        first = publication_sources(config)
        original[renderer] = '0' * 64
        second = publication_sources(config)
        self.assertEqual(first['files'], second['files'])
        self.assertNotEqual(first['execution_sha256'], second['execution_sha256'])
        for key in ('scripts/benchmark.py', 'cases/questions.jsonl', 'mechanism/pagent_engine/photophysics.py'):
            with self.subTest(key=key), patch.dict(original, {key: '0' * 64}), self.assertRaises(ValueError):
                publication_sources(config)

    def hydrogen_figure(self, molecule, rule, roles):
        from polymer_pathway_ui import transition_state as ts
        self.q = 'Show the bond changes.'
        setup = START[0], dict(START[1], mapped_smiles=molecule, repeat_units=None)
        check = 'check_steps', dict(rule_id='primitive.'+rule, atom_roles=roles)
        self.run_case([setup, check, DECIDE, CONFIRM])
        record = self.publish()
        view = report(record, self.q, False, self.replayed)['path.svg']
        self.assertIn('data-ts="1"', view)
        self.assertNotRegex(view.lower(), r'\b(?:nan|inf)\b')
        with patch.object(ts, 'accepted_step_scheme', return_value=None), self.assertRaises(ValueError):
            report(record, self.q, False, self.replayed)
        step = record['path']['steps'][0]
        receipt = self.replayed['journal'][step['call']]['result']
        graph, _, _ = ts.build_step(dict(roles=roles, before=receipt['before'], after=receipt['after']))
        return {tuple(sorted(edge)): pair for edge, pair in graph.bonds.items() if pair[0] != pair[1]}

    def test_monatomic_acceptor_in_a_three_centre_relay(self):
        changes = self.hydrogen_figure('[H].C', 'radical_3center_relay', dict(a=1, b='H@2', c=2))
        self.assertEqual(changes, {('a2', 'a3'): (1, 0), ('a1', 'a3'): (0, 1)})

    def test_both_transferred_hydrogens_keep_their_origins(self):
        roles = dict(v1=1, v2=2, v3='H@2', v4='H@1')
        changes = self.hydrogen_figure('CC', 'cyclic_4center', roles)
        self.assertEqual(changes, {('a1', 'a2'): (1, 2), ('a1', 'a3'): (1, 0),
                                   ('a2', 'a4'): (1, 0), ('a3', 'a4'): (0, 1)})

    def test_electronic_and_chemical_events_share_one_replayable_figure(self):
        from xml.etree import ElementTree as svg
        self.q = 'Show fragmentation of an irradiated ketone.'
        setup = START[0], dict(START[1], mapped_smiles='CC(=O)C', repeat_units=None)
        photon = 'check_steps', dict(rule_id='photo.absorb', transition='n_pi', atom_roles=dict(a=2, b=3))
        relay = 'check_steps', dict(rule_id='primitive.radical_3center_relay', atom_roles=dict(a=3, b=2, c=4))
        self.run_case([setup, photon, DECIDE, relay, DECIDE, CONFIRM])
        record = self.publish()
        self.assertTrue(record['path']['confirmed'])
        figure = report(record, self.q, False, self.replayed)['path.svg']
        self.assertIn('hν', figure)
        self.assertEqual([n.attrib['data-ts'] for n in svg.fromstring(figure).iterfind('.//*[@data-ts]')], ['2'])

        electronic = svg.fromstring(figure).find('.//*[@data-unpaired]')
        self.assertEqual(json.loads(electronic.get('data-unpaired')), {'before': [], 'after': [2, 3]})
        self.assertEqual(len(electronic.findall('.//*[@class="radical-dot"]')), 2)

    def test_numbered_species_preserve_the_recorded_electrons(self):
        from polymer_pathway_ui.species_svg import species_svg, unpaired_sites
        occupied = dict(molecules=[dict(atoms=[dict(number=17, unpaired_electrons=2)])])
        empty = dict(molecules=[dict(atoms=[dict(number=17, unpaired_electrons=0)])])
        for pool, dots in [(empty, 0), (occupied, 2), (empty, 0)]:
            rendered = species_svg('[O:17]', unpaired=unpaired_sites(pool))
            self.assertEqual(rendered.count('class="radical-dot"'), dots)
        self.assertEqual(species_svg('[O:17]').count('class="radical-dot"'), 2)
        self.assertEqual(species_svg('[O:31]', unpaired=(17, 17, 31)).count('class="radical-dot"'), 1)

    def test_bracket_atom_branches_remain_visible_in_markdown(self):
        text = 'A [CX3](=O)[N] and **[Si]([F])[Cl]** or `[N](C)` [source](https://example.org)'
        self.assertEqual(chemical_prose(text), text.replace('](', r']\(', 2))

    def test_reader_formats_math_without_rewriting_chemistry_or_code(self):
        text = r'\(n\to\pi^*\) and `\(x\)`' + '\n' + r'\[\ce{A -> B}\]'
        self.assertEqual(chemical_prose(text), r'$`n\to\pi^*`$ and `\(x\)`' + '\n' + r'$$\ce{A -> B}$$')

    def test_first_answer_and_replay(self):
        self.run_case([START, CHECK, ('withdraw_steps',dict(k=1)), CHECK, DECIDE, CONFIRM])
        record=self.publish()
        self.assertEqual(record['path']['operations']['withdrawals'],1)
        self.assertEqual(len(record['path']['steps']),1)
        self.assertTrue(record['path']['confirmed'])
        self.assertEqual(record['answer'],'My first answer.')
        self.assertEqual(self.exposure['compute_turns'], len(record['turns']))
        self.assertEqual(self.exposure['comparison_turns'], len(record['turns']) - 1)
        self.assertEqual(self.exposure['primitive_turns'], len(record['turns']) - 1)
        self.assertFalse(evidence_use(record)['queries'])
        self.assertTrue(report(record,self.q,False)['path.svg'].startswith('<svg'))
        self.run_case([])
        self.assertEqual(self.budget.calls,7)

    def test_local_observations_and_preview_replay_without_launch(self):
        self.q='Form a geminal diol at the aldehyde chain end.'
        motif=dict(atoms=['[CH]', 'C', '[OH]', '[OH]'], bonds=['1-2', '1-3', '1-4'])
        first=('define_structure',dict(START[1],name='Aldehyde and water',mapped_smiles='*CCC=O.O',endpoint=dict(chain=[motif])))
        step=('check_steps',dict(rule_id='primitive.cyclic_4center',
                                atom_roles=dict(v1=5,v2=3,v3=4,v4='H@5')))

        def submit(messages):
            last=json.loads(next(m['content'] for m in reversed(messages) if m['role']=='tool'))
            return dict(action='compute',id=last['result']['id'],question='Retain the carbonyl and water.')

        with patch.object(jobs,'launch',return_value=None) as launch:
            self.run_case([('inspect',dict(what='motif',pattern=motif)),first,step,DECIDE,
                           ('inspect',dict(what='geometry',pair=[2,4],step=1,keep=[2,3,4])),
                           ('evidence',dict(action='preview',step=1,keep=[3,4,5])),
                           ('evidence',submit),CONFIRM])
        launch.assert_called_once()
        record=self.publish()
        self.assertTrue(record['verification']['endpoint_verified'])
        self.assertEqual(evidence_use(record)['queries'],{'preview':1,'compute':1})
        calls=[c['receipt'] for turn in record['turns'] for c in turn['calls']]
        self.assertIn('distance_A',calls[4]['result'])
        self.assertNotIn('pool',calls[4]['result'])
        self.assertNotIn('state',calls[5]['result'])
        self.assertEqual(calls[6]['result']['state'],'queued')

    def test_pending_preview_submission_and_commit_replay(self):
        self.q='Form a geminal diol at the aldehyde chain end.'
        first=('define_structure',dict(START[1],name='Aldehyde and water',mapped_smiles='*CCC=O.O',
                                       endpoint=dict(chain=['[CH]([OH])[OH]'])))
        step=('check_steps',dict(rule_id='primitive.cyclic_4center',
                                atom_roles=dict(v1=5,v2=3,v3=4,v4='H@5')))

        def submit(messages):
            last=json.loads(next(m['content'] for m in reversed(messages) if m['role']=='tool'))
            self.assertEqual(last['result']['prototype']['check_id'],snapshot(messages)['check_id'])
            return dict(action='compute',id=last['result']['id'],question='Accessibility of concerted addition?')

        with patch.object(jobs,'launch',return_value=None) as launch:
            self.run_case([first,step,('evidence',dict(action='preview')),('evidence',submit),DECIDE,CONFIRM])
        launch.assert_called_once()
        record=self.publish()
        self.assertEqual(evidence_use(record)['queries'],{'preview':1,'compute':1})
        self.assertTrue(record['verification']['endpoint_verified'])
        self.assertEqual(len(record['path']['steps']),1)

    def test_late_failure(self):
        with patch.object(jobs,'launch',return_value=Mock()):
            self.run_case([('evidence',dict(action='compute',question='Channel?',wait=False,**PROBES['doublet']))])
        with isolated(self.folder), evidence.inbox() as db:
            key=db.execute("SELECT id FROM evidence WHERE state='queued'").fetchone()[0]
            detail=json.dumps({'error':'candidate not connected'})
            now=time.time()+1
            db.execute('INSERT INTO attempts VALUES (?,?,?,?,?,?,NULL)',(key,1,now,now+1,'failed',detail))
            db.execute("UPDATE evidence SET state='failed',result=? WHERE id=?",(detail,key))
        record=self.publish()
        self.assertTrue(record['dft'][0]['late'])
        self.assertEqual(record['dft'][0]['state'],'failed')
        self.assertNotIn('records',record['turns'][0]['calls'][0]['receipt']['result'])

    def test_attempt_wait_receipt_and_late_result_are_distinct(self):
        def turn(action, result, **extra):
            return dict(calls=[dict(name='evidence', arguments=json.dumps(dict(action=action)),
                                    receipt=dict(result=dict(status='returned', **result)), **extra)])
        wait = turn('compute', dict(id='first',records=[dict(id='first',state='computed')]),wait_s=15.)
        start = turn('compute', dict(id='second',state='queued'))
        cache = turn('read', dict(records=[dict(id='prior',state='computed')]))
        one = dict(job='first', state='computed', started_s=1, finished_s=16, late=False)
        two = dict(job='second', state='failed', started_s=26, finished_s=33, late=True)
        stats = evidence_use(dict(turns=[wait,start,cache,dict(calls=[])],dft=[one,two]))
        self.assertEqual(stats['requested_ids'], ['first','second'])
        self.assertEqual(stats['returned_new'], ['first'])
        self.assertEqual(stats['returned_baseline'], ['prior'])
        self.assertEqual((stats['late'],stats['failed'],stats['computed']), (1,1,1))
        self.assertEqual((stats['wait_s'],stats['compute_s']),(15.,22.))
        # No following model call consumed the final receipt.
        self.assertFalse(evidence_use(dict(turns=[wait],dft=[one]))['returned_new'])

    def test_reader_separates_measurements_from_original_answer(self):
        from archive import sha
        from polymer_pathway_ui import research_library as ui
        from study import digest

        self.run_case([START, CHECK, DECIDE, CONFIRM])
        batch = self.work/'deepseek-flash-low'/'first-pass'
        record = self.publish(batch)
        name = 'record.json'
        checks = {self.n: {name: sha(batch/self.n/name)}}
        manifest = dict(schema=record['schema'], live=True, commit='exec', files=checks,
                        snapshot=dict(version='earlier', questions=digest({self.n:self.q})))
        inputs = self.work/'questions.jsonl'
        inputs.write_text(json.dumps(dict(id=self.n, question=self.q))+'\n', encoding='utf8')
        with patch.object(ui, 'STUDIES', batch):
            write(batch/'manifest.json', dict(manifest, schema='unsupported'))
            with self.assertRaises(ui.HTTPException):
                ui.study_index()
            write(batch/'manifest.json', manifest)
            self.assertEqual(ui.study_index()['version'], 'earlier')
            self.assertIsNone(ui.published(self.n)['metrics'])
            metrics = batch.parent/'metrics.csv'
            metrics.write_text('id,title,record_sha256\n'
                              f"01,Afterwards,{checks[self.n][name]}\n", encoding='utf8')
            self.assertEqual(ui.study_index()['items'][0]['metrics']['title'], 'Afterwards')
            self.assertEqual(ui.published(self.n)['record'], read(batch/self.n/name))
            self.assertNotIn('Afterwards', json.dumps(record))
            with self.assertRaises(ui.HTTPException):
                ui.published('../01')
            metrics.write_text('id,record_sha256\n01,stale\n', encoding='utf8')
            with self.assertRaises(ui.HTTPException):
                ui.study_index()
            metrics.unlink()
            inputs.write_text(json.dumps(dict(id=self.n, question='Different')), encoding='utf8')
            with self.assertRaises(ui.HTTPException):
                ui.study_index()

    def test_no_implicit_confirmation(self):
        self.run_case([START])
        record=self.publish()
        self.assertEqual(record['status'],'needs_attention')
        self.assertIsNone(record['answer'])
        self.assertEqual(record['unconfirmed_text'],'My first answer.')

    def test_recover_without_duplicate_payment(self):
        self.folder.mkdir()
        req=[dict(role='user',content=self.q)]
        transport=Exchange(self.folder,self.budget,self.config,self.q)
        with patch.object(self.budget,'account',side_effect=OSError()):
            with self.assertRaises(OSError):
                transport.invoke(req,[])
        again=Exchange(self.folder,self.budget,self.config,self.q)
        self.assertEqual(self.budget.calls,1)
        again.invoke(req,[])
        self.assertEqual([e['event'] for e in rows(self.budget.log)],['send','response'])
        # Missing private spool after a send must not silently reissue the request.
        write(self.folder/'last-reply.json',{})
        with self.assertRaises(Halt):
            Exchange(self.folder,self.budget,self.config,self.q)

    def test_budget(self):
        self.budget.cap=RESERVE
        self.budget.allow()
        self.budget.account('01',1,dict(tokens=dict(input=500,output=60,cached=200)))
        with self.assertRaises(Halt):
            self.budget.allow()
        self.budget.cap=Decimal('50')
        self.budget.balance=RESERVE
        with self.assertRaises(Halt):
            self.budget.allow()
        restored=Budget(self.work,self.config)
        self.assertEqual(restored.peak,self.budget.peak)
        self.assertEqual(restored.last,0)
