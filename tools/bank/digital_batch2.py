"""Digital Systems, batch 2: problems with figures (digital-025 to 032) and
figures for the timing-path and hazard questions.

Run from tools/bank:  python3 digital_batch2.py
"""
from common import Q, drop_questions, fmt, numeric_options, replace_questions, write_batch
from fig import ACCENT, INK, Fig, figure

qs: list[Q] = []
n = 24


def nid() -> str:
    global n
    n += 1
    return f"digital-{n:03d}"


def flipflop(f: Fig, x, y, label="D", w=54, h=56) -> dict:
    """A D flip-flop box with D and clock on the left, Q on the right. Returns pin points."""
    f.rect(x, y, w, h, rx=3)
    f.text(x + 10, y + 20, label, anchor="start", size=12, weight="bold")
    f.text(x + w - 8, y + 20, "Q", anchor="end", size=12, weight="bold")
    # clock triangle
    f.path(f"M {x} {y + h - 18} L {x + 8} {y + h - 12} L {x} {y + h - 6}")
    return {"d": (x, y + 16), "clk": (x, y + h - 12), "q": (x + w, y + 16)}


# ------------------------------------------------------------------ figures for existing
f = Fig(360, 150)
a = flipflop(f, 40, 40, "D"); f.text(67, 110, "FF1", size=11)
f.block(140, 48, 90, 40, "logic\n5 ns"); b = flipflop(f, 270, 40, "D"); f.text(297, 110, "FF2", size=11)
f.wire(a["q"][0], a["q"][1], 140, a["q"][1]); f.text(117, 30, "t_cq = 2 ns", size=11)
f.wire(230, b["d"][1], b["d"][0], b["d"][1]); f.text(250, 30, "t_su = 1 ns", size=11)
f.wire(40, 130, 300, 130); f.wire(a["clk"][0] - 20, 130, a["clk"][0] - 20, a["clk"][1]); f.wire(a["clk"][0] - 20, a["clk"][1], a["clk"][0], a["clk"][1])
f.wire(b["clk"][0] - 20, 130, b["clk"][0] - 20, b["clk"][1]); f.wire(b["clk"][0] - 20, b["clk"][1], b["clk"][0], b["clk"][1]); f.text(44, 146, "CLK", anchor="start", size=11)
existing = [
    Q("digital-023", "digital", "maximum clock frequency",
      "In the synchronous path shown, the flip-flops have a clock-to-Q delay of 2 ns and a setup time of 1 ns, and the longest combinational path between them is 5 ns. Ignoring clock skew, the maximum clock frequency is most nearly:",
      ["111 MHz", "125 MHz", "143 MHz", "200 MHz"], 1,
      "Data launched by one clock edge must arrive at FF2 before the next edge, with the setup margin: T_min = t_cq + t_logic + t_su = 2 + 5 + 1 = 8 ns, so f_max = 1/8 ns = 125 MHz. "
      "The option 143 MHz leaves out the setup time; 200 MHz counts only the logic; 111 MHz adds a hold time, which constrains the shortest path, not the clock period.",
      "Digital Systems, timing (setup time, clock period)", 2, figure=figure(f, "Two D flip-flops sharing a clock, with a block of combinational logic of 5 ns between FF1's Q and FF2's D; t_cq = 2 ns and t_su = 1 ns marked.")),
]

f = Fig(380, 170)
g1 = f.gate("AND", 160, 50, ["A", "B"])
g2 = f.gate("AND", 160, 120, ["", "C"])
inv = f.gate("NOT", 60, g2["in"][0][1], ["A"], None, w=30, h=22)
f.wire(inv["out"][0], inv["out"][1], g2["in"][0][0], g2["in"][0][1]); f.text(125, inv["out"][1] - 7, "A′", size=11)
g3 = f.gate("OR", 280, 85, None, "F")
f.wire(g1["out"][0], g1["out"][1], g3["in"][0][0], g3["in"][0][1]); f.wire(g2["out"][0], g2["out"][1], g3["in"][1][0], g3["in"][1][1])
existing.append(Q("digital-024", "digital", "static hazards",
    "The circuit shown implements F = AB + A′C. With B = C = 1, a change in A can produce a brief 0 glitch at F. The standard fix is to:",
    ["replace the OR gate with a NOR gate", "add a flip-flop on the A input", "add a third AND gate for the consensus term BC", "use a faster inverter for A′"], 2,
    "When A switches, one AND gate turns off slightly before the other turns on (the inverter adds delay on the A′ path), and for that instant both OR inputs are 0: a static-1 hazard. "
    "Adding the consensus term BC, which is 1 whenever B = C = 1 regardless of A, covers the transition on the Karnaugh map and holds F at 1 throughout. A faster inverter only shrinks the glitch; a NOR gate changes the function; a flip-flop turns the circuit into a sequential one.",
    "Digital Systems, combinational logic (static hazards, consensus term)", 2, figure=figure(f, "Two AND gates, one fed by A and B, the other by A′ (through an inverter) and C, feeding an OR gate whose output is F.")))

