"""Electronics, batch 2: problems with figures (electronics-023 to 030) and
figures added to four existing op-amp and zener questions.

Run from tools/bank:  python3 electronics_batch2.py
"""
import math

from common import Q, drop_questions, fmt, numeric_options, replace_questions, write_batch
from fig import ACCENT, Fig, figure

qs: list[Q] = []
n = 22


def nid() -> str:
    global n
    n += 1
    return f"electronics-{n:03d}"


# --------------------------------------------------------------- shared op-amp layouts
def inverting_amp(rin: str, rf: str, vin: str = "v_in", vout: str = "v_out", rails: tuple[str, str] | None = None) -> Fig:
    f = Fig(360, 180)
    t = f.opamp(210, 95)
    f.text(48, t["minus"][1] + 4, vin, anchor="end")
    f.resistor(54, t["minus"][1], t["minus"][0], t["minus"][1], rin, side=-1)
    f.dot(t["minus"][0] - 36, t["minus"][1])
    f.wire(t["minus"][0] - 36, t["minus"][1], t["minus"][0] - 36, 30)
    f.resistor(t["minus"][0] - 36, 30, t["out"][0] + 24, 30, rf)
    f.wire(t["out"][0] + 24, 30, t["out"][0] + 24, t["out"][1]); f.dot(t["out"][0] + 24, t["out"][1])
    f.wire(t["plus"][0] - 24, t["plus"][1], t["plus"][0], t["plus"][1]); f.ground(t["plus"][0] - 24, t["plus"][1])
    f.wire(t["out"][0], t["out"][1], t["out"][0] + 60, t["out"][1]); f.terminal(t["out"][0] + 60, t["out"][1], vout)
    if rails:
        f.text(210, 62, rails[0], size=11); f.text(210, 138, rails[1], size=11)
    return f


def noninverting_amp(r1: str, rf: str) -> Fig:
    f = Fig(360, 190)
    t = f.opamp(220, 105, size=56)  # − on top, + below
    f.text(40, t["plus"][1] + 4, "v_in", anchor="end"); f.wire(46, t["plus"][1], t["plus"][0], t["plus"][1])
    nx, ny = t["minus"][0] - 40, t["minus"][1]
    f.dot(nx, ny); f.wire(nx, ny, t["minus"][0], ny)
    f.resistor(nx, ny, nx - 90, ny, r1, side=-1); f.ground(nx - 90, ny)
    f.wire(nx, ny, nx, 30); f.resistor(nx, 30, t["out"][0] + 24, 30, rf); f.wire(t["out"][0] + 24, 30, t["out"][0] + 24, t["out"][1]); f.dot(t["out"][0] + 24, t["out"][1])
    f.wire(t["out"][0], t["out"][1], t["out"][0] + 60, t["out"][1]); f.terminal(t["out"][0] + 60, t["out"][1], "v_out")
    return f


existing = [
    Q("electronics-001", "electronics", "operational amplifiers",
      "The op amp in the circuit shown is ideal. With v_in = 0.50 V, the output v_out is most nearly:",
      ["−2.35 V", "−0.106 V", "+2.35 V", "−2.85 V"], 0,
      "The non-inverting input is grounded, so the inverting input is a virtual ground: the input current is v_in/R_in = 0.5/10k = 50 µA, and all of it flows through R_f (the ideal op amp's inputs draw none). "
      "v_out = −(R_f/R_in) v_in = −(47/10)(0.50) = −2.35 V. The sign is the inversion; +2.35 V is the magnitude without it; −0.106 V inverts the ratio; −2.85 V adds the resistors as if it were a non-inverting amplifier.",
      "Electronics, operational amplifiers (inverting amplifier)", 1, figure=figure(inverting_amp("R_in = 10 kΩ", "R_f = 47 kΩ"), "An inverting op-amp amplifier: v_in through R_in = 10 kΩ to the inverting input, R_f = 47 kΩ from output to inverting input, non-inverting input grounded.")),
    Q("electronics-013", "electronics", "non-inverting amplifier",
      "The op amp in the circuit shown is ideal. With v_in = 0.20 V, the output v_out is most nearly:",
      ["−1.8 V", "1.8 V", "2 V", "20 V"], 2,
      "A non-inverting amplifier has gain 1 + R_f/R_1 = 1 + 90/10 = 10, so v_out = 10 × 0.20 = 2.0 V, in phase with the input. "
      "The feedback divider holds the inverting input at v_out × R_1/(R_1 + R_f) = v_out/10, and the ideal op amp drives v_out until that equals v_in. The option 1.8 V uses R_f/R_1 alone, the inverting-amplifier gain; the sign of −1.8 V would need the inverting configuration.",
      "Electronics, operational amplifiers (non-inverting amplifier)", 1, figure=figure(noninverting_amp("R_1 = 10 kΩ", "R_f = 90 kΩ"), "A non-inverting op-amp amplifier: v_in at the non-inverting input, R_f = 90 kΩ from output to the inverting input, R_1 = 10 kΩ from the inverting input to ground.")),
]

