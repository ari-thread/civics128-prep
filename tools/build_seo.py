#!/usr/bin/env python3
"""Build the extra study pages for Civics 128 Field Prep and refresh shared parts of every page.

Run from the project folder:  python3 tools/build_seo.py
Then: python3 set_site_url.py && python3 test_civics128.py && python3 build_deploy.py

- New pages are written from the parsed official question list (sources/parsed_civics_2025.json),
  the official vocabulary lists (sources/reading_vocab.txt, sources/writing_vocab.txt)
  and officeholders.json (the ONE place for answers that depend on who holds an office).
- Shared parts (navigation, footer, reviewed date, structured data) are refreshed on every page
  except unlock.html, which is left alone.
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QS = json.loads((ROOT / "sources" / "parsed_civics_2025.json").read_text())
OFFICE = json.loads((ROOT / "officeholders.json").read_text())
SITE = "Civics 128 Field Prep"
ORIGIN = "https://civics128-prep.pages.dev"
REVIEWED = "December 30, 2026"
REVIEWED_ISO = "2026-12-30"
E = html.escape

USCIS_LIST = "https://www.uscis.gov/sites/default/files/document/questions-and-answers/2025-Civics-Test-128-Questions-and-Answers.pdf"
USCIS_2025 = "https://www.uscis.gov/citizenship-resource-center/naturalization-test-and-study-resources/2025-civics-test"
USCIS_POLICY = "https://www.uscis.gov/policy-manual/volume-12-part-e-chapter-2"
USCIS_UPDATES = "https://www.uscis.gov/citizenship/find-study-materials-and-resources/check-for-test-updates"
USCIS_STUDY = "https://www.uscis.gov/citizenship/find-study-materials-and-resources/study-for-the-test"
USCIS_EXCEPT = "https://www.uscis.gov/citizenship/exceptions-and-accommodations"
USCIS_TEXTONLY = "https://www.uscis.gov/citizenship-resource-center/naturalization-test-and-study-resources/study-for-the-test/citizenship-resources-in-text-only-format"
READ_VOCAB = "https://www.uscis.gov/sites/default/files/document/questions-and-answers/reading_vocab.txt"
WRITE_VOCAB = "https://www.uscis.gov/sites/default/files/document/questions-and-answers/writing_vocab.txt"
NARA_20 = "https://www.archives.gov/founding-docs/amendments-11-27"

NAV = [
    ("./index.html", "Home"),
    ("./128-civics-questions-study-guide.html", "128 questions"),
    ("./2025-civics-practice-test.html", "Practice test"),
    ("./2025-vs-2008-civics-test.html", "2008 or 2025?"),
    ("./65-20-civics-exemption-guide.html", "65/20"),
    ("./current-officials-2026-2027.html", "Current officials"),
    ("./printable-civics-flashcards.html", "Printables"),
    ("./sources.html", "About &amp; sources"),
]

BY_N = {q["number"]: q for q in QS}
STAR = [q["number"] for q in QS if q["special6520"]]
CHANGING = [23, 29, 30, 38, 39, 57, 61, 62]


def qitem(q, show_star=True, extra=""):
    star = ' <span class="star" aria-label="65/20 question">*</span>' if (show_star and q["special6520"]) else ""
    ans = "".join(f"<li>{E(a)}</li>" for a in q["answers"])
    note = f'<p class="small">{E(q["note"])}</p>' if q.get("note") else ""
    return (f'<div class="qitem" id="tq{q["number"]}"><h3><span class="num">{q["number"]}.</span>{E(q["question"])}{star}</h3>'
            f"<ul>{ans}</ul>{note}{extra}</div>")


def office_answers_html(n):
    for o in OFFICE["offices"]:
        if o["question"] == n:
            return ", ".join(E(a) for a in o["answers"])
    return ""


def reviewed_line():
    return (f'<p class="reviewed small">Reviewed <time datetime="{REVIEWED_ISO}">{REVIEWED}</time> by Ari against the official USCIS sources '
            f'listed on the <a href="./sources.html">About &amp; sources</a> page. General study information, not legal advice.</p>')


def nav_html(slug):
    return "".join(f'<a href="{h}"{" aria-current=\"page\"" if h == "./" + slug + ".html" else ""}>{t}</a>' for h, t in NAV)


def footer_html():
    return f"""<footer class="footer"><div class="footer-inner">
<p><strong>Civics 128 Field Prep</strong> is an independent study aid. It is not affiliated with, endorsed by, or connected to USCIS or the U.S. Department of Homeland Security.</p>
<p>This site is not legal or immigration advice. Always check the official USCIS pages before your interview, including the <a href="{USCIS_UPDATES}" rel="noopener">Check for Test Updates page</a> for answers that can change.</p>
<p>All 128 official questions and answers are free here. USCIS also publishes them free: <a href="{USCIS_LIST}" rel="noopener">128 Civics Questions and Answers (USCIS PDF)</a>.</p>
<nav class="footer-nav" aria-label="More study pages"><a href="./civics-practice-by-topic.html">Practice by topic</a> · <a href="./printable-civics-flashcards.html">Printable flashcards</a> · <a href="./how-to-study-for-the-2025-civics-test.html">How to study</a> · <a href="./civics-test-in-your-language.html">50/20 and 55/15</a> · <a href="./failed-civics-test-second-interview.html">If you fail the test</a> · <a href="./naturalization-reading-writing-vocabulary.html">Reading and writing vocabulary</a> · <a href="./civics-questions-with-more-than-one-answer.html">Questions with more than one answer</a> · <a href="./naturalization-interview-checklist.html">Interview checklist</a></nav>
<p><a href="./sources.html">About &amp; sources (last checked {REVIEWED})</a> · <a href="./unlock.html">Restore a Pro purchase</a> · Contact: <a href="mailto:ari.thread1&#64;gmail.com">ari.thread1&#64;gmail.com</a></p>
</div></footer>"""


ANALYTICS = """  <!-- Cloudflare Web Analytics -->
  <script type="module" src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon='{"token": "f214527b45974b1ab347b07a97c5fcac", "send": {"to": "https://608fieldprep.com/cdn-cgi/rum?"}}' crossorigin="anonymous"></script>
  <!-- End Cloudflare Web Analytics -->"""

SW = """<script>if ("serviceWorker" in navigator && location.protocol === "https:") navigator.serviceWorker.register("./sw.js").catch(function () {});</script>"""


def crumbs_ld(slug, name):
    items = [{"@type": "ListItem", "position": 1, "name": "Home", "item": ORIGIN + "/"}]
    if slug != "index":
        items.append({"@type": "ListItem", "position": 2, "name": name, "item": f"{ORIGIN}/{slug}"})
    return {"@type": "BreadcrumbList", "itemListElement": items}


def page(slug, title, desc, body, ld_items=None, scripts="", crumb_name=None, main_class="guide"):
    url = ORIGIN + "/" + ("" if slug == "index" else slug)
    graph = list(ld_items or [])
    graph.append(crumbs_ld(slug, crumb_name or title.split(" | ")[0]))
    ld = {"@context": "https://schema.org", "@graph": graph}
    ld_html = '<script type="application/ld+json">\n' + json.dumps(ld, ensure_ascii=False, indent=1).replace("</", "<\\/") + "\n</script>"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="robots" content="index, follow">
<meta name="theme-color" content="#1f3a68">
<meta property="og:type" content="website">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:site_name" content="{SITE}">
<meta property="og:image" content="{ORIGIN}/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Civics 128 Field Prep: free practice for the 2025 U.S. citizenship civics test">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="./favicon.svg" type="image/svg+xml">
<link rel="manifest" href="./manifest.webmanifest">
<link rel="stylesheet" href="./styles.css">
{ld_html}
<link rel="canonical" href="{url}"><meta property="og:url" content="{url}">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="topbar"><div class="top-inner"><a class="brand" href="./index.html"><span class="brand-mark">128</span><span>CIVICS FIELD PREP</span></a><nav class="main-nav" aria-label="Main navigation">{nav_html(slug)}</nav></div></header>
<main id="main" class="{main_class}" tabindex="-1">
{body}
{reviewed_line()}
</main>
{footer_html()}
{scripts}
{SW}
{ANALYTICS}
</body>
</html>
"""


