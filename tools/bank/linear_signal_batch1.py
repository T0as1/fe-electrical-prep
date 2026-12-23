"""Linear Systems (linear-002 to linear-015) and Signal Processing (signal-002 to
signal-015), 14 questions each.

Linear Systems sub-topics: frequency and transient response, resonance,
Laplace transforms, transfer functions. Signal Processing: sampling,
analog filters, digital filters, Z-transforms, continuous and discrete
convolution.

Run from the repo root:  python3 tools/bank/linear_signal_batch1.py
"""
import cmath
import math

from common import Q, fmt, numeric_options, write_batch

qs: list[Q] = []
counters = {"linear": 1, "signal": 1}


def nid(area: str) -> str:
    counters[area] += 1
    return f"{area}-{counters[area]:03d}"


# ================================================================ Linear Systems
R, C, V = 1_000, 100e-6, 10
tau = R * C
v = V * (1 - math.exp(-0.1 / tau))
opts, ans = numeric_options(v, [V * math.exp(-1), V * 0.5, V * (1 - math.exp(-2))], "V")
qs.append(Q(nid("linear"), "linear", "RC step response",
    "A 10 V step is applied at t = 0 to a series circuit of R = 1 kΩ and C = 100 µF, with the capacitor initially uncharged. The capacitor voltage at t = 0.1 s is most nearly:",
    opts, ans,
    f"τ = RC = 1,000 × 100 × 10⁻⁶ = {fmt(tau)} s, so t = 0.1 s is one time constant. v_C(t) = V(1 − e^(−t/τ)) = 10(1 − e⁻¹) = {fmt(v)} V, the familiar 63.2% of the final value after one τ. "
    f"The option {fmt(V*math.exp(-1))} V is the voltage still across the resistor (the capacitor's 36.8% deficit); 5 V is a common guess for the halfway point, which is reached at t = 0.693τ.",
    "Linear Systems, transient response (first-order RC)", 1))

L, R2 = 50e-3, 25
tau2 = L / R2
opts, ans = numeric_options(5 * tau2 * 1000, [tau2 * 1000, 3 * tau2 * 1000, 10 * tau2 * 1000], "ms")
qs.append(Q(nid("linear"), "linear", "RL time constant",
    "A 50 mH inductor in series with 25 Ω is switched onto a DC source. The time for the current to reach its final value for practical purposes (within 1%) is most nearly:",
    opts, ans,
    f"The RL time constant is τ = L/R = 0.050/25 = {fmt(tau2*1000)} ms, and the current follows i(t) = I_final(1 − e^(−t/τ)), which is within 1% of final after about 5τ = {fmt(5*tau2*1000)} ms (e⁻⁵ = 0.0067). "
    f"The option {fmt(tau2*1000)} ms is one τ, where the current is only at 63%; {fmt(3*tau2*1000)} ms is 3τ, about 95%.",
    "Linear Systems, transient response (first-order RL, time constant)", 1))

qs.append(Q(nid("linear"), "linear", "Laplace transforms",
    "The Laplace transform of f(t) = e^(−3t) u(t) is:",
    ["1/(s + 3)", "1/(s − 3)", "3/(s + 3)", "1/(s² + 9)"], 0,
    "From the transform table, L{e^(−at) u(t)} = 1/(s + a), so with a = 3 the transform is 1/(s + 3), with a pole at s = −3 that corresponds to a decay with time constant 1/3 s. "
    "1/(s − 3) is the transform of the growing exponential e^(3t); 1/(s² + 9) belongs to (1/3) sin 3t.",
    "Linear Systems, Laplace transforms (transform pairs)", 1))

qs.append(Q(nid("linear"), "linear", "inverse Laplace transform",
    "The inverse Laplace transform of F(s) = 5/[s(s + 5)] is:",
    ["1 − e^(−5t)", "5 − 5e^(−5t)", "e^(−5t)", "5t e^(−5t)"], 0,
    "Partial fractions: 5/[s(s + 5)] = A/s + B/(s + 5) with A = 5/5 = 1 and B = 5/(−5) = −1, so F(s) = 1/s − 1/(s + 5) and f(t) = 1 − e^(−5t) for t ≥ 0. "
    "Check with the final value theorem: lim s→0 of sF(s) = 5/5 = 1, which matches f(∞) = 1. The option 5 − 5e^(−5t) forgets to divide by the pole.",
    "Linear Systems, Laplace transforms (partial fractions)", 2))

