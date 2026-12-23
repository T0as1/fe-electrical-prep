"""Control Systems (controls-002 to controls-018, 17 questions) and
Communications (comms-002 to comms-015, 14 questions).

Control Systems sub-topics: block diagrams, Bode plots and margins, stability
(Routh-Hurwitz, root locus), frequency response, controller performance
(system type, steady-state error, PID actions).
Communications sub-topics: modulation (AM, FM), digital communications
(symbol and bit rates, Nyquist and Shannon capacity, PCM), multiplexing
(TDM, FDM), wireless (path loss, link budget, antenna gain).

Run from the repo root:  python3 tools/bank/controls_comms_batch1.py
"""
import cmath
import math

from common import Q, fmt, numeric_options, write_batch

qs: list[Q] = []
counters = {"controls": 1, "comms": 1}


def nid(area: str) -> str:
    counters[area] += 1
    return f"{area}-{counters[area]:03d}"


# ============================================================== Control Systems
qs.append(Q(nid("controls"), "controls", "closed-loop transfer function",
    "A plant G(s) = 10/(s + 2) is placed in a unity negative-feedback loop. The closed-loop pole is at s equal to:",
    ["−2", "−8", "−10", "−12"], 3,
    "For unity feedback, T(s) = G/(1 + G) = 10/(s + 2 + 10) = 10/(s + 12), so the closed-loop pole is at s = −12. "
    "Feedback moved the pole from −2 to −12, making the response six times faster, while the DC gain fell from 5 to 10/12 = 0.833. The option −2 is the open-loop pole.",
    "Control Systems, block diagrams (closed-loop transfer function)", 1))

G, H = 5.0, 0.2
T = G / (1 + G * H)
opts, ans = numeric_options(T, [G, G * H, G / (1 + G)], "")
qs.append(Q(nid("controls"), "controls", "feedback gain",
    "A forward block with gain 5 has negative feedback through a block with gain 0.2. The overall gain from input to output is most nearly:",
    opts, ans,
    f"With negative feedback, T = G/(1 + GH) = 5/(1 + 5 × 0.2) = 5/2 = {fmt(T)}. "
    f"The option 5 ignores the feedback altogether; {fmt(G/(1+G))} assumes unity feedback; {fmt(G*H)} is the loop gain GH, not the closed-loop gain.",
    "Control Systems, block diagrams (negative feedback)", 1))

g1, g2 = 2.0, 4.0
Tc = g1 * g2 / (1 + g1 * g2)
opts, ans = numeric_options(Tc, [g1 * g2, (g1 + g2) / (1 + g1 + g2), 1.0], "")
qs.append(Q(nid("controls"), "controls", "block diagram reduction",
    "Two blocks with gains 2 and 4 are connected in cascade inside a unity negative-feedback loop. The closed-loop gain is most nearly:",
    opts, ans,
    f"Cascaded blocks multiply: G = 2 × 4 = 8. With unity negative feedback, T = G/(1 + G) = 8/9 = {fmt(Tc)}. As the forward gain grows, the closed-loop gain approaches 1, the reciprocal of the feedback gain. "
    f"The option {fmt((g1+g2)/(1+g1+g2))} adds the cascaded gains instead of multiplying; 8 is the open-loop gain.",
    "Control Systems, block diagrams (cascade and feedback reduction)", 1))

Kp = 4.0
ess = 1 / (1 + Kp)
opts, ans = numeric_options(ess, [1 / Kp, 0.0, Kp / (1 + Kp)], "")
qs.append(Q(nid("controls"), "controls", "steady-state error",
    "A unity-feedback system has the open-loop transfer function G(s) = 8/[(s + 1)(s + 2)]. Its steady-state error to a unit step input is most nearly:",
    opts, ans,
    f"There is no integrator in the loop, so the system is type 0. Its position error constant is K_p = lim s→0 G(s) = 8/(1 × 2) = 4, and the step error is e_ss = 1/(1 + K_p) = 1/5 = {fmt(ess)}. "
    f"Only an integrator in the loop (type 1 or higher) drives the step error to zero. The option {fmt(1/Kp)} is 1/K_p, the error formula for the wrong input type; {fmt(Kp/(1+Kp))} is the steady-state output, not the error.",
    "Control Systems, controller performance (steady-state error, type 0)", 2))

