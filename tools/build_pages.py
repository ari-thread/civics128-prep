#!/usr/bin/env python3
"""Build the static pages for Civics 128 Field Prep. The study guide is generated from the parsed official list.

Note: do not rerun this script after December 30, 2026. unlock.html was changed later for verified unlock, and
tools/build_seo.py now maintains the navigation, footer, reviewed dates and structured data on every page.
"""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QS = json.loads((ROOT / "sources" / "parsed_civics_2025.json").read_text())
SITE = "Civics 128 Field Prep"
ORIGIN = "{{ORIGIN}}"
CHECKED = "December 30, 2026"
USCIS_LIST = "https://www.uscis.gov/sites/default/files/document/questions-and-answers/2025-Civics-Test-128-Questions-and-Answers.pdf"
USCIS_2025 = "https://www.uscis.gov/citizenship-resource-center/naturalization-test-and-study-resources/2025-civics-test"
USCIS_POLICY = "https://www.uscis.gov/policy-manual/volume-12-part-e-chapter-2"
USCIS_UPDATES = "https://www.uscis.gov/citizenship/find-study-materials-and-resources/check-for-test-updates"
USCIS_STUDY = "https://www.uscis.gov/citizenship/find-study-materials-and-resources/study-for-the-test"
E = html.escape

NAV = [
    ("./index.html", "Home"),
    ("./128-civics-questions-study-guide.html", "128 questions"),
    ("./2025-civics-practice-test.html", "Practice test"),
    ("./2025-vs-2008-civics-test.html", "2008 or 2025?"),
    ("./65-20-civics-exemption-guide.html", "65/20"),
    ("./current-officials-2026-2027.html", "Current officials"),
    ("./sources.html", "Sources"),
]

PAGES = []  # (slug, title, desc, h1)


def page(slug, title, desc, body, current=None, extra_head="", scripts="", ld=None, noindex=False, main_class="guide"):
    path = "" if slug == "index" else slug
    url = ORIGIN + "/" + path
    nav = "".join(
        f'<a href="{h}"{" aria-current=\"page\"" if h == "./" + slug + ".html" else ""}>{t}</a>' for h, t in NAV
    )
    ld_html = ""
    if ld:
        ld_html = '<script type="application/ld+json">\n' + json.dumps(ld, ensure_ascii=False, indent=1).replace("</", "<\\/") + "\n</script>"
    robots = "noindex" if noindex else "index, follow"
    canon = "" if noindex else f'<link rel="canonical" href="{url}"><meta property="og:url" content="{url}">'
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="robots" content="{robots}">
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
{extra_head}
{canon}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="topbar"><div class="top-inner"><a class="brand" href="./index.html"><span class="brand-mark">128</span><span>CIVICS FIELD PREP</span></a><nav class="main-nav" aria-label="Main navigation">{nav}</nav></div></header>
<main id="main" class="{main_class}" tabindex="-1">
{body}
</main>
<footer class="footer"><div class="footer-inner">
<p><strong>Civics 128 Field Prep</strong> is an independent study aid. It is not affiliated with, endorsed by, or connected to USCIS or the U.S. Department of Homeland Security.</p>
<p>This site is not legal or immigration advice. Always check the official USCIS pages before your interview, including the <a href="{USCIS_UPDATES}" rel="noopener">Check for Test Updates page</a> for answers that can change.</p>
<p>All 128 official questions and answers are free here. USCIS also publishes them free: <a href="{USCIS_LIST}" rel="noopener">128 Civics Questions and Answers (USCIS PDF)</a>.</p>
<p><a href="./naturalization-interview-checklist.html">Interview checklist</a> · <a href="./sources.html">Sources (last checked {CHECKED})</a> · <a href="./unlock.html">Restore a Pro purchase</a> · Contact: <a href="mailto:ari.thread1&#64;gmail.com">ari.thread1&#64;gmail.com</a></p>
</div></footer>
{scripts}
  <!-- Cloudflare Web Analytics -->
  <script type="module" src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon='{{"token": "f214527b45974b1ab347b07a97c5fcac", "send": {{"to": "https://608fieldprep.com/cdn-cgi/rum?"}}}}' crossorigin="anonymous"></script>
  <!-- End Cloudflare Web Analytics -->