# ------------------------------------------------------------------ new
# 1. identify the function of a gate network
f = Fig(360, 150)
g1 = f.gate("NAND", 60, 45, ["A", "B"]); g2 = f.gate("OR", 60, 110, ["C", "D"]); g3 = f.gate("XOR", 190, 78, None, "F")
f.wire(g1["out"][0], g1["out"][1], g3["in"][0][0], g3["in"][0][1]); f.wire(g2["out"][0], g2["out"][1], g3["in"][1][0], g3["in"][1][1])
qs.append(Q(nid(), "digital", "reading a logic diagram",
    "The output F of the circuit shown is:",
    ["(AB)′ ⊕ (C + D)", "AB ⊕ (C + D)", "(AB)′(C + D)", "(A + B)′ ⊕ CD"], 0,
    "Read each gate: the top gate is a NAND (an AND symbol with a bubble), so its output is (AB)′; the bottom gate is an OR, C + D; the output gate, with the extra curved line at its inputs, is an XOR. So F = (AB)′ ⊕ (C + D). "
    "Check with A = B = 1, C = D = 0: (1)′ ⊕ 0 = 0 ⊕ 0 = 0. The bubble is the detail the wrong options miss: without it the top gate would be AB.",
    "Digital Systems, combinational logic (logic diagrams, gate symbols)", 1, figure=figure(f, "A NAND gate with inputs A and B and an OR gate with inputs C and D feed a two-input XOR gate whose output is F.")))

# 2. simplify a gate network
f = Fig(380, 160)
g1 = f.gate("OR", 160, 45, ["A", "B"])
g2 = f.gate("OR", 160, 115, ["", "B"]); inv = f.gate("NOT", 60, g2["in"][0][1], ["A"], None, w=28, h=20)
f.wire(inv["out"][0], inv["out"][1], g2["in"][0][0], g2["in"][0][1]); f.text(130, inv["out"][1] - 7, "A′", size=11)
g3 = f.gate("AND", 280, 80, None, "F")
f.wire(g1["out"][0], g1["out"][1], g3["in"][0][0], g3["in"][0][1]); f.wire(g2["out"][0], g2["out"][1], g3["in"][1][0], g3["in"][1][1])
qs.append(Q(nid(), "digital", "Boolean simplification",
    "The circuit shown can be replaced by:",
    ["a wire from B to F", "a wire from A to F", "a single OR gate, F = A + B", "a single AND gate, F = AB"], 0,
    "F = (A + B)(A′ + B). Multiply out: AA′ + AB + A′B + BB = 0 + B(A + A′) + B = B + B = B. Three gates and an inverter reduce to nothing: F simply equals B. "
    "The same result follows from the distributive law (X + Y)(X′ + Y) = Y, or by checking the truth table, where F matches B in all four rows.",
    "Digital Systems, combinational logic (Boolean algebra)", 2, figure=figure(f, "Two OR gates, one with inputs A and B, the other with A′ and B, feeding an AND gate whose output is F.")))

# 3. D flip-flop timing diagram
f = Fig(380, 170)
f.text(30, 48, "CLK", anchor="end", size=12); f.text(30, 108, "D", anchor="end", size=12)
# clock: rising edges at x = 70, 130, 190, 250 (t = 1, 3, 5, 7 ms); period 60 px, high for 30
pts = [(40, 60)]
for k in range(4):
    x = 70 + 60 * k
    pts += [(x, 60), (x, 32), (x + 30, 32), (x + 30, 60)]
pts.append((330, 60))
f.polyline(pts, color=INK, width=2)
for k in range(4):
    f.text(70 + 60 * k, 142, f"{2*k+1}", size=11)
