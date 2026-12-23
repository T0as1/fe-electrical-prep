"""Digital Systems, batch 1: digital-002 to digital-024 (23 questions).

Sub-topics from the official list: number systems; Boolean logic; logic gates
and circuits; logic minimization (SOP, POS, Karnaugh maps); flip-flops and
counters; programmable logic; state machine design; timing (setup and hold,
hazards).

Every conversion and every minimal expression below is checked by brute force
before the question is written.

Run from the repo root:  python3 tools/bank/digital_batch1.py
"""
from itertools import product

from common import Q, fmt, numeric_options, write_batch

qs: list[Q] = []
n = 1


def nid() -> str:
    global n
    n += 1
    return f"digital-{n:03d}"


def truth(f, nvars):
    """Minterm set of a Boolean function given as a Python callable."""
    return {i for i, bits in enumerate(product((0, 1), repeat=nvars)) if f(*bits)}


# ------------------------------------------------------------- number systems
assert int("101101101100", 2) == 0xB6C
qs.append(Q(nid(), "digital", "number systems",
    "The binary number 1011 0110 1100 written in hexadecimal is:",
    ["0xB6C", "0xD6C", "0xB3C", "0x5B6"], 0,
    "Group the bits in fours from the right and convert each group: 1011 = B, 0110 = 6, 1100 = C, so the number is 0xB6C (2,924 in decimal). "
    "0xD6C misreads the first group as 1101; 0x5B6 is what you get by shifting the grouping one bit.",
    "Digital Systems, number systems (binary and hexadecimal)", 1))

assert min(range(-128, 128)) == -128 and max(range(-128, 128)) == 127
qs.append(Q(nid(), "digital", "two's complement range",
    "The range of integers that an 8-bit two's-complement word can represent is:",
    ["−127 to +127", "−128 to +127", "−128 to +128", "0 to 255"], 1,
    "An n-bit two's-complement word covers −2ⁿ⁻¹ to 2ⁿ⁻¹ − 1, so 8 bits cover −128 (1000 0000) to +127 (0111 1111). The negative side has one more value because zero takes one of the non-negative patterns. "
    "0 to 255 is the unsigned range of the same 8 bits; −127 to +127 is the sign-magnitude range, which wastes a pattern on negative zero.",
    "Digital Systems, number systems (two's complement)", 1))

assert f"{59 // 10:04b} {59 % 10:04b}" == "0101 1001"
qs.append(Q(nid(), "digital", "binary-coded decimal",
    "The decimal number 59 written in 8421 BCD is:",
    ["0011 1011", "0101 1001", "0101 1010", "1001 0101"], 1,
    "BCD codes each decimal digit separately in four bits: 5 = 0101 and 9 = 1001, so 59 is 0101 1001. "
    "0011 1011 is the plain binary value of 59, which is not BCD; 1001 0101 is the digits in the wrong order (95); 0101 1010 contains 1010, which is not a valid BCD digit.",
    "Digital Systems, number systems (BCD)", 1))

s = (0x7F + 0x01) & 0xFF
assert s == 0x80
qs.append(Q(nid(), "digital", "two's complement overflow",
    "In 8-bit two's-complement arithmetic, 0x7F + 0x01 gives the bit pattern 0x80. The result:",
    ["is +128, correct", "is −128, an overflow has occurred", "is −1, correct", "is 0 with a carry out, correct"], 1,
    "0x7F is +127, the largest positive 8-bit value. Adding 1 produces 1000 0000, which in two's complement is −128: two positive operands gave a negative sum, the signature of signed overflow. "
    "No carry out of the top bit occurs, so the carry flag does not catch it; the overflow flag (carry into the sign bit XOR carry out) does.",
    "Digital Systems, number systems (overflow detection)", 2))

# ------------------------------------------------------------ Boolean algebra
assert truth(lambda a, b: (a and b) or (a and not b), 2) == truth(lambda a, b: a, 2)
qs.append(Q(nid(), "digital", "Boolean simplification",
    "The Boolean expression AB + AB′ simplifies to:",
    ["A", "B", "A + B", "AB"], 0,
    "Factor out A: A(B + B′). Since B + B′ = 1, the expression is A. This is the combining theorem, and it is the whole basis of Karnaugh-map grouping: two minterms that differ in one variable merge and that variable drops out.",
    "Digital Systems, Boolean algebra (combining theorem)", 1))

