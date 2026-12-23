"""Quality pass, part 4: the easiest Power, Electromagnetics, Communications,
Electronics, Controls, Economics, Materials and Ethics questions rewritten
in place (same ids) as applied, multi-step problems or scenarios. Numbers
computed here.

Run from tools/bank:  python3 rewrite_mixed.py
"""
import math

from common import Q, fmt, money_options, numeric_options, replace_questions

qs: list[Q] = []
k_e = 8.99e9
eps0 = 8.854e-12
mu0 = 4 * math.pi * 1e-7


def dol(x: float) -> str:
    body = f"${abs(x):,.0f}"
    return f"−{body}" if x < 0 else body


# ---------------------------------------------------------------- power
Vp, Vs, Is, pf = 2400.0, 240.0, 24.0, 0.8
a_ratio = Vp / Vs
Ip = Is / a_ratio
S = Vs * Is
P = S * pf
qs.append(Q("power-002", "power", "ideal transformer",
    "An ideal 2,400 V / 240 V single-phase transformer supplies 24 A at 0.8 power factor lagging to a load on the 240 V side. The primary current and the real power drawn from the 2,400 V supply are most nearly:",
    [f"{fmt(Ip)} A and {fmt(P / 1e3)} kW", f"{fmt(Ip)} A and {fmt(S / 1e3)} kW", f"{fmt(Is * a_ratio)} A and {fmt(P / 1e3)} kW", f"{fmt(Ip * pf)} A and {fmt(P / 1e3)} kW"], 0,
    f"The turns ratio is a = 2,400/240 = 10. Current scales inversely with voltage, so the primary current is 24/10 = {fmt(Ip)} A, at the same 0.8 lagging power factor (an ideal transformer changes neither phase angle nor power). The load takes S = 240 × 24 = {fmt(S / 1e3)} kVA and P = S × 0.8 = {fmt(P / 1e3)} kW, and the primary supplies exactly that: 2,400 × {fmt(Ip)} × 0.8 = {fmt(P / 1e3)} kW. "
    f"The option {fmt(S / 1e3)} kW is the apparent power; {fmt(Is * a_ratio)} A multiplies by the turns ratio instead of dividing; {fmt(Ip * pf)} A wrongly applies the power factor to the current itself.",
    "Power Systems, transformers (ideal transformer currents, real and apparent power)", 2))

poles, f_sys, n_rotor = 4, 60.0, 1740.0
n_sync = 120 * f_sys / poles
slip = (n_sync - n_rotor) / n_sync
f_rotor = slip * f_sys
qs.append(Q("power-017", "power", "induction motor slip",
    "A four-pole, 60 Hz induction motor runs at 1,740 rpm at full load. Its slip and the frequency of the currents induced in its rotor are most nearly:",
    [f"{fmt(slip * 100)}% and {fmt(f_rotor)} Hz", f"{fmt(slip * 100)}% and 60 Hz", f"{fmt(n_rotor / n_sync * 100)}% and {fmt(f_rotor)} Hz", f"{fmt((3600 - n_rotor) / 3600 * 100)}% and {fmt((3600 - n_rotor) / 3600 * 60)} Hz"], 0,
    f"The synchronous speed is n_s = 120f/p = 120 × 60/4 = {fmt(n_sync)} rpm. Slip is the fractional lag of the rotor: s = (1,800 − 1,740)/1,800 = {fmt(slip, '', 3)} = {fmt(slip * 100)}%. The rotor sees the stator field pass it at slip speed, so its currents are at sf = {fmt(slip, '', 3)} × 60 = {fmt(f_rotor)} Hz. "
    f"At standstill the rotor frequency would be the full 60 Hz; it falls toward zero as the motor approaches synchronous speed. The option with {fmt((3600 - n_rotor) / 3600 * 100)}% uses a two-pole synchronous speed of 3,600 rpm.",
    "Power Systems, induction motors (synchronous speed, slip, rotor frequency)", 2))

# ---------------------------------------------------------------- electromagnetics
A_pl, d_pl, er = 0.010, 1e-3, 3.0
C_d = er * eps0 * A_pl / d_pl
V0 = 100.0
Qc = C_d * V0
C_air = eps0 * A_pl / d_pl
V_air = Qc / C_air
W0 = 0.5 * C_d * V0 ** 2
W1 = 0.5 * C_air * V_air ** 2
qs.append(Q("em-001", "em", "capacitance and energy",
    "A parallel-plate capacitor with plates of 0.010 m² separated by 1.0 mm of dielectric (ε_r = 3) is charged to 100 V and then disconnected from the source. The dielectric is then slid out. The voltage across the plates becomes most nearly:",
    *numeric_options(V_air, [V0, V0 / er, V0 * er ** 2], "V"),
    f"With the dielectric, C = ε_r ε₀ A/d = 3 × 8.854 × 10⁻¹² × 0.010/0.001 = {fmt(C_d * 1e12)} pF, so the stored charge is Q = CV = {fmt(Qc * 1e9)} nC. Disconnected, that charge has nowhere to go. Without the dielectric C falls to {fmt(C_air * 1e12)} pF, and V = Q/C rises to {fmt(V_air)} V, three times the original. The stored energy ½CV² rises from {fmt(W0 * 1e6)} µJ to {fmt(W1 * 1e6)} µJ; the difference is the work done pulling the dielectric out against the field's attraction. "
    f"Had the source stayed connected the voltage would have stayed at 100 V and the charge would have fallen to a third. The option {fmt(V0 / er)} V has the ratio upside down.",
    "Electromagnetics, electrostatics (parallel-plate capacitor, dielectric, charge conservation)", 3))

q1, q2, x2, xp = 2e-6, -3e-6, 0.1, 0.2
E1 = k_e * q1 / xp ** 2
E2 = k_e * abs(q2) / (xp - x2) ** 2
E_net = E1 - E2  # +x from q1, −x toward q2
qs.append(Q("em-002", "em", "electric field of point charges",
    "A +2 µC charge sits at x = 0 and a −3 µC charge at x = 0.1 m. The electric field at x = 0.2 m is most nearly:",
    [f"{fmt(abs(E_net) / 1e6)} MV/m toward −x", f"{fmt((E1 + E2) / 1e6)} MV/m toward +x", f"{fmt(abs(E_net) / 1e6)} MV/m toward +x", f"{fmt(E1 / 1e6)} MV/m toward +x"], 0,
    f"Superpose the two fields at the point. The positive charge, 0.2 m away, pushes outward (toward +x): E₁ = kq/r² = 8.99 × 10⁹ × 2 × 10⁻⁶/0.2² = {fmt(E1 / 1e6)} MV/m. The negative charge, only 0.1 m away, pulls toward itself (toward −x): E₂ = 8.99 × 10⁹ × 3 × 10⁻⁶/0.1² = {fmt(E2 / 1e6)} MV/m. The net field is {fmt(E2 / 1e6)} − {fmt(E1 / 1e6)} = {fmt(abs(E_net) / 1e6)} MV/m toward −x: the nearer charge wins by a wide margin because of the inverse square. "
    f"The option {fmt((E1 + E2) / 1e6)} MV/m adds the magnitudes, forgetting that the fields point opposite ways.",
    "Electromagnetics, electrostatics (superposition of point-charge fields)", 2))

