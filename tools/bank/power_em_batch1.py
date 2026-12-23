"""Power Systems (power-003 to power-024, 22) and Electromagnetics
(em-002 to em-012, 11).

Power sub-topics: power theory (single- and three-phase power, power factor
correction, wye and delta loads), transformers (ideal relations, per-unit,
short-circuit test, efficiency, regulation), transmission and distribution
(voltage drop, line losses, why high voltage), motors and generators
(synchronous speed, slip, input current, generator frequency, DC back-emf),
protection (continuous-load sizing, coordination, differential relays).

Electromagnetics sub-topics: electrostatics (Coulomb, point-charge field,
Gauss), magnetostatics (Ampère, Faraday, solenoid inductance), skin depth,
Maxwell's equations, plane waves, transmission lines (Z₀, VSWR).

Run from tools/bank:  python3 power_em_batch1.py
"""
import math

from common import Q, fmt, numeric_options, write_batch

qs: list[Q] = []
counters = {"power": 2, "em": 1}


def nid(area: str) -> str:
    counters[area] += 1
    return f"{area}-{counters[area]:03d}"


SQ3 = math.sqrt(3)
MU0 = 4 * math.pi * 1e-7
EPS0 = 8.854e-12
K = 1 / (4 * math.pi * EPS0)

# ================================================================ Power theory
V, I, pf = 240, 10, 0.6
S, P, Qr = V * I, V * I * pf, V * I * math.sqrt(1 - pf**2)
qs.append(Q(nid("power"), "power", "single-phase complex power",
    "A single-phase load draws 10 A from a 240 V supply at a power factor of 0.6 lagging. The reactive power absorbed by the load is most nearly:",
    *numeric_options(Qr, [P, S, S * 0.8 / 0.6], "var"),
    f"Apparent power S = VI = 240 × 10 = {fmt(S)} VA. Real power P = S × pf = {fmt(P)} W, and reactive power Q = S × sin θ = S × √(1 − pf²) = 2,400 × 0.8 = {fmt(Qr)} var, lagging (inductive). "
    f"Check: √(P² + Q²) = √({fmt(P)}² + {fmt(Qr)}²) = {fmt(S)} VA. The option {fmt(P)} var is the real power; {fmt(S)} var is the apparent power.",
    "Power Systems, power theory (real, reactive and apparent power)", 1))

P = 50
t1, t2 = math.tan(math.acos(0.7)), math.tan(math.acos(0.95))
Qc = P * (t1 - t2)
qs.append(Q(nid("power"), "power", "power factor correction",
    "A 50 kW load operates at a power factor of 0.7 lagging. The capacitor bank (in kvar) required to raise the power factor to 0.95 lagging is most nearly:",
    *numeric_options(Qc, [P * t1, P * t2, P * (0.95 - 0.7)], "kvar"),
    f"The capacitors supply the difference in reactive power at constant real power: Q_C = P(tan θ₁ − tan θ₂), with θ₁ = cos⁻¹ 0.7 = {fmt(math.degrees(math.acos(0.7)))}° and θ₂ = cos⁻¹ 0.95 = {fmt(math.degrees(math.acos(0.95)))}°. "
    f"Q_C = 50 × ({fmt(t1)} − {fmt(t2)}) = {fmt(Qc)} kvar. The option {fmt(P*t1)} kvar corrects all the way to unity power factor; {fmt(P*t2)} kvar is the reactive power that remains after correction.",
    "Power Systems, power theory (power factor correction)", 2))

VL, Zm = 208, 10
Ip = VL / SQ3 / Zm
qs.append(Q(nid("power"), "power", "wye-connected load",
    "A balanced wye-connected load with 10 ∠30° Ω per phase is supplied from a 208 V (line-to-line) three-phase source. The line current is most nearly:",
    *numeric_options(Ip, [Ip / SQ3, VL / Zm, Ip * 3], "A"),
    f"In a wye connection the phase voltage is the line voltage divided by √3: V_phase = 208/√3 = {fmt(VL/SQ3)} V, and the line current equals the phase current: I = V_phase/|Z| = {fmt(VL/SQ3)}/10 = {fmt(Ip)} A, lagging the phase voltage by 30°. "
    f"The option {fmt(VL/Zm)} A applies the line voltage directly to the phase impedance; {fmt(Ip/SQ3)} A divides by √3 twice.",
    "Power Systems, power theory (balanced wye loads)", 2))

