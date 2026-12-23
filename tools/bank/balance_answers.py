"""Spread the position of the correct answer across A to D.

Numeric options are written in ascending order, so their answer position is
already random. Text options come out of the generators with the correct
answer first, which a student would learn to exploit. This script moves the
correct option of each such question to the letter that is least used so far,
keeping the other options in their order, and reports the distribution.

Explanations never refer to options by letter, only by their content, so a
rotation changes nothing in the prose. Questions whose options have a natural
order (numbers, hex values, big-O classes, OSI layers) are left alone.

Run from the repo root:  python3 tools/bank/balance_answers.py [--dry-run]
It prints the ids it changed; pass them to sheet_rows.py to refresh the sheet.
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BANK = ROOT / "src" / "data" / "bank" / "questions.json"

KEEP_ORDER_IDS = {"networks-006", "software-005", "digital-003", "digital-017", "math-022"}
ORDERED = re.compile(r"^(?:[−-]?[\d$]|O\(|0x|\(\d)")


def rotatable(q: dict) -> bool:
    if q["id"] in KEEP_ORDER_IDS:
        return False
    return not any(ORDERED.match(o.strip()) for o in q["options"])


def main(dry_run: bool) -> None:
    bank = json.loads(BANK.read_text())
    counts = Counter(q["answer"] for q in bank["questions"] if not rotatable(q))
    changed = []
    for q in bank["questions"]:
        if not rotatable(q):
            continue
        target = min(range(4), key=lambda i: (counts[i], i))
        if target != q["answer"]:
            opts = q["options"]
            correct = opts[q["answer"]]
            # Move the correct option to `target`, keeping the others in order.
            rest = [o for i, o in enumerate(opts) if i != q["answer"]]
            q["options"] = rest[:target] + [correct] + rest[target:]
            q["answer"] = target
            changed.append(q["id"])
        counts[target] += 1
    final = Counter(q["answer"] for q in bank["questions"])
    print("answer positions:", {"ABCD"[k]: final[k] for k in sorted(final)})
    print(f"{len(changed)} rotated:", " ".join(changed))
    if not dry_run:
        BANK.write_text(json.dumps(bank, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main("--dry-run" in sys.argv)
