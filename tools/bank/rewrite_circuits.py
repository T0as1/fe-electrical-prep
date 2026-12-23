"""Quality pass, part 1: the easiest Circuit Analysis, Linear Systems and
Signal Processing questions rewritten in place (same ids) as two- or
three-step problems, most with a figure. Every number is computed here.

Run from tools/bank:  python3 rewrite_circuits.py
"""
import cmath
import math

from common import Q, cfmt, fmt, numeric_options, pfmt, replace_questions
from fig import ACCENT, Fig, figure

qs: list[Q] = []

# ---------------------------------------------------------------- circuits
# circuits-003: KVL loop with two opposing sources, power in one resistor
f = Fig(340, 170)
f.vsource(60, 140, 60, 40, "24 V"); f.resistor(60, 40, 160, 40, "2 Ω"); f.resistor(160, 40, 260, 40, "4 Ω")
f.resistor(260, 40, 260, 140, "6 Ω", side=1); f.vsource(160, 140, 60, 140, "6 V", plus="start", side=-1); f.wire(260, 140, 160, 140)
I = (24 - 6) / (2 + 4 + 6)
P6 = I ** 2 * 6
qs.append(Q("circuits-003", "circuits", "Kirchhoff's voltage law",
    "In the loop shown, the 6 V source opposes the 24 V source. The power dissipated in the 6 Ω resistor is most nearly:",
    *numeric_options(P6, [(24 / 12) ** 2 * 6, (30 / 12) ** 2 * 6, I * 6], "W"),
    f"Go round the loop: the sources push against each other, so the net EMF is 24 − 6 = 18 V across a total of 2 + 4 + 6 = 12 Ω, and the current is I = 18/12 = {fmt(I)} A. The power in the 6 Ω resistor is P = I²R = {fmt(I)}² × 6 = {fmt(P6)} W. "
    f"The option {fmt((24 / 12) ** 2 * 6)} W ignores the 6 V source; {fmt((30 / 12) ** 2 * 6)} W adds the sources instead of subtracting them; the option {fmt(I * 6)} W is the resistor's voltage, {fmt(I * 6)} V, mislabelled as a power.",
    "Circuit Analysis, Kirchhoff's voltage law (single loop, power)", 2,
    figure=figure(f, "A single loop: a 24 V source, 2 Ω and 4 Ω resistors along the top, a 6 Ω resistor on the right, and a 6 V source in the bottom branch with its + terminal toward the 6 Ω resistor, opposing the 24 V source.")))

# circuits-004: two sources, voltage across a resistor and the power delivered by a source
f = Fig(340, 170)
f.vsource(60, 140, 60, 40, "12 V"); f.resistor(60, 40, 160, 40, "3 Ω"); f.wire(160, 40, 260, 40)
f.vsource(260, 40, 260, 140, "5 V", plus="start", side=1); f.resistor(260, 140, 60, 140, "4 Ω", side=-1)
I2 = (12 - 5) / (3 + 4)
P12 = 12 * I2
qs.append(Q("circuits-004", "circuits", "Kirchhoff's voltage law",
    "In the circuit shown, the 5 V source opposes the 12 V source. The power delivered by the 12 V source is most nearly:",
    *numeric_options(P12, [12 * (12 + 5) / 7, 12 * 12 / 7, I2 ** 2 * 7], "W"),
    f"The net EMF round the loop is 12 − 5 = 7 V across 3 + 4 = 7 Ω, so I = {fmt(I2)} A, leaving the 12 V source at its + terminal. The source delivers P = VI = 12 × {fmt(I2)} = {fmt(P12)} W. Of that, I²R = {fmt(I2 ** 2 * 7)} W heats the resistors and the remaining {fmt(5 * I2)} W is absorbed by the 5 V source, which is being charged. "
    f"The option {fmt(12 * 12 / 7)} W ignores the 5 V source; {fmt(12 * 17 / 7)} W adds the sources.",
    "Circuit Analysis, Kirchhoff's voltage law (opposing sources, power balance)", 2,
    figure=figure(f, "A loop with a 12 V source on the left, a 3 Ω resistor on top, a 5 V source on the right with its + terminal at the top (opposing the 12 V source), and a 4 Ω resistor along the bottom.")))