qsrc, qmove, r1, r2 = 5e-9, 2e-9, 0.2, 0.1
dV = k_e * qsrc * (1 / r2 - 1 / r1)
W = qmove * dV
qs.append(Q("em-003", "em", "electric potential and work",
    "A +5 nC point charge is fixed in free space. The work required to move a +2 nC charge from 0.2 m away to 0.1 m away is most nearly:",
    *numeric_options(W * 1e6, [k_e * qsrc * qmove / r1 ** 2 * 0.1 * 1e6, k_e * qsrc * qmove / r2 * 1e6, W * 4 * 1e6], "µJ"),
    f"Work against the field equals the charge times the rise in potential. The potential of a point charge is V = kq/r, so ΔV = kq(1/r₂ − 1/r₁) = 8.99 × 10⁹ × 5 × 10⁻⁹ × (1/0.1 − 1/0.2) = {fmt(k_e * qsrc)} × 5 = {fmt(dV)} V. Then W = qΔV = 2 × 10⁻⁹ × {fmt(dV)} = {fmt(W * 1e6)} µJ, positive because like charges repel and the mover is pushed closer. "
    f"The option {fmt(k_e * qsrc * qmove / r1 ** 2 * 0.1 * 1e6)} µJ multiplies the initial force by the distance, which ignores that the force grows along the way; {fmt(k_e * qsrc * qmove / r2 * 1e6)} µJ is the potential energy at 0.1 m, not the change.",
    "Electromagnetics, electrostatics (potential of a point charge, work)", 2))

N_c, dPhi, dt, R_c = 200, 2e-3, 10e-3, 5.0
emf = N_c * dPhi / dt
I_c = emf / R_c
qs.append(Q("em-006", "em", "Faraday's law",
    "The flux linking a 200-turn coil of resistance 5 Ω rises uniformly from zero to 2 mWb in 10 ms. During that time the current induced in the coil (closed on itself) is most nearly:",
    *numeric_options(I_c, [emf, dPhi / dt / R_c, N_c * dPhi / R_c], "A"),
    f"Faraday's law gives the EMF: |e| = N dΦ/dt = 200 × 2 × 10⁻³/10 × 10⁻³ = {fmt(emf)} V, constant while the flux ramps. Ohm's law then gives I = e/R = {fmt(emf)}/5 = {fmt(I_c)} A, flowing in the direction that opposes the rise in flux (Lenz's law). The charge that passes is It = {fmt(I_c * dt)} C, which equals NΔΦ/R regardless of how fast the change happens. "
    f"The option {fmt(emf)} A is the EMF in volts mislabelled as a current; {fmt(dPhi / dt / R_c)} A forgets the turns; {fmt(N_c * dPhi / R_c)} A forgets to divide by the time.",
    "Electromagnetics, Faraday's law (induced EMF and current, Lenz's law)", 2))

L_l, C_l, length = 250e-9, 100e-12, 10.0
Z0 = math.sqrt(L_l / C_l)
vel = 1 / math.sqrt(L_l * C_l)
delay = length / vel
qs.append(Q("em-011", "em", "transmission line parameters",
    "A lossless cable has an inductance of 250 nH/m and a capacitance of 100 pF/m. Its characteristic impedance, and the delay of a signal through a 10 m length, are most nearly:",
    [f"{fmt(Z0)} Ω and {fmt(delay * 1e9)} ns", f"{fmt(Z0)} Ω and {fmt(length / 3e8 * 1e9)} ns", f"{fmt(L_l / C_l)} Ω and {fmt(delay * 1e9)} ns", f"{fmt(Z0 * 2)} Ω and {fmt(delay * 1e9 * 2)} ns"], 0,
    f"Z₀ = √(L/C) = √(250 × 10⁻⁹/100 × 10⁻¹²) = √2,500 = {fmt(Z0)} Ω. The propagation velocity is v = 1/√(LC) = 1/√(250 × 10⁻⁹ × 100 × 10⁻¹²) = {fmt(vel / 1e8)} × 10⁸ m/s, two-thirds of the speed of light (a velocity factor of 0.67, typical of polyethylene coax). Ten metres therefore take 10/({fmt(vel / 1e8)} × 10⁸) = {fmt(delay * 1e9)} ns, about 5 ns per metre. "
    f"The option {fmt(length / 3e8 * 1e9)} ns assumes the free-space speed; {fmt(L_l / C_l)} Ω forgets the square root.",
    "Electromagnetics, transmission lines (characteristic impedance, velocity, delay)", 2))

# ---------------------------------------------------------------- communications
Vmax, Vmin = 16.0, 4.0
m_am = (Vmax - Vmin) / (Vmax + Vmin)
sb_ratio = m_am ** 2 / 2
qs.append(Q("comms-001", "comms", "amplitude modulation",
    "On an oscilloscope, an AM waveform's envelope swings between a maximum of 16 V and a minimum of 4 V. The modulation index, and the fraction of the total transmitted power carried in the sidebands, are most nearly:",
    [f"{fmt(m_am)} and {fmt(sb_ratio / (1 + sb_ratio) * 100)}%", f"{fmt(m_am)} and {fmt(sb_ratio * 100)}%", f"{fmt(Vmin / Vmax)} and {fmt(sb_ratio / (1 + sb_ratio) * 100)}%", f"{fmt(m_am)} and 50%"], 0,
    f"From the envelope, m = (V_max − V_min)/(V_max + V_min) = (16 − 4)/(16 + 4) = {fmt(m_am)}: the carrier amplitude is (16 + 4)/2 = 10 V and the modulating signal's peak is 6 V. The sidebands carry m²/2 = {fmt(sb_ratio)} of the carrier power, so the total is P_c(1 + m²/2) = {fmt(1 + sb_ratio)}P_c and the sideband share is {fmt(sb_ratio)}/{fmt(1 + sb_ratio)} = {fmt(sb_ratio / (1 + sb_ratio) * 100)}%. Even at m = 1 the sidebands, which carry all the information, get only a third of the power; that inefficiency is why single-sideband and suppressed-carrier systems exist. "
    f"The option {fmt(sb_ratio * 100)}% is the sideband power relative to the carrier, not to the total.",
    "Communications, amplitude modulation (modulation index from the envelope, power efficiency)", 2))