opts, ans = numeric_options(5.0, [10.0, 2.0, 0.0], "")
qs.append(Q(nid("linear"), "linear", "final value theorem",
    "A system's output has the transform Y(s) = 10/[s(s + 2)]. The steady-state value of y(t) is most nearly:",
    opts, ans,
    "Final value theorem: y(∞) = lim s→0 of sY(s) = lim s→0 of 10/(s + 2) = 10/2 = 5. The theorem applies because the only pole of sY(s) is at s = −2, in the left half-plane. "
    "The option 10 is the numerator alone; 2 is the pole; 0 would be the answer for a decaying signal with no step.",
    "Linear Systems, Laplace transforms (final value theorem)", 1))

qs.append(Q(nid("linear"), "linear", "initial value theorem",
    "A signal has the transform F(s) = (2s + 3)/(s² + 4s + 8). Its initial value f(0⁺) is most nearly:",
    ["0", "2", "3", "3/8"], 1,
    "Initial value theorem: f(0⁺) = lim s→∞ of sF(s) = lim s→∞ of (2s² + 3s)/(s² + 4s + 8) = 2, the ratio of the leading coefficients. "
    "The option 3/8 is F(0), which is the area under f(t), not its starting value; 3 is the constant term in the numerator.",
    "Linear Systems, Laplace transforms (initial value theorem)", 2))

R3, C3 = 2_000, 0.5e-6
p = 1 / (R3 * C3)
opts, ans = numeric_options(-p, [-p / (2 * math.pi), -100.0, -2 * math.pi * p], "rad/s", sig=4)
qs.append(Q(nid("linear"), "linear", "transfer functions",
    "An RC low-pass filter has R = 2 kΩ and C = 0.5 µF. The pole of its transfer function V_out/V_in is at s equal to most nearly:",
    opts, ans,
    f"H(s) = (1/sC)/(R + 1/sC) = 1/(RCs + 1), which has a single real pole at s = −1/(RC) = −1/(2,000 × 0.5 × 10⁻⁶) = −{fmt(p, sig=4)} rad/s, on the negative real axis as every passive RC pole is. "
    f"The option −{fmt(p/(2*math.pi), sig=4)} is the cutoff frequency in hertz, not the pole's position in rad/s; −{fmt(2*math.pi*p, sig=4)} multiplies by 2π where none belongs.",
    "Linear Systems, transfer functions (poles of first-order systems)", 2))

h = abs(10 / complex(10, 10))
opts, ans = numeric_options(h, [1.0, 0.5, 0.1], "")
qs.append(Q(nid("linear"), "linear", "frequency response",
    "A system has transfer function H(s) = 10/(s + 10). The magnitude of its frequency response at ω = 10 rad/s is most nearly:",
    opts, ans,
    f"Substitute s = jω: H(j10) = 10/(j10 + 10). Its magnitude is 10/√(10² + 10²) = 10/14.14 = {fmt(h)}, which is −3 dB: ω = 10 rad/s is the corner frequency of this first-order system, where the output lags by 45°. "
    f"The option 0.5 confuses the magnitude with the power ratio (0.707² = 0.5); 1 is the DC gain.",
    "Linear Systems, frequency response (corner frequency, −3 dB point)", 1))

