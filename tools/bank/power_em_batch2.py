"""Power Systems (power-025 to 029), Electromagnetics (em-013, 014) and
Communications (comms-016, 017) with figures: one-line diagrams, a
three-phase circuit, a transformer, a power triangle, a transmission line, a
layered capacitor, an AM spectrum and a constellation.

Run from tools/bank:  python3 power_em_batch2.py
"""
import cmath
import math

from common import Q, drop_questions, fmt, numeric_options, write_batch
from fig import ACCENT, INK, Fig, figure

qs: list[Q] = []
counters = {"power": 24, "em": 12, "comms": 15}


def nid(area: str) -> str:
    counters[area] += 1
    return f"{area}-{counters[area]:03d}"


def oneline_transformer(f: Fig, x, y, label: str) -> None:
    f.circle(x - 9, y, 12); f.circle(x + 9, y, 12); f.text(x, y - 20, label, size=11)


def oneline_generator(f: Fig, x, y, label: str) -> None:
    f.circle(x, y, 14); f.text(x, y + 5, "G", weight="bold", size=13); f.text(x, y + 32, label, size=11)


# ---------------------------------------------------------------- power
# 1. per-unit fault on a one-line diagram
f = Fig(480, 120)
oneline_generator(f, 50, 60, "X = 0.10 pu"); f.wire(64, 60, 110, 60); oneline_transformer(f, 131, 60, "X_T = 0.05 pu"); f.wire(152, 60, 200, 60)
f.text(140, 95, "13.8 kV side", size=11)
f.rect(200, 52, 90, 16, rx=2); f.text(245, 42, "line X = 0.10 pu", size=11); f.wire(290, 60, 340, 60); f.dot(340, 60)
f.line(340, 60, 352, 78, color=ACCENT, width=2.5); f.line(352, 78, 340, 96, color=ACCENT, width=2.5); f.line(340, 96, 352, 112, color=ACCENT, width=2.5)
f.text(360, 70, "three-phase fault", size=11, anchor="start"); f.text(470, 30, "all values on a 100 MVA base", size=10, anchor="end")
Ib = 100e6 / (math.sqrt(3) * 13.8e3)
If_ = Ib / 0.25
qs.append(Q(nid("power"), "power", "per-unit fault analysis",
    "In the one-line diagram shown, all reactances are on a 100 MVA base and the fault is on the 13.8 kV side. Neglecting resistance and load current, with the generator at 1.0 pu voltage, the three-phase fault current is most nearly:",
    *numeric_options(If_ / 1e3, [Ib / 1e3, Ib / 0.15 / 1e3, 4], "kA"),
    f"The reactances are in series from the source to the fault: X_total = 0.10 + 0.05 + 0.10 = 0.25 pu, so the fault current is 1.0/0.25 = 4.0 pu. The base current at 13.8 kV is I_base = 100 × 10⁶/(√3 × 13,800) = {fmt(Ib)} A, so I_fault = 4.0 × {fmt(Ib)} = {fmt(If_)} A = {fmt(If_/1e3)} kA. "
    f"The option 4 kA confuses per-unit with kA; {fmt(Ib/1e3)} kA is the base current itself; {fmt(Ib/0.15/1e3)} kA leaves out the line reactance.",
    "Power Systems, per-unit system (one-line diagrams, fault current)", 3, figure=figure(f, "A one-line diagram: generator with X = 0.10 pu, transformer X = 0.05 pu, a line of X = 0.10 pu, and a three-phase fault at the far end on the 13.8 kV side; all on a 100 MVA base.")))

# 2. wye source, line impedance, delta load
f = Fig(420, 200)
f.text(70, 30, "Y source, 120 V per phase", size=11); f.text(330, 30, "Δ load, 9 + j12 Ω per phase", size=11)
for i, yy in enumerate((60, 110, 160)):
    f.circle(50, yy, 11); f.path(f"M 43 {yy} q 3.5 -6 7 0 q 3.5 6 7 0", width=1.5)
    f.wire(61, yy, 110, yy); f.resistor(110, yy, 170, yy, "1 Ω", side=1, offset=12); f.inductor(170, yy, 230, yy, "j1 Ω", side=1, offset=12); f.wire(230, yy, 300, yy)
    f.wire(39, yy, 25, yy)
