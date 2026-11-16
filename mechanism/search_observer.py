"""Optional execution observers; never part of reaction state or ranking."""
from contextlib import contextmanager
from contextvars import ContextVar
import time

_current=ContextVar('mechanism_observer',default=None)

@contextmanager
def observe(progress_callback=None, stop_requested=None):
    token=_current.set({'callback':progress_callback,'stop':stop_requested,'last':0,'started':time.monotonic()})
    try:yield
    finally:_current.reset(token)

def notify(session, force=False):
    observer=_current.get()
    if not observer:return False
    stopped=bool(observer['stop'] and observer['stop']())
    now=time.monotonic()
    if observer['callback'] and (force or stopped or now-observer['last']>=.4):
        observer['last']=now
        frontier=session.get('frontier',[]);cursor=session.get('cursor',0)
        node=session['nodes'].get(frontier[cursor],{}) if cursor<len(frontier) else {}
        observer['callback']({'elapsed_seconds':now-observer['started'],'expanded':session['expanded'],
            'candidate_paths':len(session['paths']),'depth':node.get('depth'),
            'mixtures':len(session['nodes']),'events':len(session['events']),
            'frontier':max(0,len(frontier)-cursor),'stop_reason':session.get('stop_reason')})
    return stopped
