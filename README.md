# Civics 128 Field Prep

Independent study site for the 2025 U.S. naturalization civics test (128 official USCIS questions). Live at the URL in `site.config.json`.

Not affiliated with or endorsed by USCIS or the U.S. Department of Homeland Security. Not legal advice.

## Contents

- `index.html`, `app.js`: practice app. Free: flashcards for all 128 questions, flashcards for the 20 questions for 65/20, and a short 10-question practice test. Pro ($7, one time): practice interview that stops at 12 correct or 9 wrong, 65/20 practice interview, missed-question review, spaced review, progress history, and a printable review sheet.
- `questions.js`: the 128 official questions and accepted answers, built from the official USCIS PDF by `tools/parse_civics.py` and `tools/build_questions.py`.
- Study pages: all 128 questions and answers, 2025 practice test, 2008 or 2025 filing-date rule and tool, 65/20, current officials, interview checklist, sources.
- `unlock.html`, `unlock.js`, `license.js`: unlock Pro after Stripe checkout and restore it from the checkout session code.
- `site.config.json`: site origin. After changing it, run `python3 set_site_url.py`.
- `build_deploy.py`: builds `deploy/` with only public files.

## Test and deploy

```
python3 test_civics128.py
python3 build_deploy.py
wrangler pages deploy deploy --project-name civics128-prep --branch main
```