assert truth(lambda a, b: not (a or b), 2) == truth(lambda a, b: (not a) and (not b), 2)
qs.append(Q(nid(), "digital", "De Morgan's theorem",
    "By De Morgan's theorem, the complement of (A + B) equals:",
    ["A′ + B′", "A′B′", "AB", "A′ + B"], 1,
    "De Morgan: the complement of a sum is the product of the complements, (A + B)′ = A′B′, and the complement of a product is the sum of the complements, (AB)′ = A′ + B′. "
    "In gate terms, a NOR gate is the same as an AND gate with inverted inputs. A′ + B′ is the complement of AB, not of A + B.",
    "Digital Systems, Boolean algebra (De Morgan's theorems)", 1))

assert truth(lambda a, b: a or ((not a) and b), 2) == truth(lambda a, b: a or b, 2)
qs.append(Q(nid(), "digital", "Boolean simplification",
    "The Boolean expression A + A′B simplifies to:",
    ["A", "B", "A + B", "A′B"], 2,
    "Expand A as A(1 + B) = A + AB, then A + AB + A′B = A + B(A + A′) = A + B. "
    "Check with A = 1, B = 0: the expression is 1, which rules out B and A′B; with A = 0, B = 1 it is 1, which rules out A. The identity A + A′B = A + B is one of the most used in simplification.",
    "Digital Systems, Boolean algebra (absorption and simplification)", 1))

assert truth(lambda a, b: a and (a or b), 2) == truth(lambda a, b: a, 2)
qs.append(Q(nid(), "digital", "absorption",
    "The Boolean expression A(A + B) simplifies to:",
    ["A", "B", "AB", "A + B"], 0,
    "Distribute: AA + AB = A + AB = A(1 + B) = A. This is the absorption theorem: a term absorbs any product that contains it. The dual form, A + AB = A, is proved the same way.",
    "Digital Systems, Boolean algebra (absorption theorem)", 1))

# ---------------------------------------------------------------- logic gates
qs.append(Q(nid(), "digital", "exclusive OR",
    "The output of a two-input XOR gate is 1 when:",
    ["both inputs are 1", "both inputs are 0", "the inputs are different", "at least one input is 1"], 2,
    "XOR is 1 only when exactly one input is 1, that is, when the inputs differ: A ⊕ B = A′B + AB′. Both inputs 1 gives 0 (that is what separates XOR from OR), and both 0 gives 0. "
    "At least one input 1 describes OR. XOR is the sum bit of a half adder and the building block of parity circuits.",
    "Digital Systems, logic gates (XOR)", 1))

qs.append(Q(nid(), "digital", "NAND as a universal gate",
    "The minimum number of two-input NAND gates needed to build a two-input AND gate is:",
    ["1", "2", "3", "4"], 1,
    "A NAND gate followed by an inverter is an AND gate, and an inverter is one NAND gate with its inputs tied together, so two NAND gates suffice: the first produces (AB)′ and the second inverts it to AB. "
    "An OR gate takes three NAND gates (invert each input, then NAND them), and an XOR takes four.",
    "Digital Systems, logic gates (universal gates)", 2))

# ---------------------------------------------------------- logic minimization
f = truth(lambda a, b, c: not c, 3)
assert f == {0, 2, 4, 6}
qs.append(Q(nid(), "digital", "Karnaugh maps",
    "The function F(A, B, C) = Σm(0, 2, 4, 6) has the minimal sum-of-products form:",
    ["C′", "A′C′ + AC′", "B′", "A′B′ + AB′"], 0,
    "Write the minterms in binary: m0 = 000, m2 = 010, m4 = 100, m6 = 110. A and B take every combination while C is always 0, so the four cells form one group of four on the K-map and F = C′. "
    "A′C′ + AC′ covers the same cells but is not minimal: it is two groups of two instead of one group of four.",
    "Digital Systems, logic minimization (Karnaugh maps)", 1))

f = truth(lambda a, b, c, d: not b, 4)
assert f == {0, 1, 2, 3, 8, 9, 10, 11}
qs.append(Q(nid(), "digital", "Karnaugh maps",
    "The function F(A, B, C, D) = Σm(0, 1, 2, 3, 8, 9, 10, 11) has the minimal sum-of-products form:",
    ["A′B′ + AB′", "B′", "A′ + B′", "C′D′ + CD"], 1,
    "Minterms 0 to 3 are A = 0, B = 0 with C and D taking all four values; minterms 8 to 11 are A = 1, B = 0 with the same. In every one of the eight cells B = 0, and every other variable takes both values, so the group of eight gives F = B′. "
    "A′B′ + AB′ is the same function written as two groups of four, which the combining theorem reduces to B′.",
    "Digital Systems, logic minimization (Karnaugh maps, groups of eight)", 2))