Kv = 10.0
ramp = 1 / Kv
opts, ans = numeric_options(ramp, [0.0, 1 / (1 + Kv), 1.0], "")
qs.append(Q(nid("controls"), "controls", "system type and ramp error",
    "A unity-feedback system has G(s) = 10/[s(s + 1)]. Its steady-state error to a unit ramp input is most nearly:",
    opts, ans,
    f"The open loop has one integrator, so the system is type 1: zero error to a step, finite error to a ramp. The velocity error constant is K_v = lim s→0 sG(s) = 10, and e_ss = 1/K_v = {fmt(ramp)}. "
    f"A parabolic input would give infinite error. The option {fmt(1/(1+Kv))} uses the step formula 1/(1 + K); 0 would need a type 2 system.",
    "Control Systems, controller performance (system type, velocity error constant)", 2))

# Routh: s^3 + 3s^2 + 2s + K  -> s^1 row: (3*2 - K)/3 > 0 -> K < 6
Kmax = 3 * 2
opts, ans = numeric_options(float(Kmax), [2.0, 3.0, 12.0], "")
qs.append(Q(nid("controls"), "controls", "Routh-Hurwitz criterion",
    "A closed-loop system has the characteristic equation s³ + 3s² + 2s + K = 0. The largest value of K for which the system is stable is most nearly:",
    opts, ans,
    f"Routh array: row s³: 1, 2; row s²: 3, K; row s¹: (3 × 2 − K)/3; row s⁰: K. Stability needs every first-column entry positive: K > 0 and 6 − K > 0, so 0 < K < {fmt(Kmax)}. "
    f"At K = 6 the s¹ row vanishes and the poles sit on the imaginary axis at ±j√2, sustained oscillation. The option 12 doubles the limit; 3 and 2 are coefficients, not the bound.",
    "Control Systems, stability (Routh-Hurwitz criterion)", 2))

qs.append(Q(nid("controls"), "controls", "Routh-Hurwitz criterion",
    "The characteristic polynomial of a system is s³ + s² + 2s + 8. The number of poles in the right half-plane is:",
    ["0", "1", "2", "3"], 2,
    "Routh array: row s³: 1, 2; row s²: 1, 8; row s¹: (1 × 2 − 1 × 8)/1 = −6; row s⁰: 8. The first column runs 1, 1, −6, 8: two sign changes (1 to −6, −6 to 8), so two poles lie in the right half-plane and the system is unstable. "
    "A necessary check first: all coefficients are positive, which is not sufficient on its own, as this example shows.",
    "Control Systems, stability (counting right-half-plane poles)", 2))

gm_lin = 1 / 0.25
gm_db = 20 * math.log10(gm_lin)
opts, ans = numeric_options(gm_db, [20 * math.log10(0.25), 6.0, 20 * math.log10(4) * 2], "dB")
qs.append(Q(nid("controls"), "controls", "gain margin",
    "At the frequency where the open-loop phase of a system reaches −180°, the open-loop gain magnitude is 0.25. The gain margin is most nearly:",
    opts, ans,
    f"The gain margin is how much the loop gain can grow before |GH| = 1 at the phase crossover: GM = 1/0.25 = 4, or 20 log₁₀ 4 = {fmt(gm_db)} dB. A positive gain margin in dB means the closed loop is stable with that much room. "
    f"The option {fmt(20*math.log10(0.25))} dB is the gain itself in dB, with the sign the wrong way round; 6 dB would be a gain of 0.5.",
    "Control Systems, Bode plots (gain margin)", 1))

