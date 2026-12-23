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


def story(title: str, text: str, when: str | None = None, fig: dict | None = None) -> dict:
    step: dict = {"kind": "story", "title": title, "text": text}
    if when:
        step["when"] = when
    if fig:
        step["figure"] = fig
    return step


def sim(sim_id: str, title: str, text: str) -> dict:
    return {"kind": "sim", "sim": sim_id, "title": title, "text": text}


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

    # --- 1. the story, and what current really is
    steps.append(
        story(
            "A schoolteacher with homemade wires",
            "Georg Ohm taught maths at a school in Cologne. In the 1820s he wound his own wires, powered them from a stack of metals "
            "(a thermocouple, because batteries drifted too much) and measured, length after length, how much current each one let through. "
            "He found something nobody expected to be so simple: double the push and you get double the flow; double the wire and you get half. "
            "His 1827 book was dismissed as a web of fantasies and he lost his job. Fourteen years later London's Royal Society gave him its highest medal, "
            "and today every resistance on Earth is measured in ohms.",
            when="1827",
        )
    )
    steps.append(
        idea(
            "Here is the picture to keep. A metal wire is full of electrons that can move, like a hose that is already full of water. "
            "The battery does not deliver electrons; it pushes on the ones already there, all the way round the loop, the way squeezing one end of a full hose moves water at the other end at once. "
            "That push is the voltage, V. The flow it causes is the current, I: how much charge passes a point each second. "
            "And the wire pushes back, because the moving electrons keep bumping into the atoms of the metal. That pushback is resistance, R. "
            "Ohm's discovery in one line: I = V/R.",
            title="Push, flow and pushback",
        )
    )
    steps.append(
        sim(
            "ohm",
            "Ohm's law",
            "Play with it. Drag the voltage up: a harder push, the charges speed up, the lamp brightens. Drag the resistance up: more bumping, slower flow, dimmer lamp. "
            "Switch the hum on and you can hear the current: the pitch is the flow. Find a setting that gives exactly 2 A, then find a second one.",
        )
    )
    v0, r0 = 9, 3
    i0 = v0 / r0
    steps.append(
        check(
            f"Set the playground to {fmt(v0, 'V')} and {fmt(r0, 'Ω')}, or just reason it out. The current is:",
            [fmt(i0, "A"), fmt(v0 * r0, "A"), fmt(r0 / v0, "A"), fmt(v0 + r0, "A")],
            0,
            f"I = V/R = {v0}/{r0} = {fmt(i0, 'A')}. Multiplying would give {fmt(v0 * r0, 'A')}: more resistance can never mean more current, so a product cannot be right. The division is the whole law.",
            hint="More resistance, less flow: that means divide.",
        )
    )

    # --- 2. where the heat comes from: power
    r1, i1 = 100, 0.2
    v1 = i1 * r1
    p1 = v1 * i1
    steps.append(
        idea(
            "Why does a resistor get warm? Every electron that bumps into an atom hands over a little energy, and the atoms jiggle harder: that jiggling is heat. "
            "The battery gives each coulomb of charge V joules of energy (that is what a volt is, a joule per coulomb), and I coulombs pass every second, "
            "so the energy turned into heat each second is P = VI watts. Swap in Ohm's law and you get the two forms the exam loves: P = I²R and P = V²/R. "
            "A toaster is just a resistor chosen so that P comes out at about a kilowatt.",
            title="Where the heat comes from",
        )
    )
    steps.append(
        check(
            f"A {fmt(r1, 'Ω')} resistor carries {fmt(i1, 'A')}. The voltage across it and the heat it gives off are:",
            [f"{fmt(v1, 'V')} and {fmt(p1, 'W')}", f"{fmt(r1 / i1, 'V')} and {fmt(p1, 'W')}", f"{fmt(v1, 'V')} and {fmt(v1 * r1, 'W')}", f"{fmt(v1, 'V')} and {fmt(r1, 'W')}"],
            0,
            f"V = IR = {i1} × {r1} = {fmt(v1, 'V')}, and P = I²R = {i1}² × {r1} = {fmt(p1, 'W')}, the same as VI = {fmt(v1)} × {i1}. "
            f"Dividing R by I gives {fmt(r1 / i1)}, which is not a voltage, and {fmt(r1, 'W')} is the resistance mislabelled as a power.",
            hint="V = IR first, then P = I²R.",
        )
    )

    # --- 3. Kirchhoff and the junction
    steps.append(
        story(
            "A student's exercise that became the law",
            "Gustav Kirchhoff was a 21-year-old student in Königsberg when his professor set him a problem about currents in a network of wires. "
            "Ohm's law handles one wire; what about a tangle of them? Kirchhoff's answer, published in 1845, was two rules that are really two things physics never breaks: "
            "charge is never created or lost, and energy is never created or lost. Every circuit method you will ever use, node analysis, mesh analysis, Thevenin, "
            "is those two rules wearing different clothes.",
            when="1845",
        )
    )
    i_in, i_up = 5, 2
    i_right = i_in - i_up
    steps.append(
        idea(
            "A junction is where wires meet. Charge cannot pile up there: if more arrived than left, the pile would push back instantly and stop the extra. "
            "So whatever flows into a node flows out of it, every moment, with nothing to spare. That is Kirchhoff's current law, KCL: in = out. "
            "Think of a pipe tee: the water that arrives has to leave, and if you know all the flows but one, the last one is decided for you.",
            title="Nothing piles up at a point",
        )
    )
    steps.append(
        sim(
            "kcl",
            "Kirchhoff's current law",
            "Change what comes in, and change how much takes the upward branch. Watch the third current: you never set it, it has no choice. "
            "The dots show it too: denser means more current, and the two outgoing streams always add up to the one coming in.",
        )
    )
    steps.append(
        check(
            f"At a junction, {fmt(i_in, 'A')} arrives and {fmt(i_up, 'A')} leaves upward. The current leaving to the right is:",
            [fmt(i_right, "A"), fmt(i_in + i_up, "A"), fmt(i_in, "A"), fmt(i_up, "A")],
            0,
            f"In = out: {i_in} = {i_up} + I, so I = {fmt(i_right, 'A')}. Adding the two gives {fmt(i_in + i_up, 'A')}, which would mean charge appeared from nowhere at the junction.",
            hint="What comes in must go out: 5 = 2 + I.",
        )
    )

    # --- 4. the loop: energy comes back to zero
    vs, ra, rb = 12, 2, 4
    i2 = vs / (ra + rb)
    va, vb = i2 * ra, i2 * rb
    steps.append(
        idea(
            "Now follow one coulomb of charge all the way round a loop. The battery lifts it: + 12 joules. The first resistor takes some back as heat, the second takes the rest, "
            "and when the charge arrives back where it started it must have exactly the energy it started with, or energy would have appeared from nowhere. "
            "So the lift equals the drops: that is Kirchhoff's voltage law, KVL. Picture a staircase that goes up through the battery and down through each resistor, "
            "and always comes back to the ground floor. Each resistor's drop is IR, Ohm's law again.",
            title="Round the loop and back to zero",
            fig=fig_two_resistor_loop(vs, ra, rb, show_polarity=True),
        )
    )
    steps.append(
        sim(
            "kvl",
            "Kirchhoff's voltage law",
            "Take the charge for a walk. Each step passes one element; the bar on the right is how high the charge is. "
            "Watch it climb through the battery and come down through the resistors, and notice where it ends.",
        )
    )
    steps.append(
        example(
            "Walk the loop with numbers",
            f"Find the current I and the voltages V₁ and V₂ in the loop above ({fmt(vs, 'V')} source, {fmt(ra, 'Ω')} and {fmt(rb, 'Ω')} in series).",
            [
                f"One loop means one current: the same I flows through both resistors, so the battery sees them as one, {ra} + {rb} = {fmt(ra + rb, 'Ω')}.",
                f"Ohm's law on the whole loop: I = {vs}/{ra + rb} = {fmt(i2, 'A')}.",
                f"Each drop is IR: V₁ = {fmt(i2)} × {ra} = {fmt(va, 'V')} and V₂ = {fmt(i2)} × {rb} = {fmt(vb, 'V')}.",
                f"Back to zero: {fmt(va)} + {fmt(vb)} = {fmt(vs, 'V')}, the lift. The bigger resistor takes the bigger share of the voltage, because the same current meets more pushback there.",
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
            f"I = {vs}/({ra} + {rc}) = {fmt(i3, 'A')}, so V = {fmt(i3)} × {rc} = {fmt(vc, 'V')}; the {fmt(ra, 'Ω')} takes the other {fmt(i3 * ra, 'V')}, and {fmt(vc)} + {fmt(i3 * ra)} = {vs}. "
            f"The option {fmt(vs, 'V')} puts the whole lift across one resistor; {fmt(i3 * ra, 'V')} is the other resistor's share; {fmt(rc, 'V')} is the resistance read as a voltage.",
            hint="New total resistance, new current, then IR for the 6 Ω.",
        )
    )

    # --- 5. two sources
    vp, vq, rt = 24, 6, 12
    i4 = (vp - vq) / rt
    steps.append(
        idea(
            "What if a loop has two batteries? Walk it the same way. A battery you pass from − to + lifts the charge; one you pass from + to − pulls it down, "
            "like a second staircase built the wrong way round. Batteries that lift together add; batteries that fight subtract, and only the net lift drives the current. "
            "In the loop shown, the {} source has its + terminal facing the resistor, so a charge going round meets it the wrong way: it is fighting the {} source. "
            "This is how a charger works, by the way: the charger's voltage opposes the battery's, and current is forced in backwards.".format(fmt(vq, "V"), fmt(vp, "V")),
            title="When batteries fight",
            fig=fig_opposing(vp, vq, rt),
        )
    )
    steps.append(
        check(
            f"In the loop above, the {fmt(vq, 'V')} source opposes the {fmt(vp, 'V')} source, and the resistor is {fmt(rt, 'Ω')}. The current is:",
            [fmt(i4, "A"), fmt((vp + vq) / rt, "A"), fmt(vp / rt, "A"), fmt(vq / rt, "A")],
            0,
            f"Net lift {vp} − {vq} = {fmt(vp - vq, 'V')}, so I = {fmt(vp - vq)}/{rt} = {fmt(i4, 'A')}. "
            f"Adding the sources gives {fmt((vp + vq) / rt, 'A')}; ignoring the {fmt(vq, 'V')} gives {fmt(vp / rt, 'A')}. Both are classic exam traps, and both come from not walking the loop.",
            hint="Opposing sources subtract: 24 − 6 first.",
        )
    )

    # --- 6. traps and recap
    steps.append(
        idea(
            "Three slips cost most marks here. Putting the whole battery voltage across one resistor: the lift is shared, each resistor gets IR. "
            "Adding sources that fight: walk the loop and read the + and − signs as you pass each one. "
            "And confusing a voltage with a power: 9 V across a resistor is not 9 W; a power needs the current too. "
            "If you ever feel lost in a circuit, come back to the two questions this chapter is built on: where does the charge go, and where does the energy go?",
            title="Where people slip",
        )
    )
    steps.append(
        recap(
            [
                "Voltage is the push (joules per coulomb), current is the flow (coulombs per second), resistance is the pushback: I = V/R.",
                "Heat in a resistor: P = VI = I²R = V²/R.",
                "KCL: charge never piles up, so at any node, current in = current out.",
                "KVL: energy comes back to zero, so around any loop, lifts = drops, and a resistor drops IR in the direction of the current.",
                "Two sources: lifting together they add, fighting they subtract.",
            ]
        )
    )

    return {
        "area": "circuits",
        "chapter": "laws",
        "goal": "Know where Ohm's law and Kirchhoff's two laws come from, and use them to find any current or voltage in a single loop.",
        "minutes": 8,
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
