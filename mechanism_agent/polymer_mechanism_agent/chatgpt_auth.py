"""Sign in with ChatGPT: use the user's own ChatGPT plan for Responses API calls.

Follows OpenAI's official flow for open-source local apps
(https://developers.openai.com/siwc/token-sharing-open-source): browser OAuth with PKCE and a loopback
callback, dynamic client registration, then a bearer access token for POST https://api.openai.com/v1/responses.
Credentials live in a user-local file outside the repository and are never printed.

  python -m polymer_mechanism_agent.chatgpt_auth login     # opens the system browser
  python -m polymer_mechanism_agent.chatgpt_auth status    # account email, scopes, expiry; no tokens
  python -m polymer_mechanism_agent.chatgpt_auth models    # model slugs this account may use
"""
import base64,hashlib,json,os,secrets,threading,time,urllib.error,urllib.parse,urllib.request,uuid
from pathlib import Path

ISSUER='https://auth.openai.com'
AUTHORIZE=ISSUER+'/api/accounts/authorize'
TOKEN=ISSUER+'/api/accounts/oauth/token'
RESOURCE='https://api.openai.com/v1'
SCOPE='openid profile email offline_access resource.invoke chatgpt.tokens.use.direct'
PLAN_SCOPE='chatgpt.tokens.use.direct'
APP_NAME='PAGenT'
_lock=threading.Lock()

def folder():
 return Path(os.environ.get('PAGENT_CHATGPT_HOME') or Path.home()/'.config'/'pagent')
def credential_path():return folder()/'chatgpt_auth.json'

def _write(path,data):
 path.parent.mkdir(parents=True,exist_ok=True);tmp=path.with_name(path.name+'.tmp')
 fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600)
 with os.fdopen(fd,'w',encoding='utf-8') as f:json.dump(data,f,indent=2)
 os.replace(tmp,path)

def host_id():
 """Stable opaque identifier of this installation, chosen once before the first sign-in."""
 p=folder()/'host_id'
 if not p.exists():p.parent.mkdir(parents=True,exist_ok=True);p.write_text('urn:uuid:'+str(uuid.uuid4()),encoding='utf-8')
 return p.read_text(encoding='utf-8').strip()

def _b64(data):return base64.urlsafe_b64encode(data).rstrip(b'=').decode()
def _unb64(text):return base64.urlsafe_b64decode(text+'='*(-len(text)%4))

def _post(url,form):
 req=urllib.request.Request(url,data=urllib.parse.urlencode(form).encode(),method='POST',headers={'Content-Type':'application/x-www-form-urlencoded','Accept':'application/json'})
 try:
  with urllib.request.urlopen(req,timeout=30) as r:return json.loads(r.read())
 except urllib.error.HTTPError as exc:
  try:body=json.loads(exc.read())
  except Exception:body={}
  raise RuntimeError('ChatGPT token endpoint '+str(exc.code)+': '+str(body.get('error') or body.get('detail') or 'error')) from None

def _get(url):
 with urllib.request.urlopen(url,timeout=30) as r:return json.loads(r.read())

def validate_id_token(token,client_id,nonce):
 """RS256 signature against OpenAI's published JWKS, then issuer, audience, expiry and nonce."""
 head,body,sig=token.split('.');header=json.loads(_unb64(head));claims=json.loads(_unb64(body))
 if header.get('alg')!='RS256':raise RuntimeError('Unexpected ID token algorithm')
 keys=_get(_get(ISSUER+'/.well-known/openid-configuration')['jwks_uri'])['keys']
 key=next((k for k in keys if k.get('kid')==header.get('kid')),None)
 if not key:raise RuntimeError('ID token key not found in JWKS')
 n=int.from_bytes(_unb64(key['n']),'big');e=int.from_bytes(_unb64(key['e']),'big');size=(n.bit_length()+7)//8
 digest=hashlib.sha256((head+'.'+body).encode()).digest()
 expected=b'\x00\x01'+b'\xff'*(size-54)+b'\x00'+bytes.fromhex('3031300d060960864801650304020105000420')+digest
 if pow(int.from_bytes(_unb64(sig),'big'),e,n).to_bytes(size,'big')!=expected:raise RuntimeError('ID token signature invalid')
 aud=claims.get('aud');aud=aud if isinstance(aud,list) else [aud]
 if claims.get('iss')!=ISSUER or client_id not in aud or claims.get('exp',0)<time.time() or claims.get('nonce')!=nonce:raise RuntimeError('ID token claims invalid')
 return claims

def _store(tokens,client_id,claims):
 scopes=sorted((tokens.get('scope') or '').split())
 record={'email':claims.get('email'),'issuer':ISSUER,'subject':claims['sub'],'client_id':client_id,'ext_agent_host_id':host_id(),
         'id_token':tokens['id_token'],'access_token':tokens['access_token'],'refresh_token':tokens.get('refresh_token'),
         'token_type':tokens.get('token_type','Bearer'),'expires_in':tokens.get('expires_in',3600),'scopes':scopes,'saved_at':time.time()}
 _write(credential_path(),record);return record