# summing amplifier figure for electronics-014
f = Fig(360, 200)
t = f.opamp(230, 110)
f.text(84, 70, "v₁ = 1.0 V", anchor="end"); f.resistor(90, 70, 160, 70, "10 kΩ"); f.wire(160, 70, 160, t["minus"][1])
f.text(84, 130, "v₂ = 2.0 V", anchor="end"); f.resistor(90, 130, 160, 130, "20 kΩ", side=-1); f.wire(160, 130, 160, t["minus"][1])
f.dot(160, t["minus"][1]); f.wire(160, t["minus"][1], t["minus"][0], t["minus"][1])
f.wire(160, t["minus"][1], 160, 30); f.resistor(160, 30, t["out"][0] + 24, 30, "R_f = 10 kΩ"); f.wire(t["out"][0] + 24, 30, t["out"][0] + 24, t["out"][1]); f.dot(t["out"][0] + 24, t["out"][1])
f.wire(t["plus"][0] - 24, t["plus"][1], t["plus"][0], t["plus"][1]); f.ground(t["plus"][0] - 24, t["plus"][1])
f.wire(t["out"][0], t["out"][1], t["out"][0] + 60, t["out"][1]); f.terminal(t["out"][0] + 60, t["out"][1], "v_out")
existing.append(Q("electronics-014", "electronics", "summing amplifier",
    "The op amp in the circuit shown is ideal. The output v_out is most nearly:",
    ["−3 V", "−2 V", "−1 V", "2 V"], 1,
    "The inverting input is a virtual ground, so each input contributes a current that must flow through R_f: v_out = −R_f(v₁/R₁ + v₂/R₂) = −10k × (1.0/10k + 2.0/20k) = −10k × (0.1 mA + 0.1 mA) = −2 V. "
    "Each input is weighted by R_f/R_i, so the 2 V input through 20 kΩ counts the same as the 1 V input through 10 kΩ. The option −3 V adds the voltages without their weights.",
    "Electronics, operational amplifiers (summing amplifier)", 2, figure=figure(f, "An inverting summing amplifier: v₁ = 1.0 V through 10 kΩ and v₂ = 2.0 V through 20 kΩ into the inverting input, R_f = 10 kΩ feedback, non-inverting input grounded.")))