Iph = 20
qs.append(Q(nid("power"), "power", "delta-connected load",
    "Each phase of a balanced delta-connected load carries 20 A. The line current supplied to the load is most nearly:",
    *numeric_options(Iph * SQ3, [Iph, Iph / SQ3, Iph * 3], "A"),
    f"In a delta connection the line voltage equals the phase voltage, but each line current is the phasor difference of two phase currents 120° apart, so I_line = √3 × I_phase = 1.732 × 20 = {fmt(Iph*SQ3)} A. "
    f"The option 20 A is correct only for a wye connection, where line and phase currents are the same; {fmt(Iph/SQ3)} A divides instead of multiplying.",
    "Power Systems, power theory (balanced delta loads)", 1))

VL, IL, pf = 4160, 100, 0.9
P3 = SQ3 * VL * IL * pf
qs.append(Q(nid("power"), "power", "three-phase power",
    "A balanced three-phase load draws a line current of 100 A at 0.9 power factor from a 4,160 V (line-to-line) feeder. The total real power is most nearly:",
    *numeric_options(P3 / 1e3, [VL * IL * pf / 1e3, SQ3 * VL * IL / 1e3, 3 * VL * IL * pf / 1e3], "kW"),
    f"P = √3 × V_L × I_L × pf = 1.732 × 4,160 × 100 × 0.9 = {fmt(P3)} W = {fmt(P3/1e3)} kW, whether the load is wye or delta. "
    f"The option {fmt(VL*IL*pf/1e3)} kW omits the √3; {fmt(SQ3*VL*IL/1e3)} kW is the apparent power in kVA; {fmt(3*VL*IL*pf/1e3)} kW multiplies by 3 instead of √3, which is only right with phase voltage and phase current.",
    "Power Systems, power theory (three-phase power)", 1))

# ================================================================ Transformers and per-unit
Sb, Vb, zpu = 50e6, 13.8e3, 0.10
Ib = Sb / (SQ3 * Vb)
Isc = Ib / zpu
qs.append(Q(nid("power"), "power", "transformer short-circuit current",
    "A 50 MVA, 138 kV/13.8 kV three-phase transformer has an impedance of 10% on its own base. With an infinite bus on the 138 kV side, the three-phase fault current at the 13.8 kV terminals is most nearly:",
    *numeric_options(Isc, [Ib, Sb / Vb / zpu, Ib / zpu * 10], "A", 4),
    f"Base current on the low side: I_base = S/(√3 V) = 50 × 10⁶/(1.732 × 13,800) = {fmt(Ib, sig=4)} A. A fault fed through 0.10 pu impedance from a 1.0 pu source draws 1.0/0.10 = 10 pu, so I_fault = 10 × {fmt(Ib, sig=4)} = {fmt(Isc, sig=4)} A. "
    f"The option {fmt(Ib, sig=4)} A is the rated current, not the fault current; {fmt(Sb/Vb/zpu, sig=4)} A omits the √3 in the base current.",
    "Power Systems, transformers (per-unit impedance and fault current)", 3))

Vb, Sb, Zact = 13.8e3, 100e6, 0.5
Zb = Vb**2 / Sb
qs.append(Q(nid("power"), "power", "per-unit impedance",
    "On a 100 MVA, 13.8 kV base, a line impedance of 0.5 Ω corresponds to a per-unit value of most nearly:",
    *numeric_options(Zact / Zb, [Zact / 13.8, Zact / Zb * 2, Zb / Zact], "pu"),
    f"Z_base = V_base²/S_base = (13,800)²/(100 × 10⁶) = {fmt(Zb)} Ω, so Z_pu = Z_actual/Z_base = 0.5/{fmt(Zb)} = {fmt(Zact/Zb)} pu. "
    f"Per-unit values let transformers drop out of the calculation, since a properly chosen base gives the same per-unit impedance on both sides. The option {fmt(Zb/Zact)} is the ratio upside down.",
    "Power Systems, transformers (per-unit system, base impedance)", 2))