df, fm1 = 50e3, 10e3
beta1 = df / fm1
fm2 = 2 * fm1
beta2 = df / fm2
bw2 = 2 * (df + fm2)
qs.append(Q("comms-005", "comms", "frequency modulation",
    "An FM transmitter produces a peak deviation of 50 kHz for a 10 kHz tone at a given amplitude. If the tone's frequency is doubled at the same amplitude, the modulation index and the Carson's-rule bandwidth become most nearly:",
    [f"β = {fmt(beta2)} and {fmt(bw2 / 1e3)} kHz", f"β = {fmt(beta1 * 2)} and {fmt(2 * (2 * df + fm2) / 1e3)} kHz", f"β = {fmt(beta1)} and {fmt(2 * (df + fm1) / 1e3)} kHz", f"β = {fmt(beta2)} and {fmt(2 * df / 1e3)} kHz"], 0,
    f"In FM the deviation depends on the modulating signal's amplitude, not its frequency, so Δf stays at 50 kHz. The index is β = Δf/f_m: originally 50/10 = {fmt(beta1)}, and with f_m = 20 kHz it halves to {fmt(beta2)}. Carson's rule gives the bandwidth B ≈ 2(Δf + f_m) = 2(50 + 20) = {fmt(bw2 / 1e3)} kHz, up from {fmt(2 * (df + fm1) / 1e3)} kHz. "
    f"The option with β = {fmt(beta1 * 2)} doubles the deviation as if the amplitude had doubled; {fmt(2 * df / 1e3)} kHz counts the deviation only and forgets the modulating frequency.",
    "Communications, frequency modulation (modulation index, Carson's rule)", 2))

bw_ch, rolloff, M = 6e6, 0.25, 64
Rs = bw_ch / (1 + rolloff)
Rb = Rs * math.log2(M)
qs.append(Q("comms-006", "comms", "symbol rate and bit rate",
    "A cable modem uses 64-QAM in a 6 MHz channel with raised-cosine pulses of roll-off 0.25. Its raw bit rate is most nearly:",
    *numeric_options(Rb / 1e6, [bw_ch * math.log2(M) / 1e6, Rs / 1e6, bw_ch * 64 / 1e6 / 10], "Mbit/s"),
    f"The occupied bandwidth of a raised-cosine signal is R_s(1 + α), so the symbol rate that fits in 6 MHz is R_s = 6/(1 + 0.25) = {fmt(Rs / 1e6)} Msymbol/s. Each 64-QAM symbol carries log₂ 64 = 6 bits, so R_b = 6 × {fmt(Rs / 1e6)} = {fmt(Rb / 1e6)} Mbit/s (before error-correction overhead). "
    f"The option {fmt(bw_ch * math.log2(M) / 1e6)} Mbit/s forgets the roll-off; {fmt(Rs / 1e6)} is the symbol rate, not the bit rate. Going to 256-QAM in the same channel would give 8 bits a symbol and {fmt(Rs * 8 / 1e6)} Mbit/s, at the cost of needing a higher signal-to-noise ratio.",
    "Communications, digital modulation (bandwidth, roll-off, symbol and bit rates)", 2))

bw_n, rate_want = 3e3, 24e3
levels = 2 ** (rate_want / (2 * bw_n))
qs.append(Q("comms-007", "comms", "Nyquist capacity",
    "A noiseless channel has a bandwidth of 3 kHz. To carry 24 kbit/s, the number of distinct signal levels needed is:",
    [f"{fmt(levels)}", "8", "4", "32"], 0,
    f"Nyquist: C = 2B log₂ M for a noiseless channel of bandwidth B with M levels. With binary signalling (M = 2) the channel carries only 2 × 3,000 = 6,000 bit/s. For 24,000 bit/s: log₂ M = 24,000/6,000 = 4, so M = 2⁴ = 16 levels, each symbol carrying 4 bits. "
    f"Eight levels would give 18 kbit/s and 32 levels 30 kbit/s. In a real channel the noise sets how many levels a receiver can tell apart, which is what Shannon's formula captures.",
    "Communications, channel capacity (Nyquist rate, signal levels)", 2))

fs_cd, bits_cd, ch = 44.1e3, 16, 2
rb_cd = fs_cd * bits_cd * ch
qs.append(Q("comms-009", "comms", "pulse-code modulation",
    "Compact-disc audio samples two channels at 44.1 kHz with 16 bits per sample. The PCM bit rate is most nearly:",
    *numeric_options(rb_cd / 1e6, [fs_cd * bits_cd / 1e6, fs_cd * ch / 1e6 * 8 / 8, rb_cd * 2 / 1e6], "Mbit/s"),
    f"Bit rate = sampling rate × bits per sample × channels = 44,100 × 16 × 2 = {fmt(rb_cd)} bit/s = {fmt(rb_cd / 1e6)} Mbit/s. The 44.1 kHz rate sits just above twice the 20 kHz limit of hearing, as sampling theory requires; 16 bits give a quantization signal-to-noise ratio of about 6.02 × 16 + 1.76 = {fmt(6.02 * 16 + 1.76)} dB. "
    f"Seventy-four minutes at this rate is {fmt(rb_cd * 74 * 60 / 8 / 1e6)} MB, the capacity of the original disc. The option {fmt(fs_cd * bits_cd / 1e6)} Mbit/s is a single channel.",
    "Communications, pulse-code modulation (bit rate from sampling rate, resolution, channels)", 2))

qs.append(Q("comms-012", "comms", "frequency-division multiplexing",
    "Twelve telephone channels, each occupying 300 to 3,400 Hz, are frequency-division multiplexed into a group with 4 kHz spacing. Using single-sideband (SSB) translation, the group occupies about 48 kHz. Had double-sideband (DSB) translation been used instead, the group would need about:",
    ["96 kHz, since each DSB channel occupies twice the baseband width", "48 kHz, since the spacing is fixed by the baseband", "24 kHz, since DSB halves the bandwidth", "12 kHz, one kilohertz per channel"], 0,
    "Translating a baseband signal up to a carrier by DSB produces a copy of its spectrum on each side of the carrier, so a channel that spans 0 to 4 kHz at baseband occupies 8 kHz; SSB keeps only one copy and needs just the 4 kHz. Twelve channels therefore take 12 × 4 = 48 kHz with SSB and 12 × 8 = 96 kHz with DSB. "
    "That factor of two in spectrum (and the power saved by not sending a carrier) is why telephone carrier systems used SSB with suppressed carriers. The 300 to 3,400 Hz voice band leaves a guard space inside each 4 kHz slot for the filters.",
    "Communications, multiplexing (FDM, SSB versus DSB bandwidth)", 2))