qs.append(Q(nid("controls"), "controls", "phase margin",
    "At the gain-crossover frequency, where the open-loop magnitude is 0 dB, the open-loop phase of a system is −135°. The phase margin is:",
    ["−45°", "45°", "135°", "225°"], 1,
    "Phase margin is the extra phase lag that would bring the loop to −180° at the gain crossover: PM = 180° − 135° = 45°, a common design target that corresponds to a damping ratio of roughly 0.45 for a second-order loop. "
    "A negative phase margin would mean the phase has already passed −180° with gain above unity, an unstable closed loop.",
    "Control Systems, Bode plots (phase margin)", 1))

poles = [0, -2, -4]
sigma = sum(poles) / 3
opts, ans = numeric_options(sigma, [-6.0, -3.0, -1.0], "")
qs.append(Q(nid("controls"), "controls", "root locus asymptotes",
    "The open-loop transfer function KG(s) = K/[s(s + 2)(s + 4)] has no finite zeros. As K increases, the three root-locus branches approach asymptotes that intersect the real axis at σ equal to most nearly:",
    opts, ans,
    f"With n = 3 poles and m = 0 zeros there are n − m = 3 asymptotes at angles ±60° and 180°. They meet at the centroid σ = (Σ poles − Σ zeros)/(n − m) = (0 − 2 − 4)/3 = {fmt(sigma)}. "
    f"Two branches head into the right half-plane along the ±60° asymptotes, which is why this system goes unstable at high gain. The option −6 is the sum of the poles without dividing by 3; −3 is the midpoint of the outer poles.",
    "Control Systems, stability (root locus asymptotes and centroid)", 2))

qs.append(Q(nid("controls"), "controls", "root locus breakaway",
    "For the open-loop transfer function K/[s(s + 2)] with unity feedback, the two root-locus branches leave the real axis at s equal to:",
    ["0", "−1", "−2", "they never leave the real axis"], 1,
    "The closed-loop poles are the roots of s² + 2s + K = 0, that is s = −1 ± √(1 − K). For K < 1 they are real and move toward each other from 0 and −2; at K = 1 they meet at s = −1, the breakaway point, and for K > 1 they move vertically as a complex pair with real part −1. "
    "The same point comes from dK/ds = 0 with K = −s(s + 2): −2s − 2 = 0 gives s = −1.",
    "Control Systems, stability (root locus breakaway point)", 2))

qs.append(Q(nid("controls"), "controls", "PID control actions",
    "In a PID controller, the integral term primarily:",
    ["eliminates steady-state error to a step input, at some cost to stability margins", "adds damping and reduces overshoot", "increases the bandwidth without affecting stability", "removes measurement noise from the error signal"], 0,
    "Integral action keeps accumulating the error until it is zero, which drives the steady-state step error to zero; its −90° of phase lag, however, reduces the phase margin, so too much integral gain makes the loop oscillatory. "
    "Damping and overshoot reduction come from the derivative term, which anticipates the error's trend; derivative action amplifies noise rather than removing it.",
    "Control Systems, controller performance (PID actions)", 1))

Kc = 9.0
tau_cl = 1 / (1 + Kc)
opts, ans = numeric_options(tau_cl, [1.0, 1 / Kc, 0.9], "s")
qs.append(Q(nid("controls"), "controls", "proportional control",
    "A first-order plant G(s) = 1/(s + 1) is controlled by a proportional controller with gain 9 in a unity negative-feedback loop. The closed-loop time constant is most nearly:",
    opts, ans,
    f"T(s) = 9/(s + 1 + 9) = 9/(s + 10), so the closed-loop pole is at −10 and the time constant is 1/10 = {fmt(tau_cl)} s, ten times faster than the plant's 1 s. The steady-state output to a unit step is 9/10 = 0.9: proportional control alone leaves a 10% error. "
    f"The option 1 s is the open-loop time constant; 0.9 is the DC gain mistaken for a time.",
    "Control Systems, controller performance (proportional control of a first-order plant)", 2))

