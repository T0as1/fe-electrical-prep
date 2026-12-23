"""Control Systems (controls-019 to 024), Signal Processing (signal-016 to
019) and Linear Systems (linear-016 to 019) with figures: block diagrams,
Bode plots, step responses, pole-zero plots, spectra, circuits.

Run from tools/bank:  python3 controls_signals_batch2.py
"""
import math

from common import Q, drop_questions, fmt, numeric_options, replace_questions, write_batch
from fig import ACCENT, INK, Fig, figure

qs: list[Q] = []
counters = {"controls": 18, "signal": 15, "linear": 15}


def nid(area: str) -> str:
    counters[area] += 1
    return f"{area}-{counters[area]:03d}"


def loop(f: Fig, x0: float, y: float, blocks: list[str], fb: str | None = None, rlabel="R(s)", ylabel="Y(s)") -> None:
    """A unity (or fb-labelled) negative-feedback loop of cascaded blocks on one row."""
    f.arrow(x0, y, x0 + 30, y, label=rlabel, offset=14)
    f.summer(x0 + 42, y, {"left": "+", "bottom": "−"})
    x = x0 + 53
    widths = [max(60, 9 * len(b) + 16) for b in blocks]
    for b, w in zip(blocks, widths):
        f.arrow(x, y, x + 24, y)
        f.block(x + 24, y - 20, w, 40, b)
        x += 24 + w
    f.wire(x, y, x + 30, y); f.dot(x + 30, y); f.arrow(x + 30, y, x + 70, y, label=ylabel, offset=14)
    f.wire(x + 30, y, x + 30, y + 45); f.wire(x + 30, y + 45, x0 + 42, y + 45); f.arrow(x0 + 42, y + 45, x0 + 42, y + 12)
    if fb:
        f.block((x + 30 + x0 + 42) / 2 - 30, y + 30, 60, 30, fb)


# ---------------------------------------------------------------- existing: controls-004 figure
f = Fig(380, 120)
loop(f, 10, 45, ["2", "4"])
existing = [
    Q("controls-004", "controls", "block diagram reduction",
      "For the system shown, the closed-loop gain Y/R is most nearly:",
      ["0.857", "0.889", "1", "8"], 1,
      "The cascade gives a forward gain G = 2 × 4 = 8, and with unity negative feedback the closed-loop gain is G/(1 + G) = 8/9 = 0.889. "
      "The option 8 is the open-loop gain; 0.857 is 6/7, which treats the blocks as if they added; feedback brings the gain toward 1 but never reaches it with a finite forward gain.",
      "Control Systems, block diagrams (closed-loop gain)", 1, figure=figure(f, "A unity negative-feedback loop with two cascaded blocks of gain 2 and 4 in the forward path.")),
]

# ---------------------------------------------------------------- controls
# 1. nested loops
f = Fig(420, 150)
y = 50
f.arrow(10, y, 40, y, label="R", offset=14); f.summer(52, y, {"left": "+", "bottom": "−"})
f.arrow(63, y, 90, y); f.summer(102, y, {"left": "+", "bottom": "−"}); f.arrow(113, y, 140, y)
f.block(140, y - 20, 70, 40, "10/(s+1)"); f.wire(210, y, 240, y); f.dot(240, y); f.arrow(240, y, 270, y); f.block(270, y - 20, 50, 40, "2/s")
f.wire(320, y, 350, y); f.dot(350, y); f.arrow(350, y, 390, y, label="Y", offset=14)
f.wire(240, y, 240, 95); f.wire(240, 95, 194, 95); f.wire(150, 95, 102, 95); f.arrow(102, 95, 102, y + 12); f.block(150, 80, 44, 30, "0.5")
f.wire(350, y, 350, 128); f.wire(350, 128, 52, 128); f.arrow(52, 128, 52, y + 12)
qs.append(Q(nid("controls"), "controls", "block diagram reduction",
    "The closed-loop transfer function Y(s)/R(s) of the system shown is:",
    ["20/(s² + 6s + 20)", "20/(s² + s + 20)", "20/(s² + 6s)", "10/(s² + 6s + 10)"], 0,
    "Reduce the inner loop first: with G₁ = 10/(s + 1) and feedback 0.5, G₁/(1 + 0.5G₁) = (10/(s + 1))/(1 + 5/(s + 1)) = 10/(s + 6). Cascade with 2/s: G = 20/[s(s + 6)]. "
    "The outer unity loop gives Y/R = G/(1 + G) = 20/(s² + 6s + 20). The inner loop's job is visible in the result: it moved the plant pole from −1 to −6 before the outer loop closed.",
    "Control Systems, block diagrams (nested loops)", 2, figure=figure(f, "An outer unity-feedback loop around a cascade of 10/(s+1) and 2/s; an inner loop feeds 0.5 times the output of 10/(s+1) back to a summing junction in front of it.")))