def learning(slug, name, kind, desc):
    return {"@type": "LearningResource", "name": name, "learningResourceType": kind, "educationalLevel": "Adult",
            "inLanguage": "en", "isAccessibleForFree": True, "url": f"{ORIGIN}/{slug}", "description": desc,
            "dateModified": REVIEWED_ISO, "isBasedOn": USCIS_LIST,
            "publisher": {"@type": "Organization", "name": SITE, "url": ORIGIN + "/"}}


def related(links):
    lis = "".join(f'<li><a href="{h}">{t}</a></li>' for h, t in links)
    return f'<nav class="related" aria-label="Related pages"><h2>Related pages</h2><ul>{lis}</ul></nav>'


# ---------------- helpers for lists ----------------
def topic_slug(sub):
    return {"Principles of American Government": "principles", "System of Government": "system",
            "Rights and Responsibilities": "rights", "Colonial Period and Independence": "colonial",
            "1800s": "1800s", "Symbols": "symbols", "Holidays": "symbols"}.get(sub, "recent")


def subsections():
    out = []
    for q in QS:
        key = (q["section"], q["subsection"])
        if not out or out[-1][0] != key:
            out.append([key, []])
        out[-1][1].append(q)
    return out


# ---------------- Practice by topic ----------------
def topic_page():
    slug = "civics-practice-by-topic"
    rows = []
    blocks = []
    for (sec, sub), qs in subsections():
        sid = "topic-" + re.sub(r"[^a-z0-9]+", "-", sub.lower()).strip("-")
        stars = sum(1 for q in qs if q["special6520"])
        rows.append(f'<tr><td><a href="#{sid}">{E(sub)}</a></td><td>{E(sec)}</td><td>{qs[0]["number"]}–{qs[-1]["number"]}</td><td>{len(qs)}</td><td>{stars}</td></tr>')
        blocks.append(f'<h3 id="{sid}">{E(sub)} <span class="small">(questions {qs[0]["number"]}–{qs[-1]["number"]})</span></h3>'
                      f'<p class="no-print"><a class="btn" href="#practice" data-topic-link="{topic_slug(sub)}">Practice this topic</a></p>'
                      + "".join(qitem(q) for q in qs))
    body = f"""<p class="kicker">2025 civics test, by topic</p>
<h1>2025 Civics Test Questions by Topic</h1>
<p class="lede">The 128 questions on the 2025 civics test are grouped by USCIS into three parts: American Government, American History, and Symbols and Holidays. Studying one topic at a time is easier than trying to learn all 128 at once.</p>
<div class="answer-box"><p><strong>Short answer:</strong> American Government has 72 questions (1–72), American History has 46 (73–118), and Symbols and Holidays has 10 (119–128). Each part is split into smaller topics, listed below with every official question and accepted answer. Use the free topic practice to test yourself on one topic at a time.</p></div>
<p>On the real test, a USCIS system picks the questions at random from the whole list of 128, so you cannot skip a topic. <a href="{USCIS_POLICY}" rel="noopener">USCIS Policy Manual</a></p>

<h2 id="practice">Free topic practice</h2>
<p>Pick a topic. Read the question, say your answer out loud, then tap <strong>Show answers</strong> and mark yourself, the same way the spoken test works. You can also practise only the 20 questions for 65/20.</p>
<div id="topic-app" aria-label="Topic practice">
<noscript><div class="note"><p>Topic practice needs JavaScript. You can still read every question and answer by topic below.</p></div></noscript>
</div>

<h2>The topics on the 2025 civics test</h2>
<div class="table-wrap"><table>
<thead><tr><th>Topic</th><th>Part</th><th>Questions</th><th>How many</th><th>65/20 questions</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table></div>
<p class="small">Topic names and question numbers follow the <a href="{USCIS_LIST}" rel="noopener">official USCIS 128 questions list</a>.</p>

<h2>Questions and answers by topic</h2>
<p>Questions marked with an asterisk (<span class="star">*</span>) are the 20 questions for the <a href="./65-20-civics-exemption-guide.html">65/20 special consideration</a>. Answers that depend on where you live or who holds an office are explained on the <a href="./current-officials-2026-2027.html">current officials</a> page.</p>
{''.join(blocks)}
{related([("./how-to-study-for-the-2025-civics-test.html", "How to study for the 2025 civics test"), ("./printable-civics-flashcards.html", "Printable civics flashcards and study sheets"), ("./128-civics-questions-study-guide.html", "All 128 civics questions and answers"), ("./civics-questions-with-more-than-one-answer.html", "Civics questions that need more than one answer")])}
"""
    title = "2025 Civics Test Questions by Topic, with Answers and Practice | Civics 128 Field Prep"
    desc = "The 128 questions on the 2025 civics test by topic: American Government, American History, Symbols and Holidays. Official answers and free topic practice."
    scripts = '<script src="./questions.js"></script>\n<script src="./topic-practice.js"></script>'
    (ROOT / f"{slug}.html").write_text(page(slug, title, desc, body, [learning(slug, "2025 Civics Test Questions by Topic", "Study guide", desc)], scripts, "Civics questions by topic"))


