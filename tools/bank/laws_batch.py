"""Five more questions for chapter 1 of Circuit Analysis (Ohm's and
Kirchhoff's laws), so the free chapter has a real practice set and a quiz
pool: two easy ones to start on, three at exam level. circuits-049 to 053.
Numbers computed here, never typed.

Run from tools/bank:  python3 laws_batch.py
"""
from common import Q, fmt, numeric_options, write_batch
from fig import Fig, figure

qs: list[Q] = []
HB_OHM = "Circuit Analysis, Ohm's law and power"
HB_KCL = "Circuit Analysis, Kirchhoff's current law"
HB_KVL = "Circuit Analysis, Kirchhoff's voltage law"


# circuits-049: Ohm's law and power from V and I (easy)
v, i = 240, 8
r = v / i
p = v * i
opts, ans = ["30 Ω and 1.92 kW", "30 Ω and 240 W", "1,920 Ω and 1.92 kW", "0.033 Ω and 30 W"], 0
qs.append(
    Q(
        "circuits-049",
        "circuits",
        "Ohm's law and power",
        f"An electric heater draws {fmt(i, 'A')} from a {fmt(v, 'V')} supply. Its resistance and the power it converts to heat are most nearly:",
        opts,
        ans,
        f"Ohm's law gives R = V/I = {v}/{i} = {fmt(r, 'Ω')}, and the power is P = VI = {v} × {i} = {fmt(p / 1000, 'kW')} (or I²R = {i}² × {fmt(r)} = {fmt(p, 'W')}, the same). "
        f"The option 1,920 Ω multiplies V by I where the resistance needs a division; 240 W reads the supply voltage as a power.",
        HB_OHM,
        difficulty=1,
    )
)

# circuits-050: KCL at a node with four branches (easy, figure)
i1, i2, i3 = 6, 2.5, 1.5
ix = i1 - i2 - i3
f = Fig(300, 170)
f.wire(30, 100, 150, 100)
f.wire(150, 100, 270, 100)
f.wire(150, 100, 150, 30)
f.wire(150, 100, 150, 160)
f.dot(150, 100)
f.ilabel(50, 100, 130, 100, f"{fmt(i1, 'A')}")
f.markers = True
f.add('<line x1="150" y1="78" x2="150" y2="48" stroke="#1F6FEB" stroke-width="2" marker-end="url(#arrow-accent)"/>')
f.text(162, 64, f"{fmt(i2, 'A')}", anchor="start", color="#1F6FEB", weight="bold")
f.add('<line x1="150" y1="122" x2="150" y2="152" stroke="#1F6FEB" stroke-width="2" marker-end="url(#arrow-accent)"/>')
f.text(162, 142, f"{fmt(i3, 'A')}", anchor="start", color="#1F6FEB", weight="bold")
f.ilabel(170, 100, 250, 100, "I_x")
opts, ans = numeric_options(ix, [i1 + i2 + i3, i1 - i2, i2 + i3], "A")
qs.append(
    Q(
        "circuits-050",
        "circuits",
        "Kirchhoff's current law",
        f"At the node shown, {fmt(i1, 'A')} flows in from the left, {fmt(i2, 'A')} leaves upward and {fmt(i3, 'A')} leaves downward. The current I_x leaving to the right is most nearly:",
        opts,
        ans,
        f"Kirchhoff's current law: what flows into a node flows out of it. {i1} = {i2} + {i3} + I_x, so I_x = {i1} − {i2} − {i3} = {fmt(ix, 'A')}. "
        f"The option {fmt(i1 + i2 + i3, 'A')} adds everything as if all four currents entered; {fmt(i1 - i2, 'A')} forgets the downward branch; {fmt(i2 + i3, 'A')} is what leaves through the two side branches, not through the right one.",
        HB_KCL,
        difficulty=1,
        figure=figure(f, f"A node with {fmt(i1, 'A')} entering from the left, {fmt(i2, 'A')} leaving upward, {fmt(i3, 'A')} leaving downward and an unknown current I_x leaving to the right."),
    )
)

# circuits-051: KVL, three resistors in one loop, voltage across one (exam level, figure)
vs, ra, rb, rc = 36, 3, 5, 10
it = vs / (ra + rb + rc)
vb = it * rb
f = Fig(320, 180)
f.vsource(60, 140, 60, 40, label=f"{fmt(vs, 'V')}", side=1)
f.resistor(60, 40, 150, 40, label=f"{fmt(ra, 'Ω')}", side=1)
f.resistor(150, 40, 250, 40, label=f"{fmt(rb, 'Ω')}", side=1)
f.resistor(250, 40, 250, 140, label=f"{fmt(rc, 'Ω')}", side=-1)
f.wire(250, 140, 60, 140)
f.vlabel(165, 40, 235, 40, "V_b", side=-1, offset=16)
opts, ans = numeric_options(vb, [vs * rb / (ra + rc), vs, it * rc], "V")
qs.append(
    Q(
        "circuits-051",
        "circuits",
        "Kirchhoff's voltage law",
        f"For the loop shown, the voltage V_b across the {fmt(rb, 'Ω')} resistor is most nearly:",
        opts,
        ans,
        f"One loop, one current: I = {vs}/({ra} + {rb} + {rc}) = {vs}/{ra + rb + rc} = {fmt(it, 'A')}. Each resistor drops IR, so V_b = {fmt(it)} × {rb} = {fmt(vb, 'V')}; the {fmt(ra, 'Ω')} drops {fmt(it * ra, 'V')} and the {fmt(rc, 'Ω')} drops {fmt(it * rc, 'V')}, and the three add to {fmt(vs, 'V')} as KVL requires. "
        f"The option {fmt(vs, 'V')} puts the whole source across one resistor; {fmt(it * rc, 'V')} is the {fmt(rc, 'Ω')} resistor's share; {fmt(vs * rb / (ra + rc), 'V')} leaves the {fmt(rb, 'Ω')} out of the total.",
        HB_KVL,
        difficulty=2,
        figure=figure(f, f"A single loop: a {fmt(vs, 'V')} source on the left, {fmt(ra, 'Ω')} and {fmt(rb, 'Ω')} resistors along the top with the voltage V_b marked across the {fmt(rb, 'Ω')}, and a {fmt(rc, 'Ω')} resistor on the right."),
    )
)