f.wire(25, 60, 25, 160); f.text(18, 115, "n", anchor="end", size=11)
f.dot(300, 60); f.dot(300, 110); f.dot(300, 160)
f.text(305, 56, "a", anchor="start", size=11); f.text(305, 106, "b", anchor="start", size=11); f.text(305, 156, "c", anchor="start", size=11)
f.resistor(300, 60, 300, 110, None); f.resistor(300, 110, 300, 160, None)
f.wire(300, 60, 380, 60); f.wire(300, 160, 380, 160); f.resistor(380, 60, 380, 160, None, side=-1)
f.text(395, 115, "Z_{Δ}", anchor="start", size=12)
f.ilabel(70, 60, 100, 60, "I_a", side=-1, offset=12)
Zy = complex(9, 12) / 3
Zt = complex(1, 1) + Zy
Ia = 120 / abs(Zt)
qs.append(Q(nid("power"), "power", "balanced three-phase circuits",
    "A balanced wye-connected source of 120 V per phase feeds a balanced delta-connected load of 9 + j12 Ω per phase through lines of 1 + j1 Ω each, as shown. The line current |I_a| is most nearly:",
    *numeric_options(Ia, [120 / abs(Zy), 120 / abs(complex(1, 1) + complex(9, 12)), math.sqrt(3) * Ia], "A"),
    f"Convert the delta load to its wye equivalent, Z_Y = Z_Δ/3 = (9 + j12)/3 = 3 + j4 Ω, and analyse one phase: the per-phase circuit is 120 V across (1 + j1) + (3 + j4) = 4 + j5 Ω = {fmt(abs(Zt))} ∠{fmt(math.degrees(cmath.phase(Zt)))}° Ω, so |I_a| = 120/{fmt(abs(Zt))} = {fmt(Ia)} A. "
    f"The option {fmt(120/abs(complex(1,1)+complex(9,12)))} A uses the delta impedance without dividing by 3; {fmt(120/abs(Zy))} A ignores the line impedance; {fmt(math.sqrt(3)*Ia)} A applies a √3 that belongs to delta phase currents, not line currents.",
    "Power Systems, balanced three-phase circuits (delta-wye conversion, per-phase analysis)", 3, figure=figure(f, "A wye-connected three-phase source feeding, through lines of 1 Ω and j1 Ω, a delta-connected load of three equal impedances; line current I_a marked.")))

# 3. transformer: reflected impedance
f = Fig(360, 170)
f.vsource(50, 140, 50, 50, "v_s", ac=True); f.wire(50, 50, 130, 50); f.wire(50, 140, 130, 140)
f.inductor(130, 50, 130, 140, None); f.inductor(170, 50, 170, 140, None)
f.line(147, 55, 147, 135, width=1.5); f.line(153, 55, 153, 135, width=1.5)
f.text(118, 36, "N₁ = 1000", size=11, anchor="end"); f.text(182, 36, "N₂ = 100", size=11, anchor="start")
f.wire(170, 50, 260, 50); f.wire(170, 140, 260, 140); f.resistor(260, 50, 260, 140, "5 Ω", side=-1)
f.text(20, 162, "Z_in seen by the source →", size=11, anchor="start")
qs.append(Q(nid("power"), "power", "ideal transformer impedance",
    "The transformer shown is ideal. The impedance seen by the source v_s is:",
    *numeric_options(500, [5, 50, 0.05], "Ω"),
    "An ideal transformer reflects a secondary impedance to the primary multiplied by the square of the turns ratio: Z_in = (N₁/N₂)² Z_L = (1000/100)² × 5 = 100 × 5 = 500 Ω. Voltage steps down by 10, current steps up by 10, so the ratio V/I at the primary is 100 times the load's. "
    "The option 50 Ω uses the turns ratio once; 0.05 Ω uses the square of the inverse ratio, which is what the secondary would see of a 5 Ω primary load.",
    "Power Systems, transformers (reflected impedance)", 2, figure=figure(f, "A source v_s driving the 1000-turn primary of an ideal transformer whose 100-turn secondary is loaded by 5 Ω.")))