qs.append(Q(nid("power"), "power", "change of base",
    "A transformer's nameplate gives its impedance as 8% on its own 25 MVA rating. On a 100 MVA system base at the same voltage, the impedance is:",
    *numeric_options(8 * 100 / 25, [8 / 4, 8, 16], "%"),
    f"Per-unit impedance scales directly with the power base and inversely with the square of the voltage base: Z_new = Z_old × (S_new/S_old) × (V_old/V_new)² = 0.08 × (100/25) × 1 = 0.32 = 32%. "
    f"A larger power base means a larger base current, so the same ohms are a bigger fraction of the base. The option 2% divides instead of multiplying.",
    "Power Systems, transformers (per-unit change of base)", 2))

Vsc, Isc_t, Psc = 120, 10, 400
Req = Psc / Isc_t**2
Zeq = Vsc / Isc_t
Xeq = math.sqrt(Zeq**2 - Req**2)
qs.append(Q(nid("power"), "power", "short-circuit test",
    "In a short-circuit test on a transformer, rated current of 10 A flows when 120 V is applied to the primary with the secondary shorted, and the wattmeter reads 400 W. The equivalent leakage reactance referred to the primary is most nearly:",
    *numeric_options(Xeq, [Req, Zeq, Zeq - Req], "Ω"),
    f"The short-circuit test gives the series branch: |Z_eq| = V/I = 120/10 = {fmt(Zeq)} Ω and R_eq = P/I² = 400/100 = {fmt(Req)} Ω, so X_eq = √(Z² − R²) = √({fmt(Zeq)}² − {fmt(Req)}²) = {fmt(Xeq)} Ω. "
    f"Because the applied voltage is small, the core branch draws negligible current and the 400 W is almost entirely copper loss. The option {fmt(Zeq)} Ω is the impedance magnitude; {fmt(Req)} Ω is the resistance.",
    "Power Systems, transformers (short-circuit and open-circuit tests)", 2))

Srated, pf_t, Pcore, Pcu = 10e3, 0.8, 100, 200
Pout = Srated * pf_t
eff = Pout / (Pout + Pcore + Pcu)
qs.append(Q(nid("power"), "power", "transformer efficiency",
    "A 10 kVA transformer has a core loss of 100 W and a full-load copper loss of 200 W. Its efficiency at full load and 0.8 power factor is most nearly:",
    *numeric_options(eff * 100, [Srated / (Srated + Pcore + Pcu) * 100, Pout / (Pout + Pcore) * 100, Pout / (Pout + Pcu) * 100], "%"),
    f"Output power = 10,000 VA × 0.8 = {fmt(Pout)} W. Efficiency = P_out/(P_out + P_core + P_cu) = 8,000/(8,000 + 100 + 200) = {fmt(eff*100)}%. "
    f"The core loss is constant at rated voltage and the copper loss scales with the square of the load current. The option {fmt(Srated/(Srated+Pcore+Pcu)*100)}% uses the kVA rating as if it were watts; {fmt(Pout/(Pout+Pcu)*100)}% forgets the core loss.",
    "Power Systems, transformers (efficiency, core and copper losses)", 2))

Vnl, Vfl = 240, 230
VR = (Vnl - Vfl) / Vfl * 100
qs.append(Q(nid("power"), "power", "voltage regulation",
    "A transformer's secondary voltage is 240 V at no load and 230 V at rated load. Its voltage regulation is most nearly:",
    *numeric_options(VR, [(Vnl - Vfl) / Vnl * 100, VR / 2, 10], "%"),
    f"Voltage regulation = (V_no-load − V_full-load)/V_full-load = (240 − 230)/230 = {fmt(VR)}%. The drop is caused by the load current through the transformer's leakage reactance and winding resistance; a lagging load makes it worse, a leading load can make it negative. "
    f"The option {fmt((Vnl-Vfl)/Vnl*100)}% divides by the no-load voltage, which is the wrong reference.",
    "Power Systems, transformers (voltage regulation)", 1))

