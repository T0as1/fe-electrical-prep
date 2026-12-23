"""Engineering Economics (econ-002 to econ-015, 14) and Properties of
Electrical Materials (materials-002 to materials-012, 11).

Economics sub-topics: time value of money (F/P, P/F, A/P, F/A, effective
rates, capitalized cost), cost estimation and analysis (breakeven,
depreciation, benefit-cost, payback, NPV, rate of return, inflation,
unequal lives). Materials sub-topics: electrical (resistivity, conductivity,
permittivity, dielectric strength, permeability, hysteresis, semiconductors,
superconductors), mechanical (piezoelectricity), thermal (expansion),
chemical (galvanic corrosion).

Run from the repo root:  python3 tools/bank/econ_materials_batch1.py
"""
import math

from common import Q, fmt, money_options, numeric_options, write_batch

qs: list[Q] = []
counters = {"econ": 1, "materials": 1}


def nid(area: str) -> str:
    counters[area] += 1
    return f"{area}-{counters[area]:03d}"


def money(x: float) -> str:
    return f"${x:,.0f}"


# ========================================================== Engineering Economics
fv = 5000 * 1.06**10
qs.append(Q(nid("econ"), "econ", "future worth",
    "$5,000 is deposited today at 6% interest compounded annually. Its value after 10 years is most nearly:",
    *money_options(fv, [5000 * 1.6, 5000 * 2.0, 5000 * 1.06**5]),
    f"F = P(1 + i)ⁿ = 5,000 × 1.06¹⁰ = 5,000 × {fmt(1.06**10, sig=4)} = {money(fv)}; the factor is (F/P, 6%, 10) in the interest tables. "
    f"The option {money(5000*1.6)} uses simple interest (10 × 6% = 60%); compounding adds the interest on interest. {money(5000*1.06**5)} is the value after five years.",
    "Engineering Economics, time value of money (single payment compound amount)", 1))

pv = 10000 / 1.08**8
qs.append(Q(nid("econ"), "econ", "present worth",
    "The present worth of $10,000 to be received 8 years from now, at 8% interest compounded annually, is most nearly:",
    *money_options(pv, [10000 * 0.36, 10000 / 1.64, 10000 * 0.92]),
    f"P = F(1 + i)⁻ⁿ = 10,000/1.08⁸ = 10,000/{fmt(1.08**8, sig=4)} = {money(pv)}; the factor (P/F, 8%, 8) = {fmt(1/1.08**8, sig=4)}. "
    f"The option {money(10000/1.64)} discounts with simple interest; {money(10000*0.92)} discounts for one year only.",
    "Engineering Economics, time value of money (single payment present worth)", 1))

i, n, P = 0.05, 10, 20000
ap = i * (1 + i) ** n / ((1 + i) ** n - 1)
qs.append(Q(nid("econ"), "econ", "capital recovery",
    "A $20,000 loan at 5% interest is to be repaid in 10 equal annual payments. Each payment is most nearly:",
    *money_options(P * ap, [P / n, P * i, P * ap * 1.5]),
    f"A = P(A/P, 5%, 10) = 20,000 × i(1 + i)ⁿ/[(1 + i)ⁿ − 1] = 20,000 × {fmt(ap, sig=4)} = {money(P*ap)}. Over ten years the payments total {money(P*ap*n)}, of which {money(P*ap*n - P)} is interest. "
    f"The option {money(P/n)} ignores interest; {money(P*i)} pays interest only, never the principal.",
    "Engineering Economics, time value of money (capital recovery factor)", 2))

fa = ((1.10) ** 5 - 1) / 0.10
qs.append(Q(nid("econ"), "econ", "uniform series compound amount",
    "$1,000 is deposited at the end of each year for 5 years into an account earning 10% annually. The balance immediately after the fifth deposit is most nearly:",
    *money_options(1000 * fa, [5000, 1000 * 5.5, 1000 * 1.1**5 * 5]),
    f"F = A(F/A, 10%, 5) = 1,000 × [(1 + i)ⁿ − 1]/i = 1,000 × {fmt(fa, sig=4)} = {money(1000*fa)}. The last deposit earns no interest, the first earns four years of it. "
    f"The option $5,000 is the deposits alone; {money(1000*1.1**5*5)} gives every deposit five years of interest.",
    "Engineering Economics, time value of money (uniform series compound amount)", 1))

