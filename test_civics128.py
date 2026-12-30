#!/usr/bin/env python3
"""Checks for Civics 128 Field Prep: official data, pages, links, sitemap, deploy folder."""
import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
errors = []


def check(cond, msg):
    if not cond:
        errors.append(msg)


def parse_pdf_raw():
    raw = subprocess.run(["pdftotext", "-raw", str(ROOT / "sources" / "2025-Civics-Test-128-Questions-and-Answers.pdf"), "-"],
                         capture_output=True, text=True, check=True).stdout
    return raw


# 1. questions.js equals the parsed official source, and the parsed source matches the PDF text.
qs_js = (ROOT / "questions.js").read_text()
site = json.loads(qs_js[qs_js.index("["):qs_js.rindex("]") + 1])
parsed = json.loads((ROOT / "sources" / "parsed_civics_2025.json").read_text())
check(len(site) == 128, f"site has {len(site)} questions")
check(len(parsed) == 128, f"parsed has {len(parsed)} questions")
for a, b in zip(site, parsed):
    check(a["n"] == b["number"], f"number mismatch {a['n']}")
    check(a["question"] == b["question"], f"question text differs at {a['n']}")
    check(a["answers"] == b["answers"], f"answers differ at {a['n']}")
    check(a["star"] == b["special6520"], f"asterisk differs at {a['n']}")
    check(a["section"] == b["section"] and a["subsection"] == b["subsection"], f"section differs at {a['n']}")
check(sum(1 for q in site if q["star"]) == 20, "asterisk count is not 20")
check([q["n"] for q in site if q["star"]] == [2, 7, 12, 20, 30, 36, 38, 39, 44, 52, 61, 66, 74, 78, 86, 94, 113, 115, 121, 126], "asterisk numbers differ")
check(sum(len(q["answers"]) for q in site) == 410, "answer count is not 410")

norm = lambda s: re.sub(r"\s+", " ", s.replace("\u000c", " ")).strip()
layout = norm(subprocess.run(["pdftotext", "-layout", str(ROOT / "sources" / "2025-Civics-Test-128-Questions-and-Answers.pdf"), "-"],
                             capture_output=True, text=True, check=True).stdout)
for q in site:
    check(norm(q["question"]) in layout, f"question {q['n']} not found in PDF layout text")
    for ans in q["answers"]:
        check(norm(ans) in layout, f"answer for {q['n']} not found in PDF layout text: {ans}")
check("For a complete list of tribes" not in " ".join(site[116]["answers"]), "tribe note merged into an answer")

# 2. Study guide shows every question and answer verbatim.
guide = (ROOT / "128-civics-questions-study-guide.html").read_text()
import html as htmlmod
guide_text = htmlmod.unescape(guide)
for q in site:
    check(q["question"] in guide_text, f"study guide missing question {q['n']}")
    for ans in q["answers"]:
        check(ans in guide_text, f"study guide missing answer for {q['n']}: {ans}")
check(guide.count('class="qitem"') == 128, "study guide does not list 128 questions")
g65 = (ROOT / "65-20-civics-exemption-guide.html").read_text()
check(g65.count('class="qitem"') == 20, "65/20 page does not list 20 questions")


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.ids, self.h1, self.title, self.canon, self.desc = [], set(), 0, "", None, None
        self._in_title = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.add(a["id"])
        if tag == "a" and a.get("href"):
            self.links.append(a["href"])
        if tag in ("script", "link", "img") and (a.get("src") or a.get("href")):
            self.links.append(a.get("src") or a.get("href"))
        if tag == "h1":
            self.h1 += 1
        if tag == "title":
            self._in_title = True
        if tag == "link" and a.get("rel") == "canonical":
            self.canon = a.get("href")
        if tag == "meta" and a.get("name") == "description":
            self.desc = a.get("content")

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False

    def handle_data(self, d):
        if self._in_title:
            self.title += d


