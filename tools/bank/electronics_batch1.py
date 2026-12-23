"""Electronics, batch 1: electronics-003 to electronics-022 (20 questions).

Sub-topics from the official list: solid-state fundamentals; discrete
devices (diodes, BJTs, MOSFETs, biasing, small-signal models); amplifiers;
operational amplifiers; instrumentation; power electronics.

Run from the repo root:  python3 tools/bank/electronics_batch1.py
"""
import math

from common import Q, fmt, numeric_options, write_batch

qs: list[Q] = []
n = 2


def nid() -> str:
    global n
    n += 1
    return f"electronics-{n:03d}"


# ------------------------------------------------------- solid-state fundamentals
qs.append(Q(nid(), "electronics", "semiconductor doping",
    "Silicon is doped with a small amount of phosphorus, which has five valence electrons. The result is:",
    ["n-type silicon, with electrons as the majority carriers", "p-type silicon, with holes as the majority carriers", "intrinsic silicon, with equal electron and hole concentrations", "an insulator, because the extra electrons fill the valence band"], 0,
    "A group V atom (phosphorus, arsenic, antimony) brings one more valence electron than silicon's four. The fifth electron is loosely bound and is donated to the conduction band, so the dopant is a donor and the material is n-type: electrons are the majority carriers, holes the minority. "
    "A group III atom such as boron does the opposite: it accepts an electron, leaves a hole, and makes p-type silicon.",
    "Electronics, solid-state fundamentals (donors and acceptors)", 1))

VT = 0.026
ratio = math.exp(0.060 / VT)
opts, ans = numeric_options(ratio, [2.0, 60 / 26, 100.0], "")
qs.append(Q(nid(), "electronics", "diode equation",
    "A silicon diode at room temperature (thermal voltage 26 mV, ideality factor 1) is forward biased well above the thermal voltage. If its forward voltage is raised by 60 mV, its current increases by a factor of most nearly:",
    opts, ans,
    f"In forward bias the diode equation reduces to I ≈ I_s e^(V/nV_T), so a change ΔV multiplies the current by e^(ΔV/V_T) = e^(60/26) = e^2.31 = {fmt(ratio)}. "
    f"This is the familiar rule that the current rises tenfold for every 60 mV (2.3 V_T), or doubles for every 18 mV. The option {fmt(60/26)} is the exponent itself; 2 is the doubling that takes only 18 mV.",
    "Electronics, discrete devices (diode equation, thermal voltage)", 2))

vp = 10
vavg = vp / math.pi
opts, ans = numeric_options(vavg, [2 * vp / math.pi, vp / math.sqrt(2), vp / 2], "V")
qs.append(Q(nid(), "electronics", "half-wave rectifier",
    "An ideal diode half-wave rectifies a sinusoid of 10 V peak into a resistive load. The average (DC) value of the load voltage is most nearly:",
    opts, ans,
    f"The load sees the positive half cycles only. Averaging a half sine over the full period gives V_avg = V_p/π = 10/3.14 = {fmt(vavg)} V. "
    f"A full-wave rectifier would give twice that, 2V_p/π = {fmt(2*vp/math.pi)} V. The option {fmt(vp/math.sqrt(2))} V is the rms of the unrectified sine, and 5 V is the rms of the half-wave output.",
    "Electronics, power electronics (rectifier average value)", 1))

# ----------------------------------------------------------- discrete devices
beta, ib, vcc, rc = 100, 20e-6, 12, 3_000
ic = beta * ib
vce = vcc - ic * rc
opts, ans = numeric_options(vce, [vcc, vcc - ib * rc, 2.0], "V")
qs.append(Q(nid(), "electronics", "BJT bias point",
    "An npn transistor with β = 100 has a base current of 20 µA. Its collector is fed from a 12 V supply through a 3 kΩ resistor. Assuming the transistor is in the active region, V_CE is most nearly:",
    opts, ans,
    f"I_C = βI_B = 100 × 20 µA = {fmt(ic*1000)} mA. The collector resistor drops I_C R_C = 2 mA × 3 kΩ = {fmt(ic*rc)} V, so V_CE = 12 − 6 = {fmt(vce)} V, comfortably above the 0.2 V saturation level, which confirms the active-region assumption. "
    f"The option {fmt(vcc - ib*rc)} V uses the base current instead of the collector current for the drop across R_C; 12 V would mean no collector current at all.",
    "Electronics, discrete devices (BJT DC analysis)", 1))