eff = (1 + 0.12 / 12) ** 12 - 1
opts, ans = numeric_options(eff * 100, [12.0, 12.36, 13.0], "%")
qs.append(Q(nid("econ"), "econ", "effective interest rate",
    "A loan carries a nominal annual interest rate of 12% compounded monthly. The effective annual interest rate is most nearly:",
    opts, ans,
    f"i_eff = (1 + r/m)ᵐ − 1 = (1 + 0.12/12)¹² − 1 = 1.01¹² − 1 = {fmt(eff*100)}%. More frequent compounding raises the effective rate; continuous compounding would give e^0.12 − 1 = 12.75%. "
    f"The option 12% is the nominal rate; 12.4% is semiannual compounding.",
    "Engineering Economics, time value of money (nominal and effective interest)", 1))

cap = 2000 / 0.05
qs.append(Q(nid("econ"), "econ", "capitalized cost",
    "A facility will require $2,000 of maintenance every year forever. At 5% interest, the amount that must be set aside today to fund it (the capitalized cost) is most nearly:",
    *money_options(cap, [2000 * 5, 2000 * 10, 2000 * 50]),
    f"For a perpetual uniform series, P = A/i = 2,000/0.05 = {money(cap)}: the fund's annual interest, 5% of $40,000, pays each year's maintenance and the principal is never touched. "
    f"The option {money(2000*10)} would last only about 14 years at 5%.",
    "Engineering Economics, time value of money (capitalized cost)", 1))

be = 50000 / (45 - 20)
opts, ans = numeric_options(float(be), [1111.0, 2500.0, 1000.0], "units", sig=4)
qs.append(Q(nid("econ"), "econ", "breakeven analysis",
    "A product has fixed costs of $50,000 per year, a variable cost of $20 per unit and a selling price of $45 per unit. The annual breakeven volume is most nearly:",
    opts, ans,
    f"At breakeven, revenue equals total cost: 45Q = 50,000 + 20Q, so Q = 50,000/(45 − 20) = {fmt(float(be), sig=4)} units. Each unit contributes $25 toward the fixed cost. "
    f"The option 1,111 divides by the price alone; 2,500 divides by the variable cost.",
    "Engineering Economics, analysis (breakeven)", 1))

dep = (12000 - 2000) / 5
bv3 = 12000 - 3 * dep
qs.append(Q(nid("econ"), "econ", "straight-line depreciation",
    "Equipment costs $12,000, has a salvage value of $2,000 and a useful life of 5 years. With straight-line depreciation, its book value at the end of year 3 is most nearly:",
    *money_options(bv3, [12000 - 3 * 2400, 2000 + 3 * dep, 12000 - 2000]),
    f"Annual depreciation = (cost − salvage)/life = (12,000 − 2,000)/5 = {money(dep)}. Book value after 3 years = 12,000 − 3 × 2,000 = {money(bv3)}; it reaches the $2,000 salvage value at the end of year 5. "
    f"The option {money(12000 - 3*2400)} depreciates the full cost without salvage.",
    "Engineering Economics, cost estimation (depreciation, book value)", 1))

bcr = 150000 / 120000
opts, ans = numeric_options(bcr, [0.8, 1.0, 30000 / 120000], "")
qs.append(Q(nid("econ"), "econ", "benefit-cost ratio",
    "A public project has benefits with a present worth of $150,000 and costs with a present worth of $120,000. Its benefit-cost ratio is most nearly:",
    opts, ans,
    f"B/C = 150,000/120,000 = {fmt(bcr)}. A ratio above 1.0 means the benefits exceed the costs at the chosen interest rate, so the project is justified. "
    f"The option 0.8 is C/B, the ratio upside down; 0.25 is the net benefit divided by the cost, a different measure.",
    "Engineering Economics, analysis (benefit-cost ratio)", 1))

