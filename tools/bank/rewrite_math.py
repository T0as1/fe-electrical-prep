"""Quality pass, part 2: the easiest Mathematics and Probability questions
rewritten in place (same ids) as applied, two-step problems. Numbers are
computed here.

Run from tools/bank:  python3 rewrite_math.py
"""
import math

import numpy as np

from common import Q, fmt, numeric_options, replace_questions

qs: list[Q] = []

# math-002: optimization with a constraint
x_opt = 60 / 4
A_opt = x_opt * (60 - 2 * x_opt)
qs.append(Q("math-002", "math", "optimization",
    "A rectangular yard is fenced on three sides, the fourth side being an existing wall. With 60 m of fence available, the largest area that can be enclosed is most nearly:",
    *numeric_options(A_opt, [15 * 15, 20 * 20, 30 * 30], "m²"),
    f"Let the two sides perpendicular to the wall be x each; the side parallel to it is then 60 − 2x, and the area is A = x(60 − 2x) = 60x − 2x². Setting dA/dx = 60 − 4x = 0 gives x = {fmt(x_opt)} m, a maximum since d²A/dx² = −4 < 0. The parallel side is 60 − 30 = 30 m and A = 15 × 30 = {fmt(A_opt)} m². "
    f"The option {fmt(15 * 15)} m² makes the yard square with 15 m sides, which uses only 45 m of fence; {fmt(20 * 20)} m² is a square of side 20 m, which would need 80 m of fence on four sides; {fmt(30 * 30)} m² is a 30 m square, three sides of which take 90 m.",
    "Mathematics, differential calculus (optimization with a constraint)", 2))

# math-003: exponential equation with logarithms
x3 = (math.log(50) / math.log(3) + 1) / 2
qs.append(Q("math-003", "math", "logarithms",
    "The solution of 3^(2x − 1) = 50 is x equal to most nearly:",
    *numeric_options(x3, [math.log(50) / math.log(3), (math.log10(50) + 1) / 2, math.log(50) / math.log(3) / 2]),
    f"Take logarithms of both sides (any base): (2x − 1) ln 3 = ln 50, so 2x − 1 = ln 50/ln 3 = {fmt(math.log(50), '', 4)}/{fmt(math.log(3), '', 4)} = {fmt(math.log(50) / math.log(3))}, and x = ({fmt(math.log(50) / math.log(3))} + 1)/2 = {fmt(x3)}. Check: 3^(2 × {fmt(x3)} − 1) = 3^{fmt(2 * x3 - 1)} ≈ 50. "
    f"The option {fmt(math.log(50) / math.log(3))} stops at 2x − 1; {fmt(math.log(50) / math.log(3) / 2)} forgets to add the 1 before halving.",
    "Mathematics, algebra (exponential equations, logarithms)", 2))

# math-004: discriminant condition
qs.append(Q("math-004", "math", "quadratic equations",
    "For which values of k does 2x² + kx + 8 = 0 have exactly one real root?",
    ["k = 8 or k = −8", "k = 4 or k = −4", "k = 16 or k = −16", "k = 0 only"], 0,
    "A quadratic ax² + bx + c has one (repeated) real root when its discriminant b² − 4ac is zero. Here k² − 4(2)(8) = k² − 64 = 0, so k = ±8. With k = 8 the equation is 2(x + 2)² = 0, root x = −2; with k = −8 it is 2(x − 2)² = 0, root x = 2. "
    "For |k| < 8 the discriminant is negative and the roots are complex; for |k| > 8 there are two distinct real roots. The option ±4 forgets the factor 4a in the discriminant; ±16 uses (4ac)² by mistake.",
    "Mathematics, algebra (quadratic equations, the discriminant)", 2))