</body>
</html>
"""


def faq_ld(faqs):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}


def faq_html(faqs):
    return "<h2>Common questions</h2>" + "".join(f"<h3>{E(q)}</h3><p>{a}</p>" for q, a in faqs)


def write(slug, content):
    (ROOT / f"{slug}.html").write_text(content)


# ---------------- Study guide (all 128) ----------------
def study_guide():
    parts = []
    last_sec = last_sub = None
    for q in QS:
        if q["section"] != last_sec:
            if last_sec is not None:
                parts.append("</div>")
            parts.append(f'<h2 id="{q["section"].lower().replace(" ", "-").replace("&", "and")}">{E(q["section"])}</h2><div>')
            last_sec, last_sub = q["section"], None
        if q["subsection"] != last_sub:
            parts.append(f'<h3>{E(q["subsection"])}</h3>')
            last_sub = q["subsection"]
        star = ' <span class="star" aria-label="65/20 question">*</span>' if q["special6520"] else ""
        ans = "".join(f"<li>{E(a)}</li>" for a in q["answers"])
        note = f'<p class="small">{E(q["note"])}</p>' if q.get("note") else ""
        extra = ""
        if q["number"] in (30, 38, 39, 57):
            extra = f'<p class="small">Check the <a href="{USCIS_UPDATES}" rel="noopener">USCIS Check for Test Updates page</a> for the current name. See <a href="./current-officials-2026-2027.html">current officials</a>.</p>'
        elif q["number"] in (23, 29, 61, 62):
            extra = '<p class="small">See <a href="./current-officials-2026-2027.html">current officials and state answers</a> for official lookup links.</p>'
        parts.append(f'<div class="qitem" id="q{q["number"]}"><h3><span class="num">{q["number"]}.</span>{E(q["question"])}{star}</h3><ul>{ans}</ul>{note}{extra}</div>')
    parts.append("</div>")
    stars = [q["number"] for q in QS if q["special6520"]]
    body = f"""<p class="kicker">Official USCIS list, 2025 civics test</p>
<h1>All 128 Civics Questions and Answers (2025 Test)</h1>
<p class="lede">Here are all 128 official questions for the 2025 naturalization civics test, with every accepted answer from the official USCIS list. They are free.</p>
<div class="answer-box"><p>The 2025 civics test is spoken. An officer asks up to 20 questions from this list of 128. You need 12 correct answers to pass. Questions marked with an asterisk (<span class="star">*</span>) are the 20 questions for the 65/20 special consideration.</p></div>
<p>USCIS publishes this list free: <a href="{USCIS_LIST}" rel="noopener">128 Civics Questions and Answers, 2025 version (USCIS PDF)</a>. The questions and answers below are copied from that list.</p>
<p><strong>Jump to:</strong> <a href="#american-government">American Government</a> · <a href="#american-history">American History</a> · <a href="#symbols-and-holidays">Symbols and Holidays</a></p>
<div class="note"><p><strong>How to read the answers.</strong> Words in parentheses, like (U.S.), are optional. Some questions ask for two, three, or five answers. USCIS says some answers may change because of elections or appointments, and you must answer with the name of the official serving at the time of your interview. USCIS also says it knows there may be other correct answers, but encourages applicants to use the answers on its list.</p></div>
<p class="no-print"><button class="btn" type="button" onclick="window.print()">Print this study guide</button> <a class="btn primary" href="./index.html#app">Practice with flashcards</a></p>
{''.join(parts)}
<h2>The 20 questions for 65/20</h2>
<p>These questions are marked with an asterisk: {", ".join(str(s) for s in stars)}. Read more in the <a href="./65-20-civics-exemption-guide.html">65/20 guide</a>.</p>
"""
    ld = {"@context": "https://schema.org", "@type": "LearningResource", "name": "All 128 Civics Questions and Answers (2025 Test)",
          "learningResourceType": "Study guide", "educationalLevel": "Adult", "inLanguage": "en", "isAccessibleForFree": True,
          "url": ORIGIN + "/128-civics-questions-study-guide",
          "isBasedOn": USCIS_LIST}
    write("128-civics-questions-study-guide", page(
        "128-civics-questions-study-guide",
        "128 Civics Questions and Answers for the 2025 Citizenship Test | Civics 128 Field Prep",
        "All 128 official USCIS civics questions for the 2025 naturalization test, with every accepted answer. Free, with the 20 questions for 65/20 marked.",
        body, ld=ld))


# ---------------- Home ----------------
def home():
    faqs = [
        ("How many questions are on the 2025 civics test?", "An officer asks up to 20 questions from the list of 128. You must answer 12 correctly to pass. The officer stops when you have 12 correct or 9 wrong."),
        ("Who takes the 2025 civics test?", "USCIS gives the 2025 civics test to people who file Form N-400 on or after October 20, 2025. People who filed before that date take the 2008 test."),
        ("Is this site free?", "Yes. All 128 official questions and answers, the flashcards, the short practice test, and every study page are free. Pro is an optional one-time $7 payment for extra practice tools."),
    ]
    body = f"""<p class="kicker">2025 U.S. naturalization civics test</p>