qs.append(Q(nid("econ"), "econ", "payback period",
    "An investment of $10,000 produces net cash inflows of $2,500 per year. Its simple payback period is:",
    ["2 years", "4 years", "5 years", "10 years"], 1,
    "Simple payback = initial investment/annual net inflow = 10,000/2,500 = 4 years. The measure ignores the time value of money and any cash flows after payback, so it is a screening tool rather than a decision criterion; a discounted payback at any positive interest rate would be longer.",
    "Engineering Economics, analysis (payback period)", 1))

npv = -1000 + 600 / 1.1 + 600 / 1.1**2
qs.append(Q(nid("econ"), "econ", "net present value",
    "A project costs $1,000 today and returns $600 at the end of each of the next two years. At an interest rate of 10%, its net present value is most nearly:",
    *money_options(npv, [-1000 + 600 * 2 / 1.1**2, 200, 600 / 1.1 + 600 / 1.1**2]),
    f"NPV = −1,000 + 600/1.10 + 600/1.10² = −1,000 + 545.45 + 495.87 = {money(npv)}. Positive, so the project earns more than 10%; its rate of return is about 13%. "
    f"The option $200 ignores the time value of money; $1,041 is the present worth of the returns without subtracting the cost; discounting both returns by two years gives the negative figure.",
    "Engineering Economics, analysis (net present value)", 2))

ror = math.sqrt(1210 / 1000) - 1
opts, ans = numeric_options(ror * 100, [21.0, 10.5, 5.0], "%")
qs.append(Q(nid("econ"), "econ", "rate of return",
    "An investment of $1,000 returns a single payment of $1,210 two years later. Its annual rate of return is most nearly:",
    opts, ans,
    f"Solve 1,000(1 + i)² = 1,210: (1 + i)² = 1.21, so 1 + i = 1.10 and i = {fmt(ror*100)}%. "
    f"The option 21% is the total two-year gain, not an annual rate; 10.5% splits the 21% in half, which ignores compounding.",
    "Engineering Economics, analysis (rate of return)", 1))

real = (1.08 / 1.03 - 1) * 100
opts, ans = numeric_options(real, [5.0, 11.0, 2.67], "%")
qs.append(Q(nid("econ"), "econ", "inflation",
    "An investment earns a nominal 8% per year while inflation runs at 3% per year. The real (inflation-adjusted) rate of return is most nearly:",
    opts, ans,
    f"(1 + i_nominal) = (1 + i_real)(1 + f), so i_real = 1.08/1.03 − 1 = {fmt(real)}%. The simple subtraction 8% − 3% = 5% is a close approximation that overstates the real rate slightly. "
    f"The option 11% adds inflation instead of removing it.",
    "Engineering Economics, time value of money (inflation and real interest)", 2))

qs.append(Q(nid("econ"), "econ", "comparing alternatives",
    "Two machines do the same job: one costs more but lasts 6 years, the other costs less but lasts 4 years. The most direct way to compare them is to:",
    ["compute the equivalent uniform annual cost of each over its own life and compare", "compare their initial costs only", "compare their present worths over 4 years, ignoring the sixth-year machine's remaining life", "choose the one with the longer life"], 0,
    "Alternatives with unequal lives are compared on an annual basis: convert each cash-flow series to an equivalent uniform annual cost (EUAC) over its own life, which assumes each is repeated at the same cost. A present-worth comparison would require a common study period, such as 12 years with replacements. "
    "First cost alone ignores operating costs and life; a longer life is only better if its annual cost is lower.",
    "Engineering Economics, analysis (unequal lives, annual cost comparison)", 2))

# ================================================== Properties of Electrical Materials
rho, L, A = 1.72e-8, 100, 1e-6
R = rho * L / A
opts, ans = numeric_options(R, [R / 1000, R * 1000, 0.172], "Ω")
qs.append(Q(nid("materials"), "materials", "resistivity",
    "Copper has a resistivity of 1.72 × 10⁻⁸ Ω·m. The resistance of a copper wire 100 m long with a cross-sectional area of 1.0 mm² is most nearly:",
    opts, ans,
    f"R = ρL/A = (1.72 × 10⁻⁸ Ω·m)(100 m)/(1.0 × 10⁻⁶ m²) = {fmt(R)} Ω. The unit conversion matters: 1 mm² = 10⁻⁶ m². "
    f"The option {fmt(R/1000)} Ω uses mm² as if it were 10⁻³ m²; {fmt(R*1000)} Ω uses 10⁻⁹.",
    "Properties of Electrical Materials, electrical (resistivity and wire resistance)", 1))