f.text(330, 142, "t (ms)", size=11, anchor="start")
# D: 1 from 0.5 to 2.5 (x 55 to 115), 0 to 4.5 (175), 1 to 6.5 (235), 0 after
d = [(40, 120), (55, 120), (55, 92), (115, 92), (115, 120), (175, 120), (175, 92), (235, 92), (235, 120), (330, 120)]
f.polyline(d, color=ACCENT, width=2.2)
for k in range(4):
    f.line(70 + 60 * k, 30, 70 + 60 * k, 125, width=1, dash="3 3")
qs.append(Q(nid(), "digital", "flip-flop timing",
    "The waveforms shown are applied to a positive-edge-triggered D flip-flop that starts with Q = 0. After the four rising clock edges at t = 1, 3, 5 and 7 ms, the output Q takes the values:",
    ["1, 0, 1, 0", "1, 1, 0, 0", "0, 1, 0, 1", "1, 0, 0, 1"], 0,
    "A D flip-flop copies D to Q only at the rising edge and ignores D at all other times. Reading D at each dashed edge: t = 1 ms, D = 1 → Q = 1; t = 3 ms, D = 0 → Q = 0; t = 5 ms, D = 1 → Q = 1; t = 7 ms, D = 0 → Q = 0. "
    "The changes of D between edges (at 0.5, 2.5, 4.5, 6.5 ms) have no effect, which is the point of edge triggering.",
    "Digital Systems, sequential logic (D flip-flop timing)", 2, figure=figure(f, "A clock with rising edges at 1, 3, 5 and 7 ms and a data waveform D that is high from 0.5 to 2.5 ms and from 4.5 to 6.5 ms.")))

# 4. Karnaugh map
f = Fig(300, 190)
x0, y0, cw, ch = 90, 50, 46, 30
cols = ["00", "01", "11", "10"]
rows = ["00", "01", "11", "10"]
f.text(x0 + 2 * cw, 22, "CD", size=12, weight="bold"); f.text(40, y0 + 2 * ch + 4, "AB", size=12, weight="bold")
for j, c in enumerate(cols):
    f.text(x0 + j * cw + cw / 2, y0 - 8, c, size=12)
for i, r in enumerate(rows):
    f.text(x0 - 10, y0 + i * ch + ch / 2 + 4, r, size=12, anchor="end")
ones = {(0, 0), (0, 1), (1, 0), (1, 1), (2, 0), (3, 0)}  # (row, col) with rows AB and cols CD in Gray order
for i in range(4):
    for j in range(4):
        f.rect(x0 + j * cw, y0 + i * ch, cw, ch, width=1.2)
        f.text(x0 + j * cw + cw / 2, y0 + i * ch + ch / 2 + 5, "1" if (i, j) in ones else "0", size=13, weight="bold" if (i, j) in ones else "normal", color=ACCENT if (i, j) in ones else INK)
qs.append(Q(nid(), "digital", "Karnaugh maps",
    "The Karnaugh map shown gives F(A, B, C, D). The minimal sum-of-products expression for F is:",
    ["C′D′ + A′C′", "C′D′ + A′D′", "A′C′D′ + A′C′D", "C′"], 0,
    "Two groups cover all six 1s. The whole CD = 00 column (four cells) is one group: C′D′. The 2 × 2 block in rows AB = 00 and 01, columns CD = 00 and 01, is the other: A′C′. Both groups are as large as the map allows, so F = C′D′ + A′C′. "
    "The option A′C′D′ + A′C′D covers only the top block with two smaller groups; C′ alone would need the whole CD = 01 column to be 1 as well.",
    "Digital Systems, combinational logic (Karnaugh map minimization)", 2, figure=figure(f, "A four-variable Karnaugh map, rows AB = 00, 01, 11, 10 and columns CD = 00, 01, 11, 10, with 1s in the whole CD = 00 column and in the CD = 01 cells of rows 00 and 01.")))

# 5. modulo counter with a reset gate
f = Fig(360, 170)
f.rect(100, 40, 120, 70, rx=3); f.text(160, 60, "4-bit", weight="bold"); f.text(160, 76, "binary counter", size=12)
for i, q in enumerate(["Q₀", "Q₁", "Q₂", "Q₃"]):
    f.wire(220, 50 + i * 15, 250, 50 + i * 15); f.text(255, 54 + i * 15, q, anchor="start", size=12)
