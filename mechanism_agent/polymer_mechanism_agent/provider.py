"""DeepSeek chat/responses transport with provider-native tool history preservation."""

class ModelStopped(Exception):pass

from contextvars import ContextVar
progress_sink=ContextVar('agent_progress_sink',default=None)
stop_check=ContextVar('agent_stop_check',default=None)

DEFAULT_MAX_CALLS=64

def model_client_kwargs():
 """One request per invocation, with a finite idle timeout."""
 from openai import Timeout
 return {'timeout':Timeout(None,connect=5.0,read=180.0),'max_retries':0}

def emit(kind,**data):
 sink=progress_sink.get()
 if sink:sink({'kind':kind,**data})

def interruptible_call(factory,close=None):
 """Wait for an API response without tying stop handling to its first byte."""
 check=stop_check.get()
 if check is None:return factory()
 import queue,threading
 box=queue.Queue()
 def request():
  try:box.put((True,factory()))
  except BaseException as exc:box.put((False,exc))
 threading.Thread(target=request,daemon=True).start()
 while True:
  if check():
   if close:threading.Thread(target=close,daemon=True).start()
   raise ModelStopped('Stopped by user')
  try:ok,result=box.get(timeout=.1)
  except queue.Empty:continue
  if ok:return result
  raise result


def interruptible_stream(factory):
 check=stop_check.get()
 if check is None:
  stream=factory()
  try:yield from stream
  finally:stream.close()
  return
 import queue,threading
 box=queue.Queue(maxsize=32);cancelled=threading.Event();holder={}
 def put(item):
  while not cancelled.is_set():
   try:box.put(item,timeout=.1);return
   except queue.Full:continue
 def reader():
  stream=None
  try:
   stream=factory();holder['stream']=stream
   for item in stream:
    if cancelled.is_set():break
    put(('chunk',item))
   put(('end',None))
  except BaseException as exc:put(('error',exc))
  finally:
   if stream:stream.close()
 threading.Thread(target=reader,daemon=True).start()
 try:
  while True:
   if check():raise ModelStopped('Stopped by user')
   try:kind,value=box.get(timeout=.1)
   except queue.Empty:continue
   if kind=='end':return
   if kind=='error':raise value
   yield value
 finally:
  cancelled.set()
  if holder.get('stream'):threading.Thread(target=holder['stream'].close,daemon=True).start()


def log_chatgpt_call(c,items,error=None):
 """Log input size and outcome without content or credentials."""
 import json,time
 from .chatgpt_auth import folder
 try:
  with open(folder()/'chatgpt_calls.log','a',encoding='utf-8') as f:
   f.write(json.dumps({'t':time.strftime('%H:%M:%S'),'model':c['model'],'items':len(items),'chars':len(json.dumps(items,ensure_ascii=False)),'outcome':'error' if error else 'ok','error':type(error).__name__ if error else None})+'\n')
 except OSError:pass


def _assistant_message(messages,text,calls):
 """Validate the whole reply before publishing text or executing the first call."""
 if not calls and not (text or '').strip():raise RuntimeError('The model returned no content.')
 msg={'role':'assistant','content':text}
 if calls:
  seen={call['id'] for m in messages for call in m.get('tool_calls') or []}
  for call in calls:
   cid=call['id'];fn=call['function']
   if not all(isinstance(v,str) and v.strip() for v in (cid,fn['name'],fn['arguments'])):
    raise RuntimeError('Incomplete tool call')
   if cid in seen:raise RuntimeError('Duplicate tool call ID')
   seen.add(cid)
  msg['tool_calls']=calls
 return msg


