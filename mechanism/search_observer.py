"""Optional execution observers; never part of reaction state or ranking."""
from contextlib import contextmanager
from contextvars import ContextVar
import time

# Shared ceiling for inspect_current_mixture, inspect_paths and search_paths.
# An explicit search time_budget_seconds still wins when it is shorter.
TOOL_TIME_BUDGET_SECONDS = 60

_current=ContextVar('mechanism_observer',default=None)


class EnumerationBudgetReached(RuntimeError):
    """Candidate generation hit the time budget before this event was rebuilt."""


def active_time_budget():
    """Seconds left on the observer, or None when this call is unbounded."""
    observer = _current.get()
    if not observer:
        return None
    limit = observer.get('time_budget')
    if limit is None:
        return None
    return limit


def truncation_note(seconds=None):
    """What the model should read when a tool returns a partial event list."""
    if seconds is None:
        seconds = active_time_budget()
    limit = TOOL_TIME_BUDGET_SECONDS if seconds is None else seconds
    return (f'Event enumeration reached the {limit:g} s time budget. '
            'Results listed here are partial; later reactant pairs or reaction families were not generated.')


@contextmanager
def observe(progress_callback=None, stop_requested=None, time_budget=None):
    outer = _current.get()
    ceiling = None if outer is None else outer.get('ceiling')
    if time_budget is None:
        time_budget = ceiling
    token=_current.set({'callback':progress_callback,'stop':stop_requested,'last':0,
                        'started':time.monotonic(),'time_budget':time_budget,
                        'ceiling':ceiling})
    try:yield
    finally:_current.reset(token)


@contextmanager
def tool_time_budget(seconds=TOOL_TIME_BUDGET_SECONDS):
    """Stop inspect and search tools at ``seconds`` and keep what was already built."""
    if isinstance(seconds, bool) or not isinstance(seconds, (int, float)) or seconds < 0:
        raise ValueError('time budget must be a non-negative number of seconds')
    outer = _current.get()
    if outer is None:
        with observe(time_budget=seconds):
            _current.get()['ceiling'] = seconds
            yield
        return
    previous = outer.get('ceiling')
    outer['ceiling'] = seconds if previous is None else min(previous, seconds)
    unset = outer.get('time_budget') is None
    if unset:
        outer['time_budget'] = outer['ceiling']
    try:
        yield
    finally:
        outer['ceiling'] = previous
        if unset:
            outer['time_budget'] = None


def arm_time_budget(seconds):
    """Bound the search that is already being observed.

    None uses the tool ceiling when one is set, and otherwise leaves the
    search open. A tighter explicit budget is kept.
    """
    observer=_current.get()
    if observer is None:
        return
    ceiling = observer.get('ceiling')
    if seconds is None:
        seconds = ceiling
    elif ceiling is not None:
        seconds = min(seconds, ceiling)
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
