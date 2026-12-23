"""Quality pass, part 3: the easiest Digital Systems, Software Engineering,
Computer Systems and Computer Networks questions rewritten in place (same
ids) as problems that take a step or two. Numbers computed here.

Run from tools/bank:  python3 rewrite_digital.py
"""
import math

from common import Q, fmt, numeric_options, replace_questions

qs: list[Q] = []

# ---------------------------------------------------------------- digital
a8, b8 = 0x5A, 0xC3
total = a8 + b8
res = total & 0xFF
carry = total >> 8
sa = a8 - 256 if a8 >= 128 else a8
sb = b8 - 256 if b8 >= 128 else b8
assert sa + sb == 29 and res == 0x1D and carry == 1
qs.append(Q("digital-001", "digital", "two's complement arithmetic",
    "In an 8-bit two's-complement adder, 5A₁₆ + C3₁₆ produces:",
    ["1D₁₆ with the carry flag set and no overflow: 90 + (−61) = 29", "1D₁₆ with the overflow flag set", "11D₁₆, a 9-bit result that must be kept", "E7₁₆: the operands cannot be added because their signs differ"], 0,
    "5A₁₆ = 0101 1010 = +90; C3₁₆ = 1100 0011 has its top bit set, so it is negative: its two's complement is 3D₁₆ = 61, making it −61. The binary sum 0101 1010 + 1100 0011 = 1 0001 1101: the low eight bits are 1D₁₆ = +29, which is the right answer (90 − 61 = 29), and the ninth bit is the carry out, which is simply discarded in two's complement. "
    "There is no overflow because the operands have opposite signs; overflow is only possible when two operands of the same sign give a result of the other sign. The carry flag matters for unsigned arithmetic (90 + 195 = 285 does not fit), not here.",
    "Digital Systems, number systems (two's-complement addition, carry versus overflow)", 2))

val = 0x3A7
assert val == 935 and oct(val) == '0o1647'
qs.append(Q("digital-002", "digital", "number base conversion",
    "The hexadecimal number 3A7₁₆ written in octal and in decimal is:",
    ["1647₈ and 935", "1647₈ and 936", "7247₈ and 935", "3247₈ and 919"], 0,
    "Go through binary: 3A7₁₆ = 0011 1010 0111₂. Regroup the same bits in threes from the right for octal: 001 110 100 111 = 1647₈. For decimal, weight the hex digits: 3 × 256 + 10 × 16 + 7 = 768 + 160 + 7 = 935. "
    "Check the octal: 1 × 512 + 6 × 64 + 4 × 8 + 7 = 512 + 384 + 32 + 7 = 935. The option 7247₈ groups the bits from the left instead of the right.",
    "Digital Systems, number systems (hexadecimal, octal and decimal conversion)", 2))

qs.append(Q("digital-004", "digital", "BCD arithmetic",
    "Two BCD numbers, 59 (0101 1001) and 27 (0010 0111), are added in a 4-bit binary adder with BCD correction. The corrected result is:",
    ["1000 0110 (86)", "1000 0000 (80)", "0111 0110 (76)", "0101 0110 (56)"], 0,
    "Add the units digits in binary: 1001 + 0111 = 1 0000, that is 16. Any digit sum above 9 (or one that produced a carry) is out of the BCD range, so add 6: 0000 + 0110 = 0110 with the carry 1 passed to the tens. Tens: 0101 + 0010 + 1 (carry) = 1000, which is 8 and needs no correction. The result is 1000 0110, the BCD code for 86, as 59 + 27 should be. "
    "The option 1000 0000 is the raw binary sum 0x80 = 128 before correction, which read as BCD would be the meaningless 80; the +6 correction skips the six unused codes 1010 to 1111.",
    "Digital Systems, number systems (BCD addition and correction)", 2))

qs.append(Q("digital-006", "digital", "Boolean simplification",
    "The function F(A, B, C) = A′B′C + A′BC + AB′C + ABC′ + ABC simplifies to:",
    ["C + AB", "AB + A′C", "C", "AC + B"], 0,
    "List the minterms: A′B′C = m₁, A′BC = m₃, AB′C = m₅, ABC′ = m₆, ABC = m₇, so F = Σm(1, 3, 5, 6, 7). On a three-variable K-map the four cells with C = 1 (m₁, m₃, m₅, m₇) form a group of four, which is simply C, and m₆ pairs with m₇ as AB. So F = C + AB. "
    "Algebraically: the first four terms with C factor as C(A′B′ + A′B + AB′ + AB) = C, and ABC′ + ABC = AB. The option AB + A′C leaves out AB′C; C alone leaves out ABC′.",
    "Digital Systems, combinational logic (Karnaugh map simplification)", 2))