qs.append(Q(nid(), "electronics", "BJT operating regions",
    "In a measured npn transistor circuit, the base-emitter junction is forward biased with a substantial base current, and V_CE is 0.15 V. The transistor is operating in the:",
    ["active region", "saturation region", "cutoff region", "breakdown region"], 1,
    "With both junctions forward biased, V_CE collapses to about 0.1 to 0.3 V and the collector current is set by the external circuit, not by βI_B: that is saturation, the ON state of a transistor switch. "
    "In the active region V_CE is well above 0.3 V and I_C = βI_B; in cutoff there is no base current and no collector current.",
    "Electronics, discrete devices (BJT regions of operation)", 1))

K, vth, vgs = 0.5e-3, 1.0, 3.0
idsat = K * (vgs - vth) ** 2
opts, ans = numeric_options(idsat * 1000, [K * (vgs - vth) * 1000, K * vgs**2 * 1000, K * (vgs - vth) ** 2 * 2 * 1000], "mA")
qs.append(Q(nid(), "electronics", "MOSFET saturation current",
    "An n-channel enhancement MOSFET has threshold voltage V_t = 1 V and conduction parameter K = 0.5 mA/V², with I_D = K(V_GS − V_t)² in saturation. With V_GS = 3 V and V_DS = 5 V, the drain current is most nearly:",
    opts, ans,
    f"Check the region first: V_DS = 5 V exceeds V_GS − V_t = 2 V, so the device is in saturation. I_D = K(V_GS − V_t)² = 0.5 mA/V² × (3 − 1)² = {fmt(idsat*1000)} mA. "
    f"The option {fmt(K*(vgs-vth)*1000)} mA forgets to square the overdrive voltage; {fmt(K*vgs**2*1000)} mA forgets to subtract the threshold.",
    "Electronics, discrete devices (MOSFET saturation-region current)", 1))

qs.append(Q(nid(), "electronics", "MOSFET operating regions",
    "An n-channel enhancement MOSFET has V_t = 1 V. It is biased with V_GS = 3 V and V_DS = 1 V. The device is operating in the:",
    ["cutoff region", "triode (ohmic) region", "saturation region", "breakdown region"], 1,
    "The channel exists because V_GS = 3 V is above V_t. It pinches off only when V_DS ≥ V_GS − V_t = 2 V; here V_DS = 1 V is below that, so the device is in the triode (ohmic, linear) region, where it behaves like a voltage-controlled resistor. "
    "Raising V_DS past 2 V would move it into saturation, where I_D becomes nearly independent of V_DS.",
    "Electronics, discrete devices (MOSFET regions of operation)", 1))

ic2 = 2e-3
gm = ic2 / VT
rpi = beta / gm
opts, ans = numeric_options(gm * 1000, [ic2 * 1000, VT / ic2, gm * 1000 / beta], "mS")
qs.append(Q(nid(), "electronics", "small-signal model",
    "A BJT is biased at a collector current of 2 mA at room temperature (V_T = 26 mV). Its small-signal transconductance g_m is most nearly:",
    opts, ans,
    f"g_m = I_C/V_T = 2 mA/26 mV = {fmt(gm*1000)} mS, and with β = 100 the input resistance is r_π = β/g_m = {fmt(rpi)} Ω. "
    f"The transconductance depends only on the bias current, not on the transistor type, which is why the bias point is chosen first. The option {fmt(VT/ic2)} mS is 1/g_m = 13 Ω misread as a conductance.",
    "Electronics, discrete devices (hybrid-π small-signal parameters)", 2))

