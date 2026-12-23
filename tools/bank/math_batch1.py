"""Mathematics, batch 1: math-003 to math-033 (31 questions).

Sub-topics from the official list: algebra and trigonometry; complex numbers;
discrete mathematics; analytic geometry; calculus; ordinary differential
equations; linear algebra; vector analysis.

Symbolic answers are checked with sympy, numeric ones computed directly.

Run from the repo root:  python3 tools/bank/math_batch1.py
"""
import cmath
import math

import sympy as sp

from common import Q, fmt, numeric_options, polar, write_batch

qs: list[Q] = []
n = 2


def nid() -> str:
    global n
    n += 1
    return f"math-{n:03d}"


x, y, t = sp.symbols("x y t")

# ------------------------------------------------------- algebra and trigonometry
val = math.log2(20)
opts, ans = numeric_options(val, [math.log10(20), 10.0, math.log(20)], "")
qs.append(Q(nid(), "math", "logarithms",
    "The solution of 2ˣ = 20 is x equal to most nearly:",
    opts, ans,
    f"Take logarithms of both sides: x ln 2 = ln 20, so x = ln 20/ln 2 = log₂ 20 = {fmt(val)}. Check: 2⁴ = 16 and 2⁵ = 32, so x lies between 4 and 5. "
    f"The option {fmt(math.log10(20))} is log₁₀ 20 and {fmt(math.log(20))} is ln 20, each without the change of base.",
    "Mathematics, algebra (logarithms, change of base)", 1))

roots = sp.solve(x**2 - 5 * x + 6, x)
assert set(roots) == {2, 3}
qs.append(Q(nid(), "math", "quadratic equations",
    "The roots of x² − 5x + 6 = 0 are:",
    ["2 and 3", "−2 and −3", "1 and 6", "−1 and −6"], 0,
    "Factor: x² − 5x + 6 = (x − 2)(x − 3), so x = 2 or x = 3. Check with the quadratic formula: x = [5 ± √(25 − 24)]/2 = (5 ± 1)/2. The roots sum to 5 (−b/a) and multiply to 6 (c/a); −2 and −3 would give x² + 5x + 6.",
    "Mathematics, algebra (quadratic equations)", 1))

s = 0.6
c2 = 1 - 2 * s**2
opts, ans = numeric_options(c2, [0.8, 0.96, 0.64], "")
qs.append(Q(nid(), "math", "trigonometric identities",
    "If sin θ = 0.6, the value of cos 2θ is most nearly:",
    opts, ans,
    f"Use the double-angle identity cos 2θ = 1 − 2 sin²θ = 1 − 2(0.36) = {fmt(c2)}. The same comes from cos²θ − sin²θ with cos θ = 0.8: 0.64 − 0.36 = 0.28. "
    f"The option 0.8 is cos θ itself; 0.96 is sin 2θ = 2 sin θ cos θ.",
    "Mathematics, trigonometry (double-angle identities)", 1))

side = math.sqrt(5**2 + 7**2 - 2 * 5 * 7 * math.cos(math.radians(60)))
opts, ans = numeric_options(side, [math.sqrt(5**2 + 7**2), 12.0, math.sqrt(5**2 + 7**2 + 2 * 5 * 7 * 0.5)], "")
qs.append(Q(nid(), "math", "law of cosines",
    "Two sides of a triangle are 5 and 7, and the angle between them is 60°. The third side is most nearly:",
    opts, ans,
    f"Law of cosines: c² = a² + b² − 2ab cos C = 25 + 49 − 2(5)(7)(0.5) = 39, so c = {fmt(side)}. "
    f"The option {fmt(math.sqrt(74))} is the Pythagorean result, valid only for a 90° angle; {fmt(math.sqrt(109))} adds the cosine term instead of subtracting.",
    "Mathematics, trigonometry (law of cosines)", 1))

