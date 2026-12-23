"""The Circuit Analysis course: one lesson per chapter of src/data/chapters.json,
written to src/data/courses/circuits.json.

A lesson is a chain of small steps: an idea in a few sentences with a picture,
then something to do with it (a check with instant feedback), then the next
idea; worked examples are revealed one line at a time. Every lesson opens with
something the student can already do, and the numbers in every check are
worked out here, never typed.

Run from tools/course:  python3 circuits.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "bank"))

from common import fmt  # noqa: E402
from fig import ACCENT, Fig, figure  # noqa: E402

OUT = ROOT / "src" / "data" / "courses" / "circuits.json"


# ------------------------------------------------------------------ step helpers
def idea(text: str, title: str | None = None, fig: dict | None = None) -> dict:
    step: dict = {"kind": "idea", "text": text}
    if title:
        step["title"] = title
    if fig:
        step["figure"] = fig
    return step


def example(title: str, problem: str, lines: list[str], answer: str, fig: dict | None = None) -> dict:
    step: dict = {"kind": "example", "title": title, "problem": problem, "lines": lines, "answer": answer}
    if fig:
        step["figure"] = fig
    return step


def check(prompt: str, options: list[str], answer: int, explanation: str, hint: str | None = None, fig: dict | None = None) -> dict:
    assert 0 <= answer < len(options) and 2 <= len(options) <= 4, prompt
    assert len(set(options)) == len(options), f"duplicate options in: {prompt}"
    step: dict = {"kind": "check", "prompt": prompt, "options": options, "answer": answer, "explanation": explanation}
    if hint:
        step["hint"] = hint
    if fig:
        step["figure"] = fig
    return step


def recap(items: list[str], title: str = "Keep these") -> dict:
    return {"kind": "recap", "title": title, "items": items}


# ------------------------------------------------------------------ figures for chapter 1
def fig_simple_loop(v: float, r: float) -> dict:
    """A battery and one resistor in a loop, current arrow along the top."""
    f = Fig(280, 160)
    f.vsource(60, 120, 60, 40, label=f"{fmt(v, 'V')}", side=1)
    f.wire(60, 40, 220, 40)
    f.resistor(220, 40, 220, 120, label=f"{fmt(r, 'Ω')}", side=-1)
    f.wire(220, 120, 60, 120)
    f.ilabel(100, 40, 180, 40, "I")
    return figure(f, f"A {fmt(v, 'V')} source in a loop with a single {fmt(r, 'Ω')} resistor; the current I flows clockwise.")


def fig_node(i_in: float, i_up: float) -> dict:
    """One node: a current comes in from the left, part leaves upward, the rest leaves to the right."""
    f = Fig(300, 150)
    f.wire(30, 100, 150, 100)
    f.wire(150, 100, 270, 100)
    f.wire(150, 100, 150, 25)
    f.dot(150, 100)
    f.ilabel(50, 100, 130, 100, f"{fmt(i_in, 'A')}")
    f.markers = True
    f.add(f'<line x1="150" y1="78" x2="150" y2="48" stroke="{ACCENT}" stroke-width="2" marker-end="url(#arrow-accent)"/>')
    f.text(162, 64, f"{fmt(i_up, 'A')}", anchor="start", color=ACCENT, weight="bold")
    f.ilabel(170, 100, 250, 100, "I = ?")
    return figure(f, f"A node with {fmt(i_in, 'A')} flowing in from the left, {fmt(i_up, 'A')} leaving upward and an unknown current I leaving to the right.")


def fig_two_resistor_loop(v: float, r1: float, r2: float, show_polarity: bool) -> dict:
    """A source with two series resistors; optional + and − marks on the resistors."""
    f = Fig(300, 170)
    f.vsource(60, 130, 60, 40, label=f"{fmt(v, 'V')}", side=1)
    f.resistor(60, 40, 170, 40, label=f"{fmt(r1, 'Ω')}", side=1)
    f.wire(170, 40, 240, 40)
    f.resistor(240, 40, 240, 130, label=f"{fmt(r2, 'Ω')}", side=-1)
    f.wire(240, 130, 60, 130)
    f.ilabel(185, 40, 230, 40, "I", offset=14)
    if show_polarity:
        f.vlabel(80, 40, 150, 40, "V₁", side=-1, offset=16)
        f.vlabel(240, 55, 240, 115, "V₂", side=1, offset=18)
    return figure(
        f,
        f"A {fmt(v, 'V')} source with {fmt(r1, 'Ω')} and {fmt(r2, 'Ω')} resistors in a single loop; the current I flows clockwise"
        + (", with + and − marks showing the voltage across each resistor." if show_polarity else "."),
    )


def fig_opposing(v1: float, v2: float, r: float) -> dict:
    """Two sources in one loop, the second turned against the first, with one resistor."""
    f = Fig(300, 170)
    f.vsource(60, 130, 60, 40, label=f"{fmt(v1, 'V')}", side=1)
    f.wire(60, 40, 240, 40)
    f.resistor(240, 40, 240, 130, label=f"{fmt(r, 'Ω')}", side=-1)
    f.vsource(240, 130, 150, 130, label=f"{fmt(v2, 'V')}", plus="start", side=-1)
    f.wire(150, 130, 60, 130)
    f.ilabel(110, 40, 190, 40, "I")
    return figure(f, f"A loop with a {fmt(v1, 'V')} source on the left, a {fmt(r, 'Ω')} resistor on the right and a {fmt(v2, 'V')} source in the bottom branch whose + terminal faces the resistor, so it opposes the {fmt(v1, 'V')} source.")


# ------------------------------------------------------------------ chapter 1: Ohm's and Kirchhoff's laws
def chapter_laws() -> dict:
    steps: list[dict] = []

    # 1. the idea of a circuit and Ohm's law
    v0, r0 = 9, 3
    steps.append(
        idea(
            "A circuit is a closed path. The source pushes charge around it, the resistor resists, and the result is a current. "
            "Ohm's law says how much: the current is the voltage divided by the resistance, I = V/R. "
            "Push harder and more flows; resist more and less flows.",
            title="What a circuit does",
            fig=fig_simple_loop(v0, r0),
        )
    )
    i0 = v0 / r0
    steps.append(
        check(
            f"In the loop above, the {fmt(v0, 'V')} source drives the {fmt(r0, 'Ω')} resistor. The current I is:",
            [fmt(i0, "A"), fmt(v0 * r0, "A"), fmt(r0 / v0, "A"), fmt(v0 + r0, "A")],
            0,
            f"I = V/R = {v0}/{r0} = {fmt(i0, 'A')}. Multiplying gives {fmt(v0 * r0, 'A')}, which has the wrong units; the division is the whole law.",
            hint="I = V/R: divide the volts by the ohms.",
        )
    )

    # 2. Ohm's law three ways, and power
    r1, i1 = 100, 0.2
    v1 = i1 * r1
    p1 = v1 * i1
    steps.append(
        idea(
            "The same law rearranges to whatever you are missing: V = IR, I = V/R, R = V/I. "
            "Power is the rate at which the resistor turns electrical energy into heat: P = VI, and with Ohm's law that is also P = I²R or P = V²/R. "
            "Pick the form that uses the two things you know.",
            title="Ohm's law three ways, plus power",
        )
    )
    steps.append(
        check(
            f"A {fmt(r1, 'Ω')} resistor carries {fmt(i1, 'A')}. The voltage across it and the power it dissipates are:",
            [f"{fmt(v1, 'V')} and {fmt(p1, 'W')}", f"{fmt(r1 / i1, 'V')} and {fmt(p1, 'W')}", f"{fmt(v1, 'V')} and {fmt(v1 * r1, 'W')}", f"{fmt(v1, 'V')} and {fmt(r1, 'W')}"],
            0,
            f"V = IR = {i1} × {r1} = {fmt(v1, 'V')}, and P = I²R = {i1}² × {r1} = {fmt(p1, 'W')} (or VI = {fmt(v1)} × {i1}, the same). Dividing R by I gives {fmt(r1 / i1)}, which is not a voltage, and {fmt(r1, 'W')} is the resistance mislabelled as a power.",
            hint="V = IR first, then P = I²R.",
        )
    )

    # 3. KCL
    i_in, i_up = 5, 2
    i_right = i_in - i_up
    steps.append(
        idea(
            "Charge is never created or lost at a junction, so whatever current flows into a node must flow out of it. "
            "That is Kirchhoff's current law, KCL: sum of currents in = sum of currents out. "
            "Think of water pipes meeting at a joint: what arrives has to leave.",
            title="Kirchhoff's current law",
            fig=fig_node(i_in, i_up),
        )
    )
    steps.append(
        check(
            f"At the node above, {fmt(i_in, 'A')} arrives and {fmt(i_up, 'A')} leaves upward. The current I leaving to the right is:",
            [fmt(i_right, "A"), fmt(i_in + i_up, "A"), fmt(i_in, "A"), fmt(i_up, "A")],
            0,
            f"In = out: {i_in} = {i_up} + I, so I = {fmt(i_right, 'A')}. Adding the two gives {fmt(i_in + i_up, 'A')}, which would mean current appeared from nowhere.",
            hint="What comes in must go out: 5 = 2 + I.",
        )
    )

    # 4. KVL
    vs, ra, rb = 12, 2, 4
    i2 = vs / (ra + rb)
    va, vb = i2 * ra, i2 * rb
    steps.append(
        idea(
            "Go once around any closed loop and you come back to the voltage you started from, so the rises must equal the drops. "
            "That is Kirchhoff's voltage law, KVL. "
            "A source is a rise when you pass it from − to +; a resistor is a drop when you pass it in the direction of the current, "
            "and the drop is IR. So in the loop shown, {} = V₁ + V₂.".format(fmt(vs, "V")),
            title="Kirchhoff's voltage law",
            fig=fig_two_resistor_loop(vs, ra, rb, show_polarity=True),
        )
    )
    steps.append(
        example(
            "Walk the loop",
            f"Find the current I and the voltages V₁ and V₂ in the loop above ({fmt(vs, 'V')} source, {fmt(ra, 'Ω')} and {fmt(rb, 'Ω')} in series).",
            [
                f"One loop, one current: the same I flows through both resistors, so they add up to {ra} + {rb} = {fmt(ra + rb, 'Ω')}.",
                f"Ohm's law on the whole loop: I = {vs}/{ra + rb} = {fmt(i2, 'A')}.",
                f"Each drop is IR: V₁ = {fmt(i2)} × {ra} = {fmt(va, 'V')} and V₂ = {fmt(i2)} × {rb} = {fmt(vb, 'V')}.",
                f"KVL check: {fmt(va)} + {fmt(vb)} = {fmt(vs, 'V')}, the rise. The bigger resistor takes the bigger share of the voltage.",
            ],
            f"I = {fmt(i2, 'A')}, V₁ = {fmt(va, 'V')}, V₂ = {fmt(vb, 'V')}",
        )
    )
    rc = 6
    i3 = vs / (ra + rc)
    vc = i3 * rc
    steps.append(
        check(
            f"Now replace the {fmt(rb, 'Ω')} with {fmt(rc, 'Ω')} (the {fmt(ra, 'Ω')} and the {fmt(vs, 'V')} stay). The voltage across the {fmt(rc, 'Ω')} is:",
            [fmt(vc, "V"), fmt(vs, "V"), fmt(i3 * ra, "V"), fmt(rc, "V")],
            0,
            f"I = {vs}/({ra} + {rc}) = {fmt(i3, 'A')}, so V = {fmt(i3)} × {rc} = {fmt(vc, 'V')}; the {fmt(ra, 'Ω')} takes the other {fmt(i3 * ra, 'V')}. "
            f"The option {fmt(vs, 'V')} puts the whole source across one resistor; {fmt(i3 * ra, 'V')} is the other resistor's share; {fmt(rc, 'V')} is the resistance read as a voltage.",
            hint="New total resistance, new current, then IR for the 6 Ω.",
        )
    )

    # 5. opposing sources
    vp, vq, rt = 24, 6, 12
    i4 = (vp - vq) / rt
    steps.append(
        idea(
            "Two sources in one loop either help or fight each other. Walk the loop: a source you pass from − to + is a rise, "
            "from + to − a drop. Helping sources add; opposing sources subtract, and the net voltage drives the current through the total resistance. "
            "In the loop shown the {} source's + terminal faces the resistor, so it pushes against the {} source.".format(fmt(vq, "V"), fmt(vp, "V")),
            title="Two sources in a loop",
            fig=fig_opposing(vp, vq, rt),
        )
    )
    steps.append(
        check(
            f"In the loop above, the {fmt(vq, 'V')} source opposes the {fmt(vp, 'V')} source, and the resistor is {fmt(rt, 'Ω')}. The current is:",
            [fmt(i4, "A"), fmt((vp + vq) / rt, "A"), fmt(vp / rt, "A"), fmt(vq / rt, "A")],
            0,
            f"Net voltage {vp} − {vq} = {fmt(vp - vq, 'V')}, so I = {fmt(vp - vq)}/{rt} = {fmt(i4, 'A')}. "
            f"Adding the sources gives {fmt((vp + vq) / rt, 'A')}; ignoring the {fmt(vq, 'V')} gives {fmt(vp / rt, 'A')}. Both are classic exam traps.",
            hint="Opposing sources subtract: 24 − 6 first.",
        )
    )

    # 6. traps
    steps.append(
        idea(
            "Three slips cost most marks here. Putting the whole source voltage across one resistor (the voltage is shared: each gets IR). "
            "Adding sources that oppose (walk the loop and watch the + and − signs). "
            "And mixing up a voltage with a power: 9 V across a resistor is not 9 W; power needs I as well.",
            title="Where people slip",
        )
    )

    steps.append(
        recap(
            [
                "Ohm's law: V = IR, I = V/R, R = V/I.",
                "Power: P = VI = I²R = V²/R.",
                "KCL: at any node, current in = current out.",
                "KVL: around any loop, rises = drops; a resistor drops IR in the direction of the current.",
                "Sources in a loop: helping sources add, opposing sources subtract.",
            ]
        )
    )

    return {
        "area": "circuits",
        "chapter": "laws",
        "goal": "Use Ohm's law and Kirchhoff's two laws to find any current or voltage in a single loop.",
        "minutes": 6,
        "steps": steps,
    }


def main() -> None:
    course = {"area": "circuits", "lessons": {"laws": chapter_laws()}}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(course, ensure_ascii=False, indent=2) + "\n")
    n = sum(len(l["steps"]) for l in course["lessons"].values())
    print(f"wrote {OUT.relative_to(ROOT)}: {len(course['lessons'])} lesson(s), {n} steps")


if __name__ == "__main__":
    main()