# circuits-005: KCL at a node with a resistor to ground
f = Fig(340, 160)
f.dot(170, 60)
f.isource(40, 60, 150, 60, "4 A", side=1, offset=18); f.wire(150, 60, 170, 60)
f.isource(300, 60, 190, 60, "7 A", side=-1, offset=18); f.wire(190, 60, 170, 60)
f.resistor(170, 60, 170, 140, "4 Ω", side=1); f.ground(170, 140)
f.ilabel(170, 70, 170, 120, "I₄", side=-1, offset=18)
f.arrow(170, 60, 170, 20, label=None); f.text(182, 30, "3 A", size=12, anchor="start")
In = 4 + 7 - 3
Vn = In * 4
qs.append(Q("circuits-005", "circuits", "Kirchhoff's current law",
    "At the node shown, 4 A and 7 A enter from the sources and 3 A leaves through the top branch; the rest flows down through the 4 Ω resistor to ground. The node voltage is most nearly:",
    *numeric_options(Vn, [(4 + 7 + 3) * 4, (7 - 3) * 4, In], "V"),
    f"Kirchhoff's current law: what enters must leave. 4 + 7 = 11 A enters; 3 A leaves at the top, so the resistor carries I₄ = 11 − 3 = {fmt(In)} A downward. Ohm's law then gives the node voltage V = I₄R = {fmt(In)} × 4 = {fmt(Vn)} V above ground. "
    f"The option {fmt((4 + 7 + 3) * 4)} V counts the 3 A as entering; {fmt((7 - 3) * 4)} V forgets the 4 A source; the option {fmt(In)} V is the resistor's current, {fmt(In)} A, mislabelled as a voltage.",
    "Circuit Analysis, Kirchhoff's current law (node with a resistor to ground)", 2,
    figure=figure(f, "A node fed by a 4 A source from the left and a 7 A source from the right, with 3 A leaving upward and a 4 Ω resistor from the node to ground.")))

# circuits-007: series-parallel with a source, branch current
f = Fig(360, 170)
f.vsource(60, 140, 60, 40, "44 V"); f.resistor(60, 40, 160, 40, "10 Ω"); f.wire(160, 40, 300, 40)
f.resistor(220, 40, 220, 140, "20 Ω", side=-1); f.resistor(300, 40, 300, 140, "30 Ω", side=1)
f.wire(60, 140, 300, 140)
f.ilabel(300, 55, 300, 95, "I₃₀", side=-1, offset=18)
Req = 10 + 20 * 30 / 50
It = 44 / Req
I30 = It * 20 / 50
qs.append(Q("circuits-007", "circuits", "series and parallel resistance",
    "For the circuit shown, the current I₃₀ in the 30 Ω resistor is most nearly:",
    *numeric_options(I30, [It, It * 30 / 50, 44 / 30], "A"),
    f"Combine first: 20 ∥ 30 = (20 × 30)/(20 + 30) = 12 Ω, so the source sees 10 + 12 = {fmt(Req)} Ω and supplies I = 44/{fmt(Req)} = {fmt(It)} A. That current divides in inverse proportion to resistance: I₃₀ = {fmt(It)} × 20/(20 + 30) = {fmt(I30)} A, and the 20 Ω carries the other {fmt(It * 30 / 50)} A. "
    f"Check: the parallel pair drops {fmt(It)} × 12 = {fmt(It * 12)} V, and {fmt(It * 12)}/30 = {fmt(I30)} A. The option {fmt(44 / 30)} A puts the whole 44 V across the 30 Ω; {fmt(It * 30 / 50)} A has the divider upside down.",
    "Circuit Analysis, series and parallel combinations, current divider", 2,
    figure=figure(f, "A 44 V source in series with 10 Ω, feeding 20 Ω and 30 Ω in parallel; the current in the 30 Ω resistor is marked I₃₀.")))

# circuits-008: three-way current divider from a current source
f = Fig(380, 170)
f.isource(50, 140, 50, 40, "4 A"); f.wire(50, 40, 320, 40); f.wire(50, 140, 320, 140)
f.resistor(140, 40, 140, 140, "4 Ω", side=-1); f.resistor(230, 40, 230, 140, "6 Ω", side=-1); f.resistor(320, 40, 320, 140, "12 Ω", side=1)
f.ilabel(320, 55, 320, 95, "I₁₂", side=-1, offset=18)
Gsum = 1 / 4 + 1 / 6 + 1 / 12
Rp = 1 / Gsum
Vp = 4 * Rp
I12 = Vp / 12
qs.append(Q("circuits-008", "circuits", "parallel resistance",
    "For the circuit shown, the current I₁₂ in the 12 Ω resistor is most nearly:",
    *numeric_options(I12, [4 * 12 / 22, 4 / 3, Vp / 4], "A"),
    f"Three resistors in parallel: 1/R = 1/4 + 1/6 + 1/12 = (3 + 2 + 1)/12 = 6/12, so R = {fmt(Rp)} Ω and the common voltage is V = 4 A × {fmt(Rp)} Ω = {fmt(Vp)} V. Then I₁₂ = {fmt(Vp)}/12 = {fmt(I12)} A; the 4 Ω and 6 Ω carry {fmt(Vp / 4)} A and {fmt(Vp / 6)} A, which add to the 4 A supplied. "
    f"With three branches the two-resistor divider formula does not apply directly: the option {fmt(4 * 12 / 22)} A misuses it; {fmt(4 / 3)} A splits the current equally.",
    "Circuit Analysis, parallel resistance (three-branch current divider)", 2,
    figure=figure(f, "A 4 A current source feeding three resistors in parallel, 4 Ω, 6 Ω and 12 Ω; the current in the 12 Ω resistor is marked I₁₂.")))