# -------------------------------------------------------------------- amplifiers
rc2, re = 3_000, 300
av = -rc2 / re
opts, ans = numeric_options(av, [-rc2 / re * 10, -1.0, rc2 / re], "")
qs.append(Q(nid(), "electronics", "common-emitter amplifier",
    "A common-emitter amplifier has a 3 kΩ collector resistor and an un-bypassed 300 Ω emitter resistor. With r_e small compared with the emitter resistor, the voltage gain is most nearly:",
    opts, ans,
    f"With emitter degeneration the gain is A_v ≈ −R_C/(R_E + r_e) ≈ −R_C/R_E = −3,000/300 = {fmt(av)}: set by a resistor ratio and nearly independent of the transistor, at the cost of raw gain. "
    f"The sign is negative because a common-emitter stage inverts. The option {fmt(rc2/re)} forgets the inversion; {fmt(-rc2/re*10)} is roughly what bypassing R_E would give.",
    "Electronics, amplifiers (common-emitter gain with emitter degeneration)", 2))

gbw, acl = 1e6, 20
bw = gbw / acl
opts, ans = numeric_options(bw / 1000, [gbw / 1000, gbw / acl**2 / 1000, gbw / 1000 / 2], "kHz")
qs.append(Q(nid(), "electronics", "gain-bandwidth product",
    "An operational amplifier has a gain-bandwidth product of 1 MHz. Used as a non-inverting amplifier with a closed-loop gain of 20, its small-signal bandwidth is most nearly:",
    opts, ans,
    f"For an op-amp with a single dominant pole, closed-loop gain times bandwidth is constant: BW = GBW/A_CL = 1 MHz/20 = {fmt(bw/1000)} kHz. Halving the gain doubles the bandwidth. "
    f"The option {fmt(gbw/1000)} kHz is the unity-gain bandwidth itself; {fmt(gbw/acl**2/1000)} kHz divides by the gain twice.",
    "Electronics, amplifiers and op-amps (gain-bandwidth product)", 1))

# ----------------------------------------------------------- operational amplifiers
rf, r1, vin = 90_000, 10_000, 0.2
vo = (1 + rf / r1) * vin
opts, ans = numeric_options(vo, [rf / r1 * vin, -(rf / r1) * vin, vin * 100], "V")
qs.append(Q(nid(), "electronics", "non-inverting amplifier",
    "An ideal op-amp is connected as a non-inverting amplifier with R_f = 90 kΩ from the output to the inverting input and R_1 = 10 kΩ from the inverting input to ground. With 0.20 V at the non-inverting input, the output is most nearly:",
    opts, ans,
    f"The non-inverting gain is 1 + R_f/R_1 = 1 + 9 = 10, so V_out = 10 × 0.20 = {fmt(vo)} V, in phase with the input. "
    f"The option {fmt(rf/r1*vin)} V uses the inverting-amplifier magnitude R_f/R_1 = 9; {fmt(-(rf/r1)*vin)} V is the inverting amplifier's output.",
    "Electronics, operational amplifiers (non-inverting configuration)", 1))

v1, ra, v2, rb, rfs = 1.0, 10_000, 2.0, 20_000, 10_000
vsum = -rfs * (v1 / ra + v2 / rb)
opts, ans = numeric_options(vsum, [-(v1 + v2), 2.0, -1.0], "V")
qs.append(Q(nid(), "electronics", "summing amplifier",
    "An inverting summing amplifier has feedback resistor R_f = 10 kΩ. Input v₁ = 1.0 V is applied through 10 kΩ and input v₂ = 2.0 V through 20 kΩ. The output is most nearly:",
    opts, ans,
    f"The inverting input is a virtual ground, so the input currents add: v_out = −R_f(v₁/R₁ + v₂/R₂) = −10 kΩ × (1.0/10 kΩ + 2.0/20 kΩ) = −10 kΩ × (0.1 mA + 0.1 mA) = {fmt(vsum)} V. "
    f"Each input is weighted by R_f/R_i: unity for v₁ and one half for v₂. The option {fmt(-(v1+v2))} V adds the voltages without the weights; {fmt(-vsum)} V forgets the inversion.",
    "Electronics, operational amplifiers (summing amplifier)", 2))