sigma = 1 / rho
opts, ans = ["1.72 × 10⁻⁸ S/m", "5.81 × 10⁻⁷ S/m", "5.81 × 10⁷ S/m", "1.72 × 10⁸ S/m"], 2
qs.append(Q(nid("materials"), "materials", "conductivity",
    "A material has a resistivity of 1.72 × 10⁻⁸ Ω·m. Its electrical conductivity is most nearly:",
    opts, ans,
    f"Conductivity is the reciprocal of resistivity: σ = 1/ρ = 1/(1.72 × 10⁻⁸) = {fmt(sigma, sig=3)} S/m = {fmt(sigma/1e7)} × 10⁷ S/m, the value for copper. Only silver conducts better among the metals. "
    f"The option 1.72 × 10⁻⁸ S/m is the resistivity with the wrong unit; 5.81 × 10⁻⁷ S/m has the sign of the exponent wrong; 1.72 × 10⁸ S/m copies the resistivity's digits.",
    "Properties of Electrical Materials, electrical (conductivity)", 1))

qs.append(Q(nid("materials"), "materials", "permittivity",
    "A parallel-plate capacitor with air between its plates has a capacitance of 100 pF. If the gap is completely filled with a dielectric of relative permittivity 3.5, the capacitance becomes most nearly:",
    ["29 pF", "100 pF", "350 pF", "1,225 pF"], 2,
    "C = ε_r ε₀ A/d, so filling the gap multiplies the capacitance by ε_r: 3.5 × 100 pF = 350 pF. The dielectric's molecules polarize in the field and reduce the field inside, so more charge is stored per volt. "
    "29 pF divides instead of multiplying; 1,225 pF squares the factor.",
    "Properties of Electrical Materials, electrical (relative permittivity)", 1))

vbd = 3_000 * 0.5
opts, ans = numeric_options(vbd, [6000.0, 3000.0, 150.0], "V", sig=4)
qs.append(Q(nid("materials"), "materials", "dielectric strength",
    "An insulating film has a dielectric strength of 3 kV/mm. A 0.5 mm thick sheet of it will break down at a voltage of most nearly:",
    opts, ans,
    f"Breakdown occurs when the electric field reaches the dielectric strength: V = E × d = 3 kV/mm × 0.5 mm = {fmt(vbd, sig=4)} V. Dielectric strength is a property of the material; the breakdown voltage scales with thickness. "
    f"The option 6,000 V divides by the thickness instead of multiplying; 3,000 V ignores it.",
    "Properties of Electrical Materials, electrical (dielectric strength and breakdown)", 1))

qs.append(Q(nid("materials"), "materials", "magnetic materials",
    "A material whose relative permeability is in the thousands, and which can be magnetized strongly by a small applied field, is classified as:",
    ["diamagnetic", "paramagnetic", "ferromagnetic", "an insulator"], 2,
    "Ferromagnetic materials such as iron, nickel, cobalt and their alloys have μ_r from hundreds to hundreds of thousands because their magnetic domains align with an applied field. Paramagnetic materials have μ_r just above 1 and diamagnetic materials just below 1 (copper, water), with no useful magnetization. "
    "Electrical insulation says nothing about magnetic behavior: ferrites are both ferrimagnetic and insulating.",
    "Properties of Electrical Materials, electrical (magnetic permeability and classes of materials)", 1))

qs.append(Q(nid("materials"), "materials", "hysteresis",
    "The core of a power transformer should be made of a magnetic material with:",
    ["a narrow hysteresis loop, so that little energy is lost in each magnetization cycle", "a wide hysteresis loop, so that it retains its magnetization", "a high electrical conductivity, so that it carries the current well", "a low permeability, so that the flux is spread out"], 0,
    "The area inside the B-H hysteresis loop is the energy lost as heat each time the core is cycled, 50 or 60 times a second in a transformer, so a soft magnetic material with a narrow loop (silicon steel) is used. The core is also laminated with insulating layers to limit eddy currents, which low electrical conductivity helps. "
    "A wide loop belongs to hard magnetic materials used for permanent magnets.",
    "Properties of Electrical Materials, electrical (soft and hard magnetic materials, hysteresis loss)", 2))