# math-005: double angle with quadrant reasoning
sin_t, cos_t = -3 / 5, -4 / 5
sin2 = 2 * sin_t * cos_t
qs.append(Q("math-005", "math", "trigonometric identities",
    "If tan θ = 3/4 and θ lies in the third quadrant, sin 2θ is:",
    *numeric_options(sin2, [-sin2, 2 * 3 / 5, 7 / 25]),
    f"In the third quadrant both sine and cosine are negative. From tan θ = 3/4 the reference triangle is 3-4-5, so sin θ = −3/5 and cos θ = −4/5. Then sin 2θ = 2 sin θ cos θ = 2(−3/5)(−4/5) = 24/25 = {fmt(sin2)}: positive, because 2θ lands in the first quadrant (θ is between 180° and 270°, so 2θ is between 360° and 540°, which is the same as 0° to 180°). "
    f"The option {fmt(-sin2)} forgets that the two negative signs cancel; {fmt(7 / 25)} is cos 2θ = cos²θ − sin²θ = 16/25 − 9/25; {fmt(2 * 3 / 5)} is 2 sin θ without the cosine.",
    "Mathematics, trigonometry (double-angle identities, quadrants)", 2))

# math-012: geometric series in a bouncing ball
h0, r = 2.0, 0.6
total = h0 + 2 * h0 * r / (1 - r)
qs.append(Q("math-012", "math", "geometric series",
    "A ball is dropped from 2 m and rebounds to 60% of the height it fell from, every time. The total distance it travels before coming to rest is most nearly:",
    *numeric_options(total, [h0 + h0 * r / (1 - r), 2 * h0 / (1 - r), h0 + 2 * h0 * r], "m"),
    f"The first drop is 2 m. After that, every bounce is a rise and a fall of the same height: 2 × 1.2 + 2 × 0.72 + … = 2 × 2 × 0.6 (1 + 0.6 + 0.6² + …). The infinite geometric series 1 + r + r² + … sums to 1/(1 − r) for |r| < 1, here 1/0.4 = 2.5, so the bounces contribute 2 × 1.2 × 2.5 = {fmt(2 * h0 * r / (1 - r))} m and the total is 2 + 6 = {fmt(total)} m. "
    f"The option {fmt(h0 + h0 * r / (1 - r))} m counts each bounce once (rise only); {fmt(2 * h0 / (1 - r))} m doubles the first drop as well, which happens only once; {fmt(h0 + 2 * h0 * r)} m stops after the first bounce.",
    "Mathematics, sequences and series (infinite geometric series)", 2))

# math-014: angle between vectors
a = np.array([1.0, 2.0, 2.0]); b = np.array([2.0, -1.0, 2.0])
cosang = float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))
ang = math.degrees(math.acos(cosang))
qs.append(Q("math-014", "math", "vectors",
    "The angle between the vectors (1, 2, 2) and (2, −1, 2) is most nearly:",
    *numeric_options(ang, [90 - ang, 180 - ang, 90], "°"),
    f"The dot product is 1(2) + 2(−1) + 2(2) = 4, and each vector has length √(1 + 4 + 4) = √9 = 3. So cos θ = 4/(3 × 3) = {fmt(cosang)} and θ = cos⁻¹({fmt(cosang)}) = {fmt(ang)}°. "
    f"A zero dot product would mean 90°; the option {fmt(90 - ang)}° is the complement, from using sine where cosine belongs; {fmt(180 - ang)}° comes from a sign slip in the dot product, which gives the angle between one vector and the reverse of the other. The cross product gives the same angle through its magnitude, |a × b| = 9 sin θ.",
    "Mathematics, vector analysis (dot product, angle between vectors)", 2))

# math-015: line through a point perpendicular to a given line
qs.append(Q("math-015", "math", "analytic geometry",
    "The line through the point (2, −1) that is perpendicular to 3x − 4y = 12 has the equation:",
    ["4x + 3y = 5", "3x − 4y = 10", "4x + 3y = −5", "3x + 4y = 2"], 0,
    "Rewrite the given line as y = (3/4)x − 3: its slope is 3/4, so a perpendicular line has slope −4/3 (the negative reciprocal). Point-slope form through (2, −1): y + 1 = −(4/3)(x − 2), or 3y + 3 = −4x + 8, which is 4x + 3y = 5. Check: 4(2) + 3(−1) = 5. "
    "The option 3x − 4y = 10 is parallel to the given line, not perpendicular; 4x + 3y = −5 has the right slope but misses the point; 3x + 4y = 2 has slope −3/4, the negative but not the reciprocal.",
    "Mathematics, analytic geometry (slopes of perpendicular lines, point-slope form)", 2))