<h1>Free Practice for the 128 Civics Questions</h1>
<p class="lede">Study for the 2025 U.S. citizenship civics test with all 128 official questions and answers. Practice the way the real test works: read the question, answer out loud, then check.</p>
<div class="answer-box"><p><strong>The 2025 civics test:</strong> an officer asks up to 20 questions from a list of 128. You need 12 correct answers to pass. The officer stops asking when you have 12 correct or 9 wrong. It is for people who filed Form N-400 on or after October 20, 2025. <a href="{USCIS_2025}" rel="noopener">USCIS: 2025 Civics Test</a></p></div>
<div class="actions"><a class="btn primary" href="#app">Start practicing</a> <a class="btn" href="./128-civics-questions-study-guide.html">Read all 128 questions</a> <a class="btn" href="./2025-vs-2008-civics-test.html">Do I take the 2008 or 2025 test?</a></div>

<section id="app" aria-label="Practice app">
<noscript><div class="note"><p>The practice app needs JavaScript. You can still read <a href="./128-civics-questions-study-guide.html">all 128 questions and answers</a> without it.</p></div></noscript>
</section>

<h2>What is free, and what is Pro</h2>
<div class="grid">
<div class="card"><h3>Free</h3><ul>
<li>All 128 official questions and accepted answers</li>
<li>Flashcards for all 128 questions, and for the 20 questions for 65/20</li>
<li>A short practice test of 10 questions</li>
<li>Every study page and the filing-date tool</li>
</ul><p class="small">USCIS publishes the official questions free on its website.</p></div>
<div class="card"><h3>Pro: $7, paid once</h3><ul>
<li>Practice interview of up to 20 questions, stopping at 12 correct or 9 wrong</li>
<li>65/20 practice interview of 10 questions</li>
<li>Review of your missed questions</li>
<li>Spaced review that brings questions back over time</li>
<li>Progress history of your practice tests</li>
<li>Printable review sheet of your missed questions</li>
</ul><p class="small">Pro is saved in the browser you use. <a href="./unlock.html">Restore a purchase</a>.</p></div>
</div>

<h2>Study pages</h2>
<div class="grid">
<div class="card"><h3><a href="./2025-civics-practice-test.html">2025 civics practice test</a></h3><p>How the test is scored, and a short practice test.</p></div>
<div class="card"><h3><a href="./2025-vs-2008-civics-test.html">2008 or 2025 civics test?</a></h3><p>Enter your N-400 filing date to see the USCIS rule.</p></div>
<div class="card"><h3><a href="./65-20-civics-exemption-guide.html">65/20 special consideration</a></h3><p>The 20 asterisk questions, 10 asked, 6 to pass.</p></div>
<div class="card"><h3><a href="./current-officials-2026-2027.html">Current officials</a></h3><p>Questions whose answers can change, and where to check them.</p></div>
<div class="card"><h3><a href="./naturalization-interview-checklist.html">Interview checklist</a></h3><p>The English and civics parts of the naturalization test.</p></div>
<div class="card"><h3><a href="./sources.html">Sources</a></h3><p>The official USCIS pages used on this site.</p></div>
</div>
{faq_html(faqs)}
"""
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebSite", "name": SITE, "url": ORIGIN + "/"},
        {"@type": "WebApplication", "name": SITE, "url": ORIGIN + "/", "applicationCategory": "EducationalApplication",
         "operatingSystem": "Any", "description": "Free practice for the 2025 U.S. naturalization civics test with all 128 official questions and answers.",
         "offers": [{"@type": "Offer", "price": "0", "priceCurrency": "USD", "name": "Free"},
                    {"@type": "Offer", "price": "7", "priceCurrency": "USD", "name": "Civics 128 Field Prep Pro"}]},
        faq_ld(faqs)]}
    scripts = """<script src="./config.js"></script>