qs.append(Q(nid("materials"), "materials", "semiconductors and temperature",
    "As the temperature of a pure (intrinsic) semiconductor rises, its electrical resistivity:",
    ["decreases, because more electron-hole pairs are thermally generated", "increases, because lattice vibrations scatter the carriers more", "is unchanged, because the carrier concentration is fixed by doping", "drops to zero at a critical temperature"], 0,
    "In an intrinsic semiconductor the number of carriers grows exponentially with temperature as electrons are excited across the band gap, and that growth outweighs the extra scattering, so resistivity falls. Metals behave the opposite way: their carrier count is fixed and scattering increases, so resistivity rises with temperature. "
    "Zero resistance at a critical temperature describes a superconductor.",
    "Properties of Electrical Materials, electrical (temperature dependence of semiconductors versus metals)", 2))

qs.append(Q(nid("materials"), "materials", "superconductivity",
    "A superconductor is characterized by:",
    ["zero electrical resistance below a critical temperature", "very high resistance at low temperatures", "a resistance that is independent of temperature", "conduction by holes only"], 0,
    "Below its critical temperature a superconductor's DC resistance vanishes entirely, so a current in a closed loop persists without loss; it also expels magnetic flux (the Meissner effect). Above the critical temperature, or in a field above the critical field, it behaves as an ordinary conductor. "
    "Practical superconducting magnets, as in MRI machines, use niobium alloys cooled with liquid helium.",
    "Properties of Electrical Materials, electrical (superconductivity)", 1))

qs.append(Q(nid("materials"), "materials", "piezoelectricity",
    "A material that produces a voltage when mechanically stressed, and deforms when a voltage is applied, is called:",
    ["piezoelectric", "ferromagnetic", "thermoelectric", "photovoltaic"], 0,
    "Piezoelectric materials such as quartz and lead zirconate titanate (PZT) have crystal structures without a center of symmetry, so stress displaces their charge centers and produces a voltage; the effect reverses, which makes them useful as both sensors and actuators, from microphones to ultrasound transducers and crystal oscillators. "
    "Thermoelectric materials convert heat flow to voltage; photovoltaic ones convert light.",
    "Properties of Electrical Materials, mechanical (piezoelectric effect)", 1))

dL = 2.0 * 23e-6 * 50
opts, ans = numeric_options(dL * 1000, [0.23, 23.0, 1.15], "mm")
qs.append(Q(nid("materials"), "materials", "thermal expansion",
    "A 2.0 m aluminum busbar has a coefficient of linear thermal expansion of 23 × 10⁻⁶ per °C. When its temperature rises by 50 °C, it lengthens by most nearly:",
    opts, ans,
    f"ΔL = αLΔT = (23 × 10⁻⁶ /°C)(2.0 m)(50 °C) = {fmt(dL)} m = {fmt(dL*1000)} mm. Busbars and long conductors need expansion joints or flexible links for exactly this reason. "
    f"The option 1.15 mm uses a 1 m length; 23 mm misplaces the exponent by a factor of 10.",
    "Properties of Electrical Materials, thermal (linear expansion)", 1))

qs.append(Q(nid("materials"), "materials", "galvanic corrosion",
    "A steel structure in seawater is fitted with blocks of zinc that are electrically connected to it. The zinc:",
    ["corrodes in place of the steel, acting as a sacrificial anode", "is protected by the steel, which corrodes instead", "has no effect, since both metals are immersed in the same electrolyte", "insulates the steel from the seawater"], 0,
    "When two dissimilar metals are electrically connected in an electrolyte, the more active (less noble) metal becomes the anode and corrodes while the more noble metal is protected. Zinc is more active than iron, so it is consumed and the steel is spared; the blocks are replaced periodically. "
    "This is cathodic protection with sacrificial anodes; galvanizing uses the same principle as a coating.",
    "Properties of Electrical Materials, chemical (galvanic corrosion, sacrificial anodes)", 1))

assert len(qs) == 25, len(qs)
write_batch(qs)