k = math.log(2) / 10
opts, ans = numeric_options(k, [0.1, 0.05, 0.0347], "per hour", sig=3)
qs.append(Q(nid(), "math", "exponential decay",
    "A quantity decays as N(t) = N₀ e^(−kt) and falls to half its initial value in 10 hours. The decay constant k is most nearly:",
    opts, ans,
    f"At the half-life, e^(−kT) = 1/2, so kT = ln 2 and k = ln 2/T = 0.693/10 = {fmt(k)} per hour. "
    f"The option 0.1 per hour treats the half-life as a time constant (which would be 1/k = 14.4 h); 0.05 is simply 1/(2 × 10) with no logarithm; 0.0347 halves k.",
    "Mathematics, algebra (exponential functions, half-life)", 1))

# ------------------------------------------------------------------ complex numbers
z4 = (1 + 1j) ** 4
assert abs(z4 - (-4)) < 1e-12
qs.append(Q(nid(), "math", "powers of complex numbers",
    "The value of (1 + j)⁴ is:",
    ["−4", "4", "4j", "−4j"], 0,
    "Write 1 + j in polar form: magnitude √2, angle 45°. By De Moivre's theorem, (√2 ∠45°)⁴ = (√2)⁴ ∠(4 × 45°) = 4 ∠180° = −4. "
    "Directly: (1 + j)² = 1 + 2j + j² = 2j, and (2j)² = 4j² = −4.",
    "Mathematics, complex numbers (De Moivre's theorem)", 2))

sq = cmath.sqrt(1j)
assert abs(sq - complex(math.sqrt(0.5), math.sqrt(0.5))) < 1e-12
qs.append(Q(nid(), "math", "roots of complex numbers",
    "A square root of j (that is, a number whose square is j) is:",
    ["0.707 + j0.707", "1 + j", "−1", "0.5 + j0.5"], 0,
    "j = 1 ∠90°, so its square roots have magnitude √1 = 1 and angles 45° and 225°: 1 ∠45° = cos 45° + j sin 45° = 0.707 + j0.707 (and its negative). "
    "Check: (0.707 + j0.707)² = 0.5 + 2(0.5)j + 0.5j² = j. The option 1 + j squares to 2j.",
    "Mathematics, complex numbers (roots in polar form)", 2))

mag, ang = polar(complex(-3, 4))
qs.append(Q(nid(), "math", "polar form",
    "The complex number −3 + j4 in polar form is:",
    [f"5 ∠{fmt(ang, sig=4)}°", "5 ∠−53.1°", "5 ∠53.1°", "7 ∠126.9°"], 0,
    f"Magnitude √(3² + 4²) = 5. The angle is measured from the positive real axis; the point lies in the second quadrant, so the angle is 180° − atan(4/3) = 180° − 53.1° = {fmt(ang, sig=4)}°. "
    f"A calculator's atan(4/−3) returns −53.1°, which is the fourth-quadrant angle of 3 − j4, not of −3 + j4; always check the quadrant.",
    "Mathematics, complex numbers (rectangular to polar)", 1))

# --------------------------------------------------------------- discrete mathematics
comb = math.comb(10, 3)
opts, ans = numeric_options(float(comb), [720.0, 30.0, 1000.0], "")
qs.append(Q(nid(), "math", "combinations",
    "The number of ways to choose a committee of 3 people from a group of 10, where the order of selection does not matter, is:",
    opts, ans,
    f"C(10, 3) = 10!/(3! 7!) = (10 × 9 × 8)/(3 × 2 × 1) = {fmt(float(comb))}. "
    f"The option 720 is the number of ordered selections, P(10, 3) = 10 × 9 × 8, which counts each committee 3! = 6 times; 1,000 is 10³, selection with replacement.",
    "Mathematics, discrete mathematics (combinations and permutations)", 1))