# ---------------- Printables ----------------
def card(q):
    star = ' <span class="star" aria-label="65/20 question">*</span>' if q["special6520"] else ""
    ans = "; ".join(E(a) for a in q["answers"])
    extra = ""
    if q["number"] in (30, 38, 39, 57):
        extra = f'<p class="pcard-note">Answer now: {office_answers_html(q["number"])}. Check before your interview.</p>'
    return (f'<div class="pcard" data-star="{1 if q["special6520"] else 0}" data-topic="{topic_slug(q["subsection"])}">'
            f'<p class="pcard-q"><span class="num">{q["number"]}.</span> {E(q["question"])}{star}</p>'
            f'<p class="pcard-a">{ans}</p>{extra}</div>')


def printables_page():
    slug = "printable-civics-flashcards"
    topics = [("all", "All 128 questions"), ("star", "Only the 20 questions for 65/20"), ("principles", "Principles of American Government"),
              ("system", "System of Government"), ("rights", "Rights and Responsibilities"), ("colonial", "Colonial Period and Independence"),
              ("1800s", "1800s"), ("recent", "Recent American History"), ("symbols", "Symbols and Holidays")]
    radios = "".join(f'<label class="opt"><input type="radio" name="set" value="{v}"{" checked" if v == "all" else ""}> {E(t)}</label>' for v, t in topics)
    office_rows = "".join(
        f'<tr><td>{o["question"]}. {E(BY_N[o["question"]]["question"])}</td><td>{", ".join(E(a) for a in o["answers"])}</td></tr>' for o in OFFICE["offices"])
    body = f"""<p class="kicker">Free printables for students, teachers and libraries</p>
<h1>Printable Civics Flashcards and Study Sheets (2025 Test)</h1>
<p class="lede">Print free flashcards for the 2025 civics test. Each card has the official question, with the accepted answers under it, ready to cut out.</p>
<div class="answer-box"><p><strong>Short answer:</strong> Choose all 128 questions, only the 20 questions for 65/20, or one topic. You can print the answers, or hide them to quiz someone. Then use the print button or your browser’s print command. Everything here is free, with no sign-up.</p></div>
<p>The questions and answers are copied from the <a href="{USCIS_LIST}" rel="noopener">official USCIS 128 Civics Questions and Answers list</a>, which USCIS publishes free. Cards marked <span class="star">*</span> are 65/20 questions.</p>

<form id="print-options" class="card no-print" aria-label="Print options">
<fieldset><legend>Which cards?</legend>{radios}</fieldset>
<fieldset><legend>Answers</legend>
<label class="opt"><input type="radio" name="answers" value="show" checked> Print the answers on each card</label>
<label class="opt"><input type="radio" name="answers" value="hide"> Hide the answers (for quizzing)</label>
</fieldset>
<p id="print-count" class="small" aria-live="polite"></p>
<button class="btn primary" type="button" id="print-button">Print the cards</button>
</form>
<noscript><p class="note">The options need JavaScript. Without it, all 128 cards are shown with answers. You can still print this page.</p></noscript>

<h2>How to use the cards</h2>
<ul>
<li>Cut along the dashed lines. Cover the answer with your hand or a piece of paper while you try to answer.</li>
<li>Say the answer out loud. The real civics test is spoken, so saying answers helps more than only reading them.</li>
<li>Study with a partner or in a class: one person reads the question, the other answers.</li>
<li>Keep a small pile of cards you missed and go through them again the next day.</li>
</ul>

<div id="print-sheet" class="print-sheet">
<h2 class="sheet-title">2025 civics test flashcards</h2>
<div class="pcards">{''.join(card(q) for q in QS)}</div>
</div>

<h2>Printable one-page study sheet</h2>
<p>This sheet sums up the test rules on one page. Print it with your browser’s print command, or save it as a PDF.</p>
<div class="card study-sheet">
<h3>2025 civics test: quick facts</h3>
<ul>
<li>For people who filed Form N-400 on or after October 20, 2025. People who filed before that date take the 2008 test (100 questions, up to 10 asked, 6 to pass).</li>
<li>Spoken test. Up to 20 questions from a list of 128. You need 12 correct answers to pass.</li>
<li>The officer stops at 12 correct or 9 wrong.</li>
<li>65/20 special consideration: 10 questions from the 20 asterisk questions, 6 correct to pass.</li>
<li>Some questions ask for two, three or five answers.</li>
<li>If you fail any part of the English or civics test, USCIS schedules a second interview 60 to 90 days later and tests only the parts you did not pass.</li>
</ul>
<h3>Answers that depend on who holds the office (checked {E(OFFICE["checked"])})</h3>
<div class="table-wrap"><table><thead><tr><th>Question</th><th>Answers listed by USCIS</th></tr></thead><tbody>{office_rows}</tbody></table></div>
<p class="small">These answers can change. Check the <a href="{USCIS_UPDATES}" rel="noopener">USCIS Check for Test Updates page</a> before your interview. Your senators, representative, governor and state capital depend on where you live: see <a href="./current-officials-2026-2027.html">current officials and state answers</a>.</p>
<p class="small">Civics 128 Field Prep, {ORIGIN.replace("https://", "")}. Independent study aid, not affiliated with USCIS. Not legal advice.</p>
</div>
<p>Teachers and libraries are welcome to print these sheets and link to this page.</p>
{related([("./civics-practice-by-topic.html", "2025 civics test questions by topic"), ("./65-20-civics-exemption-guide.html", "65/20 civics test: the 20 questions"), ("./128-civics-questions-study-guide.html", "All 128 civics questions and answers"), ("./how-to-study-for-the-2025-civics-test.html", "How to study for the 2025 civics test")])}
"""
    title = "Printable Civics Flashcards: Free 2025 Civics Test Cards and Study Sheet | Civics 128 Field Prep"
    desc = "Free printable flashcards for the 2025 civics test: all 128 official questions and answers, the 20 questions for 65/20, or one topic. Plus a one-page study sheet."
    (ROOT / f"{slug}.html").write_text(page(slug, title, desc, body, [learning(slug, "Printable Civics Flashcards (2025 Test)", "Flashcards", desc)],
                                           '<script src="./printables.js"></script>', "Printable civics flashcards", main_class="guide wide"))


