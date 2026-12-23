"""Circuit Analysis, batch 2: problems with figures (circuits-035 to
circuits-048) and figures added to five existing questions.

Multi-step problems in the style of the exam: node and mesh analysis from a
diagram, Thevenin with a two-stage network, superposition, a bridge, RC and
RL transients with a switch, a time constant that needs a Thevenin
resistance, a series AC circuit from impedances, delta-wye, complex power,
maximum power transfer, a capacitor network and a ladder.

Run from tools/bank:  python3 circuits_batch2.py
"""
import cmath
import math

import numpy as np

from common import Q, cfmt, drop_questions, fmt, numeric_options, pfmt, replace_questions, write_batch
from fig import ACCENT, Fig, figure

qs: list[Q] = []
n = 34


def nid() -> str:
    global n
    n += 1
    return f"circuits-{n:03d}"


# --------------------------------------------------------------- figures for existing questions
def fig_thevenin_divider():
    f = Fig(340, 170)
    f.vsource(70, 140, 70, 40, "12 V"); f.resistor(70, 40, 170, 40, "4 Ω"); f.wire(170, 40, 240, 40)
    f.resistor(170, 40, 170, 140, "6 Ω", side=-1); f.wire(70, 140, 240, 140)
    f.terminal(240, 40, "a"); f.terminal(240, 140, "b")
    return figure(f, "A 12 V source in series with 4 Ω; a 6 Ω resistor across terminals a and b.")


def fig_current_divider():
    f = Fig(340, 170)
    f.isource(70, 140, 70, 40, "6 A"); f.wire(70, 40, 250, 40); f.wire(70, 140, 250, 140)
    f.resistor(160, 40, 160, 140, "3 Ω"); f.resistor(250, 40, 250, 140, "6 Ω", side=-1)
    f.ilabel(250, 55, 250, 95, "I₆", side=1, offset=18)
    return figure(f, "A 6 A current source feeding a 3 Ω and a 6 Ω resistor in parallel; the current I₆ in the 6 Ω resistor is marked.")


def fig_ladder():
    f = Fig(360, 170)
    f.terminal(40, 40, "a", anchor="end"); f.terminal(40, 140, "b", anchor="end")
    f.resistor(40, 40, 140, 40, "8 Ω"); f.wire(140, 40, 240, 40); f.resistor(240, 40, 320, 40, "4 Ω")
    f.resistor(140, 40, 140, 140, "8 Ω", side=-1); f.resistor(320, 40, 320, 140, "4 Ω", side=-1)
    f.wire(40, 140, 320, 140)
    return figure(f, "From terminals a-b: 8 Ω in series, then 8 Ω to the bottom rail, then 4 Ω in series with 4 Ω to the bottom rail.")


def fig_norton_thevenin_r():
    f = Fig(340, 170)
    f.isource(70, 140, 70, 40, "2 A"); f.wire(70, 40, 150, 40); f.resistor(150, 40, 150, 140, "10 Ω", side=-1)
    f.resistor(150, 40, 250, 40, "5 Ω"); f.wire(70, 140, 250, 140); f.terminal(250, 40, "a"); f.terminal(250, 140, "b")
    return figure(f, "A 2 A current source in parallel with 10 Ω, then 5 Ω in series to terminals a and b.")


def fig_norton():
    f = Fig(340, 170)
    f.vsource(70, 140, 70, 40, "20 V"); f.resistor(70, 40, 170, 40, "5 Ω"); f.wire(170, 40, 240, 40)
    f.resistor(170, 40, 170, 140, "20 Ω", side=-1); f.wire(70, 140, 240, 140); f.terminal(240, 40, "a"); f.terminal(240, 140, "b")
    return figure(f, "A 20 V source in series with 5 Ω; a 20 Ω resistor across terminals a and b.")