Td, w = 0.1, 10.0
phase = -math.degrees(w * Td)
opts, ans = numeric_options(phase, [-180.0, -90.0, -5.73], "°")
qs.append(Q(nid("controls"), "controls", "time delay in the loop",
    "A loop contains a pure time delay of 0.1 s, with transfer function e^(−0.1s). At ω = 10 rad/s the delay contributes a phase of most nearly:",
    opts, ans,
    f"A pure delay has unit magnitude at every frequency and a phase of −ωT radians: −10 × 0.1 = −1 rad = {fmt(phase)}°. The phase lag grows without bound as frequency rises, which is why delays erode phase margin and limit the achievable bandwidth. "
    f"The option {fmt(-5.73)}° forgets to multiply by ω; −90° is a single pole's limiting phase.",
    "Control Systems, frequency response (phase of a time delay)", 2))

Gj = 2 / complex(2, 2)
mag, ang = abs(Gj), math.degrees(cmath.phase(Gj))
qs.append(Q(nid("controls"), "controls", "sinusoidal steady state",
    "A stable system G(s) = 2/(s + 2) is driven by the input sin(2t). Its steady-state output is most nearly:",
    [f"{fmt(mag)} sin(2t − 45°)", "sin(2t − 45°)", f"{fmt(mag)} sin(2t + 45°)", "2 sin(2t − 90°)"], 0,
    f"In sinusoidal steady state the output is |G(jω)| sin(ωt + ∠G(jω)). At ω = 2: G(j2) = 2/(j2 + 2), magnitude 2/√8 = {fmt(mag)} and angle −atan(2/2) = {fmt(ang)}°, so y(t) = {fmt(mag)} sin(2t − 45°). "
    f"The transient part decays with time constant 0.5 s and is gone in steady state. The option with +45° has the sign of the phase wrong; a first-order lag always delays.",
    "Control Systems, frequency response (steady-state sinusoidal response)", 2))

K2 = 25.0
wn = math.sqrt(K2)
zeta = 2 / (2 * wn)
opts, ans = numeric_options(zeta, [0.4, 1.0, 0.1], "")
qs.append(Q(nid("controls"), "controls", "second-order closed loop",
    "A unity-feedback system has the open-loop transfer function G(s) = 25/[s(s + 2)]. The damping ratio of the closed-loop system is most nearly:",
    opts, ans,
    f"The closed-loop transfer function is 25/(s² + 2s + 25). Matching s² + 2ζω_n s + ω_n²: ω_n = √25 = 5 rad/s and 2ζω_n = 2, so ζ = 2/(2 × 5) = {fmt(zeta)}: lightly damped, with about 53% overshoot. "
    f"Raising the gain raises ω_n but lowers ζ, the usual trade-off of proportional control. The option 0.4 forgets the factor 2 in 2ζω_n.",
    "Control Systems, controller performance (closed-loop damping ratio)", 2))

A, beta_f = 1e4, 0.01
sens = 1 / (1 + A * beta_f) * 10
opts, ans = numeric_options(sens, [10.0, 1.0, 0.01], "%")
qs.append(Q(nid("controls"), "controls", "sensitivity of feedback systems",
    "A negative-feedback amplifier has forward gain A = 10,000 and feedback factor β = 0.01. If A drops by 10% because of temperature, the closed-loop gain changes by most nearly:",
    opts, ans,
    f"The closed-loop gain is A/(1 + Aβ) = 10,000/101 = 99.0, close to 1/β. Its sensitivity to A is 1/(1 + Aβ) = 1/101, so a 10% change in A produces only 10%/101 = {fmt(sens)}% in the closed-loop gain. "
    f"This desensitizing is the main reason to use feedback: the gain is set by the passive β network, not by the active device. The option 10% would be the open-loop case.",
    "Control Systems, feedback (sensitivity and loop gain)", 2))

