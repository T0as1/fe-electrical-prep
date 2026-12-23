"""Circuit Analysis (DC and AC steady state), batch 1: circuits-003 to circuits-034.

Sub-topics from the official list: KCL and KVL; series and parallel
equivalents; Thevenin and Norton; node and loop analysis; waveform analysis
(rms, average, frequency, phase, wavelength); phasors; impedance; plus AC
power, which the exam puts under the same heading in practice.

Run from the repo root:  python3 tools/bank/circuits_batch1.py
"""
import math

from common import Q, cfmt, fmt, numeric_options, pfmt, polar, rect, write_batch

qs: list[Q] = []
n = 2  # last id already in the bank


def nid() -> str:
    global n
    n += 1
    return f"circuits-{n:03d}"


# ---------------------------------------------------------------- KCL and KVL
# KVL: single loop, 24 V, 2 + 4 + 6 Ω.
I = 24 / 12
v4 = I * 4
opts, ans = numeric_options(v4, [24 * 2 / 12, 24 * 6 / 12, 24 * 4 / 6], "V")
qs.append(Q(nid(), "circuits", "Kirchhoff's voltage law",
    "A single loop contains a 24 V source and three resistors of 2 Ω, 4 Ω and 6 Ω in series. The voltage across the 4 Ω resistor is most nearly:",
    opts, ans,
    f"KVL around the loop: 24 = I(2 + 4 + 6), so I = 24/12 = {fmt(I)} A, the same in every element of a series loop. "
    f"The 4 Ω resistor drops V = IR = {fmt(I)} × 4 = {fmt(v4)} V. The three drops, 4 V, 8 V and 12 V, add back to 24 V. "
    f"The option {fmt(24*4/6)} V uses only the 2 Ω and 4 Ω in the divider and forgets the 6 Ω, a common slip.",
    "Circuit Analysis, Kirchhoff's laws and the voltage divider", 1))

# KVL with opposing sources.
I = (12 - 5) / (3 + 4)
opts, ans = numeric_options(I, [12 / 7, (12 + 5) / 7, 12 / 3.5], "A")
qs.append(Q(nid(), "circuits", "Kirchhoff's voltage law",
    "A loop contains a 12 V source, a 5 V source connected so that it opposes the 12 V source, and resistors of 3 Ω and 4 Ω. The loop current is most nearly:",
    opts, ans,
    f"Going around the loop, the two sources oppose, so the net driving voltage is 12 − 5 = 7 V across a total resistance of 3 + 4 = 7 Ω: "
    f"I = 7/7 = {fmt(I)} A. The option {fmt(17/7)} A adds the sources instead of subtracting them; {fmt(12/7)} A ignores the 5 V source.",
    "Circuit Analysis, Kirchhoff's voltage law", 1))

# KCL at a node with a current source.
qs.append(Q(nid(), "circuits", "Kirchhoff's current law",
    "At a node, 4 A enters through one branch and 7 A enters through a second. A third branch carries 3 A away from the node. The current in the fourth branch is:",
    ["3 A toward the node", "8 A away from the node", "8 A toward the node", "14 A away from the node"], 1,
    "KCL: the currents entering a node equal the currents leaving it. Entering: 4 + 7 = 11 A. Leaving so far: 3 A. "
    "The fourth branch must carry the remaining 11 − 3 = 8 A away from the node. "
    "The option 14 A adds all three currents as if they all entered.",
    "Circuit Analysis, Kirchhoff's current law", 1))

# Current divider.
i6 = 6 * 3 / (3 + 6)
opts, ans = numeric_options(i6, [6 * 6 / 9, 3.0, 1.0], "A")
qs.append(Q(nid(), "circuits", "current divider",
    "A 6 A current source feeds two resistors in parallel, 3 Ω and 6 Ω. The current in the 6 Ω resistor is most nearly:",
    opts, ans,
    f"In a current divider the current takes the path of least resistance in proportion: I₆ = I × R₃/(R₃ + R₆) = 6 × 3/(3 + 6) = {fmt(i6)} A, "
    f"and the 3 Ω branch carries the other {fmt(6-i6)} A. Check: both branches see the same voltage, 2 × 6 = 4 × 3 = 12 V. "
    f"The option {fmt(6*6/9)} A applies the divider with the resistances swapped.",
    "Circuit Analysis, current divider", 1))