f_mhz, d_km = 2400.0, 10.0
fspl = 20 * math.log10(d_km) + 20 * math.log10(f_mhz) + 32.44
Pt, Gt, Gr = 20.0, 6.0, 2.0
Pr = Pt + Gt + Gr - fspl
qs.append(Q("comms-014", "comms", "link budget",
    "A 2.4 GHz transmitter delivers 20 dBm to an antenna of 6 dBi gain; the receiving antenna, 10 km away in free space, has 2 dBi gain. The received power is most nearly:",
    *numeric_options(Pr, [Pt + Gt + Gr - (fspl - 20), Pt - fspl, Pt + Gt + Gr - 20 * math.log10(d_km * 1e3)], "dBm"),
    f"Free-space path loss in decibels, with d in km and f in MHz, is FSPL = 20 log d + 20 log f + 32.44 = 20 log 10 + 20 log 2,400 + 32.44 = 20 + {fmt(20 * math.log10(f_mhz))} + 32.44 = {fmt(fspl)} dB. The link budget adds gains and subtracts losses: P_r = 20 + 6 + 2 − {fmt(fspl)} = {fmt(Pr)} dBm, about {fmt(10 ** (Pr / 10) * 1e-3 * 1e12)} pW. Whether that is enough depends on the receiver's sensitivity; a Wi-Fi radio needs roughly −90 dBm for its lowest rate, so this link has almost no margin. "
    f"The option {fmt(Pt - fspl)} dBm forgets both antenna gains; {fmt(Pt + Gt + Gr - (fspl - 20))} dBm uses 1 km in the loss formula.",
    "Communications, link budget (free-space path loss, antenna gains, received power)", 3))

# ---------------------------------------------------------------- electronics
Nd, ni = 1e16, 1.5e10
p_min = ni ** 2 / Nd
qs.append(Q("electronics-003", "electronics", "semiconductor doping",
    "Silicon (n_i = 1.5 × 10¹⁰ cm⁻³ at room temperature) is doped with phosphorus at 10¹⁶ cm⁻³. The minority-carrier (hole) concentration is most nearly:",
    [f"{fmt(p_min / 1e4)} × 10⁴ cm⁻³", "1.5 × 10¹⁰ cm⁻³", "10¹⁶ cm⁻³", f"{fmt(ni / Nd * 1e6)} × 10⁻⁶ cm⁻³"], 0,
    f"Phosphorus has five valence electrons, so each atom donates one free electron: the material is n-type with n ≈ N_D = 10¹⁶ cm⁻³, a million times the intrinsic concentration. The mass-action law np = n_i² still holds in equilibrium, so p = n_i²/n = (1.5 × 10¹⁰)²/10¹⁶ = {fmt(p_min / 1e4)} × 10⁴ cm⁻³. Doping did not just add electrons; it suppressed the holes by the same factor it raised the electrons. "
    f"The option 1.5 × 10¹⁰ cm⁻³ is the intrinsic value, right only for undoped silicon; 10¹⁶ cm⁻³ is the majority (electron) concentration.",
    "Electronics, semiconductor physics (doping, mass-action law, minority carriers)", 2))

Ib, Rc, Vcc, beta_f = 0.2e-3, 1e3, 10.0, 100
Ic_active = beta_f * Ib
Ic_sat = (Vcc - 0.2) / Rc
qs.append(Q("electronics-007", "electronics", "BJT operating regions",
    "An npn transistor with β = 100 has a base current of 0.2 mA, a 1 kΩ collector resistor and a 10 V supply. The collector current and the region of operation are most nearly:",
    [f"{fmt(Ic_sat * 1e3)} mA, saturated", f"{fmt(Ic_active * 1e3)} mA, active", "0.2 mA, cutoff", f"{fmt(Ic_active * 1e3)} mA, saturated"], 0,
    f"Assume the active region first: I_C = βI_B = 100 × 0.2 mA = {fmt(Ic_active * 1e3)} mA would drop {fmt(Ic_active * Rc)} V across the 1 kΩ, leaving V_CE = 10 − {fmt(Ic_active * Rc)} = {fmt(Vcc - Ic_active * Rc)} V, which is impossible. The assumption fails: the transistor saturates, V_CE collapses to about 0.2 V, and the collector current is set by the external circuit, I_C = (10 − 0.2)/1 kΩ = {fmt(Ic_sat * 1e3)} mA. In saturation I_C/I_B = {fmt(Ic_sat / Ib)}, well below β. "
    f"A transistor used as a switch is driven this way on purpose, with a base current several times I_C(sat)/β to make sure it stays saturated. The option {fmt(Ic_active * 1e3)} mA, active, is what the formula gives before the supply-voltage check.",
    "Electronics, bipolar transistors (active versus saturation, the supply check)", 2))

Vt, K, Vgs, Rd = 1.0, 0.5e-3, 3.0, 2e3
Id = K * (Vgs - Vt) ** 2
gm = 2 * K * (Vgs - Vt)
Av = -gm * Rd
qs.append(Q("electronics-008", "electronics", "MOSFET small-signal gain",
    "An n-channel MOSFET with V_t = 1 V and K = 0.5 mA/V² (I_D = K(V_GS − V_t)² in saturation) is biased at V_GS = 3 V with a 2 kΩ drain resistor and a 10 V supply. The small-signal voltage gain v_out/v_in of the common-source stage is most nearly:",
    *numeric_options(Av, [-Av, Av / 2, Av * 2]),
    f"Bias first: I_D = 0.5(3 − 1)² = {fmt(Id * 1e3)} mA, so V_DS = 10 − 2 × 2 = {fmt(10 - Id * Rd)} V, which exceeds V_GS − V_t = 2 V, confirming saturation. The transconductance is g_m = dI_D/dV_GS = 2K(V_GS − V_t) = 2 × 0.5 × 2 = {fmt(gm * 1e3)} mA/V. A common-source stage with the output at the drain has A_v = −g_m R_D = −{fmt(gm * 1e3)} × 2 = {fmt(Av)}: the output is inverted and four times larger. "
    f"The option {fmt(-Av)} forgets the inversion; {fmt(Av / 2)} uses K(V_GS − V_t) for g_m, dropping the 2.",
    "Electronics, MOSFETs (transconductance, common-source gain)", 2))