qs.append(Q("digital-007", "digital", "De Morgan's theorems",
    "The complement of F = (A + B′)C + D′ is:",
    ["F′ = (A′B + C′)D", "F′ = (A′ + B)C′ + D", "F′ = A′BC′D", "F′ = (A′B)(C′)D"], 0,
    "Apply De Morgan's theorem from the outside in, swapping AND with OR and complementing each literal: F′ = [(A + B′)C]′ · (D′)′ = [(A + B′)′ + C′] · D = [A′B + C′] D. "
    "The option (A′ + B)C′ + D complements the literals but leaves the operators unchanged; A′BC′D ANDs everything, which is the complement of a different function, A + B′ + C + D′. A quick check: with D = 0, F = 1 for any A, B, C, so F′ must be 0 whenever D = 0, which only the first option guarantees.",
    "Digital Systems, Boolean algebra (De Morgan's theorems)", 2))

qs.append(Q("digital-008", "digital", "Boolean algebra",
    "The expression (A + B)(A + C) simplifies to:",
    ["A + BC", "A + B + C", "AB + AC", "A"], 0,
    "Multiply out: (A + B)(A + C) = AA + AC + AB + BC = A + AC + AB + BC = A(1 + C + B) + BC = A + BC. This is the distributive law of Boolean algebra in its less familiar form, A + BC = (A + B)(A + C), which has no counterpart in ordinary arithmetic. "
    "A check with A = 0: the expression becomes BC, so the answer must reduce to BC when A = 0, which rules out A + B + C and A. AB + AC = A(B + C) is wrong when A = 0 and B = C = 1.",
    "Digital Systems, Boolean algebra (distributive law, absorption)", 2))

qs.append(Q("digital-009", "digital", "Boolean algebra",
    "The expression A′B + AB′ + AB simplifies to:",
    ["A + B", "A ⊕ B", "AB", "A′ + B′"], 0,
    "Group the last two terms: AB′ + AB = A(B′ + B) = A, so the expression is A′B + A. Then A + A′B = (A + A′)(A + B) = A + B. Equivalently, the three minterms m₁, m₂, m₃ of two variables are all the cases except A = B = 0, which is exactly OR. "
    "A ⊕ B is only the first two terms, A′B + AB′; adding AB turns exclusive-OR into inclusive-OR. A′ + B′ is the NAND function, the complement of AB.",
    "Digital Systems, Boolean algebra (minterms, simplification)", 2))

byte = 0b10110110
ones = bin(byte).count('1')
qs.append(Q("digital-010", "digital", "parity",
    "A serial link uses even parity. The parity bit appended to the data byte 1011 0110 is:",
    ["1, because the byte has five 1s", "0, because the byte has five 1s", "1, because the byte has six 1s", "0, because even parity means the bit is always 0"], 0,
    f"Count the 1s in 1011 0110: {ones}. Even parity requires the nine bits together to hold an even number of 1s, so the parity bit must be 1, making six. The receiver recounts; if it finds an odd total, a single-bit error has occurred (two flipped bits would slip through, which is why parity only detects, and only odd numbers of, errors). "
    "A parity bit is an XOR of all the data bits: the XOR of five 1s is 1. With odd parity the bit would be 0 here.",
    "Digital Systems, error detection (parity bits)", 1))

qs.append(Q("digital-012", "digital", "Karnaugh maps",
    "The function F(A, B, C, D) = Σm(0, 2, 8, 10) has the minimal sum-of-products form:",
    ["B′D′", "A′B′D′ + AB′D′", "B′ + D′", "A′D′ + AD′"], 0,
    "On a four-variable K-map (rows AB = 00, 01, 11, 10; columns CD = 00, 01, 11, 10) the four minterms are the four corners: m₀ (0000), m₂ (0010), m₈ (1000) and m₁₀ (1010). The map wraps round at its edges, so the four corners form one group of four. In all of them B = 0 and D = 0 while A and C take both values, so F = B′D′. "
    "The option A′B′D′ + AB′D′ uses two groups of two where one group of four fits; B′ + D′ would cover twelve cells; A′D′ + AD′ = D′ covers eight.",
    "Digital Systems, combinational logic (Karnaugh maps, wrap-around groups)", 2))

