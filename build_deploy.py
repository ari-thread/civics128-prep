#!/usr/bin/env python3
"""Create deploy/ with only the files meant for public hosting (allow-list)."""
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "deploy"
FILES = [
    "index.html", "128-civics-questions-study-guide.html", "2025-civics-practice-test.html",
    "2025-vs-2008-civics-test.html", "65-20-civics-exemption-guide.html", "current-officials-2026-2027.html",
    "naturalization-interview-checklist.html", "sources.html", "404.html", "unlock.html", "unlock.js",
    "civics-practice-by-topic.html", "printable-civics-flashcards.html", "how-to-study-for-the-2025-civics-test.html",
    "civics-test-in-your-language.html", "failed-civics-test-second-interview.html", "naturalization-reading-writing-vocabulary.html",
    "civics-questions-with-more-than-one-answer.html", "topic-practice.js", "printables.js",
    "styles.css", "app.js", "filing.js", "config.js", "questions.js", "license.js", "sw.js",
    "robots.txt", "sitemap.xml", "llms.txt", "manifest.webmanifest", "favicon.svg", "og-image.png",
    "google9a39828cd19982e6.html",
]
FILES += [p.name for p in ROOT.glob("*.txt") if len(p.stem) == 32 and all(c in "0123456789abcdef" for c in p.stem)]

if OUT.exists():
    shutil.rmtree(OUT)
OUT.mkdir()
for name in FILES:
    src = ROOT / name
    if not src.is_file():
        raise SystemExit(f"missing {name}")
    shutil.copy2(src, OUT / name)
for p in OUT.rglob("*"):
    if p.is_file() and "{{ORIGIN}}" in p.read_text(errors="ignore"):
        raise SystemExit(f"unreplaced origin placeholder in {p.name}")
print("deploy/ built with", len(FILES), "files")