gbw, Acl, f_sig = 1e6, 20.0, 100e3
f_3db = gbw / Acl
A_at = Acl / math.sqrt(1 + (f_sig / f_3db) ** 2)
qs.append(Q("electronics-012", "electronics", "gain-bandwidth product",
    "An op amp with a gain-bandwidth product of 1 MHz is used as a non-inverting amplifier with a closed-loop gain of 20. The gain it actually gives to a 100 kHz signal is most nearly:",
    *numeric_options(A_at, [Acl, gbw / f_sig, Acl / 2 * 0.5]),
    f"A closed-loop gain of 20 leaves a bandwidth of GBW/A = 1 MHz/20 = {fmt(f_3db / 1e3)} kHz, the −3 dB point. The closed-loop response rolls off like a single pole, |A(f)| = 20/√(1 + (f/{fmt(f_3db / 1e3)} kHz)²), so at 100 kHz, two octaves above the corner, the gain is 20/√5 = {fmt(A_at)}, about {fmt(-20 * math.log10(A_at / Acl))} dB down and lagging in phase by {fmt(math.degrees(math.atan(f_sig / f_3db)))}°. "
    f"The option 20 assumes the gain holds at all frequencies; {fmt(gbw / f_sig)} is the open-loop gain available at 100 kHz, which caps the closed-loop gain but is not it. For a flat 20 at 100 kHz you would need an op amp with a GBW of several megahertz.",
    "Electronics, operational amplifiers (gain-bandwidth product, closed-loop bandwidth)", 2))

# ---------------------------------------------------------------- controls
G_ol, H_fb, dG = 100.0, 0.09, 0.10
T_cl = G_ol / (1 + G_ol * H_fb)
S = 1 / (1 + G_ol * H_fb)
qs.append(Q("controls-003", "controls", "feedback and sensitivity",
    "An amplifier with gain 100 is placed in a negative-feedback loop with feedback factor 0.09. If the amplifier's gain drifts by ±10% with temperature, the closed-loop gain and its drift are most nearly:",
    [f"{fmt(T_cl)}, varying by about ±{fmt(dG * S * 100)}%", f"{fmt(T_cl)}, varying by about ±10%", f"{fmt(G_ol * H_fb)}, varying by about ±{fmt(dG * S * 100)}%", f"{fmt(T_cl)}, varying by about ±{fmt(dG * 100 * 9)}%"], 0,
    f"The closed-loop gain is G/(1 + GH) = 100/(1 + 9) = {fmt(T_cl)}. Its sensitivity to the forward gain is S = 1/(1 + GH) = 1/10 = {fmt(S)}: a 10% change in G becomes a {fmt(dG * S * 100)}% change in the closed-loop gain. Check with the extremes: G = 110 gives 110/10.9 = {fmt(110 / (1 + 110 * H_fb), '', 3)} and G = 90 gives 90/9.1 = {fmt(90 / (1 + 90 * H_fb), '', 3)}, each about 1% from 10. "
    f"Feedback trades gain for stability: the loop gives up a factor of ten in gain and in return is ten times less sensitive to the amplifier. The option ±10% is the open-loop drift, which the feedback suppresses.",
    "Control Systems, feedback (closed-loop gain, sensitivity to parameter changes)", 2))

Kp, K_plant = 8.0, 2.0
ess = 1 / (1 + Kp * K_plant)
qs.append(Q("controls-013", "controls", "proportional and integral action",
    "A plant G(s) = 2/(s + 1) is controlled with unity feedback by a proportional controller of gain 8. The steady-state error to a unit step reference, and what adding integral action would do to it, are:",
    [f"{fmt(ess * 100)}%; integral action drives it to zero", f"{fmt(ess * 100)}%; integral action halves it", "0%; integral action adds overshoot but changes nothing at steady state", f"{fmt(1 / (1 + Kp) * 100)}%; integral action drives it to zero"], 0,
    f"The loop gain is 16/(s + 1), a type 0 system with position constant K_p = lim G_c G as s → 0 = 16. The step error is e_ss = 1/(1 + K_p) = 1/17 = {fmt(ess * 100)}%: with proportional control alone the output settles at {fmt((1 - ess) * 100)}% of the reference, because the controller needs a non-zero error to produce any output. Integral action adds a pole at the origin, making the loop type 1; the integrator keeps ramping its output as long as any error remains, so the steady-state step error becomes zero. "
    f"The price is a slower, more oscillatory response and the risk of windup when the actuator saturates. The option {fmt(1 / (1 + Kp) * 100)}% forgets the plant's own DC gain of 2.",
    "Control Systems, steady-state error (proportional control, effect of integral action)", 2))

# ---------------------------------------------------------------- engineering economics
def FP(i, n):
    return (1 + i) ** n

F_total = 5000 * FP(0.06, 10) + 2000 * FP(0.06, 7)
qs.append(Q("econ-002", "econ", "future worth",
    "$5,000 is deposited today and $2,000 more at the end of year 3, both earning 6% compounded annually. The balance at the end of year 10 is most nearly:",
    *money_options(F_total, [5000 * FP(0.06, 10) + 2000 * FP(0.06, 3), 5000 * FP(0.06, 10) + 2000, 7000 * FP(0.06, 10)]),
    f"Each deposit grows for its own number of years. The first compounds for 10 years: 5,000 × 1.06¹⁰ = 5,000 × {fmt(FP(0.06, 10), '', 4)} = {dol(5000 * FP(0.06, 10))}. The second is in the account for the 7 years from the end of year 3 to the end of year 10: 2,000 × 1.06⁷ = 2,000 × {fmt(FP(0.06, 7), '', 4)} = {dol(2000 * FP(0.06, 7))}. Together: {dol(F_total)}. "
    f"The option {dol(7000 * FP(0.06, 10))} compounds both deposits for 10 years; {dol(5000 * FP(0.06, 10) + 2000)} gives the second deposit no interest at all; {dol(5000 * FP(0.06, 10) + 2000 * FP(0.06, 3))} compounds it for 3 years instead of 7.",
    "Engineering Economics, future worth (single payments at different times)", 2))

PW_q = 10000 / FP(0.02, 32)
PW_a = 10000 / FP(0.08, 8)
qs.append(Q("econ-003", "econ", "present worth",
    "The present worth of $10,000 to be received 8 years from now, at a nominal 8% per year compounded quarterly, is most nearly:",
    *money_options(PW_q, [PW_a, 10000 / FP(0.08, 32), 10000 / (1 + 0.08 * 8)]),
    f"Quarterly compounding means 2% per quarter for 8 × 4 = 32 quarters: P = F/(1 + i)ⁿ = 10,000/1.02³² = 10,000/{fmt(FP(0.02, 32), '', 4)} = {dol(PW_q)}. The effective annual rate is 1.02⁴ − 1 = {fmt((FP(0.02, 4) - 1) * 100)}%, a little more than 8%, which is why this is less than the {dol(PW_a)} that annual compounding would give. "
    f"The option {dol(10000 / FP(0.08, 32))} applies 8% to each of 32 periods; {dol(10000 / (1 + 0.08 * 8))} uses simple interest.",
    "Engineering Economics, present worth (compounding more often than annually)", 2))