t_ff = 10e-9
fmax = 1 / (4 * t_ff)
qs.append(Q("digital-015", "digital", "ripple counters",
    "A 4-bit ripple (asynchronous) counter is built from flip-flops with a clock-to-output delay of 10 ns each. The highest clock frequency at which every count is settled before the next clock edge is most nearly:",
    *numeric_options(fmax / 1e6, [1 / t_ff / 1e6, fmax / 16 / 1e6, 1 / (3 * t_ff) / 1e6], "MHz"),
    f"In a ripple counter each stage is clocked by the previous stage's output, so a change can take 4 × 10 = 40 ns to reach the last flip-flop. For the count to be valid before the next edge, the period must exceed 40 ns: f_max = 1/40 ns = {fmt(fmax / 1e6)} MHz. The MSB then toggles at f/16, {fmt(fmax / 16 / 1e6)} MHz. "
    f"A synchronous counter clocks every stage at once and is limited by one flip-flop delay plus the next-state logic, so it could run close to {fmt(1 / t_ff / 1e6)} MHz; that is why ripple counters are kept for slow or low-power jobs. The option {fmt(1 / (3 * t_ff) / 1e6)} MHz counts three stages instead of four.",
    "Digital Systems, sequential logic (ripple counter speed, propagation delay)", 2))

qs.append(Q("digital-016", "digital", "JK flip-flops",
    "Three JK flip-flops, each with J = K = 1, are cascaded so that each stage's Q output clocks the next. With an 8 kHz clock on the first stage, the output of the third stage is a square wave of:",
    ["1 kHz", "2 kHz", "2.67 kHz", "24 kHz"], 0,
    "With J = K = 1 a JK flip-flop toggles on every active clock edge, so its output is a square wave at half the clock frequency: 8 kHz becomes 4 kHz after the first stage, 2 kHz after the second and 1 kHz after the third. Three toggle stages divide by 2³ = 8; the chain is a 3-bit ripple counter, and the outputs read together count 0 to 7. "
    "Each output has a 50% duty cycle regardless of the input's duty cycle, which makes toggle stages useful for cleaning up clocks as well as dividing them. The option 2.67 kHz divides by 3 instead of by 2³.",
    "Digital Systems, sequential logic (toggle flip-flops, frequency division)", 2))

qs.append(Q("digital-017", "digital", "flip-flop timing",
    "A positive-edge-triggered D flip-flop has a setup time of 2 ns, a hold time of 1 ns and a clock-to-Q delay of 3 ns. Its D input changes from 0 to 1 just 1.5 ns before a rising clock edge and stays there. After the edge, Q:",
    ["may be 0, 1 or briefly undefined, because the setup time was violated", "is 1 after the 3 ns clock-to-Q delay, since D was 1 at the edge", "is 0, because D was not held for 1 ns before the edge", "is 1 immediately at the edge, with no delay"], 0,
    "The setup time is how long D must be stable before the edge: 2 ns. A change 1.5 ns before the edge violates it, so the flip-flop is not guaranteed to capture either value; it may settle to 0 or 1 after an unpredictable delay, or hover between levels for a while (metastability). Designs avoid this by making sure every path reaches D at least t_setup before the edge, and by passing truly asynchronous inputs through synchronizer flip-flops. "
    "Had D changed 2 ns or more before the edge and stayed for at least the 1 ns hold time afterward, Q would become 1 three nanoseconds after the edge. Hold time concerns changes after the edge, not before.",
    "Digital Systems, sequential logic (setup and hold times, metastability)", 2))