# ------------------------------------------------- series and parallel equivalents
req = 10 + (20 * 30) / (20 + 30)
opts, ans = numeric_options(req, [20 * 30 / 50, 60.0, 10 + 25], "Ω")
qs.append(Q(nid(), "circuits", "series and parallel resistance",
    "A 10 Ω resistor is in series with the parallel combination of 20 Ω and 30 Ω. The equivalent resistance is most nearly:",
    opts, ans,
    f"Parallel first: 20 ∥ 30 = (20 × 30)/(20 + 30) = {fmt(20*30/50)} Ω. Then the series 10 Ω adds: 10 + 12 = {fmt(req)} Ω. "
    f"The option 60 Ω adds all three in series; 35 Ω averages the parallel pair instead of combining it.",
    "Circuit Analysis, series and parallel equivalent circuits", 1))

req3 = 1 / (1 / 4 + 1 / 6 + 1 / 12)
opts, ans = numeric_options(req3, [22.0, 4.0, 1 / (1 / 4 + 1 / 6)], "Ω")
qs.append(Q(nid(), "circuits", "parallel resistance",
    "Three resistors of 4 Ω, 6 Ω and 12 Ω are connected in parallel. The equivalent resistance is most nearly:",
    opts, ans,
    f"1/R = 1/4 + 1/6 + 1/12 = 3/12 + 2/12 + 1/12 = 6/12 = 1/2, so R = {fmt(req3)} Ω. "
    f"A parallel equivalent is always smaller than the smallest branch, which rules out 4 Ω and 22 Ω at a glance; "
    f"{fmt(1/(1/4+1/6))} Ω leaves out the 12 Ω branch.",
    "Circuit Analysis, series and parallel equivalent circuits", 1))

cs = 6 * 3 / (6 + 3)
opts, ans = numeric_options(cs, [9.0, 4.5, 18.0], "µF")
qs.append(Q(nid(), "circuits", "capacitors in series",
    "A 6 µF capacitor and a 3 µF capacitor are connected in series. The equivalent capacitance is most nearly:",
    opts, ans,
    f"Capacitors in series combine like resistors in parallel: C = (6 × 3)/(6 + 3) = {fmt(cs)} µF, smaller than either. "
    f"The option 9 µF is the parallel combination; 4.5 µF is the average, and 18 µF the product.",
    "Circuit Analysis, series and parallel capacitors", 1))

ladder = 8 + ((4 + 4) * 8) / ((4 + 4) + 8)
opts, ans = numeric_options(ladder, [8.0, 16.0, 24.0], "Ω")
qs.append(Q(nid(), "circuits", "ladder network",
    "Working back from the far end of a ladder: two 4 Ω resistors in series are in parallel with an 8 Ω resistor, and that combination is in series with another 8 Ω resistor to the source. The resistance seen by the source is most nearly:",
    opts, ans,
    f"Start farthest from the source: 4 + 4 = 8 Ω. That 8 Ω in parallel with the 8 Ω gives 4 Ω. Add the series 8 Ω: {fmt(ladder)} Ω. "
    f"The option 24 Ω adds everything in series; 16 Ω forgets that the two 8 Ω paths are in parallel.",
    "Circuit Analysis, series and parallel equivalent circuits", 2))

# ------------------------------------------------------------ Thevenin and Norton
vth = 20 * 20 / (5 + 20)
rth = 5 * 20 / 25
i_n = vth / rth
opts, ans = numeric_options(i_n, [20 / 20, 16 / 20, 20 / 4], "A")
qs.append(Q(nid(), "circuits", "Norton equivalent",
    "A 20 V source in series with 5 Ω feeds a pair of output terminals that are shunted by a 20 Ω resistor. The Norton current of the circuit seen at the terminals is most nearly:",
    opts, ans,
    f"The Norton current is the short-circuit current at the terminals. With the terminals shorted, the 20 Ω shunt is bypassed and I_N = 20/5 = {fmt(i_n)} A. "
    f"The same answer comes from Thevenin: V_th = 20 × 20/25 = {fmt(vth)} V, R_th = 5 ∥ 20 = {fmt(rth)} Ω, I_N = V_th/R_th = {fmt(i_n)} A. "
    f"The option {fmt(16/20)} A divides V_th by the shunt resistor instead of R_th.",
    "Circuit Analysis, Thevenin and Norton equivalents", 2))