existing = [
    Q("circuits-001", "circuits", "Thevenin equivalent",
      "For the circuit shown, the Thevenin equivalent seen at terminals a-b is most nearly:",
      ["12 V in series with 10 Ω", "7.2 V in series with 10 Ω", "4.8 V in series with 2.4 Ω", "7.2 V in series with 2.4 Ω"], 3,
      "The open-circuit voltage is the divider voltage across the 6 Ω resistor: V_th = 12 × 6/(4 + 6) = 7.2 V. With the source replaced by a short, the terminals see 4 Ω in parallel with 6 Ω: R_th = (4 × 6)/(4 + 6) = 2.4 Ω. "
      "The option with 10 Ω adds the resistors in series, which is what a short across a-b would see from the source, not what a load sees from the terminals.",
      "Circuit Analysis, Thevenin and Norton equivalents", 1, figure=fig_thevenin_divider()),
    Q("circuits-006", "circuits", "current divider",
      "For the circuit shown, the current I₆ in the 6 Ω resistor is most nearly:",
      ["1 A", "2 A", "3 A", "4 A"], 1,
      "In a current divider the current splits in inverse proportion to resistance: I₆ = I × R₃/(R₃ + R₆) = 6 × 3/(3 + 6) = 2 A, and the 3 Ω branch carries the other 4 A. Check: both branches see the same voltage, 2 × 6 = 4 × 3 = 12 V. "
      "The option 4 A is the current in the 3 Ω branch; 3 A splits the current equally, which only happens for equal resistors.",
      "Circuit Analysis, current divider", 1, figure=fig_current_divider()),
    Q("circuits-010", "circuits", "ladder network",
      "The resistance seen at terminals a-b of the ladder shown is most nearly:",
      ["8 Ω", "12 Ω", "16 Ω", "24 Ω"], 1,
      "Start farthest from the terminals: 4 + 4 = 8 Ω. That 8 Ω is in parallel with the 8 Ω across the rails: 8 × 8/(8 + 8) = 4 Ω. Add the series 8 Ω: R_ab = 12 Ω. "
      "The option 24 Ω adds everything in series; 16 Ω forgets that the two 8 Ω paths are in parallel.",
      "Circuit Analysis, series and parallel combinations", 1, figure=fig_ladder()),
    Q("circuits-011", "circuits", "Norton equivalent",
      "For the circuit shown, the Norton current seen at terminals a-b is most nearly:",
      ["0.8 A", "1 A", "4 A", "5 A"], 2,
      "The Norton current is the short-circuit current at the terminals. With a-b shorted, the 20 Ω is bypassed and I_N = 20/5 = 4 A. The same answer comes through Thevenin: V_th = 20 × 20/25 = 16 V, R_th = 5 ∥ 20 = 4 Ω, I_N = V_th/R_th = 4 A. "
      "The option 0.8 A is the current the 20 Ω draws with the terminals open; 1 A divides by the sum of the resistors.",
      "Circuit Analysis, Thevenin and Norton equivalents", 2, figure=fig_norton()),
    Q("circuits-013", "circuits", "Thevenin resistance",
      "For the circuit shown, the Thevenin resistance seen at terminals a-b is most nearly:",
      ["3.33 Ω", "5 Ω", "10 Ω", "15 Ω"], 3,
      "To find R_th, turn off the independent source: a current source becomes an open circuit. Looking in from the terminals, the 5 Ω is then in series with the 10 Ω, so R_th = 15 Ω. The Thevenin voltage is the open-circuit voltage, 2 A × 10 Ω = 20 V, since no current flows in the 5 Ω with a-b open. "
      "The option 3.33 Ω treats the resistors as parallel; 10 Ω and 5 Ω each ignore one of them.",
      "Circuit Analysis, Thevenin and Norton equivalents", 2, figure=fig_norton_thevenin_r()),
]