wn = math.sqrt(25)
zeta = 6 / (2 * wn)
qs.append(Q(nid("linear"), "linear", "second-order systems",
    "A system has the characteristic equation s² + 6s + 25 = 0. Its natural frequency ω_n and damping ratio ζ are most nearly:",
    [f"ω_n = {fmt(wn)} rad/s, ζ = {fmt(zeta)}", f"ω_n = 25 rad/s, ζ = 6", f"ω_n = {fmt(wn)} rad/s, ζ = 1.2", f"ω_n = 6 rad/s, ζ = 0.24"], 0,
    f"Match s² + 2ζω_n s + ω_n² = 0: ω_n² = 25 gives ω_n = {fmt(wn)} rad/s, and 2ζω_n = 6 gives ζ = 6/(2 × 5) = {fmt(zeta)}. The system is underdamped (ζ < 1), with poles at −3 ± j4. "
    f"The option with ζ = 1.2 forgets the factor 2; the one with ω_n = 25 takes ω_n² for ω_n.",
    "Linear Systems, transient response (second-order parameters)", 1))

Rp, Lp, Cp = 10_000, 10e-3, 1e-6
w0 = 1 / math.sqrt(Lp * Cp)
Qp = Rp / (w0 * Lp)
opts, ans = numeric_options(Qp, [w0 * Lp / Rp, 10.0, 1000.0], "")
qs.append(Q(nid("linear"), "linear", "parallel resonance",
    "A parallel RLC circuit has R = 10 kΩ, L = 10 mH and C = 1 µF. Its quality factor at resonance is most nearly:",
    opts, ans,
    f"ω₀ = 1/√(LC) = 1/√(10 × 10⁻³ × 10⁻⁶) = {fmt(w0, sig=4)} rad/s. For a parallel circuit Q = R/(ω₀L) = 10,000/({fmt(w0, sig=4)} × 0.01) = {fmt(Qp)}, and equally Q = ω₀RC. "
    f"The option {fmt(w0*Lp/Rp)} is the series-circuit formula ω₀L/R, which is the reciprocal; a high resistance in parallel means low loss and high Q, the opposite of the series case.",
    "Linear Systems, resonance (parallel RLC, quality factor)", 2))

qs.append(Q(nid("linear"), "linear", "Bode plots",
    "On a Bode magnitude plot, a transfer function with a single real pole and no zeros has a high-frequency slope of:",
    ["−6 dB per decade", "−20 dB per decade", "−40 dB per decade", "−20 dB per octave"], 1,
    "Each pole contributes −20 dB per decade (equivalently −6 dB per octave) above its corner frequency; each zero contributes +20 dB per decade. One pole therefore gives −20 dB/decade, two poles −40 dB/decade. "
    "−20 dB per octave would be a slope of about −66 dB per decade, which takes more than three poles.",
    "Linear Systems, frequency response (Bode plot asymptotes)", 1))

Lc, Cc = 1e-3, 1e-6
Rc = 2 * math.sqrt(Lc / Cc)
opts, ans = numeric_options(Rc, [math.sqrt(Lc / Cc), 4 * math.sqrt(Lc / Cc), 1000.0], "Ω")
qs.append(Q(nid("linear"), "linear", "damping of a series RLC circuit",
    "A series RLC circuit has L = 1 mH and C = 1 µF. The resistance that makes the circuit critically damped is most nearly:",
    opts, ans,
    f"For a series RLC circuit the damping ratio is ζ = (R/2)√(C/L); critical damping is ζ = 1, so R = 2√(L/C) = 2√(10⁻³/10⁻⁶) = 2 × 31.6 = {fmt(Rc)} Ω. "
    f"Below this the response rings (underdamped); above it the response is sluggish (overdamped). The option {fmt(math.sqrt(Lc/Cc))} Ω forgets the factor 2 and gives ζ = 0.5.",
    "Linear Systems, transient response (critical damping in series RLC)", 2))

z = 0.5
mp = math.exp(-math.pi * z / math.sqrt(1 - z * z)) * 100
opts, ans = numeric_options(mp, [math.exp(-math.pi * z) * 100, 25.0, 50.0], "%")
qs.append(Q(nid("linear"), "linear", "step response overshoot",
    "A second-order underdamped system has a damping ratio of 0.5. Its percent overshoot to a step input is most nearly:",
    opts, ans,
    f"Percent overshoot depends on ζ alone: M_p = 100 e^(−πζ/√(1 − ζ²)) = 100 e^(−π × 0.5/0.866) = 100 e^(−1.814) = {fmt(mp)}%. "
    f"The option {fmt(math.exp(-math.pi*z)*100)}% leaves out the √(1 − ζ²) in the exponent; 50% would need ζ ≈ 0.22.",
    "Linear Systems, transient response (overshoot of second-order systems)", 2))

