#!/usr/bin/env python3
"""Headless-browser helper for the Expert Notes tools. Usage: python expert_notes_browser.py search "<query>" | pw_helper.py fetch "<url>"
Prints one JSON object to stdout. Search backends are tried in order: Yahoo, Brave (both via headless Chromium)."""
import sys, json, re, urllib.parse, time
from playwright.sync_api import sync_playwright
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"

def yahoo(b, q):
    ctx = b.new_context(user_agent=UA, locale="en-US"); pg = ctx.new_page()
    pg.goto("https://search.yahoo.com/search?p=%s&ei=UTF-8&vl=lang_en" % urllib.parse.quote_plus(q), timeout=30000, wait_until="domcontentloaded")
    pg.wait_for_timeout(1500)
    rows = pg.evaluate("""()=>[...document.querySelectorAll('div.algo')].slice(0,10).map(e=>{const a=e.querySelector('h3 a')||e.querySelector('a');const h=e.querySelector('h3');const p=e.querySelector('p, .compText');return {t:h?h.innerText:(a?a.innerText:''),u:a?a.href:'',s:p?p.innerText:''}})""")
    out = []
    for r in rows:
        m = re.search(r"/RU=([^/]+)/R[KV]=", r["u"])
        url = urllib.parse.unquote(m.group(1)) if m else r["u"]
        title = r["t"].split("\n")[-1].strip() if "\n" in r["t"] else r["t"].strip()
        out.append({"title": title, "url": url, "snippet": r["s"].strip()[:400]})
    ctx.close()
    return out

def brave(b, q):
    ctx = b.new_context(user_agent=UA, locale="en-US"); pg = ctx.new_page()
    pg.goto("https://search.brave.com/search?q=%s&source=web" % urllib.parse.quote_plus(q), timeout=30000, wait_until="domcontentloaded")
    pg.wait_for_timeout(1500)
    rows = pg.evaluate("""()=>[...document.querySelectorAll('div.snippet[data-type=web]')].slice(0,10).map(e=>{const a=e.querySelector('a[href]');const t=e.querySelector('.title');const d=e.querySelector('.content, .snippet-description, .description');return {t:t?t.innerText:'',u:a?a.href:'',s:d?d.innerText:''}})""")
    out = []
    for r in rows:
        url = r["u"]
        if "/go/v1" in url:
            try:
                resp = ctx.request.get(url, max_redirects=0, timeout=10000)
                url = resp.headers.get("location") or url
            except Exception:
                pass
        out.append({"title": r["t"].strip(), "url": url, "snippet": r["s"].strip()[:400]})
    ctx.close()
    return out

def search(query):
    with sync_playwright() as p:
        b = p.chromium.launch()
        for name, fn in (("yahoo", yahoo), ("brave", brave), ("yahoo", yahoo)):
            try:
                res = fn(b, query)
            except Exception:
                res = []
            if res:
                b.close(); return {"backend": name + " (headless chromium)", "results": res}
            time.sleep(1.5)
        b.close()
        return {"backend": "none", "results": [], "error": "no search backend returned results"}

def fetch(url):
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(user_agent=UA, locale="en-US")
        pg = ctx.new_page()
        resp = pg.goto(url, timeout=35000, wait_until="domcontentloaded")
        pg.wait_for_timeout(1500)
        status = resp.status if resp else 0
        final = pg.url; title = pg.title()
        text = pg.evaluate("() => { for (const s of document.querySelectorAll('script,style,noscript,nav,footer,header')) s.remove(); return document.body ? document.body.innerText : '' }")
        b.close()
        return {"status": status, "url": final, "title": title, "text": text}

if __name__ == "__main__":
    try:
        r = search(sys.argv[2]) if sys.argv[1] == "search" else fetch(sys.argv[2])
    except Exception as e:
        r = {"error": "%s: %s" % (type(e).__name__, str(e)[:200])}
    print(json.dumps(r, ensure_ascii=False))