# --------------------------------------------------------------- new questions with figures
# 1. node voltage
f = Fig(340, 180)
f.vsource(70, 150, 70, 50, "12 V"); f.wire(70, 50, 130, 50); f.resistor(130, 50, 210, 50, "2 Ω")
f.dot(210, 50); f.text(214, 40, "V₁", color=ACCENT, weight="bold", anchor="start")
f.resistor(210, 50, 210, 150, "6 Ω", side=-1); f.wire(210, 50, 290, 50); f.isource(290, 150, 290, 50, "3 A", side=-1)
f.wire(70, 150, 290, 150); f.ground(170, 150)
V1 = 54 / 4
qs.append(Q(nid(), "circuits", "node-voltage analysis",
    "For the circuit shown, the node voltage V₁ is most nearly:",
    *numeric_options(V1, [9, 18, 4.5], "V"),
    f"Write KCL at V₁ with currents leaving the node: (V₁ − 12)/2 + V₁/6 − 3 = 0. Multiply by 6: 3V₁ − 36 + V₁ − 18 = 0, so 4V₁ = 54 and V₁ = {fmt(V1)} V. "
    f"The 3 A source enters the node, which is why it appears with a minus sign among the leaving currents. The option 9 V forgets the current source; 4.5 V is the current source alone (3 A × 2 ∥ 6) without the voltage source.",
    "Circuit Analysis, node-voltage method", 2, figure=figure(f, "A 12 V source through 2 Ω to node V₁; 6 Ω from V₁ to ground; a 3 A current source injecting current into V₁.")))

# 2. mesh analysis
f = Fig(340, 180)
f.vsource(70, 150, 70, 50, "10 V"); f.resistor(70, 50, 180, 50, "2 Ω"); f.resistor(180, 50, 180, 150, "4 Ω", side=-1)
f.resistor(180, 50, 290, 50, "3 Ω"); f.vsource(290, 50, 290, 150, "5 V", plus="start", side=-1); f.wire(70, 150, 290, 150)
f.text(125, 108, "I₁", color=ACCENT, weight="bold"); f.text(235, 108, "I₂", color=ACCENT, weight="bold")
f.path("M 112 96 A 14 14 0 1 1 112 118", color=ACCENT, width=1.5); f.path("M 222 96 A 14 14 0 1 1 222 118", color=ACCENT, width=1.5)
A = np.array([[6.0, -4.0], [-4.0, 7.0]]); b = np.array([10.0, -5.0])
I1, I2 = np.linalg.solve(A, b)
I4 = I1 - I2
qs.append(Q(nid(), "circuits", "mesh-current analysis",
    "For the circuit shown, with the mesh currents I₁ and I₂ both clockwise, the current through the 4 Ω resistor (downward) is most nearly:",
    *numeric_options(I4, [I1, I2, I1 + I2], "A"),
    f"Mesh 1 (clockwise): 10 − 2I₁ − 4(I₁ − I₂) = 0, so 6I₁ − 4I₂ = 10. Mesh 2 (clockwise): −4(I₂ − I₁) − 3I₂ − 5 = 0, so −4I₁ + 7I₂ = −5; the 5 V source is entered at its + terminal going round the loop, hence a drop. "
    f"Solving: I₁ = {fmt(I1)} A and I₂ = {fmt(I2)} A. The 4 Ω resistor carries I₁ downward and I₂ upward, so its current is I₁ − I₂ = {fmt(I4)} A downward. The option {fmt(I1 + I2)} A adds the mesh currents instead of subtracting them.",
    "Circuit Analysis, mesh-current method", 2, figure=figure(f, "Two meshes: left mesh with a 10 V source and 2 Ω, right mesh with 3 Ω and a 5 V source (positive at the top); a 4 Ω resistor shared between them.")))

# 3. Thevenin, two stages
f = Fig(340, 180)
f.vsource(60, 150, 60, 50, "20 V"); f.resistor(60, 50, 150, 50, "4 Ω"); f.resistor(150, 50, 150, 150, "12 Ω", side=-1)
f.resistor(150, 50, 250, 50, "3 Ω"); f.wire(250, 50, 290, 50); f.wire(60, 150, 290, 150)
f.terminal(290, 50, "a"); f.terminal(290, 150, "b")
qs.append(Q(nid(), "circuits", "Thevenin equivalent",
    "For the circuit shown, the Thevenin equivalent at terminals a-b is:",
    ["15 V in series with 6 Ω", "20 V in series with 7 Ω", "15 V in series with 3 Ω", "20 V in series with 19 Ω"], 0,
    "With a-b open no current flows in the 3 Ω, so V_th is the divider voltage across the 12 Ω: 20 × 12/(4 + 12) = 15 V. For R_th, short the source: from the terminals the 3 Ω is in series with 4 ∥ 12 = 3 Ω, so R_th = 6 Ω. "
    "The option with 3 Ω forgets the 4 ∥ 12 behind the 3 Ω; the options with 20 V ignore the divider.",
    "Circuit Analysis, Thevenin and Norton equivalents", 2, figure=figure(f, "A 20 V source in series with 4 Ω, a 12 Ω resistor across the rails, then 3 Ω in series to terminal a; b on the bottom rail.")))