# ---------------- How to study ----------------
def study_page():
    slug = "how-to-study-for-the-2025-civics-test"
    body = f"""<p class="kicker">Study plan</p>
<h1>How to Study for the 2025 Civics Test</h1>
<p class="lede">A simple way to learn the 128 civics questions: check which test you take, study by topic, say answers out loud, and check the answers that can change before your interview.</p>
<div class="answer-box"><p><strong>Short answer:</strong> First make sure you are studying the right list. If you filed Form N-400 on or after October 20, 2025, study the 2025 list of 128 questions. Then learn a few questions at a time, one topic at a time, and practise saying the answers out loud, because the officer asks the questions out loud. Before your interview, check the answers that can change after elections.</p></div>

<h2>1. Make sure you study the right test</h2>
<p>USCIS gives the 2025 civics test to people who filed Form N-400 on or after October 20, 2025. People who filed before that date take the 2008 test, which has 100 questions. Some older websites and books still show only the 2008 list. Use the <a href="./2025-vs-2008-civics-test.html">filing-date tool</a> to see which rule USCIS gives for your filing date.</p>
<p>If you qualify for the <a href="./65-20-civics-exemption-guide.html">65/20 special consideration</a>, you may study just the 20 questions marked with an asterisk.</p>

<h2>2. Read through the list once</h2>
<p>Read <a href="./128-civics-questions-study-guide.html">all 128 questions and answers</a> once without trying to memorize them. Mark the ones you already know. This shows you where to spend your time.</p>

<h2>3. Study one topic at a time</h2>
<p>The list is split into topics, such as Principles of American Government, the System of Government, the Colonial Period and Independence, and Symbols and Holidays. Learning one topic at a time helps you connect answers that belong together, like the questions about Congress or about the Constitution. The <a href="./civics-practice-by-topic.html">questions by topic page</a> lists each topic and has free topic practice.</p>

<h2>4. Learn one good answer for each question</h2>
<p>Many questions have more than one accepted answer. You do not need to memorize all of them. Pick the answer that is easiest for you to say clearly. USCIS says it knows there may be other correct answers, but encourages applicants to use the answers on its list.</p>
<p>Some questions ask for more than one answer, for example “Name three national U.S. holidays.” See <a href="./civics-questions-with-more-than-one-answer.html">questions that need more than one answer</a>.</p>

<h2>5. Say your answers out loud</h2>
<p>The civics test is spoken. The officer asks the question, and you answer out loud. It is not multiple choice. Practise speaking your answers, not just reading them. USCIS says an answer can be correct if it gives the correct answer or “an alternative phrasing of the correct answer,” so you do not have to repeat the words exactly.</p>

<h2>6. Use flashcards</h2>
<p>Flashcards let you test yourself: look at the question, answer, then check. You can use the free <a href="./index.html#app">flashcards on this site</a> or the <a href="./printable-civics-flashcards.html">printable flashcards</a>. Put the cards you miss in a separate pile and review them more often.</p>

<h2>7. Learn the answers that depend on you or can change</h2>
<p>Some answers depend on where you live: your senators, your representative, your governor and your state capital. Others depend on who holds an office now, such as the President, Vice President, Speaker of the House and Chief Justice. USCIS says you must answer with the name of the official serving at the time of your interview. Check the <a href="./current-officials-2026-2027.html">current officials page</a> and the <a href="{USCIS_UPDATES}" rel="noopener">USCIS Check for Test Updates page</a> close to your interview.</p>

<h2>8. Practise questions from the whole list before the interview</h2>
<p>Before the interview, test yourself on questions from the whole list, not just one topic, because the questions are picked at random. The free <a href="./2025-civics-practice-test.html">short practice test</a> asks 10 questions. Also read the <a href="./naturalization-interview-checklist.html">interview checklist</a> for the English reading and writing parts, and the <a href="./naturalization-reading-writing-vocabulary.html">reading and writing vocabulary</a>.</p>
<p>USCIS also offers a free study guide for the 2025 test, “One Nation, One People,” on its <a href="{USCIS_STUDY}" rel="noopener">Study for the Test page</a>.</p>
{related([("./civics-practice-by-topic.html", "2025 civics test questions by topic"), ("./printable-civics-flashcards.html", "Printable civics flashcards"), ("./2025-vs-2008-civics-test.html", "2008 or 2025 civics test?"), ("./current-officials-2026-2027.html", "Current officials for the civics test")])}
"""
    title = "How to Study for the 2025 Civics Test: A Simple Study Plan | Civics 128 Field Prep"
    desc = "How to study for the 2025 civics test: check which test you take, study the 128 questions by topic, say answers out loud, and check answers that can change."
    (ROOT / f"{slug}.html").write_text(page(slug, title, desc, body, [learning(slug, "How to Study for the 2025 Civics Test", "Guide", desc)], "", "How to study for the 2025 civics test"))