# circuits-052: power shared between series resistors (exam level)
vs2, r1, r2 = 12, 2, 4
i2_ = vs2 / (r1 + r2)
p1, p2 = i2_**2 * r1, i2_**2 * r2
opts, ans = ["8 W in the 2 Ω and 16 W in the 4 Ω", "16 W in the 2 Ω and 8 W in the 4 Ω", "72 W in the 2 Ω and 36 W in the 4 Ω", "24 W in each"], 0
qs.append(
    Q(
        "circuits-052",
        "circuits",
        "Ohm's law and power",
        f"A {fmt(vs2, 'V')} source drives a {fmt(r1, 'Ω')} and a {fmt(r2, 'Ω')} resistor in series. The power dissipated in each resistor is most nearly:",
        opts,
        ans,
        f"The series current is I = {vs2}/({r1} + {r2}) = {fmt(i2_, 'A')} through both. Then P = I²R: {fmt(i2_)}² × {r1} = {fmt(p1, 'W')} in the {fmt(r1, 'Ω')} and {fmt(i2_)}² × {r2} = {fmt(p2, 'W')} in the {fmt(r2, 'Ω')}, {fmt(p1 + p2, 'W')} in all, which equals VI = {vs2} × {fmt(i2_)}. "
        f"In series the bigger resistor takes more power (same current, more drop). The option 72 W and 36 W uses V²/R with the full {fmt(vs2, 'V')} across each resistor; 24 W each splits the total evenly.",
        HB_OHM,
        difficulty=2,
    )
)

# circuits-053: KVL with two opposing sources and three resistors (exam level, figure)
va, vb_, r3, r4, r5 = 30, 12, 4, 2, 3
inet = (va - vb_) / (r3 + r4 + r5)
v4 = inet * r4
f = Fig(320, 180)
f.vsource(60, 140, 60, 40, label=f"{fmt(va, 'V')}", side=1)
f.resistor(60, 40, 160, 40, label=f"{fmt(r3, 'Ω')}", side=1)
f.wire(160, 40, 260, 40)
f.resistor(260, 40, 260, 140, label=f"{fmt(r4, 'Ω')}", side=-1)
f.vsource(260, 140, 170, 140, label=f"{fmt(vb_, 'V')}", plus="start", side=-1)
f.resistor(170, 140, 60, 140, label=f"{fmt(r5, 'Ω')}", side=-1)
f.ilabel(180, 40, 240, 40, "I")
opts, ans = numeric_options(v4, [(va + vb_) / (r3 + r4 + r5) * r4, va / (r3 + r4 + r5) * r4, inet * r3], "V")
qs.append(
    Q(
        "circuits-053",
        "circuits",
        "Kirchhoff's voltage law",
        f"In the loop shown, the {fmt(vb_, 'V')} source has its + terminal toward the {fmt(r4, 'Ω')} resistor, opposing the {fmt(va, 'V')} source. The voltage across the {fmt(r4, 'Ω')} resistor is most nearly:",
        opts,
        ans,
        f"Walk the loop clockwise: the {fmt(va, 'V')} source is a rise, the {fmt(vb_, 'V')} source is passed from + to −, a drop, so the net voltage is {va} − {vb_} = {fmt(va - vb_, 'V')} across {r3} + {r4} + {r5} = {fmt(r3 + r4 + r5, 'Ω')}. I = {fmt(va - vb_)}/{r3 + r4 + r5} = {fmt(inet, 'A')}, and the {fmt(r4, 'Ω')} drops IR = {fmt(inet)} × {r4} = {fmt(v4, 'V')}. "
        f"The option {fmt((va + vb_) / (r3 + r4 + r5) * r4, 'V')} adds the sources; {fmt(va / (r3 + r4 + r5) * r4, 'V')} ignores the {fmt(vb_, 'V')} source; {fmt(inet * r3, 'V')} is the {fmt(r3, 'Ω')} resistor's drop.",
        HB_KVL,
        difficulty=2,
        figure=figure(f, f"A single loop: a {fmt(va, 'V')} source on the left, a {fmt(r3, 'Ω')} resistor along the top, a {fmt(r4, 'Ω')} resistor on the right, and in the bottom branch a {fmt(vb_, 'V')} source with its + terminal toward the {fmt(r4, 'Ω')} resistor followed by a {fmt(r5, 'Ω')} resistor."),
    )
)

if __name__ == "__main__":
    write_batch(qs)