# 4. superposition
f = Fig(340, 180)
f.vsource(60, 150, 60, 50, "9 V"); f.resistor(60, 50, 150, 50, "3 Ω"); f.wire(150, 50, 190, 50); f.dot(190, 50)
f.resistor(190, 50, 190, 150, "2 Ω", side=-1); f.ilabel(190, 70, 190, 110, "I", side=1, offset=18)
f.resistor(190, 50, 280, 50, "6 Ω"); f.vsource(280, 50, 280, 150, "18 V", plus="start", side=-1); f.wire(60, 150, 280, 150)
Vn = 36 / 6
qs.append(Q(nid(), "circuits", "superposition",
    "For the circuit shown, the current I in the 2 Ω resistor is most nearly:",
    *numeric_options(Vn / 2, [1.5, 4.5, 9], "A"),
    f"By superposition: with the 18 V source shorted, the 9 V source sees 3 Ω in series with 6 ∥ 2 = 1.5 Ω, so the node voltage is 9 × 1.5/4.5 = 3 V. With the 9 V source shorted, the 18 V source sees 6 Ω in series with 3 ∥ 2 = 1.2 Ω, so the node voltage is 18 × 1.2/7.2 = 3 V. "
    f"Both contributions push current down through the 2 Ω, so the node voltage is 6 V and I = 6/2 = {fmt(Vn/2)} A. A single KCL equation gives the same: (V − 9)/3 + (V − 18)/6 + V/2 = 0 → V = 6 V. The option 1.5 A is one source's contribution alone.",
    "Circuit Analysis, superposition", 2, figure=figure(f, "A 9 V source through 3 Ω and an 18 V source through 6 Ω both feed a node; a 2 Ω resistor from the node to the bottom rail carries the current I.")))

# 5. bridge
f = Fig(340, 200)
f.vsource(50, 170, 50, 30, "12 V"); f.wire(50, 30, 190, 30); f.wire(50, 170, 190, 170)
f.resistor(190, 30, 120, 100, "100 Ω", side=-1, offset=22); f.resistor(120, 100, 190, 170, "200 Ω", side=-1, offset=22)
f.resistor(190, 30, 260, 100, "300 Ω", side=1, offset=22); f.resistor(260, 100, 190, 170, "400 Ω", side=1, offset=22)
f.terminal(120, 100, "c", anchor="end", dx=10); f.terminal(260, 100, "d", anchor="start", dx=10)
f.dot(190, 30); f.dot(190, 170)
Vc, Vd = 12 * 200 / 300, 12 * 400 / 700
qs.append(Q(nid(), "circuits", "Wheatstone bridge",
    "In the bridge shown, nothing is connected between c and d. The voltage V_cd (c with respect to d) is most nearly:",
    *numeric_options(Vc - Vd, [0, Vc, Vd], "V"),
    f"With c-d open, each side of the bridge is a plain voltage divider from the 12 V. On the left, V_c = 12 × 200/(100 + 200) = {fmt(Vc)} V. On the right, V_d = 12 × 400/(300 + 400) = {fmt(Vd)} V. So V_cd = {fmt(Vc)} − {fmt(Vd)} = {fmt(Vc - Vd)} V. "
    f"The bridge would be balanced (V_cd = 0) only if 100/200 = 300/400, which it is not; it balances with 600 Ω in place of the 400 Ω.",
    "Circuit Analysis, voltage divider and bridge circuits", 2, figure=figure(f, "A Wheatstone bridge fed by 12 V: left branch 100 Ω over 200 Ω with midpoint c; right branch 300 Ω over 400 Ω with midpoint d.")))