ts = 4 / (0.6 * 5)
opts, ans = numeric_options(ts, [3 / (0.6 * 5), 4 / 5, 1 / (0.6 * 5)], "s")
qs.append(Q(nid("linear"), "linear", "settling time",
    "A second-order system has ω_n = 5 rad/s and ζ = 0.6. Its 2% settling time is most nearly:",
    opts, ans,
    f"The envelope of the response decays as e^(−ζω_n t). The 2% settling time is t_s ≈ 4/(ζω_n) = 4/(0.6 × 5) = {fmt(ts)} s. "
    f"The option {fmt(3/(0.6*5))} s is the 5% settling time (3/ζω_n); {fmt(1/(0.6*5))} s is one time constant of the envelope.",
    "Linear Systems, transient response (settling time)", 1))

# ============================================================ Signal Processing
opts, ans = numeric_options(8.0, [4.0, 2.0, 16.0], "kHz")
qs.append(Q(nid("signal"), "signal", "Nyquist rate",
    "A signal contains frequencies up to 4 kHz. The minimum sampling rate that allows it to be reconstructed exactly is most nearly:",
    opts, ans,
    "The sampling theorem requires f_s > 2 f_max, so the Nyquist rate for a 4 kHz bandwidth is 8 kHz. In practice a margin is added for the anti-aliasing filter's transition band, which is why telephone speech limited to about 3.4 kHz is sampled at 8 kHz. "
    "The option 4 kHz is the signal's own bandwidth; sampling at it folds the top of the band onto DC.",
    "Signal Processing, sampling (Nyquist rate)", 1))

fs, f = 44.1, 30.0
alias = abs(f - fs)
opts, ans = numeric_options(alias, [f - fs / 2, fs / 2, f], "kHz")
qs.append(Q(nid("signal"), "signal", "aliasing",
    "A 30 kHz tone reaches an analog-to-digital converter sampling at 44.1 kHz with no anti-aliasing filter. In the sampled signal the tone appears at most nearly:",
    opts, ans,
    f"30 kHz is above the Nyquist frequency of 22.05 kHz, so it aliases to |f − f_s| = |30 − 44.1| = {fmt(alias)} kHz, well inside the audio band. "
    f"The option {fmt(fs/2)} kHz is the Nyquist frequency itself; {fmt(f - fs/2)} kHz measures the tone from the Nyquist frequency instead of folding about it.",
    "Signal Processing, sampling (aliasing)", 2))

qs.append(Q(nid("signal"), "signal", "Z-transform pairs",
    "The Z-transform of the unit step sequence u[n] is:",
    ["z/(z − 1), for |z| > 1", "1/(z − 1), for |z| < 1", "z/(z + 1), for |z| > 1", "1, for all z"], 0,
    "U(z) = Σ z^(−n) for n ≥ 0 is a geometric series in z⁻¹ that converges for |z⁻¹| < 1, that is |z| > 1, to 1/(1 − z⁻¹) = z/(z − 1). The pole at z = 1 is the discrete-time counterpart of the Laplace pole at s = 0 for the continuous step. "
    "1 for all z is the transform of the unit impulse δ[n].",
    "Signal Processing, Z-transforms (basic pairs and region of convergence)", 1))

qs.append(Q(nid("signal"), "signal", "Z-transform pairs",
    "The Z-transform of the sequence x[n] = (0.5)ⁿ u[n] is:",
    ["z/(z − 0.5)", "z/(z + 0.5)", "1/(z − 0.5)", "0.5z/(z − 1)"], 0,
    "For a geometric sequence aⁿ u[n], X(z) = Σ (a z⁻¹)ⁿ = 1/(1 − a z⁻¹) = z/(z − a) for |z| > |a|. With a = 0.5 the transform is z/(z − 0.5), with a pole at z = 0.5 inside the unit circle, as expected for a decaying sequence. "
    "z/(z + 0.5) is the alternating sequence (−0.5)ⁿ u[n].",
    "Signal Processing, Z-transforms (geometric sequences)", 1))