# ---------------------------------------------------------------- software
n_big = 1e6
ratio = n_big / math.log2(n_big)
qs.append(Q("software-001", "software", "algorithm complexity",
    "For an input of n = 10⁶ items, an O(n²) algorithm needs roughly how many times as many basic operations as an O(n log₂ n) algorithm (taking the constants as equal)?",
    *numeric_options(ratio, [n_big, math.log2(n_big), n_big / 2]),
    f"The ratio is n²/(n log₂ n) = n/log₂ n. With n = 10⁶, log₂ 10⁶ ≈ {fmt(math.log2(n_big))}, so the ratio is 10⁶/{fmt(math.log2(n_big))} ≈ {fmt(ratio)}. At a billion operations a second the n log n algorithm finishes in about {fmt(n_big * math.log2(n_big) / 1e9, '', 2)} s and the quadratic one in about {fmt(n_big ** 2 / 1e9 / 60)} minutes. "
    f"That gap is why sorting uses merge sort, heapsort or quicksort (n log n on average) rather than bubble or insertion sort (n²) once the data is large. The option {fmt(math.log2(n_big))} is the logarithm alone; {fmt(n_big)} forgets to divide by it.",
    "Software Engineering, algorithm analysis (comparing growth rates)", 2))

qs.append(Q("software-005", "software", "binary search trees",
    "The keys 50, 30, 70, 20, 40, 60, 80 and 35 are inserted in that order into an empty binary search tree. The depth of the node holding 35 (the root has depth 0) and the in-order successor of 30 are:",
    ["depth 3; successor 35", "depth 2; successor 40", "depth 3; successor 40", "depth 2; successor 35"], 0,
    "Insertion goes left for smaller keys and right for larger ones: 50 is the root; 30 and 70 become its children; 20 and 40 go under 30, and 60 and 80 under 70. Then 35 is less than 50, greater than 30, less than 40, so it becomes the left child of 40: root → 30 → 40 → 35 is depth 3. "
    "The in-order successor of a node with a right subtree is the smallest key in that subtree: 30's right subtree holds 40 and 35, and the smallest is 35. In-order traversal (left, node, right) visits 20, 30, 35, 40, 50, 60, 70, 80, the keys in sorted order, with 35 right after 30.",
    "Software Engineering, data structures (binary search tree insertion, traversal order)", 2))

qs.append(Q("software-006", "software", "data structures",
    "A program holds a pointer to a node in the middle of a large collection and must delete that node. For which structure is the deletion O(1) rather than O(n)?",
    ["a doubly linked list", "a sorted array", "an unsorted array that must keep its order", "a binary search tree with that node's key"], 0,
    "With a pointer to the node, a doubly linked list deletes it by re-linking its two neighbours: node.prev.next = node.next and node.next.prev = node.prev, a constant amount of work wherever the node sits. An array must shift every later element down one place to close the gap, O(n) in the worst case (unless order does not matter, when the last element can be moved into the hole). "
    "Deleting from a binary search tree by key first needs a search, O(log n) when balanced and O(n) when degenerate. The price of the linked list is elsewhere: reaching the k-th element costs O(k), and each node carries two extra pointers.",
    "Software Engineering, data structures (linked lists versus arrays, operation costs)", 2))

qs.append(Q("software-007", "software", "software design",
    "Two modules of a control program both read and write the same global status variable to coordinate their work. This is an example of:",
    ["common (global) coupling, which should be replaced by passing the status through a defined interface", "high cohesion, since both modules deal with the same data", "data coupling, the loosest and most desirable form", "functional independence"], 0,
    "When modules communicate through shared global data they are commonly coupled: a change to the variable's meaning, type or timing can break either module, bugs in one appear as symptoms in the other, and neither can be tested alone. The remedy is to pass the status explicitly, as a parameter or through an accessor owned by one module (data coupling), so the dependency is visible and narrow. "
    "Cohesion is about how closely the parts of one module belong together, not about how modules share data; two modules touching the same global does not make either of them cohesive.",
    "Software Engineering, software design (coupling and cohesion)", 2))

count = 0
i = 1
while i <= 100:
    for j in range(i):
        count += 1
    i *= 2
qs.append(Q("software-009", "software", "code tracing",
    "How many times does count += 1 execute?\n\nfor (i = 1; i <= 100; i = i * 2)\n    for (j = 0; j < i; j = j + 1)\n        count += 1",
    [f"{count}", "128", "7", "700"], 0,
    f"The outer loop runs for i = 1, 2, 4, 8, 16, 32, 64 (seven passes; 128 exceeds 100). The inner loop runs i times on each pass, so the total is 1 + 2 + 4 + 8 + 16 + 32 + 64 = {count}, one less than the next power of two. "
    "The option 7 counts outer passes only; 700 assumes the inner loop always runs 100 times; 128 is the next power of two rather than the sum of those below it. In general such a doubling outer loop with a linear inner loop is O(n), not O(n log n), because the geometric series is dominated by its last term.",
    "Software Engineering, code tracing (nested loops with a doubling index)", 2))