# ================================================================ Transmission and distribution
R, X, Il, pf = 0.5, 1.0, 50, 0.8
sin = math.sqrt(1 - pf**2)
dV = Il * (R * pf + X * sin)
qs.append(Q(nid("power"), "power", "feeder voltage drop",
    "A single-phase feeder has a resistance of 0.5 Ω and a reactance of 1.0 Ω. When it carries 50 A at 0.8 power factor lagging, the voltage drop along the feeder is most nearly:",
    *numeric_options(dV, [Il * R * pf, Il * X * sin, Il * math.hypot(R, X)], "V"),
    f"For a lagging load the drop in voltage magnitude is approximately I(R cos θ + X sin θ) = 50 × (0.5 × 0.8 + 1.0 × 0.6) = 50 × 1.0 = {fmt(dV)} V. "
    f"Both the resistive and the reactive parts of the line matter, weighted by the load's power factor. The option {fmt(Il*math.hypot(R,X))} V is I|Z|, the magnitude of the phasor drop, which is not aligned with the receiving-end voltage; {fmt(Il*R*pf)} V counts the resistance only.",
    "Power Systems, transmission and distribution (voltage drop)", 2))

Rc, Il = 0.2, 100
Ploss = 3 * Il**2 * Rc
qs.append(Q(nid("power"), "power", "line losses",
    "Each conductor of a three-phase line has a resistance of 0.2 Ω. When the line carries 100 A per phase, the total power lost in the line is most nearly:",
    *numeric_options(Ploss / 1e3, [Il**2 * Rc / 1e3, SQ3 * Il**2 * Rc / 1e3, 9 * Il**2 * Rc / 1e3], "kW"),
    f"Each of the three conductors dissipates I²R = 100² × 0.2 = {fmt(Il**2*Rc)} W, so the line loses 3 × {fmt(Il**2*Rc)} = {fmt(Ploss)} W = {fmt(Ploss/1e3)} kW. "
    f"The option {fmt(Il**2*Rc/1e3)} kW counts one conductor only; {fmt(SQ3*Il**2*Rc/1e3)} kW multiplies by √3, which belongs in the power formula, not in a loss count over three conductors.",
    "Power Systems, transmission and distribution (I²R losses)", 1))

qs.append(Q(nid("power"), "power", "high-voltage transmission",
    "A fixed amount of power is to be transmitted over a line. If the transmission voltage is raised by a factor of 10 while the conductors stay the same, the I²R losses in the line:",
    ["fall by a factor of 100", "fall by a factor of 10", "stay the same", "rise by a factor of 10"], 0,
    "For a given power and power factor, the current is inversely proportional to the voltage, so ten times the voltage means one tenth of the current. The losses are proportional to the square of the current, so they fall by a factor of 10² = 100. "
    "This is why bulk power is transmitted at hundreds of kilovolts and stepped down near the loads; the cost is insulation and clearance, which grow with voltage.",
    "Power Systems, transmission and distribution (losses and transmission voltage)", 1))

# ================================================================ Motors and generators
f, poles = 60, 4
ns = 120 * f / poles
qs.append(Q(nid("power"), "power", "synchronous speed",
    "The synchronous speed of a four-pole induction motor connected to a 60 Hz supply is:",
    *numeric_options(ns, [ns / 2, 1200, ns * 2], "rpm"),
    f"n_s = 120f/P = 120 × 60/4 = {fmt(ns, sig=4)} rpm. The stator field rotates once per cycle for a two-pole machine, and each added pair of poles divides the speed. "
    f"The rotor of an induction motor turns slightly slower than this; a synchronous motor turns at exactly this speed. The option 3,600 rpm is the two-pole speed; 1,200 rpm is six poles.",
    "Power Systems, motors and generators (synchronous speed)", 1))