def login(open_browser=True,timeout=600,*,cancel=None):
 import http.server,webbrowser
 saved=json.loads(credential_path().read_text(encoding='utf-8')) if credential_path().exists() else {}
 client_id=saved.get('client_id') or 'dynamic_agent_client'
 state=secrets.token_urlsafe(32);nonce=secrets.token_urlsafe(32);verifier=secrets.token_urlsafe(64);result={}
 class Callback(http.server.BaseHTTPRequestHandler):
  def do_GET(self):
   url=urllib.parse.urlparse(self.path)
   if url.path!='/auth/callback':self.send_response(404);self.end_headers();return
   result.update({k:v[0] for k,v in urllib.parse.parse_qs(url.query).items()})
   self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.end_headers()
   self.wfile.write('<p>PAGenT: sign-in received. You can close this tab.</p>'.encode())
  def log_message(self,*a):pass
 try:server=http.server.HTTPServer(('127.0.0.1',1455),Callback)
 except OSError:server=http.server.HTTPServer(('127.0.0.1',0),Callback)
 redirect='http://127.0.0.1:'+str(server.server_address[1])+'/auth/callback'
 params={'client_id':client_id,'ext_agent_host_id':host_id(),'response_type':'code','redirect_uri':redirect,'scope':SCOPE,'resource':RESOURCE,
         'state':state,'nonce':nonce,'code_challenge_method':'S256','code_challenge':_b64(hashlib.sha256(verifier.encode()).digest())}
 if client_id=='dynamic_agent_client':params['agent_name_hint']=APP_NAME
 elif saved.get('email'):params['login_hint']=saved['email']
 url=AUTHORIZE+'?'+urllib.parse.urlencode(params)
 try:
  if cancel is None:print('Open this page to sign in with ChatGPT (it opens automatically):\n'+url,flush=True)
  if open_browser and not webbrowser.open(url) and cancel is not None:raise RuntimeError('Browser unavailable')
  server.timeout=.5;deadline=time.time()+timeout
  while not result and time.time()<deadline:
   if cancel is not None and cancel.is_set():return
   server.handle_request()
 finally:server.server_close()
 if cancel is not None and cancel.is_set():return
 if not result:raise RuntimeError('No sign-in callback within '+str(timeout)+' s')
 if result.get('state')!=state:raise RuntimeError('Sign-in state mismatch')
 if result.get('error'):raise RuntimeError('Sign-in not completed: '+result['error'])
 if client_id=='dynamic_agent_client':
  client_id=result.get('client_id')
  if not client_id:raise RuntimeError('Registration incomplete: no client_id returned')
 elif result.get('client_id') and result['client_id']!=client_id:raise RuntimeError('Callback returned a different client_id')
 tokens=_post(TOKEN,{'grant_type':'authorization_code','client_id':client_id,'code':result['code'],'code_verifier':verifier,'redirect_uri':redirect,'resource':RESOURCE})
 claims=validate_id_token(tokens['id_token'],client_id,nonce)
 if saved.get('subject') and saved.get('client_id')==client_id and saved['subject']!=claims['sub']:raise RuntimeError('Signed in as a different account than the saved registration')
 if PLAN_SCOPE not in (tokens.get('scope') or '').split():raise RuntimeError('Signed in, but ChatGPT plan usage was not granted')
 with _lock:
  if cancel is not None and cancel.is_set():return
  return _store(tokens,client_id,claims)

def access_token():
 """A valid access token, refreshed with the rotating refresh token near expiry. Refreshes are serialized."""
 with _lock:
  p=credential_path()
  if not p.exists():raise RuntimeError('Not signed in with ChatGPT. Run: python -m polymer_mechanism_agent.chatgpt_auth login')
  c=json.loads(p.read_text(encoding='utf-8'))
  if PLAN_SCOPE not in c.get('scopes',[]):raise RuntimeError('ChatGPT plan usage was not granted; sign in again')
  if time.time()<c['saved_at']+c['expires_in']-300:return c['access_token']
  if not c.get('refresh_token'):raise RuntimeError('ChatGPT session expired; sign in again')
  tokens=_post(TOKEN,{'grant_type':'refresh_token','client_id':c['client_id'],'refresh_token':c['refresh_token'],'resource':RESOURCE})
  c.update(access_token=tokens['access_token'],refresh_token=tokens.get('refresh_token',c['refresh_token']),expires_in=tokens.get('expires_in',3600),saved_at=time.time())
  if tokens.get('scope'):c['scopes']=sorted(tokens['scope'].split())
  if tokens.get('id_token'):c['id_token']=tokens['id_token']
  _write(p,c);return c['access_token']

def model_catalog():
 req=urllib.request.Request(RESOURCE+'/models',headers={'Authorization':'Bearer '+access_token()})
 with urllib.request.urlopen(req,timeout=30) as r:data=json.loads(r.read())
 return [m for m in data.get('models',data.get('data',[])) if m.get('visibility','list')=='list' and m.get('supported_in_api',True)]

def models():
 return [(m.get('slug') or m.get('id'),m.get('display_name','')) for m in model_catalog()]

if __name__=='__main__':
 import sys
 command=sys.argv[1] if len(sys.argv)>1 else 'status'
 if command=='login':r=login();print('Signed in:',r['email'],'| plan usage granted' if PLAN_SCOPE in r['scopes'] else '| plan usage NOT granted')
 elif command=='models':[print(slug,'|',name) for slug,name in models()]
 else:
  p=credential_path()
  if not p.exists():print('Not signed in.')
  else:c=json.loads(p.read_text(encoding='utf-8'));print('Signed in:',c.get('email'),'| scopes:',' '.join(c.get('scopes',[])),'| access token valid for',max(0,int(c['saved_at']+c['expires_in']-time.time())),'s')