# ---------------- 50/20 and 55/15 ----------------
def language_page():
    slug = "civics-test-in-your-language"
    body = f"""<p class="kicker">English exceptions</p>
<h1>Can I Take the Civics Test in My Own Language? 50/20 and 55/15</h1>
<p class="lede">Some older applicants do not have to take the English test. They still take the civics test, but they may take it in their own language.</p>
<div class="answer-box"><p><strong>Short answer:</strong> Yes, if you qualify for an English exception. USCIS says people who qualify for the 50/20 or 55/15 exception, or for the 65/20 special consideration, may take the civics test in the language of their choice with an interpreter. If you take it in your native language, USCIS says you must bring an interpreter who is fluent in both English and your native language. Whether you qualify depends on your situation, and USCIS decides.</p></div>

<h2>The 50/20 and 55/15 exceptions</h2>
<p>USCIS says you are exempt from the English language requirement, but still required to take the civics test, if you are:</p>
<ul>
<li><strong>50/20:</strong> age 50 or older at the time of filing for naturalization, and you have lived as a permanent resident (Green Card holder) in the United States for 20 years; or</li>
<li><strong>55/15:</strong> age 55 or older at the time of filing for naturalization, and you have lived as a permanent resident in the United States for 15 years.</li>
</ul>
<p>Source: <a href="{USCIS_EXCEPT}" rel="noopener">USCIS, Exceptions and Accommodations</a>.</p>

<h2>50/20, 55/15 and 65/20 compared</h2>
<div class="table-wrap"><table>
<thead><tr><th>Rule</th><th>English test</th><th>Civics test</th></tr></thead>
<tbody>
<tr><td>50/20: age 50 or older, permanent resident for at least 20 years</td><td>Exempt</td><td>Still required. May take it in your language with an interpreter.</td></tr>
<tr><td>55/15: age 55 or older, permanent resident for at least 15 years</td><td>Exempt</td><td>Still required. May take it in your language with an interpreter.</td></tr>
<tr><td>65/20: age 65 or older, permanent resident for at least 20 years</td><td>Exempt</td><td>Still required, with special consideration: 10 questions from the 20 asterisk questions, 6 to pass. May take it in your language.</td></tr>
</tbody></table></div>
<p>The ages and years are counted at the time of filing the application. See the <a href="./65-20-civics-exemption-guide.html">65/20 guide</a> for the 20 asterisk questions.</p>

<h2>Bringing an interpreter</h2>
<ul>
<li>USCIS says that if you take the test in your native language, you must bring an interpreter with you to your interview.</li>
<li>The interpreter must be fluent in both English and your native language.</li>
<li>Follow the instructions on your own interview notice. If you have questions about your interview, ask USCIS.</li>
</ul>

<h2>Which civics questions will I study?</h2>
<p>The language does not change which questions you study. If you filed Form N-400 on or after October 20, 2025, the questions come from the 2025 list of 128. If you qualify for 65/20, you study the 20 asterisk questions. You can read <a href="./128-civics-questions-study-guide.html">all 128 questions and answers</a> here in English. USCIS lists some 2008-test study materials in other languages on its <a href="{USCIS_STUDY}" rel="noopener">Study for the Test page</a>.</p>
<p class="small">This page is general study information, not legal advice.</p>
{related([("./65-20-civics-exemption-guide.html", "65/20 civics test: the 20 questions"), ("./naturalization-interview-checklist.html", "Naturalization interview checklist"), ("./2025-vs-2008-civics-test.html", "2008 or 2025 civics test?")])}
"""
    title = "Can I Take the Civics Test in My Language? 50/20 and 55/15 Rules | Civics 128 Field Prep"
    desc = "50/20 and 55/15 exempt you from the English test, but not the civics test. USCIS says you may take the civics test in your language with an interpreter."
    (ROOT / f"{slug}.html").write_text(page(slug, title, desc, body, [learning(slug, "Can I Take the Civics Test in My Own Language?", "Guide", desc)], "", "Civics test in your language"))


# ---------------- Failed test ----------------
def fail_page():
    slug = "failed-civics-test-second-interview"
    body = f"""<p class="kicker">Second interview</p>
<h1>What Happens If You Fail the Civics Test?</h1>
<p class="lede">If you do not pass the civics test at your first naturalization interview, USCIS gives you one more chance at a second interview.</p>
<div class="answer-box"><p><strong>Short answer:</strong> USCIS says that if you fail any part of the English test, the civics test, or all tests at the first interview, it schedules a second examination between 60 and 90 days after the first one. At the second interview, the officer tests only the parts you did not pass. If you fail any part a second time, USCIS denies the application because you did not meet the educational requirements.</p></div>

<h2>When you pass or fail the 2025 civics test</h2>
<p>On the 2025 civics test, the officer asks up to 20 questions. You pass with 12 correct answers. You fail if you answer 9 questions incorrectly. The officer stops asking when you reach 12 correct or 9 wrong. People with the 65/20 special consideration are asked 10 questions from the 20 asterisk questions and need 6 correct. See <a href="./2025-civics-practice-test.html">scoring rules</a>.</p>

<h2>The second interview</h2>
<ul>
<li>USCIS reschedules you for a second examination between 60 and 90 days after the first examination.</li>
<li>The officer retests only the parts you failed. For example, if you passed speaking, reading and civics but failed writing, only the writing test is given again.</li>
<li>USCIS says the officer must not use the same English or civics test forms that were used at the first examination.</li>
</ul>

<h2>If you fail a second time</h2>
<p>USCIS says that if an applicant fails any portion of the naturalization test a second time, the officer must deny the application based on the failure to meet the educational requirements for naturalization. USCIS also says that refusing to be tested, or refusing to respond to test questions, is treated as a failure of the test.</p>
<p>If your application is denied, the denial notice explains your options. For advice about your own case, talk to USCIS or a qualified legal helper.</p>

<h2>How to prepare for the second interview</h2>
<ul>
<li>Find out which part you did not pass, and focus on it.</li>
<li>For civics, review the questions you found hard. Study by topic with <a href="./civics-practice-by-topic.html">questions by topic</a> or <a href="./printable-civics-flashcards.html">printable flashcards</a>.</li>
<li>Check the <a href="./current-officials-2026-2027.html">answers that can change</a> again before the second interview, because officials may have changed.</li>
<li>For reading and writing, study the <a href="./naturalization-reading-writing-vocabulary.html">official vocabulary lists</a>.</li>
</ul>
<p class="small">Source: <a href="{USCIS_POLICY}" rel="noopener">USCIS Policy Manual, Volume 12, Part E, Chapter 2</a>. General study information, not legal advice.</p>
{related([("./naturalization-interview-checklist.html", "Naturalization interview checklist"), ("./how-to-study-for-the-2025-civics-test.html", "How to study for the 2025 civics test"), ("./2025-civics-practice-test.html", "2025 civics practice test")])}
"""
    title = "What Happens If You Fail the Civics Test? Second Interview Rules | Civics 128 Field Prep"
    desc = "If you fail the civics test, USCIS schedules a second interview 60 to 90 days later and retests only the parts you failed. What USCIS says happens next."
    (ROOT / f"{slug}.html").write_text(page(slug, title, desc, body, [learning(slug, "What Happens If You Fail the Civics Test?", "Guide", desc)], "", "If you fail the civics test"))


# ---------------- Vocabulary ----------------
def parse_vocab(name):
    text = (ROOT / "sources" / name).read_bytes().decode("cp1252").replace("\r", "")
    groups, cur = [], None
    for line in text.split("\n"):
        line = line.strip()
        if not line or line.startswith("(rev.") or "Vocabulary for the Naturalization Test" in line:
            continue
        if line.startswith("•"):
            cur[1].append(line.lstrip("•").strip())
        else:
            cur = [line, []]
            groups.append(cur)
    return groups