nr = 1746
s = (ns - nr) / ns * 100
qs.append(Q(nid("power"), "power", "slip",
    "A four-pole, 60 Hz induction motor runs at 1,746 rpm at full load. Its slip is most nearly:",
    *numeric_options(s, [s / 2, 5, 6], "%"),
    f"Synchronous speed is 120 × 60/4 = 1,800 rpm, so slip s = (n_s − n_r)/n_s = (1,800 − 1,746)/1,800 = {fmt(s)}%. "
    f"Slip is what induces current in the rotor and produces torque: at synchronous speed the slip and the torque would both be zero. Full-load slip of a few percent is typical for a standard motor. The rotor-current frequency is s × f = {fmt(s/100*60)} Hz.",
    "Power Systems, motors and generators (induction motor slip)", 1))

Pout_hp, eff_m, Vm, pfm = 10, 0.85, 230, 0.85
Pout_w = Pout_hp * 746
Iin = Pout_w / eff_m / (Vm * pfm)
qs.append(Q(nid("power"), "power", "motor input current",
    "A single-phase motor delivers 10 hp at 85% efficiency from a 230 V supply at a power factor of 0.85. The current it draws is most nearly:",
    *numeric_options(Iin, [Pout_w / Vm, Pout_w / (Vm * pfm), Iin / eff_m], "A"),
    f"Output power = 10 hp × 746 W/hp = {fmt(Pout_w, sig=4)} W. Input power = output/efficiency = {fmt(Pout_w, sig=4)}/0.85 = {fmt(Pout_w/eff_m, sig=4)} W. Current I = P_in/(V × pf) = {fmt(Pout_w/eff_m, sig=4)}/(230 × 0.85) = {fmt(Iin)} A. "
    f"The option {fmt(Pout_w/(Vm*pfm))} A forgets the efficiency (the losses must also be supplied); {fmt(Pout_w/Vm)} A forgets both the efficiency and the power factor.",
    "Power Systems, motors and generators (efficiency and input current)", 2))

pg, ng = 6, 1200
fg = pg * ng / 120
qs.append(Q(nid("power"), "power", "generator frequency",
    "A six-pole synchronous generator is driven at 1,200 rpm. The frequency of its output voltage is:",
    *numeric_options(fg, [ng / 60, 50, pg * ng / 60], "Hz"),
    f"f = P × n/120 = 6 × 1,200/120 = {fmt(fg)} Hz; equivalently, three pole pairs pass each stator coil every revolution, and 1,200 rpm is 20 revolutions per second, giving 60 cycles per second. "
    f"The option 20 Hz forgets the poles; 120 Hz counts every pole instead of every pole pair.",
    "Power Systems, motors and generators (synchronous machine frequency)", 1))

Vt, Ra, Ia = 120, 0.5, 20
Ea = Vt - Ia * Ra
qs.append(Q(nid("power"), "power", "DC motor back emf",
    "A DC motor with an armature resistance of 0.5 Ω draws an armature current of 20 A from a 120 V supply. The back emf generated by the armature is:",
    *numeric_options(Ea, [Vt - 2 * Ia * Ra, Vt, Vt + Ia * Ra], "V"),
    f"For a motor, the supply voltage equals the back emf plus the armature drop: V_t = E_a + I_a R_a, so E_a = 120 − 20 × 0.5 = {fmt(Ea)} V. The back emf is proportional to flux and speed, which is how the motor settles at a speed where it draws just enough current for its load. "
    f"The option {fmt(Vt + Ia*Ra)} V adds the drop, which is the generator relation (V_t = E_a − I_a R_a solved for E_a).",
    "Power Systems, motors and generators (DC machine armature equation)", 2))

# ================================================================ Protection
qs.append(Q(nid("power"), "power", "continuous-load sizing",
    "A branch circuit supplies a continuous load of 20 A. The minimum rating of its overcurrent protective device, by the usual 125% rule for continuous loads, is:",
    *numeric_options(20 * 1.25, [16, 20, 30], "A"),
    "A continuous load is one expected to run for three hours or more; to keep the conductors and the breaker from running hot, the breaker rating and conductor ampacity must be at least 125% of the continuous load: 1.25 × 20 A = 25 A. "
    "A 20 A breaker would be loaded to 100% continuously, which is not permitted; 30 A exceeds the minimum and would need conductors rated for it.",
    "Power Systems, protection (overcurrent device sizing, continuous loads)", 1))