# 2. ramp error from a block diagram
f = Fig(400, 120)
loop(f, 10, 45, ["K = 4", "1/(s(s+2))"])
qs.append(Q(nid("controls"), "controls", "steady-state error",
    "For the system shown, the steady-state error to a unit ramp input r(t) = t is most nearly:",
    *numeric_options(0.5, [0.25, 0, 2], ""),
    "The open-loop transfer function G(s) = 4/[s(s + 2)] has one pole at the origin: a type 1 system, which tracks a step with zero error but a ramp with a finite error. The velocity constant is K_v = lim s·G(s) as s → 0 = 4/2 = 2, so e_ss = 1/K_v = 0.5. "
    "The option 0 would need a type 2 system (two integrators); 2 is K_v itself; 0.25 uses 1/K.",
    "Control Systems, steady-state error (system type, velocity constant)", 2, figure=figure(f, "A unity negative-feedback loop with a gain block K = 4 followed by 1/(s(s+2)).")))

# 3. Bode magnitude -> transfer function
f = Fig(430, 190)
f.axes(50, 150, 350, 20, "ω (rad/s)", "|G| (dB)")
# log axis: decades at x = 80 (1), 160 (10), 240 (100), 320 (1000)
for k, lab in enumerate(["1", "10", "100", "1000"]):
    f.tick(80 + 80 * k, 150, lab)
for yv, lab in [(130, "0"), (90, "20")]:
    f.tick(50, yv, lab, axis="y")
f.polyline([(50, 90), (160, 90), (300, 90 + 70)], color=ACCENT)
f.line(160, 90, 160, 150, width=1, dash="3 3")
f.text(250, 118, "−20 dB/decade", size=11, anchor="start")
qs.append(Q(nid("controls"), "controls", "Bode plots",
    "The asymptotic Bode magnitude plot shown belongs to the transfer function:",
    ["G(s) = 100/(s + 10)", "G(s) = 10/(s + 10)", "G(s) = 100/(s + 100)", "G(s) = 10s/(s + 10)"], 0,
    "The low-frequency magnitude is 20 dB, a gain of 10, and the slope breaks to −20 dB/decade at ω = 10 rad/s: a single real pole at s = −10. So G(s) = 10/(1 + s/10) = 100/(s + 10). "
    "The option 10/(s + 10) has a DC gain of 1 (0 dB); 100/(s + 100) breaks at 100 rad/s; 10s/(s + 10) has a zero at the origin and would rise at +20 dB/decade before the corner.",
    "Control Systems, frequency response (Bode magnitude plots)", 2, figure=figure(f, "A Bode magnitude plot flat at 20 dB up to 10 rad/s, then falling at 20 dB per decade.")))