def conv(a, b):
    y = [0] * (len(a) + len(b) - 1)
    for i, ai in enumerate(a):
        for j, bj in enumerate(b):
            y[i + j] += ai * bj
    return y


y = conv([1, 2, 1], [1, 1])
assert y == [1, 3, 3, 1], y
qs.append(Q(nid("signal"), "signal", "discrete-time convolution",
    "The sequence x[n] = {1, 2, 1} (starting at n = 0) is applied to a system with impulse response h[n] = {1, 1}. The output y[n] = x[n] ∗ h[n] is:",
    ["{1, 3, 3, 1}", "{1, 2, 1, 0}", "{1, 3, 2}", "{2, 4, 2}"], 0,
    "Convolution of a length-3 and a length-2 sequence has length 3 + 2 − 1 = 4. Slide and add: y[0] = 1·1 = 1, y[1] = 1·1 + 2·1 = 3, y[2] = 2·1 + 1·1 = 3, y[3] = 1·1 = 1, so y = {1, 3, 3, 1}. "
    "Check: the sum of the output (8) equals the product of the sums of the inputs (4 × 2). The option {2, 4, 2} multiplies x[n] by the sum of h[n] instead of convolving.",
    "Signal Processing, discrete-time convolution", 2))

qs.append(Q(nid("signal"), "signal", "continuous-time convolution",
    "A rectangular pulse of duration 2 s is convolved with a rectangular pulse of duration 3 s. The result is nonzero over a duration of:",
    ["1 s", "3 s", "5 s", "6 s"], 2,
    "The convolution of two finite-duration signals lasts the sum of their durations: 2 + 3 = 5 s. The shape is a trapezoid: it rises linearly for 2 s, stays flat for 1 s, and falls for 2 s. "
    "6 s is the product of the durations, which has no meaning here; 3 s is the longer pulse alone.",
    "Signal Processing, continuous-time convolution (duration and shape)", 1))

qs.append(Q(nid("signal"), "signal", "convolution with an impulse",
    "The convolution of a signal x(t) with the shifted impulse δ(t − 2) equals:",
    ["x(t − 2)", "x(t + 2)", "2x(t)", "x(2t)"], 0,
    "The impulse is the identity of convolution, x(t) ∗ δ(t) = x(t), and a shifted impulse shifts the signal by the same amount: x(t) ∗ δ(t − 2) = x(t − 2), a delay of 2 s. "
    "This is why a system with impulse response δ(t − T) is a pure delay. x(t + 2) would be an advance, from δ(t + 2).",
    "Signal Processing, continuous-time convolution (sifting property)", 1))

H_pi = 0.5 * (1 + cmath.exp(-1j * math.pi))
assert abs(H_pi) < 1e-12
qs.append(Q(nid("signal"), "signal", "FIR filters",
    "A digital filter computes y[n] = 0.5x[n] + 0.5x[n − 1]. The magnitude of its frequency response at half the sampling frequency is:",
    ["0", "0.5", "0.707", "1"], 0,
    "H(e^(jω)) = 0.5(1 + e^(−jω)). At half the sampling frequency ω = π, e^(−jπ) = −1 and H = 0: the two-point moving average cancels a signal that alternates sign every sample. At DC (ω = 0) the gain is 1. "
    "This is a finite impulse response (FIR) low-pass filter with no feedback, so it is always stable and has linear phase.",
    "Signal Processing, digital filters (FIR moving average)", 2))

qs.append(Q(nid("signal"), "signal", "IIR filters",
    "A digital filter computes y[n] = 0.9y[n − 1] + x[n]. Its DC gain is most nearly:",
    ["0.9", "1", "1.9", "10"], 3,
    "Take Z-transforms: Y(z)(1 − 0.9z⁻¹) = X(z), so H(z) = 1/(1 − 0.9z⁻¹) = z/(z − 0.9), a pole at z = 0.9 inside the unit circle (stable). The DC gain is H at z = 1: 1/(1 − 0.9) = 10. "
    "It is an infinite impulse response (IIR) filter: the feedback gives an impulse response 0.9ⁿ that never quite reaches zero. The option 1.9 adds the coefficients instead of using the geometric sum.",
    "Signal Processing, digital filters (IIR, DC gain from H(z))", 2))