qs.append(Q(nid("power"), "power", "protective coordination",
    "In a properly coordinated radial distribution system, a fault at the end of a branch circuit should be cleared by:",
    ["the protective device nearest the fault on its source side, leaving the rest of the system in service",
     "the main breaker at the substation, so that the whole feeder is de-energized for safety",
     "all the devices between the source and the fault, operating simultaneously",
     "the device with the largest current rating, since it carries the most fault current"], 0,
    "Selective coordination means that for any fault, only the smallest possible part of the system is interrupted: the device immediately upstream of the fault operates first, and the upstream devices have longer time-current curves (or higher pickups) so that they trip only if the downstream device fails. "
    "The curves are plotted together on a time-current graph, and a margin is kept between them at every current.",
    "Power Systems, protection (selective coordination, time-current curves)", 2))

qs.append(Q(nid("power"), "power", "differential protection",
    "A differential relay protecting a power transformer operates when:",
    ["the current entering the protected zone differs from the current leaving it by more than the relay's setting",
     "the current through the transformer exceeds its rated value for a set time",
     "the transformer's oil temperature exceeds a limit",
     "the system frequency drops below its nominal value"], 0,
    "Differential protection compares the currents at the boundaries of a zone through current transformers, scaled for the turns ratio. For load current and for faults outside the zone, what goes in comes out and the difference is near zero; an internal fault diverts current, the difference exceeds the setting and the relay trips both sides instantly. "
    "Overcurrent relays respond to current magnitude and time, not to the difference; temperature and frequency have their own protective devices.",
    "Power Systems, protection (differential relays, zones of protection)", 2))

assert counters["power"] == 24, counters

# ================================================================ Electromagnetics
q1, q2, r = 2e-6, 3e-6, 0.1
F = K * q1 * q2 / r**2
qs.append(Q(nid("em"), "em", "Coulomb's law",
    "Two point charges of 2 μC and 3 μC are 0.1 m apart in free space. The magnitude of the force between them is most nearly:",
    *numeric_options(F, [F * r, F / r, F * r**2], "N"),
    f"F = q₁q₂/(4πε₀r²) = (8.99 × 10⁹)(2 × 10⁻⁶)(3 × 10⁻⁶)/(0.1)² = {fmt(F)} N, repulsive since both charges are positive. "
    f"The distance must be squared: the option {fmt(F*r)} N divides by r once; {fmt(F/r)} N divides by r³.",
    "Electromagnetics, electrostatics (Coulomb's law)", 1))

Qc, r = 5e-9, 0.2
E = K * Qc / r**2
qs.append(Q(nid("em"), "em", "field of a point charge",
    "The electric field magnitude at a distance of 0.2 m from a 5 nC point charge in free space is most nearly:",
    *numeric_options(E, [E * r, E / r, E * 10], "V/m"),
    f"E = Q/(4πε₀r²) = (8.99 × 10⁹)(5 × 10⁻⁹)/(0.2)² = {fmt(K*Qc)}/0.04 = {fmt(E)} V/m, directed radially away from the positive charge. "
    f"The option {fmt(E*r)} V/m divides by r instead of r²; {fmt(E/r)} V/m divides by r³.",
    "Electromagnetics, electrostatics (electric field of a point charge)", 1))

Qg = 10e-9
flux = Qg / EPS0
qs.append(Q(nid("em"), "em", "Gauss's law",
    "A closed surface encloses a total charge of 10 nC. The net electric flux through the surface is most nearly:",
    *numeric_options(flux, [flux / (4 * math.pi), flux * 4 * math.pi, flux / 10], "V·m"),
    f"Gauss's law: the net flux of E through any closed surface equals the enclosed charge divided by ε₀, regardless of the surface's shape or where the charge sits inside it: Φ_E = Q/ε₀ = 10 × 10⁻⁹/(8.854 × 10⁻¹²) = {fmt(flux)} V·m (N·m²/C). "
    f"The option {fmt(flux/(4*math.pi))} divides by 4π, which belongs in Coulomb's constant, not in Gauss's law.",
    "Electromagnetics, electrostatics (Gauss's law)", 2))