# 6. RC charging
f = Fig(340, 180)
f.vsource(60, 150, 60, 50, "24 V"); f.switch(60, 50, 150, 50, "t = 0"); f.resistor(150, 50, 250, 50, "10 kΩ")
f.capacitor(250, 50, 250, 150, "100 µF", side=-1); f.wire(60, 150, 250, 150); f.vlabel(285, 70, 285, 130, "v_C", side=-1, offset=0)
vc = 24 * (1 - math.exp(-2))
qs.append(Q(nid(), "circuits", "RC transient",
    "In the circuit shown, the capacitor is uncharged and the switch closes at t = 0. The capacitor voltage at t = 2 s is most nearly:",
    *numeric_options(vc, [24 * math.exp(-2), 24 * (1 - math.exp(-1)), 24], "V"),
    f"The time constant is τ = RC = 10 × 10³ × 100 × 10⁻⁶ = 1 s. Charging from zero toward the final value 24 V: v_C(t) = 24(1 − e^(−t/τ)), so v_C(2) = 24(1 − e⁻²) = 24 × 0.8647 = {fmt(vc)} V. "
    f"The option {fmt(24*math.exp(-2))} V is the part still to go, 24e⁻²; {fmt(24*(1-math.exp(-1)))} V is the voltage after one time constant, not two.",
    "Circuit Analysis, transients (RC circuits)", 2, figure=figure(f, "A 24 V source, a switch that closes at t = 0, a 10 kΩ resistor and a 100 µF capacitor in series; v_C is marked across the capacitor.")))

# 7. RL: steady state then decay
f = Fig(370, 180)
f.vsource(60, 150, 60, 50, "20 V"); f.resistor(60, 50, 150, 50, "4 Ω"); f.switch(150, 50, 230, 50, "opens at t = 0")
f.dot(230, 50); f.resistor(230, 50, 230, 150, "6 Ω", side=-1); f.wire(230, 50, 300, 50); f.inductor(300, 50, 300, 150, "2 H", side=-1)
f.wire(60, 150, 300, 150); f.ilabel(300, 65, 300, 105, "i_L", side=1, offset=18)
i0 = 20 / 4
tau = 2 / 6
i02 = i0 * math.exp(-0.2 / tau)
qs.append(Q(nid(), "circuits", "RL transient",
    "In the circuit shown, the switch has been closed for a long time and opens at t = 0. The inductor current at t = 0.2 s is most nearly:",
    *numeric_options(i02, [i0, i0 * math.exp(-1), 20 / 10 * math.exp(-0.2 / tau)], "A"),
    f"Before t = 0 the inductor is a short at DC, so it bypasses the 6 Ω and carries i_L(0⁻) = 20/4 = {fmt(i0)} A; an inductor's current cannot jump, so i_L(0⁺) = {fmt(i0)} A too. After the switch opens the source is gone and the inductor discharges through the 6 Ω alone: τ = L/R = 2/6 = {fmt(tau)} s. "
    f"So i_L(t) = {fmt(i0)}e^(−t/τ) and i_L(0.2) = {fmt(i0)}e^(−0.6) = {fmt(i02)} A. The option {fmt(i0*math.exp(-1))} A uses one full time constant; the smaller option uses 4 + 6 = 10 Ω for the initial current, but the 6 Ω carried nothing while the inductor shorted it.",
    "Circuit Analysis, transients (RL circuits)", 3, figure=figure(f, "A 20 V source and 4 Ω feed, through a switch that opens at t = 0, a node with a 6 Ω resistor and a 2 H inductor in parallel to the bottom rail.")))