def vocab_page():
    slug = "naturalization-reading-writing-vocabulary"
    reading = parse_vocab("reading_vocab.txt")
    writing = parse_vocab("writing_vocab.txt")
    rc = sum(len(g[1]) for g in reading)
    wc = sum(len(g[1]) for g in writing)

    def block(groups, prefix):
        out = []
        for name, words in groups:
            gid = prefix + "-" + re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
            out.append(f'<div class="vocab-group"><h3 id="{gid}">{E(name.title() if name.isupper() else name)}</h3><ul class="word-list">'
                       + "".join(f"<li>{E(w)}</li>" for w in words) + "</ul></div>")
        return '<div class="vocab-grid">' + "".join(out) + "</div>"

    body = f"""<p class="kicker">English test</p>
<h1>Naturalization Reading and Writing Test Vocabulary</h1>
<p class="lede">The English part of the naturalization test includes reading one sentence out loud and writing one sentence. USCIS publishes the vocabulary words used in these sentences.</p>
<div class="answer-box"><p><strong>Short answer:</strong> USCIS publishes an official reading vocabulary list ({rc} words) and an official writing vocabulary list ({wc} words) for the naturalization test. USCIS describes them as the official vocabulary for the English reading and writing portions of the naturalization test. Both lists are below, copied from USCIS. People who qualify for an English exception, such as 50/20 or 55/15, do not take the English test.</p></div>
<p>USCIS says that for the reading test you must read out loud 1 of 3 sentences correctly, and for the writing test you must write 1 of 3 sentences correctly. <a href="{USCIS_STUDY}" rel="noopener">USCIS, Study for the Test</a></p>

<h2 id="reading">Reading test vocabulary</h2>
<p>Official list from USCIS: <a href="{READ_VOCAB}" rel="noopener">Reading Vocabulary for the Naturalization Test</a>.</p>
{block(reading, "reading")}

<h2 id="writing">Writing test vocabulary</h2>
<p>Official list from USCIS: <a href="{WRITE_VOCAB}" rel="noopener">Writing Vocabulary for the Naturalization Test</a>.</p>
{block(writing, "writing")}

<h2>How the reading and writing tests are scored</h2>
<ul>
<li><strong>Reading:</strong> USCIS says you pass if you read one of the three sentences without extended pauses, in a way that conveys the meaning and the officer can understand. In general, you must read all content words, but you may omit short words or make pronunciation errors that do not interfere with the meaning. Once you read one sentence correctly, the officer stops the reading test.</li>
<li><strong>Writing:</strong> The officer says a sentence and you write it. USCIS says you must not abbreviate any of the words. You do not fail because of spelling, capitalization or punctuation errors, unless the errors interfere with the meaning and the officer cannot understand the sentence.</li>
</ul>
<p class="small">Source: <a href="{USCIS_POLICY}" rel="noopener">USCIS Policy Manual, Volume 12, Part E, Chapter 2</a>.</p>

<h2>Study ideas</h2>
<ul>
<li>Read each word out loud, then use it in a short sentence.</li>
<li>Practise writing the words by hand, with capital letters for names, months and holidays.</li>
<li>Ask a friend to say sentences made from these words while you write them.</li>
</ul>
<p>See also the <a href="./civics-test-in-your-language.html">50/20 and 55/15 English exceptions</a> and the <a href="./naturalization-interview-checklist.html">interview checklist</a>.</p>
<p class="no-print"><button class="btn" type="button" onclick="window.print()">Print the vocabulary lists</button></p>
{related([("./naturalization-interview-checklist.html", "Naturalization interview checklist"), ("./civics-test-in-your-language.html", "Can I take the civics test in my language?"), ("./failed-civics-test-second-interview.html", "What happens if you fail the civics test?")])}
"""
    title = "Naturalization Reading and Writing Test Vocabulary: Official USCIS Word Lists | Civics 128 Field Prep"
    desc = "The official USCIS vocabulary lists for the naturalization reading test and writing test, grouped by topic, with how each test is scored. Free to print."
    (ROOT / f"{slug}.html").write_text(page(slug, title, desc, body, [learning(slug, "Naturalization Reading and Writing Test Vocabulary", "Word list", desc)], "", "Reading and writing vocabulary"))


# ---------------- More than one answer ----------------
def multi_page():
    slug = "civics-questions-with-more-than-one-answer"
    multi = [q for q in QS if False]
    needs = {}
    import subprocess
    js = (ROOT / "questions.js").read_text()
    site = json.loads(js[js.index("["):js.rindex("]") + 1])
    need_by_n = {x["n"]: x.get("need", 1) for x in site}
    multi = [q for q in QS if need_by_n.get(q["number"], 1) > 1]
    rows = "".join(f'<tr><td><a href="#tq{q["number"]}">{q["number"]}</a></td><td>{E(q["question"])}</td><td>{need_by_n[q["number"]]}</td></tr>' for q in multi)
    words = {2: "two", 3: "three", 5: "five"}
    blocks = "".join(qitem(q, extra=f'<p class="small">Give {words.get(need_by_n[q["number"]], need_by_n[q["number"]])} answers.</p>') for q in multi)
    body = f"""<p class="kicker">2025 civics test</p>
<h1>Civics Questions That Need More Than One Answer</h1>
<p class="lede">Most questions on the 2025 civics test need only one answer. A few ask you to give two, three or five answers.</p>
<div class="answer-box"><p><strong>Short answer:</strong> {len(multi)} of the 128 questions ask for more than one answer: {", ".join(str(q["number"]) for q in multi)}. The question itself tells you how many, for example “Name three national U.S. holidays.” Each of these questions is listed below with all of its accepted answers.</p></div>
<div class="table-wrap"><table>
<thead><tr><th>No.</th><th>Question</th><th>Answers needed</th></tr></thead>
<tbody>{rows}</tbody></table></div>

<h2>Tips for these questions</h2>
<ul>
<li>Listen for the number in the question: two, three or five.</li>
<li>Learn that many answers for each question, and say them one at a time.</li>
<li>For question 81, “Name five” of the 13 original states, any five from the accepted list work.</li>
<li>Practise saying them out loud, because the test is spoken.</li>
</ul>

<h2>The questions and accepted answers</h2>
{blocks}
<p class="small">Questions and answers from the <a href="{USCIS_LIST}" rel="noopener">official USCIS 128 questions list</a>.</p>
{related([("./128-civics-questions-study-guide.html", "All 128 civics questions and answers"), ("./civics-practice-by-topic.html", "2025 civics test questions by topic"), ("./how-to-study-for-the-2025-civics-test.html", "How to study for the 2025 civics test")])}
"""
    title = "Civics Questions That Need More Than One Answer (2025 Test) | Civics 128 Field Prep"
    desc = "Which 2025 civics test questions ask for two, three or five answers? See the list, with every accepted answer from the official USCIS list."
    (ROOT / f"{slug}.html").write_text(page(slug, title, desc, body, [learning(slug, "Civics Questions That Need More Than One Answer", "Study guide", desc)], "", "Questions with more than one answer"))