qs.append(Q("software-010", "software", "operator precedence",
    "In C, where / on integers truncates and % gives the remainder, the value of 7 + 20 / 6 % 3 * 2 is:",
    ["7", "9", "8", "13"], 0,
    "Multiplicative operators (*, /, %) bind tighter than + and associate left to right: 20 / 6 = 3 (integer division truncates 3.33), 3 % 3 = 0, 0 * 2 = 0, and finally 7 + 0 = 7. "
    "Evaluating right to left would give 6 % 3 = 0 first and then a division by zero; treating / as exact gives 3.33 % 3, which is not even defined for integers. When in doubt, parentheses cost nothing: 7 + (((20 / 6) % 3) * 2).",
    "Software Engineering, programming fundamentals (integer arithmetic, operator precedence)", 2))

v = (0x5A & 0x0F) | 0x30
assert v == 0x3A
qs.append(Q("software-011", "software", "bitwise operations",
    "The value of (5A₁₆ AND 0F₁₆) OR 30₁₆, using bitwise operators, is:",
    ["3A₁₆", "7F₁₆", "5F₁₆", "1A₁₆"], 0,
    "AND with 0F₁₆ = 0000 1111 clears the upper nibble and keeps the lower one: 0101 1010 AND 0000 1111 = 0000 1010 = 0A₁₆. OR with 30₁₆ = 0011 0000 then sets bits 4 and 5: 0000 1010 OR 0011 0000 = 0011 1010 = 3A₁₆, which is 58 in decimal. "
    "This mask-then-set pattern is how a field inside a register is replaced without disturbing the other bits. The option 5F₁₆ is 5A OR 0F; 7F₁₆ ORs everything together; 1A₁₆ keeps only one of the two bits set by the OR.",
    "Software Engineering, programming fundamentals (bitwise AND, OR, masking)", 2))

# ---------------------------------------------------------------- computer systems
t_mem, t_fault, p_fault = 100.0, 8e6, 1e-6
eat = t_mem + p_fault * t_fault
qs.append(Q("computer-008", "computer", "virtual memory performance",
    "A memory access takes 100 ns and servicing a page fault takes 8 ms. If one access in a million causes a page fault, the effective memory access time is most nearly:",
    *numeric_options(eat, [t_mem, t_fault * p_fault, t_mem + 10 * p_fault * t_fault], "ns"),
    f"Weight the two cases by their probability: EAT = (1 − p) × 100 ns + p × 8 ms ≈ 100 ns + 10⁻⁶ × 8 × 10⁶ ns = 100 + 8 = {fmt(eat)} ns. A fault rate of just one in a million still adds 8% to every access, because a disk access is some 80,000 times slower than memory. "
    f"At one fault in 100,000 the effective time would be {fmt(t_mem + 10 * p_fault * t_fault)} ns, nearly double; this is why the operating system works so hard to keep the working set in memory. The option {fmt(t_fault * p_fault)} ns is the fault contribution alone.",
    "Computer Systems, virtual memory (page faults, effective access time)", 2))

rate = 1e6  # bytes per second
pio_cost = 1e-6  # s per byte
dma_cost = 2e-6  # s per 4 KB block
pio_frac = rate * pio_cost
dma_frac = rate / 4096 * dma_cost
qs.append(Q("computer-009", "computer", "direct memory access",
    "A disk delivers data at 1 MB/s. With programmed I/O the CPU spends 1 µs moving each byte; with DMA it spends 2 µs setting up and finishing each 4 KB block. The fraction of CPU time the transfer consumes in each case is most nearly:",
    [f"{fmt(pio_frac * 100)}% with programmed I/O and {fmt(dma_frac * 100)}% with DMA", f"{fmt(pio_frac * 100)}% with programmed I/O and {fmt(dma_frac * 100 * 4.096)}% with DMA", f"{fmt(pio_frac * 10)}% with programmed I/O and {fmt(dma_frac * 100)}% with DMA", "the same in both cases, since the same bytes cross the bus"], 0,
    f"Programmed I/O: 10⁶ bytes a second × 1 µs each = 1 s of CPU time per second, {fmt(pio_frac * 100)}%: the processor does nothing else. DMA: the controller moves the bytes itself and interrupts once per block; 10⁶/4,096 ≈ {fmt(rate / 4096)} blocks a second × 2 µs = {fmt(rate / 4096 * dma_cost * 1e6)} µs, which is {fmt(dma_frac * 100)}% of the CPU. "
    "That is the purpose of DMA: the data still crosses the memory bus, but the CPU only sets up the transfer and handles the completion interrupt. The option with the same fraction confuses bus traffic with processor time.",
    "Computer Systems, input/output (programmed I/O versus DMA, CPU overhead)", 2))