# math-017: product and chain rule, slope of a tangent
slope = math.exp(-2) * (1 - 2)
qs.append(Q("math-017", "math", "differentiation",
    "The slope of the tangent to y = x e^(−x) at x = 2 is most nearly:",
    *numeric_options(slope, [-slope, 2 * math.exp(-2), -2 * math.exp(-2)]),
    f"Product rule with the chain rule on the exponential: y′ = e^(−x) + x(−e^(−x)) = (1 − x)e^(−x). At x = 2: y′ = (1 − 2)e^(−2) = −e^(−2) = {fmt(slope)}. The curve rises until x = 1 (where y′ = 0, its maximum value 1/e) and falls after it, so a negative slope at x = 2 is expected. "
    f"The option {fmt(2 * math.exp(-2))} is y(2) itself, not the slope; {fmt(-slope)} has the sign wrong, from differentiating e^(−x) as +e^(−x).",
    "Mathematics, differential calculus (product rule, chain rule, tangent slope)", 2))

# math-018: definite integral by substitution
val18 = math.log(10) - math.log(2)
qs.append(Q("math-018", "math", "definite integrals",
    "The value of ∫₁³ 2x/(x² + 1) dx is most nearly:",
    *numeric_options(val18, [math.log(10), (math.log(10) - math.log(2)) / 2, math.log(3)]),
    f"The numerator is the derivative of the denominator, so substitute u = x² + 1, du = 2x dx: the integral becomes ∫ du/u = ln u, with u running from 2 to 10. The value is ln 10 − ln 2 = ln 5 = {fmt(val18)}. "
    f"The option {fmt(math.log(10))} forgets the lower limit; {fmt(val18 / 2)} halves it, as if the numerator were x rather than 2x; {fmt(math.log(3))} is ln 3 − ln 1, from integrating 1/x without the substitution.",
    "Mathematics, integral calculus (substitution, logarithmic integrals)", 2))

# math-020: L'Hôpital's rule
qs.append(Q("math-020", "math", "limits",
    "The limit of (e^(2x) − 1)/sin 3x as x approaches 0 is most nearly:",
    *numeric_options(2 / 3, [1.5, 2, 1]),
    f"Both numerator and denominator go to 0, so apply L'Hôpital's rule: differentiate each. (e^(2x) − 1)′ = 2e^(2x) and (sin 3x)′ = 3 cos 3x, and at x = 0 their ratio is 2/3 = {fmt(2 / 3)}. The same comes from the small-argument approximations e^(2x) − 1 ≈ 2x and sin 3x ≈ 3x. "
    f"The option 1.5 inverts the ratio; 1 ignores the coefficients 2 and 3; plugging in x = 0 directly gives 0/0, which is not a value but a signal to use the rule.",
    "Mathematics, limits (L'Hôpital's rule, indeterminate forms)", 2))