f.wire(70, 100, 100, 100); f.text(64, 104, "CLK", anchor="end", size=12)
f.text(126, 103, "CLR", size=11, anchor="start")
g = f.gate("NAND", 250, 136, ["Q₁", "Q₃"], None, w=40, h=38)
f.wire(g["out"][0], g["out"][1], g["out"][0] + 10, g["out"][1]); f.wire(g["out"][0] + 10, g["out"][1], g["out"][0] + 10, 160); f.wire(g["out"][0] + 10, 160, 80, 160); f.wire(80, 160, 80, 120); f.wire(80, 120, 100, 120)
f.circle(103, 120, 3, width=1.5); f.text(126, 124, "(active low)", size=10, anchor="start")
qs.append(Q(nid(), "digital", "counter design",
    "The counter shown counts up from 0000 on each clock pulse and is cleared asynchronously (to 0000) whenever its active-low CLR input goes low. It counts modulo:",
    *numeric_options(10, [8, 12, 16], ""),
    "The NAND output goes low only when both Q₁ and Q₃ are 1, which first happens at the count 1010 (10). That state is cleared almost immediately, so the counter visits 0 through 9 and then restarts: ten states, a decade counter. "
    "Only two outputs are needed to detect 10 because 1010 is the first count with both Q₃ and Q₁ set. Detecting Q₃ alone (option 8) would reset at 1000; detecting Q₃Q₂ would give modulo 12.",
    "Digital Systems, sequential logic (modulo-N counters, asynchronous clear)", 2, figure=figure(f, "A 4-bit binary counter with outputs Q₀ to Q₃; a NAND gate with inputs Q₁ and Q₃ drives the counter's active-low CLR input.")))

# 6. multiplexer as a function generator
f = Fig(360, 205)
f.path("M 150 40 L 230 60 L 230 140 L 150 160 Z"); f.text(190, 104, "4:1", weight="bold"); f.text(190, 120, "MUX", size=11)
for i, lab in enumerate(["I₀ = C", "I₁ = C′", "I₂ = 0", "I₃ = 1"]):
    y = 58 + i * 26
    f.wire(110, y, 150, y); f.text(104, y + 4, lab, anchor="end", size=12)
f.wire(230, 100, 280, 100); f.text(286, 104, "F", anchor="start", weight="bold")
f.wire(170, 155, 170, 178); f.text(170, 194, "S₁ = A", size=12); f.wire(210, 145, 210, 178); f.text(212, 194, "S₀ = B", size=12)
qs.append(Q(nid(), "digital", "multiplexers",
    "The 4-to-1 multiplexer shown selects input I_k when the select inputs S₁S₀ form the binary number k. The output F, as a function of A, B and C, is:",
    ["A′B′C + A′BC′ + AB", "A′B′C′ + A′BC + AB", "AB′C + ABC′ + A′B", "A′B′C + A′BC′ + A′B"], 0,
    "Take each select combination in turn. A = 0, B = 0 selects I₀ = C, contributing A′B′C. A = 0, B = 1 selects I₁ = C′: A′BC′. A = 1, B = 0 selects I₂ = 0: nothing. A = 1, B = 1 selects I₃ = 1: AB. "
    "So F = A′B′C + A′BC′ + AB. A multiplexer with the variables on its select lines and constants or the remaining variable on its data inputs implements any function of one more variable than it has select lines.",
    "Digital Systems, combinational logic (multiplexers as function generators)", 3, figure=figure(f, "A 4-to-1 multiplexer with data inputs I₀ = C, I₁ = C′, I₂ = 0, I₃ = 1 and select inputs S₁ = A, S₀ = B; output F.")))