# ---------------- Refresh shared parts of existing pages ----------------
EXISTING = ["index", "128-civics-questions-study-guide", "2025-civics-practice-test", "2025-vs-2008-civics-test",
            "65-20-civics-exemption-guide", "current-officials-2026-2027", "naturalization-interview-checklist", "sources", "404"]
NEW = ["civics-practice-by-topic", "printable-civics-flashcards", "how-to-study-for-the-2025-civics-test", "civics-test-in-your-language",
       "failed-civics-test-second-interview", "naturalization-reading-writing-vocabulary", "civics-questions-with-more-than-one-answer"]

CRUMB_NAMES = {
    "128-civics-questions-study-guide": "128 civics questions and answers",
    "2025-civics-practice-test": "2025 civics practice test",
    "2025-vs-2008-civics-test": "2008 or 2025 civics test?",
    "65-20-civics-exemption-guide": "65/20 civics test",
    "current-officials-2026-2027": "Current officials",
    "naturalization-interview-checklist": "Interview checklist",
    "sources": "About and sources",
}


def strip_faq(obj):
    """Remove FAQPage nodes (FAQ rich results are no longer shown) and keep everything else."""
    if isinstance(obj, list):
        return [strip_faq(x) for x in obj if not (isinstance(x, dict) and x.get("@type") == "FAQPage")]
    if isinstance(obj, dict):
        return {k: strip_faq(v) for k, v in obj.items()}
    return obj


def refresh_ld(slug, s):
    m = re.search(r'<script type="application/ld\+json">\s*(.*?)\s*</script>', s, re.S)
    graph = []
    if m:
        data = json.loads(m.group(1))
        data = strip_faq(data)
        if isinstance(data, dict) and "@graph" in data:
            graph = [x for x in data["@graph"] if x.get("@type") != "BreadcrumbList"]
        elif isinstance(data, dict) and data.get("@type") == "FAQPage":
            graph = []
        elif isinstance(data, dict):
            graph = [data]
        elif isinstance(data, list):
            graph = data
    for g in graph:
        g.pop("@context", None)
        if g.get("@type") == "LearningResource":
            g.setdefault("dateModified", REVIEWED_ISO)
    if slug == "sources":
        graph = [{"@type": "AboutPage", "name": "About Civics 128 Field Prep and sources", "url": ORIGIN + "/sources",
                  "dateModified": REVIEWED_ISO, "publisher": {"@type": "Organization", "name": SITE, "url": ORIGIN + "/"}}]
    if slug != "404":
        graph.append(crumbs_ld(slug, CRUMB_NAMES.get(slug, slug)))
    if not graph:
        return s if not m else s[:m.start()] + s[m.end():]
    ld = '<script type="application/ld+json">\n' + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1).replace("</", "<\\/") + "\n</script>"
    if m:
        return s[:m.start()] + ld + s[m.end():]
    return s.replace('<link rel="stylesheet" href="./styles.css">', '<link rel="stylesheet" href="./styles.css">\n' + ld, 1)


def refresh_shared(slug):
    p = ROOT / f"{slug}.html"
    s = p.read_text()
    s = re.sub(r'<nav class="main-nav" aria-label="Main navigation">.*?</nav>',
               '<nav class="main-nav" aria-label="Main navigation">' + nav_html(slug) + "</nav>", s, count=1, flags=re.S)
    s = re.sub(r'<footer class="footer">.*?</footer>', footer_html(), s, count=1, flags=re.S)
    s = re.sub(r'\n?<p class="reviewed small">.*?</p>', "", s, flags=re.S)
    if slug != "404":
        s = s.replace("\n</main>", "\n" + reviewed_line() + "\n</main>", 1)
    if SW not in s:
        s = s.replace("  <!-- Cloudflare Web Analytics -->", SW + "\n  <!-- Cloudflare Web Analytics -->", 1)
    s = refresh_ld(slug, s)
    p.write_text(s)


def officials_block():
    rows = []
    for o in OFFICE["offices"]:
        q = BY_N[o["question"]]
        star = ' <span class="star" aria-label="65/20 question">*</span>' if q["special6520"] else ""
        rows.append(f'<tr><td>{o["question"]}. {E(q["question"])}{star}</td><td>{"<br>".join(E(a) for a in o["answers"])}</td>'
                    f'<td><a href="{o["confirmUrl"]}" rel="noopener">{E(o["confirmName"])}</a></td></tr>')
    return f"""<!-- officeholders:start (generated from officeholders.json by tools/build_seo.py; edit that file, not this block) -->
<h2 id="current-names">Current answers listed by USCIS</h2>
<p>These are the answers USCIS lists on its <a href="{USCIS_UPDATES}" rel="noopener">Check for Test Updates page</a> for the 2025 civics test, checked on {E(OFFICE["checked"])}. They can change, so check that page again before your interview.</p>
<div class="table-wrap"><table>
<thead><tr><th>Question</th><th>Answers listed by USCIS</th><th>Also confirmed on</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table></div>
<p class="small">{E(OFFICE["nextChange"])}</p>
<!-- officeholders:end -->"""


def update_officials():
    p = ROOT / "current-officials-2026-2027.html"
    s = p.read_text()
    block = officials_block()
    if "<!-- officeholders:start" in s:
        s = re.sub(r"<!-- officeholders:start.*?<!-- officeholders:end -->", lambda m: block, s, count=1, flags=re.S)
    else:
        s = s.replace("<p>This site does not print the names of current officials, because they can change. Use the official lookups below.</p>",
                      block + "\n<p>For senators, representatives, governors and state capitals, the answer depends on where you live. Use the official lookups below.</p>", 1)
    s = s.replace("<title>Current Officials for the Civics Test: Senators, Governor, President | Civics 128 Field Prep</title>",
                  "<title>Current Officials for the 2025 Civics Test: President, Speaker, Senators | Civics 128 Field Prep</title>")
    p.write_text(s)