# circuits-009: series capacitors across a source: voltage on one and charge
f = Fig(340, 150)
f.vsource(60, 120, 60, 40, "18 V"); f.capacitor(60, 40, 160, 40, "6 µF"); f.capacitor(160, 40, 260, 40, "3 µF")
f.wire(260, 40, 260, 120); f.wire(60, 120, 260, 120)
f.vlabel(160, 40, 260, 40, "V₃", side=-1, offset=22)
Ceq = 6 * 3 / 9
Qc = Ceq * 18  # µC
V3 = Qc / 3
qs.append(Q("circuits-009", "circuits", "capacitors in series",
    "The capacitors in the circuit shown have been connected to the 18 V source for a long time. The voltage V₃ across the 3 µF capacitor is most nearly:",
    *numeric_options(V3, [18 * 3 / 9, 9, 18], "V"),
    f"Series capacitors carry the same charge. C_eq = (6 × 3)/(6 + 3) = {fmt(Ceq)} µF, so the charge is Q = C_eq V = {fmt(Ceq)} µF × 18 V = {fmt(Qc)} µC on each capacitor. Then V₃ = Q/C₃ = {fmt(Qc)}/3 = {fmt(V3)} V and V₆ = {fmt(Qc)}/6 = {fmt(Qc / 6)} V; the smaller capacitor takes the larger share of the voltage. "
    f"Equivalently V₃ = 18 × C₆/(C₆ + C₃) = 18 × 6/9. The option {fmt(18 * 3 / 9)} V has the divider upside down; 9 V splits the voltage equally, which only equal capacitors do.",
    "Circuit Analysis, capacitors in series (charge, voltage division)", 2,
    figure=figure(f, "An 18 V source in series with a 6 µF capacitor and a 3 µF capacitor; the voltage across the 3 µF capacitor is marked V₃.")))

# circuits-014: load on a Thevenin source: power and the fraction of the maximum
Vth, Rth, RL = 16.0, 4.0, 12.0
IL = Vth / (Rth + RL)
PL = IL ** 2 * RL
Pmax = Vth ** 2 / (4 * Rth)
qs.append(Q("circuits-014", "circuits", "Thevenin equivalent and load power",
    "A source has a Thevenin equivalent of 16 V in series with 4 Ω. A 12 Ω load is connected across its terminals. The power in the load, and the fraction of the maximum power this source could deliver to any load, are most nearly:",
    [f"{fmt(PL)} W, {fmt(PL / Pmax * 100)}% of the maximum", f"{fmt(PL)} W, 100% of the maximum", f"{fmt(Vth ** 2 / RL)} W, {fmt(Vth ** 2 / RL / Pmax * 100)}% of the maximum", f"{fmt(Pmax)} W, 75% of the maximum"], 0,
    f"The load current is I = 16/(4 + 12) = {fmt(IL)} A, so P_L = I²R_L = {fmt(IL)}² × 12 = {fmt(PL)} W (the load voltage is 12 V, three-quarters of the open-circuit 16 V). The most any load can take is P_max = V_th²/(4R_th) = 256/16 = {fmt(Pmax)} W, with R_L = R_th = 4 Ω. So the 12 Ω load gets {fmt(PL)}/{fmt(Pmax)} = {fmt(PL / Pmax * 100)}% of the maximum, at a far better efficiency (75% of the source's power reaches it, against 50% at the matched load). "
    f"The option {fmt(Vth ** 2 / RL)} W puts the full 16 V across the load, forgetting the 4 Ω.",
    "Circuit Analysis, Thevenin equivalent (load power, maximum power transfer)", 2))

# circuits-017: two-mesh circuit with a shared resistor (figure)
f = Fig(360, 180)
f.vsource(60, 150, 60, 50, "18 V"); f.resistor(60, 50, 150, 50, "6 Ω"); f.resistor(150, 50, 240, 50, "2 Ω")
f.resistor(150, 50, 150, 150, "4 Ω", side=-1); f.vsource(240, 50, 240, 150, "9 V", plus="start", side=1)
f.wire(60, 150, 240, 150)
f.text(100, 100, "I₁", color=ACCENT, weight="bold"); f.text(200, 100, "I₂", color=ACCENT, weight="bold")
# mesh 1 (left, clockwise): 18 − 6 I1 − 4(I1 − I2) = 0 → 10 I1 − 4 I2 = 18
# mesh 2 (right, clockwise): −4(I2 − I1) − 2 I2 − 9 = 0 → −4 I1 + 6 I2 = −9  (9 V + at top: going clockwise through it top→bottom is a drop)
import numpy as np
A = np.array([[10.0, -4.0], [-4.0, 6.0]]); bvec = np.array([18.0, -9.0])
I1, I2 = (float(v) for v in np.linalg.solve(A, bvec))
Ish = I1 - I2
qs.append(Q("circuits-017", "circuits", "mesh analysis",
    "For the circuit shown, with both mesh currents clockwise, the current through the shared 4 Ω resistor (downward) is most nearly:",
    *numeric_options(Ish, [float(I1), float(abs(I2)), float(I1 - abs(I2))], "A"),
    f"Mesh 1 (left, clockwise): 18 − 6I₁ − 4(I₁ − I₂) = 0, so 10I₁ − 4I₂ = 18. Mesh 2 (right, clockwise): −4(I₂ − I₁) − 2I₂ − 9 = 0, so −4I₁ + 6I₂ = −9 (the 9 V source is a drop going clockwise, since its + terminal is at the top). Solving: I₁ = {fmt(I1)} A and I₂ = {fmt(I2)} A, the minus sign meaning I₂ actually circulates counterclockwise. "
    f"The 4 Ω resistor carries I₁ downward and I₂ upward: I₁ − I₂ = {fmt(I1)} − ({fmt(I2)}) = {fmt(Ish)} A downward. The option {fmt(I1 - abs(I2))} A subtracts the magnitudes, which would be right only if I₂ really did circulate clockwise; {fmt(I1)} A is mesh current 1 alone.",
    "Circuit Analysis, mesh-current method (shared element)", 3,
    figure=figure(f, "Two meshes: an 18 V source on the left, 6 Ω on top of the left mesh, a shared 4 Ω in the middle, 2 Ω on top of the right mesh, and a 9 V source on the right with its + terminal at the top; mesh currents I₁ and I₂ are marked clockwise.")))