gsum = sum(0.5**i for i in range(200))
assert abs(gsum - 2) < 1e-12
opts, ans = numeric_options(2.0, [1.0, 1.5, 4.0], "")
qs.append(Q(nid(), "math", "geometric series",
    "The sum of the infinite geometric series 1 + 1/2 + 1/4 + 1/8 + … is:",
    opts, ans,
    "For |r| < 1 the infinite geometric series sums to a/(1 − r) = 1/(1 − 1/2) = 2. The partial sums 1, 1.5, 1.75, 1.875, … approach 2 without reaching it. "
    "The option 1.5 is the sum of the first two terms only.",
    "Mathematics, discrete mathematics (series)", 1))

union = 30 + 20 - 5
opts, ans = numeric_options(float(union), [50.0, 55.0, 40.0], "")
qs.append(Q(nid(), "math", "set operations",
    "In a class, 30 students take circuits, 20 take programming, and 5 take both. The number of students taking at least one of the two courses is:",
    opts, ans,
    f"Inclusion-exclusion: |A ∪ B| = |A| + |B| − |A ∩ B| = 30 + 20 − 5 = {fmt(float(union))}. Adding the two counts alone (50) counts the 5 students in both courses twice. "
    f"The option 55 adds the intersection instead of subtracting it.",
    "Mathematics, discrete mathematics (sets, inclusion-exclusion)", 1))

# ------------------------------------------------------------------ analytic geometry
d = math.sqrt((4 - 1) ** 2 + (6 - 2) ** 2 + (3 - 3) ** 2)
assert d == 5
qs.append(Q(nid(), "math", "distance in space",
    "The distance between the points (1, 2, 3) and (4, 6, 3) is:",
    ["5", "7", "√7", "25"], 0,
    "Distance = √[(4 − 1)² + (6 − 2)² + (3 − 3)²] = √(9 + 16 + 0) = √25 = 5. The z-coordinates are equal, so the points lie in a plane parallel to the xy-plane and the 3-4-5 triangle appears. "
    "The option 7 adds the coordinate differences; 25 is the squared distance.",
    "Mathematics, analytic geometry (distance formula)", 1))

qs.append(Q(nid(), "math", "perpendicular lines",
    "The slope of a line perpendicular to y = 2x + 1 is:",
    ["−1/2", "1/2", "−2", "2"], 0,
    "Perpendicular lines have slopes whose product is −1, so the perpendicular slope is −1/2: the negative reciprocal of 2. A line with slope 2 would be parallel, and −2 is the negative but not the reciprocal.",
    "Mathematics, analytic geometry (slopes of perpendicular lines)", 1))

qs.append(Q(nid(), "math", "circles",
    "The circle x² + y² − 4x + 6y − 12 = 0 has center and radius:",
    ["center (2, −3), radius 5", "center (−2, 3), radius 5", "center (2, −3), radius 12", "center (4, −6), radius √12"], 0,
    "Complete the squares: (x² − 4x + 4) + (y² + 6y + 9) = 12 + 4 + 9, so (x − 2)² + (y + 3)² = 25. The center is (2, −3) and the radius is √25 = 5. "
    "The sign of the center coordinates is the opposite of the signs in the squared binomials, which is the usual slip behind the option (−2, 3).",
    "Mathematics, analytic geometry (equation of a circle)", 2))

# ------------------------------------------------------------------------ calculus
assert sp.simplify(sp.diff(x**2 * sp.sin(x), x) - (2 * x * sp.sin(x) + x**2 * sp.cos(x))) == 0
qs.append(Q(nid(), "math", "differentiation",
    "The derivative of f(x) = x² sin x is:",
    ["2x sin x + x² cos x", "2x cos x", "2x sin x − x² cos x", "x² cos x"], 0,
    "Apply the product rule, (uv)′ = u′v + uv′, with u = x² and v = sin x: u′ = 2x and v′ = cos x, so f′(x) = 2x sin x + x² cos x. "
    "The option 2x cos x differentiates each factor and multiplies, which is not a rule; the sign in the third option belongs to the derivative of cos x, not sin x.",
    "Mathematics, differential calculus (product rule)", 1))

