"""Harder, multi-step questions for the areas the figure batches did not touch:
Mathematics (math-034..041), Probability (prob-013..019), Engineering
Economics (econ-016..022), Electrical Materials (materials-013..016),
Electromagnetics (em-015..020), Computer Systems (computer-016..021),
Networks (networks-013..017), Software (software-013..017) and Ethics
(ethics-013, 014). Every number is computed here, never typed.

Run from tools/bank:  python3 core_batch2.py
"""
import cmath
import math

import numpy as np

from common import Q, drop_questions, fmt, money_options, numeric_options, pfmt, write_batch

qs: list[Q] = []
counters = {"math": 33, "prob": 12, "econ": 15, "materials": 12, "em": 14, "computer": 15, "networks": 12, "software": 12, "ethics": 12}


def nid(area: str) -> str:
    counters[area] += 1
    return f"{area}-{counters[area]:03d}"


def dol(x: float) -> str:
    """Whole dollars with a sign in front: $1,234 or −$64."""
    body = f"${abs(x):,.0f}"
    return f"−{body}" if x < 0 else body


def sci(x: float, sig: int = 3) -> str:
    """Scientific notation the way the handbook prints it: 3.30 × 10⁻⁶."""
    exp = int(math.floor(math.log10(abs(x))))
    mant = x / 10 ** exp
    sup = str(exp).replace("-", "⁻").translate(str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹"))
    return f"{mant:.{sig - 1}f} × 10{sup}"


def text_q(area: str, topic: str, stem: str, options: list[str], answer: int, explanation: str, handbook: str, difficulty: int = 2) -> Q:
    return Q(nid(area), area, topic, stem, options, answer, explanation, handbook, difficulty)


# ================================================================ mathematics
# 1. complex arithmetic to polar form
z = (3 + 4j) * (1 - 2j) / (2 + 1j)
mag, ang = abs(z), math.degrees(cmath.phase(z))
wrong_mag = [abs(3 + 4j) * abs(1 - 2j) * abs(2 + 1j), abs((3 + 4j) * (1 - 2j)), abs(3 + 4j) / abs(2 + 1j)]
opts, idx = numeric_options(mag, wrong_mag)
qs.append(Q(nid("math"), "math", "complex arithmetic",
    "The magnitude of z = (3 + j4)(1 − j2)/(2 + j) is most nearly:",
    opts, idx,
    f"Magnitudes multiply and divide, so there is no need to expand: |z| = |3 + j4| × |1 − j2| / |2 + j| = 5 × √5 / √5 = 5. "
    f"Doing it the long way confirms it: (3 + j4)(1 − j2) = 3 − j6 + j4 + 8 = 11 − j2, and (11 − j2)/(2 + j) = (11 − j2)(2 − j)/5 = (22 − j11 − j4 − 2)/5 = 4 − j3, whose magnitude is 5 and angle {fmt(ang)}°. "
    f"The option {fmt(wrong_mag[0])} multiplies all three magnitudes; {fmt(wrong_mag[1])} forgets the division; {fmt(wrong_mag[2])} forgets the second factor.",
    "Mathematics, complex numbers (polar form, products and quotients)", 2))

# 2. 3×3 linear system by matrices (checked: (1, 2, 3) satisfies all three equations)
A = np.array([[2.0, 1.0, -1.0], [1.0, 3.0, 2.0], [3.0, -1.0, 1.0]])
b = np.array([1.0, 13.0, 4.0])
sol = np.linalg.solve(A, b)
assert np.allclose(sol, [1, 2, 3]), sol
detA = float(np.linalg.det(A))
qs.append(Q(nid("math"), "math", "systems of linear equations",
    "The system 2x + y − z = 1, x + 3y + 2z = 13, 3x − y + z = 4 has the solution (x, y, z) =",
    ["(1, 2, 3)", "(2, 1, 3)", "(1, 3, 2)", "(3, 2, 1)"], 0,
    "Eliminate z: adding the first and third equations gives 5x = 5, so x = 1 at once. Then the first equation gives y − z = −1 and the third gives −y + z = 1 (the same line), so use the second: 1 + 3y + 2z = 13, or 3y + 2z = 12. With z = y + 1: 3y + 2y + 2 = 12, so y = 2 and z = 3. "
    f"Check in all three: 2 + 2 − 3 = 1, 1 + 6 + 6 = 13, 3 − 2 + 3 = 4. Cramer's rule gives the same with det(A) = {fmt(detA)}. On the exam, substituting the options into the equations is often faster than solving.",
    "Mathematics, linear algebra (solving systems, Cramer's rule)", 2))

# 3. first-order linear ODE with initial condition
# y' + 2y = 4, y(0) = 1 → y = 2 − e^(−2t); y(1) = 2 − e^−2
y1 = 2 - math.exp(-2)
qs.append(Q(nid("math"), "math", "first-order linear ODE",
    "The solution of y′ + 2y = 4 with y(0) = 1, evaluated at t = 1, is most nearly:",
    *numeric_options(y1, [2 + math.exp(-2), 1 + 2 * math.exp(-2), 4 - 3 * math.exp(-2)]),
    f"The homogeneous solution is Ce^(−2t) and a constant particular solution satisfies 2y_p = 4, so y_p = 2. The general solution is y = 2 + Ce^(−2t); y(0) = 1 gives C = −1, so y = 2 − e^(−2t), which rises from 1 toward the steady value 2. At t = 1: y = 2 − e^(−2) = 2 − 0.1353 = {fmt(y1)}. "
    f"The option {fmt(2 + math.exp(-2))} has the sign of C wrong and would start at 3; {fmt(4 - 3 * math.exp(-2))} uses the particular solution 4 (forgetting the coefficient 2).",
    "Mathematics, differential equations (first-order linear, integrating factor)", 2))

# 4. second-order ODE, repeated root
# y'' + 4y' + 4y = 0, y(0)=1, y'(0)=0 → y = (1 + 2t)e^(−2t); y(1) = 3e^−2
y1b = 3 * math.exp(-2)
qs.append(Q(nid("math"), "math", "second-order ODE, repeated roots",
    "For y″ + 4y′ + 4y = 0 with y(0) = 1 and y′(0) = 0, the value of y(1) is most nearly:",
    *numeric_options(y1b, [math.exp(-2), 2 * math.exp(-2), math.exp(-4)]),
    f"The characteristic equation r² + 4r + 4 = (r + 2)² = 0 has the repeated root r = −2, so y = (C₁ + C₂t)e^(−2t). y(0) = 1 gives C₁ = 1; y′ = (C₂ − 2C₁ − 2C₂t)e^(−2t), and y′(0) = 0 gives C₂ = 2. So y = (1 + 2t)e^(−2t) and y(1) = 3e^(−2) = {fmt(y1b)}. "
    f"This is the critically damped case. The option {fmt(math.exp(-2))} forgets the t e^(−2t) term that a repeated root requires; {fmt(math.exp(-4))} uses e^(−4t).",
    "Mathematics, differential equations (second-order homogeneous, repeated roots)", 2))

# 5. divergence at a point
# F = (x²y, yz, z²): div = 2xy + z + 2z = 2xy + 3z at (1,2,3) = 4 + 9 = 13
divF = 2 * 1 * 2 + 3 * 3
qs.append(Q(nid("math"), "math", "divergence",
    "For the vector field F = x²y i + yz j + z² k, the divergence ∇·F at the point (1, 2, 3) is:",
    *numeric_options(divF, [2 * 1 * 2 + 3 + 2 * 3 - 3, 1 * 2 + 2 * 3 + 9, 2 * 2 + 3]),
    "Divergence is the sum of the partial derivatives of each component with respect to its own variable: ∂(x²y)/∂x + ∂(yz)/∂y + ∂(z²)/∂z = 2xy + z + 2z = 2xy + 3z. At (1, 2, 3): 2(1)(2) + 3(3) = 4 + 9 = 13. "
    "A positive divergence means the point is a net source of the field. The option 7 forgets the z from the middle term; 17 adds the component values themselves instead of differentiating.",
    "Mathematics, vector calculus (divergence)", 2))

# 6. integration by parts
# ∫0^{π/2} x cos x dx = [x sin x + cos x]_0^{π/2} = π/2 − 1
val = math.pi / 2 - 1
qs.append(Q(nid("math"), "math", "integration by parts",
    "The value of ∫₀^{π/2} x cos x dx is most nearly:",
    *numeric_options(val, [math.pi / 2, 1, math.pi / 2 + 1]),
    f"Integrate by parts with u = x and dv = cos x dx, so du = dx and v = sin x: ∫ x cos x dx = x sin x − ∫ sin x dx = x sin x + cos x. Between 0 and π/2: (π/2 × 1 + 0) − (0 + 1) = π/2 − 1 = {fmt(val)}. "
    f"The option {fmt(math.pi / 2)} drops the −∫ v du term; {fmt(math.pi / 2 + 1)} has its sign wrong (cos 0 = 1 is subtracted, not added).",
    "Mathematics, integral calculus (integration by parts)", 2))

# 7. distance from a point to a plane
# plane 2x − y + 2z = 5, point (3, 1, −2): |6 − 1 − 4 − 5| / 3 = 4/3
d = abs(2 * 3 - 1 + 2 * (-2) - 5) / math.sqrt(4 + 1 + 4)
qs.append(Q(nid("math"), "math", "distance to a plane",
    "The distance from the point (3, 1, −2) to the plane 2x − y + 2z = 5 is most nearly:",
    *numeric_options(d, [4, 4 / 9, 1 / 3]),
    f"For a plane ax + by + cz = d₀ and a point (x₀, y₀, z₀), the distance is |ax₀ + by₀ + cz₀ − d₀|/√(a² + b² + c²). Here the numerator is |6 − 1 − 4 − 5| = 4 and the normal has length √(4 + 1 + 4) = 3, so the distance is 4/3 = {fmt(d)}. "
    "The option 4 forgets to divide by the length of the normal vector; 4/9 divides by its squared length.",
    "Mathematics, analytic geometry (planes, distance from a point)", 2))

# 8. inverse Laplace with partial fractions
# F(s) = 1/(s(s+3)) → f(t) = (1 − e^{−3t})/3; f(1)
f1 = (1 - math.exp(-3)) / 3
qs.append(Q(nid("math"), "math", "inverse Laplace transform",
    "The inverse Laplace transform of F(s) = 1/[s(s + 3)], evaluated at t = 1, is most nearly:",
    *numeric_options(f1, [1 - math.exp(-3), math.exp(-3) / 3, (1 - math.exp(-1)) / 3]),
    f"Partial fractions: 1/[s(s + 3)] = (1/3)/s − (1/3)/(s + 3). Term by term, f(t) = (1/3)(1 − e^(−3t)) u(t): a step response rising to the final value 1/3 with time constant 1/3 s. At t = 1: (1 − e^(−3))/3 = (1 − 0.0498)/3 = {fmt(f1)}. "
    f"The final-value theorem checks the limit: lim s·F(s) as s → 0 = 1/3. The option {fmt(1 - math.exp(-3))} forgets the 1/3 from the partial fractions; {fmt(math.exp(-3) / 3)} keeps only the decaying term.",
    "Mathematics, Laplace transforms (partial fractions, inverse transform)", 2))

# ================================================================ probability
# 1. Bayes with a diagnostic test
prev, sens, spec = 0.02, 0.95, 0.90
p_pos = prev * sens + (1 - prev) * (1 - spec)
ppv = prev * sens / p_pos
qs.append(Q(nid("prob"), "prob", "Bayes' theorem",
    "2% of the boards from a line are faulty. A test flags 95% of faulty boards and wrongly flags 10% of good ones. A board is flagged. The probability that it is faulty is most nearly:",
    *numeric_options(ppv, [sens, prev * sens, 1 - spec]),
    f"Bayes' theorem: P(faulty | flagged) = P(flagged | faulty) P(faulty) / P(flagged). The numerator is 0.95 × 0.02 = {fmt(prev * sens)}. The denominator counts both ways of being flagged: 0.95 × 0.02 + 0.10 × 0.98 = {fmt(prev * sens)} + {fmt((1 - prev) * (1 - spec))} = {fmt(p_pos)}. So the probability is {fmt(prev * sens)}/{fmt(p_pos)} = {fmt(ppv)}. "
    "Most flagged boards are good ones, because good boards are so much more common than faulty ones; a 10% false-alarm rate on 98% of the boards outweighs a 95% hit rate on 2%. The option 0.95 confuses the sensitivity with the answer.",
    "Probability and Statistics, conditional probability (Bayes' theorem)", 3))

# 2. binomial: at least two of five
p = 0.1
p0 = (1 - p) ** 5
p1 = 5 * p * (1 - p) ** 4
atleast2 = 1 - p0 - p1
qs.append(Q(nid("prob"), "prob", "binomial distribution",
    "Each capacitor in a batch is defective with probability 0.1, independently. In a sample of five, the probability that at least two are defective is most nearly:",
    *numeric_options(atleast2, [1 - p0, 10 * p ** 2 * (1 - p) ** 3, p1]),
    f"At least two means everything except zero or one defective. P(0) = 0.9⁵ = {fmt(p0)} and P(1) = 5 × 0.1 × 0.9⁴ = {fmt(p1)}, so P(≥ 2) = 1 − {fmt(p0)} − {fmt(p1)} = {fmt(atleast2)}. "
    f"The option {fmt(10 * p ** 2 * (1 - p) ** 3)} is P(exactly 2); {fmt(1 - p0)} is P(at least 1), forgetting to remove the one-defective case.",
    "Probability and Statistics, binomial distribution", 2))

# 3. normal distribution tail
mu, sigma, xv = 70, 8, 80
zscore = (xv - mu) / sigma
from math import erf, sqrt
def Phi(zq: float) -> float:
    return 0.5 * (1 + erf(zq / sqrt(2)))
tail = 1 - Phi(zscore)
qs.append(Q(nid("prob"), "prob", "normal distribution",
    "Exam scores are normally distributed with mean 70 and standard deviation 8. The fraction of candidates scoring above 80 is most nearly:",
    *numeric_options(tail, [Phi(zscore), 1 - Phi(10 / 64), 0.5 - tail]),
    f"Standardise: z = (80 − 70)/8 = {fmt(zscore)}. The table gives Φ({fmt(zscore)}) = {fmt(Phi(zscore), '', 4)}, the fraction below 80, so the fraction above is 1 − {fmt(Phi(zscore), '', 4)} = {fmt(tail)}, about {fmt(tail * 100)}%. "
    f"The option {fmt(Phi(zscore))} is the fraction below 80; {fmt(1 - Phi(10 / 64))} divides by the variance instead of the standard deviation.",
    "Probability and Statistics, normal distribution (z-scores, tail probabilities)", 2))

# 4. expected value and variance of a discrete distribution
vals = np.array([0, 1, 2, 3])
probs = np.array([0.5, 0.2, 0.2, 0.1])
mean = float((vals * probs).sum())
var = float(((vals - mean) ** 2 * probs).sum())
qs.append(Q(nid("prob"), "prob", "expected value and variance",
    "A discrete random variable takes the values 0, 1, 2 and 3 with probabilities 0.5, 0.2, 0.2 and 0.1. Its variance is most nearly:",
    *numeric_options(var, [mean, float((vals ** 2 * probs).sum()), math.sqrt(var)]),
    f"The mean is E[X] = 0(0.5) + 1(0.2) + 2(0.2) + 3(0.1) = {fmt(mean)}. Then E[X²] = 0 + 0.2 + 0.8 + 0.9 = {fmt(float((vals ** 2 * probs).sum()))}, and Var(X) = E[X²] − (E[X])² = {fmt(float((vals ** 2 * probs).sum()))} − {fmt(mean ** 2)} = {fmt(var)}. "
    f"The option {fmt(float((vals ** 2 * probs).sum()))} is E[X²] without subtracting the squared mean; {fmt(math.sqrt(var))} is the standard deviation.",
    "Probability and Statistics, expected value and variance of a discrete distribution", 2))

# 5. sample variance
data = np.array([12.0, 15.0, 11.0, 18.0, 14.0])
s2 = float(data.var(ddof=1))
pop = float(data.var(ddof=0))
qs.append(Q(nid("prob"), "prob", "sample statistics",
    "Five measurements of a resistor read 12, 15, 11, 18 and 14 Ω. The sample variance is most nearly:",
    *numeric_options(s2, [pop, math.sqrt(s2), float(((data - data.mean()) ** 2).sum())], "Ω²"),
    f"The sample mean is (12 + 15 + 11 + 18 + 14)/5 = {fmt(float(data.mean()))} Ω. The squared deviations are 4, 1, 9, 16 and 0, which sum to 30. A sample variance divides by n − 1 = 4: s² = 30/4 = {fmt(s2)} Ω². "
    f"Dividing by n = 5 gives the population variance {fmt(pop)} Ω², which is only right when the five values are the whole population; {fmt(math.sqrt(s2))} Ω is the sample standard deviation, not the variance.",
    "Probability and Statistics, sample mean and variance", 2))

# 6. Poisson in a shorter interval
lam_hr = 3.0
lam_20 = lam_hr / 3
p0_20 = math.exp(-lam_20)
qs.append(Q(nid("prob"), "prob", "Poisson distribution",
    "Calls arrive at a help desk as a Poisson process at 3 per hour. The probability of no calls in a 20-minute span is most nearly:",
    *numeric_options(p0_20, [math.exp(-3), 1 - math.exp(-1), math.exp(-2)]),
    f"Scale the rate to the interval: 3 per hour is 1 per 20 minutes, so λ = 1 for the span. P(0) = e^(−λ) λ⁰/0! = e^(−1) = {fmt(p0_20)}. "
    f"The option {fmt(math.exp(-3))} uses the hourly rate without rescaling; {fmt(1 - math.exp(-1))} is the probability of at least one call; {fmt(math.exp(-2))} is P(0) for a 40-minute span. With λ = 1, P(exactly 1) happens to equal P(0), both e^(−1).",
    "Probability and Statistics, Poisson distribution", 2))

# 7. confidence interval for a mean, large sample
n, s, zc = 36, 4.2, 1.96
half = zc * s / math.sqrt(n)
qs.append(Q(nid("prob"), "prob", "confidence intervals",
    "A sample of 36 resistors has a mean of 99.4 Ω and a sample standard deviation of 4.2 Ω. The half-width of a 95% confidence interval for the mean resistance is most nearly:",
    *numeric_options(half, [zc * s, zc * s / n, 1.645 * s / math.sqrt(n)], "Ω"),
    f"For a large sample the interval is x̄ ± z σ/√n with z = 1.96 for 95%: 1.96 × 4.2/√36 = 1.96 × 0.7 = {fmt(half)} Ω, so the mean lies in 99.4 ± {fmt(half)} Ω with 95% confidence. "
    f"The option {fmt(zc * s)} Ω forgets to divide by √n; {fmt(zc * s / n)} Ω divides by n instead of √n; {fmt(1.645 * s / math.sqrt(n))} Ω uses z = 1.645, the 90% value.",
    "Probability and Statistics, confidence intervals for the mean", 2))

# ================================================================ engineering economics
def PA(i: float, n: int) -> float:
    return (1 - (1 + i) ** -n) / i

def AP(i: float, n: int) -> float:
    return 1 / PA(i, n)

def PF(i: float, n: int) -> float:
    return (1 + i) ** -n

def AF(i: float, n: int) -> float:
    return i / ((1 + i) ** n - 1)

def PG(i: float, n: int) -> float:
    return ((1 + i) ** n - 1 - n * i) / (i * i * (1 + i) ** n)

# 1. NPV
cost, annual, i, n = 10000, 3000, 0.08, 5
npv = -cost + annual * PA(i, n)
qs.append(Q(nid("econ"), "econ", "net present value",
    "A test fixture costs $10,000 and saves $3,000 a year for five years with no salvage value. At 8% per year, its net present value is most nearly:",
    *money_options(npv, [annual * n - cost, -cost + annual * PA(0.08, 4), -cost + annual * 5 * PF(0.08, 5)]),
    f"NPV = −10,000 + 3,000 (P/A, 8%, 5). The factor is (1 − 1.08⁻⁵)/0.08 = {fmt(PA(i, n), '', 4)}, so NPV = −10,000 + 3,000 × {fmt(PA(i, n), '', 4)} = −10,000 + {dol(annual * PA(i, n))} = {dol(npv)}. Positive, so the fixture pays for itself at 8%. "
    f"The option {dol(annual * n - cost)} ignores the time value of money; {dol(-cost + annual * PA(0.08, 4))} uses four years, and {dol(-cost + annual * 5 * PF(0.08, 5))} discounts all five savings as if they arrived together in year 5.",
    "Engineering Economics, present worth (P/A factor, net present value)", 2))

# 2. equivalent uniform annual cost with salvage
P, S, i2, n2 = 50000, 10000, 0.10, 8
euac = P * AP(i2, n2) - S * AF(i2, n2)
qs.append(Q(nid("econ"), "econ", "equivalent uniform annual cost",
    "A machine costs $50,000, lasts 8 years and is then sold for $10,000. At 10% per year, its equivalent uniform annual cost (capital recovery) is most nearly:",
    *money_options(euac, [P * AP(i2, n2), (P - S) / n2, (P - S) * AP(i2, n2)]),
    f"Capital recovery: EUAC = P (A/P, 10%, 8) − S (A/F, 10%, 8). (A/P, 10%, 8) = {fmt(AP(i2, n2), '', 4)} and (A/F, 10%, 8) = {fmt(AF(i2, n2), '', 4)}, so EUAC = 50,000 × {fmt(AP(i2, n2), '', 4)} − 10,000 × {fmt(AF(i2, n2), '', 4)} = {dol(P * AP(i2, n2))} − {dol(S * AF(i2, n2))} = {dol(euac)} a year. "
    f"The same answer comes from (P − S)(A/P) + S·i = 40,000 × {fmt(AP(i2, n2), '', 4)} + 1,000. The option {dol(P * AP(i2, n2))} ignores the salvage; {dol((P - S) / n2)} ignores interest; {dol((P - S) * AP(i2, n2))} forgets that the salvage value still ties up capital.",
    "Engineering Economics, capital recovery (A/P and A/F factors, salvage value)", 3))

# 3. double-declining balance book value
cost3, life3, yrs = 20000, 5, 3
rate = 2 / life3
bv = cost3 * (1 - rate) ** yrs
sl_bv = cost3 - yrs * cost3 / life3
qs.append(Q(nid("econ"), "econ", "depreciation",
    "Equipment costing $20,000 with a 5-year life is depreciated by the double-declining-balance method. Its book value at the end of year 3 is most nearly:",
    *money_options(bv, [sl_bv, cost3 * (1 - rate) ** 2, cost3 * rate * yrs]),
    f"The double-declining rate is 2/n = 40% of the remaining book value each year: 20,000 → 12,000 → 7,200 → 4,320. In one step, BV₃ = 20,000 × 0.6³ = ${fmt(bv)}. "
    f"Straight-line would give 20,000 − 3 × 4,000 = ${fmt(sl_bv)}; ${fmt(cost3 * (1 - rate) ** 2)} is the value after two years; ${fmt(cost3 * rate * yrs)} applies 40% of the cost each year, which is what declining balance does not do.",
    "Engineering Economics, depreciation (declining balance, book value)", 2))

# 4. breakeven and profit
fixed, price, variable, units = 50000, 25, 15, 8000
be = fixed / (price - variable)
profit = (price - variable) * units - fixed
qs.append(Q(nid("econ"), "econ", "breakeven analysis",
    "A product has fixed costs of $50,000 a year, a variable cost of $15 a unit and sells for $25. The annual profit at 8,000 units is most nearly:",
    *money_options(profit, [price * units - fixed, (price - variable) * units, units * price - variable * units - fixed - be]),
    f"Each unit contributes 25 − 15 = $10 toward fixed costs, so breakeven is 50,000/10 = {fmt(be)} units. At 8,000 units the contribution is 8,000 × 10 = $80,000, and the profit is 80,000 − 50,000 = ${fmt(profit)}. "
    f"The option ${fmt((price - variable) * units)} forgets the fixed costs; ${fmt(price * units - fixed)} forgets the variable costs.",
    "Engineering Economics, breakeven analysis", 2))

# 5. arithmetic gradient present worth
base, G, i5, n5 = 2000, 500, 0.06, 5
pw = base * PA(i5, n5) + G * PG(i5, n5)
qs.append(Q(nid("econ"), "econ", "arithmetic gradient",
    "Maintenance on a transformer is expected to cost $2,000 the first year and rise by $500 each year for five years. At 6% per year, the present worth of the maintenance is most nearly:",
    *money_options(pw, [base * PA(i5, n5), (base * 5 + G * 10), base * PA(i5, n5) + G * PA(i5, n5)]),
    f"Split the series into a uniform part and a gradient part: PW = 2,000 (P/A, 6%, 5) + 500 (P/G, 6%, 5) = 2,000 × {fmt(PA(i5, n5), '', 4)} + 500 × {fmt(PG(i5, n5), '', 4)} = {dol(base * PA(i5, n5))} + {dol(G * PG(i5, n5))} = {dol(pw)}. "
    f"Remember that the gradient starts in year 2 (the first-year cost is the base). The option {dol(base * PA(i5, n5))} ignores the increases; {dol(base * 5 + G * 10)} ignores interest; {dol(base * PA(i5, n5) + G * PA(i5, n5))} treats the $500 as a uniform series instead of a growing one.",
    "Engineering Economics, arithmetic gradient series (P/G factor)", 3))

# 6. comparing alternatives by annual cost
# A: $30,000, 6 years, $4,000/yr; B: $45,000, 10 years, $2,500/yr; i = 8%
A1, nA, oA = 30000, 6, 4000
B1, nB, oB = 45000, 10, 2500
i6 = 0.08
eA = A1 * AP(i6, nA) + oA
eB = B1 * AP(i6, nB) + oB
qs.append(Q(nid("econ"), "econ", "comparing alternatives",
    "Pump A costs $30,000, lasts 6 years and costs $4,000 a year to run. Pump B costs $45,000, lasts 10 years and costs $2,500 a year to run. Neither has salvage value. At 8% per year, which should be chosen, and by how much per year?",
    [f"A, cheaper by about ${fmt(abs(eA - eB))} a year", f"B, cheaper by about ${fmt(abs(eA - eB))} a year",
     f"A, cheaper by about ${fmt(abs((A1 / nA + oA) - (B1 / nB + oB)))} a year", "They cost the same within $100 a year"],
    1 if eB < eA else 0,
    f"Different lives call for annual-cost comparison. EUAC_A = 30,000 (A/P, 8%, 6) + 4,000 = 30,000 × {fmt(AP(i6, nA), '', 4)} + 4,000 = {dol(eA)}. EUAC_B = 45,000 (A/P, 8%, 10) + 2,500 = 45,000 × {fmt(AP(i6, nB), '', 4)} + 2,500 = {dol(eB)}. "
    f"B is cheaper by about ${fmt(abs(eA - eB))} a year. Comparing present worths over 6 and 10 years directly would be wrong, since the study periods differ; the option with ${fmt(abs((A1 / nA + oA) - (B1 / nB + oB)))} ignores interest by dividing the cost by the life.",
    "Engineering Economics, comparing alternatives with unequal lives (annual cost)", 3))

# 7. discounted payback
flows = [-20000, 6000, 6000, 6000, 6000, 6000]
i7 = 0.10
cum = 0.0
pay = None
for t, cf in enumerate(flows):
    prev_cum = cum
    cum += cf * PF(i7, t)
    if pay is None and cum >= 0 and t > 0:
        pay = (t - 1) + (-prev_cum) / (cf * PF(i7, t))
simple = 20000 / 6000
qs.append(Q(nid("econ"), "econ", "payback period",
    "A project costs $20,000 and returns $6,000 at the end of each year for five years. At 10% per year, its discounted payback period is most nearly:",
    *numeric_options(pay, [simple, 5, pay - 1], "years", 3),
    f"Discount each return: 6,000 × 0.9091 = 5,455 (year 1), 4,959 (year 2), 4,508 (year 3), 4,098 (year 4). The cumulative discounted returns are 5,455, 10,413, 14,921 and 19,019 after four years, still short of 20,000; year 5 adds 3,726. The shortfall of 981 is covered {fmt(pay - 4, '', 2)} of the way through year 5, so the discounted payback is {fmt(pay)} years. "
    f"The simple payback, 20,000/6,000 = {fmt(simple)} years, ignores interest and is always shorter.",
    "Engineering Economics, payback period (discounted)", 2))

# ================================================================ electrical materials
# 1. resistance of a wire from resistivity
rho_cu = 1.72e-8
L, dia = 150.0, 2.05e-3
area = math.pi * (dia / 2) ** 2
R = rho_cu * L / area
qs.append(Q(nid("materials"), "materials", "resistivity",
    "A copper conductor (ρ = 1.72 × 10⁻⁸ Ω·m) is 150 m long and 2.05 mm in diameter. Its resistance at 20 °C is most nearly:",
    *numeric_options(R, [rho_cu * L / (math.pi * dia ** 2), rho_cu * L / (dia / 2) ** 2, R * 2], "Ω"),
    f"R = ρL/A with A = πd²/4 = π(2.05 × 10⁻³)²/4 = {sci(area)} m². So R = 1.72 × 10⁻⁸ × 150/({sci(area)}) = {fmt(R)} Ω. "
    f"The option {fmt(rho_cu * L / (math.pi * dia ** 2))} Ω uses πd² instead of πd²/4 (radius and diameter confused); {fmt(R * 2)} Ω would be the round-trip resistance of a two-wire line of this length.",
    "Properties of Electrical Materials, resistivity and conductor resistance", 2))

# 2. temperature coefficient
R20, alpha, T = 100.0, 0.00393, 75.0
RT = R20 * (1 + alpha * (T - 20))
qs.append(Q(nid("materials"), "materials", "resistance and temperature",
    "A copper winding measures 100 Ω at 20 °C. With α = 0.00393 per °C, its resistance at 75 °C is most nearly:",
    *numeric_options(RT, [R20 * (1 + alpha * T), R20 * (1 - alpha * (T - 20)), R20 * alpha * (T - 20)], "Ω"),
    f"R_T = R₂₀[1 + α(T − 20)] = 100 × [1 + 0.00393 × 55] = 100 × {fmt(1 + alpha * 55, '', 4)} = {fmt(RT)} Ω. "
    f"The rise is {fmt(RT - R20)} Ω, about {fmt((RT / R20 - 1) * 100)}%, which is why a motor's winding resistance is measured hot for loss calculations. The option {fmt(R20 * (1 + alpha * T))} Ω measures the rise from 0 °C instead of from the 20 °C reference.",
    "Properties of Electrical Materials, temperature dependence of resistance", 2))

# 3. energy density in a dielectric
eps0 = 8.854e-12
er, E = 4.0, 2e6
w = 0.5 * er * eps0 * E ** 2
qs.append(Q(nid("materials"), "materials", "dielectrics",
    "A dielectric with relative permittivity 4 is stressed at 2 MV/m. The electric energy stored per cubic metre is most nearly:",
    *numeric_options(w, [0.5 * eps0 * E ** 2, er * eps0 * E ** 2, 0.5 * 2 * eps0 * E ** 2], "J/m³"),
    f"Energy density w = ½εE² = ½ × 4 × 8.854 × 10⁻¹² × (2 × 10⁶)² = ½ × 3.54 × 10⁻¹¹ × 4 × 10¹² = {fmt(w)} J/m³. "
    f"The option {fmt(0.5 * eps0 * E ** 2)} J/m³ forgets the relative permittivity; {fmt(er * eps0 * E ** 2)} J/m³ forgets the ½ (it is the energy density of the D·E product, not of the field).",
    "Properties of Electrical Materials, dielectrics (permittivity, energy density)", 2))

# 4. drift velocity
n_cu = 8.5e28
q_e = 1.602e-19
I, dia2 = 10.0, 2.05e-3
A2 = math.pi * (dia2 / 2) ** 2
vd = I / (n_cu * q_e * A2)
qs.append(Q(nid("materials"), "materials", "conduction in metals",
    "A copper wire 2.05 mm in diameter carries 10 A. Copper has 8.5 × 10²⁸ free electrons per m³. The electron drift velocity is most nearly:",
    *numeric_options(vd * 1e3, [vd * 4e3, vd * 1e6, vd * 1e3 / 10], "mm/s"),
    f"I = nqAv_d, so v_d = I/(nqA). The area is π(1.025 × 10⁻³)² = {sci(A2)} m², and nqA = 8.5 × 10²⁸ × 1.602 × 10⁻¹⁹ × {sci(A2)} = {fmt(n_cu * q_e * A2)} C/m. So v_d = 10/{fmt(n_cu * q_e * A2)} = {sci(vd)} m/s = {fmt(vd * 1e3)} mm/s. "
    f"Electrons drift at less than a millimetre per second even at a hefty current; the signal travels at nearly the speed of light because the field, not the electrons, carries it. The option {fmt(vd * 4e3)} mm/s divides the diameter by two twice (an area four times too small); {fmt(vd * 1e6)} mm/s slips a factor of 10³ in the units.",
    "Properties of Electrical Materials, conduction (carrier density, drift velocity)", 3))

# ================================================================ electromagnetics
mu0 = 4 * math.pi * 1e-7
# 1. force between parallel conductors
I1, I2, dsep = 200.0, 200.0, 0.05
F_per_m = mu0 * I1 * I2 / (2 * math.pi * dsep)
qs.append(Q(nid("em"), "em", "force between conductors",
    "Two long parallel bus bars 5 cm apart each carry 200 A in opposite directions. The force per metre on each bar is most nearly:",
    [f"{fmt(F_per_m)} N/m, attracting", f"{fmt(F_per_m)} N/m, repelling", f"{fmt(F_per_m * 2 * math.pi)} N/m, repelling", f"{fmt(F_per_m / 100)} N/m, attracting"], 1,
    f"Each bar sits in the other's field B = μ₀I/(2πd), so the force per unit length is F/ℓ = μ₀I₁I₂/(2πd) = 4π × 10⁻⁷ × 200 × 200/(2π × 0.05) = {fmt(F_per_m)} N/m. Opposite currents repel (parallel currents attract). "
    f"The option {fmt(F_per_m * 2 * math.pi)} N/m drops the 2π; the small option mixes up centimetres and metres. Fault currents of tens of kiloamps make these forces large enough to bend bus bars, which is why they are braced.",
    "Electromagnetics, magnetic force on a current-carrying conductor", 2))

# 2. coaxial capacitance per metre
a_r, b_r, er2 = 0.5e-3, 1.75e-3, 2.3
Cpm = 2 * math.pi * er2 * eps0 / math.log(b_r / a_r)
qs.append(Q(nid("em"), "em", "coaxial capacitance",
    "A coaxial cable has an inner conductor of radius 0.5 mm, an outer conductor of inner radius 1.75 mm, and polyethylene insulation (ε_r = 2.3). Its capacitance per metre is most nearly:",
    *numeric_options(Cpm * 1e12, [2 * math.pi * eps0 / math.log(b_r / a_r) * 1e12, Cpm * 1e12 * math.log(b_r / a_r), er2 * eps0 / math.log(b_r / a_r) * 1e12], "pF/m"),
    f"For a coaxial geometry C′ = 2πε/ln(b/a). With ε = 2.3 × 8.854 × 10⁻¹² = {sci(er2 * eps0)} F/m and ln(1.75/0.5) = ln 3.5 = {fmt(math.log(b_r / a_r), '', 3)}: C′ = 2π × {sci(er2 * eps0)}/{fmt(math.log(b_r / a_r), '', 3)} = {sci(Cpm)} F/m = {fmt(Cpm * 1e12)} pF/m, close to the 100 pF/m of RG-58. "
    f"The option {fmt(2 * math.pi * eps0 / math.log(b_r / a_r) * 1e12)} pF/m forgets the dielectric; {fmt(Cpm * 1e12 * math.log(b_r / a_r))} pF/m multiplies by the logarithm instead of dividing.",
    "Electromagnetics, capacitance of a coaxial line", 2))

# 3. Faraday's law, sinusoidal flux
N, Acoil, B0, w = 100, 0.02, 0.5, 377.0
emf_pk = N * Acoil * B0 * w
qs.append(Q(nid("em"), "em", "Faraday's law",
    "A 100-turn coil of area 0.02 m² sits in a uniform field B(t) = 0.5 sin(377t) T normal to its plane. The peak EMF induced in the coil is most nearly:",
    *numeric_options(emf_pk, [Acoil * B0 * w, N * Acoil * B0, N * Acoil * B0 * 60], "V"),
    f"Faraday's law: e = −N dΦ/dt with Φ = BA = 0.5 × 0.02 sin(377t) = 0.01 sin(377t) Wb. Differentiating gives dΦ/dt = 0.01 × 377 cos(377t), so the peak EMF is N × 0.01 × 377 = 100 × 3.77 = {fmt(emf_pk)} V. "
    f"The EMF is a cosine: it peaks when the flux is changing fastest, as the flux crosses zero. The option {fmt(Acoil * B0 * w)} V forgets the turns; {fmt(N * Acoil * B0)} V forgets to differentiate; {fmt(N * Acoil * B0 * 60)} V uses the frequency in hertz instead of radians per second.",
    "Electromagnetics, Faraday's law (induced EMF, sinusoidal flux)", 2))

# 4. plane wave power density
eta0 = 376.73
E0 = 10.0
H0 = E0 / eta0
Sav = E0 ** 2 / (2 * eta0)
qs.append(Q(nid("em"), "em", "plane waves",
    "A uniform plane wave in free space has a peak electric field of 10 V/m. The time-average power density it carries is most nearly:",
    *numeric_options(Sav * 1e3, [E0 ** 2 / eta0 * 1e3, E0 * H0 * 1e3 * 2, E0 ** 2 / (2 * 120) * 1e3], "mW/m²"),
    f"In free space the magnetic field is H₀ = E₀/η₀ = 10/377 = {fmt(H0 * 1e3)} mA/m, and the average Poynting vector of a sinusoidal wave is S_av = ½E₀H₀ = E₀²/(2η₀) = 100/(2 × 377) = {fmt(Sav)} W/m² = {fmt(Sav * 1e3)} mW/m². "
    f"The option {fmt(E0 ** 2 / eta0 * 1e3)} mW/m² forgets the ½ that the time average of a sinusoid brings (it would be right for rms values); {fmt(E0 ** 2 / (2 * 120) * 1e3)} mW/m² uses 120 instead of 120π for the impedance.",
    "Electromagnetics, plane waves (intrinsic impedance, Poynting vector)", 2))

# 5. short-circuited stub input impedance
Z0, length = 50.0, 1 / 8
Zin = complex(0, Z0 * math.tan(2 * math.pi * length))
qs.append(Q(nid("em"), "em", "transmission line stubs",
    "A lossless 50 Ω line one-eighth of a wavelength long is short-circuited at its far end. Its input impedance is:",
    ["j50 Ω (inductive)", "−j50 Ω (capacitive)", "0 Ω", "50 Ω (resistive)"], 0,
    "A short-circuited lossless line has Z_in = jZ₀ tan(βℓ). For ℓ = λ/8, βℓ = (2π/λ)(λ/8) = π/4 and tan(π/4) = 1, so Z_in = j50 Ω: a pure inductive reactance, equal in size to the characteristic impedance. "
    "A shorted stub shorter than λ/4 always looks inductive; between λ/4 and λ/2 it looks capacitive; at exactly λ/4 it is an open circuit. An open-circuited λ/8 stub would give −j50 Ω. Such stubs replace lumped inductors and capacitors in matching networks at microwave frequencies.",
    "Electromagnetics, transmission lines (input impedance of a shorted stub)", 2))

# 6. magnetic circuit
Nt, Im, lcore, Acore, mur = 200, 2.0, 0.40, 4e-4, 2000
Rel = lcore / (mur * mu0 * Acore)
flux = Nt * Im / Rel
Bcore = flux / Acore
qs.append(Q(nid("em"), "em", "magnetic circuits",
    "A 200-turn coil carries 2 A around an iron core (μ_r = 2000) of mean length 40 cm and cross-section 4 cm², with no air gap. The flux density in the core is most nearly:",
    *numeric_options(Bcore, [Bcore / mur, Bcore * Acore * 1e4, Nt * Im / lcore], "T"),
    f"The magnetomotive force is NI = 400 A·t and the reluctance is ℜ = ℓ/(μ_r μ₀ A) = 0.40/(2000 × 4π × 10⁻⁷ × 4 × 10⁻⁴) = {fmt(Rel)} A·t/Wb. The flux is Φ = NI/ℜ = 400/{fmt(Rel)} = {fmt(flux * 1e3)} mWb, and B = Φ/A = {fmt(flux * 1e3)} × 10⁻³/(4 × 10⁻⁴) = {fmt(Bcore)} T. "
    f"Equivalently B = μ_r μ₀ NI/ℓ = μ_r μ₀ H with H = NI/ℓ = {fmt(Nt * Im / lcore)} A/m. The option {fmt(Nt * Im / lcore)} is H, not B; {fmt(Bcore / mur)} T forgets the iron's permeability. At 2.5 T the iron would in fact be saturated, which is the point of checking B.",
    "Electromagnetics, magnetic circuits (reluctance, flux, flux density)", 3))

# ================================================================ computer systems
# 1. set-associative cache address fields
cache_bytes, block, ways, addr_bits = 64 * 1024, 64, 4, 32
sets = cache_bytes // (block * ways)
offset_bits = int(math.log2(block))
index_bits = int(math.log2(sets))
tag_bits = addr_bits - offset_bits - index_bits
qs.append(Q(nid("computer"), "computer", "cache organization",
    "A 64 KB, 4-way set-associative cache has 64-byte blocks and 32-bit byte addresses. The numbers of tag, index and offset bits are:",
    [f"{tag_bits}, {index_bits}, {offset_bits}", f"{addr_bits - offset_bits - int(math.log2(cache_bytes // block))}, {int(math.log2(cache_bytes // block))}, {offset_bits}", f"{tag_bits + 2}, {index_bits - 2}, {offset_bits}", f"{tag_bits + 6}, {index_bits}, 0"], 0,
    f"The offset addresses a byte within a 64-byte block: 6 bits. The cache holds 64 KB/64 B = 1,024 blocks, grouped 4 to a set, so there are 256 sets and the index needs 8 bits. The tag is what is left: 32 − 8 − 6 = 18 bits. "
    f"A direct-mapped cache of the same size would have 1,024 sets and need 10 index bits with a 16-bit tag; associativity trades index bits for tag bits.",
    "Computer Systems, memory hierarchy (set-associative cache address fields)", 2))

# 2. pipeline execution time
stages, instr, tstage = 5, 1000, 2.0
t_pipe = (stages + instr - 1) * tstage
t_seq = instr * stages * tstage
qs.append(Q(nid("computer"), "computer", "pipelining",
    "A 5-stage pipeline has a 2 ns stage time. With no stalls, the time to execute 1,000 instructions, and the speedup over the same processor without pipelining, are most nearly:",
    [f"{fmt(t_pipe / 1e3)} µs and {fmt(t_seq / t_pipe)}", f"{fmt(t_seq / 1e3)} µs and 1", f"{fmt(instr * tstage / 1e3)} µs and 5", f"{fmt(t_pipe / 1e3)} µs and 5"], 0,
    f"The first instruction takes all 5 stages (10 ns) and then one instruction completes every stage time: T = (k + n − 1) τ = (5 + 1,000 − 1) × 2 ns = {fmt(t_pipe)} ns = {fmt(t_pipe / 1e3)} µs. Unpipelined, each instruction takes 5 × 2 = 10 ns: {fmt(t_seq / 1e3)} µs. "
    f"The speedup is {fmt(t_seq)}/{fmt(t_pipe)} = {fmt(t_seq / t_pipe)}, just under the ideal of 5 because of the fill time. Hazards and stalls lower it further in practice.",
    "Computer Systems, pipelining (execution time, speedup)", 2))

# 3. IEEE 754 single precision
import struct
bits = 0xC1480000
fval = struct.unpack('>f', struct.pack('>I', bits))[0]
assert fval == -12.5
qs.append(Q(nid("computer"), "computer", "floating-point representation",
    "The IEEE 754 single-precision word C1480000₁₆ represents the value:",
    ["−12.5", "−6.25", "+12.5", "−25"], 0,
    "Expand the hex: 1100 0001 0100 1000 0000 … The sign bit is 1 (negative). The next 8 bits, 1000 0010 = 130, are the biased exponent, so the true exponent is 130 − 127 = 3. The remaining 23 bits, 100 1000 0…, are the fraction, giving a significand of 1.1001₂ = 1 + 0.5 + 0.0625 = 1.5625. "
    "The value is −1.5625 × 2³ = −12.5. The option −6.25 uses an exponent of 2 (forgetting that the bias is 127, not 128); −25 uses 2⁴.",
    "Computer Systems, number representation (IEEE 754 single precision)", 2))

# 4. two's complement and overflow
a8, b8 = 0x64, 0x3C  # 100 + 60 = 160 → overflow in 8-bit signed
res = (a8 + b8) & 0xFF
signed = res - 256 if res >= 128 else res
qs.append(Q(nid("computer"), "computer", "two's complement arithmetic",
    "In 8-bit two's-complement arithmetic, 64₁₆ + 3C₁₆ gives the stored result A0₁₆. Interpreted as signed numbers, the operation:",
    [f"adds 100 and 60 and overflows, since the result {fmt(signed)} cannot be right", "adds 100 and 60 correctly, giving 160", "adds 100 and −60, giving 40", "sets the carry flag, so the result 160 is kept as unsigned"], 0,
    "64₁₆ = 100 and 3C₁₆ = 60, both positive. The true sum, 160, is outside the signed 8-bit range of −128 to +127, and the stored byte A0₁₆ reads as −96: two positives added to give a negative is the classic sign of signed overflow. The processor sets the overflow flag (V), not the carry flag, because no carry leaves bit 7. "
    "As unsigned numbers the same bytes add to 160 without any error; which flag matters depends on how the program interprets the bits.",
    "Computer Systems, number representation (two's complement, overflow detection)", 2))

# 5. disk access time
seek, rpm, kb, mbps = 8.0, 7200, 4, 100.0
rot = 60 / rpm / 2 * 1e3
xfer = kb * 1024 / (mbps * 1e6) * 1e3
total = seek + rot + xfer
qs.append(Q(nid("computer"), "computer", "storage access time",
    "A hard disk has an average seek time of 8 ms, spins at 7,200 rpm and transfers data at 100 MB/s. The average time to read one 4 KB block is most nearly:",
    *numeric_options(total, [seek + rot * 2 + xfer, seek + xfer, seek + rot + xfer * 1000], "ms"),
    f"Three parts add: the seek (8 ms); the rotational latency, on average half a revolution, ½ × 60/7,200 s = {fmt(rot)} ms; and the transfer, 4,096 B/(100 × 10⁶ B/s) = {fmt(xfer * 1e3)} µs. Total ≈ 8 + {fmt(rot)} + {fmt(xfer)} = {fmt(total)} ms. "
    f"Mechanical positioning dominates; the transfer itself is negligible for a small block, which is why disks are so slow for random reads and why SSDs, with no seek or rotation, are orders of magnitude faster. The option {fmt(seek + rot * 2 + xfer)} ms counts a full revolution instead of the average half.",
    "Computer Systems, storage (disk access time)", 2))

# 6. CPI from an instruction mix
mix = {"ALU": (0.5, 1), "load/store": (0.3, 3), "branch": (0.2, 2)}
cpi = sum(f * c for f, c in mix.values())
clk = 2e9
n_instr = 4e9
t_exec = n_instr * cpi / clk
qs.append(Q(nid("computer"), "computer", "CPU performance",
    "A program runs 4 × 10⁹ instructions on a 2 GHz processor. 50% are ALU instructions (1 cycle), 30% loads and stores (3 cycles) and 20% branches (2 cycles). The execution time is most nearly:",
    *numeric_options(t_exec, [n_instr / clk, n_instr * 2 / clk, n_instr * 6 / clk], "s"),
    f"The average CPI is the weighted sum: 0.5 × 1 + 0.3 × 3 + 0.2 × 2 = {fmt(cpi)}. Time = instructions × CPI/clock = 4 × 10⁹ × {fmt(cpi)}/(2 × 10⁹) = {fmt(t_exec)} s. "
    f"The option {fmt(n_instr / clk)} s assumes one cycle per instruction; {fmt(n_instr * 6 / clk)} s adds the cycle counts instead of weighting them. Cutting the load/store CPI to 2 with a better cache would save {fmt(n_instr * 0.3 / clk)} s.",
    "Computer Systems, performance (CPI, execution time)", 2))

# ================================================================ computer networks
# 1. subnetting /26
qs.append(Q(nid("networks"), "networks", "IPv4 subnetting",
    "The network 192.168.10.0/24 is divided into /26 subnets. The broadcast address of the second subnet is:",
    ["192.168.10.127", "192.168.10.64", "192.168.10.126", "192.168.10.191"], 0,
    "A /26 mask leaves 32 − 26 = 6 host bits, so each subnet holds 2⁶ = 64 addresses (62 usable) and the block size is 64. The subnets start at .0, .64, .128 and .192. The second subnet is 192.168.10.64 to 192.168.10.127: its network address is .64, its usable hosts are .65 to .126, and its broadcast address is the last one, .127. "
    "The option .126 is the last usable host; .191 is the broadcast of the third subnet.",
    "Computer Networks, IPv4 addressing (subnet masks, broadcast addresses)", 2))

# 2. end-to-end delay with store-and-forward routers
file_bits = 1e6 * 8
rate = 10e6
prop = 20e-3
hops = 3
pkt = 10_000 * 8  # 10 kB packets
n_pk = file_bits / pkt
# store-and-forward: first packet takes hops*(pkt/rate) + prop; then each subsequent packet adds pkt/rate (pipelined over hops)
t_total = hops * (pkt / rate) + (n_pk - 1) * (pkt / rate) + prop
qs.append(Q(nid("networks"), "networks", "delay analysis",
    "A 1 MB file is sent as 100 packets of 10 kB over a path of three 10 Mbps links joined by two store-and-forward routers. The total propagation delay along the path is 20 ms and queueing is negligible. The time until the last bit arrives is most nearly:",
    *numeric_options(t_total * 1e3, [file_bits / rate * 1e3 + prop * 1e3, hops * file_bits / rate * 1e3 + prop * 1e3, (hops * pkt / rate + prop) * 1e3], "ms"),
    f"One packet takes 10,000 × 8/10⁷ = {fmt(pkt / rate * 1e3)} ms to transmit on a link. The first packet reaches the end after three transmissions, {fmt(hops * pkt / rate * 1e3)} ms, and the remaining 99 packets follow in a pipeline, one every {fmt(pkt / rate * 1e3)} ms, adding {fmt((n_pk - 1) * pkt / rate * 1e3)} ms. With 20 ms of propagation: {fmt(hops * pkt / rate * 1e3)} + {fmt((n_pk - 1) * pkt / rate * 1e3)} + 20 = {fmt(t_total * 1e3)} ms. "
    f"The option {fmt(file_bits / rate * 1e3 + prop * 1e3)} ms ignores the store-and-forward delay of the two routers; {fmt(hops * file_bits / rate * 1e3 + prop * 1e3)} ms forgets that packets overlap on different links.",
    "Computer Networks, delay (transmission, propagation, store-and-forward)", 3))

# 3. Hamming code parity bits
kbits = 11
rbits = 4
assert 2 ** rbits >= kbits + rbits + 1
qs.append(Q(nid("networks"), "networks", "error correction",
    "A Hamming code is to correct any single-bit error in an 11-bit data word. The minimum number of check bits needed is:",
    ["3", "4", "5", "11"], 1,
    "With r check bits the syndrome can name 2^r patterns: no error, or an error in any of the m + r bit positions, so 2^r ≥ m + r + 1 is required. For m = 11: r = 3 gives 8 < 15, too few; r = 4 gives 16 ≥ 16, exactly enough. The result is the (15, 11) Hamming code, 15 bits sent for 11 of data. "
    "Three check bits would only cover up to 4 data bits (the (7, 4) code). Adding a fifth, overall parity bit extends the code to detect double errors as well (SECDED), which is what ECC memory uses.",
    "Computer Networks, error detection and correction (Hamming codes)", 2))

# 4. stop-and-wait efficiency
frame = 1000 * 8
rate2 = 1e6
rtt = 40e-3
tx = frame / rate2
eff = tx / (tx + rtt)
thr = eff * rate2
qs.append(Q(nid("networks"), "networks", "flow control",
    "A stop-and-wait protocol sends 1,000-byte frames over a 1 Mbps link with a 40 ms round-trip time; the acknowledgement is tiny. The link utilization is most nearly:",
    *numeric_options(eff * 100, [tx / rtt * 100, 100 * tx / (tx + rtt / 2), 50], "%"),
    f"A frame takes 8,000 bits/10⁶ bps = {fmt(tx * 1e3)} ms to send, then the sender waits a full round trip of 40 ms for the acknowledgement before sending the next. Utilization = {fmt(tx * 1e3)}/({fmt(tx * 1e3)} + 40) = {fmt(eff * 100)}%, a throughput of only {fmt(thr / 1e3)} kbps. "
    f"The cure is a sliding window: with 6 frames in flight the link would be fully used (the bandwidth-delay product is 1 Mbps × 40 ms = 40 kb = 5 frames). The option {fmt(100 * tx / (tx + rtt / 2))}% uses the one-way delay instead of the round trip.",
    "Computer Networks, flow control (stop-and-wait, link utilization)", 2))

# 5. CIDR aggregation / hosts
qs.append(Q(nid("networks"), "networks", "IPv4 subnetting",
    "A site needs six subnets, the largest of which must hold 25 hosts, carved from 10.4.8.0/24. The longest prefix (smallest subnets) that meets both requirements is:",
    ["/27", "/26", "/28", "/29"], 0,
    "25 hosts need 25 + 2 = 27 addresses (network and broadcast included), so at least 5 host bits: 2⁵ = 32 addresses, a /27. A /24 split into /27s gives 2³ = 8 subnets, which covers the six required. "
    "A /28 (16 addresses, 14 hosts) is too small for 25 hosts; a /26 (64 addresses) would give only four subnets. Variable-length masks could shrink the smaller subnets further, but the largest one fixes the answer here.",
    "Computer Networks, IPv4 addressing (subnet design)", 2))

# ================================================================ software engineering
# 1. nested loop complexity with halving
qs.append(Q(nid("software"), "software", "algorithm complexity",
    "For the loops below, the number of times the inner statement executes, as a function of n, is of order:\n\nfor i = 1 to n:\n    j = 1\n    while j < n:\n        count += 1\n        j = 2 × j",
    ["O(n log n)", "O(n²)", "O(n)", "O(log n)"], 0,
    "The inner while loop doubles j each pass, so it runs ⌈log₂ n⌉ times; the outer loop repeats that n times. The total is n log₂ n, which is O(n log n). "
    "O(n²) would need the inner loop to step j by 1. This doubling pattern is the signature of a logarithmic factor, as in binary search, heap operations and merge sort.",
    "Software Engineering, algorithm analysis (nested loops, logarithmic growth)", 2))

# 2. binary search worst case
nn = 1000
steps = math.ceil(math.log2(nn + 1))
qs.append(Q(nid("software"), "software", "searching",
    "A binary search over a sorted array of 1,000 elements needs, in the worst case, about how many comparisons?",
    [f"{steps}", "500", "32", "1,000"], 0,
    "Each comparison halves the remaining range, so the worst case is ⌈log₂(n + 1)⌉ comparisons: 2¹⁰ = 1,024 > 1,000, so 10. A linear search would take up to 1,000. "
    "Doubling the array to 2,000 elements adds a single comparison, which is why sorted data plus binary search scales so well; 32 is the number of bits in a word, a distractor with no bearing on the array's size.",
    "Software Engineering, algorithms (binary search complexity)", 1))

# 3. recursion tracing
def frec(n: int) -> int:
    return n if n < 2 else frec(n - 1) + 2 * frec(n - 2)
f5 = frec(5)
qs.append(Q(nid("software"), "software", "recursion",
    "A function is defined by f(0) = 0, f(1) = 1 and f(n) = f(n − 1) + 2f(n − 2) for n ≥ 2. The value of f(5) is:",
    [f"{f5}", f"{frec(4)}", f"{frec(6)}", "8"], 0,
    f"Build up from the base cases: f(2) = f(1) + 2f(0) = 1, f(3) = f(2) + 2f(1) = 3, f(4) = f(3) + 2f(2) = 5, f(5) = f(4) + 2f(3) = 5 + 6 = {f5}. "
    f"Working upward (or memoizing) avoids the exponential blow-up of calling the recursive definition directly, which recomputes the small cases many times. The option {frec(4)} is f(4); {frec(6)} is f(6); 8 is the Fibonacci value, which this recurrence is not.",
    "Software Engineering, recursion (tracing a recurrence)", 2))

# 4. postfix evaluation
qs.append(Q(nid("software"), "software", "stacks",
    "Evaluated with a stack, the postfix expression 3 4 + 2 × 7 − gives:",
    ["7", "−3", "4", "14"], 0,
    "Scan left to right, pushing operands and applying each operator to the top two items: push 3, push 4; + → 7; push 2; × → 14; push 7; − → 14 − 7 = 7. The expression is (3 + 4) × 2 − 7. "
    "Order matters for subtraction: the second item popped is the left operand. Popping in the wrong order would give 7 − 14 = −7; the option 4 comes from applying the operations in infix order without the parentheses.",
    "Software Engineering, data structures (stack evaluation of postfix expressions)", 2))

# 5. code tracing: statement execution count
cnt = 0
for i in range(1, 7):
    for j in range(i, 7):
        cnt += 1
qs.append(Q(nid("software"), "software", "code tracing",
    "How many times does the statement count += 1 execute?\n\nfor i = 1 to 6:\n    for j = i to 6:\n        count += 1",
    [f"{cnt}", "36", "15", "30"], 0,
    f"For i = 1 the inner loop runs 6 times (j = 1 to 6), for i = 2 it runs 5 times, and so on down to once for i = 6: 6 + 5 + 4 + 3 + 2 + 1 = {cnt}. In general a triangular loop runs n(n + 1)/2 times, which is still O(n²). "
    "The option 36 is what two full loops of 1 to 6 would give; 15 leaves out the j = i case.",
    "Software Engineering, code tracing (nested loops, triangular counts)", 1))

# ================================================================ ethics
qs.append(text_q("ethics", "professional judgment",
    "While reviewing a colleague's sealed drawings for a substation, an engineer finds a grounding error that could endanger workers. The colleague is on leave for two weeks and the client is pressing for the review to be signed. The engineer should first:",
    ["tell the client and the engineer's own supervisor about the error now, and withhold approval until it is corrected",
     "sign the review with a note that the grounding should be checked later, since the drawings carry the colleague's seal",
     "correct the drawings personally and sign the review, so the schedule holds",
     "wait for the colleague to return, since questioning another engineer's sealed work is unprofessional"], 0,
    "The engineer's first duty is to the safety of the public and of the workers, which outranks the schedule and professional courtesy. A known safety defect must be raised at once with those who can act on it, and approval withheld until it is fixed. Correcting another engineer's sealed drawings without their involvement is improper (and the corrections would need a seal of their own); signing with a caveat passes a known hazard downstream. "
    "Raising a colleague's error is not unprofessional when it is done factually and through proper channels; concealing it would be.",
    "Ethics and Professional Practice, safety, health and welfare of the public; peer review", 2))

qs.append(text_q("ethics", "conflicts of interest",
    "An engineer who specifies switchgear for a utility is offered a paid consulting role by a switchgear manufacturer whose products she regularly evaluates. The appropriate course is to:",
    ["disclose the offer in writing to her employer and accept it only if the employer agrees and she is removed from decisions involving that manufacturer",
     "accept it, since the two roles involve different companies and her evaluations are technical",
     "accept it without disclosure as long as she continues to evaluate every product fairly",
     "decline only if the consulting fee exceeds her salary from the utility"], 0,
    "This is a conflict of interest: a financial relationship with a party whose products she judges. Codes of ethics require that such conflicts be disclosed to the employer or client in writing and that the engineer not participate in decisions where the conflict exists; disclosure and the employer's informed consent, together with recusal, are what make the arrangement acceptable. Good intentions are not a substitute, because the appearance of bias damages trust in the profession whether or not the evaluations are in fact fair. "
    "The size of the fee is irrelevant; even an unpaid advisory role would need disclosure.",
    "Ethics and Professional Practice, conflicts of interest and disclosure", 2))

if __name__ == "__main__":
    ids = [q.id for q in qs]
    assert len(ids) == len(set(ids)), ids
    drop_questions(ids)
    write_batch(qs)
    print(len(qs), "questions:", ", ".join(ids))