def invoke(client,c,messages,tools):
 if c['api_format']=='chat':
  payload=[{k:v for k,v in m.items() if k not in ('provider_output','internal','ui_action','public_format','public_content','created_at')} for m in messages]
  from .connection import extra_body,reasoning_effort,thinking
  effort=reasoning_effort(c);kwargs={'model':c['model'],'messages':payload,'tools':tools}
  if extra_body(c):kwargs['extra_body']=extra_body(c)
  if effort:kwargs['reasoning_effort']=effort
  import uuid
  turn=uuid.uuid4().hex;emit('model_start',turn=turn,thinking=thinking(c))
  stream=interruptible_stream(lambda:client.chat.completions.create(**kwargs,stream=True,stream_options={'include_usage':True}))
  content='';reasoning='';reasoning_buffer='';calls={};response_id=None;response_model=None;usage=None;finish=None;connected=False
  import time
  reasoning_flushed=time.monotonic()
  def flush_reasoning(force=False):
   nonlocal reasoning_buffer,reasoning_flushed
   if reasoning_buffer and (force or len(reasoning_buffer)>=1000 or time.monotonic()-reasoning_flushed>=.2):
    emit('model_reasoning',turn=turn,text=reasoning_buffer);reasoning_buffer='';reasoning_flushed=time.monotonic()
  try:
   for chunk in stream:
    if not connected:emit('model_connected',turn=turn,thinking=thinking(c));connected=True
    if getattr(chunk,'model',None):response_model=chunk.model
    if chunk.usage:usage=chunk.usage
    if not chunk.choices:continue
    if response_id and chunk.id!=response_id:raise RuntimeError('Response ID changed during stream')
    response_id=chunk.id
    if finish or len(chunk.choices)!=1 or chunk.choices[0].index!=0:
     raise RuntimeError('Unexpected model stream choice')
    choice=chunk.choices[0];delta=choice.delta;finish=choice.finish_reason
    if finish is not None and finish not in ('stop','tool_calls'):
     raise RuntimeError(f'Model stream interrupted ({finish})')
    if delta.content:
     flush_reasoning(True)
     if not content:emit('model_reply_preparing',turn=turn)
     content+=delta.content
    thought=getattr(delta,'reasoning_content',None)
    if thought:reasoning+=thought;reasoning_buffer+=thought;flush_reasoning()
    for call in delta.tool_calls or []:
     if type(call.index) is not int or call.index<0 or call.type not in (None,'function'):
      raise RuntimeError('Invalid tool call fragment')
     item=calls.setdefault(call.index,{'id':'','type':'function','function':{'name':'','arguments':''}})
     if call.id and item['id'] and call.id!=item['id']:raise RuntimeError('Tool call ID changed during stream')
     if call.id:item['id']=call.id
     if call.function:
      if call.function.name:
       item['function']['name']+=call.function.name;flush_reasoning(True)
       emit('model_tool_preparing',turn=turn,tool=item['function']['name'])
      if call.function.arguments:item['function']['arguments']+=call.function.arguments
   flush_reasoning(True)
   if not finish:raise RuntimeError('Model stream ended before completion')
   if (finish=='tool_calls')!=bool(calls) or sorted(calls)!=list(range(len(calls))):
    raise RuntimeError('Inconsistent tool call stream')
   msg=_assistant_message(messages,content,[calls[i] for i in sorted(calls)])
   if reasoning:msg['reasoning_content']=reasoning
   if not calls and not c.get('_defer_public_reply'):emit('model_text',turn=turn,text=content)
   emit('model_end',turn=turn,tools=[v['function']['name'] for v in calls.values()])
   receipt={'turn':turn,'response_id':response_id,'model':c['model'],'api_format':'chat','reasoning_effort':effort or 'none','usage':usage.model_dump() if usage else None}
   if response_model:receipt['response_model']=response_model
   return msg,receipt
  except ModelStopped:
   flush_reasoning(True);emit('model_interrupted',turn=turn);raise
  except Exception:
   flush_reasoning(True)
   emit('model_error',turn=turn)
   raise
  finally:stream.close()
 elif c['api_format']=='chatgpt':
  # Sign in with ChatGPT preview: store false, stream true, system text as developer messages,
  # function tools grouped in a namespace, history replayed in full with encrypted reasoning.
  import uuid
  from .chatgpt_auth import access_token
  from .connection import reasoning_effort,thinking
  response_turn=uuid.uuid4().hex;effort=reasoning_effort(c);emit('model_start',turn=response_turn,thinking=thinking(c))
  items=[]
  for message in messages:
   if message.get('provider_output') is not None:items.extend({k:v for k,v in x.items() if k!='id'} for x in message['provider_output']);continue
   if message['role']=='tool':items.append({'type':'function_call_output','call_id':message['tool_call_id'],'output':message['content']});continue
   if message.get('tool_calls'):raise ValueError('Cannot convert old chat tool history to Responses; use a separate context')
   items.append({'role':'developer' if message['role']=='system' else message['role'],'content':message.get('content','')})
  definitions=[{'type':'namespace','name':'pagent','description':'PAGenT tools.','tools':[{'type':'function',**x['function']} for x in tools]}] if tools else []
  kwargs={'model':c['model'],'input':items,'tools':definitions,'store':False,'stream':True,'include':['reasoning.encrypted_content'],
          'extra_headers':{'Authorization':'Bearer '+access_token()}}
  if effort:kwargs['reasoning']={'effort':effort}
  done={};added=set();response=None
  try:
   for event in interruptible_stream(lambda:client.responses.create(**kwargs)):
    if response is not None:raise RuntimeError('Unexpected event after response completion')
    if event.type=='response.output_item.added':
     added.add(event.output_index)
     if event.item.type=='function_call':emit('model_tool_preparing',turn=response_turn,tool=event.item.name)
    elif event.type=='response.output_item.done':
     if event.output_index in done:raise RuntimeError('Duplicate response output item')
     done[event.output_index]=event.item.model_dump(exclude_none=True)
    elif event.type=='response.completed':response=event.response
    elif event.type in ('response.failed','response.incomplete','error'):
     error=getattr(getattr(event,'response',None),'error',None) or event
     raise RuntimeError('ChatGPT response '+event.type+': '+str(getattr(error,'code',None) or getattr(error,'message',None) or getattr(getattr(event,'response',None),'incomplete_details',None)))
  except ModelStopped:emit('model_interrupted',turn=response_turn);raise
  except Exception as exc:
   log_chatgpt_call(c,items,exc)
   raise
  if response is None:raise RuntimeError('Model stream ended before completion')
  if not added.issubset(done) or sorted(done)!=list(range(len(done))) or (response.output and len(done)!=len(response.output)):
   raise RuntimeError('Incomplete response output stream')
  output=[done[i] for i in range(len(done))]
 else:
  import uuid
  response_turn=uuid.uuid4().hex;from .connection import extra_body,reasoning_effort,thinking;effort=reasoning_effort(c);emit('model_start',turn=response_turn,thinking=thinking(c))
  items=[]
  for message in messages:
   if message.get('provider_output') is not None:items.extend(message['provider_output']);continue
   if message['role']=='tool':items.append({'type':'function_call_output','call_id':message['tool_call_id'],'output':message['content']});continue
   # Native Responses output is retained verbatim; no reasoning item is fabricated.
   if message.get('tool_calls'):raise ValueError('Cannot convert old chat tool history to Responses; use a separate context')
   items.append({'role':message['role'],'content':message.get('content','')})
  definitions=[{'type':'function',**x['function']} for x in tools]
  try:response=interruptible_call(lambda:client.responses.create(model=c['model'],input=items,tools=definitions,**({'reasoning':{'effort':effort}} if effort else {}),**({'extra_body':extra_body(c)} if extra_body(c) else {})),getattr(client,'close',None))
  except ModelStopped:emit('model_interrupted',turn=response_turn);raise
 if response.status!='completed':raise RuntimeError('Response did not complete: '+str(response.status))
 if c['api_format']!='chatgpt':output=[x.model_dump(exclude_none=True) for x in response.output]
 if any(x.get('status','completed')!='completed' for x in output if x['type'] in ('message','function_call')):
  raise RuntimeError('Unfinished response output item')
 calls=[{'id':x['call_id'],'type':'function','function':{'name':x['name'],'arguments':x['arguments']}} for x in output if x['type']=='function_call']
 text=''.join(part.get('text','') for x in output if x['type']=='message' for part in x.get('content',[]) if part.get('type')=='output_text')
 msg=_assistant_message(messages,text,calls)
 msg['provider_output']=output
 if c['api_format']=='chatgpt':log_chatgpt_call(c,items)
 emit('model_complete',turn=response_turn,text='' if msg.get('tool_calls') or c.get('_defer_public_reply') else msg.get('content',''),summaries=[part.get('text','') for item in msg.get('provider_output',[]) if item.get('type')=='reasoning' for part in item.get('summary',[]) if part.get('text')],tools=[v['function']['name'] for v in msg.get('tool_calls',[])])
 receipt={'response_id':response.id,'model':c['model'],'api_format':c['api_format'],'reasoning_effort':effort or 'none','usage':response.usage.model_dump() if response.usage else None}
 receipt['turn']=response_turn
 if getattr(response,'model',None):receipt['response_model']=response.model
 return msg,receipt