# circuits-021: sinusoid to rms phasor and frequency
Vm, w, ph = 50.0, 314.0, 30.0
Vrms = Vm / math.sqrt(2)
fHz = w / (2 * math.pi)
qs.append(Q("circuits-021", "circuits", "sinusoids and phasors",
    "The voltage v(t) = 50 cos(314t + 30°) V is applied to a circuit. Its frequency and its rms phasor are most nearly:",
    [f"{fmt(fHz)} Hz and {fmt(Vrms)} ∠30° V", f"{fmt(fHz)} Hz and 50 ∠30° V", f"{fmt(w)} Hz and {fmt(Vrms)} ∠30° V", f"{fmt(fHz / 2)} Hz and {fmt(Vrms)} ∠−30° V"], 0,
    f"The angular frequency is ω = 314 rad/s, so f = ω/2π = {fmt(fHz)} Hz (the European mains frequency) and the period is 1/f = {fmt(1 / fHz * 1e3)} ms. An rms phasor carries the rms magnitude, V_m/√2 = 50/√2 = {fmt(Vrms)} V, and the phase of the cosine, +30°: V = {fmt(Vrms)} ∠30° V. "
    f"The option with 50 ∠30° V is the peak phasor, which some texts use, but the question asks for rms; {fmt(w)} Hz confuses ω with f.",
    "Circuit Analysis, sinusoids (frequency, rms, phasor representation)", 1))

# circuits-022: voltage and current phasors → power factor and average power
Vp, Ip, ang_v, ang_i = 10.0, 2.0, 40.0, -20.0
theta = ang_v - ang_i
pf = math.cos(math.radians(theta))
Pav = 0.5 * Vp * Ip * pf
qs.append(Q("circuits-022", "circuits", "AC power",
    "In a circuit, v(t) = 10 cos(ωt + 40°) V and i(t) = 2 cos(ωt − 20°) A. The average power delivered and the power factor are most nearly:",
    [f"{fmt(Pav)} W at {fmt(pf, '', 2)} lagging", f"{fmt(Vp * Ip * pf)} W at {fmt(pf, '', 2)} lagging", f"{fmt(Pav)} W at {fmt(pf, '', 2)} leading", f"{fmt(0.5 * Vp * Ip)} W at 1.0"], 0,
    f"The current lags the voltage by 40° − (−20°) = {fmt(theta)}°, so the load is inductive and the power factor is cos {fmt(theta)}° = {fmt(pf, '', 2)} lagging. With peak values, P = ½ V_m I_m cos θ = ½ × 10 × 2 × {fmt(pf, '', 2)} = {fmt(Pav)} W (the same as V_rms I_rms cos θ). The apparent power is ½ × 10 × 2 = 10 VA and the reactive power is 10 sin 60° = {fmt(0.5 * Vp * Ip * math.sin(math.radians(theta)))} var. "
    f"The option {fmt(Vp * Ip * pf)} W forgets the ½ that peak values need; 'leading' would need the current ahead of the voltage.",
    "Circuit Analysis, AC power (phase difference, power factor, average power)", 2))