# 4. step response -> damping ratio
zeta, wn = 0.5, math.pi / math.sqrt(1 - 0.25)
wd = wn * math.sqrt(1 - zeta**2)
f = Fig(380, 200)
f.axes(50, 160, 350, 20, "t (s)", "y(t)")
pts = []
for i in range(0, 121):
    t = i * 4 / 120
    yv = 1 - math.exp(-zeta * wn * t) / math.sqrt(1 - zeta**2) * math.sin(wd * t + math.acos(zeta))
    pts.append((50 + t * 70, 160 - yv * 100))
f.polyline(pts, color=ACCENT)
f.line(50, 60, 340, 60, width=1, dash="4 4"); f.tick(50, 60, "1.0", axis="y")
peak = 1 + math.exp(-zeta * math.pi / math.sqrt(1 - zeta**2))
f.line(50, 160 - peak * 100, 120, 160 - peak * 100, width=1, dash="4 4"); f.tick(50, 160 - peak * 100, fmt(peak), axis="y")
f.line(120, 160 - peak * 100, 120, 160, width=1, dash="4 4"); f.tick(120, 160, "1", ); f.tick(190, 160, "2"); f.tick(260, 160, "3"); f.tick(330, 160, "4")
qs.append(Q(nid("controls"), "controls", "second-order step response",
    "The unit step response of a second-order system is shown. Its damping ratio ζ is most nearly:",
    *numeric_options(0.5, [0.3, 0.7, 0.16], ""),
    f"Read the peak: {fmt(peak)}, so the overshoot is {fmt((peak-1)*100)}%. Overshoot depends only on ζ: M_p = exp(−πζ/√(1 − ζ²)), and {fmt((peak-1)*100)}% corresponds to ζ = 0.5 (ζ = 0.3 would overshoot about 37%, ζ = 0.7 about 4.6%). "
    f"The peak time, 1 s, then gives the natural frequency: ω_d = π/t_p = π rad/s and ω_n = ω_d/√(1 − ζ²) = {fmt(wn)} rad/s. The option 0.16 is the overshoot as a fraction, not the damping ratio.",
    "Control Systems, time response (overshoot and damping ratio)", 3, figure=figure(f, f"A step response rising to a peak of {fmt(peak)} at t = 1 s, then settling toward 1.0 with decaying oscillation.")))

# 5. pole plot
f = Fig(300, 200)
f.axes(40, 100, 280, 20, "σ", "jω")
f.line(40, 100, 40, 180, width=1.5)
for k in range(1, 4):
    f.tick(150 - 40 * k, 100, f"−{2*k}")
f.tick(150, 100, "0")
f.tick(150, 100 - 32 * 1, "j2", axis="y"); f.tick(150, 100 - 64, "j4", axis="y"); f.tick(150, 100 + 64, "−j4", axis="y")
f.line(150, 20, 150, 180, width=1.5)
for py in (100 - 64, 100 + 64):
    f.line(110 - 6, py - 6, 110 + 6, py + 6, color=ACCENT, width=2.5); f.line(110 - 6, py + 6, 110 + 6, py - 6, color=ACCENT, width=2.5)
qs.append(Q(nid("controls"), "controls", "poles and damping",
    "The closed-loop poles of a system are plotted in the s-plane as shown. The natural frequency ω_n and damping ratio ζ are most nearly:",
    ["ω_n = 4.47 rad/s, ζ = 0.45", "ω_n = 4 rad/s, ζ = 0.5", "ω_n = 2 rad/s, ζ = 0.45", "ω_n = 4.47 rad/s, ζ = 0.89"], 0,
    "The poles are at s = −2 ± j4. Their distance from the origin is the natural frequency: ω_n = √(2² + 4²) = √20 = 4.47 rad/s. The damping ratio is the cosine of the angle from the negative real axis: ζ = 2/4.47 = 0.447. "
    "The real part −2 = ζω_n sets the decay rate (a 2% settling time of about 4/2 = 2 s); the imaginary part 4 = ω_d is the damped frequency of the oscillation. The option ζ = 0.89 is 4/4.47, the sine of the angle.",
    "Control Systems, poles in the s-plane (natural frequency, damping ratio)", 2, figure=figure(f, "An s-plane with a pair of poles marked at −2 + j4 and −2 − j4.")))

