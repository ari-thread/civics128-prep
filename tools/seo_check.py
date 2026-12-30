#!/usr/bin/env python3
"""Browser checks for the civics site: every sitemap page at phone and desktop width, links, console errors,
topic practice, printables, practice app and Pro gate. Standard library only.
Usage: python3 tools/seo_check.py BASE_URL CDP_PORT [SHOTS_DIR]
CDP_PORT is the remote debugging port of a running headless Chrome."""
import base64, json, re, sys, time, urllib.request
urllib.request.install_opener(urllib.request.build_opener())
urllib.request._opener.addheaders = [("User-Agent", "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/124 Safari/537.36")]
from pathlib import Path
from urllib.parse import urlparse, unquote
sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    from cdp import CDP
except ImportError:
    sys.path.insert(0, "/workspace/civics_seo")
    from cdp import CDP

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8817"
PORT = sys.argv[2]
SHOTS = Path(sys.argv[3]) if len(sys.argv) > 3 else None
c = CDP(PORT)
t = c.send("Target.createTarget", {"url": "about:blank"})["targetId"]
sid = c.send("Target.attachToTarget", {"targetId": t, "flatten": True})["sessionId"]
for m in ("Runtime.enable", "Page.enable", "Log.enable"):
    c.send(m, {}, sid)

