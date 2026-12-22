"""Local browser sign-in. Only status and model names cross the UI boundary."""
import json
import threading
import time
from urllib.error import HTTPError

from fastapi import APIRouter, HTTPException
from polymer_mechanism_agent import chatgpt_auth as auth

router = APIRouter(prefix='/api/settings')
_lock = threading.Lock()
_pending = None
_error = None


def signed_in():
    try:
        c = json.loads(auth.credential_path().read_text(encoding='utf-8'))
        valid = c['saved_at'] + c['expires_in'] > time.time() + 300 or c.get('refresh_token')
        return bool(valid and c['access_token'] and auth.PLAN_SCOPE in c['scopes'])
    except (ValueError, OSError, TypeError, KeyError):
        return False


@router.get('/chatgpt')
def status():
    with _lock:
        return dict(signed_in=signed_in(), pending=_pending is not None, error=_error)


def _authorize(cancel):
    global _pending, _error
    error = None
    try:
        auth.login(cancel=cancel)
    except Exception as exc:
        error = 'scope' if 'plan usage' in str(exc) else 'login'
    finally:
        with _lock:
            _pending = None
            _error = None if cancel.is_set() else error


@router.post('/chatgpt/login')
def login():
    global _pending, _error
    with _lock:
        if _pending is None:
            _pending = threading.Event()
            _error = None
            threading.Thread(target=_authorize, args=(_pending,), daemon=True).start()
    return status()


@router.post('/chatgpt/cancel')
def cancel():
    with _lock:
        if _pending is not None:
            _pending.set()
    return status()


def _plan_models():
    if not signed_in():
        raise HTTPException(401, 'pagent_plan_signin')
    try:
        return auth.model_catalog()
    except HTTPError as exc:
        if exc.code in (401, 403):
            raise HTTPException(401, 'pagent_plan_signin') from None
    except RuntimeError:
        raise HTTPException(401, 'pagent_plan_signin') from None
    except (ValueError, OSError, TypeError, KeyError):
        pass
    raise HTTPException(502, 'pagent_provider_unavailable')


def _api_models(body):
    from polymer_mechanism_agent import connection
    from openai import OpenAI, APIConnectionError, APITimeoutError, APIStatusError
    import httpx
    url = body.get('base_url', '').strip()
    try:
        connection.validate(dict(connection.DEFAULTS, base_url=url))
        key = body.get('api_key', '').strip() or connection.api_key(url)
    except ValueError:
        raise HTTPException(422, 'pagent_invalid_address') from None
    except (RuntimeError, OSError):
        raise HTTPException(428, 'pagent_model_key_missing') from None
    try:
        with OpenAI(api_key=key, base_url=url, timeout=10, max_retries=0,
                    http_client=httpx.Client(follow_redirects=False)) as client:
            return [model.model_dump() for model in client.models.list().data]
    except APITimeoutError:
        raise HTTPException(504, 'pagent_provider_timeout') from None
    except APIConnectionError:
        raise HTTPException(502, 'pagent_provider_network') from None
    except APIStatusError as exc:
        code = {401:'authentication', 403:'authentication', 402:'balance', 429:'rate_limit'}.get(exc.status_code)
        raise HTTPException(exc.status_code if code else 502, 'pagent_provider_'+(code or 'unavailable')) from None
    except (TypeError, AttributeError, ValueError):
        raise HTTPException(502, 'pagent_provider_unavailable') from None


def option(model):
    # Pass only display metadata. Never pass provider prompts or account details.
    ident = model.get('slug') or model.get('id')
    effort = model.get('effort') or {}
    if not isinstance(effort, dict):
        effort = {}
    values = model.get('supported_reasoning_levels') or effort.get('supported_levels') or []
    levels = [v.get('effort') if isinstance(v, dict) else v for v in values if isinstance(v, (dict, str))]
    default = model.get('default_reasoning_level') or effort.get('default_level')
    return dict(id=ident, name=model.get('display_name') or model.get('name') or ident,
                levels=[v for v in levels if isinstance(v, str) and v], default=default if default in levels else None)


@router.post('/models')
def models(body: dict):
    data = _plan_models() if body.get('api_format') == 'chatgpt' else _api_models(body)
    return [option(m) for m in data if m.get('slug') or m.get('id')]