Iw, rw = 10, 0.05
B = MU0 * Iw / (2 * math.pi * rw)
qs.append(Q(nid("em"), "em", "Ampère's law",
    "A long straight wire carries 10 A. The magnetic flux density at a point 5 cm from the wire's axis, in air, is most nearly:",
    *numeric_options(B * 1e6, [B * 1e5, B * 1e7, B * 2e6], "μT"),
    f"By Ampère's law, the field circles the wire with H = I/(2πr) = 10/(2π × 0.05) = {fmt(Iw/(2*math.pi*rw))} A/m, and B = μ₀H = (4π × 10⁻⁷)(10)/(2π × 0.05) = {fmt(B*1e6)} μT. "
    f"That is roughly the strength of the Earth's field. The option {fmt(B*2e6)} μT drops the factor of 2; {fmt(B*1e5)} μT and {fmt(B*1e7)} μT misplace the decimal point.",
    "Electromagnetics, magnetostatics (Ampère's law, field of a long wire)", 1))

N, dphi, dt = 200, 2e-3, 10e-3
emf = N * dphi / dt
qs.append(Q(nid("em"), "em", "Faraday's law",
    "The magnetic flux linking a 200-turn coil rises uniformly from zero to 2 mWb in 10 ms. The magnitude of the voltage induced in the coil is:",
    *numeric_options(emf, [dphi / dt, emf / 10, emf * 10], "V"),
    f"Faraday's law: e = N dΦ/dt = 200 × (2 × 10⁻³ Wb)/(10 × 10⁻³ s) = 200 × {fmt(dphi/dt)} = {fmt(emf)} V, with a polarity (Lenz's law) that opposes the change in flux. "
    f"The option {fmt(dphi/dt)} V is the rate of change of flux for a single turn; the turns multiply it.",
    "Electromagnetics, magnetostatics (Faraday's law of induction)", 1))

Ns, A, l = 500, 1e-4, 0.1
L = MU0 * Ns**2 * A / l
qs.append(Q(nid("em"), "em", "solenoid inductance",
    "A 500-turn air-core solenoid is 10 cm long with a cross-sectional area of 1.0 cm². Its inductance is most nearly:",
    *numeric_options(L * 1e6, [MU0 * Ns * A / l * 1e6, L * 1e7, L * 1e5], "μH"),
    f"L = μ₀N²A/l = (4π × 10⁻⁷)(500)²(1.0 × 10⁻⁴)/0.10 = {fmt(L)} H = {fmt(L*1e6)} μH. Inductance grows with the square of the turns, because the turns both produce the flux and link it. "
    f"The option {fmt(MU0*Ns*A/l*1e6)} μH uses N instead of N²; the others misplace the area or length conversion by a factor of 10.",
    "Electromagnetics, magnetostatics (inductance of a solenoid)", 2))

sigma = 5.8e7
def skin(freq):
    return 1 / math.sqrt(math.pi * freq * MU0 * sigma)
d1 = skin(1e6)
qs.append(Q(nid("em"), "em", "skin depth",
    "The skin depth of copper (σ = 5.8 × 10⁷ S/m, μ = μ₀) at 1 MHz is most nearly:",
    *numeric_options(d1 * 1e6, [skin(1e8) * 1e6, skin(1e5) * 1e6, skin(1e4) * 1e6], "μm"),
    f"δ = 1/√(πfμσ) = 1/√(π × 10⁶ × 4π × 10⁻⁷ × 5.8 × 10⁷) = {fmt(d1)} m = {fmt(d1*1e6)} μm. At high frequency the current crowds into a layer about one skin depth thick at the conductor's surface, so the AC resistance of a thick wire is far above its DC resistance. "
    f"Skin depth falls with the square root of frequency: at 100 MHz it is {fmt(skin(1e8)*1e6)} μm, at 10 kHz {fmt(skin(1e4)*1e6)} μm.",
    "Electromagnetics, magnetostatics (skin effect)", 2))