# math-021: directional derivative
grad = np.array([2.0 * 1 * 1 ** 3, 3.0 * 1 ** 2 * 1 ** 2])
u = np.array([3.0, 4.0]) / 5
dd = float(grad @ u)
qs.append(Q("math-021", "math", "directional derivative",
    "For f(x, y) = x²y³, the rate of change of f at the point (1, 1) in the direction of the vector (3, 4) is most nearly:",
    *numeric_options(dd, [float(grad @ np.array([3.0, 4.0])), 2 * 0.8 + 3 * 0.6, dd / 5]),
    f"The gradient is ∇f = (2xy³, 3x²y²), which at (1, 1) is (2, 3). The direction must be a unit vector: (3, 4)/5 = (0.6, 0.8). The directional derivative is their dot product, 2(0.6) + 3(0.8) = {fmt(dd)}. "
    f"The option {fmt(float(grad @ np.array([3.0, 4.0])))} forgets to normalise the direction; {fmt(2 * 0.8 + 3 * 0.6)} pairs the components the wrong way round. The greatest possible rate of change is |∇f| = √13 = {fmt(float(np.linalg.norm(grad)))}, in the direction of the gradient itself.",
    "Mathematics, vector calculus (gradient, directional derivative)", 2))

# math-022: local maximum with the second-derivative test
qs.append(Q("math-022", "math", "maxima and minima",
    "The function f(x) = x³ − 6x² + 9x + 1 has a local maximum at:",
    ["x = 1, where f = 5", "x = 3, where f = 1", "x = 2, where f = 3", "x = 1, where f = 4"], 0,
    "f′(x) = 3x² − 12x + 9 = 3(x − 1)(x − 3), so the critical points are x = 1 and x = 3. The second derivative f″(x) = 6x − 12 is −6 at x = 1 (concave down, a local maximum) and +6 at x = 3 (a local minimum). The maximum value is f(1) = 1 − 6 + 9 + 1 = 5; the minimum is f(3) = 27 − 54 + 27 + 1 = 1. "
    "x = 2 is the inflection point, where f″ = 0, and f(2) = 3 there. The option with f = 4 drops the constant term.",
    "Mathematics, differential calculus (critical points, second-derivative test)", 2))

# math-024: Newton's law of cooling
T0, Ta, T10 = 90.0, 20.0, 60.0
ratio = (T10 - Ta) / (T0 - Ta)
T20 = Ta + (T0 - Ta) * ratio ** 2
qs.append(Q("math-024", "math", "first-order ODE applications",
    "A transformer casing cools according to dT/dt = −k(T − 20), with the temperature in °C. It is at 90 °C at t = 0 and at 60 °C ten minutes later. Its temperature after 20 minutes is most nearly:",
    *numeric_options(T20, [T0 - 2 * (T0 - T10), (T0 - Ta) * ratio ** 2, T10 * ratio], "°C"),
    f"The solution of the linear first-order equation is T − 20 = (T₀ − 20)e^(−kt) = 70e^(−kt). At t = 10: 40 = 70e^(−10k), so e^(−10k) = 4/7 = {fmt(ratio)}. The excess over ambient shrinks by the same factor every ten minutes, so at t = 20: T = 20 + 70 × (4/7)² = 20 + 70 × {fmt(ratio ** 2)} = {fmt(T20)} °C (k = ln(7/4)/10 = {fmt(-math.log(ratio) / 10)} per minute). "
    f"The option {fmt(T0 - 2 * (T0 - T10))} °C assumes the temperature keeps dropping 30 °C every ten minutes, which is linear, not exponential, cooling; {fmt((T0 - Ta) * ratio ** 2)} °C is the excess over ambient without the 20 °C added back; {fmt(T10 * ratio)} °C applies the ratio to the whole temperature instead of to the excess.",
    "Mathematics, differential equations (first-order linear, exponential decay toward a limit)", 2))

# math-027: particular and general solution of a forced second-order ODE
qs.append(Q("math-027", "math", "nonhomogeneous ODE",
    "The general solution of y″ + 4y = 8t is:",
    ["y = C₁ cos 2t + C₂ sin 2t + 2t", "y = C₁e^(2t) + C₂e^(−2t) + 2t", "y = C₁ cos 2t + C₂ sin 2t + 8t", "y = C₁ cos 4t + C₂ sin 4t + 2t"], 0,
    "The homogeneous equation y″ + 4y = 0 has characteristic roots r = ±j2, so y_h = C₁ cos 2t + C₂ sin 2t (real exponentials would need r² − 4 = 0). For the forcing 8t, try a particular solution of the same form, y_p = At + B: then y_p″ = 0 and 4(At + B) = 8t gives A = 2, B = 0, so y_p = 2t. The general solution is their sum. "
    "The option with 8t forgets to divide by the coefficient 4; cos 4t uses the coefficient instead of its square root.",
    "Mathematics, differential equations (second-order nonhomogeneous, undetermined coefficients)", 2))