# circuits-023: series RC impedance at a given frequency
R, C, fq = 1000.0, 0.1e-6, 1592.0
Xc = 1 / (2 * math.pi * fq * C)
Z = complex(R, -Xc)
qs.append(Q("circuits-023", "circuits", "impedance",
    "A 1 kΩ resistor is in series with a 0.1 µF capacitor at 1,592 Hz. The magnitude and angle of the impedance are most nearly:",
    [pfmt(Z, "Ω"), pfmt(complex(R, Xc), "Ω"), f"{fmt(R + Xc)} ∠0° Ω", f"{fmt(abs(Z))} ∠−90° Ω"], 0,
    f"X_C = 1/(2πfC) = 1/(2π × 1,592 × 0.1 × 10⁻⁶) = {fmt(Xc)} Ω, so Z = R − jX_C = {cfmt(Z, 'Ω')}. Its magnitude is √(1,000² + {fmt(Xc)}²) = {fmt(abs(Z))} Ω and its angle is −arctan({fmt(Xc)}/1,000) = {fmt(math.degrees(cmath.phase(Z)))}°: the current leads the voltage by 45°, as it must at the corner frequency of an RC pair, where R = X_C. "
    f"The option with +45° would be an inductor; {fmt(R + Xc)} Ω adds R and X_C arithmetically instead of in quadrature.",
    "Circuit Analysis, AC circuits (series RC impedance in polar form)", 2))

# circuits-027: parallel impedances, total current
V = 100 + 0j
Z1 = cmath.rect(25, math.radians(60)); Z2 = 50 + 0j
I1c = V / Z1; I2c = V / Z2; Itot = I1c + I2c
qs.append(Q("circuits-027", "circuits", "phasor analysis",
    "A voltage V = 100 ∠0° V is applied across two parallel impedances, Z₁ = 25 ∠60° Ω and Z₂ = 50 ∠0° Ω. The total current drawn from the source is most nearly:",
    [pfmt(Itot, "A"), pfmt(I1c, "A"), f"6 ∠−60° A", pfmt(V / (Z1 + Z2), "A")], 0,
    f"Each branch sees the full voltage. I₁ = 100∠0°/25∠60° = 4 ∠−60° A = {cfmt(I1c, 'A')}; I₂ = 100/50 = 2 ∠0° A. Phasors add in rectangular form: I = {cfmt(Itot, 'A')} = {pfmt(Itot, 'A')}. "
    f"The option 6 ∠−60° A adds the magnitudes, which only works for currents in phase; {pfmt(V / (Z1 + Z2), 'A')} treats the impedances as if they were in series.",
    "Circuit Analysis, AC circuits (parallel branches, phasor addition)", 2))

# circuits-028: series RC on 60 Hz mains: current and voltage across the capacitor
R2, C2, f2, V2 = 100.0, 10e-6, 60.0, 120.0
Xc2 = 1 / (2 * math.pi * f2 * C2)
Zm = math.hypot(R2, Xc2)
Im = V2 / Zm
Vc = Im * Xc2
qs.append(Q("circuits-028", "circuits", "capacitive reactance",
    "A 100 Ω resistor in series with a 10 µF capacitor is connected to 120 V rms at 60 Hz. The rms current is most nearly:",
    *numeric_options(Im, [V2 / R2, V2 / Xc2, V2 / (R2 + Xc2)], "A"),
    f"X_C = 1/(2πfC) = 1/(2π × 60 × 10 × 10⁻⁶) = {fmt(Xc2)} Ω. The impedance magnitude is √(100² + {fmt(Xc2)}²) = {fmt(Zm)} Ω, so I = 120/{fmt(Zm)} = {fmt(Im)} A, leading the voltage by arctan({fmt(Xc2)}/100) = {fmt(math.degrees(math.atan2(Xc2, R2)))}°. The capacitor voltage is I X_C = {fmt(Vc)} V and the resistor voltage {fmt(Im * R2)} V; they add in quadrature to 120 V, not arithmetically. "
    f"The option {fmt(V2 / (R2 + Xc2))} A adds R and X_C directly; {fmt(V2 / Xc2)} A ignores the resistor.",
    "Circuit Analysis, AC circuits (capacitive reactance, series RC current)", 2))

# circuits-032: power factor correction
Vl, Il, pf1, pf2 = 100.0, 5.0, 0.8, 0.95
S1 = Vl * Il; P = S1 * pf1; Q1 = S1 * math.sin(math.acos(pf1))
Q2 = P * math.tan(math.acos(pf2)); Qc = Q1 - Q2
qs.append(Q("circuits-032", "circuits", "power factor correction",
    "A load draws 5 A rms at 100 V rms with a power factor of 0.8 lagging. The reactive power of the capacitor that raises the power factor to 0.95 is most nearly:",
    *numeric_options(Qc, [Q1, Q2, S1 - P], "var"),
    f"Before correction: S = VI = 500 VA, P = 500 × 0.8 = {fmt(P)} W and Q₁ = 500 × sin(cos⁻¹ 0.8) = 500 × 0.6 = {fmt(Q1)} var. The real power does not change; at 0.95 the reactive power must be Q₂ = P tan(cos⁻¹ 0.95) = {fmt(P)} × {fmt(math.tan(math.acos(pf2)), '', 3)} = {fmt(Q2)} var. The capacitor supplies the difference: Q_C = {fmt(Q1)} − {fmt(Q2)} = {fmt(Qc)} var, which at 60 Hz is C = Q_C/(ωV²) = {fmt(Qc / (377 * Vl ** 2) * 1e6)} µF. "
    f"The option {fmt(Q1)} var would correct to unity; {fmt(Q2)} var is what remains, not what the capacitor adds.",
    "Circuit Analysis, AC power (power triangle, power factor correction)", 3))