# 4. power triangle
f = Fig(340, 170)
f.markers = True
f.add(f'<line x1="60" y1="140" x2="260" y2="140" stroke="{INK}" stroke-width="2" marker-end="url(#arrow)"/>')
f.add(f'<line x1="260" y1="140" x2="260" y2="40" stroke="{INK}" stroke-width="2" marker-end="url(#arrow)"/>')
f.add(f'<line x1="60" y1="140" x2="260" y2="40" stroke="{ACCENT}" stroke-width="2.5" marker-end="url(#arrow-accent)"/>')
f.text(160, 160, "P = 40 kW", size=12); f.text(275, 95, "Q", anchor="start", size=12); f.text(140, 80, "S = 50 kVA", size=12, color=ACCENT)
f.path("M 95 140 A 35 35 0 0 0 91 124", width=1.5); f.text(104, 128, "θ", size=12, anchor="start")
qs.append(Q(nid("power"), "power", "power triangle",
    "For the power triangle shown, the reactive power Q and the power factor are:",
    ["30 kvar and 0.8", "10 kvar and 0.8", "30 kvar and 0.6", "90 kvar and 0.44"], 0,
    "The triangle is right-angled: S² = P² + Q², so Q = √(50² − 40²) = √900 = 30 kvar. The power factor is cos θ = P/S = 40/50 = 0.8, lagging if Q is inductive. "
    "The option 10 kvar subtracts magnitudes instead of squares; 0.6 is sin θ = Q/S, the reactive factor.",
    "Power Systems, power theory (power triangle)", 1, figure=figure(f, "A right-angled power triangle with P = 40 kW along the base, Q vertical and S = 50 kVA as the hypotenuse; angle θ at the origin.")))

# 5. feeder voltage drop, three-phase
f = Fig(420, 120)
f.dot(40, 55); f.text(40, 40, "480 V", size=11); f.text(40, 100, "sending end", size=10)
f.resistor(40, 55, 150, 55, "0.1 Ω per phase", side=-1, offset=16); f.inductor(150, 55, 260, 55, "j0.3 Ω per phase", side=-1, offset=16)
f.wire(260, 55, 320, 55); f.dot(320, 55); f.text(320, 100, "receiving end", size=10)
f.markers = True
f.add(f'<line x1="320" y1="55" x2="360" y2="55" stroke="{INK}" stroke-width="2" marker-end="url(#arrow)"/>')
f.text(368, 50, "50 kVA", anchor="start", size=11); f.text(368, 64, "0.8 pf lag", anchor="start", size=11)
I = 50e3 / (math.sqrt(3) * 480)
dv_phase = I * (0.1 * 0.8 + 0.3 * 0.6)
dv_line = math.sqrt(3) * dv_phase
qs.append(Q(nid("power"), "power", "three-phase voltage drop",
    "The three-phase feeder shown (one phase drawn) has an impedance of 0.1 + j0.3 Ω per phase and supplies 50 kVA at 0.8 power factor lagging at a sending-end voltage of 480 V. The approximate line-to-line voltage drop along the feeder is most nearly:",
    *numeric_options(dv_line, [dv_phase, I * abs(complex(0.1, 0.3)) * math.sqrt(3), dv_line / 3], "V"),
    f"Line current: I = S/(√3 V) = 50,000/(√3 × 480) = {fmt(I)} A. Per-phase drop (approximate, in phase with the receiving voltage): ΔV_phase ≈ I(R cos θ + X sin θ) = {fmt(I)} × (0.1 × 0.8 + 0.3 × 0.6) = {fmt(I)} × 0.26 = {fmt(dv_phase)} V. "
    f"Line-to-line: ΔV_LL = √3 × {fmt(dv_phase)} = {fmt(dv_line)} V, about {fmt(dv_line/480*100)}% of 480 V. The option {fmt(dv_phase)} V is the per-phase drop; {fmt(I*abs(complex(0.1,0.3))*math.sqrt(3))} V uses |Z| without the power-factor weighting.",
    "Power Systems, transmission and distribution (three-phase voltage drop)", 3, figure=figure(f, "One phase of a three-phase feeder with 0.1 Ω and j0.3 Ω per phase between a 480 V sending end and a 50 kVA, 0.8 pf lagging load.")))

