"""DeepSeek chat/responses transport with provider-native tool history preservation."""

def invoke(client,c,messages,tools):
 if c['api_format']=='chat':
  payload=[{k:v for k,v in m.items() if k!='provider_output'} for m in messages]
  kwargs={'model':c['model'],'messages':payload,'tools':tools,'extra_body':{'thinking':{'type':'enabled' if c['thinking'] else 'disabled'}}}
  if c['thinking']:kwargs['reasoning_effort']=c['reasoning_effort']
  response=client.chat.completions.create(**kwargs);msg=response.choices[0].message.model_dump(exclude_none=True)
 else:
  items=[]
  for message in messages:
   if message.get('provider_output') is not None:items.extend(message['provider_output']);continue
   if message['role']=='tool':items.append({'type':'function_call_output','call_id':message['tool_call_id'],'output':message['content']});continue
   # Native Responses output is retained verbatim; no reasoning item is fabricated.
   if message.get('tool_calls'):raise ValueError('Cannot convert old chat tool history to Responses; use a separate context')
   items.append({'role':message['role'],'content':message.get('content','')})
  definitions=[{'type':'function',**x['function']} for x in tools]
  response=client.responses.create(model=c['model'],input=items,tools=definitions,reasoning={'effort':c['reasoning_effort'] if c['thinking'] else 'none'})
  if response.status!='completed':raise RuntimeError('DeepSeek response did not complete: '+str(response.status))
  output=[x.model_dump(exclude_none=True) for x in response.output];calls=[{'id':x['call_id'],'type':'function','function':{'name':x['name'],'arguments':x['arguments']}} for x in output if x['type']=='function_call']
  msg={'role':'assistant','content':response.output_text,'provider_output':output}
  if calls:msg['tool_calls']=calls
 return msg,{'response_id':response.id,'model':response.model,'api_format':c['api_format'],'reasoning_effort':c['reasoning_effort'] if c['thinking'] else 'none','usage':response.usage.model_dump() if response.usage else None}
