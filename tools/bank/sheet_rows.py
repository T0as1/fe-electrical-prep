"""Print the review-sheet rows for a set of questions, as JSON, ready for a
writeCells edit on the review Sheet.

    python3 tools/bank/sheet_rows.py electronics-002 electronics-003 ...
    python3 tools/bank/sheet_rows.py --area electronics --from 2

Columns, in the sheet's order: id, area, your verdict, your note, question,
A, B, C, D, answer, explanation, handbook, topic, difficulty, figure (yes or
blank), open (a link to the question on the live site, where the figure shows).
Values that a spreadsheet would read as a number, a date or a formula get a
leading apostrophe so they stay text.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AREAS = {a["id"]: a for a in json.loads((ROOT / "src/data/areas.json").read_text())}
SHORT = {
    "math": "Mathematics", "prob": "Probability and Statistics", "ethics": "Ethics",
    "econ": "Engineering Economics", "materials": "Electrical Materials",
    "circuits": "Circuit Analysis", "linear": "Linear Systems", "signal": "Signal Processing",
    "electronics": "Electronics", "power": "Power Systems", "em": "Electromagnetics",
    "controls": "Control Systems", "comms": "Communications", "networks": "Computer Networks",
    "digital": "Digital Systems", "computer": "Computer Systems", "software": "Software Engineering",
}


def text(s) -> str:
    s = str(s)
    looks_like_number = re.fullmatch(r"[\d.,]+", s) is not None
    looks_like_date = re.fullmatch(r"\d{1,4}[/-]\d{1,2}([/-]\d{1,4})?", s) is not None
    if looks_like_number or looks_like_date or s[:1] in "=+-@":
        return "'" + s
    return s


def row(q: dict) -> list:
    a = AREAS[q["area"]]
    return [
        q["id"], f"{a['number']:02d} {SHORT[q['area']]}", None, None,
        text(q["stem"]), *[text(o) for o in q["options"]], "ABCD"[q["answer"]],
        text(q["explanation"]), text(q["handbook"]), q["topic"], q["difficulty"],
        "yes" if q.get("figure") else None,
        f"https://t0as1.github.io/fe-electrical-prep/question/{q['id']}",
    ]


def main(argv: list[str]) -> None:
    bank = json.loads((ROOT / "src/data/bank/questions.json").read_text())
    if argv[:1] == ["--area"]:
        area = argv[1]
        start = int(argv[3]) if argv[2:3] == ["--from"] else 1
        chosen = [q for q in bank["questions"] if q["area"] == area and int(q["id"].split("-")[1]) >= start]
    else:
        wanted = set(argv)
        chosen = [q for q in bank["questions"] if q["id"] in wanted]
    rows = [row(q) for q in chosen]
    print(f"{len(rows)} rows", file=sys.stderr)
    print(json.dumps(rows, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1:])