pmax = vth**2 / (4 * rth)
opts, ans = numeric_options(pmax, [vth**2 / rth, vth**2 / (2 * rth), vth**2 / (8 * rth)], "W")
qs.append(Q(nid(), "circuits", "maximum power transfer",
    f"A source has a Thevenin equivalent of {fmt(vth)} V in series with {fmt(rth)} Ω. The maximum power it can deliver to a resistive load is most nearly:",
    opts, ans,
    f"Maximum power transfer occurs when R_L = R_th = {fmt(rth)} Ω. The load then sees half the Thevenin voltage, {fmt(vth/2)} V, and "
    f"P_max = V_th²/(4 R_th) = {fmt(vth)}²/(4 × {fmt(rth)}) = {fmt(pmax)} W. The option {fmt(vth**2/rth)} W is V²/R, forgetting that the source resistance drops half the voltage.",
    "Circuit Analysis, maximum power transfer", 2))

opts, ans = numeric_options(15.0, [10 * 5 / 15, 5.0, 10.0], "Ω")
qs.append(Q(nid(), "circuits", "Thevenin resistance",
    "A 2 A current source is in parallel with a 10 Ω resistor; a 5 Ω resistor connects that pair to the output terminals. The Thevenin resistance seen at the terminals is most nearly:",
    opts, ans,
    "To find R_th, turn off the independent source: a current source becomes an open circuit. Looking in from the terminals, the 5 Ω is in series with the 10 Ω, so R_th = 15 Ω. "
    f"(The Thevenin voltage is 2 A × 10 Ω = 20 V.) The option {fmt(10*5/15)} Ω puts the resistors in parallel, which would be right only if the source were a voltage source turned into a short.",
    "Circuit Analysis, Thevenin equivalent with current sources", 2))

il = vth / (rth + 12)
vl = il * 12
opts, ans = numeric_options(vl, [vth, 20.0, 4.0], "V")
qs.append(Q(nid(), "circuits", "Thevenin equivalent with a load",
    f"A circuit has a Thevenin equivalent of {fmt(vth)} V in series with {fmt(rth)} Ω. When a 12 Ω load is connected across its terminals, the load voltage is most nearly:",
    opts, ans,
    f"The load forms a divider with R_th: V_L = V_th × R_L/(R_th + R_L) = {fmt(vth)} × 12/({fmt(rth)} + 12) = {fmt(vl)} V, with a load current of {fmt(il)} A. "
    f"The option {fmt(vth)} V is the open-circuit voltage, which the load never sees.",
    "Circuit Analysis, Thevenin equivalents and loading", 1))

# ------------------------------------------------------------ node and loop analysis
# Node A: 12 V through 2 Ω, 6 Ω to ground, 3 A injected.
vA = (12 / 2 + 3) / (1 / 2 + 1 / 6)
opts, ans = numeric_options(vA, [9.0, 18.0, 10.8], "V")
qs.append(Q(nid(), "circuits", "node-voltage analysis",
    "A node is connected to a 12 V source through a 2 Ω resistor and to ground through a 6 Ω resistor. A 3 A current source also injects current into the node. The node voltage is most nearly:",
    opts, ans,
    f"KCL at the node, currents leaving: (V − 12)/2 + V/6 − 3 = 0. Multiply by 6: 3V − 36 + V − 18 = 0, so 4V = 54 and V = {fmt(vA)} V. "
    f"The option 9 V leaves out the current source; 18 V treats the 3 A as flowing through 6 Ω alone.",
    "Circuit Analysis, node-voltage method", 2))

# Mesh: 6I1 - 4I2 = 10; -4I1 + 10I2 = 0
I2 = 10 / (6 * 10 / 4 - 4)
I1 = 2.5 * I2
opts, ans = numeric_options(I2, [I1, 10 / 10, 10 / 6], "A")
qs.append(Q(nid(), "circuits", "mesh-current analysis",
    "Two meshes share a 4 Ω resistor. Mesh 1 contains a 10 V source and a 2 Ω resistor in addition to the shared resistor; mesh 2 contains a 6 Ω resistor and the shared resistor. The current in the 6 Ω resistor is most nearly:",
    opts, ans,
    f"Mesh equations with both mesh currents clockwise: mesh 1, 10 = 2I₁ + 4(I₁ − I₂), so 6I₁ − 4I₂ = 10; mesh 2, 0 = 6I₂ + 4(I₂ − I₁), so −4I₁ + 10I₂ = 0, giving I₁ = 2.5I₂. "
    f"Substituting: 15I₂ − 4I₂ = 10, I₂ = {fmt(I2)} A, and I₁ = {fmt(I1)} A. The 6 Ω resistor carries I₂ alone. "
    f"The option {fmt(I1)} A is the mesh-1 current; {fmt(10/6)} A puts the whole 10 V across the 6 Ω.",
    "Circuit Analysis, mesh-current method", 2))