# 8. time constant with Thevenin
f = Fig(340, 180)
f.vsource(60, 150, 60, 50, "12 V"); f.resistor(60, 50, 160, 50, "3 Ω"); f.wire(160, 50, 250, 50)
f.resistor(160, 50, 160, 150, "6 Ω", side=-1); f.capacitor(250, 50, 250, 150, "50 µF", side=-1); f.wire(60, 150, 250, 150)
tau2 = 2 * 50e-6
qs.append(Q(nid(), "circuits", "RC time constant",
    "The capacitor in the circuit shown is initially uncharged and the source is connected at t = 0. The time constant of the capacitor voltage is most nearly:",
    *numeric_options(tau2 * 1e6, [6 * 50, 3 * 50, 9 * 50], "µs"),
    f"The capacitor sees the Thevenin resistance of the rest of the circuit: with the source shorted, 3 Ω in parallel with 6 Ω = 2 Ω. So τ = R_th C = 2 × 50 × 10⁻⁶ = {fmt(tau2*1e6)} µs, and the capacitor charges toward V_th = 12 × 6/9 = 8 V, not 12 V. "
    f"The options 150, 300 and 450 µs use 3 Ω, 6 Ω and 3 + 6 Ω: the resistance that matters is the parallel combination seen from the capacitor.",
    "Circuit Analysis, transients (time constant, Thevenin seen by the capacitor)", 2, figure=figure(f, "A 12 V source in series with 3 Ω; a 6 Ω resistor and a 50 µF capacitor each across the rails after it.")))

# 9. AC series circuit
f = Fig(360, 180)
f.vsource(90, 150, 90, 50, "100∠0° V", ac=True); f.wire(90, 50, 140, 50); f.ilabel(100, 50, 130, 50, "I", offset=12)
f.resistor(140, 50, 220, 50, "30 Ω"); f.inductor(220, 50, 300, 50, "j40 Ω"); f.capacitor(300, 50, 300, 150, "−j20 Ω", side=-1); f.wire(90, 150, 300, 150)
Z = complex(30, 20)
I = 100 / Z
qs.append(Q(nid(), "circuits", "AC steady state, series impedance",
    "For the circuit shown, operating in sinusoidal steady state, the current I is most nearly:",
    [f"{pfmt(I, 'A')}", "2 ∠−53.1° A", f"{fmt(abs(I))} ∠{fmt(abs(math.degrees(cmath.phase(I))))}° A", "1.41 ∠−63.4° A"], 0,
    f"Add the impedances: Z = 30 + j40 − j20 = {cfmt(Z, 'Ω')} = {pfmt(Z, 'Ω')}. Then I = V/Z = 100∠0°/{pfmt(Z)} = {pfmt(I, 'A')}: the current lags the voltage because the net reactance is inductive. "
    f"The option with +33.7° has the current leading, which would need a capacitive net reactance; 2 ∠−53.1° uses only the inductor's j40 Ω with the 30 Ω.",
    "Circuit Analysis, AC steady state (impedance, phasors)", 2, figure=figure(f, "A 100∠0° V source in series with 30 Ω, j40 Ω and −j20 Ω; the current I is marked.")))

# 10. delta-wye
f = Fig(340, 200)
f.terminal(40, 100, "A", anchor="end"); f.wire(40, 100, 80, 100)
f.resistor(80, 100, 160, 40, "30 Ω", offset=20); f.resistor(80, 100, 160, 160, "30 Ω", side=-1, offset=22); f.resistor(160, 40, 160, 160, "30 Ω", side=-1)
f.resistor(160, 40, 260, 100, "10 Ω", offset=22); f.resistor(160, 160, 260, 100, "20 Ω", side=-1, offset=22); f.wire(260, 100, 300, 100); f.terminal(300, 100, "D")
f.dot(160, 40); f.dot(160, 160); f.dot(80, 100); f.dot(260, 100); f.text(160, 30, "B", size=12); f.text(160, 178, "C", size=12)
R_AD = 10 + (20 * 30) / (20 + 30)
qs.append(Q(nid(), "circuits", "delta-wye transformation",
    "The resistance between terminals A and D of the network shown is most nearly:",
    *numeric_options(R_AD, [25, 17.5, 30], "Ω"),
    f"The three 30 Ω resistors between A, B and C form a delta that is neither in series nor in parallel with the rest. Convert it to a wye: each wye resistor is 30 × 30/(30 + 30 + 30) = 10 Ω from A, B and C to a new centre node. From A: 10 Ω to the centre, then two paths to D, 10 + 10 = 20 Ω through B and 10 + 20 = 30 Ω through C, in parallel: 20 ∥ 30 = 12 Ω. "
    f"R_AD = 10 + 12 = {fmt(R_AD)} Ω. The option 25 Ω treats the 10 Ω and 20 Ω branches as parallel with nothing in front of them.",
    "Circuit Analysis, delta-wye transformation", 3, figure=figure(f, "Terminal A connects to B and C through 30 Ω each, B and C are joined by 30 Ω; B reaches D through 10 Ω and C reaches D through 20 Ω.")))

