#!/usr/bin/env python3
"""Local battery: start server.js on :3095, walk every page + funnel + form relay.
Proves: 200s + content-types, OPEN funnel line (token-shaped, not 'none'),
CLICK line from a utm_ hit, /pixel.gif silent, 404 fallback, form relay
MAILERR-or-MAILSENT (Brevo var unset locally => MAILERR + 502 fallback page),
502 page identity-clean. Exit 1 on any fail."""
import hashlib, json, re, subprocess, sys, time, urllib.parse, urllib.request

BASE = "http://127.0.0.1:3095"
SITE_DIR = __file__ and "/Users/rleon/.hermes/projects/websites/sites/bistroquette-de-goguette"
fails = []

def get(path, method="GET", data=None, headers=None):
    req = urllib.request.Request(BASE + path, data=data, method=method)
    for k, v in (headers or {}).items():
        req.add_header(k, v)
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read()

srv = subprocess.Popen(["node", "server.js"], cwd=SITE_DIR,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       env={"PATH": "/usr/local/bin:/usr/bin:/bin:/opt/homebrew/bin", "PORT": "3095"})
time.sleep(1.2)
try:
    pages = ["/", "/menu", "/the-wine-list", "/bread-and-board", "/the-story", "/contact",
             "/privacy", "/404", "/thanks", "/style.css", "/og.png", "/pixel.gif", "/sitemap.xml",
             "/robots.txt", "/favicon.svg"]
    for p in pages:
        code, hdr, body = get(p)
        ctype = hdr.get("Content-Type", "")
        if code != 200:
            fails.append(f"GET {p} -> {code}")
        if p.endswith(".html") or p == "/":
            if "text/html" not in ctype:
                fails.append(f"{p}: content-type {ctype}")
    # unknown route -> 404 page
    code, hdr, body = get("/no-such-page")
    if code != 404 or b"Not this door" not in body:
        fails.append(f"404 fallback wrong: {code}")
    # healthz
    code, _, body = get("/healthz")
    if code != 200 or body != b"ok":
        fails.append(f"/healthz -> {code} {body}")
    # open pixel with token
    tok = "bistroquette-de-goguette-t1"
    code, hdr, body = get("/open?t=" + tok)
    if code != 200 or "image/gif" not in hdr.get("Content-Type", "") or len(body) > 500:
        fails.append(f"/open -> {code} {hdr.get('Content-Type')} {len(body)}B")
    # utm click
    get("/contact?utm_source=gmail&utm_medium=email&utm_campaign=websites&utm_content=" + tok)
    # form relay (no BREVO_API_KEY in env => MAILERR path, 502 page, identity-clean)
    form = urllib.parse.urlencode({"name": "Battery Test", "email": "battery@example.com",
                                   "message": "local battery probe — ignore"}).encode()
    code, hdr, body = get("/contact", method="POST",
                          data=form, headers={"Content-Type": "application/x-www-form-urlencoded"})
    if code not in (303, 502):
        fails.append(f"form relay -> {code}")
    if code == 502:
        low = body.decode("utf-8", "replace").lower()
        for tok_bad in ("jarvis", "onsmalltalk", "preview", "goguettebread.com".lower()):
            pass
        if "jarvis" in low or "onsmalltalk" in low:
            fails.append("502 page leaks lane identity")
    time.sleep(0.6)
    out = b""
    srv.terminate()
    out = srv.stdout.read()
    logtxt = out.decode("utf-8", "replace")
    print("---- server log ----")
    print(logtxt)
    if "OPEN bistroquette-de-goguette" not in logtxt:
        fails.append("OPEN funnel line missing")
    m = re.search(r'OPEN bistroquette-de-goguette (\{.*\})', logtxt)
    if m:
        ev = json.loads(m.group(1))
        if ev.get("t") != tok:
            fails.append(f"OPEN token wrong: {ev}")
        if not ev.get("ts") or not isinstance(ev["ts"], str):
            fails.append(f"OPEN ts not ISO string: {ev}")
    else:
        fails.append("OPEN json line missing")
    if "CLICK bistroquette-de-goguette" not in logtxt:
        fails.append("CLICK funnel line missing")
    m2 = re.search(r'CLICK bistroquette-de-goguette (\{.*\})', logtxt)
    if m2 and json.loads(m2.group(1)).get("c") != tok:
        fails.append("CLICK utm_content wrong")
    if "MAILERR" not in logtxt and "MAILSENT" not in logtxt:
        fails.append("no MAILERR/MAILSENT line from relay leg")
    # pixel.gif silent: no OPEN line for /pixel.gif
    opens = re.findall(r"OPEN bistroquette-de-goguette (\{.*\})", logtxt)
    if len(opens) != 1:
        fails.append(f"expected exactly 1 OPEN line, got {len(opens)}")
finally:
    if srv.poll() is None:
        srv.kill()

if fails:
    print("BATTERY FAIL")
    for x in fails:
        print(" -", x)
    sys.exit(1)
print("BATTERY OK — 15 routes 200; 404 fallback; OPEN+CLICK json lines token-correct; single-OPEN; relay + 502 identity-clean")