# ================================================================ Communications
opts, ans = numeric_options(10.0, [5.0, 2.5, 20.0], "kHz")
qs.append(Q(nid("comms"), "comms", "AM bandwidth",
    "A carrier is amplitude modulated by an audio signal containing frequencies up to 5 kHz. The bandwidth of the transmitted AM signal is most nearly:",
    opts, ans,
    "Conventional AM produces an upper and a lower sideband, each as wide as the message, so the transmitted bandwidth is 2 f_m = 2 × 5 = 10 kHz. "
    "Single-sideband transmission would need only 5 kHz, which is why SSB is used where spectrum is scarce. 20 kHz would be the bandwidth for a 10 kHz message.",
    "Communications, modulation (AM bandwidth)", 1))

Pc, m = 100.0, 0.8
Pt = Pc * (1 + m**2 / 2)
opts, ans = numeric_options(Pt, [Pc * (1 + m), Pc * (1 + m**2), Pc * m**2 / 2], "W")
qs.append(Q(nid("comms"), "comms", "AM power",
    "An AM transmitter has a carrier power of 100 W and is modulated by a single tone with a modulation index of 0.8. The total transmitted power is most nearly:",
    opts, ans,
    f"For tone modulation, P_total = P_c(1 + m²/2) = 100 × (1 + 0.64/2) = {fmt(Pt)} W: the carrier is unchanged and the two sidebands together carry P_c m²/2 = {fmt(Pc*m**2/2)} W, only {fmt(Pc*m**2/2/Pt*100)}% of the total, which is why AM is power-inefficient. "
    f"The option {fmt(Pc*(1+m))} W uses m instead of m²/2; {fmt(Pc*(1+m**2))} W forgets the factor 2.",
    "Communications, modulation (AM power and sideband power)", 2))

df, fm = 75.0, 15.0
bw = 2 * (df + fm)
opts, ans = numeric_options(bw, [2 * df, 2 * fm, df + fm], "kHz")
qs.append(Q(nid("comms"), "comms", "Carson's rule",
    "An FM broadcast signal has a peak frequency deviation of 75 kHz and a maximum modulating frequency of 15 kHz. By Carson's rule its bandwidth is most nearly:",
    opts, ans,
    f"Carson's rule: B ≈ 2(Δf + f_m) = 2(75 + 15) = {fmt(bw)} kHz, which captures about 98% of the signal power; the FM broadcast channel spacing of 200 kHz leaves a guard band around it. "
    f"The option {fmt(2*df)} kHz counts only the deviation; {fmt(2*fm)} kHz is the AM bandwidth for the same message.",
    "Communications, modulation (FM bandwidth, Carson's rule)", 1))

beta_fm = 50 / 10
opts, ans = numeric_options(beta_fm, [0.2, 10.0, 2.5], "")
qs.append(Q(nid("comms"), "comms", "FM modulation index",
    "An FM signal has a peak frequency deviation of 50 kHz when modulated by a 10 kHz tone. Its modulation index is most nearly:",
    opts, ans,
    f"β = Δf/f_m = 50/10 = {fmt(beta_fm)}. The index is also the peak phase deviation in radians, and for β > 1 the signal is wideband FM with many significant sidebands at multiples of f_m. "
    f"The option 0.2 is the reciprocal; 10 is twice the index.",
    "Communications, modulation (FM modulation index)", 1))

sym = 2400
bits = int(math.log2(16))
opts, ans = numeric_options(sym * bits, [sym, sym * 16, sym * 2], "bit/s", sig=4)
qs.append(Q(nid("comms"), "comms", "symbol rate and bit rate",
    "A modem uses 16-QAM at a symbol rate of 2,400 symbols per second (2,400 baud). Its bit rate is most nearly:",
    opts, ans,
    f"16-QAM has 16 constellation points, so each symbol carries log₂ 16 = {bits} bits: 2,400 × 4 = {fmt(sym*bits, sig=4)} bit/s. "
    f"The option 2,400 confuses baud with bits per second; {fmt(sym*16, sig=4)} multiplies by the number of points instead of its logarithm.",
    "Communications, digital communications (M-ary modulation, baud versus bit rate)", 1))