ish = I1 - I2
opts, ans = numeric_options(ish, [I2, I1, I1 + I2], "A")
qs.append(Q(nid(), "circuits", "mesh-current analysis",
    f"Two meshes of a circuit share a 4 Ω resistor. With both mesh currents taken clockwise, mesh analysis gives I₁ = {fmt(I1)} A and I₂ = {fmt(I2)} A. The current in the shared 4 Ω resistor is most nearly:",
    opts, ans,
    f"A shared element carries the difference of the two mesh currents when both circulate the same way: I = I₁ − I₂ = {fmt(I1)} − {fmt(I2)} = {fmt(ish)} A, "
    f"flowing in the direction of the larger mesh current. The option {fmt(I1+I2)} A adds them, which is correct only when the mesh currents are defined in opposite directions.",
    "Circuit Analysis, mesh-current method", 1))

# Node with 10 V via 5 Ω, −5 V via 10 Ω, 10 Ω to ground.
vB = (10 / 5 + (-5) / 10) / (1 / 5 + 1 / 10 + 1 / 10)
opts, ans = numeric_options(vB, [2.5, 5.0, 7.5], "V")
qs.append(Q(nid(), "circuits", "node-voltage analysis",
    "A node connects to a +10 V source through 5 Ω, to a −5 V source through 10 Ω, and to ground through 10 Ω. The node voltage is most nearly:",
    opts, ans,
    f"KCL, currents leaving the node: (V − 10)/5 + (V + 5)/10 + V/10 = 0. Multiply by 10: 2V − 20 + V + 5 + V = 0, so 4V = 15 and V = {fmt(vB)} V. "
    f"The option 2.5 V is the average of the two sources with the ground branch ignored; 5 V forgets the negative sign of the −5 V source.",
    "Circuit Analysis, node-voltage method", 2))

# --------------------------------------------------------------- waveform analysis
d = 0.25
vrms = 10 * math.sqrt(d)
opts, ans = numeric_options(vrms, [10 * d, 10 / math.sqrt(2), 10.0], "V")
qs.append(Q(nid(), "circuits", "rms of a pulse train",
    "A rectangular pulse train switches between 0 V and 10 V with a 25% duty cycle. Its rms value is most nearly:",
    opts, ans,
    f"The square of the waveform is 100 V² for a quarter of each period and 0 for the rest, so the mean square is 100 × 0.25 = 25 V² and V_rms = √25 = {fmt(vrms)} V. "
    f"The average value is 10 × 0.25 = {fmt(10*d)} V, which is not the rms. The option {fmt(10/math.sqrt(2))} V applies the sinusoid rule to a pulse.",
    "Circuit Analysis, waveform analysis (rms and average values)", 2))

vsaw = 12 / math.sqrt(3)
opts, ans = numeric_options(vsaw, [12 / 2, 12 / math.sqrt(2), 12 / 3], "V")
qs.append(Q(nid(), "circuits", "rms of a sawtooth",
    "A sawtooth voltage rises linearly from 0 V to 12 V and resets. Its rms value is most nearly:",
    opts, ans,
    f"For a waveform that ramps linearly from 0 to V_p, the mean square is V_p²/3, so V_rms = V_p/√3 = 12/1.732 = {fmt(vsaw)} V. "
    f"The average is V_p/2 = 6 V. The option {fmt(12/math.sqrt(2))} V uses the sinusoid factor √2; 4 V divides by 3 instead of √3.",
    "Circuit Analysis, waveform analysis (rms of triangular waves)", 2))

