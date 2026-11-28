"""Optional execution observers; never part of reaction state or ranking."""
from contextlib import contextmanager
from contextvars import ContextVar
import time

_current=ContextVar('mechanism_observer',default=None)

@contextmanager
def observe(progress_callback=None, stop_requested=None, time_budget=None):
    token=_current.set({'callback':progress_callback,'stop':stop_requested,'last':0,
                        'started':time.monotonic(),'time_budget':time_budget})
    try:yield
    finally:_current.reset(token)

def arm_time_budget(seconds):
    """Bound the search that is already being observed. None leaves it open."""
    observer=_current.get()
    if observer is None:
        return
    observer['time_budget']=seconds

def cancelled():
    """True when the caller has asked the running search to stop."""
    observer=_current.get()
    if not observer:return False
    stop=observer.get('stop')
    return bool(stop and stop())

def enumeration_expired():
    """True when this search has used its wall-clock budget.

    Candidate enumeration checks this and returns the events already built.
    A caller with no observer is not bounded here.
    """
    observer=_current.get()
    if not observer:return False
    limit=observer.get('time_budget')
    if limit is None:return False
    return time.monotonic()-observer['started']>=limit

def reported_expanded(session):
    """Nodes finished, plus the one whose events are being enumerated now.

    A path can be stored before that node is marked complete. The counter
    still has to show the work already done.
    """
    work=session.get('work') or {}
    node=work.get('node_id') if isinstance(work, dict) else None
    done=session.get('expanded_ids') or ()
    return int(session.get('expanded') or 0)+(1 if node and node not in done else 0)

def notify(session, force=False):
    observer=_current.get()
    if not observer:return False
    stopped=bool(observer['stop'] and observer['stop']())
    now=time.monotonic()
    if observer['callback'] and (force or stopped or now-observer['last']>=.4):
        observer['last']=now
        frontier=session.get('frontier',[]);cursor=session.get('cursor',0)
        node=session['nodes'].get(frontier[cursor],{}) if cursor<len(frontier) else {}
        observer['callback']({'elapsed_seconds':now-observer['started'],'expanded':reported_expanded(session),
            'candidate_paths':len(session['paths']),'depth':node.get('depth'),
            'mixtures':len(session['nodes']),'events':len(session['events']),
            'frontier':max(0,len(frontier)-cursor),'stop_reason':session.get('stop_reason')})
    return stopped