# 11. complex power
f = Fig(360, 180)
f.vsource(90, 150, 90, 50, "240∠0° V", ac=True); f.wire(90, 50, 180, 50); f.resistor(180, 50, 260, 50, "8 Ω"); f.inductor(260, 50, 260, 150, "j6 Ω", side=-1)
f.wire(90, 150, 260, 150); f.ilabel(110, 50, 160, 50, "I", offset=12)
Zl = complex(8, 6)
Il = 240 / Zl
S = 240 * Il.conjugate()
qs.append(Q(nid(), "circuits", "complex power",
    "The source in the circuit shown is 240 V rms. The apparent power delivered to the load and its power factor are most nearly:",
    [f"{fmt(abs(S)/1e3)} kVA at 0.8 lagging", f"{fmt(S.real/1e3)} kVA at 0.8 lagging", f"{fmt(abs(S)/1e3)} kVA at 0.6 lagging", f"{fmt(abs(S)/1e3)} kVA at 0.8 leading"], 0,
    f"Z = 8 + j6 = {pfmt(Zl, 'Ω')}, so I = 240/10 = {fmt(abs(Il))} A rms lagging by 36.9°. Apparent power S = VI = 240 × {fmt(abs(Il))} = {fmt(abs(S))} VA = {fmt(abs(S)/1e3)} kVA; the power factor is cos 36.9° = R/|Z| = 8/10 = 0.8, lagging because the load is inductive. "
    f"Real power P = I²R = {fmt(abs(Il)**2*8)} W and reactive power Q = I²X = {fmt(abs(Il)**2*6)} var; the option {fmt(S.real/1e3)} kVA is P mislabelled as apparent power.",
    "Circuit Analysis, AC power (complex power, power factor)", 2, figure=figure(f, "A 240∠0° V source feeding 8 Ω in series with j6 Ω; the current I is marked.")))

# 12. max power transfer with network
f = Fig(340, 180)
f.vsource(60, 150, 60, 50, "24 V"); f.resistor(60, 50, 150, 50, "6 Ω"); f.resistor(150, 50, 150, 150, "12 Ω", side=-1)
f.resistor(150, 50, 240, 50, "2 Ω"); f.wire(240, 50, 280, 50); f.resistor(280, 50, 280, 150, "R_L", side=-1); f.wire(60, 150, 280, 150)
Vth = 24 * 12 / 18
Rth = 6 * 12 / 18 + 2
Pmax = Vth**2 / (4 * Rth)
qs.append(Q(nid(), "circuits", "maximum power transfer",
    "In the circuit shown, R_L is adjusted for maximum power. The value of R_L and the power it then absorbs are most nearly:",
    [f"{fmt(Rth)} Ω and {fmt(Pmax)} W", f"4 Ω and {fmt(Vth**2/(4*4))} W", f"{fmt(Rth)} Ω and {fmt(Vth**2/Rth)} W", f"2 Ω and {fmt(24**2/(4*2*2))} W"], 0,
    f"First reduce everything left of R_L to a Thevenin equivalent. V_th = 24 × 12/(6 + 12) = {fmt(Vth)} V (no current in the 2 Ω with the load removed). R_th = 6 ∥ 12 + 2 = 4 + 2 = {fmt(Rth)} Ω. Maximum power transfer needs R_L = R_th = {fmt(Rth)} Ω, and then P_max = V_th²/(4R_th) = {fmt(Vth)}²/(4 × {fmt(Rth)}) = {fmt(Pmax)} W. "
    f"The option with {fmt(Vth**2/Rth)} W forgets the factor of 4 (the load gets half the voltage); 4 Ω forgets the 2 Ω in series.",
    "Circuit Analysis, maximum power transfer", 3, figure=figure(f, "A 24 V source in series with 6 Ω, a 12 Ω resistor across the rails, then 2 Ω in series to a load resistor R_L.")))