def about_page():
    p = ROOT / "sources.html"
    s = p.read_text()
    if 'id="about"' in s:
        return
    about = """<p class="kicker">About this site</p>
<h1 id="about">About Civics 128 Field Prep and Sources</h1>
<p class="lede">Civics 128 Field Prep is a free, independent study site for the 2025 U.S. naturalization civics test. It is made by Ari.</p>
<div class="card">
<h2>Who makes this site</h2>
<p>This site is made by Ari, who also answers email at <a href="mailto:ari.thread1&#64;gmail.com">ari.thread1&#64;gmail.com</a>. If you find a mistake, please write and say which page it is on.</p>
<h2>How the content is checked</h2>
<ul>
<li>The 128 questions and accepted answers are taken by script from the official USCIS list, and a test compares every question and answer on this site with that list.</li>
<li>Rules, dates and scoring come from USCIS pages and the USCIS Policy Manual, linked below.</li>
<li>Answers that depend on who holds an office are checked against the USCIS Check for Test Updates page and official government websites. They are kept in one place and checked again when offices change, such as when a new Congress begins.</li>
<li>Each page shows the date it was last reviewed.</li>
</ul>
<h2>What this site is not</h2>
<ul>
<li>It is not affiliated with, endorsed by, or connected to USCIS or the U.S. Department of Homeland Security.</li>
<li>It is not legal or immigration advice. USCIS decides each application.</li>
<li>It does not publish pass rates, reviews or testimonials.</li>
</ul>
<h2>Free and Pro</h2>
<p>All 128 official questions and answers, the flashcards, the short practice test, topic practice, the printable flashcards and every study page are free. USCIS also publishes the official questions free. Pro is an optional one-time payment for extra practice tools, listed on the <a href="./index.html">home page</a>.</p>
</div>
<h2 id="sources">Official sources</h2>
"""
    s = re.sub(r'<p class="kicker">Official sources</p>\s*<h1>Sources</h1>', about, s, count=1)
    s = s.replace("<title>Sources | Civics 128 Field Prep</title>", "<title>About Civics 128 Field Prep and Sources | Civics 128 Field Prep</title>")
    s = s.replace('content="Sources | Civics 128 Field Prep"', 'content="About Civics 128 Field Prep and Sources | Civics 128 Field Prep"')
    s = s.replace('content="Official USCIS sources used by Civics 128 Field Prep, with the date they were last checked."',
                  'content="Who makes Civics 128 Field Prep, how the civics questions and rules are checked, and the official USCIS sources used, with the date last checked."')
    p.write_text(s)


def write_sitemap():
    pages = ["", "128-civics-questions-study-guide", "2025-civics-practice-test", "2025-vs-2008-civics-test", "65-20-civics-exemption-guide",
             "current-officials-2026-2027", "naturalization-interview-checklist", "sources"] + NEW
    entries = "\n".join(f"  <url><loc>{ORIGIN}/{x}</loc><lastmod>{REVIEWED_ISO}</lastmod></url>" for x in pages)
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + entries + "\n</urlset>\n")



def improve_home():
    p = ROOT / "index.html"
    s = p.read_text()
    if 'href="./printable-civics-flashcards.html">Printable flashcards</a></h3>' in s:
        return
    anchor = '<div class="card"><h3><a href="./sources.html">Sources</a></h3><p>The official USCIS pages used on this site.</p></div>'
    assert anchor in s
    cards = "".join([
        '<div class="card"><h3><a href="./civics-practice-by-topic.html">Questions by topic</a></h3><p>The 128 questions grouped by topic, with free topic practice.</p></div>',
        '<div class="card"><h3><a href="./printable-civics-flashcards.html">Printable flashcards</a></h3><p>Free flashcards and a one-page study sheet to print.</p></div>',
        '<div class="card"><h3><a href="./how-to-study-for-the-2025-civics-test.html">How to study</a></h3><p>A simple study plan for the 128 questions.</p></div>',
        '<div class="card"><h3><a href="./civics-test-in-your-language.html">50/20 and 55/15</a></h3><p>Taking the civics test in your own language.</p></div>',
        '<div class="card"><h3><a href="./failed-civics-test-second-interview.html">If you fail the test</a></h3><p>What USCIS says about the second interview.</p></div>',
        '<div class="card"><h3><a href="./naturalization-reading-writing-vocabulary.html">Reading and writing vocabulary</a></h3><p>The official USCIS word lists for the English test.</p></div>',
        '<div class="card"><h3><a href="./sources.html">About &amp; sources</a></h3><p>Who makes this site, how it is checked, and the official USCIS pages used.</p></div>'])
    s = s.replace(anchor, cards, 1)
    s = s.replace("<li>Every study page and the filing-date tool</li>", "<li>Every study page, topic practice, printable flashcards and the filing-date tool</li>", 1)
    p.write_text(s)


def improve_sources():
    p = ROOT / "sources.html"
    s = p.read_text()
    if "exceptions-and-accommodations" not in s:
        i = s.find("USCIS, Study for the Test")
        assert i > 0
        end = s.index("</li>", i) + 5
        add = ('\n<li><a href="' + USCIS_EXCEPT + '" rel="noopener">USCIS, Exceptions and Accommodations</a>: 50/20 and 55/15 English exceptions, interpreters.</li>'
               '\n<li><a href="' + USCIS_TEXTONLY + '" rel="noopener">USCIS, Citizenship Resources in Text-Only Format</a>: <a href="' + READ_VOCAB + '" rel="noopener">reading vocabulary</a> and <a href="' + WRITE_VOCAB + '" rel="noopener">writing vocabulary</a> lists.</li>'
               '\n<li>Officeholders, confirmed on December 30, 2026: <a href="https://www.whitehouse.gov/administration/" rel="noopener">White House</a>, <a href="https://www.house.gov/leadership" rel="noopener">house.gov leadership</a>, <a href="https://www.senate.gov/senators/leadership.htm" rel="noopener">senate.gov leadership</a>, <a href="https://www.supremecourt.gov/about/biographies.aspx" rel="noopener">Supreme Court</a>.</li>')
        s = s[:end] + add + s[end:]
    if "Added study pages" not in s:
        anchor = "Questions and answers taken from the official USCIS 2025 list.</li>"
        assert anchor in s
        s = s.replace(anchor, anchor + "\n<li>December 30, 2026: Added study pages (questions by topic with free topic practice, how to study, 50/20 and 55/15, if you fail the civics test, reading and writing vocabulary, questions with more than one answer), free printable flashcards and a study sheet, and an About section. Added the current answers for the President, Vice President, Speaker of the House and Chief Justice to the current officials page.</li>", 1)
    p.write_text(s)


if __name__ == "__main__":
    topic_page(); printables_page(); study_page(); language_page(); fail_page(); vocab_page(); multi_page()
    about_page(); update_officials()
    improve_home(); improve_sources()
    for slug in EXISTING:
        refresh_shared(slug)
    write_sitemap()
    print("built", len(NEW), "new pages and refreshed", len(EXISTING), "existing pages")