# zener regulator figure for electronics-002
f = Fig(360, 180)
f.vsource(60, 150, 60, 50, "12 V"); f.resistor(60, 50, 170, 50, "330 Ω"); f.dot(170, 50); f.wire(170, 50, 270, 50)
f.diode(170, 150, 170, 50, "5.1 V", zener=True, side=1, offset=24); f.resistor(270, 50, 270, 150, "1 kΩ", side=-1); f.wire(60, 150, 270, 150)
f.ilabel(170, 135, 170, 95, "I_Z", side=-1, offset=18)
existing.append(Q("electronics-002", "electronics", "zener voltage regulation",
    "In the circuit shown the zener diode is in regulation at 5.1 V. The zener current I_Z is most nearly:",
    ["5.1 mA", "15.8 mA", "20.9 mA", "36.4 mA"], 1,
    "With the zener holding the load node at 5.1 V, the series resistor carries (12 − 5.1)/330 = 20.9 mA and the load takes 5.1/1000 = 5.1 mA. The zener absorbs the difference: I_Z = 20.9 − 5.1 = 15.8 mA. "
    "The regulator works as long as I_Z stays above the zener's knee current; a heavier load steals current from the zener until it drops out. The option 20.9 mA is the total through the 330 Ω; 36.4 mA is 12/330 as if the zener were a short.",
    "Electronics, diodes (zener regulator)", 2, figure=figure(f, "A 12 V source, a 330 Ω series resistor, then a 5.1 V zener (cathode at the top) and a 1 kΩ load in parallel; I_Z marked through the zener.")))

# --------------------------------------------------------------- new
# 1. inverting amp that saturates
f = inverting_amp("10 kΩ", "50 kΩ", vin="3.0 V", rails=("+12 V", "−12 V"))
qs.append(Q(nid(), "electronics", "op-amp saturation",
    "The op amp in the circuit shown runs from ±12 V supplies and its output can swing to within 1 V of either rail. With 3.0 V DC at the input, the output is most nearly:",
    *numeric_options(-11, [-15, -12, -2.4], "V"),
    "The ideal gain is −R_f/R_in = −50/10 = −5, which would call for −15 V. No op amp can produce more than its supply allows: with a 1 V headroom the output stops at −11 V, the op amp saturates, and the virtual-ground assumption no longer holds (the inverting input is no longer at 0 V). "
    "Always check the demanded output against the rails; −15 V is the answer only if you forget that check.",
    "Electronics, operational amplifiers (saturation and supply limits)", 2, figure=figure(f, "An inverting amplifier with 10 kΩ input and 50 kΩ feedback resistors, supplies of +12 V and −12 V, and 3.0 V at the input.")))

# 2. difference amplifier
f = Fig(380, 200)
t = f.opamp(240, 100)
f.text(28, t["minus"][1] + 4, "v₁", anchor="end"); f.resistor(34, t["minus"][1], t["minus"][0], t["minus"][1], "10 kΩ")
f.dot(t["minus"][0] - 36, t["minus"][1]); f.wire(t["minus"][0] - 36, t["minus"][1], t["minus"][0] - 36, 30)
f.resistor(t["minus"][0] - 36, 30, t["out"][0] + 24, 30, "100 kΩ"); f.wire(t["out"][0] + 24, 30, t["out"][0] + 24, t["out"][1]); f.dot(t["out"][0] + 24, t["out"][1])
f.text(28, t["plus"][1] + 4, "v₂", anchor="end"); f.resistor(34, t["plus"][1], t["plus"][0], t["plus"][1], "10 kΩ", side=-1)
f.dot(t["plus"][0] - 36, t["plus"][1]); f.resistor(t["plus"][0] - 36, t["plus"][1], t["plus"][0] - 36, 180, "100 kΩ", side=-1); f.ground(t["plus"][0] - 36, 180)
f.wire(t["out"][0], t["out"][1], t["out"][0] + 60, t["out"][1]); f.terminal(t["out"][0] + 60, t["out"][1], "v_out")
qs.append(Q(nid(), "electronics", "difference amplifier",
    "The op amp in the circuit shown is ideal. With v₁ = 2.00 V and v₂ = 2.05 V, the output v_out is most nearly:",
    *numeric_options(0.5, [20.5, -0.5, 5], "V"),
    "With matched resistor pairs the circuit is a difference amplifier: v_out = (R_2/R_1)(v₂ − v₁) = (100/10)(2.05 − 2.00) = 0.50 V. The common 2 V is rejected; only the 50 mV difference is amplified, by 10. "
    "Derivation: the + input sits at v₂ × 100/110; the − input is forced to the same voltage, and KCL at it gives the result. The option 20.5 V amplifies v₂ alone; −0.5 V has the inputs swapped.",
    "Electronics, operational amplifiers (difference amplifier)", 2, figure=figure(f, "A difference amplifier: v₁ through 10 kΩ to the inverting input with 100 kΩ feedback; v₂ through 10 kΩ to the non-inverting input with 100 kΩ to ground.")))