results, fails = [], 0
def ok(cond, msg):
    global fails
    results.append(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails += 1

def errors_since(start):
    out = []
    for m in c.events[start:]:
        if m.get("sessionId") != sid:
            continue
        if m.get("method") == "Runtime.exceptionThrown":
            d = m["params"]["exceptionDetails"]
            out.append("exception: " + str(d.get("exception", {}).get("description") or d.get("text")))
        elif m.get("method") == "Runtime.consoleAPICalled" and m["params"].get("type") == "error":
            out.append("console: " + json.dumps(m["params"].get("args"))[:200])
        elif m.get("method") == "Log.entryAdded" and m["params"]["entry"].get("level") == "error":
            e = m["params"]["entry"]
            out.append("log: " + e.get("text", "") + " " + e.get("url", ""))
    return [e for e in out if not re.search(r"cloudflareinsights|cdn-cgi", e)]

def goto(path):
    start = len(c.events)
    c.send("Page.navigate", {"url": BASE + path}, sid)
    time.sleep(1.3)
    return start

def viewport(w, h, mobile):
    c.send("Emulation.setDeviceMetricsOverride", {"width": w, "height": h, "deviceScaleFactor": 1, "mobile": mobile}, sid)

def ev(expr):
    return c.evaluate(expr, sid)

def shot(name):
    if SHOTS:
        SHOTS.mkdir(parents=True, exist_ok=True)
        r = c.send("Page.captureScreenshot", {"format": "png"}, sid)
        (SHOTS / name).write_bytes(base64.b64decode(r["data"]))

sm = urllib.request.urlopen(BASE + "/sitemap.xml").read().decode()
urls = [urlparse(u).path for u in re.findall(r"<loc>(.*?)</loc>", sm)]
links = set()
for w, h, mob, label in ((390, 844, True, "phone"), (1366, 900, False, "desktop")):
    viewport(w, h, mob)
    for u in urls:
        start = goto(u)
        info = ev("({t: document.title, h1: document.querySelectorAll('h1').length, sw: document.documentElement.scrollWidth, iw: window.innerWidth, rev: !!document.querySelector('.reviewed'), links: [...document.querySelectorAll('a[href]')].map(a => a.getAttribute('href'))})")
        errs = errors_since(start)
        name = (u.strip("/") or "home")
        ok(info["h1"] == 1, f"{label} {u} has one h1")
        ok(info["sw"] <= info["iw"] + 1, f"{label} {u} no horizontal scroll ({info['sw']}/{info['iw']})")
        ok(info["rev"], f"{label} {u} shows reviewed date")
        ok(not errs, f"{label} {u} no console errors {' | '.join(errs)}")
        shot(f"{name}-{label}.png")
        if label == "phone":
            for l in info["links"]:
                links.add((u, l))

status, htmls = {}, {}
def fetch(path):
    if path not in status:
        try:
            r = urllib.request.urlopen(BASE + path)
            status[path] = r.status
            htmls[path] = r.read().decode(errors="ignore")
        except urllib.error.HTTPError as e:
            status[path] = e.code
            htmls[path] = ""
    return status[path]

for frm, href in sorted(links):
    if re.match(r"^(https?:|mailto:|data:)", href):
        continue
    p = urlparse(href)
    target = p.path if p.path.startswith("/") else (frm if p.path == "" else urlparse(frm).path.rsplit("/", 1)[0] + "/" + p.path)
    target = re.sub(r"^\./", "", target)
    if not target.startswith("/"):
        target = "/" + target
    if fetch(target) != 200:
        ok(False, f"broken link {href} on {frm} -> {status[target]}")
    if p.fragment and not p.fragment.startswith("topic="):
        if f'id="{unquote(p.fragment)}"' not in htmls[target]:
            ok(False, f"missing anchor {href} on {frm}")
ok(True, f"internal links checked from {len(urls)} pages")

viewport(390, 844, True)
goto("/civics-practice-by-topic")
store_before = ev("localStorage.getItem('civics128-prep-v1')")
ok(ev("document.querySelectorAll('#topic-app [data-topic]').length") == 9, "topic practice shows 9 topic buttons")
ev("document.querySelector('[data-topic=colonial]').click()")
ok(ev("document.querySelector('#topic-app .progress').textContent.includes('of 17')"), "colonial topic has 17 questions")
ok(ev("document.querySelector('#topic-app .q-text').textContent.includes('73.')"), "colonial topic starts at question 73")
ev("document.querySelector('#topic-app [data-act=show]').click()")
ok(ev("document.querySelectorAll('#topic-app .answers li').length") > 0, "topic practice shows accepted answers")
ev("document.querySelector('#topic-app [data-act=right]').click()")
ok(ev("document.querySelector('#topic-app .progress').textContent.includes('Correct: 1') && document.querySelector('#topic-app .progress').textContent.includes('Question 2 of 17')"), "marking correct moves on and counts")
ev("document.querySelector('a[data-topic-link=symbols]').click()")
time.sleep(0.3)
ok(ev("document.querySelector('#topic-app .progress').textContent.includes('of 10')"), "'Practice this topic' opens Symbols and Holidays (10)")
ev("document.querySelector('[data-topic=star]').click()")
ok(ev("document.querySelector('#topic-app .progress').textContent.includes('of 20')"), "65/20 topic has 20 questions")
ok(ev("localStorage.getItem('civics128-prep-v1')") == store_before, "topic practice does not change app storage")
shot("topic-practice-phone.png")

goto("/printable-civics-flashcards")
ok(ev("document.querySelectorAll('.pcard').length") == 128, "printables show 128 cards")
ev("document.querySelector('input[name=set][value=star]').click()")
ok(ev("[...document.querySelectorAll('.pcard')].filter(c => !c.hidden).length") == 20, "choosing 65/20 shows 20 cards")
ev('document.querySelector(`input[name=set][value="1800s"]`).click()')
ok(ev("[...document.querySelectorAll('.pcard')].filter(c => !c.hidden).length") == 10, "choosing 1800s shows 10 cards")
ev("document.querySelector('input[name=answers][value=hide]').click()")
ok(ev("document.getElementById('print-sheet').classList.contains('hide-answers')"), "answers can be hidden")
shot("printables-hidden-phone.png")
ev("document.querySelector('input[name=set][value=all]').click(); document.querySelector('input[name=answers][value=show]').click()")
c.send("Emulation.setEmulatedMedia", {"media": "print"}, sid)
shot("printables-print-phone.png")
c.send("Emulation.setEmulatedMedia", {"media": ""}, sid)

goto("/")
ev("localStorage.clear()")
goto("/")
ok(ev("document.querySelectorAll('#app .mode').length") == 9, "practice menu shows 9 modes")
ev("document.querySelector('[data-mode=cards]').click()")
ok(ev("document.querySelector('#app .q-text').textContent") == "What is the form of government of the United States?", "flashcards start at question 1")
ev("document.querySelector('[data-act=home]').click()")
ev("document.querySelector('[data-mode=diagnostic]').click()")
asked = 0
for i in range(12):
    if ev("document.querySelector('#app h2').textContent.includes('result')"):
        break
    ev("document.querySelector('[data-act=show]').click()")
    ev("document.querySelector('" + ("[data-act=right]" if i < 6 else "[data-act=wrong]") + "').click()")
    asked += 1
ok(asked == 10, "short practice test asks 10 questions")
ev("document.querySelector('[data-act=home]').click()")
ev("document.querySelector('[data-mode=interview]').click()")
ok(ev("document.querySelector('#app h2').textContent.includes('part of Pro')"), "practice interview locked without Pro")
ev("document.querySelector('[data-act=home]').click()")
ev("document.querySelector('[data-mode=sheet]').click()")
ok("Pro" in ev("document.querySelector('#app').textContent"), "printable review sheet of missed questions stays Pro")
has_lic = "!!(JSON.parse(localStorage.getItem('civics128-prep-v1')||'{}').license)"
goto("/unlock.html?session_id=cs_test_civicsbrowsercheck123")
time.sleep(2)
ok(not ev(has_lic), "unverified session_id does not unlock Pro")
goto("/unlock.html")
ok(not ev(has_lic), "visiting /unlock does not unlock Pro")

goto("/2025-vs-2008-civics-test")
ev("(() => { const d = document.querySelector('input[type=date]'); d.value = '2025-10-20'; d.dispatchEvent(new Event('input', {bubbles:true})); d.dispatchEvent(new Event('change', {bubbles:true})); [...document.querySelectorAll('button')].find(x => /Show the USCIS rule/.test(x.textContent)).click(); })()")
ok("2025" in ev("(document.querySelector('#filing-result') || document.querySelector('main')).textContent"), "filing-date tool responds")

c.send("Target.closeTarget", {"targetId": t})
print("\n".join(results))
print(f"{fails} failure(s)")
sys.exit(1 if fails else 0)