# 6. phase margin from Bode plot
f = Fig(430, 230)
f.axes(50, 100, 350, 20, "", "|G| (dB)")
for k, lab in enumerate(["1", "10", "100"]):
    f.tick(80 + 100 * k, 100, lab)
f.tick(50, 60, "20", axis="y"); f.tick(50, 100, "0", axis="y")
# magnitude crosses 0 dB at ω = 5 (x = 80 + 100*log10(5) = 149.9)
xc = 80 + 100 * math.log10(5)
f.polyline([(50, 50), (110, 50), (xc, 100), (300, 100 + 60)], color=ACCENT)
f.line(xc, 100, xc, 205, width=1, dash="3 3")
f.axes(50, 210, 350, 130, "ω (rad/s)", "∠G")
f.tick(50, 150, "−90°", axis="y"); f.tick(50, 190, "−150°", axis="y"); f.tick(50, 210, "−180°", axis="y")
f.polyline([(50, 150), (100, 152), (xc, 190), (240, 206), (320, 210)], color=ACCENT)
f.dot(xc, 190, color=ACCENT); f.text(xc + 8, 186, "−150° at 0 dB", size=11, anchor="start")
qs.append(Q(nid("controls"), "controls", "phase margin",
    "From the open-loop Bode plot shown, the phase margin of the system is most nearly:",
    *numeric_options(30, [-30, 150, 60], "°"),
    "Find the gain-crossover frequency, where the magnitude crosses 0 dB: about 5 rad/s. Read the phase there: −150°. The phase margin is how far the phase is above −180° at that frequency: PM = −150° − (−180°) = 30°. "
    "A positive margin means the loop is stable, with 30° a lightly damped design (roughly ζ ≈ PM/100 = 0.3). The option 150° forgets to measure from −180°; −30° has the subtraction reversed.",
    "Control Systems, frequency response (gain crossover, phase margin)", 2, figure=figure(f, "A Bode magnitude plot crossing 0 dB at about 5 rad/s, and below it a phase plot reading −150° at that frequency.")))

# ---------------------------------------------------------------- signal
# 1. spectrum aliasing
f = Fig(420, 170)
f.axes(40, 130, 350, 30, "f (kHz)", "|X(f)|")
f.polyline([(40, 130), (40, 60), (140, 130)], color=ACCENT)
f.polyline([(190, 130), (190, 60), (290, 130)], color=ACCENT, dash="5 4"); f.polyline([(90, 130), (190, 60), (190, 130)], color=ACCENT, dash="5 4")
f.tick(140, 130, "4"); f.tick(190, 130, "6"); f.tick(240, 130, "8"); f.tick(90, 130, "2")
f.text(150, 50, "copies centred on f_s = 6 kHz", size=11, anchor="start")
qs.append(Q(nid("signal"), "signal", "aliasing",
    "A signal whose spectrum extends from 0 to 4 kHz (solid) is sampled at 6 kHz; the first spectral copy is shown dashed. The lowest frequency at which the copy overlaps the original is:",
    *numeric_options(2, [4, 6, 3], "kHz"),
    "Sampling makes copies of the spectrum centred on every multiple of f_s. The first copy reaches down to f_s − f_max = 6 − 4 = 2 kHz, so everything between 2 and 4 kHz is overlapped: aliasing. "
    "The Nyquist rate for this signal would be 2 × 4 = 8 kHz, at which the copy would start exactly where the original ends. The option 3 kHz is f_s/2, the folding frequency, which is where content above it folds back to.",
    "Signal Processing, sampling (aliasing, spectral copies)", 2, figure=figure(f, "A triangular spectrum from 0 to 4 kHz and a dashed copy centred on 6 kHz that overlaps it between 2 and 4 kHz.")))