# math-028: 3×3 determinant and what it says about a system
M = np.array([[1.0, 2.0, 3.0], [0.0, 1.0, 4.0], [5.0, 6.0, 0.0]])
detM = round(float(np.linalg.det(M)))
qs.append(Q("math-028", "math", "determinants",
    "The determinant of the matrix with rows (1, 2, 3), (0, 1, 4) and (5, 6, 0) is:",
    ["1", "−1", "25", "0"], 0,
    f"Expand along the first row: 1 × det[[1, 4], [6, 0]] − 2 × det[[0, 4], [5, 0]] + 3 × det[[0, 1], [5, 6]] = 1(0 − 24) − 2(0 − 20) + 3(0 − 5) = −24 + 40 − 15 = {detM}. Expanding along the first column, which has a zero, is quicker: 1(−24) + 5(8 − 3) = −24 + 25 = 1. "
    "Because the determinant is not zero, the matrix is invertible and a system with this coefficient matrix has exactly one solution for any right-hand side. A determinant of 0 would mean dependent rows and either no solution or infinitely many.",
    "Mathematics, linear algebra (3 × 3 determinants, cofactor expansion)", 2))

# math-031: work as a dot product
F = np.array([3.0, -2.0, 4.0]); dvec = np.array([2.0, 3.0, 1.0])
W = float(F @ dvec)
comp = W / float(np.linalg.norm(dvec))
qs.append(Q("math-031", "math", "dot product",
    "A constant force F = 3i − 2j + 4k N moves an object along the displacement d = 2i + 3j + k m. The work done by the force is most nearly:",
    *numeric_options(W, [float(np.linalg.norm(F) * np.linalg.norm(dvec)), 6 + 6 + 4, comp], "J"),
    f"Work is the dot product of force and displacement: W = F·d = 3(2) + (−2)(3) + 4(1) = 6 − 6 + 4 = {fmt(W)} J. Only the component of the force along the motion does work: that component is W/|d| = 4/√14 = {fmt(comp)} N over a {fmt(float(np.linalg.norm(dvec)))} m path. "
    f"The option {fmt(float(np.linalg.norm(F) * np.linalg.norm(dvec)))} J multiplies the magnitudes as if the vectors were parallel; {fmt(6 + 6 + 4)} J ignores the sign of the j term.",
    "Mathematics, vector analysis (dot product, work)", 2))

# math-032: area of a triangle from a cross product
P1 = np.array([1.0, 0.0, 0.0]); P2 = np.array([0.0, 2.0, 0.0]); P3 = np.array([0.0, 0.0, 3.0])
cr = np.cross(P2 - P1, P3 - P1)
area = float(np.linalg.norm(cr)) / 2
qs.append(Q("math-032", "math", "cross product",
    "The area of the triangle with vertices (1, 0, 0), (0, 2, 0) and (0, 0, 3) is most nearly:",
    *numeric_options(area, [2 * area, 3, math.sqrt(1 + 4 + 9) / 2]),
    f"Two edges from the first vertex are u = (−1, 2, 0) and v = (−1, 0, 3). Their cross product is u × v = (2 × 3 − 0 × 0, 0 × (−1) − (−1) × 3, (−1) × 0 − 2 × (−1)) = (6, 3, 2), whose magnitude √(36 + 9 + 4) = 7 is the area of the parallelogram they span. The triangle is half of it: {fmt(area)}. "
    f"The option 7 is the parallelogram; 3 is the area of the triangle's projection onto the yz-plane, with legs 2 and 3, which is only part of the slanted face; {fmt(math.sqrt(14) / 2)} halves the length of a vector instead of the cross product.",
    "Mathematics, vector analysis (cross product, area of a triangle)", 2))