# 13. capacitor network energy
f = Fig(340, 180)
f.vsource(60, 150, 60, 50, "12 V"); f.wire(60, 50, 270, 50); f.wire(60, 150, 270, 150)
f.capacitor(160, 50, 160, 95, "6 µF", side=-1); f.capacitor(160, 105, 160, 150, "3 µF", side=-1); f.wire(160, 95, 160, 105)
f.capacitor(270, 50, 270, 150, "4 µF", side=-1)
Ceq = 6 * 3 / 9 + 4
W = 0.5 * Ceq * 1e-6 * 144
qs.append(Q(nid(), "circuits", "capacitor networks",
    "The total energy stored in the three capacitors of the circuit shown is most nearly:",
    *numeric_options(W * 1e6, [0.5 * 2 * 144, 0.5 * 13 * 144, 0.5 * 4 * 144], "µJ"),
    f"The 6 µF and 3 µF in series combine to 6 × 3/(6 + 3) = 2 µF; in parallel with the 4 µF that gives C_eq = {fmt(Ceq)} µF across 12 V. Energy W = ½C_eq V² = ½ × {fmt(Ceq)} × 10⁻⁶ × 12² = {fmt(W*1e6)} µJ. "
    f"The option {fmt(0.5*13*144)} µJ adds all three capacitors as if they were in parallel; {fmt(0.5*2*144)} µJ and {fmt(0.5*4*144)} µJ are the two branches on their own.",
    "Circuit Analysis, capacitors in series and parallel, stored energy", 2, figure=figure(f, "A 12 V source across two branches: 6 µF in series with 3 µF, and a 4 µF capacitor.")))

# 14. ladder with source, current in a branch
f = Fig(360, 180)
f.vsource(50, 150, 50, 50, "36 V"); f.resistor(50, 50, 140, 50, "6 Ω"); f.dot(140, 50)
f.resistor(140, 50, 140, 150, "12 Ω", side=-1); f.resistor(140, 50, 240, 50, "4 Ω"); f.resistor(240, 50, 240, 150, "8 Ω", side=-1)
f.wire(50, 150, 240, 150); f.ilabel(240, 65, 240, 105, "I₈", side=1, offset=18)
Rright = 12.0
Rp = 12 * 12 / 24
Itot = 36 / (6 + Rp)
Vnode = Itot * Rp
I8 = Vnode / Rright
qs.append(Q(nid(), "circuits", "series-parallel reduction",
    "For the circuit shown, the current I₈ in the 8 Ω resistor is most nearly:",
    *numeric_options(I8, [Itot, 2.25, 1], "A"),
    f"Reduce from the far end: 4 + 8 = 12 Ω, in parallel with the 12 Ω gives {fmt(Rp)} Ω, in series with the 6 Ω gives {fmt(6 + Rp)} Ω. The source current is 36/{fmt(6 + Rp)} = {fmt(Itot)} A and the node voltage after the 6 Ω is {fmt(Itot)} × {fmt(Rp)} = {fmt(Vnode)} V. That node drives the 4 + 8 = 12 Ω branch: I₈ = {fmt(Vnode)}/12 = {fmt(I8)} A. "
    f"The option {fmt(Itot)} A is the total source current; the two branches happen to split it equally here because both are 12 Ω.",
    "Circuit Analysis, series and parallel combinations, current divider", 2, figure=figure(f, "A 36 V source in series with 6 Ω feeds a node; from the node, 12 Ω to the bottom rail and 4 Ω in series with 8 Ω to the bottom rail; I₈ marked in the 8 Ω.")))

assert len(qs) == 14, len(qs)
drop_questions([q.id for q in qs])
replace_questions(existing)
write_batch(qs)