# 2. impulse response stems -> step response sample
f = Fig(340, 160)
f.axes(50, 120, 310, 30, "n", "h[n]")
for i, (nn, hv) in enumerate([(0, 1), (1, 0.5), (2, 0.25)]):
    x = 90 + nn * 50
    f.line(x, 120, x, 120 - hv * 80, color=ACCENT, width=2.5); f.dot(x, 120 - hv * 80, color=ACCENT)
    f.tick(x, 120, str(nn))
f.tick(240, 120, "3"); f.dot(240, 120, color=ACCENT)
f.tick(50, 40, "1", axis="y"); f.tick(50, 80, "0.5", axis="y")
qs.append(Q(nid("signal"), "signal", "discrete-time convolution",
    "A discrete-time LTI system has the impulse response shown (zero for n ≥ 3). For the unit step input x[n] = u[n], the output y[2] is:",
    *numeric_options(1.75, [1.5, 0.25, 2], ""),
    "Convolution with a step accumulates the impulse response: y[n] = Σ h[k] for k = 0 to n. So y[0] = 1, y[1] = 1 + 0.5 = 1.5, y[2] = 1 + 0.5 + 0.25 = 1.75, and y[n] stays at 1.75 for all n ≥ 2, the system's DC gain. "
    "The option 0.25 is h[2] alone; 2 would be the DC gain of an infinite 1, 0.5, 0.25, … sequence.",
    "Signal Processing, discrete-time systems (convolution, step response)", 2, figure=figure(f, "A stem plot of h[n] with values 1 at n = 0, 0.5 at n = 1, 0.25 at n = 2 and 0 at n = 3.")))

# 3. z-plane pole-zero
f = Fig(300, 200)
cx, cy, r = 150, 100, 70
f.axes(50, cy, 270, 20, "Re", "Im"); f.line(cx, cy, cx, 185, width=1.5); f.line(50, cy, cx, cy, width=1.5)
f.circle(cx, cy, r, width=1.2); f.text(cx + r - 4, cy - r + 14, "|z| = 1", size=11, anchor="end")
f.tick(cx + r, cy, "1"); f.tick(cx - r, cy, "−1")
px = cx + 0.8 * r
f.line(px - 6, cy - 6, px + 6, cy + 6, color=ACCENT, width=2.5); f.line(px - 6, cy + 6, px + 6, cy - 6, color=ACCENT, width=2.5); f.text(px, cy + 24, "0.8", size=11)
f.circle(cx - r, cy, 6, color=ACCENT, width=2.5)
qs.append(Q(nid("signal"), "signal", "z-plane pole-zero plots",
    "The pole-zero plot shown belongs to a causal digital filter with a unity leading coefficient, H(z) = (z + 1)/(z − 0.8). Its DC gain is:",
    *numeric_options(10, [5, 0.2, 1], ""),
    "DC corresponds to z = e^(j0) = 1 on the unit circle: H(1) = (1 + 1)/(1 − 0.8) = 2/0.2 = 10. At the other end of the band, z = e^(jπ) = −1 lands on the zero, so H(−1) = 0: the filter is a low-pass. "
    "The pole at 0.8 is inside the unit circle, so the filter is stable. The option 0.2 is the distance from the pole to z = 1 on its own; 1 ignores the zero's contribution.",
    "Signal Processing, z-transform (pole-zero plots, frequency response)", 2, figure=figure(f, "The z-plane unit circle with a pole marked at z = 0.8 and a zero at z = −1.")))