# math-033: maximum rate of increase from the gradient
g = np.array([2.0 * 1, 2.0 * 2, 1.0])
gmag = float(np.linalg.norm(g))
qs.append(Q("math-033", "math", "gradient",
    "The temperature in a region is T(x, y, z) = x² + y² + z. At the point (1, 2, 5), the greatest rate of increase of T with distance is most nearly:",
    *numeric_options(gmag, [2 + 4 + 1, gmag ** 2, float(np.linalg.norm([2.0, 4.0]))], "per unit length"),
    f"The gradient ∇T = (2x, 2y, 1) points in the direction of fastest increase and its magnitude is that rate. At (1, 2, 5): ∇T = (2, 4, 1) and |∇T| = √(4 + 16 + 1) = √21 = {fmt(gmag)} per unit length, in the direction (2, 4, 1)/{fmt(gmag)}. "
    f"The option 7 adds the components instead of combining them in quadrature; 21 is the squared magnitude; {fmt(float(np.linalg.norm([2.0, 4.0])))} drops the z-component.",
    "Mathematics, vector calculus (gradient as the direction and rate of steepest increase)", 2))

# prob-002: sample standard deviation
data = np.array([2.0, 3.0, 3.0, 7.0, 10.0])
s_sd = float(data.std(ddof=1)); pop_sd = float(data.std(ddof=0))
qs.append(Q("prob-002", "prob", "sample statistics",
    "For the sample {2, 3, 3, 7, 10}, the sample standard deviation is most nearly:",
    *numeric_options(s_sd, [pop_sd, s_sd ** 2, 5]),
    f"The mean is (2 + 3 + 3 + 7 + 10)/5 = 5 (the median is 3 and the mode 3; the mean is pulled up by the 10). The squared deviations are 9, 4, 4, 4 and 25, summing to 46. The sample variance divides by n − 1: s² = 46/4 = {fmt(s_sd ** 2)}, so s = √{fmt(s_sd ** 2)} = {fmt(s_sd)}. "
    f"The option {fmt(pop_sd)} divides by n = 5, the population formula; {fmt(s_sd ** 2)} is the variance, not its square root; 5 is the mean.",
    "Probability and Statistics, descriptive statistics (mean, median, mode, sample standard deviation)", 2))

# prob-010: uniform distribution: probability of a band and the standard deviation
lo, hi = 95.0, 105.0
p_band = 4 / 10
sd_u = (hi - lo) / math.sqrt(12)
qs.append(Q("prob-010", "prob", "uniform distribution",
    "Resistors from a line have values uniformly distributed between 95 Ω and 105 Ω. The probability that a resistor lies within 2 Ω of 100 Ω, and the standard deviation of the values, are most nearly:",
    [f"0.4 and {fmt(sd_u)} Ω", f"0.2 and {fmt(sd_u)} Ω", f"0.4 and 5 Ω", f"0.4 and {fmt((hi - lo) ** 2 / 12)} Ω"], 0,
    f"For a uniform distribution the probability of a band is its width over the whole range: (102 − 98)/(105 − 95) = 4/10 = 0.4. The variance of a uniform distribution on [a, b] is (b − a)²/12 = 100/12 = {fmt((hi - lo) ** 2 / 12)} Ω², so the standard deviation is √{fmt((hi - lo) ** 2 / 12)} = {fmt(sd_u)} Ω. "
    f"The option 5 Ω is the half-range, which is the maximum deviation, not the standard one; {fmt((hi - lo) ** 2 / 12)} Ω is the variance with the wrong unit; 0.2 counts only one side of the band.",
    "Probability and Statistics, continuous distributions (uniform: probability, variance)", 2))

if __name__ == "__main__":
    replace_questions(qs)
    print(len(qs), "rewritten:", ", ".join(q.id for q in qs))
