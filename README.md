# Civics 128 Field Prep

Independent study site for the 2025 U.S. naturalization civics test (128 official USCIS questions). Live at the URL in `site.config.json`.

Not affiliated with or endorsed by USCIS or the U.S. Department of Homeland Security. Not legal advice.

## Contents

- `index.html`, `app.js`: practice app. Free: flashcards for all 128 questions, flashcards for the 20 questions for 65/20, and a short 10-question practice test. Pro ($7, one time): practice interview that stops at 12 correct or 9 wrong, 65/20 practice interview, missed-question review, spaced review, progress history, and a printable review sheet.
- `questions.js`: the 128 official questions and accepted answers, built from the official USCIS PDF by `tools/parse_civics.py` and `tools/build_questions.py`.
- Study pages: all 128 questions and answers, 2025 practice test, 2008 or 2025 filing-date rule and tool, 65/20, current officials, interview checklist, About and sources.
- Added December 30, 2026: questions by topic with free topic practice (`topic-practice.js`), free printable flashcards and a one-page study sheet (`printables.js`), how to study, 50/20 and 55/15 (civics test in your language), if you fail the civics test, reading and writing vocabulary, questions with more than one answer.
- `tools/build_seo.py` builds the added pages and refreshes shared parts (navigation, footer, reviewed date, structured data) on every page except `unlock.html`. Do not rerun `tools/build_pages.py`.
- `officeholders.json` is the ONE place for answers that depend on who holds an office (questions 30, 38, 39, 57). Pages that show them: `current-officials-2026-2027.html` and `printable-civics-flashcards.html`. After editing it, run `python3 tools/build_seo.py && python3 set_site_url.py && python3 test_civics128.py && python3 build_deploy.py`.
- `unlock.html`, `unlock.js`, `license.js`: unlock Pro after Stripe checkout and restore it from the checkout session code.
- `site.config.json`: site origin. After changing it, run `python3 set_site_url.py`.
- `build_deploy.py`: builds `deploy/` with only public files.

## Test and deploy

```
python3 test_civics128.py
node tools/seo_check.mjs http://127.0.0.1:PORT   # local server of deploy/, needs headless Chrome
python3 build_deploy.py
wrangler pages deploy deploy --project-name civics128-prep --branch main
```