assert sp.integrate(sp.sin(x), (x, 0, sp.pi)) == 2
qs.append(Q(nid(), "math", "definite integrals",
    "The value of the integral of sin x from 0 to π is:",
    ["0", "1", "2", "π"], 2,
    "∫₀^π sin x dx = [−cos x]₀^π = −cos π − (−cos 0) = 1 + 1 = 2. Geometrically it is the area under one positive arch of the sine curve. The integral from 0 to 2π would be 0, since the second arch is negative.",
    "Mathematics, integral calculus (definite integrals)", 1))

assert sp.simplify(sp.diff(sp.exp(x**2) / 2, x) - x * sp.exp(x**2)) == 0
qs.append(Q(nid(), "math", "integration by substitution",
    "The indefinite integral of x e^(x²) with respect to x is:",
    ["½ e^(x²) + C", "e^(x²) + C", "x² e^(x²)/2 + C", "2x e^(x²) + C"], 0,
    "Substitute u = x², du = 2x dx, so x dx = du/2 and the integral becomes ½ ∫ e^u du = ½ e^u + C = ½ e^(x²) + C. Check by differentiating: the chain rule brings down 2x, which cancels the ½. "
    "The option e^(x²) + C has derivative 2x e^(x²), twice the integrand.",
    "Mathematics, integral calculus (substitution)", 2))

assert sp.limit(sp.sin(3 * x) / x, x, 0) == 3
qs.append(Q(nid(), "math", "limits",
    "The limit of sin(3x)/x as x approaches 0 is:",
    ["0", "1", "3", "undefined"], 2,
    "Write sin(3x)/x = 3 × sin(3x)/(3x). As x → 0, 3x → 0 and sin(3x)/(3x) → 1, so the limit is 3. L'Hôpital's rule gives the same: the ratio of derivatives is 3 cos(3x)/1 → 3. "
    "The form 0/0 is indeterminate, not undefined; the limit exists.",
    "Mathematics, calculus (limits, L'Hôpital's rule)", 1))

assert sp.diff(x**2 * y + y**3, y) == x**2 + 3 * y**2
qs.append(Q(nid(), "math", "partial derivatives",
    "For f(x, y) = x²y + y³, the partial derivative ∂f/∂y is:",
    ["x² + 3y²", "2xy + 3y²", "2xy", "x² + y³"], 0,
    "Differentiate with respect to y while treating x as a constant: ∂(x²y)/∂y = x² and ∂(y³)/∂y = 3y², so ∂f/∂y = x² + 3y². "
    "The option 2xy + 3y² mixes in ∂f/∂x = 2xy; the partial with respect to x alone is 2xy.",
    "Mathematics, differential calculus (partial derivatives)", 1))

crit = sp.solve(sp.diff(x**3 - 3 * x, x), x)
assert set(crit) == {-1, 1}
assert sp.diff(x**3 - 3 * x, x, 2).subs(x, 1) == 6
qs.append(Q(nid(), "math", "maxima and minima",
    "The function f(x) = x³ − 3x has a local minimum at:",
    ["x = −1, where f = 2", "x = 1, where f = −2", "x = 0, where f = 0", "x = √3, where f = 0"], 1,
    "f′(x) = 3x² − 3 = 0 gives x = ±1. The second derivative f″(x) = 6x is negative at x = −1 (a local maximum, f = 2) and positive at x = 1 (a local minimum, f = 1 − 3 = −2). "
    "x = 0 is an inflection point, where f″ changes sign, not an extremum.",
    "Mathematics, differential calculus (critical points, second-derivative test)", 1))

area = sp.integrate(x - x**2, (x, 0, 1))
assert area == sp.Rational(1, 6)
qs.append(Q(nid(), "math", "area between curves",
    "The area of the region enclosed between y = x and y = x² is:",
    ["1/6", "1/3", "1/2", "1"], 0,
    "The curves meet at x = 0 and x = 1, and between them the line lies above the parabola. Area = ∫₀¹ (x − x²) dx = [x²/2 − x³/3]₀¹ = 1/2 − 1/3 = 1/6. "
    "The option 1/2 is the area under the line alone; 1/3 the area under the parabola.",
    "Mathematics, integral calculus (area between curves)", 2))

