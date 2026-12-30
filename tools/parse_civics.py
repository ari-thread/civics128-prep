#!/usr/bin/env python3
"""Parse the official USCIS 2025 civics Q&A PDF text (pdftotext -raw) into JSON."""
import json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PDF = ROOT / "sources" / "2025-Civics-Test-128-Questions-and-Answers.pdf"
raw = subprocess.run(["pdftotext", "-raw", str(PDF), "-"], capture_output=True, text=True, check=True).stdout
lines = [l.rstrip() for l in raw.splitlines()]

SECTIONS = {
    "AMERICAN GOVERNMENT": "American Government",
    "AMERICAN HISTORY": "American History",
    "SYMBOLS AND HOLIDAYS": "Symbols and Holidays",
}
questions = []
section = sub = None
cur = None
started = False
for line in lines:
    s = line.strip()
    if not s:
        continue
    if s in SECTIONS:
        section = SECTIONS[s]; started = True; continue
    m = re.match(r"^([ABC]): (.+)$", s)
    if m and started:
        sub = m.group(2).strip(); continue
    if not started:
        continue
    if re.match(r"^\d+ of 19\b", s) or s == "uscis.gov/citizenship":
        continue
    m = re.match(r"^(\d+)\.\s+(.*)$", s)
    if m and (cur is None or int(m.group(1)) == cur["number"] + 1):
        q = m.group(2).strip()
        star = q.endswith("*")
        if star:
            q = q[:-1].strip()
        cur = {"number": int(m.group(1)), "section": section, "subsection": sub,
               "question": q, "special6520": star, "answers": []}
        questions.append(cur)
        continue
    if s.startswith("•"):
        cur["answers"].append(s[1:].strip())
        continue
    if s.startswith("For a complete list of tribes"):
        cur["note"] = s
        continue
    # continuation of a wrapped answer or question
    if cur is None:
        continue
    if cur["answers"]:
        cur["answers"][-1] += " " + s
    else:
        q = cur["question"] + " " + s
        if q.endswith("*"):
            cur["special6520"] = True
            q = q[:-1].strip()
        cur["question"] = q

for q in questions:
    q["answers"] = [re.sub(r"\s+", " ", a).strip() for a in q["answers"]]
    q["question"] = re.sub(r"\s+", " ", q["question"]).strip()

nums = [q["number"] for q in questions]
assert nums == list(range(1, 129)), nums
assert all(q["answers"] for q in questions)
stars = [q["number"] for q in questions if q["special6520"]]
print("questions", len(questions), "asterisk", len(stars), stars)
print("answers total", sum(len(q["answers"]) for q in questions))
(ROOT / "sources" / "parsed_civics_2025.json").write_text(json.dumps(questions, indent=1, ensure_ascii=False) + "\n")