poll_cycles, clock, interval = 200, 2e9, 50e-6
frac = poll_cycles / clock / interval
qs.append(Q("computer-010", "computer", "polling versus interrupts",
    "A 2 GHz processor polls a device every 50 µs, spending 200 clock cycles on each poll. The fraction of processor time spent polling is most nearly:",
    *numeric_options(frac * 100, [frac * 1000, frac * 10, 200 / 50 / 100 * 100], "%"),
    f"Each poll takes 200 cycles/2 × 10⁹ Hz = {fmt(poll_cycles / clock * 1e9)} ns; one poll every 50 µs is {fmt(poll_cycles / clock * 1e9)} ns/50,000 ns = {fmt(frac * 100)}% of the time, whether or not the device ever has anything to say. With interrupts the cost is paid only when the device needs service, at the price of a larger per-event overhead (saving and restoring state) and less predictable timing. "
    f"Polling wins when events are frequent and regular, interrupts when they are rare or urgent. The option {fmt(frac * 1000)}% slips a factor of ten in the unit conversion.",
    "Computer Systems, input/output (polling overhead versus interrupts)", 2))

qs.append(Q("computer-013", "computer", "character codes",
    "In ASCII the letter K is 4B₁₆. The code for the lowercase letter k, and the bit operation that converts an uppercase letter to lowercase, are:",
    ["6B₁₆; set bit 5 (OR with 20₁₆)", "4C₁₆; add one", "2B₁₆; clear bit 5 (AND with DF₁₆)", "5B₁₆; set bit 4 (OR with 10₁₆)"], 0,
    "ASCII places the lowercase letters exactly 20₁₆ = 32 above the uppercase ones: A = 41₁₆, a = 61₁₆, so k = 4B₁₆ + 20₁₆ = 6B₁₆. Since 20₁₆ is a single bit (bit 5), uppercase to lowercase is OR with 20₁₆ and lowercase to uppercase is AND with DF₁₆, which clears that bit; both work on any letter without arithmetic. "
    "The option 4C₁₆ is the next letter, L; 5B₁₆ is the character [; 2B₁₆ is +.",
    "Computer Systems, data representation (ASCII, case conversion by bit masking)", 1))

# ---------------------------------------------------------------- networks
frame_bits = 1500 * 8
link = 100e6
dist, speed = 2000.0, 2e8
t_tx = frame_bits / link
t_prop = dist / speed
qs.append(Q("networks-002", "networks", "delay analysis",
    "A 1,500-byte frame is sent over a 100 Mbit/s link 2 km long, on which signals travel at 2 × 10⁸ m/s. The time from the first bit leaving the sender until the last bit arrives at the receiver is most nearly:",
    *numeric_options((t_tx + t_prop) * 1e6, [t_tx * 1e6, t_prop * 1e6, (t_tx + 2 * t_prop) * 1e6], "µs"),
    f"Two delays add. Transmission: 1,500 × 8 = 12,000 bits at 10⁸ bit/s takes {fmt(t_tx * 1e6)} µs to clock onto the wire. Propagation: 2,000 m/(2 × 10⁸ m/s) = {fmt(t_prop * 1e6)} µs for a bit to cross the link. The last bit leaves at {fmt(t_tx * 1e6)} µs and lands {fmt(t_prop * 1e6)} µs later: {fmt((t_tx + t_prop) * 1e6)} µs in all. "
    f"On this short, fast link transmission dominates; on a long satellite hop at the same bit rate the propagation term would dwarf it. The option {fmt((t_tx + 2 * t_prop) * 1e6)} µs counts a round trip of propagation, which belongs to an acknowledgement, not to the frame.",
    "Computer Networks, delay (transmission plus propagation)", 2))

