# Civics 128 Field Prep: API export

Not deployed. For the later x402 API integration pass.

## Files

- `civics128-questions.json`: all 128 official 2025 USCIS civics questions with every official accepted answer, section, subsection, number of answers required, 65/20 asterisk flag, and a flag for answers that depend on where the applicant lives or on who holds office. Verbatim from the official USCIS PDF (source URL, retrieval date and SHA-256 included).
- `civics128-rules.json`: USCIS rules quoted from the USCIS Policy Manual and the official question list: filing-date cut-off, scoring and stop rules for the 2025, 2008 and 65/20 tests, English exceptions, re-examination, and changing answers.

## Why not the PracticeQuestion schema

The official civics test is spoken and has no multiple-choice options. The site does not use multiple choice either. Putting the official answers into `choices` with an `answerIndex` would misrepresent them, and writing wrong choices would add unofficial content. So this export keeps the official question-and-answers shape. If the generic bank endpoint needs the PracticeQuestion shape, the integration pass should decide how to present it, or serve this shape from a dedicated endpoint.

## Proposed endpoints (quote the official rule; do not decide a person's eligibility)

1. `GET /v1/civics128/questions?section=government|history|symbols|all&star=true|false&n=1..10&seed=` : official questions with all accepted answers. Free sample at `/v1/civics128/sample`.
2. `GET /v1/civics128/question?number=1..128` : one official question with all accepted answers.
3. `GET /v1/civics128/answer-check?number=..&answer=..` : compares a text answer with the official accepted-answer list for that question after simple normalization (case, punctuation). Returns `listedMatch: true|false` plus the official accepted answers. It must say that USCIS also accepts "an alternative phrasing of the correct answer" and that the officer decides. It should not be described as grading.
4. `GET /v1/civics128/rules?topic=filing-date|scoring|65-20|english-exceptions|changing-answers` : returns the quoted USCIS rule text and source link. If a `filing_date` is passed, it may return which quoted rule's date range contains that date, labelled as the rule text, with the disclaimer that it is not legal advice and does not decide eligibility. Missing or invalid dates return HTTP 400 with the rule text.

Do not offer an endpoint that tells a caller whether a person qualifies for 65/20 or an English exception.