T = 2 * math.pi / 314 * 1000
opts, ans = numeric_options(T, [1000 / 314, 10.0, 50.0], "ms", sig=3)
qs.append(Q(nid(), "circuits", "frequency and period",
    "The voltage v(t) = 50 cos(314t + 30°) V has a period of most nearly:",
    opts, ans,
    f"The angular frequency is ω = 314 rad/s, so f = ω/2π = {fmt(314/(2*math.pi))} Hz and T = 1/f = 2π/314 = {fmt(T/1000, sig=3)} s = {fmt(T)} ms. "
    f"The option {fmt(1000/314)} ms is 1/ω with the 2π left out; 50 ms confuses the amplitude with a period.",
    "Circuit Analysis, waveform analysis (frequency, period, angular frequency)", 1))

qs.append(Q(nid(), "circuits", "phase difference",
    "In a circuit, v(t) = 10 cos(ωt + 40°) V and i(t) = 2 cos(ωt − 20°) A. The current:",
    ["leads the voltage by 20°", "lags the voltage by 20°", "leads the voltage by 60°", "lags the voltage by 60°"], 3,
    "Compare the phase angles of the two cosines: the current's angle, −20°, is 60° behind the voltage's +40°, so the current lags by 40° − (−20°) = 60°. "
    "A lagging current means an inductive circuit. The 20° options compare one angle to zero instead of to the other waveform.",
    "Circuit Analysis, waveform analysis (phase angle)", 1))

lam = 3e8 / 100e6
opts, ans = numeric_options(lam, [0.3333, 1.5, 30.0], "m")
qs.append(Q(nid(), "circuits", "wavelength",
    "The wavelength in free space of a 100 MHz signal is most nearly:",
    opts, ans,
    f"λ = c/f = (3 × 10⁸ m/s)/(100 × 10⁶ Hz) = {fmt(lam)} m. The option 30 m belongs to 10 MHz, and 0.333 m to 900 MHz; 1.5 m is a half wavelength.",
    "Circuit Analysis, waveform analysis (wavelength)", 1))

vdc, vp = 3.0, 4.0
vr = math.sqrt(vdc**2 + vp**2 / 2)
opts, ans = numeric_options(vr, [math.sqrt(vdc**2 + vp**2), vp / math.sqrt(2), vdc + vp], "V")
qs.append(Q(nid(), "circuits", "rms with a DC offset",
    "The voltage v(t) = 3 + 4 cos ωt V has an rms value of most nearly:",
    opts, ans,
    f"The rms of a DC level plus a sinusoid adds their mean squares: V_rms² = 3² + 4²/2 = 9 + 8 = 17, so V_rms = {fmt(vr)} V. "
    f"The option 5 V treats the peak 4 V as if it were already rms (√(9 + 16)); {fmt(vp/math.sqrt(2))} V is the AC part alone; 7 V adds the peaks.",
    "Circuit Analysis, waveform analysis (rms of composite waveforms)", 2))

# ------------------------------------------------------------------------ phasors
z = complex(3, 4) + rect(5, -90)
mag, ang = polar(z)
qs.append(Q(nid(), "circuits", "phasor addition",
    "The sum of the phasors 3 + j4 and 5 ∠−90° is most nearly:",
    [pfmt(z), f"{fmt(mag)} ∠{fmt(-ang)}°", f"{fmt(abs(complex(3,4)+rect(5,90)))} ∠{fmt(polar(complex(3,4)+rect(5,90))[1])}°", f"{fmt(10)} ∠{fmt(-90+53.13)}°"], 0,
    f"Convert to rectangular and add: 5 ∠−90° = 0 − j5, so the sum is 3 + j4 − j5 = 3 − j1. In polar form that is √(3² + 1²) = {fmt(mag)} at an angle of atan(−1/3) = {fmt(ang)}°. "
    f"The option {fmt(abs(complex(3,4)+rect(5,90)))} ∠{fmt(polar(complex(3,4)+rect(5,90))[1])}° adds 5 ∠+90° instead; magnitudes of phasors never add directly unless they are in phase.",
    "Circuit Analysis, phasors (rectangular and polar forms)", 2))

qs.append(Q(nid(), "circuits", "phasor to time domain",
    "A current phasor is I = 2 ∠−45° A (rms) in a circuit operating at ω = 377 rad/s. The time-domain current is:",
    ["i(t) = 2 cos(377t − 45°) A", "i(t) = 2.83 cos(377t − 45°) A", "i(t) = 2.83 cos(377t + 45°) A", "i(t) = 2 cos(45t − 377°) A"], 1,
    "An rms phasor of 2 A corresponds to a peak of 2√2 = 2.83 A, and the phasor angle becomes the phase of the cosine: i(t) = 2.83 cos(377t − 45°) A. "
    "The option with amplitude 2 forgets the rms-to-peak conversion; the +45° option flips the sign of the phase.",
    "Circuit Analysis, phasors (rms and peak, time-domain conversion)", 1))