# 3. integrator with a step
f = Fig(360, 180)
t = f.opamp(210, 95)
f.text(28, t["minus"][1] + 4, "v_in", anchor="end"); f.resistor(34, t["minus"][1], t["minus"][0], t["minus"][1], "R = 100 kΩ")
f.dot(t["minus"][0] - 36, t["minus"][1]); f.wire(t["minus"][0] - 36, t["minus"][1], t["minus"][0] - 36, 30)
f.capacitor(t["minus"][0] - 36, 30, t["out"][0] + 24, 30, "C = 1 µF"); f.wire(t["out"][0] + 24, 30, t["out"][0] + 24, t["out"][1]); f.dot(t["out"][0] + 24, t["out"][1])
f.wire(t["plus"][0] - 24, t["plus"][1], t["plus"][0], t["plus"][1]); f.ground(t["plus"][0] - 24, t["plus"][1])
f.wire(t["out"][0], t["out"][1], t["out"][0] + 60, t["out"][1]); f.terminal(t["out"][0] + 60, t["out"][1], "v_out")
qs.append(Q(nid(), "electronics", "op-amp integrator",
    "In the circuit shown the capacitor is initially uncharged. At t = 0 the input steps from 0 to +1.0 V and stays there. The output at t = 0.5 s is most nearly:",
    *numeric_options(-5, [5, -0.5, -50], "V"),
    "The virtual ground makes the input current v_in/R = 1.0/100k = 10 µA, all of which charges the capacitor: v_out = −(1/RC)∫v_in dt = −v_in t/(RC) = −1.0 × 0.5/(100k × 1µ) = −0.5/0.1 = −5 V. "
    "The output is a ramp of −10 V/s, so the op amp would saturate after about a second; 5 V has the wrong sign, −0.5 V forgets to divide by RC = 0.1 s.",
    "Electronics, operational amplifiers (integrator)", 2, figure=figure(f, "An inverting op-amp integrator: v_in through R = 100 kΩ to the inverting input, C = 1 µF from output to inverting input, non-inverting input grounded.")))

# 4. diode clipper
f = Fig(360, 180)
f.vsource(60, 150, 60, 50, "v_in", ac=True); f.resistor(60, 50, 170, 50, "1 kΩ"); f.dot(170, 50); f.wire(170, 50, 280, 50)
f.diode(170, 50, 170, 110, None, side=-1); f.vsource(170, 150, 170, 110, "3 V", side=-1); f.wire(60, 150, 280, 150)
f.terminal(280, 50, "v_out"); f.terminal(280, 150, "")
qs.append(Q(nid(), "electronics", "diode clipper",
    "In the circuit shown v_in is a 10 V peak sinusoid and the diode has a 0.7 V forward drop. The most positive value v_out reaches is most nearly:",
    *numeric_options(3.7, [3.0, 10, 6.3], "V"),
    "Whenever v_in tries to rise above 3 + 0.7 = 3.7 V, the diode conducts and the resistor drops the excess, so the output is clamped at 3.7 V; below that the diode is off and v_out = v_in, including the whole negative half-cycle down to −10 V. "
    "The option 3.0 V forgets the diode's own drop; 10 V would need the diode never to conduct.",
    "Electronics, diodes (clipping circuits)", 2, figure=figure(f, "A sinusoidal source, a 1 kΩ series resistor, then a diode (anode at the output node) in series with a 3 V battery to the bottom rail; v_out across the diode-battery branch.")))