# --------------------------------------------------- ordinary differential equations
y1 = 3 * math.exp(-2 * 1)
opts, ans = numeric_options(y1, [3 * math.exp(-1), 3 * math.exp(-0.5), 1.5], "")
qs.append(Q(nid(), "math", "first-order linear ODE",
    "The solution of dy/dt + 2y = 0 with y(0) = 3, evaluated at t = 1, is most nearly:",
    opts, ans,
    f"The equation is separable: dy/y = −2 dt, so ln y = −2t + C and y = 3e^(−2t) with the initial condition. At t = 1, y = 3e⁻² = {fmt(y1)}. "
    f"The option {fmt(3*math.exp(-1))} uses e⁻¹, as if the coefficient were 1; 1.5 halves the initial value instead of decaying it exponentially.",
    "Mathematics, ordinary differential equations (first-order, separable)", 1))

qs.append(Q(nid(), "math", "second-order ODE, complex roots",
    "The general solution of y″ + 4y = 0 is:",
    ["y = A cos 2t + B sin 2t", "y = A e^(2t) + B e^(−2t)", "y = A + B e^(−4t)", "y = (A + Bt) e^(−2t)"], 0,
    "The characteristic equation r² + 4 = 0 has roots r = ±2j: purely imaginary, so the solution oscillates without decay at angular frequency 2. "
    "The option with e^(±2t) solves y″ − 4y = 0 (real roots ±2); the repeated-root form (A + Bt)e^(−2t) solves y″ + 4y′ + 4y = 0.",
    "Mathematics, ordinary differential equations (second-order, characteristic equation)", 2))

r = sp.solve(sp.Symbol("r") ** 2 + 5 * sp.Symbol("r") + 6, sp.Symbol("r"))
assert set(r) == {-2, -3}
qs.append(Q(nid(), "math", "second-order ODE, real roots",
    "The general solution of y″ + 5y′ + 6y = 0 is:",
    ["y = A e^(−2t) + B e^(−3t)", "y = A e^(2t) + B e^(3t)", "y = A cos 2t + B sin 3t", "y = (A + Bt) e^(−5t)"], 0,
    "The characteristic equation r² + 5r + 6 = (r + 2)(r + 3) = 0 has distinct real roots r = −2 and r = −3, so y = A e^(−2t) + B e^(−3t): two decaying exponentials, an overdamped response. "
    "The option with positive exponents would grow; the repeated-root form needs a double root.",
    "Mathematics, ordinary differential equations (second-order, distinct real roots)", 1))

qs.append(Q(nid(), "math", "particular solutions",
    "For the equation dy/dt + y = 2, the steady-state (particular) solution is:",
    ["y = 2", "y = 2t", "y = 2e^(−t)", "y = 0"], 0,
    "For a constant forcing term try a constant: y_p = c gives 0 + c = 2, so y_p = 2. The complete solution is y = 2 + A e^(−t): the homogeneous part decays with time constant 1 and the response settles at 2. "
    "The option 2e^(−t) is a homogeneous solution, which satisfies dy/dt + y = 0, not = 2.",
    "Mathematics, ordinary differential equations (particular solution, constant forcing)", 1))

# ------------------------------------------------------------------- linear algebra
det = sp.Matrix([[2, 3], [1, 4]]).det()
assert det == 5
qs.append(Q(nid(), "math", "determinants",
    "The determinant of the matrix [[2, 3], [1, 4]] (rows 2, 3 and 1, 4) is:",
    ["5", "8", "11", "−5"], 0,
    "For a 2 × 2 matrix, det = ad − bc = (2)(4) − (3)(1) = 8 − 3 = 5. A nonzero determinant means the matrix is invertible and the system it represents has a unique solution. "
    "The option 11 adds the products; 8 is the main-diagonal product alone.",
    "Mathematics, linear algebra (determinants)", 1))