ri, ci, vstep, t = 10_000, 0.1e-6, 1.0, 2e-3
vint = -(1 / (ri * ci)) * vstep * t
opts, ans = numeric_options(vint, [-vstep * t / (ri * ci) / 2, -0.2, vstep * t / (ri * ci)], "V")
qs.append(Q(nid(), "electronics", "op-amp integrator",
    "An inverting op-amp integrator has R = 10 kΩ and C = 0.1 µF, with the capacitor initially uncharged. A 1.0 V step is applied at t = 0. The output at t = 2 ms is most nearly:",
    opts, ans,
    f"v_out = −(1/RC) ∫ v_in dt. RC = 10 kΩ × 0.1 µF = {fmt(ri*ci*1000)} ms, so the output ramps at −1.0 V/1 ms = −1,000 V/s and reaches −1,000 × 0.002 = {fmt(vint)} V at t = 2 ms. "
    f"The ramp continues until the op-amp's output saturates near its supply rail. The option {fmt(-vstep*t/(ri*ci)/2)} V halves the slope; {fmt(vstep*t/(ri*ci))} V forgets the inversion; −0.2 V treats the 2 ms as if RC were 10 ms.",
    "Electronics, operational amplifiers (integrator)", 2))

sr, vpk = 1e6, 10
fmax = sr / (2 * math.pi * vpk)
opts, ans = numeric_options(fmax / 1000, [sr / vpk / 1000, sr / (2 * math.pi * 2 * vpk) / 1000, sr / (2 * math.pi) / 1000], "kHz")
qs.append(Q(nid(), "electronics", "slew rate",
    "An op-amp has a slew rate of 1 V/µs. The highest frequency at which it can produce an undistorted 10 V peak sine wave is most nearly:",
    opts, ans,
    f"The steepest slope of V_p sin(ωt) is ωV_p, at the zero crossings. Setting ωV_p = SR gives f_max = SR/(2πV_p) = (10⁶ V/s)/(2π × 10 V) = {fmt(fmax/1000)} kHz; above it the output turns into a triangle wave. "
    f"The option {fmt(sr/vpk/1000)} kHz leaves out the 2π; {fmt(sr/(2*math.pi*2*vpk)/1000)} kHz uses the 20 V peak-to-peak value where the peak belongs.",
    "Electronics, operational amplifiers (slew-rate limiting)", 2))

ad, acm = 1000, 0.01
cmrr = 20 * math.log10(ad / acm)
opts, ans = numeric_options(cmrr, [20 * math.log10(ad), 10 * math.log10(ad / acm), 80.0], "dB")
qs.append(Q(nid(), "electronics", "common-mode rejection ratio",
    "A differential amplifier has a differential gain of 1,000 and a common-mode gain of 0.01. Its common-mode rejection ratio is most nearly:",
    opts, ans,
    f"CMRR = A_d/A_cm = 1,000/0.01 = 10⁵, or in decibels 20 log₁₀(10⁵) = {fmt(cmrr)} dB. A high CMRR means that a signal common to both inputs, such as mains hum picked up by both leads, is largely rejected. "
    f"The option {fmt(20*math.log10(ad))} dB is the differential gain alone; {fmt(10*math.log10(ad/acm))} dB uses the power form 10 log on a voltage ratio.",
    "Electronics, operational amplifiers (CMRR)", 1))

# --------------------------------------------------------------- instrumentation
vex, r1b, r2b, r3b, r4b = 10, 1_000, 1_000, 1_000, 1_010
vout = vex * (r4b / (r3b + r4b) - r2b / (r1b + r2b))
opts, ans = numeric_options(vout * 1000, [100.0, 50.0, 10.0], "mV")
qs.append(Q(nid(), "electronics", "Wheatstone bridge",
    "A Wheatstone bridge is excited by 10 V. Three arms are 1,000 Ω and the fourth, a strain gauge, is 1,010 Ω. The open-circuit output voltage between the two mid-points is most nearly:",
    opts, ans,
    f"Each half of the bridge is a voltage divider. The reference side gives 10 × 1,000/2,000 = 5.000 V; the gauge side gives 10 × 1,010/2,010 = {fmt(vex*r4b/(r3b+r4b), sig=4)} V. The difference is {fmt(vout*1000)} mV. "
    f"For small changes the output is about V ΔR/(4R) = 10 × 10/4,000 = 25 mV, the usual linear approximation. The option 100 mV forgets the factor of 4; 50 mV uses 2 instead of 4.",
    "Electronics, instrumentation (Wheatstone bridge)", 2))