# 5. BJT fixed bias
f = Fig(360, 210)
f.supply(230, 40, "+12 V"); f.resistor(230, 40, 230, 96, "R_C = 2.2 kΩ", side=1)
t = f.npn(214, 130); f.wire(230, 96, t["c"][0], t["c"][1])
f.supply(80, 40, "+12 V"); f.resistor(80, 40, 80, 130, "R_B = 470 kΩ", side=1); f.wire(80, 130, t["b"][0], t["b"][1])
f.wire(t["e"][0], t["e"][1], t["e"][0], 185); f.ground(t["e"][0], 185)
f.vlabel(280, 108, 280, 158, "V_CE", side=-1, offset=0)
IB = (12 - 0.7) / 470e3
IC = 100 * IB
VCE = 12 - IC * 2.2e3
qs.append(Q(nid(), "electronics", "BJT bias point",
    "For the transistor circuit shown, V_BE = 0.7 V and β = 100. The collector-emitter voltage V_CE is most nearly:",
    *numeric_options(VCE, [12 - 150 * IB * 2.2e3, 12 - 50 * IB * 2.2e3, 12], "V"),
    f"Base loop: I_B = (12 − 0.7)/470k = {fmt(IB*1e6)} µA. Active region: I_C = βI_B = {fmt(IC*1e3)} mA. Collector loop: V_CE = 12 − I_C R_C = 12 − {fmt(IC*1e3)} × 2.2 = {fmt(VCE)} V. "
    f"Since V_CE is well above 0.2 V the active-region assumption holds. The option 12 V would be cutoff (no base current); {fmt(12 - 150*IB*2.2e3)} V and {fmt(12 - 50*IB*2.2e3)} V use β = 150 and β = 50, a reminder that fixed bias is only as good as the transistor's β.",
    "Electronics, bipolar transistors (DC bias, fixed bias)", 2, figure=figure(f, "An npn transistor with R_B = 470 kΩ from +12 V to the base, R_C = 2.2 kΩ from +12 V to the collector, emitter grounded; V_CE marked.")))

# 6. MOSFET bias
f = Fig(360, 220)
f.supply(230, 40, "+10 V"); f.resistor(230, 40, 230, 96, "R_D = 2 kΩ", side=1)
m = f.nmos(214, 140); f.wire(230, 96, m["d"][0], m["d"][1])
f.text(110, m["g"][1] + 4, "V_GS = 3 V", anchor="end"); f.wire(116, m["g"][1], m["g"][0], m["g"][1])
f.wire(m["s"][0], m["s"][1], m["s"][0], 195); f.ground(m["s"][0], 195)
f.vlabel(280, 118, 280, 168, "V_DS", side=-1, offset=0)
qs.append(Q(nid(), "electronics", "MOSFET bias point",
    "The MOSFET in the circuit shown has V_t = 1 V and K = 0.5 mA/V² (so that I_D = K(V_GS − V_t)² in saturation). The drain-source voltage V_DS is most nearly:",
    *numeric_options(6, [4, 2, 10], "V"),
    "Assume saturation: I_D = K(V_GS − V_t)² = 0.5 × (3 − 1)² = 2 mA. Then V_DS = 10 − I_D R_D = 10 − 2 × 2 = 6 V. Check the assumption: saturation needs V_DS ≥ V_GS − V_t = 2 V, and 6 V satisfies it, so the answer stands. "
    "The option 4 V is I_D R_D, the drop across R_D rather than the device; 2 V is the overdrive voltage, the boundary of saturation.",
    "Electronics, MOSFETs (DC bias, saturation check)", 2, figure=figure(f, "An n-channel MOSFET with R_D = 2 kΩ from +10 V to the drain, source grounded, V_GS = 3 V applied at the gate; V_DS marked.")))