qs.append(Q(nid("signal"), "signal", "stability of discrete systems",
    "A causal, linear, time-invariant discrete-time system is stable if and only if:",
    ["all poles of H(z) lie inside the unit circle", "all poles of H(z) lie in the left half of the z-plane", "all zeros of H(z) lie inside the unit circle", "H(z) has more zeros than poles"], 0,
    "For a causal discrete-time system, bounded-input bounded-output stability requires every pole of H(z) to have magnitude less than 1, so that each mode aⁿ decays. "
    "The left half-plane criterion belongs to continuous-time systems in the s-plane; the mapping z = e^(sT) sends the left half of the s-plane to the inside of the unit circle. Zeros affect the response's shape, not its stability.",
    "Signal Processing, digital filters (stability and the unit circle)", 1))

qs.append(Q(nid("signal"), "signal", "Butterworth filters",
    "A second-order Butterworth low-pass filter has a cutoff frequency of 1 kHz. Its attenuation at 10 kHz is most nearly:",
    ["3 dB", "20 dB", "40 dB", "60 dB"], 2,
    "An n-th-order Butterworth filter rolls off at 20n dB per decade beyond its cutoff, and its response is maximally flat below it. For n = 2 the roll-off is 40 dB per decade, so one decade above the cutoff, at 10 kHz, the attenuation is about 40 dB (the exact value is 10 log(1 + 10⁴) = 40.0 dB). "
    "3 dB is the attenuation at the cutoff itself; 20 dB is a first-order filter's.",
    "Signal Processing, analog filters (Butterworth roll-off)", 2))

opts, ans = numeric_options(1000 / 50, [50 / 1000, 50.0, 1000.0], "")
qs.append(Q(nid("signal"), "signal", "bandpass filter Q",
    "A bandpass filter is centered at 1 kHz with a −3 dB bandwidth of 50 Hz. Its quality factor is most nearly:",
    opts, ans,
    "Q = f₀/BW = 1,000/50 = 20. A high Q means a narrow passband relative to the center frequency; the same ratio describes a resonant RLC circuit. The option 0.05 is the reciprocal, BW/f₀.",
    "Signal Processing, analog filters (bandpass, quality factor)", 1))

step = 5 / 2**12
opts, ans = numeric_options(step * 1000, [5 / 2**10 * 1000, 5 / 2**8 * 1000, 5 / 12 * 1000], "mV")
qs.append(Q(nid("signal"), "signal", "quantization",
    "A 12-bit analog-to-digital converter has an input range of 0 to 5 V. Its resolution (one least-significant-bit step) is most nearly:",
    opts, ans,
    f"A 12-bit converter has 2¹² = 4,096 levels, so one step is 5 V/4,096 = {fmt(step*1000)} mV. The quantization error is at most half a step, ±0.61 mV. "
    f"The option {fmt(5/2**10*1000)} mV is for a 10-bit converter; {fmt(5/12*1000)} mV divides by 12 instead of 2¹².",
    "Signal Processing, sampling and quantization (ADC resolution)", 1))

qs.append(Q(nid("signal"), "signal", "discrete-time sinusoids",
    "The discrete-time signal x[n] = cos(0.25πn) is periodic with a period of:",
    ["4 samples", "8 samples", "16 samples", "it is not periodic"], 1,
    "A discrete sinusoid cos(ω₀n) is periodic with period N if ω₀N = 2πk for integers N and k. Here 0.25πN = 2πk gives N = 8k, so the fundamental period is 8 samples (k = 1). "
    "If ω₀/2π were irrational, as for cos(n), the sequence would not be periodic at all. 4 samples would need ω₀ = 0.5π.",
    "Signal Processing, discrete-time signals (periodicity)", 2))

assert len(qs) == 28, len(qs)
write_batch(qs)