qs.append(Q(nid("em"), "em", "Maxwell's equations",
    "Which of Maxwell's equations expresses the fact that magnetic field lines always close on themselves, so that there are no isolated magnetic poles?",
    ["∇ · B = 0", "∇ · D = ρ", "∇ × E = −∂B/∂t", "∇ × H = J + ∂D/∂t"], 0,
    "The divergence of B is zero everywhere: as much flux enters any closed surface as leaves it, so field lines have no beginning or end and a north pole never exists without a south pole. "
    "∇ · D = ρ is Gauss's law, with electric field lines starting and ending on charges; ∇ × E = −∂B/∂t is Faraday's law; ∇ × H = J + ∂D/∂t is Ampère's law with Maxwell's displacement-current term.",
    "Electromagnetics, Maxwell's equations (differential form)", 1))

fw, er = 300e6, 4
lam0 = 3e8 / fw
lam = lam0 / math.sqrt(er)
qs.append(Q(nid("em"), "em", "wavelength in a dielectric",
    "A 300 MHz plane wave propagates in a lossless, non-magnetic dielectric with a relative permittivity of 4. Its wavelength in the dielectric is:",
    *numeric_options(lam, [lam0, lam0 / er, lam0 * 2], "m"),
    f"In free space λ₀ = c/f = 3 × 10⁸/(300 × 10⁶) = {fmt(lam0)} m. In the dielectric the phase velocity is c/√ε_r, so the wavelength shrinks by the same factor: λ = λ₀/√ε_r = {fmt(lam0)}/2 = {fmt(lam)} m, while the frequency stays the same. "
    f"The option {fmt(lam0/er)} m divides by ε_r instead of its square root; {fmt(lam0*2)} m goes the wrong way.",
    "Electromagnetics, electrodynamics (plane waves in dielectrics)", 1))

Lt, Ct = 250e-9, 100e-12
Z0 = math.sqrt(Lt / Ct)
qs.append(Q(nid("em"), "em", "characteristic impedance",
    "A lossless transmission line has an inductance of 250 nH/m and a capacitance of 100 pF/m. Its characteristic impedance is:",
    *numeric_options(Z0, [Z0 / 2, Z0 * 2, Lt / Ct], "Ω"),
    f"Z₀ = √(L/C) = √(250 × 10⁻⁹/100 × 10⁻¹²) = √{fmt(Lt/Ct)} = {fmt(Z0)} Ω, the ratio of voltage to current for a wave traveling in one direction. "
    f"The option {fmt(Lt/Ct)} Ω is L/C without the square root. The same line's propagation velocity is 1/√(LC) = {fmt(1/math.sqrt(Lt*Ct)/1e8)} × 10⁸ m/s.",
    "Electromagnetics, transmission lines (characteristic impedance)", 1))

ZL, Z0r = 100, 50
G = (ZL - Z0r) / (ZL + Z0r)
vswr = (1 + abs(G)) / (1 - abs(G))
qs.append(Q(nid("em"), "em", "reflection and VSWR",
    "A 50 Ω transmission line is terminated in a 100 Ω resistive load. The voltage standing wave ratio on the line is:",
    *numeric_options(vswr, [G, 1 + G, 3], ""),
    f"The reflection coefficient at the load is Γ = (Z_L − Z₀)/(Z_L + Z₀) = (100 − 50)/(100 + 50) = {fmt(G)}, and VSWR = (1 + |Γ|)/(1 − |Γ|) = {fmt(1+G)}/{fmt(1-G)} = {fmt(vswr)}. "
    f"A matched load gives Γ = 0 and VSWR = 1; an open or short gives |Γ| = 1 and an infinite VSWR. The option {fmt(G)} is the reflection coefficient itself.",
    "Electromagnetics, transmission lines (reflection coefficient, standing wave ratio)", 2))

assert counters["em"] == 12, counters
assert len(qs) == 33, len(qs)
write_batch(qs)
