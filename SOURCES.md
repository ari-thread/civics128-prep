# Sources

Retrieved December 30, 2026. The parsed text and official PDFs are in `sources/` (not deployed). Saved web pages are kept locally and are not in this repo.

- USCIS, 128 Civics Questions and Answers (2025 version), M-1778 (09/25): https://www.uscis.gov/sites/default/files/document/questions-and-answers/2025-Civics-Test-128-Questions-and-Answers.pdf (SHA-256 f280608c0fb6dc1eba344b4746a7ba52d02fe411fba30cedd4371819f0abe11c)
- USCIS, 2025 Civics Test: https://www.uscis.gov/citizenship-resource-center/naturalization-test-and-study-resources/2025-civics-test
- USCIS Policy Manual, Volume 12, Part E, Chapter 2: https://www.uscis.gov/policy-manual/volume-12-part-e-chapter-2
- USCIS Policy Alert PA-2025-24, October 20, 2025: https://www.uscis.gov/sites/default/files/document/policy-manual-updates/20251020-CivicsTest.pdf
- USCIS, Check for Test Updates: https://www.uscis.gov/citizenship/find-study-materials-and-resources/check-for-test-updates
- USCIS, Study for the Test: https://www.uscis.gov/citizenship/find-study-materials-and-resources/study-for-the-test
- USCIS Website Policies (reuse): https://www.uscis.gov/website-policies
- National Archives, Amendments 11-27 (20th Amendment): https://www.archives.gov/founding-docs/amendments-11-27

Reuse: U.S. government works are public domain (17 U.S.C. 105). USCIS says information on its website "is considered public information and may be distributed or copied." No USCIS or DHS seals or logos are used.

Parsing: `tools/parse_civics.py` reads `pdftotext -raw` output of the official PDF and writes `sources/parsed_civics_2025.json`. `tools/build_questions.py` writes `questions.js`. `test_civics128.py` compares the site data with the parsed source and with `pdftotext -layout` output.