alt = 36e6
rtt = 4 * alt / 3e8
qs.append(Q("networks-003", "networks", "propagation delay",
    "A geostationary satellite orbits about 36,000 km above the Earth. For two ground stations relaying traffic through it, the round-trip time is most nearly:",
    *numeric_options(rtt * 1e3, [rtt / 2 * 1e3, rtt / 4 * 1e3, rtt * 2 * 1e3], "ms"),
    f"Each one-way trip goes up to the satellite and back down: 2 × 36,000 km = 72,000 km at the speed of light, 72 × 10⁶/(3 × 10⁸) = {fmt(2 * alt / 3e8 * 1e3)} ms. A round trip (request up and down, reply up and down) is twice that: {fmt(rtt * 1e3)} ms, before any processing or queueing. "
    f"This is why satellite links feel sluggish for interactive use and need large windows: at 10 Mbit/s the bandwidth-delay product is {fmt(10e6 * rtt / 8 / 1e3)} kB in flight. Low-orbit constellations at 500 to 1,200 km cut the round trip to a few tens of milliseconds. The option {fmt(rtt / 4 * 1e3)} ms is a single up-leg.",
    "Computer Networks, delay (propagation over satellite links)", 2))

qs.append(Q("networks-007", "networks", "name resolution",
    "A laptop can open a web page by typing its IP address, 93.184.216.34, but typing the site's name gives a \"server not found\" error. The service most likely at fault is:",
    ["DNS, which translates names into IP addresses", "DHCP, which assigns the laptop's own address", "ARP, which maps IP addresses to MAC addresses", "TLS, which encrypts the connection"], 0,
    "Reaching the server by address proves that the laptop's own address, its gateway, routing and the server are all working; the only step missing when a name is used is name resolution, which is DNS. A wrong or unreachable DNS server, or a misconfigured resolver setting, produces exactly this symptom. "
    "DHCP has already done its job (the laptop has a usable address); ARP works at the LAN level and would break address-based access too; TLS problems give certificate or security warnings, not a failure to find the server.",
    "Computer Networks, application layer (DNS and fault isolation)", 2))

qs.append(Q("networks-008", "networks", "address resolution",
    "Host A, 192.168.1.5 with mask 255.255.255.0, sends an IP packet to 10.0.0.9. The destination MAC address in the Ethernet frame A transmits is that of:",
    ["A's default gateway (router), found with ARP", "the host 10.0.0.9", "the broadcast address FF:FF:FF:FF:FF:FF", "the DNS server"], 0,
    "A compares the destination with its own network: 192.168.1.0/24 does not contain 10.0.0.9, so the packet must leave the LAN through the default gateway. At layer 2 the frame is addressed to the next hop on the local link, which is the router's interface; A learns that MAC address by ARPing for the gateway's IP address (and caches it). The IP header still carries 10.0.0.9 as its destination, hop after hop. "
    "A would ARP for the destination host itself only if it were on the same subnet; a broadcast MAC is used by the ARP request, not by the data frame.",
    "Computer Networks, link layer (ARP, default gateway, IP versus MAC addressing)", 2))

qs.append(Q("networks-011", "networks", "public-key cryptography",
    "Alice wants to send Bob a message that only Bob can read and that Bob can verify came from her. Using public-key cryptography she should:",
    ["encrypt the message with Bob's public key and sign it with her own private key", "encrypt the message with her own public key and sign it with Bob's private key", "encrypt and sign with Bob's public key", "encrypt with her private key, which Bob decrypts with his private key"], 0,
    "Confidentiality comes from encrypting with the recipient's public key: only Bob's private key, which only Bob holds, can decrypt it. Authenticity comes from signing with the sender's private key: anyone can check the signature with Alice's public key, and only Alice could have produced it. In practice the message is encrypted with a fast symmetric session key, and it is that key which is wrapped with Bob's public key; the signature is computed over a hash of the message. "
    "Nobody ever has another person's private key, which rules out the options that use Bob's private key for signing or Alice's for Bob's decryption.",
    "Computer Networks, security (public-key encryption and digital signatures)", 2))

if __name__ == "__main__":
    replace_questions(qs)
    print(len(qs), "rewritten:", ", ".join(q.id for q in qs))