<script src="./questions.js"></script>
<script src="./license.js"></script>
<script src="./app.js"></script>
<script>if ("serviceWorker" in navigator && location.protocol === "https:") navigator.serviceWorker.register("./sw.js").catch(function () {});</script>"""
    write("index", page("index", "2025 Civics Test: 128 Questions and Answers, Free Practice | Civics 128 Field Prep",
                        "Free practice for the 2025 U.S. citizenship civics test. All 128 official questions and accepted answers, flashcards, and a short practice test.",
                        body, ld=ld, scripts=scripts, main_class=""))


# ---------------- Practice test page ----------------
def practice_page():
    faqs = [
        ("How many questions do I need to pass the 2025 civics test?", "You need 12 correct answers. The officer asks up to 20 questions."),
        ("Does the officer stop early?", "Yes. USCIS says officers stop asking questions when a person answers 12 questions correctly, or 9 questions incorrectly."),
        ("Is the civics test written?", "No. The civics test is spoken. The officer asks the question, and you answer out loud."),
    ]
    body = f"""<p class="kicker">2025 civics test</p>
<h1>2025 Civics Practice Test</h1>
<p class="lede">Practice the 2025 naturalization civics test for free. You answer out loud, then check your answer against the official accepted answers, like the spoken test.</p>
<div class="answer-box"><p>On the 2025 civics test, an officer asks up to 20 questions from the list of 128. You pass with 12 correct answers. The test stops at 12 correct or 9 wrong. <a href="{USCIS_2025}" rel="noopener">USCIS: 2025 Civics Test</a></p></div>
<div class="actions"><a class="btn primary" href="./index.html#app">Open the practice app</a> <a class="btn" href="./128-civics-questions-study-guide.html">See all 128 questions</a></div>
<h2>How practice works here</h2>
<ol>
<li>Read the question. Say your answer out loud.</li>
<li>Tap <strong>Show answers</strong> to see the official accepted answers.</li>
<li>Mark yourself: correct or wrong.</li>
</ol>
<p>You mark yourself because the real test is spoken, and an officer decides if an answer is correct. USCIS says an answer can be correct if it gives the correct answer or “an alternative phrasing of the correct answer.”</p>
<h2>Practice choices</h2>
<div class="table-wrap"><table>
<thead><tr><th>Practice</th><th>Questions</th><th>Free or Pro</th></tr></thead>
<tbody>
<tr><td>Flashcards, all 128 questions</td><td>Every question, with answers</td><td>Free</td></tr>
<tr><td>Flashcards, 65/20 questions</td><td>The 20 asterisk questions</td><td>Free</td></tr>
<tr><td>Short practice test</td><td>10 questions, does not stop early, 6 correct to pass</td><td>Free</td></tr>
<tr><td>Practice interview</td><td>Up to 20 questions, stops at 12 correct or 9 wrong</td><td>Pro ($7, once)</td></tr>
<tr><td>65/20 practice interview</td><td>10 questions from the 20 asterisk questions, 6 to pass</td><td>Pro ($7, once)</td></tr>
</tbody></table></div>
<p>This site does not use multiple-choice questions. The real test is not multiple choice.</p>
<h2>Scoring rules for the 2025 test</h2>
<div class="table-wrap"><table>
<thead><tr><th>Test</th><th>Questions asked</th><th>Correct to pass</th><th>Stops when</th></tr></thead>
<tbody>
<tr><td>2025 civics test</td><td>Up to 20, from 128</td><td>12</td><td>12 correct or 9 wrong</td></tr>
<tr><td>2025 civics test, 65/20 special consideration</td><td>10, from 20 asterisk questions</td><td>6</td><td>USCIS does not describe an early stop for this test</td></tr>
<tr><td>2008 civics test (filed before October 20, 2025)</td><td>Up to 10, from 100</td><td>6</td><td>6 correct or 5 wrong</td></tr>
</tbody></table></div>
<p class="small">Sources: <a href="{USCIS_POLICY}" rel="noopener">USCIS Policy Manual, Volume 12, Part E, Chapter 2</a> and the <a href="{USCIS_LIST}" rel="noopener">official 128 questions list</a>.</p>
{faq_html(faqs)}
"""
    write("2025-civics-practice-test", page("2025-civics-practice-test", "2025 Civics Practice Test: Free Citizenship Test Practice | Civics 128 Field Prep",
          "Free 2025 civics practice test for U.S. citizenship. Learn the scoring: 20 questions, 12 to pass, stops at 12 correct or 9 wrong. Practice with flashcards.",
          body, ld=faq_ld(faqs)))


# ---------------- 2008 vs 2025 ----------------
def vs_page():
    faqs = [
        ("Do I take the 2008 or the 2025 civics test?", "USCIS says people who filed Form N-400 before October 20, 2025 take the 2008 civics test. People who file on or after October 20, 2025 take the 2025 civics test."),
        ("What if I filed on October 20, 2025?", "October 20, 2025 is on or after the cut-off date, so USCIS gives the 2025 civics test."),
    ]
    body = f"""<p class="kicker">Filing date rule</p>