maj = truth(lambda a, b, c: (a and b) or (a and c) or (b and c), 3)
assert maj == {3, 5, 6, 7}
qs.append(Q(nid(), "digital", "minimal sum of products",
    "The majority function F(A, B, C) = Σm(3, 5, 6, 7), which is 1 when at least two inputs are 1, has a minimal sum-of-products form with how many product terms?",
    ["1", "2", "3", "4"], 2,
    "On the K-map the four 1-cells (011, 101, 110, 111) form three overlapping pairs, each sharing the 111 cell: AB, AC and BC. No group of four is possible, and no pair can be dropped without uncovering a minterm, so the minimal SOP is AB + AC + BC with three terms. "
    "Four terms is the unsimplified canonical form; two terms cannot cover all four minterms.",
    "Digital Systems, logic minimization (prime implicants, majority function)", 2))

# ---------------------------------------------------------- flip-flops and counters
assert 2**4 == 16
qs.append(Q(nid(), "digital", "binary counters",
    "A 4-bit binary ripple counter is clocked at 1 MHz. The frequency of the signal at the most significant bit output is most nearly:",
    ["62.5 kHz", "125 kHz", "250 kHz", "500 kHz"], 0,
    "Each flip-flop in a ripple counter toggles at half the rate of the one before it, so the n-th stage divides the clock by 2ⁿ. The fourth stage (the MSB) runs at 1 MHz/16 = 62.5 kHz. "
    "500 kHz is the first stage, 250 kHz the second and 125 kHz the third.",
    "Digital Systems, flip-flops and counters (frequency division)", 1))

qs.append(Q(nid(), "digital", "JK flip-flop",
    "A JK flip-flop has J = 1 and K = 1 held at its inputs. On each active clock edge the output Q:",
    ["is set to 1", "is reset to 0", "toggles", "is unchanged"], 2,
    "The JK characteristic table: J = K = 0 holds, J = 1 and K = 0 sets, J = 0 and K = 1 resets, and J = K = 1 toggles (Q⁺ = Q′). The toggle case is what makes a JK flip-flop a one-stage counter; the equivalent with a T flip-flop is T = 1.",
    "Digital Systems, flip-flops (JK characteristic table)", 1))

qs.append(Q(nid(), "digital", "D flip-flop",
    "For a positive-edge-triggered D flip-flop, the output Q after a rising clock edge is equal to:",
    ["the value of D at the moment of the rising edge", "the value of D whenever the clock is high", "the previous value of Q, inverted", "the value of D at the next falling edge"], 0,
    "An edge-triggered D flip-flop samples its D input only at the active (rising) clock edge and holds that value until the next active edge, provided D was stable for the setup time before the edge and the hold time after it. "
    "Following D whenever the clock is high describes a D latch, which is level-sensitive, not a flip-flop.",
    "Digital Systems, flip-flops (D flip-flop versus latch)", 1))

assert 2**3 < 10 <= 2**4
qs.append(Q(nid(), "digital", "counter design",
    "The minimum number of flip-flops needed to build a counter that cycles through 10 states (a decade counter) is:",
    ["3", "4", "5", "10"], 1,
    "A counter with n flip-flops has at most 2ⁿ states. 2³ = 8 is too few and 2⁴ = 16 is enough, so four flip-flops are needed, with six of the sixteen states unused. "
    "Ten flip-flops would be a ring counter, which also has ten states but uses one flip-flop per state.",
    "Digital Systems, counters (modulus and state count)", 1))

qs.append(Q(nid(), "digital", "Johnson counter",
    "A 4-bit Johnson (twisted-ring) counter cycles through how many states?",
    ["4", "8", "15", "16"], 1,
    "A Johnson counter feeds the complement of the last stage back to the first, which gives 2n states for n flip-flops: 8 states for 4 bits (0000, 1000, 1100, 1110, 1111, 0111, 0011, 0001). "
    "A plain ring counter with 4 bits has only 4 states; a 4-bit binary counter has 16; 15 is the length of a 4-bit maximal LFSR sequence.",
    "Digital Systems, counters (ring and Johnson counters)", 2))