# circuits-034: DC plus AC across a resistor: rms and average power
Vdc, Vac, Rr = 5.0, 20.0, 10.0
Vrms2 = math.sqrt(Vdc ** 2 + Vac ** 2 / 2)
Pr = Vrms2 ** 2 / Rr
qs.append(Q("circuits-034", "circuits", "rms value and average power",
    "The voltage v(t) = 5 + 20 cos ωt V is applied across a 10 Ω resistor. The average power dissipated is most nearly:",
    *numeric_options(Pr, [(Vdc + Vac) ** 2 / 2 / Rr, Vac ** 2 / 2 / Rr, (Vdc + Vac / math.sqrt(2)) ** 2 / Rr], "W"),
    f"The rms value of a DC level plus a sinusoid combines their squares: V_rms² = 5² + 20²/2 = 25 + 200 = 225, so V_rms = {fmt(Vrms2)} V. Average power P = V_rms²/R = 225/10 = {fmt(Pr)} W: {fmt(Vdc ** 2 / Rr)} W from the DC part and {fmt(Vac ** 2 / 2 / Rr)} W from the AC part, which add because the cross term averages to zero. "
    f"The option {fmt(Vac ** 2 / 2 / Rr)} W ignores the DC; {fmt((Vdc + Vac / math.sqrt(2)) ** 2 / Rr)} W adds the rms values before squaring, which is wrong for components at different frequencies.",
    "Circuit Analysis, rms values (DC plus AC) and average power", 2))

# ---------------------------------------------------------------- linear systems
# linear-001: first-order low-pass at twice the corner
Rl, Cl = 10e3, 0.1e-6
fc = 1 / (2 * math.pi * Rl * Cl)
ratio = 2.0
mag = 1 / math.sqrt(1 + ratio ** 2)
phase = -math.degrees(math.atan(ratio))
qs.append(Q("linear-001", "linear", "first-order low-pass filter",
    "A first-order RC low-pass filter has R = 10 kΩ and C = 0.1 µF. A 1.0 V peak sinusoid at twice the cutoff frequency is applied. The output amplitude and its phase relative to the input are most nearly:",
    [f"{fmt(mag)} V, lagging by {fmt(-phase)}°", f"0.707 V, lagging by 45°", f"0.5 V, lagging by {fmt(-phase)}°", f"{fmt(mag)} V, leading by {fmt(-phase)}°"], 0,
    f"The cutoff is f_c = 1/(2πRC) = 1/(2π × 10⁴ × 10⁻⁷) = {fmt(fc)} Hz. For a first-order low-pass, |H| = 1/√(1 + (f/f_c)²) and ∠H = −arctan(f/f_c). At f = 2f_c: |H| = 1/√5 = {fmt(mag)}, so the output is {fmt(mag)} V peak, and the phase is −arctan 2 = {fmt(phase)}°: the output lags. "
    f"The option 0.707 V, 45° is the response at the cutoff itself; 0.5 V would be the straight-line asymptote, which overstates the roll-off this close to the corner.",
    "Linear Systems, frequency response (first-order low-pass magnitude and phase)", 2))

# linear-003: RL switched onto DC, current at a given time
Lh, Rl3, Vs, t3 = 50e-3, 25.0, 10.0, 1e-3
tau = Lh / Rl3
Ifin = Vs / Rl3
i_t = Ifin * (1 - math.exp(-t3 / tau))
qs.append(Q("linear-003", "linear", "RL transient",
    "A 50 mH inductor in series with 25 Ω is switched onto a 10 V DC source at t = 0. The current 1.0 ms later is most nearly:",
    *numeric_options(i_t * 1e3, [Ifin * 1e3, Ifin * (1 - math.exp(-1)) * 1e3, Ifin * math.exp(-t3 / tau) * 1e3], "mA"),
    f"The time constant is τ = L/R = 0.05/25 = {fmt(tau * 1e3)} ms and the final current is V/R = 10/25 = {fmt(Ifin * 1e3)} mA. The current rises as i(t) = I_final(1 − e^(−t/τ)), so at t = 1 ms = 0.5τ: i = {fmt(Ifin * 1e3)} × (1 − e^(−0.5)) = {fmt(Ifin * 1e3)} × {fmt(1 - math.exp(-0.5), '', 3)} = {fmt(i_t * 1e3)} mA. It reaches 63% after one τ ({fmt(tau * 1e3)} ms) and is essentially final after 5τ = {fmt(5 * tau * 1e3)} ms. "
    f"The option {fmt(Ifin * (1 - math.exp(-1)) * 1e3)} mA is the value after one full time constant; {fmt(Ifin * math.exp(-t3 / tau) * 1e3)} mA is the part still to rise.",
    "Linear Systems, first-order transients (RL circuit switched onto DC)", 2))