origin = json.loads((ROOT / "site.config.json").read_text())["siteOrigin"].rstrip("/")
html_files = sorted(p for p in ROOT.glob("*.html") if not p.name.startswith("google"))
titles, descs, h1s = set(), set(), set()
parsed_pages = {}
for p in html_files:
    pg = Page()
    pg.feed(p.read_text())
    parsed_pages[p.name] = pg
    check(pg.h1 == 1, f"{p.name}: {pg.h1} h1 tags")
    check(pg.title, f"{p.name}: no title")
    check(pg.desc, f"{p.name}: no description")
    if p.name not in ("404.html", "unlock.html"):
        check(pg.canon and pg.canon.startswith(origin + "/"), f"{p.name}: canonical {pg.canon}")
        check(pg.title not in titles, f"{p.name}: duplicate title")
        check(pg.desc not in descs, f"{p.name}: duplicate description")
        titles.add(pg.title); descs.add(pg.desc)
    for link in pg.links:
        if link.startswith(("http://", "https://", "mailto:", "#")):
            if link.startswith("#"):
                check(link == "#" or link[1:] in pg.ids, f"{p.name}: missing anchor {link}")
            continue
        target, _, frag = link.partition("#")
        target = target.split("?")[0]
        if target.startswith("./"):
            target = target[2:]
        if target == "":
            continue
        tp = ROOT / target
        check(tp.exists(), f"{p.name}: broken link {link}")
        if frag and tp.suffix == ".html" and tp.exists():
            tpg = parsed_pages.get(tp.name) or Page()
            if tp.name not in parsed_pages:
                tpg.feed(tp.read_text())
            check(frag in tpg.ids, f"{p.name}: missing anchor {link}")

check('content="noindex"' in (ROOT / "unlock.html").read_text(), "unlock page is not noindex")

# 3. Sitemap lists every indexable page with the site origin.
sm = ET.parse(ROOT / "sitemap.xml").getroot()
locs = [e.text for e in sm.iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
indexable = [p for p in html_files if p.name not in ("404.html", "unlock.html")]
expected = sorted(origin + "/" + ("" if p.name == "index.html" else p.stem) for p in indexable)
check(sorted(locs) == expected, f"sitemap mismatch: {sorted(locs)} vs {expected}")

# 4. No leftover template wording, prices other than $7, or payment leftovers.
for p in list(ROOT.glob("*.html")) + [q for q in ROOT.glob("*.js") if q.name != "license_test_mock.js"] + list(ROOT.glob("*.txt")):
    s = re.sub(r"<!-- Cloudflare Web Analytics -->.*?<!-- End Cloudflare Web Analytics -->", "", p.read_text(errors="ignore"), flags=re.S).replace("license.608fieldprep.com", "")  # license service host
    for bad in ["Part 107", "P107", "608", "609", "FAA", "drone", "{{ORIGIN}}", "stripe.com/fZu"]:
        if p.name.startswith("google"):
            continue
        check(bad not in s, f"{p.name}: contains {bad!r}")
    for price in re.findall(r"\$\d+", s):
        check(price == "$7", f"{p.name}: unexpected price {price}")

# 4b. Officeholder answers come only from officeholders.json, and every page that shows them matches it.
office = json.loads((ROOT / "officeholders.json").read_text())
names = [a for o in office["offices"] for a in o["answers"] if len(a) > 5]
allowed = {"current-officials-2026-2027.html", "printable-civics-flashcards.html"}
for p in ROOT.glob("*.html"):
    s_ = htmlmod.unescape(p.read_text())
    if p.name not in allowed:
        for n in names:
            check(n not in s_, f"{p.name}: officeholder name {n!r} outside the officeholder pages")
for p in allowed:
    s_ = htmlmod.unescape((ROOT / p).read_text())
    for o in office["offices"]:
        for a in o["answers"]:
            check(a in s_, f"{p}: missing officeholder answer {a!r} from officeholders.json")
    check(office["checked"] in s_, f"{p}: missing officeholder checked date")
for p in ROOT.glob("*.html"):
    if p.name not in ("unlock.html", "404.html", "google9a39828cd19982e6.html"):
        check('class="reviewed small"' in p.read_text(), f"{p.name}: no visible reviewed date")
    check("FAQPage" not in p.read_text(), f"{p.name}: FAQPage structured data is still present")

# 5. Deploy folder is clean.
dep = ROOT / "deploy"
if dep.exists():
    names = sorted(str(p.relative_to(dep)) for p in dep.rglob("*") if p.is_file())
    for n in names:
        check(not re.search(r"(^|/)(test_|tools/|sources/|README|\.git|__pycache__|api-export)|\.py$|\.pdf$", n), f"deploy contains {n}")
    check(not any(n.endswith(".md") for n in names), "deploy contains markdown")

if errors:
    print("\n".join(errors))
    print(f"{len(errors)} problem(s)")
    sys.exit(1)
print(f"OK: {len(site)} questions, {sum(len(q['answers']) for q in site)} answers, {len(html_files)} pages, {len(locs)} sitemap URLs")