I_ph = rect(100, 0) / rect(25, 60)
qs.append(Q(nid(), "circuits", "phasor division",
    "A voltage V = 100 ∠0° V is applied to an impedance Z = 25 ∠60° Ω. The current phasor is most nearly:",
    [f"4 ∠−60° A", "4 ∠60° A", "2,500 ∠60° A", "0.25 ∠−60° A"], 0,
    f"I = V/Z: divide the magnitudes and subtract the angles, 100/25 = 4 A at 0° − 60° = −60°, so I = {pfmt(I_ph, 'A')}. "
    f"The current lags the voltage, as it must for an impedance with a positive (inductive) angle. "
    f"The option 4 ∠60° adds the angles, which is multiplication; 2,500 ∠60° multiplies the magnitudes.",
    "Circuit Analysis, phasors and impedance (Ohm's law for phasors)", 1))

# --------------------------------------------------------------------- impedance
xc = 1 / (2 * math.pi * 60 * 10e-6)
opts, ans = numeric_options(xc, [xc / 10, 2 * math.pi * 60, 2 * math.pi * 60 * 10], "Ω")
qs.append(Q(nid(), "circuits", "capacitive reactance",
    "The reactance of a 10 µF capacitor at 60 Hz is most nearly:",
    opts, ans,
    f"X_C = 1/(2πfC) = 1/(2π × 60 × 10 × 10⁻⁶) = {fmt(xc)} Ω, and the impedance is −j{fmt(xc)} Ω. "
    f"The option 377 Ω is ω itself, and {fmt(2*math.pi*60*10)} Ω is ω × 10, the formula turned upside down; {fmt(xc/10)} Ω belongs to 100 µF.",
    "Circuit Analysis, impedance of capacitors", 1))

w = 1000
R, L, C = 50, 0.1, 20e-6
xl, xc2 = w * L, 1 / (w * C)
Z = complex(R, xl - xc2)
qs.append(Q(nid(), "circuits", "series RLC impedance",
    "A series circuit has R = 50 Ω, L = 0.1 H and C = 20 µF and operates at ω = 1,000 rad/s. Its impedance is most nearly:",
    [pfmt(Z, "Ω"), f"{fmt(R + xl - xc2)} ∠0° Ω", pfmt(complex(R, xl + xc2), "Ω"), pfmt(complex(R, xc2 - xl), "Ω")], 0,
    f"X_L = ωL = 1,000 × 0.1 = {fmt(xl)} Ω and X_C = 1/(ωC) = 1/(1,000 × 20 × 10⁻⁶) = {fmt(xc2)} Ω. "
    f"Z = R + j(X_L − X_C) = 50 + j({fmt(xl)} − {fmt(xc2)}) = {cfmt(Z, 'Ω')} = {pfmt(Z, 'Ω')}; the net reactance is inductive. "
    f"The option {pfmt(complex(R, xl + xc2), 'Ω')} adds the reactances instead of subtracting; {fmt(R + xl - xc2)} ∠0° Ω adds resistance and reactance arithmetically.",
    "Circuit Analysis, impedance of series RLC circuits", 2))

f0 = 1 / (2 * math.pi * math.sqrt(2e-3 * 5e-9))
opts, ans = numeric_options(f0, [f0 / 10, f0 * 2 * math.pi, f0 * 10], "Hz", sig=4)
qs.append(Q(nid(), "circuits", "resonance",
    "A series circuit has L = 2 mH and C = 5 nF. Its resonant frequency is most nearly:",
    opts, ans,
    f"At resonance X_L = X_C, which gives ω₀ = 1/√(LC) = 1/√(2 × 10⁻³ × 5 × 10⁻⁹) = 1/√(10⁻¹¹) = {fmt(1/math.sqrt(1e-11), sig=4)} rad/s, "
    f"so f₀ = ω₀/2π = {fmt(f0, sig=4)} Hz. The option {fmt(f0*2*math.pi, sig=4)} is ω₀ reported as if it were in hertz.",
    "Circuit Analysis, resonance in series RLC circuits", 2))