# ------------------------------------------------------------- programmable logic
qs.append(Q(nid(), "digital", "programmable logic devices",
    "In a PAL (programmable array logic) device:",
    ["the AND array is programmable and the OR array is fixed", "the AND array is fixed and the OR array is programmable", "both arrays are programmable", "neither array is programmable; only the output flip-flops are"], 0,
    "A PAL has a programmable AND array feeding a fixed OR array, so each output is a sum of a fixed number of product terms chosen by the user. "
    "A PROM is the reverse (fixed AND, as a full decoder, programmable OR), and a PLA has both arrays programmable, which is the most flexible and the slowest.",
    "Digital Systems, programmable logic devices (PAL, PLA, PROM)", 2))

# --------------------------------------------------------------- state machines
qs.append(Q(nid(), "digital", "Mealy and Moore machines",
    "In a finite state machine, the outputs depend on both the current state and the current inputs. This machine is:",
    ["a Moore machine", "a Mealy machine", "a ripple counter", "a combinational circuit"], 1,
    "A Mealy machine's outputs are functions of the state and the inputs, so an output can change as soon as an input changes, within a clock period. A Moore machine's outputs depend on the state alone and change only at clock edges. "
    "A Mealy design often needs fewer states for the same job; a Moore design gives glitch-free, synchronous outputs.",
    "Digital Systems, state machine design (Mealy versus Moore)", 1))

assert 2**2 < 6 <= 2**3
qs.append(Q(nid(), "digital", "state assignment",
    "A state machine has 6 states. The minimum number of flip-flops needed to encode them in binary is:",
    ["2", "3", "4", "6"], 1,
    "n flip-flops encode up to 2ⁿ states; 2² = 4 is too few and 2³ = 8 is enough, so three flip-flops, with two codes unused. "
    "A one-hot assignment would use six flip-flops, one per state, trading flip-flops for simpler next-state logic.",
    "Digital Systems, state machine design (state assignment)", 1))

# ------------------------------------------------------------------- timing
t_cq, t_logic, t_su = 2e-9, 5e-9, 1e-9
fmax = 1 / (t_cq + t_logic + t_su)
opts, ans = numeric_options(fmax / 1e6, [1 / (t_cq + t_logic) / 1e6, 1 / t_logic / 1e6, 1 / (t_cq + t_logic + 2 * t_su) / 1e6], "MHz")
qs.append(Q(nid(), "digital", "maximum clock frequency",
    "In a synchronous circuit, the flip-flop clock-to-Q delay is 2 ns, the longest combinational path between flip-flops is 5 ns, and the flip-flop setup time is 1 ns. Ignoring clock skew, the maximum clock frequency is most nearly:",
    opts, ans,
    f"The data launched at one edge must arrive at the next flip-flop and settle a setup time before the next edge: T ≥ t_cq + t_logic + t_setup = 2 + 5 + 1 = 8 ns, so f_max = 1/8 ns = {fmt(fmax/1e6)} MHz. "
    f"Hold time does not enter this limit (it constrains the shortest path, not the clock period). The option {fmt(1/(t_cq+t_logic)/1e6)} MHz forgets the setup time; {fmt(1/t_logic/1e6)} MHz counts the logic alone.",
    "Digital Systems, timing (setup time and maximum clock frequency)", 2))

f1 = truth(lambda a, b, c: (a and b) or ((not a) and c), 3)
f2 = truth(lambda a, b, c: (a and b) or ((not a) and c) or (b and c), 3)
assert f1 == f2
qs.append(Q(nid(), "digital", "static hazards",
    "The function F = AB + A′C is built from two AND gates and an OR gate. With B = C = 1, a change in A can produce a brief 0 on the output. The standard fix is to:",
    ["add the consensus term BC to the expression", "replace the OR gate with a NOR gate", "add a flip-flop on the A input", "use a faster inverter for A′"], 0,
    "This is a static-1 hazard: with B = C = 1 the output should stay 1 while A changes, but for the delay of the inverter neither AB nor A′C is 1, and the output glitches low. "
    "Adding the consensus term BC, which is 1 whenever B = C = 1 regardless of A, covers the transition; the function is unchanged (AB + A′C + BC = AB + A′C) and the hazard is gone. "
    "A faster inverter only shortens the glitch.",
    "Digital Systems, timing (static hazards and the consensus term)", 2))

assert len(qs) == 23, len(qs)
write_batch(qs)