bits, vref, code = 8, 5.0, 0x80
vdac = code / 2**bits * vref
opts, ans = numeric_options(vdac, [vref, vref / 2**bits, 1.25], "V")
qs.append(Q(nid(), "electronics", "digital-to-analog conversion",
    "An 8-bit digital-to-analog converter has a 5.00 V reference and output V_out = (code/256) × V_ref. For the input code 0x80 the output is most nearly:",
    opts, ans,
    f"0x80 = 128, the most significant bit alone, so V_out = 128/256 × 5.00 = {fmt(vdac)} V: the MSB is worth half of full scale, and each lower bit half of the one above. One LSB is 5.00/256 = {fmt(vref/2**bits*1000)} mV. "
    f"The option {fmt(vref/2**bits)} V is one LSB; 5 V would need the code 0xFF, and even that gives 255/256 of the reference.",
    "Electronics, instrumentation (DAC output and resolution)", 1))

# ---------------------------------------------------------------- power electronics
vin_b, d = 24.0, 0.4
vbuck = vin_b * d
opts, ans = numeric_options(vbuck, [vin_b * (1 - d), vin_b / (1 - d), vin_b / d], "V")
qs.append(Q(nid(), "electronics", "buck converter",
    "A buck (step-down) converter operating in continuous conduction has a 24 V input and a switching duty cycle of 0.40. Its output voltage is most nearly:",
    opts, ans,
    f"In continuous conduction the buck converter's output is V_out = D V_in = 0.40 × 24 = {fmt(vbuck)} V, because the inductor's average voltage over a cycle must be zero: D(V_in − V_out) = (1 − D)V_out. "
    f"The option {fmt(vin_b/(1-d))} V is the boost converter's relation V_in/(1 − D); {fmt(vin_b*(1-d))} V uses the off-time fraction.",
    "Electronics, power electronics (buck converter)", 1))

vin_c, d2 = 12.0, 0.6
vboost = vin_c / (1 - d2)
opts, ans = numeric_options(vboost, [vin_c * d2, vin_c / d2, vin_c * (1 + d2)], "V")
qs.append(Q(nid(), "electronics", "boost converter",
    "A boost (step-up) converter operating in continuous conduction has a 12 V input and a duty cycle of 0.60. Its output voltage is most nearly:",
    opts, ans,
    f"For the boost converter V_out = V_in/(1 − D) = 12/(1 − 0.60) = {fmt(vboost)} V. During the on-time the inductor stores energy from the source; during the off-time it releases it in series with the source into the output, which is why the output exceeds the input. "
    f"The option {fmt(vin_c*d2)} V is the buck relation; {fmt(vin_c/d2)} V divides by D instead of 1 − D.",
    "Electronics, power electronics (boost converter)", 1))

iload, fline, cf = 0.100, 60, 1000e-6
vr = iload / (2 * fline * cf)
opts, ans = numeric_options(vr, [iload / (fline * cf), iload / (4 * fline * cf), iload / (2 * math.pi * fline * cf)], "V")
qs.append(Q(nid(), "electronics", "rectifier ripple",
    "A full-wave rectifier fed from a 60 Hz supply charges a 1,000 µF filter capacitor that supplies a 100 mA load. The peak-to-peak ripple voltage is most nearly:",
    opts, ans,
    f"Between charging peaks the capacitor supplies the load for about one ripple period, which for full-wave rectification is 1/(2f) = 8.33 ms. The voltage droops by ΔV = IΔt/C = I/(2fC) = 0.100/(2 × 60 × 10⁻³) = {fmt(vr)} V. "
    f"The option {fmt(iload/(fline*cf))} V is the half-wave result, where the capacitor must last a full period; {fmt(iload/(2*math.pi*fline*cf))} V puts a 2π where none belongs.",
    "Electronics, power electronics (capacitor-filter ripple)", 2))

assert len(qs) == 20, len(qs)
write_batch(qs)