B, M = 4000, 8
cnyq = 2 * B * math.log2(M)
opts, ans = numeric_options(cnyq / 1000, [B * math.log2(M) / 1000, 2 * B / 1000, 2 * B * M / 1000], "kbit/s")
qs.append(Q(nid("comms"), "comms", "Nyquist capacity",
    "A noiseless channel has a bandwidth of 4 kHz and uses 8 signal levels. The maximum data rate is most nearly:",
    opts, ans,
    f"Nyquist's formula for a noiseless channel: C = 2B log₂ M = 2 × 4,000 × log₂ 8 = 8,000 × 3 = {fmt(cnyq/1000)} kbit/s. The symbol rate cannot exceed 2B, and each symbol carries log₂ M bits. "
    f"The option {fmt(2*B/1000)} kbit/s is binary signaling; {fmt(2*B*M/1000)} kbit/s uses M in place of log₂ M.",
    "Communications, digital communications (Nyquist bit rate)", 1))

snr_db = 30
snr = 10 ** (snr_db / 10)
cs = 3000 * math.log2(1 + snr)
opts, ans = numeric_options(cs / 1000, [3000 * math.log2(snr_db) / 1000, 3000 * 30 / 1000, 6.0], "kbit/s")
qs.append(Q(nid("comms"), "comms", "Shannon capacity",
    "A telephone channel has a bandwidth of 3 kHz and a signal-to-noise ratio of 30 dB. Its Shannon capacity is most nearly:",
    opts, ans,
    f"Convert the SNR to a ratio first: 30 dB = 10³ = 1,000. Then C = B log₂(1 + S/N) = 3,000 × log₂(1,001) = 3,000 × 9.97 = {fmt(cs/1000)} kbit/s. "
    f"The option {fmt(3000*math.log2(snr_db)/1000)} kbit/s plugs the decibel value in directly; {fmt(3000*30/1000)} kbit/s multiplies bandwidth by the dB figure.",
    "Communications, digital communications (Shannon-Hartley capacity)", 2))

opts, ans = numeric_options(64.0, [8.0, 16.0, 128.0], "kbit/s")
qs.append(Q(nid("comms"), "comms", "pulse-code modulation",
    "A voice signal is sampled at 8 kHz and each sample is quantized to 8 bits. The PCM bit rate is most nearly:",
    opts, ans,
    "Bit rate = sampling rate × bits per sample = 8,000 × 8 = 64 kbit/s, the standard rate of one digital telephone channel (DS0). "
    "The option 8 kbit/s is the sample rate alone; 128 kbit/s would be 16-bit samples.",
    "Communications, digital communications (PCM bit rate)", 1))

nb = 12
sqnr = 6.02 * nb + 1.76
opts, ans = numeric_options(sqnr, [6.02 * nb, 20 * math.log10(2**nb) + 10, 12 * 10.0], "dB")
qs.append(Q(nid("comms"), "comms", "quantization noise",
    "A full-scale sinusoid is quantized by a uniform 12-bit quantizer. The signal-to-quantization-noise ratio is most nearly:",
    opts, ans,
    f"For a full-scale sine wave and a uniform quantizer, SQNR ≈ 6.02n + 1.76 dB = 6.02 × 12 + 1.76 = {fmt(sqnr)} dB. Each extra bit halves the step size and adds about 6 dB. "
    f"The option {fmt(6.02*nb)} dB drops the 1.76 dB sine-wave term; 120 dB uses 10 dB per bit.",
    "Communications, digital communications (quantization SNR)", 2))

t1 = 24 * 64 + 8
opts, ans = numeric_options(t1 / 1000, [24 * 64 / 1000, 24 * 8 / 1000, 24 * 64 * 2 / 1000], "Mbit/s", sig=4)
qs.append(Q(nid("comms"), "comms", "time-division multiplexing",
    "A TDM system interleaves 24 voice channels of 64 kbit/s each and adds one framing bit per frame at the 8 kHz frame rate. The aggregate bit rate is most nearly:",
    opts, ans,
    f"Payload: 24 × 64 = {fmt(24*64, sig=4)} kbit/s. Framing: one bit per frame × 8,000 frames/s = 8 kbit/s. Total: {fmt(t1, sig=4)} kbit/s = {fmt(t1/1000, sig=4)} Mbit/s, the T1 rate. "
    f"The option {fmt(24*64/1000, sig=4)} Mbit/s leaves out the framing bit; {fmt(24*8/1000, sig=4)} Mbit/s multiplies channels by bits per sample instead of bit rate.",
    "Communications, multiplexing (TDM frame rate and aggregate bit rate)", 2))