<h1>Do I Take the 2008 or the 2025 Civics Test?</h1>
<p class="lede">It depends on the date you filed Form N-400, Application for Naturalization.</p>
<div class="answer-box"><p>USCIS says people who filed Form N-400 <strong>before October 20, 2025</strong> take the <strong>2008</strong> civics test. People who file <strong>on or after October 20, 2025</strong> take the <strong>2025</strong> civics test.</p></div>

<h2>Filing-date tool</h2>
<p>Enter the date your Form N-400 was filed. The tool shows the USCIS rule for that date. The date stays in your browser. It is not sent or saved.</p>
<form id="filing-form" class="card no-print">
<label for="filing-date">Date your Form N-400 was filed</label><br>
<input type="date" id="filing-date" name="filing-date" min="1900-01-01" max="2100-12-31">
<div class="actions"><button class="btn primary" type="submit">Show the USCIS rule</button> <button class="btn" type="reset">Clear</button></div>
</form>
<noscript><p class="note">The filing-date tool needs JavaScript. You can use the table below instead.</p></noscript>
<div id="filing-result" role="status" aria-live="polite"></div>

<h2>The USCIS rule</h2>
<div class="table-wrap"><table>
<thead><tr><th>Form N-400 filing date</th><th>Civics test</th></tr></thead>
<tbody>
<tr><td>Before October 20, 2025</td><td>2008 Naturalization Civics Test</td></tr>
<tr><td>On or after October 20, 2025</td><td>2025 Naturalization Civics Test</td></tr>
</tbody></table></div>
<blockquote class="card"><p>“Aliens who filed a naturalization application before October 20, 2025, must take the 2008 Naturalization Civics Test.”</p>
<p>“Aliens who file a naturalization application on or after October 20, 2025, must take the 2025 Naturalization Civics Test.”</p>
<p class="small">Source: <a href="{USCIS_POLICY}" rel="noopener">USCIS Policy Manual, Volume 12, Part E, Chapter 2</a>. See also <a href="{USCIS_UPDATES}" rel="noopener">USCIS Check for Test Updates</a>.</p></blockquote>
<p>If you do not know your filing date, look at your USCIS receipt notice or your USCIS online account, or ask USCIS. This page is not legal advice.</p>

<h2>Main differences</h2>
<div class="table-wrap"><table>
<thead><tr><th></th><th>2008 civics test</th><th>2025 civics test</th></tr></thead>
<tbody>
<tr><td>Questions on the list</td><td>100</td><td>128</td></tr>
<tr><td>Questions asked</td><td>Up to 10</td><td>Up to 20</td></tr>
<tr><td>Correct answers to pass</td><td>6</td><td>12</td></tr>
<tr><td>Stops when</td><td>6 correct or 5 wrong</td><td>12 correct or 9 wrong</td></tr>
<tr><td>65/20 special consideration</td><td>10 questions from 20, 6 to pass</td><td>10 questions from 20, 6 to pass</td></tr>
</tbody></table></div>
<p>This site covers the 2025 test. For the 2008 test, use the <a href="{USCIS_STUDY}" rel="noopener">USCIS study materials</a>.</p>
{faq_html(faqs)}
"""
    write("2025-vs-2008-civics-test", page("2025-vs-2008-civics-test", "2008 or 2025 Civics Test? Check by N-400 Filing Date | Civics 128 Field Prep",
          "Filed Form N-400 before October 20, 2025? USCIS gives the 2008 civics test. On or after that date, the 2025 test. Enter your filing date to see the rule.",
          body, ld=faq_ld(faqs), scripts='<script src="./filing.js"></script>'))


# ---------------- 65/20 ----------------
def guide_6520():
    stars = [q for q in QS if q["special6520"]]
    items = "".join(
        f'<div class="qitem"><h3><span class="num">{q["number"]}.</span>{E(q["question"])} <span class="star">*</span></h3><ul>'
        + "".join(f"<li>{E(a)}</li>" for a in q["answers"]) + "</ul></div>" for q in stars)
    faqs = [
        ("Who gets the 65/20 special consideration?", "USCIS says a person gets special consideration on the civics test if, at the time of filing, the person is 65 years of age or older and has been living in the United States for periods totaling at least 20 years after becoming a lawful permanent resident."),
        ("How many questions are on the 65/20 civics test?", "The officer asks 10 questions from the 20 questions marked with an asterisk. You need 6 correct answers to pass."),
    ]
    body = f"""<p class="kicker">65/20 special consideration</p>