# 4. rectangular pulse spectrum
f = Fig(400, 160)
f.axes(40, 120, 330, 30, "t (ms)", "x(t)")
f.polyline([(40, 120), (100, 120), (100, 50), (200, 50), (200, 120), (320, 120)], color=ACCENT)
f.tick(100, 120, "0"); f.tick(200, 120, "1"); f.tick(40, 50, "A", axis="y")
qs.append(Q(nid("signal"), "signal", "Fourier transform of a pulse",
    "The rectangular pulse shown has a duration of 1 ms. The lowest positive frequency at which its Fourier transform is zero is:",
    *numeric_options(1, [0.5, 2, 0.159], "kHz"),
    "A rectangular pulse of width T has the transform AT·sinc(fT) = AT sin(πfT)/(πfT), which is zero whenever fT is a non-zero integer. The first null is at f = 1/T = 1/(1 ms) = 1 kHz, and the nulls repeat every 1 kHz. "
    "Most of the pulse's energy lies below that first null, which is why a pulse of width T is said to need a bandwidth of about 1/T. The option 0.5 kHz is 1/(2T); 0.159 kHz is 1/(2πT).",
    "Signal Processing, continuous-time Fourier transform (rectangular pulse, sinc)", 1, figure=figure(f, "A rectangular pulse of height A from t = 0 to t = 1 ms.")))

# ---------------------------------------------------------------- linear
# 1. RC low-pass circuit: gain a decade above the corner
f = Fig(340, 170)
f.vsource(60, 140, 60, 50, "v_in", ac=True); f.resistor(60, 50, 170, 50, "1.59 kΩ"); f.wire(170, 50, 250, 50)
f.capacitor(170, 50, 170, 140, "0.1 µF", side=-1); f.wire(60, 140, 250, 140); f.terminal(250, 50, "v_out"); f.terminal(250, 140, "")
fc = 1 / (2 * math.pi * 1590 * 0.1e-6)
g10 = 20 * math.log10(1 / math.sqrt(1 + 10**2))
qs.append(Q(nid("linear"), "linear", "first-order frequency response",
    "For the filter shown, the magnitude of v_out/v_in at 10 kHz, in decibels, is most nearly:",
    *numeric_options(g10, [-3, -40, -10], "dB"),
    f"The corner frequency is f_c = 1/(2πRC) = 1/(2π × 1,590 × 0.1 × 10⁻⁶) = {fmt(fc)} Hz. At 10 kHz, a decade above the corner, |H| = 1/√(1 + (f/f_c)²) = 1/√101 = 0.0995, which is {fmt(g10)} dB. "
    f"A first-order low-pass falls at 20 dB per decade above its corner, so a decade above gives −20 dB (the exact value is −20.04 dB). The option −3 dB is the gain at the corner itself; −40 dB would need a second-order filter.",
    "Linear Systems, frequency response (first-order low-pass filter)", 2, figure=figure(f, "An RC low-pass filter: v_in through 1.59 kΩ, 0.1 µF from the output node to the bottom rail, v_out across the capacitor.")))

# 2. series RLC damping
f = Fig(360, 170)
f.vsource(60, 140, 60, 50, "V"); f.switch(60, 50, 140, 50, "t = 0"); f.resistor(140, 50, 220, 50, "4 Ω"); f.inductor(220, 50, 300, 50, "1 H")
f.capacitor(300, 50, 300, 140, "0.25 F", side=-1); f.wire(60, 140, 300, 140)
qs.append(Q(nid("linear"), "linear", "second-order circuit response",
    "The switch in the series RLC circuit shown closes at t = 0 with the capacitor uncharged. The capacitor voltage response is:",
    ["critically damped", "underdamped (oscillatory)", "overdamped", "undamped (sustained oscillation)"], 0,
    "For a series RLC circuit the neper frequency is α = R/(2L) = 4/2 = 2 s⁻¹ and the resonant frequency is ω₀ = 1/√(LC) = 1/√(1 × 0.25) = 2 rad/s. Since α = ω₀ the circuit is critically damped: the fastest approach to the final value without overshoot. "
    "A smaller R would make α < ω₀ and the response would ring (underdamped); a larger R, α > ω₀, overdamped. Equivalently ζ = (R/2)√(C/L) = 2 × 0.5 = 1.",
    "Linear Systems, second-order circuits (damping of a series RLC circuit)", 2, figure=figure(f, "A DC source, a switch closing at t = 0, 4 Ω, 1 H and 0.25 F in series.")))

