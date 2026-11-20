"""Read-only public-web research. Search results and source evidence are distinct."""
import ipaddress
import json
import os
import re
from urllib.error import HTTPError, URLError
from urllib.parse import unquote, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

PROVIDER = 'tavily'
_ORIGIN = 'https://api.tavily.com'
_TOKEN = re.compile(r"(?i)(?:bearer\s+\S+|\b(?:sk|tvly)-[a-z0-9_-]{8,}|-----BEGIN [A-Z ]+KEY-----)")
_SECRET_PARAM = re.compile(r"(?i)(?:^|&)(?:access[_-]?token|api[_-]?key|auth|token|signature|sig|key|x-amz-[^=]+|x-goog-[^=]+)=")


def configured():
    return bool(os.environ.get('TAVILY_API_KEY','').strip())


def public_url(value):
    """Never fetch locally or send credential-bearing/private locators to the provider."""
    if not isinstance(value,str) or len(value)>2000 or any(ord(c)<33 or c=='\\' for c in value):
        return None
    if _TOKEN.search(unquote(value)):
        return None
    try:
        u=urlsplit(value)
        host=(u.hostname or '').rstrip('.').lower()
        if u.scheme not in ('https','http') or u.username or u.password or not host or u.port not in (None,80,443):
            return None
        if _SECRET_PARAM.search(unquote(u.query)):
            return None
        try:
            if not ipaddress.ip_address(host).is_global:
                return None
            # Only domain names need be supported; avoid noncanonical IP forms too.
            return None
        except ValueError:
            if (not re.fullmatch(r'[a-z0-9-]+(?:\.[a-z0-9-]+)+', host)
                    or not re.search(r'[a-z]',host.rsplit('.',1)[-1])
                    or host.endswith(('.local','.localhost','.internal','.test','.invalid','.home.arpa'))):
                return None
        return u._replace(fragment='').geturl()
    except ValueError:
        return None


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _post(endpoint, payload):
    key=os.environ.get('TAVILY_API_KEY','').strip()
    if not key:
        return None, 'not_configured'
    if endpoint not in ('search','extract'):
        raise ValueError('Unknown public web operation')
    req=Request(_ORIGIN+'/'+endpoint, data=json.dumps(payload).encode('utf-8'),
                headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'}, method='POST')
    try:
        with build_opener(_NoRedirect).open(req,timeout=18) as response:
            data=response.read(2_000_001)
            if len(data)>2_000_000:
                return None, 'response_too_large'
            result=json.loads(data)
            return (result,None) if isinstance(result,dict) else (None,'invalid_response')
    except HTTPError as exc:
        return None, {401:'credential_rejected',403:'provider_access_denied',429:'rate_limited'}.get(exc.code,'provider_error')
    except (TimeoutError,URLError,OSError):
        return None,'provider_unavailable'
    except (UnicodeError,ValueError):
        return None,'invalid_response'


def _text(value, limit):
    return value.strip()[:limit] if isinstance(value,str) else ''


def search_public_web(query):
    query=_text(query,241)
    if not query or len(query)>240 or _TOKEN.search(query):
        return {'status':'invalid_query','provider':PROVIDER}
    data,error=_post('search',{'query':query,'max_results':5,'search_depth':'basic',
                               'include_answer':False,'include_raw_content':False})
    if error:
        return {'status':error,'provider':PROVIDER}
    results=[]
    seen=set()
    for row in data.get('results') or []:
        if not isinstance(row,dict):
            continue
        url=public_url(row.get('url'))
        if not url or url in seen:
            continue
        seen.add(url)
        results.append({'url':url,'title':_text(row.get('title'),250),
                        'snippet':_text(row.get('content'),420),'evidence_level':'search_snippet_only'})
        if len(results)==5:
            break
    return {'status':'results' if results else 'no_results','provider':PROVIDER,'results':results}


# Multiple signals, not a keyword veto: real articles can discuss CAPTCHAs and 404s.
_GATE_PATTERNS=(
    r'verify (?:that )?you are (?:a )?human|checking your browser|are you a robot',
    r'enable javascript and cookies|complete the security check|please complete (?:the |a )?captcha',
    r'cf-mitigated.{0,12}challenge|cloudflare ray id|captcha challenge|request blocked\b',
)
_DEAD_PATTERNS=(
    r'\b(?:page not found|page does not exist|requested url was not found)\b',
    r'\b(?:return to (?:our |the )?(?:home|homepage)|go back to (?:the )?home)\b',
    r'domain (?:is )?for sale|this domain (?:has expired|is parked)|buy this domain',
    r'\b(?:related searches|sponsored listings|privacy policy|all rights reserved)\b',
)


def _failure_kind(message):
    message=message.casefold()
    if re.search(r'captcha|challenge|verify.{0,12}human',message):
        return 'challenge'
    if re.search(r'paywall|subscription required',message):
        return 'paywall'
    if re.search(r'rate limit|too many requests|\b429\b',message):
        return 'rate_limited'
    if re.search(r'access denied|forbidden|\b403\b',message):
        return 'access_denied'
    return 'unavailable'


def _screen(text):
    low=text[:16000].casefold()
    if sum(bool(re.search(p,low)) for p in _GATE_PATTERNS)>=2:
        return 'suspected_challenge'
    if sum(bool(re.search(p,low)) for p in _DEAD_PATTERNS)>=2:
        return 'unreliable_body'
    lines=[re.sub(r'\s+',' ',x.lower().strip()) for x in text.splitlines() if x.strip()]
    if len(lines)>=4 and len(set(lines))/len(lines)<=0.45:
        return 'unreliable_body'
    # Prefer “not enough readable content” to extrapolating from a banner.
    if sum(c.isalnum() for c in text)<40:
        return 'insufficient_body'
    return None


def _focus_excerpt(text,focus):
    parts=[x.strip() for x in re.split(r'\n\s*\n',text) if x.strip()]
    if not focus:
        return ('\n\n'.join(parts)[:3200] or None),'not_requested'
    terms=set(re.findall(r'[A-Za-z][A-Za-z0-9-]+|[\u3400-\u9fff]{2,}',focus.casefold()))
    terms-=set('the and for from with where what which figure scheme structure paper compound'.split())
    labels=re.findall(r'(?i)\b(?:fig(?:ure)?\.?|scheme|table)\s*\d+[a-z]?',focus)
    labels+=re.findall(r'图\s*\d+[a-z]?',focus)
    label_patterns=[re.escape(label.strip()).replace(r'\ ',r'\s*') for label in labels]
    ranked=[]
    for part in parts:
        low=part.casefold()
        score=sum(bool(re.search(r'(?<!\w)'+re.escape(term)+r'(?!\w)',low))
                  if term.isascii() else term in low for term in terms)
        score+=2*sum(bool(re.search(pattern,low,re.I)) for pattern in label_patterns)
        if score:
            ranked.append((score,part))
    if not ranked:
        return None,'not_located'
    ranked.sort(key=lambda x:x[0],reverse=True)
    return '\n\n'.join(part for _,part in ranked[:3])[:3200],'candidate_excerpt'


def read_public_source(url,focus=None):
    url=public_url(url)
    if not url:
        return {'status':'invalid_public_url','provider':PROVIDER}
    focus=_text(focus,241)
    if len(focus)>240 or _TOKEN.search(focus):
        return {'status':'invalid_query','provider':PROVIDER}
    # Keep focus local; remote provider gets the public URL only.
    data,error=_post('extract',{'urls':[url],'extract_depth':'basic','format':'markdown','timeout':15,'include_images':True})
    base={'url':url,'provider':PROVIDER}
    if error:
        return {**base,'status':error}
    for row in data.get('failed_results') or []:
        if isinstance(row,dict) and public_url(row.get('url'))==url:
            return {**base,'status':_failure_kind(_text(row.get('error'),500))}
    rows=[row for row in (data.get('results') or []) if isinstance(row,dict)]
    if len(rows)!=1 or not public_url(rows[0].get('url')):
        return {**base,'status':'unavailable'}
    result=rows[0]
    source_url=public_url(result['url'])
    body=_text(result.get('raw_content'),24000)
    condition=_screen(body)
    if condition:
        return {**base,'source_url':source_url,'status':condition}
    excerpt,focus_status=_focus_excerpt(body,focus)
    image_links=[]
    for image in result.get('images') or []:
        candidate=public_url(image if isinstance(image,str) else image.get('url') if isinstance(image,dict) else None)
        if candidate and candidate not in image_links:
            image_links.append(candidate)
        if len(image_links)==5:
            break
    return {**base,'source_url':source_url,'status':'extracted','excerpt':excerpt,
            'candidate_image_links':image_links,
            'focus_status':focus_status,'evidence_level':'source_text_only',
            'figures_inspected':False}