F5 = 1000 * (FP(0.10, 5) - 1) / 0.10
F8 = F5 * FP(0.10, 3)
qs.append(Q("econ-005", "econ", "uniform series",
    "$1,000 is deposited at the end of each year for 5 years into an account earning 10% per year, and the money is then left untouched for 3 more years. The balance at the end of year 8 is most nearly:",
    *money_options(F8, [F5, 1000 * (FP(0.10, 8) - 1) / 0.10, F5 * FP(0.10, 5)]),
    f"First the series: F₅ = A(F/A, 10%, 5) = 1,000 × (1.1⁵ − 1)/0.1 = 1,000 × {fmt((FP(0.10, 5) - 1) / 0.10, '', 4)} = {dol(F5)} at the end of year 5, the year of the last deposit. That lump sum then compounds for 3 years: F₈ = {dol(F5)} × 1.1³ = {dol(F5)} × 1.331 = {dol(F8)}. "
    f"The option {dol(1000 * (FP(0.10, 8) - 1) / 0.10)} assumes deposits continued through year 8; {dol(F5)} stops at year 5.",
    "Engineering Economics, uniform series (F/A factor followed by single-payment compounding)", 2))

apr = 0.18
eff_m = FP(apr / 12, 12) - 1
eff_c = math.exp(apr) - 1
qs.append(Q("econ-006", "econ", "effective interest rate",
    "A credit card charges a nominal 18% per year, compounded monthly. The effective annual rate, and the interest on a $2,000 balance carried for a full year, are most nearly:",
    [f"{fmt(eff_m * 100)}% and {dol(2000 * eff_m)}", f"18% and {dol(2000 * 0.18)}", f"{fmt(eff_c * 100)}% and {dol(2000 * eff_c)}", f"{fmt(apr / 12 * 100)}% per month and {dol(2000 * apr / 12)}"], 0,
    f"The monthly rate is 18%/12 = 1.5%, and twelve compoundings give an effective annual rate of (1.015)¹² − 1 = {fmt(FP(apr / 12, 12), '', 4)} − 1 = {fmt(eff_m * 100)}%. On $2,000 that is {dol(2000 * eff_m)} of interest, {dol(2000 * (eff_m - 0.18))} more than the {dol(2000 * 0.18)} the nominal rate suggests, because each month's interest itself earns interest. "
    f"Continuous compounding would give e^0.18 − 1 = {fmt(eff_c * 100)}%, the upper limit; the option {fmt(apr / 12 * 100)}% and {dol(2000 * apr / 12)} is a single month.",
    "Engineering Economics, interest rates (nominal versus effective, monthly compounding)", 2))

i_cap = 0.05
AF5 = i_cap / (FP(i_cap, 5) - 1)
P_cap = 2000 / i_cap + 10000 * AF5 / i_cap
qs.append(Q("econ-007", "econ", "capitalized cost",
    "A facility needs $2,000 of maintenance every year forever, plus a $10,000 overhaul every 5 years forever. At 5% per year, the amount that must be set aside today to pay for all of it is most nearly:",
    *money_options(P_cap, [2000 / i_cap, 2000 / i_cap + 10000 / i_cap, 2000 / i_cap + 10000 / 5 / i_cap * 1.1]),
    f"A perpetual annual cost A needs a principal of A/i: the $2,000 a year needs 2,000/0.05 = {dol(2000 / i_cap)}. Convert the overhaul to an equivalent annual amount with the sinking-fund factor: A = 10,000 (A/F, 5%, 5) = 10,000 × {fmt(AF5, '', 4)} = {dol(10000 * AF5)} a year, which perpetually needs {dol(10000 * AF5)}/0.05 = {dol(10000 * AF5 / i_cap)}. In all: {dol(P_cap)}. "
    f"The option {dol(2000 / i_cap)} forgets the overhauls; {dol(2000 / i_cap + 10000 / i_cap)} treats the overhaul as if it happened every year.",
    "Engineering Economics, capitalized cost (perpetual annual and periodic costs)", 3))

cost_d, salvage_d, life_d = 12000, 2000, 5
soyd = life_d * (life_d + 1) / 2
D2 = (life_d - 1) / soyd * (cost_d - salvage_d)
BV2 = cost_d - (life_d + life_d - 1) / soyd * (cost_d - salvage_d)
qs.append(Q("econ-009", "econ", "depreciation",
    "Equipment costs $12,000, has a salvage value of $2,000 and a 5-year life. Using sum-of-the-years'-digits depreciation, the depreciation charge in year 2 and the book value at the end of year 2 are most nearly:",
    [f"{dol(D2)} and {dol(BV2)}", f"{dol((cost_d - salvage_d) / life_d)} and {dol(cost_d - 2 * (cost_d - salvage_d) / life_d)}", f"{dol(D2)} and {dol(cost_d - D2)}", f"{dol(life_d / soyd * (cost_d - salvage_d))} and {dol(BV2)}"], 0,
    f"The sum of the years' digits is 5 + 4 + 3 + 2 + 1 = 15, and the depreciable base is 12,000 − 2,000 = $10,000. Year 1 takes 5/15 of it ({dol(5 / 15 * 10000)}), year 2 takes 4/15: D₂ = {dol(D2)}. The book value after two years is the cost less both charges: 12,000 − {dol(5 / 15 * 10000)} − {dol(D2)} = {dol(BV2)}. "
    f"Straight-line would charge {dol((cost_d - salvage_d) / life_d)} a year and leave {dol(cost_d - 2 * (cost_d - salvage_d) / life_d)}; accelerated methods front-load the deductions, which is their tax appeal. The option with {dol(cost_d - D2)} subtracts only the second year's charge.",
    "Engineering Economics, depreciation (sum-of-the-years'-digits, book value)", 2))

B, Cst, Dis = 150000, 120000, 20000
bc_conv = (B - Dis) / Cst
qs.append(Q("econ-010", "econ", "benefit-cost analysis",
    "A public project has benefits with a present worth of $150,000, disbenefits to the public of $20,000 and costs of $120,000. Its conventional benefit-cost ratio, and the decision it supports, are:",
    [f"{fmt(bc_conv, '', 3)}; accept, since the ratio exceeds 1", f"{fmt(B / Cst, '', 3)}; accept, ignoring the disbenefits", f"{fmt(B / (Cst + Dis), '', 3)}; accept", f"{fmt((B - Dis - Cst) / Cst, '', 3)}; reject, since the ratio is below 1"], 0,
    f"In the conventional ratio, disbenefits reduce the benefits in the numerator rather than adding to the costs: B/C = (150,000 − 20,000)/120,000 = {fmt(bc_conv, '', 3)}. A ratio above 1 means the public gains more than it pays, so the project is acceptable (the net benefit is $10,000). "
    f"Putting the disbenefits with the costs gives the modified ratio 150/140 = {fmt(B / (Cst + Dis), '', 3)}; both ratios land on the same side of 1, as they always must, but exam questions specify which convention to use. The option {fmt(B / Cst, '', 3)} ignores the disbenefits altogether.",
    "Engineering Economics, benefit-cost analysis (conventional ratio, treatment of disbenefits)", 2))