R2, L2, C2 = 10, 1e-3, 1e-6
w0 = 1 / math.sqrt(L2 * C2)
bw = R2 / L2
Qf = w0 * L2 / R2
opts, ans = numeric_options(bw, [w0, bw / (2 * math.pi), bw * 2 * math.pi], "rad/s", sig=4)
qs.append(Q(nid(), "circuits", "bandwidth and quality factor",
    "A series RLC circuit has R = 10 Ω, L = 1 mH and C = 1 µF. Its half-power bandwidth is most nearly:",
    opts, ans,
    f"For a series RLC circuit the bandwidth is BW = R/L = 10/(1 × 10⁻³) = {fmt(bw, sig=4)} rad/s, or {fmt(bw/(2*math.pi), sig=4)} Hz. "
    f"The resonant frequency is ω₀ = 1/√(LC) = {fmt(w0, sig=4)} rad/s and the quality factor Q = ω₀L/R = {fmt(Qf)}, so BW = ω₀/Q checks. "
    f"The option {fmt(w0, sig=4)} rad/s is ω₀ itself; {fmt(bw/(2*math.pi), sig=4)} is the bandwidth in hertz, not rad/s.",
    "Circuit Analysis, resonance (bandwidth and quality factor)", 2))

# ---------------------------------------------------------------------- AC power
V, Irms, pf = 100, 5, 0.8
S = V * Irms
P = S * pf
Qv = S * math.sin(math.acos(pf))
opts, ans = numeric_options(Qv, [P, S, S * 1.2], "var")
qs.append(Q(nid(), "circuits", "complex power",
    "A load draws 5 A rms at 100 V rms with a power factor of 0.8 lagging. The reactive power absorbed by the load is most nearly:",
    opts, ans,
    f"Apparent power S = VI = 100 × 5 = {fmt(S)} VA. Real power P = S × pf = {fmt(P)} W. Reactive power Q = S × sin(arccos 0.8) = {fmt(S)} × 0.6 = {fmt(Qv)} var, "
    f"positive because the load is lagging (inductive). Check: √(400² + 300²) = 500. The option {fmt(P)} is the real power.",
    "Circuit Analysis, AC power (real, reactive and apparent power)", 1))

P2 = 1000
pf1, pf2 = 0.6, 0.9
Q1 = P2 * math.tan(math.acos(pf1))
Q2 = P2 * math.tan(math.acos(pf2))
Qc = Q1 - Q2
opts, ans = numeric_options(Qc / 1000, [Q1 / 1000, Q2 / 1000, (Q1 + Q2) / 1000], "kvar")
qs.append(Q(nid(), "circuits", "power factor correction",
    "A 1 kW load operates at 0.6 power factor lagging. The reactive power a capacitor must supply to raise the power factor to 0.9 lagging is most nearly:",
    opts, ans,
    f"At 0.6 pf the load's reactive power is Q₁ = P tan(arccos 0.6) = 1,000 × 1.333 = {fmt(Q1)} var. At 0.9 pf it must be Q₂ = 1,000 × tan(arccos 0.9) = 1,000 × 0.484 = {fmt(Q2)} var. "
    f"The capacitor supplies the difference, {fmt(Q1)} − {fmt(Q2)} = {fmt(Qc)} var ≈ {fmt(Qc/1000)} kvar. Real power is unchanged by the correction. "
    f"The option {fmt(Q1/1000)} kvar would correct to unity power factor.",
    "Circuit Analysis, AC power (power factor correction)", 2))

Pav = 20**2 / (2 * 10)
opts, ans = numeric_options(Pav, [20**2 / 10, 20 * 20 / math.sqrt(2) / 10, 20**2 / (4 * 10)], "W")
qs.append(Q(nid(), "circuits", "average power in a resistor",
    "A sinusoidal voltage with a peak value of 20 V is applied across a 10 Ω resistor. The average power dissipated is most nearly:",
    opts, ans,
    f"Use the rms value: V_rms = 20/√2 = {fmt(20/math.sqrt(2))} V, so P = V_rms²/R = 200/10 = {fmt(Pav)} W, or directly P = V_p²/(2R). "
    f"The option 40 W uses the peak voltage as if it were rms; {fmt(20**2/(4*10))} W divides by 4 instead of 2.",
    "Circuit Analysis, AC power (average power with sinusoidal excitation)", 1))

assert len(qs) == 32, len(qs)
write_batch(qs)
