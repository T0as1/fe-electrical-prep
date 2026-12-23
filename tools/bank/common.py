"""Shared helpers for the question generators in tools/bank.

Every numeric question is built here from its parameters: the answer and the
tempting wrong answers are computed, never typed, so the arithmetic in the
bank is checked by construction. The prose of each question is still written
by hand, one question at a time.

Usage from a generator:

    from common import Q, fmt, numeric_options, write_batch
"""
from __future__ import annotations

import json
import math
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BANK = ROOT / "src" / "data" / "bank" / "questions.json"
AREAS = json.loads((ROOT / "src" / "data" / "areas.json").read_text())
AREA_IDS = {a["id"] for a in AREAS}


def fmt(x: float, unit: str = "", sig: int = 3) -> str:
    """Format a number to `sig` significant figures the way exam options read.

    1416.2 -> "1,416", 45.12 -> "45.1", 7.2 -> "7.20"->"7.2", 0.0667 -> "0.0667".
    Trailing zeros after the decimal point are dropped, so 2.40 reads "2.4".
    """
    if x == 0:
        s = "0"
    else:
        digits = sig - int(math.floor(math.log10(abs(x)))) - 1
        if digits <= 0:
            s = f"{round(x, digits):,.0f}"
        else:
            s = f"{x:,.{digits}f}"
            if "." in s:
                s = s.rstrip("0").rstrip(".")
    s = s.replace("-", "−")
    if unit in ("%", "°"):
        return f"{s}{unit}"
    return f"{s} {unit}".strip()


@dataclass
class Q:
    id: str
    area: str
    topic: str
    stem: str
    options: list[str]
    answer: int
    explanation: str
    handbook: str
    difficulty: int = 2
    status: str = "draft"
    figure: dict | None = None

    def check(self) -> None:
        assert self.area in AREA_IDS, self.id
        assert self.id.split("-")[0] == self.area, self.id
        assert len(self.options) == 4, self.id
        assert len({o.strip() for o in self.options}) == 4, (self.id, self.options)
        assert self.answer in (0, 1, 2, 3), self.id
        assert self.difficulty in (1, 2, 3), self.id
        assert "ncees" not in (self.stem + self.explanation + " ".join(self.options)).lower(), self.id
        assert len(self.explanation) >= 40, self.id


def numeric_options(correct: float, wrong: list[float], unit: str = "", sig: int = 3) -> tuple[list[str], int]:
    """Four options in ascending order; returns (options, index of the correct one).

    Raises if two options would print the same, so distractors that collapse
    onto the answer after rounding are caught here rather than by a student.
    """
    assert len(wrong) == 3, wrong
    values = sorted([correct, *wrong])
    options = [fmt(v, unit, sig) for v in values]
    assert len(set(options)) == 4, (correct, wrong, options)
    return options, values.index(correct)


def record(q: Q) -> dict:
    r = {
        "id": q.id,
        "area": q.area,
        "topic": q.topic,
        "stem": q.stem,
    }
    if q.figure:
        r["figure"] = q.figure
    r.update({
        "options": q.options,
        "answer": q.answer,
        "explanation": q.explanation,
        "handbook": q.handbook,
        "difficulty": q.difficulty,
        "status": q.status,
    })
    return r


def drop_questions(ids: list[str]) -> None:
    """Remove questions by id (for re-running a generator before launch; never for published ids)."""
    bank = json.loads(BANK.read_text())
    wanted = set(ids)
    bank["questions"] = [q for q in bank["questions"] if q["id"] not in wanted]
    BANK.write_text(json.dumps(bank, ensure_ascii=False, indent=2) + "\n")


def replace_questions(questions: list[Q]) -> None:
    """Overwrite questions that already exist (same id), keeping their place in the bank."""
    for q in questions:
        q.check()
    bank = json.loads(BANK.read_text())
    index = {q["id"]: i for i, q in enumerate(bank["questions"])}
    missing = [q.id for q in questions if q.id not in index]
    assert not missing, f"not in the bank: {missing}"
    for q in questions:
        bank["questions"][index[q.id]] = record(q)
    BANK.write_text(json.dumps(bank, ensure_ascii=False, indent=2) + "\n")
    print(f"replaced {len(questions)} questions")


def write_batch(questions: list[Q]) -> None:
    """Append the batch to questions.json, refusing duplicate ids."""
    for q in questions:
        q.check()
    bank = json.loads(BANK.read_text())
    existing = {q["id"] for q in bank["questions"]}
    new = [q for q in questions if q.id not in existing]
    dupes = [q.id for q in questions if q.id in existing]
    if dupes:
        print(f"skipping {len(dupes)} already in the bank: {', '.join(dupes)}", file=sys.stderr)
    bank["questions"].extend(record(q) for q in new)
    BANK.write_text(json.dumps(bank, ensure_ascii=False, indent=2) + "\n")
    print(f"added {len(new)} questions; bank now holds {len(bank['questions'])}")


def deg(rad: float) -> float:
    return math.degrees(rad)


def polar(z: complex) -> tuple[float, float]:
    """Magnitude and angle in degrees of a complex number."""
    return abs(z), math.degrees(math.atan2(z.imag, z.real))


def rect(mag: float, angle_deg: float) -> complex:
    return complex(mag * math.cos(math.radians(angle_deg)), mag * math.sin(math.radians(angle_deg)))


def cfmt(z: complex, unit: str = "", sig: int = 3) -> str:
    """Rectangular form: 3 + j4 Ω."""
    re, im = z.real, z.imag
    sign = "+" if im >= 0 else "−"
    return f"{fmt(re, '', sig)} {sign} j{fmt(abs(im), '', sig)} {unit}".strip()


def pfmt(z: complex, unit: str = "", sig: int = 3) -> str:
    """Polar form: 5 ∠53.1° Ω."""
    mag, ang = polar(z)
    return f"{fmt(mag, '', sig)} ∠{fmt(ang, '', sig)}° {unit}".strip()


def money_options(correct: float, wrong: list[float]) -> tuple[list[str], int]:
    """Four dollar amounts in ascending order, formatted $1,234; returns (options, index)."""
    assert len(wrong) == 3, wrong
    values = sorted([correct, *wrong])

    def dollars(x: float) -> str:
        s = f"${abs(x):,.0f}"
        return f"−{s}" if x < 0 else s

    options = [dollars(v) for v in values]
    assert len(set(options)) == 4, (correct, wrong, options)
    return options, values.index(correct)