def npv(rate, flows):
    return sum(cf / (1 + rate) ** t for t, cf in enumerate(flows))

flows = [-1000, 300, 300, 300, 300]
lo_r, hi_r = 0.0, 0.5
for _ in range(60):
    mid = (lo_r + hi_r) / 2
    if npv(mid, flows) > 0:
        lo_r = mid
    else:
        hi_r = mid
irr = (lo_r + hi_r) / 2
qs.append(Q("econ-013", "econ", "rate of return",
    "An investment of $1,000 returns $300 at the end of each year for four years. Its internal rate of return is most nearly:",
    *numeric_options(irr * 100, [5, 10, 20], "%"),
    f"The rate of return is the interest rate at which the present worth of the returns equals the investment: 300 (P/A, i, 4) = 1,000, so (P/A, i, 4) = 3.333. From the tables, (P/A, 7%, 4) = {fmt((1 - 1.07 ** -4) / 0.07, '', 4)} and (P/A, 8%, 4) = {fmt((1 - 1.08 ** -4) / 0.08, '', 4)}; interpolating gives i ≈ {fmt(irr * 100)}%. Check: at {fmt(irr * 100)}% the net present worth is {dol(npv(irr, flows))}. "
    f"The simple total return, 1,200 − 1,000 = 20% over four years, is the option 20%; 5% a year would be right only if the money were repaid as a lump sum.",
    "Engineering Economics, rate of return (solving for i with a P/A factor)", 2))

# ---------------------------------------------------------------- materials
R_cold, R_hot, alpha_cu = 10.0, 12.4, 0.00393
dT = (R_hot / R_cold - 1) / alpha_cu
T_hot = 20 + dT
qs.append(Q("materials-001", "materials", "resistance and temperature",
    "A motor winding measures 10.0 Ω at 20 °C. After an hour of running it measures 12.4 Ω. With α = 0.00393 per °C for copper, the winding's temperature is most nearly:",
    *numeric_options(T_hot, [dT, 20 + (R_hot - R_cold) / alpha_cu, 20 + dT / 2], "°C"),
    f"R = R₂₀[1 + α(T − 20)], so T − 20 = (R/R₂₀ − 1)/α = (1.24 − 1)/0.00393 = {fmt(dT)} °C, and T = 20 + {fmt(dT)} = {fmt(T_hot)} °C. This resistance method is how winding temperature is measured in practice, since a thermometer cannot reach the hot spot inside the slots. "
    f"The option {fmt(dT)} °C is the rise, not the temperature; {fmt(20 + (R_hot - R_cold) / alpha_cu)} °C forgets to divide the change by the reference resistance.",
    "Properties of Electrical Materials, temperature coefficient of resistance (winding temperature by resistance)", 2))

rho_al, rho_cu = 2.82e-8, 1.72e-8
dens_al, dens_cu = 2700.0, 8960.0
area_ratio = rho_al / rho_cu
mass_ratio = area_ratio * dens_al / dens_cu
qs.append(Q("materials-002", "materials", "resistivity",
    "An aluminum conductor (ρ = 2.82 × 10⁻⁸ Ω·m, density 2,700 kg/m³) is to replace a copper one (ρ = 1.72 × 10⁻⁸ Ω·m, density 8,960 kg/m³) of the same length and resistance. Compared with the copper conductor, the aluminum one needs a cross-section and has a mass that are most nearly:",
    [f"{fmt(area_ratio)} times the area and {fmt(mass_ratio * 100)}% of the mass", f"{fmt(1 / area_ratio)} times the area and {fmt(mass_ratio * 100)}% of the mass", f"{fmt(area_ratio)} times the area and {fmt(area_ratio * 100)}% of the mass", f"{fmt(area_ratio ** 2)} times the area and {fmt(dens_al / dens_cu * 100)}% of the mass"], 0,
    f"For equal resistance and length, R = ρL/A gives A_Al/A_Cu = ρ_Al/ρ_Cu = 2.82/1.72 = {fmt(area_ratio)}: the aluminum conductor must be {fmt((area_ratio - 1) * 100)}% thicker in area (about {fmt((math.sqrt(area_ratio) - 1) * 100)}% larger in diameter). Mass is density × area × length, so m_Al/m_Cu = {fmt(area_ratio)} × 2,700/8,960 = {fmt(mass_ratio)}: the aluminum conductor weighs about half as much. "
    f"That is why overhead lines are aluminum (often with a steel core for strength) even though copper conducts better per unit area. The option {fmt(area_ratio * 100)}% of the mass forgets the density difference.",
    "Properties of Electrical Materials, resistivity and density (conductor sizing, aluminum versus copper)", 2))

mu_r, H_c = 2000.0, 400.0
B_c = mu_r * mu0 * H_c
qs.append(Q("materials-006", "materials", "magnetic materials",
    "A ferromagnetic core has a relative permeability of 2,000 at a field intensity of 400 A/m. The flux density in the core, and what happens to it if H is doubled once the core is saturated, are most nearly:",
    [f"{fmt(B_c)} T; it rises only slightly, since μ_r collapses toward 1 in saturation", f"{fmt(B_c)} T; it doubles to {fmt(2 * B_c)} T", f"{fmt(mu0 * H_c * 1e3)} mT; it doubles", f"{fmt(B_c * 1e3)} mT; it stays exactly constant"], 0,
    f"B = μ_r μ₀ H = 2,000 × 4π × 10⁻⁷ × 400 = {fmt(B_c)} T, a thousand times what the same H would produce in air ({fmt(mu0 * H_c * 1e3)} mT). The large μ_r comes from the material's magnetic domains lining up with the field; once they are all aligned, at saturation (around 1.5 to 2 T for silicon steel), further increases in H add only μ₀ΔH, as in air, so B barely rises and the incremental μ_r falls toward 1. "
    f"That is why transformer and motor cores are sized to keep B below saturation: beyond it the magnetizing current soars for almost no extra flux.",
    "Properties of Electrical Materials, magnetic materials (permeability, saturation)", 2))

qs.append(Q("materials-009", "materials", "superconductivity",
    "A superconducting magnet coil is carrying a large current with no voltage across it. A local hot spot pushes part of the winding above its critical temperature. The most immediate consequence is that:",
    ["that section becomes resistive, dissipates I²R heat, and the stored magnetic energy can drive a runaway quench unless the current is dumped", "the current stops at once, since superconductors cannot carry current when warm", "the coil's inductance drops to zero", "the magnetic field reverses direction"], 0,
    "A superconductor has zero resistance only below its critical temperature, critical field and critical current density; exceed any one and it reverts to a normal conductor. With a large current flowing, the newly resistive section heats by I²R, which warms its neighbours above their critical temperature in turn: a quench. The energy stored in the field, ½LI², which can be megajoules in a large magnet, is what drives it, so protection circuits detect the first voltage across the coil and divert the current into an external dump resistor. "
    "The inductance is a property of the geometry and does not change; the current cannot stop instantly in an inductor, which is exactly why the energy has to go somewhere.",
    "Properties of Electrical Materials, superconductivity (critical temperature, quench)", 2))