# ---------------------------------------------------------------- em
# 1. quarter-wave line
f = Fig(380, 130)
f.wire(60, 45, 300, 45); f.wire(60, 85, 300, 85)
f.text(180, 36, "Z₀ = 50 Ω, length λ/4", size=12); f.resistor(300, 45, 300, 85, "Z_L = 25 Ω", side=-1, offset=16)
f.terminal(60, 45, ""); f.terminal(60, 85, "")
f.markers = True
f.add(f'<line x1="30" y1="65" x2="52" y2="65" stroke="{ACCENT}" stroke-width="2" marker-end="url(#arrow-accent)"/>'); f.text(28, 69, "Z_in", anchor="end", size=12, color=ACCENT)
f.line(60, 45, 60, 85, width=1, dash="3 3")
qs.append(Q(nid("em"), "em", "quarter-wave transformer",
    "The lossless transmission line shown is exactly a quarter wavelength long at the operating frequency. The input impedance Z_in is:",
    *numeric_options(100, [25, 50, 12.5], "Ω"),
    "A quarter-wave section inverts the load impedance about Z₀²: Z_in = Z₀²/Z_L = 50²/25 = 100 Ω. Standing waves make the voltage maximum and current minimum (or the reverse) swap places every λ/4, so a low load impedance looks high at the input. "
    "This is the quarter-wave transformer: to match a 25 Ω load to a 100 Ω system you would use a λ/4 section of Z₀ = √(25 × 100) = 50 Ω, exactly this line. The option 50 Ω would require a matched load; 25 Ω is a half-wave line, which repeats the load.",
    "Electromagnetics, transmission lines (quarter-wave transformer)", 2, figure=figure(f, "A transmission line of characteristic impedance 50 Ω and length λ/4, terminated in Z_L = 25 Ω, with Z_in marked at the input.")))

# 2. two-layer capacitor
f = Fig(340, 170)
f.line(60, 50, 280, 50, width=4); f.line(60, 110, 280, 110, width=4)
f.rect(60, 50, 220, 30, width=0, fill="rgba(31,111,235,0.12)"); f.rect(60, 80, 220, 30, width=0, fill="rgba(31,111,235,0.28)")
f.line(60, 80, 280, 80, width=1, dash="4 3")
f.text(170, 70, "ε_r = 2, 1 mm", size=12); f.text(170, 100, "ε_r = 4, 1 mm", size=12)
f.wire(170, 50, 170, 30); f.wire(170, 110, 170, 130); f.terminal(170, 28, ""); f.terminal(170, 132, "")
f.text(60, 158, "plate area A = 0.01 m²", anchor="start", size=11)
e0 = 8.854e-12
C = e0 * 0.01 / (1e-3 / 2 + 1e-3 / 4)
qs.append(Q(nid("em"), "em", "capacitor with layered dielectrics",
    "The parallel-plate capacitor shown has plates of area 0.01 m² and two dielectric layers, each 1 mm thick, with relative permittivities 2 and 4. Its capacitance is most nearly:",
    *numeric_options(C * 1e12, [e0 * 0.01 / 2e-3 * 3 * 1e12, e0 * 0.01 / 2e-3 * 6 * 1e12, e0 * 0.01 / 2e-3 * 2 * 1e12], "pF"),
    f"The two layers are two capacitors in series (the same charge sits on each interface): C₁ = ε₀ × 2 × A/d = {fmt(e0*2*0.01/1e-3*1e12)} pF and C₂ = ε₀ × 4 × A/d = {fmt(e0*4*0.01/1e-3*1e12)} pF, so C = C₁C₂/(C₁ + C₂) = {fmt(C*1e12)} pF. "
    f"Equivalently C = ε₀A/(d₁/ε_r1 + d₂/ε_r2). The option {fmt(e0*0.01/2e-3*3*1e12)} pF averages the permittivities, which is right only for layers side by side (in parallel), not stacked.",
    "Electromagnetics, electrostatics (capacitance with layered dielectrics)", 2, figure=figure(f, "Two parallel plates with two stacked dielectric layers between them: ε_r = 2, 1 mm thick, over ε_r = 4, 1 mm thick; plate area 0.01 m².")))