# 7. bridge rectifier
f = Fig(380, 200)
f.vsource(50, 150, 50, 50, "12 V rms", ac=True, side=-1); f.wire(50, 50, 150, 50); f.wire(150, 50, 150, 100); f.wire(50, 150, 150, 150); f.wire(150, 150, 150, 100)
f.diode(150, 100, 210, 40, "D₁", side=1, offset=20); f.diode(210, 160, 150, 100, "D₂", side=1, offset=20)
f.diode(270, 100, 210, 40, "D₃", side=-1, offset=20); f.diode(210, 160, 270, 100, "D₄", side=-1, offset=20)
f.dot(150, 100); f.dot(210, 40); f.dot(210, 160); f.dot(270, 100)
f.wire(210, 40, 330, 40); f.wire(210, 160, 330, 160); f.resistor(330, 40, 330, 160, "R_L", side=-1); f.vlabel(358, 60, 358, 140, "v_o", side=-1, offset=0)
qs.append(Q(nid(), "electronics", "bridge rectifier",
    "The bridge rectifier shown is fed from a 12 V rms, 60 Hz sinusoid; each diode drops 0.7 V when conducting. The peak output voltage across R_L is most nearly:",
    *numeric_options(12 * math.sqrt(2) - 1.4, [12 * math.sqrt(2), 12 - 1.4, 24], "V"),
    f"The peak of a 12 V rms sinusoid is 12√2 = {fmt(12*math.sqrt(2))} V. In a bridge, two diodes conduct in series on every half-cycle (D₁ and D₄ on one, D₂ and D₃ on the other), so two drops are lost: v_o,peak = {fmt(12*math.sqrt(2))} − 2 × 0.7 = {fmt(12*math.sqrt(2) - 1.4)} V. "
    f"The output has 120 pulses per second. The option {fmt(12*math.sqrt(2))} V ignores the diode drops; {fmt(12-1.4)} V subtracts them from the rms value instead of the peak.",
    "Electronics, diodes (full-wave bridge rectifier)", 2, figure=figure(f, "A 12 V rms source feeding a four-diode bridge; the rectified output across a load resistor R_L.")))

# 8. CE amplifier with emitter resistor
f = Fig(380, 230)
f.supply(230, 40, "V_CC"); f.resistor(230, 40, 230, 96, "R_C = 4.7 kΩ", side=1)
t = f.npn(214, 130); f.wire(230, 96, t["c"][0], t["c"][1])
f.capacitor(t["b"][0] - 70, t["b"][1], t["b"][0] - 10, t["b"][1], "C₁"); f.wire(t["b"][0] - 10, t["b"][1], t["b"][0], t["b"][1]); f.text(t["b"][0] - 76, t["b"][1] + 4, "v_in", anchor="end")
f.resistor(t["e"][0], t["e"][1], t["e"][0], t["e"][1] + 50, "R_E = 100 Ω", side=1); f.ground(t["e"][0], t["e"][1] + 50)
f.wire(230, 102, 300, 102); f.capacitor(300, 102, 350, 102, "C₂"); f.terminal(350, 102, "v_out", dx=6)
f.text(20, 222, "Bias network not shown. I_C = 1 mA, V_T = 26 mV.", size=11, anchor="start")
re_ = 26 / 1
Av = -4700 / (re_ + 100)
qs.append(Q(nid(), "electronics", "common-emitter amplifier",
    "The common-emitter amplifier shown is biased at I_C = 1 mA; the emitter resistor is not bypassed. Its small-signal voltage gain v_out/v_in is most nearly:",
    *numeric_options(Av, [-4700 / re_, -4700 / 100, -Av], ""),
    f"The small-signal emitter resistance is r_e = V_T/I_E ≈ 26 mV/1 mA = 26 Ω. With an un-bypassed R_E the gain is A_v ≈ −R_C/(r_e + R_E) = −4,700/(26 + 100) = {fmt(Av)}. "
    f"The option {fmt(-4700/re_)} is the gain with R_E bypassed (−R_C/r_e = −g_m R_C); {fmt(-4700/100)} ignores r_e, close but not 'most nearly'; the positive option forgets the inversion of a common-emitter stage.",
    "Electronics, bipolar transistors (small-signal CE amplifier with emitter degeneration)", 2, figure=figure(f, "A common-emitter amplifier: input through a coupling capacitor to the base, R_C = 4.7 kΩ to V_CC at the collector, R_E = 100 Ω from emitter to ground, output taken from the collector through a capacitor.")))

assert len(qs) == 8, len(qs)
drop_questions([q.id for q in qs])
replace_questions(existing)
write_batch(qs)