# 3. RL high-pass corner
f = Fig(340, 170)
f.vsource(60, 140, 60, 50, "v_in", ac=True); f.resistor(60, 50, 170, 50, "100 Ω"); f.wire(170, 50, 250, 50)
f.inductor(170, 50, 170, 140, "10 mH", side=-1); f.wire(60, 140, 250, 140); f.terminal(250, 50, "v_out"); f.terminal(250, 140, "")
qs.append(Q(nid("linear"), "linear", "transfer functions of RL circuits",
    "For the circuit shown, the transfer function H(s) = V_out(s)/V_in(s) and the kind of filter it forms are:",
    ["H(s) = s/(s + 10⁴), a high-pass filter with corner 10⁴ rad/s", "H(s) = 10⁴/(s + 10⁴), a low-pass filter with corner 10⁴ rad/s", "H(s) = s/(s + 10), a high-pass filter with corner 10 rad/s", "H(s) = 10/(s + 10), a low-pass filter with corner 10 rad/s"], 0,
    "The output is across the inductor, impedance sL, in a divider with R: H(s) = sL/(R + sL) = s/(s + R/L). With R/L = 100/0.01 = 10⁴ rad/s: H(s) = s/(s + 10⁴). At DC the inductor is a short and the output is zero; at high frequency it is open and the output follows the input: a high-pass filter. "
    "Taking the output across the resistor instead would give the low-pass 10⁴/(s + 10⁴). The options with 10 rad/s use L/R.",
    "Linear Systems, transfer functions (RL circuit, high-pass response)", 2, figure=figure(f, "An RL circuit: v_in through 100 Ω, a 10 mH inductor from the output node to the bottom rail, v_out across the inductor.")))

# 4. first-order step response plot -> transfer function
f = Fig(380, 190)
f.axes(50, 150, 350, 20, "t (s)", "y(t)")
pts = [(50 + t * 30, 150 - 10 * (1 - math.exp(-t / 2)) * 10) for t in [i * 0.1 for i in range(0, 91)]]
f.polyline(pts, color=ACCENT)
f.line(50, 50, 340, 50, width=1, dash="4 4"); f.tick(50, 50, "10", axis="y")
f.line(110, 150, 110, 150 - 63.2, width=1, dash="4 4"); f.line(50, 150 - 63.2, 110, 150 - 63.2, width=1, dash="4 4"); f.tick(50, 150 - 63.2, "6.32", axis="y")
for k in range(1, 9, 1):
    if k in (2, 4, 6, 8):
        f.tick(50 + 30 * k, 150, str(k))
qs.append(Q(nid("linear"), "linear", "step response and transfer functions",
    "The unit step response shown reaches 6.32 at t = 2 s and settles at 10. The transfer function of the system is:",
    ["H(s) = 5/(s + 0.5)", "H(s) = 10/(s + 2)", "H(s) = 10/(2s + 2)", "H(s) = 2/(s + 5)"], 0,
    "A first-order step response is y(t) = K(1 − e^(−t/τ)). It reaches 63.2% of its final value after one time constant, so τ = 2 s, and the final value gives the DC gain K = 10. Hence H(s) = K/(τs + 1) = 10/(2s + 1) = 5/(s + 0.5). "
    "The option 10/(s + 2) has τ = 0.5 s and a DC gain of 5; 10/(2s + 2) = 5/(s + 1) has τ = 1 s and K = 5; 2/(s + 5) is far too fast and too small.",
    "Linear Systems, step response (time constant, DC gain, first-order transfer function)", 2, figure=figure(f, "A first-order step response rising to 6.32 at t = 2 s and levelling off at 10.")))

assert len(qs) == 6 + 4 + 4, len(qs)
drop_questions([q.id for q in qs])
replace_questions(existing)
write_batch(qs)