# linear-004: inverse Laplace with complex roots
qs.append(Q("linear-004", "linear", "inverse Laplace transform",
    "The inverse Laplace transform of X(s) = (s + 1)/(s² + 4s + 13) is:",
    ["e^(−2t)[cos 3t − (1/3) sin 3t] u(t)", "e^(−2t)[cos 3t + sin 3t] u(t)", "e^(−t) cos 3t u(t)", "e^(−2t)[cos 3t − (1/3) sin 3t] for all t"], 0,
    "Complete the square: s² + 4s + 13 = (s + 2)² + 9, so the poles are at s = −2 ± j3. Write the numerator in terms of (s + 2): s + 1 = (s + 2) − 1. Then X(s) = (s + 2)/[(s + 2)² + 3²] − (1/3) × 3/[(s + 2)² + 3²], and the table gives x(t) = e^(−2t)[cos 3t − (1/3) sin 3t] u(t): a damped oscillation at 3 rad/s decaying with time constant 0.5 s. "
    "The u(t) matters: Laplace transforms describe causal signals, zero for t < 0. The option with + sin 3t has the sign and the 1/3 wrong; e^(−t) cos 3t would need the poles at −1 ± j3.",
    "Linear Systems, Laplace transforms (completing the square, damped sinusoids)", 3))

# linear-010: transfer function → ζ, ωn → percent overshoot
wn = 5.0; zeta = 6 / (2 * wn)
Mp = math.exp(-math.pi * zeta / math.sqrt(1 - zeta ** 2)) * 100
qs.append(Q("linear-010", "linear", "second-order step response",
    "A system has the transfer function G(s) = 25/(s² + 6s + 25). Its percent overshoot to a unit step is most nearly:",
    *numeric_options(Mp, [math.exp(-math.pi * 0.3 / math.sqrt(1 - 0.09)) * 100, 60, 25], "%"),
    f"Match to the standard form ω_n²/(s² + 2ζω_n s + ω_n²): ω_n = √25 = 5 rad/s and 2ζω_n = 6, so ζ = {fmt(zeta)}. Overshoot depends only on ζ: M_p = 100 exp(−πζ/√(1 − ζ²)) = 100 exp(−π × 0.6/0.8) = 100 e^(−2.356) = {fmt(Mp)}%. The peak comes at t_p = π/ω_d = π/4 = {fmt(math.pi / 4)} s and the response settles (2%) in about 4/(ζω_n) = {fmt(4 / (zeta * wn))} s. "
    f"The option {fmt(math.exp(-math.pi * 0.3 / math.sqrt(1 - 0.09)) * 100)}% uses ζ = 0.3 (forgetting the 2 in 2ζω_n); 60% is ζ itself as a percentage.",
    "Linear Systems, second-order systems (damping ratio, percent overshoot)", 2))

# linear-015: peak time and settling time from a transfer function
wn2 = 5.0; z2 = 4 / (2 * wn2); wd = wn2 * math.sqrt(1 - z2 ** 2)
tp = math.pi / wd; ts = 4 / (z2 * wn2)
qs.append(Q("linear-015", "linear", "second-order time response",
    "For the system G(s) = 25/(s² + 4s + 25) driven by a unit step, the peak time and the 2% settling time are most nearly:",
    [f"t_p = {fmt(tp)} s, t_s = {fmt(ts)} s", f"t_p = {fmt(math.pi / wn2)} s, t_s = {fmt(ts)} s", f"t_p = {fmt(tp)} s, t_s = {fmt(4 / wn2)} s", f"t_p = {fmt(2 * tp)} s, t_s = {fmt(ts / 2)} s"], 0,
    f"ω_n = 5 rad/s and 2ζω_n = 4 give ζ = {fmt(z2)}. The damped frequency is ω_d = ω_n√(1 − ζ²) = 5 × {fmt(math.sqrt(1 - z2 ** 2), '', 3)} = {fmt(wd)} rad/s, so the first peak comes at t_p = π/ω_d = {fmt(tp)} s. The envelope decays as e^(−ζω_n t) = e^(−2t), so the 2% settling time is t_s ≈ 4/(ζω_n) = 4/2 = {fmt(ts)} s. The overshoot is {fmt(math.exp(-math.pi * z2 / math.sqrt(1 - z2 ** 2)) * 100)}%. "
    f"The option with t_p = {fmt(math.pi / wn2)} s uses ω_n instead of ω_d; t_s = {fmt(4 / wn2)} s forgets ζ.",
    "Linear Systems, second-order systems (peak time, settling time)", 2))

# ---------------------------------------------------------------- signal processing
# signal-004: difference equation → DC gain / steady-state step response
qs.append(Q("signal-004", "signal", "difference equations",
    "A discrete-time system is described by y[n] = 0.5 y[n − 1] + x[n]. For a unit step input, the steady-state value of y[n] is:",
    ["2", "1", "0.5", "it grows without bound"], 0,
    "Take the z-transform: Y(z)(1 − 0.5z⁻¹) = X(z), so H(z) = 1/(1 − 0.5z⁻¹) = z/(z − 0.5), a single pole at z = 0.5, inside the unit circle, so the system is stable and a step input settles. At DC (z = 1) the gain is H(1) = 1/(1 − 0.5) = 2, so the step response tends to 2. "
    "Directly from the equation: in steady state y = 0.5y + 1 gives y = 2. The sequence is y[n] = 2 − (0.5)ⁿ: 1, 1.5, 1.75, 1.875, … The option 'grows without bound' would need the pole outside the unit circle, for example y[n] = 2y[n − 1] + x[n].",
    "Signal Processing, discrete-time systems (difference equations, z-transform, DC gain)", 2))