eig = sp.Matrix([[4, 1], [2, 3]]).eigenvals()
assert set(eig) == {2, 5}
qs.append(Q(nid(), "math", "eigenvalues",
    "The eigenvalues of the matrix [[4, 1], [2, 3]] (rows 4, 1 and 2, 3) are:",
    ["2 and 5", "4 and 3", "1 and 6", "−2 and −5"], 0,
    "Solve det(A − λI) = (4 − λ)(3 − λ) − 2 = λ² − 7λ + 10 = (λ − 2)(λ − 5) = 0, so λ = 2 and λ = 5. "
    "Check: the eigenvalues sum to the trace (7) and multiply to the determinant (10). The diagonal entries 4 and 3 are eigenvalues only for a triangular matrix.",
    "Mathematics, linear algebra (eigenvalues of a 2 × 2 matrix)", 2))

sol = sp.solve([2 * x + y - 5, x - y - 1], [x, y])
assert sol == {x: 2, y: 1}
qs.append(Q(nid(), "math", "systems of linear equations",
    "The solution of the system 2x + y = 5 and x − y = 1 is:",
    ["x = 2, y = 1", "x = 1, y = 3", "x = 3, y = −1", "x = 2, y = −1"], 0,
    "Add the equations to eliminate y: 3x = 6, so x = 2; then y = x − 1 = 1. Check in the first equation: 4 + 1 = 5. "
    "By Cramer's rule the same follows from determinants: x = det([[5, 1], [1, −1]])/det([[2, 1], [1, −1]]) = (−6)/(−3) = 2.",
    "Mathematics, linear algebra (solving linear systems)", 1))

# ------------------------------------------------------------------- vector analysis
dot = sum(a * b for a, b in zip((1, 2, 3), (4, -5, 6)))
assert dot == 12
opts, ans = numeric_options(float(dot), [32.0, -12.0, 22.0], "")
qs.append(Q(nid(), "math", "dot product",
    "The dot product of the vectors (1, 2, 3) and (4, −5, 6) is:",
    opts, ans,
    f"Multiply corresponding components and add: (1)(4) + (2)(−5) + (3)(6) = 4 − 10 + 18 = {fmt(float(dot))}. A positive dot product means the angle between the vectors is less than 90°. "
    f"The option 32 ignores the minus sign; 22 drops the middle term; −12 has the overall sign reversed.",
    "Mathematics, vector analysis (dot product)", 1))

cross = sp.Matrix([2, 1, 0]).cross(sp.Matrix([1, 3, 0]))
assert list(cross) == [0, 0, 5]
qs.append(Q(nid(), "math", "cross product",
    "The cross product (2, 1, 0) × (1, 3, 0) is:",
    ["(0, 0, 5)", "(0, 0, −5)", "(5, 0, 0)", "(2, 3, 0)"], 0,
    "Both vectors lie in the xy-plane, so their cross product points along z: the z-component is a_x b_y − a_y b_x = (2)(3) − (1)(1) = 5, giving (0, 0, 5). "
    "The sign follows the right-hand rule; reversing the order of the vectors gives (0, 0, −5). The magnitude 5 is also the area of the parallelogram the vectors span.",
    "Mathematics, vector analysis (cross product)", 1))

grad = [sp.diff(x**2 * y, v).subs({x: 1, y: 2}) for v in (x, y)]
assert grad == [4, 1]
qs.append(Q(nid(), "math", "gradient",
    "The gradient of f(x, y) = x²y at the point (1, 2) is:",
    ["(4, 1)", "(2, 1)", "(4, 2)", "(1, 4)"], 0,
    "∇f = (∂f/∂x, ∂f/∂y) = (2xy, x²). At (1, 2): (2 × 1 × 2, 1²) = (4, 1). The gradient points in the direction of steepest increase of f and is perpendicular to the level curve through the point. "
    "The option (4, 2) uses y for ∂f/∂y; (2, 1) forgets to multiply by y in the x-component.",
    "Mathematics, vector analysis (gradient)", 1))

assert len(qs) == 31, len(qs)
write_batch(qs)