L0, alpha_al, dT_bar, E_al = 2.0, 23e-6, 50.0, 70e9
dL = L0 * alpha_al * dT_bar
sigma = E_al * alpha_al * dT_bar
qs.append(Q("materials-011", "materials", "thermal expansion",
    "A 2.0 m aluminum busbar (α = 23 × 10⁻⁶ per °C, E = 70 GPa) warms from 20 °C to 70 °C. If it were free, it would lengthen by a certain amount; if instead it is rigidly fixed at both ends, the compressive stress induced in it is most nearly:",
    [f"{fmt(dL * 1e3)} mm free; {fmt(sigma / 1e6)} MPa if fixed", f"{fmt(dL * 1e3)} mm free; {fmt(sigma / 1e6 * 2)} MPa if fixed", f"{fmt(dL * 1e3 * 70 / 50)} mm free; {fmt(sigma / 1e6)} MPa if fixed", f"{fmt(dL * 1e3)} mm free; no stress, since it cannot move"], 0,
    f"Free expansion: ΔL = αL₀ΔT = 23 × 10⁻⁶ × 2.0 × 50 = {fmt(dL * 1e3)} mm. If the bar is held, that strain, αΔT = {fmt(alpha_al * dT_bar * 1e6)} × 10⁻⁶, is suppressed, and Hooke's law gives the stress needed to do so: σ = EαΔT = 70 × 10⁹ × {fmt(alpha_al * dT_bar * 1e6)} × 10⁻⁶ = {fmt(sigma / 1e6)} MPa in compression, independent of the bar's length. That is a large fraction of soft aluminum's yield strength, which is why long busbars get expansion joints or flexible links. "
    f"The option with no stress has it backwards: the bar is stressed precisely because it cannot move.",
    "Properties of Electrical Materials, thermal expansion (free expansion, thermal stress)", 2))

# ---------------------------------------------------------------- ethics
qs.append(Q("ethics-002", "ethics", "obligations of the engineer",
    "An engineer's manager asks her to sign a report certifying that a power supply meets a safety standard. Her tests show it fails one clause by a small margin, and the manager says the deviation is too small to matter and the shipment is waiting. She should:",
    ["decline to certify, explain in writing why the unit does not comply, and propose a fix or a formal waiver from the standard's authority", "sign, since the margin is small and the manager takes responsibility", "sign but add a private note to her own files recording the deviation", "certify the unit and report the manager to the licensing board afterward"], 0,
    "A certification is a statement of fact to people who will rely on it; signing one she knows to be untrue would be dishonest and could put users at risk, which violates the first duty of the codes of ethics, to hold the public's safety paramount, and their requirement to be objective and truthful. The margin and the schedule do not change what the test showed. The right course is to refuse, document the finding, and offer a constructive path: correct the design, retest, or seek a documented variance from whoever owns the standard. "
    "A private note protects no one; a manager cannot take over an engineer's professional responsibility for her own signature.",
    "Ethics and Professional Practice, honesty and the public welfare (certifications)", 2))

qs.append(Q("ethics-009", "ethics", "licensure",
    "An engineering graduate has passed the Fundamentals of Engineering exam and is working under a licensed engineer while gaining experience. On business cards and in proposals he may properly describe himself as:",
    ["an engineer intern (or engineer in training), but not a professional engineer", "a professional engineer, since the FE exam is a licensing exam", "a licensed engineer in the discipline of his degree", "a consulting engineer, provided a licensed engineer reviews his work"], 0,
    "Licensure is a state function that protects the public by restricting the titles professional engineer and P.E., and the practice of engineering for the public, to people who have met the full requirements: an accredited degree, the FE exam, several years of qualifying experience under a licensed engineer, and the PE exam. Passing the FE earns the Engineer Intern or Engineer in Training certification, which is exactly what he may claim. "
    "Using a protected title before licensure is misrepresentation, and offering engineering services to the public without a license is illegal in every state, regardless of who reviews the work.",
    "Ethics and Professional Practice, licensure (protected titles, engineer intern status)", 2))

qs.append(Q("ethics-010", "ethics", "contracts",
    "During a project the client asks the engineer by telephone to add a study that was not in the written agreement; the engineer agrees, performs it and invoices for it. The client refuses to pay, saying nothing was signed. In general:",
    ["an oral agreement with offer, acceptance and consideration can be an enforceable contract, but proving its terms is hard; written change orders avoid the dispute", "no payment is owed, because contracts for engineering services must be in writing to exist", "payment is owed only if the original agreement included an hourly rate", "the engineer must complete the study free of charge as a professional courtesy"], 0,
    "A contract forms when one party offers, the other accepts, and each gives something of value; here the client requested the study (offer), the engineer agreed (acceptance), and work was exchanged for a promise of payment (consideration). Oral contracts are generally enforceable; the difficulty is evidence, since each side may remember the scope and fee differently. Some agreements are required to be written under local law, and many written contracts state that changes are valid only in writing, which is why professional practice is to confirm every change of scope in a written change order before starting it. "
    "Working for free is not required by any code of ethics; being clear about scope and fees in advance is.",
    "Ethics and Professional Practice, contracts (formation, oral agreements, change orders)", 2))

qs.append(Q("ethics-012", "ethics", "expert testimony",
    "An engineer retained as an expert witness by the plaintiff in a product-liability case finds, on analysis, that the failure was partly caused by the plaintiff's own misuse of the equipment. The engineer should:",
    ["report the complete findings truthfully to the retaining attorney and testify to them if called, whatever their effect on the case", "report only the findings that support the plaintiff, since the opposing side has its own expert", "withdraw quietly from the case without stating a reason", "adjust the analysis so that the misuse appears insignificant"], 0,
    "An expert witness serves the tribunal's understanding of the technical facts, not the party paying the fee; the codes of ethics require engineers to be objective and truthful in professional reports and testimony and to include all relevant and pertinent information. The retaining attorney needs the full picture to advise the client, and may choose not to call the expert, but the engineer may neither shade the analysis nor omit unfavourable findings under oath. "
    "Withdrawing without explanation leaves the attorney uninformed; altering the analysis is fraud.",
    "Ethics and Professional Practice, expert testimony (objectivity and completeness)", 2))

if __name__ == "__main__":
    replace_questions(qs)
    print(len(qs), "rewritten:", ", ".join(q.id for q in qs))