fdm = 10 * 4 + 9 * 1
opts, ans = numeric_options(float(fdm), [40.0, 50.0, 41.0], "kHz")
qs.append(Q(nid("comms"), "comms", "frequency-division multiplexing",
    "Ten channels, each 4 kHz wide, are frequency-division multiplexed with 1 kHz guard bands between adjacent channels. The minimum total bandwidth is most nearly:",
    opts, ans,
    f"Ten channels occupy 10 × 4 = 40 kHz, and between ten channels there are nine gaps of 1 kHz: 40 + 9 = {fmt(float(fdm))} kHz. Guard bands keep the channels' filters from overlapping. "
    f"The option 50 kHz counts ten guard bands; 40 kHz counts none.",
    "Communications, multiplexing (FDM with guard bands)", 1))

d, f = 100.0, 2.4e9
fspl = 20 * math.log10(d) + 20 * math.log10(f) + 20 * math.log10(4 * math.pi / 3e8)
opts, ans = numeric_options(fspl, [fspl - 20, fspl - 6, fspl + 20], "dB")
qs.append(Q(nid("comms"), "comms", "free-space path loss",
    "The free-space path loss between two antennas 100 m apart at 2.4 GHz is most nearly:",
    opts, ans,
    f"FSPL = (4πd/λ)², or in decibels 20 log₁₀(d) + 20 log₁₀(f) + 20 log₁₀(4π/c) = 20 log(100) + 20 log(2.4 × 10⁹) − 147.6 = 40 + 187.6 − 147.6 = {fmt(fspl)} dB. "
    f"The loss grows 6 dB for every doubling of distance or of frequency. The option {fmt(fspl-20)} dB belongs to 10 m; {fmt(fspl+20)} dB to 1 km.",
    "Communications, wireless (free-space path loss)", 2))

pt, gt, gr, pl = 20.0, 6.0, 2.0, 100.0
pr = pt + gt + gr - pl
opts, ans = numeric_options(pr, [pt - pl, pt + gt - pl, pt - gt - gr - pl], "dBm")
qs.append(Q(nid("comms"), "comms", "link budget",
    "A transmitter delivers 20 dBm to an antenna with 6 dBi gain. The receiving antenna has 2 dBi gain and the path loss is 100 dB. The received power is most nearly:",
    opts, ans,
    f"In decibels the link budget adds: P_r = P_t + G_t + G_r − L = 20 + 6 + 2 − 100 = {fmt(pr)} dBm, which is about 63 pW. "
    f"Antenna gains add to the budget; losses subtract. The option {fmt(pt-pl)} dBm ignores both antennas; {fmt(pt-gt-gr-pl)} dBm subtracts the gains.",
    "Communications, wireless (link budget)", 1))

g_db = 16.0
g_lin = 10 ** (g_db / 10)
opts, ans = numeric_options(g_lin, [16.0, 6.31, 1.6], "")
qs.append(Q(nid("comms"), "comms", "antenna gain",
    "A directional antenna has a gain of 16 dBi. Relative to an isotropic radiator, it concentrates power in its main beam by a factor of most nearly:",
    opts, ans,
    f"Gain in dBi is a power ratio in decibels: G = 10^(16/10) = {fmt(g_lin)}, so the antenna delivers about 40 times the power density of an isotropic radiator in its preferred direction. "
    f"The option 6.31 uses 20 log (a voltage ratio) instead of 10 log; 16 reads the dB value as the ratio itself.",
    "Communications, wireless (antenna gain in dBi)", 1))

assert len(qs) == 31, len(qs)
write_batch(qs)