# 7. full adder
f = Fig(420, 175)
x1 = f.gate("XOR", 70, 50, ["A", "B"]); x2 = f.gate("XOR", 200, 70, ["", ""], "S")
f.wire(x1["out"][0], x1["out"][1], x2["in"][0][0], x2["in"][0][1])
a1 = f.gate("AND", 200, 128, ["", ""], None, w=40, h=30); f.wire(x1["out"][0] + 8, x1["out"][1], x1["out"][0] + 8, a1["in"][0][1]); f.wire(x1["out"][0] + 8, a1["in"][0][1], a1["in"][0][0], a1["in"][0][1]); f.dot(x1["out"][0] + 8, x1["out"][1])
cin_y = x2["in"][1][1]; f.wire(130, cin_y, x2["in"][1][0], cin_y); f.text(126, cin_y + 4, "C_in", anchor="end", size=12)
f.wire(160, cin_y, 160, a1["in"][1][1]); f.wire(160, a1["in"][1][1], a1["in"][1][0], a1["in"][1][1]); f.dot(160, cin_y)
a2 = f.gate("AND", 70, 118, ["A", "B"], None, w=40, h=30)
o = f.gate("OR", 300, 145, None, "C_out", w=40, h=30)
f.wire(a1["out"][0], a1["out"][1], o["in"][0][0], o["in"][0][1]); f.wire(a2["out"][0], a2["out"][1], a2["out"][0] + 10, a2["out"][1]); f.wire(a2["out"][0] + 10, a2["out"][1], a2["out"][0] + 10, 160); f.wire(a2["out"][0] + 10, 160, o["in"][1][0] - 8, 160); f.wire(o["in"][1][0] - 8, 160, o["in"][1][0] - 8, o["in"][1][1]); f.wire(o["in"][1][0] - 8, o["in"][1][1], o["in"][1][0], o["in"][1][1])
qs.append(Q(nid(), "digital", "adders",
    "The circuit shown, with inputs A, B and C_in and outputs S and C_out, is:",
    ["a full adder: S = A ⊕ B ⊕ C_in and C_out = AB + C_in(A ⊕ B)", "a half adder: S = A ⊕ B and C_out = AB", "a 2-bit comparator", "a 2-to-4 decoder"], 0,
    "Two XOR gates in a chain form S = (A ⊕ B) ⊕ C_in, the sum bit of three inputs. The carry out is 1 either when A and B are both 1 (the lower AND gate) or when exactly one of them is 1 and the carry in is 1 (the upper AND of A ⊕ B with C_in); the OR gate combines the two cases. "
    "That is the standard full adder built from two half adders. A half adder has only two inputs and no carry in.",
    "Digital Systems, combinational logic (adders)", 1, figure=figure(f, "Two cascaded XOR gates produce S from A, B and C_in; AND gates on A·B and on (A ⊕ B)·C_in feed an OR gate that produces C_out.")))

# 8. SR latch with NOR gates
f = Fig(340, 160)
g1 = f.gate("NOR", 100, 50, ["R", ""], "Q"); g2 = f.gate("NOR", 100, 115, ["", "S"], "Q′")
# cross-coupling
qx = g1["out"][0] - 8
f.wire(qx, g1["out"][1], qx, 78); f.wire(qx, 78, 74, 78); f.wire(74, 78, 74, g2["in"][0][1]); f.wire(74, g2["in"][0][1], g2["in"][0][0], g2["in"][0][1]); f.dot(qx, g1["out"][1])
qx2 = g2["out"][0] - 8
f.wire(qx2, g2["out"][1], qx2, 88); f.wire(qx2, 88, 66, 88); f.wire(66, 88, 66, g1["in"][1][1]); f.wire(66, g1["in"][1][1], g1["in"][1][0], g1["in"][1][1]); f.dot(qx2, g2["out"][1])
qs.append(Q(nid(), "digital", "SR latch",
    "The NOR-gate latch shown has S = 1 and R = 0 applied, and then S returns to 0 while R stays 0. After both changes, the outputs are:",
    ["Q = 1, Q′ = 0 (the latch remembers the set)", "Q = 0, Q′ = 1 (the latch resets)", "Q = Q′ = 0", "Q and Q′ toggle on every change of S"], 0,
    "With S = 1 the lower NOR output Q′ is forced to 0; both inputs of the upper NOR are then 0 (R = 0, Q′ = 0), so Q = 1: the latch is set. When S drops to 0 the lower NOR sees Q = 1 on its other input and keeps Q′ = 0, which keeps Q = 1. "
    "That is the memory action of the cross-coupled pair: S = R = 0 holds whatever state was last forced. Q = Q′ = 0 happens only while S = R = 1, the forbidden input.",
    "Digital Systems, sequential logic (SR latch)", 2, figure=figure(f, "Two cross-coupled NOR gates: R into the upper gate whose output is Q, S into the lower gate whose output is Q′, each output fed back to the other gate.")))

assert len(qs) == 8, len(qs)
drop_questions([q.id for q in qs])
replace_questions(existing)
write_batch(qs)