# ---------------------------------------------------------------- comms
# 1. AM spectrum
f = Fig(420, 160)
f.axes(40, 120, 350, 30, "f (kHz)", "")
for x, h, lab in [(200, 80, "1000"), (160, 40, "995"), (240, 40, "1005")]:
    f.line(x, 120, x, 120 - h, color=ACCENT, width=2.5); f.dot(x, 120 - h, color=ACCENT); f.tick(x, 120, lab)
qs.append(Q(nid("comms"), "comms", "AM spectrum",
    "The spectrum shown is that of an amplitude-modulated signal. The modulating frequency and the transmitted bandwidth are:",
    ["5 kHz and 10 kHz", "10 kHz and 5 kHz", "5 kHz and 5 kHz", "1,000 kHz and 10 kHz"], 0,
    "Standard AM with a single tone has the carrier at f_c and one sideband on each side at f_c ± f_m. The sidebands here sit 5 kHz from the 1,000 kHz carrier, so f_m = 5 kHz, and the signal occupies from 995 to 1,005 kHz: a bandwidth of 2f_m = 10 kHz. "
    "The sideband lines are half the carrier's height when the modulation index is 1 (each carries m/2 of the carrier amplitude).",
    "Communications, amplitude modulation (spectrum, bandwidth)", 1, figure=figure(f, "A line spectrum with a tall line at 1,000 kHz and two shorter lines at 995 and 1,005 kHz.")))

# 2. 16-QAM constellation
f = Fig(300, 220)
cx, cy = 150, 110
f.axes(40, cy, 270, 20, "I", "Q"); f.line(cx, cy, cx, 205, width=1.5); f.line(40, cy, cx, cy, width=1.5)
for i in (-3, -1, 1, 3):
    for j in (-3, -1, 1, 3):
        f.dot(cx + i * 22, cy - j * 22, r=4, color=ACCENT)
qs.append(Q(nid("comms"), "comms", "digital modulation",
    "A modem uses the constellation shown at a symbol rate of 1 million symbols per second. Its bit rate is:",
    *numeric_options(4, [16, 1, 2], "Mbit/s"),
    "The constellation has 16 points (a 4 × 4 grid): 16-QAM. Each symbol carries log₂16 = 4 bits, so the bit rate is 4 bits/symbol × 1 Msymbol/s = 4 Mbit/s. "
    "The option 16 Mbit/s uses the number of points instead of its logarithm; 2 Mbit/s would be 4-QAM (QPSK) with 2 bits per symbol.",
    "Communications, digital modulation (QAM constellations, bits per symbol)", 1, figure=figure(f, "A 4 by 4 grid of 16 constellation points centred on the origin of I and Q axes.")))

assert len(qs) == 5 + 2 + 2, len(qs)
drop_questions([q.id for q in qs])
write_batch(qs)