<h1>65/20 Civics Test: The 20 Questions with Answers</h1>
<p class="lede">Some older applicants can study just 20 questions for the civics test. These are the 20 questions marked with an asterisk (*) on the 2025 list.</p>
<div class="answer-box"><p>USCIS says: if you are 65 years old or older and have been living in the United States as a lawful permanent resident for 20 or more years, you may study just the 20 questions marked with an asterisk. The officer asks 10 of these 20 questions. You must answer at least 6 out of 10 correctly to pass.</p></div>
<h2>The USCIS rule</h2>
<blockquote class="card"><p>“An alien receives special consideration in the civics test if, at the time of filing the application, the alien is 65 years of age or older and has been living in the United States for periods totaling at least 20 years subsequent to a lawful admission for permanent residence.”</p>
<p class="small">Source: <a href="{USCIS_POLICY}" rel="noopener">USCIS Policy Manual, Volume 12, Part E, Chapter 2</a>.</p></blockquote>
<p>USCIS also says people who qualify may take the civics test in the language of their choice. Whether you qualify depends on your own situation. USCIS decides this. This page is not legal advice.</p>
<p>Note: the 50/20 and 55/15 rules are different. They can excuse the English test, but the civics test is still required. See the <a href="./naturalization-interview-checklist.html">interview checklist</a>.</p>
<div class="actions"><a class="btn primary" href="./index.html#app">Practice the 65/20 questions with flashcards</a></div>
<h2>The 20 questions</h2>
{items}
{faq_html(faqs)}
"""
    write("65-20-civics-exemption-guide", page("65-20-civics-exemption-guide", "65/20 Civics Test: 20 Questions and Answers for 2025 | Civics 128 Field Prep",
          "The 20 asterisk questions for the 65/20 special consideration on the 2025 civics test, with official accepted answers. 10 asked, 6 to pass.",
          body, ld=faq_ld(faqs)))


# ---------------- Current officials ----------------
def officials():
    rows = []
    for n in (23, 29, 30, 38, 39, 57, 61, 62):
        q = next(x for x in QS if x["number"] == n)
        rows.append(f'<div class="qitem"><h3><span class="num">{n}.</span>{E(q["question"])}{" <span class=\"star\">*</span>" if q["special6520"] else ""}</h3><ul>'
                    + "".join(f"<li>{E(a)}</li>" for a in q["answers"]) + "</ul></div>")
    body = f"""<p class="kicker">Answers that depend on you or can change</p>
<h1>Current Officials and State Answers for the Civics Test</h1>
<p class="lede">Some civics questions have answers that depend on where you live, or on who holds an office now. This page shows the official USCIS answer for each one and where to look up the name.</p>
<div class="answer-box"><p>USCIS says: “On the civics test, some answers may change because of elections or appointments.” And: “You must answer the question with the name of the official serving at the time of your naturalization interview.” Check the <a href="{USCIS_UPDATES}" rel="noopener">USCIS Check for Test Updates page</a> before your interview.</p></div>
<div class="note"><p><strong>New Congress:</strong> a new U.S. Congress begins on January 3, 2027. The Constitution says the terms of Senators and Representatives end, and the terms of their successors begin, at noon on January 3. After that date, some senators, representatives, and possibly the Speaker of the House may be different. Check the official pages again close to your interview.</p></div>
<p>This site does not print the names of current officials, because they can change. Use the official lookups below.</p>
<h2>Where to look up names</h2>
<ul>
<li>Your state’s U.S. senators: <a href="https://www.senate.gov/senators/senators-contact.htm" rel="noopener">senate.gov</a></li>
<li>Your U.S. representative: <a href="https://www.house.gov/representatives/find-your-representative" rel="noopener">house.gov</a></li>
<li>Your state’s governor: <a href="https://www.usa.gov/state-governments" rel="noopener">usa.gov state government directory</a></li>
<li>President, Vice President, Speaker of the House, and Chief Justice: <a href="{USCIS_UPDATES}" rel="noopener">USCIS Check for Test Updates</a></li>
</ul>
<h2>The questions</h2>
{''.join(rows)}
<p class="small">Questions and answers from the <a href="{USCIS_LIST}" rel="noopener">official USCIS 128 questions list</a>. The 20th Amendment text is from the <a href="https://www.archives.gov/founding-docs/amendments-11-27" rel="noopener">National Archives</a>.</p>
"""
    write("current-officials-2026-2027", page("current-officials-2026-2027", "Current Officials for the Civics Test: Senators, Governor, President | Civics 128 Field Prep",
          "Civics test questions about current officials and your state, with the official USCIS answers and official lookup links. A new Congress begins January 3, 2027.",
          body))


# ---------------- Interview checklist ----------------
def checklist():
    body = f"""<p class="kicker">Naturalization interview</p>