# signal-005: step response sample from a transfer function
qs.append(Q("signal-005", "signal", "z-transform",
    "A causal system has H(z) = z/(z − 0.5). Its response to the unit step u[n], evaluated at n = 3, is:",
    ["1.875", "0.125", "2", "1.5"], 0,
    "The step's transform is z/(z − 1), so Y(z) = z²/[(z − 0.5)(z − 1)]. Partial fractions of Y(z)/z = z/[(z − 0.5)(z − 1)] = −1/(z − 0.5) + 2/(z − 1), so Y(z) = 2z/(z − 1) − z/(z − 0.5) and y[n] = 2 − (0.5)ⁿ for n ≥ 0. At n = 3: y[3] = 2 − 0.125 = 1.875. "
    "A check by recursion: h[n] = (0.5)ⁿ, and the step response is the running sum 1, 1.5, 1.75, 1.875. The option 0.125 is h[3]; 2 is the final value; 1.5 is y[1].",
    "Signal Processing, z-transform (step response by partial fractions)", 2))

# signal-013: bandpass filter: bandwidth and upper half-power frequency from Q
f0, Qf = 1000.0, 20.0
BW = f0 / Qf
f2u = BW / 2 + math.sqrt((BW / 2) ** 2 + f0 ** 2)
qs.append(Q("signal-013", "signal", "bandpass filters",
    "A bandpass filter is centred at 1 kHz with a quality factor of 20. Its −3 dB bandwidth and its upper half-power frequency are most nearly:",
    [f"{fmt(BW)} Hz and {fmt(f2u, '', 4)} Hz", f"{fmt(BW)} Hz and {fmt(f0 + BW, '', 4)} Hz", f"{fmt(f0 * Qf / 1e3)} kHz and {fmt(f0 + f0 * Qf / 2, '', 4)} Hz", f"{fmt(BW / 2)} Hz and {fmt(f0 + BW / 4, '', 4)} Hz"], 0,
    f"Q = f₀/BW, so BW = f₀/Q = 1,000/20 = {fmt(BW)} Hz. The half-power frequencies sit about BW/2 = 25 Hz either side of the centre: exactly, f₂ = BW/2 + √((BW/2)² + f₀²) = 25 + {fmt(math.sqrt(625 + 1e6), '', 5)} = {fmt(f2u, '', 5)} Hz and f₁ = f₂ − BW = {fmt(f2u - BW, '', 5)} Hz; the centre is their geometric mean, √(f₁f₂) = 1,000 Hz. For a high-Q filter the ±25 Hz approximation is as good as the exact answer. "
    f"The option with {fmt(f0 + BW, '', 4)} Hz puts the whole bandwidth above the centre.",
    "Signal Processing, analog filters (bandpass quality factor, half-power frequencies)", 2))

# signal-014: ADC resolution and SQNR
bits, fs_range = 12, 5.0
lsb = fs_range / 2 ** bits
sqnr = 6.02 * bits + 1.76
qs.append(Q("signal-014", "signal", "analog-to-digital conversion",
    "A 12-bit analog-to-digital converter has an input range of 0 to 5 V. Its resolution, and the best signal-to-quantization-noise ratio it can give for a full-scale sinusoid, are most nearly:",
    [f"{fmt(lsb * 1e3)} mV and {fmt(sqnr)} dB", f"{fmt(fs_range / (2 ** bits - 1) * 1e3)} mV and {fmt(6.02 * bits)} dB", f"{fmt(fs_range / bits * 1e3)} mV and {fmt(sqnr)} dB", f"{fmt(lsb * 1e3)} mV and {fmt(20 * math.log10(2 ** bits) * 2)} dB"], 0,
    f"The converter has 2¹² = 4,096 steps, so one LSB is 5/4,096 = {fmt(lsb * 1e3)} mV. Quantization error is spread uniformly over ±½ LSB, with rms value LSB/√12, and for a full-scale sine wave the ratio of signal to that noise is SQNR = 6.02N + 1.76 dB = 6.02 × 12 + 1.76 = {fmt(sqnr)} dB. Each extra bit buys about 6 dB. "
    f"The option {fmt(6.02 * bits)} dB drops the 1.76 dB that the sinusoid's crest factor contributes; {fmt(fs_range / bits * 1e3)} mV divides by the number of bits instead of by the number of steps.",
    "Signal Processing, sampling and quantization (resolution, SQNR)", 2))

if __name__ == "__main__":
    replace_questions(qs)
    print(len(qs), "rewritten:", ", ".join(q.id for q in qs))