<h1>Naturalization Interview Checklist: English and Civics Test</h1>
<p class="lede">At the naturalization interview, a USCIS officer checks your application and gives the English and civics tests. Here is a simple overview from the USCIS Policy Manual.</p>
<div class="answer-box"><p>The naturalization test has two parts: English (speaking, reading, and writing) and civics (U.S. history and government).</p></div>
<h2>English test</h2>
<ul>
<li><strong>Speaking:</strong> the officer decides if you can speak and understand English from your answers during the interview.</li>
<li><strong>Reading:</strong> you read out loud. You must read 1 of 3 sentences correctly.</li>
<li><strong>Writing:</strong> the officer says a sentence and you write it. You must write 1 of 3 sentences correctly.</li>
</ul>
<h2>Civics test</h2>
<ul>
<li>The civics test is spoken.</li>
<li>If you filed Form N-400 on or after October 20, 2025, you take the 2025 test: up to 20 questions from 128, and 12 correct to pass. See <a href="./2025-civics-practice-test.html">2025 civics practice test</a>.</li>
<li>If you filed before October 20, 2025, you take the 2008 test. See <a href="./2025-vs-2008-civics-test.html">2008 or 2025?</a></li>
<li>Check the <a href="{USCIS_UPDATES}" rel="noopener">USCIS Check for Test Updates page</a> for answers that can change.</li>
</ul>
<h2>Exceptions to the English test</h2>
<div class="table-wrap"><table>
<thead><tr><th>At the time of filing</th><th>English test</th><th>Civics test</th></tr></thead>
<tbody>
<tr><td>Age 50 or older, and a lawful permanent resident for at least 20 years</td><td>Exempt</td><td>Still required. May take it in your language with an interpreter.</td></tr>
<tr><td>Age 55 or older, and a lawful permanent resident for at least 15 years</td><td>Exempt</td><td>Still required. May take it in your language with an interpreter.</td></tr>
<tr><td>Age 65 or older, and a lawful permanent resident for at least 20 years</td><td>Exempt</td><td>Still required, with the special 20-question list. See <a href="./65-20-civics-exemption-guide.html">65/20 guide</a>.</td></tr>
</tbody></table></div>
<p>USCIS also has a medical disability exception (Form N-648).</p>
<h2>If you do not pass the first time</h2>
<p>USCIS says you have two chances to pass the English and civics tests: the first interview and a second interview. If you fail any part the first time, USCIS schedules a second interview between 60 and 90 days later. At the second interview, the officer tests only the parts you did not pass.</p>
<p class="small">Source: <a href="{USCIS_POLICY}" rel="noopener">USCIS Policy Manual, Volume 12, Part E, Chapter 2</a>. This page is a study overview, not legal advice. Follow the instructions on your own USCIS interview notice.</p>
"""
    write("naturalization-interview-checklist", page("naturalization-interview-checklist", "Naturalization Interview Checklist: English and Civics Test | Civics 128 Field Prep",
          "A simple overview of the naturalization interview: English speaking, reading and writing, the civics test, English exceptions, and the second interview.",
          body))


# ---------------- Sources ----------------
def sources():
    body = f"""<p class="kicker">Official sources</p>
<h1>Sources</h1>
<p class="lede">This site uses official USCIS and U.S. government sources. Last checked: {CHECKED}.</p>
<ul>
<li><a href="{USCIS_LIST}" rel="noopener">USCIS, 128 Civics Questions and Answers (2025 version), M-1778 (09/25)</a>: all questions and accepted answers, and the 65/20 note.</li>
<li><a href="{USCIS_2025}" rel="noopener">USCIS, 2025 Civics Test</a>: 20 questions, 12 to pass, stops at 12 correct or 9 wrong.</li>
<li><a href="{USCIS_POLICY}" rel="noopener">USCIS Policy Manual, Volume 12, Part E, Chapter 2, English and Civics Testing</a>: filing-date rule, scoring, stop rules, 65/20, English exceptions, and re-examination.</li>
<li><a href="https://www.uscis.gov/sites/default/files/document/policy-manual-updates/20251020-CivicsTest.pdf" rel="noopener">USCIS Policy Alert PA-2025-24 (October 20, 2025)</a>.</li>
<li><a href="{USCIS_UPDATES}" rel="noopener">USCIS, Check for Test Updates</a>.</li>
<li><a href="{USCIS_STUDY}" rel="noopener">USCIS, Study for the Test</a>.</li>
<li><a href="https://www.uscis.gov/website-policies" rel="noopener">USCIS Website Policies</a>: USCIS says information on its website is public information and may be distributed or copied.</li>
<li><a href="https://www.archives.gov/founding-docs/amendments-11-27" rel="noopener">National Archives, The Constitution: Amendments 11–27</a>: 20th Amendment, terms begin January 3.</li>
</ul>
<h2>Reuse</h2>
<p>The civics questions and answers are works of the U.S. government. This site does not use the USCIS or DHS seal or logo.</p>
<h2>Update log</h2>
<ul><li>{CHECKED}: Site launched. Questions and answers taken from the official USCIS 2025 list.</li></ul>
<p>Next planned check: January 3, 2027, when the new Congress begins, for the current officials page.</p>
"""
    write("sources", page("sources", "Sources | Civics 128 Field Prep", "Official USCIS sources used by Civics 128 Field Prep, with the date they were last checked.", body))


# ---------------- 404 and unlock ----------------
def not_found():
    body = """<p class="kicker">Page not found</p>
<h1>Sorry, this page does not exist</h1>
<p class="lede">The link may be old or typed wrong. Try one of these pages:</p>
<ul>
<li><a href="./index.html">Home and practice</a></li>
<li><a href="./128-civics-questions-study-guide.html">All 128 civics questions and answers</a></li>
<li><a href="./2025-vs-2008-civics-test.html">2008 or 2025 civics test?</a></li>
<li><a href="./65-20-civics-exemption-guide.html">65/20 questions</a></li>
</ul>
"""
    write("404", page("404", "Page Not Found | Civics 128 Field Prep", "This page does not exist.", body, noindex=True))


def unlock():
    body = """<p class="kicker">CIVICS 128 FIELD PREP PRO</p>
<h1 id="unlock-heading">Unlock Civics 128 Pro</h1>
<p id="unlock-status" class="lede" role="status">Checking this browser…</p>
<noscript><p>Enable JavaScript to unlock Civics 128 Pro in this browser.</p></noscript>
<section id="session-section" hidden>
<p>Civics 128 Pro is saved in this browser. To restore it here or move it to another browser, save the code below and enter it on this page.</p>
<form id="restore-form">
<label for="restore-code" id="restore-label">Checkout session code</label>
<div class="license-row">
<input id="restore-code" name="restore" autocomplete="off" autocapitalize="off" spellcheck="false" required>
<button class="btn" type="submit" id="restore-button">Restore Civics 128 Pro</button>
</div>
</form>
</section>
<section class="actions">
<a class="btn primary" href="./index.html#app">Continue studying →</a>
<a class="btn" id="buy-link" href="#" hidden>Buy Civics 128 Pro</a>
</section>
<p class="small">All 128 official questions and answers are free without Pro.</p>
"""
    scripts = """<script src="./config.js"></script>
<script src="./license.js"></script>
<script src="./unlock.js"></script>"""
    html_ = page("unlock", "Unlock Civics 128 Pro | Civics 128 Field Prep", "Unlock or restore Civics 128 Field Prep Pro.", body, noindex=True, scripts=scripts)
    html_ = html_.replace('<meta name="robots" content="noindex">', '<meta name="robots" content="noindex">\n<meta name="referrer" content="no-referrer">')
    write("unlock", html_)


if __name__ == "__main__":
    study_guide(); home(); practice_page(); vs_page(); guide_6520(); officials(); checklist(); sources(); not_found(); unlock()
    print("pages built")
