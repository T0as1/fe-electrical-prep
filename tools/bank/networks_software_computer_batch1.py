"""Computer Networks (networks-002 to -012, 11), Software Engineering
(software-002 to -012, 11) and Computer Systems (computer-001 to -015, 15).

Run from the repo root:  python3 tools/bank/networks_software_computer_batch1.py
"""
import math
import struct

from common import Q, fmt, numeric_options, write_batch

qs: list[Q] = []
counters = {"networks": 1, "software": 1, "computer": 0}


def nid(area: str) -> str:
    counters[area] += 1
    return f"{area}-{counters[area]:03d}"


# ============================================================ Computer Networks
frame_bits = 1500 * 8
rate = 100e6
t_tx = frame_bits / rate
opts, ans = numeric_options(t_tx * 1e6, [1500 / rate * 1e6, frame_bits / rate * 1e3, 12.0], "µs")
qs.append(Q(nid("networks"), "networks", "transmission delay",
    "A 1,500-byte Ethernet frame is sent over a 100 Mbit/s link. The time to put the whole frame onto the link (the transmission delay) is most nearly:",
    opts, ans,
    f"Transmission delay = frame size/link rate = (1,500 × 8 bits)/(100 × 10⁶ bit/s) = {fmt(t_tx*1e6)} µs. It depends on the link rate, not on the distance. "
    f"The option {fmt(1500/rate*1e6)} µs forgets to convert bytes to bits; {fmt(frame_bits/rate*1e3)} µs misplaces the decimal by a thousand.",
    "Computer Networks, throughput and latency (transmission delay)", 1))

dist, v = 2000e3, 2e8
t_prop = dist / v
opts, ans = numeric_options(t_prop * 1000, [dist / 3e8 * 1000, 1.0, 100.0], "ms")
qs.append(Q(nid("networks"), "networks", "propagation delay",
    "A signal travels 2,000 km through optical fiber in which light propagates at 2 × 10⁸ m/s. The propagation delay is most nearly:",
    opts, ans,
    f"Propagation delay = distance/propagation speed = (2 × 10⁶ m)/(2 × 10⁸ m/s) = {fmt(t_prop*1000)} ms. It depends on the distance and the medium, not on the bit rate. "
    f"The option {fmt(dist/3e8*1000)} ms uses the speed of light in vacuum; fiber is about one third slower.",
    "Computer Networks, throughput and latency (propagation delay)", 1))

bw, rtt = 10e6, 0.100
bdp = bw * rtt
opts, ans = numeric_options(bdp / 8 / 1000, [bdp / 1000, bdp / 8 / 1000 / 2, 12.5], "kB")
qs.append(Q(nid("networks"), "networks", "bandwidth-delay product",
    "A link has a bandwidth of 10 Mbit/s and a round-trip time of 100 ms. The amount of data a sender must have in flight to keep the link full (the bandwidth-delay product) is most nearly:",
    opts, ans,
    f"Bandwidth-delay product = 10 × 10⁶ bit/s × 0.100 s = {fmt(bdp/1e6)} Mbit = {fmt(bdp/8/1000)} kB. A TCP window smaller than this leaves the link idle while the sender waits for acknowledgments. "
    f"The option {fmt(bdp/1000)} kB forgets to divide bits by 8; {fmt(bdp/8/1000/2)} kB uses the one-way delay.",
    "Computer Networks, throughput and latency (bandwidth-delay product)", 2))

qs.append(Q(nid("networks"), "networks", "transport protocols",
    "Which transport-layer protocol provides reliable, in-order delivery with flow and congestion control?",
    ["UDP", "TCP", "IP", "ICMP"], 1,
    "TCP numbers every byte, acknowledges received data, retransmits what is lost, delivers bytes in order, and throttles the sender with window-based flow and congestion control. UDP sends datagrams with no such guarantees, which suits real-time traffic that would rather drop a packet than wait. "
    "IP is the network-layer protocol beneath both; ICMP carries control messages such as ping and destination unreachable.",
    "Computer Networks, protocols (TCP versus UDP)", 1))

qs.append(Q(nid("networks"), "networks", "OSI layers",
    "A router forwards packets between networks based on their destination IP addresses. In the OSI model it operates at the:",
    ["physical layer (layer 1)", "data link layer (layer 2)", "network layer (layer 3)", "transport layer (layer 4)"], 2,
    "IP addressing and routing between networks belong to the network layer, layer 3. A switch forwards frames by MAC address within one network, at the data link layer (layer 2); a hub repeats bits at the physical layer; TCP and UDP ports belong to the transport layer.",
    "Computer Networks, OSI model (devices and layers)", 1))

qs.append(Q(nid("networks"), "networks", "DNS",
    "The Domain Name System (DNS) is used to:",
    ["translate host names such as example.com into IP addresses", "assign IP addresses to hosts when they join a network", "translate IP addresses into MAC addresses", "encrypt traffic between a browser and a web server"], 0,
    "DNS is a distributed directory that resolves human-readable names to IP addresses (and the reverse). Automatic address assignment is DHCP's job, IP-to-MAC resolution on a LAN is ARP's, and browser-to-server encryption is TLS.",
    "Computer Networks, protocols (DNS, DHCP, ARP, TLS)", 1))

qs.append(Q(nid("networks"), "networks", "ARP",
    "A host on an Ethernet LAN knows the IP address of another host on the same LAN but needs its MAC address to build a frame. The protocol it uses is:",
    ["DNS", "DHCP", "ARP", "ICMP"], 2,
    "The Address Resolution Protocol broadcasts a request (who has this IP address?) on the LAN; the host that owns the address replies with its MAC address, which the sender caches. "
    "DNS resolves names, DHCP hands out IP configurations, and ICMP reports errors and carries diagnostics such as ping.",
    "Computer Networks, protocols (ARP on a LAN)", 1))

bits7 = "1011001"
ones = bits7.count("1")
parity = ones % 2
assert parity == 0
qs.append(Q(nid("networks"), "networks", "parity",
    "The 7-bit data word 1011001 is to be sent with an even-parity bit appended. The parity bit is:",
    ["0", "1", "either, since parity does not depend on the data", "undefined, because the word has an odd number of bits"], 0,
    f"Even parity makes the total number of 1s even. The word has {ones} ones already, which is even, so the parity bit is 0 and the 8-bit codeword is 10110010. "
    f"A single flipped bit would make the count odd and be detected; two flipped bits would slip through, which is parity's limit.",
    "Computer Networks, error detection (parity)", 1))

qs.append(Q(nid("networks"), "networks", "Hamming distance",
    "A block code has a minimum Hamming distance of 3 between codewords. It can:",
    ["detect up to 2 bit errors, or correct 1", "detect up to 3 bit errors, or correct 2", "detect 1 bit error only", "correct up to 3 bit errors"], 0,
    "With minimum distance d, a code detects up to d − 1 errors (a received word cannot reach another codeword) and corrects up to ⌊(d − 1)/2⌋ errors (the received word is still closest to the original). For d = 3 that is 2 detected or 1 corrected. "
    "The classic Hamming(7,4) code has exactly this property.",
    "Computer Networks, error detection and correction (Hamming distance)", 2))

qs.append(Q(nid("networks"), "networks", "public-key cryptography",
    "In public-key encryption, a message sent to a recipient is encrypted with:",
    ["the recipient's public key and decrypted with the recipient's private key", "the sender's private key and decrypted with the sender's public key", "a shared secret key known to both parties", "the recipient's private key and decrypted with the recipient's public key"], 0,
    "Anyone may encrypt with the recipient's public key, but only the holder of the matching private key can decrypt, so confidentiality needs no shared secret. "
    "Encrypting with the sender's private key is a digital signature, which anyone can verify with the sender's public key. A shared secret key is symmetric encryption, such as AES, which is faster and is what TLS uses for the bulk data after a public-key handshake.",
    "Computer Networks, network security (symmetric versus public-key encryption)", 1))

n_nodes = 6
links = n_nodes * (n_nodes - 1) // 2
opts, ans = numeric_options(float(links), [6.0, 30.0, 36.0], "")
qs.append(Q(nid("networks"), "networks", "network topologies",
    "Six nodes are connected in a full mesh, with a dedicated point-to-point link between every pair. The number of links is:",
    opts, ans,
    f"Each of the n nodes connects to n − 1 others and each link is counted from both ends: n(n − 1)/2 = 6 × 5/2 = {fmt(float(links))}. A full mesh is the most fault-tolerant topology and the most expensive; a star needs only n − 1 = 5 links and a ring n = 6. "
    f"The option 30 counts each link twice; 36 is n².",
    "Computer Networks, topologies (mesh, star, ring)", 1))

# ========================================================== Software Engineering
qs.append(Q(nid("software"), "software", "algorithm complexity",
    "A routine contains two nested loops, each running from 1 to n, with a constant amount of work in the inner body. Its time complexity is:",
    ["O(n)", "O(n log n)", "O(n²)", "O(2ⁿ)"], 2,
    "The inner body executes n × n = n² times, so the running time grows as O(n²). A single loop would be O(n); a loop whose index doubles each pass gives the log n factor seen in binary search and merge sort.",
    "Software Engineering, algorithms (big-O of nested loops)", 1))

qs.append(Q(nid("software"), "software", "sorting algorithms",
    "The worst-case time complexity of quicksort on n elements is:",
    ["O(n)", "O(n log n)", "O(n²)", "O(n³)"], 2,
    "Quicksort averages O(n log n), but if every pivot is the smallest or largest remaining element (as with an already-sorted input and a naive pivot choice) each partition removes one element and the work sums to O(n²). "
    "Merge sort and heap sort guarantee O(n log n) in the worst case; randomized pivots make quicksort's bad case very unlikely.",
    "Software Engineering, algorithms (sorting complexity)", 1))

qs.append(Q(nid("software"), "software", "stacks",
    "The values 1, 2 and 3 are pushed onto an empty stack in that order. Two pops are performed, then 4 is pushed, then one pop. The last value popped is:",
    ["1", "2", "3", "4"], 3,
    "A stack is last in, first out. After pushing 1, 2, 3 the stack reads (bottom to top) 1, 2, 3. The two pops remove 3 then 2, leaving 1. Pushing 4 gives 1, 4, and the final pop removes 4. "
    "A queue, first in, first out, would have returned 1 first.",
    "Software Engineering, data structures (stack operations)", 1))

qs.append(Q(nid("software"), "software", "binary search trees",
    "Which traversal of a binary search tree visits the keys in ascending sorted order?",
    ["pre-order (node, left, right)", "in-order (left, node, right)", "post-order (left, right, node)", "level-order (breadth first)"], 1,
    "In a binary search tree every key in a node's left subtree is smaller and every key in its right subtree is larger, so visiting left subtree, node, right subtree, recursively, produces the keys in ascending order. "
    "Pre-order is used to copy a tree, post-order to delete one, and level-order to print it by depth.",
    "Software Engineering, data structures (tree traversal)", 1))

qs.append(Q(nid("software"), "software", "linked lists versus arrays",
    "Compared with an array, a singly linked list offers which advantage?",
    ["insertion at the front in constant time, without shifting elements", "constant-time access to the k-th element", "less memory per element", "faster binary search"], 0,
    "Inserting at the head of a linked list only re-points one reference, O(1), whereas an array must shift every element, O(n). The price is that reaching the k-th element means walking k links, O(k), so random access and binary search are slow, and each node carries an extra pointer.",
    "Software Engineering, data structures (linked list trade-offs)", 1))

qs.append(Q(nid("software"), "software", "software design",
    "A well-structured software design aims for modules with:",
    ["low coupling and high cohesion", "high coupling and high cohesion", "low coupling and low cohesion", "high coupling and low cohesion"], 0,
    "Cohesion measures how closely a module's parts belong together; coupling measures how much modules depend on each other's internals. Low coupling and high cohesion give modules that can be understood, tested and replaced on their own, which is the goal of modular design and information hiding.",
    "Software Engineering, software design methods (coupling and cohesion)", 1))

qs.append(Q(nid("software"), "software", "software testing",
    "A function accepts an integer between 1 and 100 inclusive. Boundary-value testing would most usefully include the inputs:",
    ["0, 1, 100 and 101", "1, 50 and 100", "−100, 0 and 200", "2, 3, 98 and 99"], 0,
    "Defects cluster at the edges of valid ranges, typically off-by-one errors in comparisons, so boundary-value analysis tests each boundary and its immediate neighbors on both sides: the smallest valid value and the one below it, the largest valid value and the one above it. "
    "This is black-box testing, which uses the specification rather than the code; white-box testing chooses inputs to cover the code's branches.",
    "Software Engineering, software testing (boundary-value analysis)", 1))

iters = len(range(0, 10, 3))
assert iters == 4
qs.append(Q(nid("software"), "software", "code tracing",
    "How many times does the body of this loop execute?\nfor (i = 0; i < 10; i += 3) { … }",
    ["3", "4", "5", "10"], 1,
    "i takes the values 0, 3, 6 and 9, each of which satisfies i < 10; the next value, 12, does not. Four executions. The option 3 forgets that the loop starts at 0; 10 assumes a step of 1.",
    "Software Engineering, software implementation (loop tracing)", 1))

val = (17 // 5) * 5 + 17 % 5
assert (17 // 5) * 5 == 15 and 17 % 5 == 2
qs.append(Q(nid("software"), "software", "integer arithmetic",
    "In a language where / on two integers performs integer division and % gives the remainder, the expression (17 / 5) * 5 evaluates to:",
    ["15", "16", "17", "18"], 0,
    "Integer division truncates: 17 / 5 = 3, and 3 × 5 = 15. The lost part is the remainder 17 % 5 = 2, so (a / b) * b + a % b = 15 + 2 = 17 recovers the original value, an identity worth remembering. The option 17 assumes real-number division.",
    "Software Engineering, software implementation (integer division and modulo)", 1))

assert 5 << 2 == 20
qs.append(Q(nid("software"), "software", "bitwise operations",
    "The expression 5 << 2 (a left shift by two bit positions) evaluates to:",
    ["7", "10", "20", "25"], 2,
    "5 is 0101 in binary; shifting left by two gives 10100, which is 20. A left shift by k multiplies by 2ᵏ, and a right shift by k divides by 2ᵏ (truncating), as long as no bits are lost. The option 10 shifts by one; 25 is 5².",
    "Software Engineering, software implementation (shift operators)", 1))


def fib(k: int) -> int:
    return k if k < 2 else fib(k - 1) + fib(k - 2)


assert fib(6) == 8
qs.append(Q(nid("software"), "software", "recursion",
    "A function is defined recursively as f(0) = 0, f(1) = 1 and f(n) = f(n − 1) + f(n − 2) for n ≥ 2. The value of f(6) is:",
    ["5", "8", "13", "21"], 1,
    "Build up from the base cases: f(2) = 1, f(3) = 2, f(4) = 3, f(5) = 5, f(6) = 8, the Fibonacci sequence. The naive recursive implementation recomputes the same values many times, giving exponential running time; memoization or a loop brings it to O(n). "
    "The options 13 and 21 are f(7) and f(8).",
    "Software Engineering, algorithms (recursion)", 1))

# ============================================================== Computer Systems
ic, cpi, f = 2e9, 1.5, 3e9
cpu_time = ic * cpi / f
opts, ans = numeric_options(cpu_time, [ic / f, ic * cpi / f * 2, 1.5], "s")
qs.append(Q(nid("computer"), "computer", "CPU performance equation",
    "A program executes 2 × 10⁹ instructions with an average CPI of 1.5 on a processor clocked at 3 GHz. The CPU time is most nearly:",
    opts, ans,
    f"CPU time = instruction count × CPI/clock rate = (2 × 10⁹ × 1.5)/(3 × 10⁹) = {fmt(cpu_time)} s: 3 × 10⁹ clock cycles at 3 × 10⁹ cycles per second. "
    f"The option {fmt(ic/f)} s forgets the CPI; {fmt(ic*cpi/f*2)} s doubles the cycle count; 1.5 s mistakes the CPI for a time.",
    "Computer Systems, performance (CPU time equation)", 1))

mips = f / (cpi * 1e6)
opts, ans = numeric_options(mips, [f / 1e6, f * cpi / 1e6, mips / 1000], "MIPS", sig=4)
qs.append(Q(nid("computer"), "computer", "MIPS rating",
    "A processor runs at 3 GHz with an average CPI of 1.5. Its instruction throughput is most nearly:",
    opts, ans,
    f"MIPS = clock rate/(CPI × 10⁶) = 3 × 10⁹/(1.5 × 10⁶) = {fmt(mips, sig=4)} million instructions per second. MIPS figures compare the same program on different machines only; they say nothing about how much work each instruction does. "
    f"The option {fmt(f/1e6, sig=4)} assumes one instruction per cycle; {fmt(f*cpi/1e6, sig=4)} multiplies by the CPI instead of dividing.",
    "Computer Systems, performance (MIPS)", 1))

frac, k = 0.40, 4
speedup = 1 / ((1 - frac) + frac / k)
opts, ans = numeric_options(speedup, [4.0, 1.67, 2.5], "")
qs.append(Q(nid("computer"), "computer", "Amdahl's law",
    "A part of a program that accounts for 40% of its execution time is made 4 times faster. The overall speedup is most nearly:",
    opts, ans,
    f"Amdahl's law: speedup = 1/[(1 − f) + f/k] = 1/(0.60 + 0.40/4) = 1/0.70 = {fmt(speedup)}. The 60% that was not improved limits the gain: even an infinite improvement of the 40% could not beat 1/0.60 = 1.67. "
    f"The option 1.67 is that limit, not the speedup for k = 4; 4 ignores the unimproved part; 2.5 is 1/0.40.",
    "Computer Systems, performance (Amdahl's law)", 2))

hit, t_hit, t_miss = 0.95, 1.0, 100.0
amat = t_hit + (1 - hit) * t_miss
opts, ans = numeric_options(amat, [5.0, 5.95, 96.0], "ns")
qs.append(Q(nid("computer"), "computer", "average memory access time",
    "A cache has a hit time of 1 ns and a hit rate of 95%. A miss costs an additional 100 ns to fetch from main memory. The average memory access time is most nearly:",
    opts, ans,
    f"AMAT = hit time + miss rate × miss penalty = 1 + 0.05 × 100 = {fmt(amat)} ns. The 5% of accesses that miss cost more in total (5 ns on average) than the 95% that hit (1 ns), which is why miss rate dominates cache design. "
    f"The option 5 ns forgets the hit time; {fmt(5.95)} ns weights the hit time by the hit rate as well, which double-counts, since the hit time is paid on every access.",
    "Computer Systems, memory hierarchy (AMAT)", 2))

mem_bytes = 64 * 1024
abits = int(math.log2(mem_bytes))
opts, ans = numeric_options(float(abits), [14.0, 15.0, 32.0], "")
qs.append(Q(nid("computer"), "computer", "address bits",
    "A byte-addressable memory holds 64 KB (65,536 bytes). The minimum number of address bits needed to select any byte is:",
    opts, ans,
    f"65,536 = 2¹⁶, so 16 address bits give exactly one address per byte. In general n bits address 2ⁿ locations: 2¹⁴ = 16 KB, 2¹⁵ = 32 KB. "
    f"If the memory were word-addressable with 16-bit words, 32 K words would need only 15 bits.",
    "Computer Systems, memory (address width)", 1))

cache_bytes, block = 64 * 1024, 64
lines = cache_bytes // block
offset_bits = int(math.log2(block))
index_bits = int(math.log2(lines))
tag_bits = 32 - index_bits - offset_bits
assert (offset_bits, index_bits, tag_bits) == (6, 10, 16)
qs.append(Q(nid("computer"), "computer", "cache address fields",
    "A direct-mapped cache holds 64 KB of data in 64-byte blocks, in a system with 32-bit byte addresses. The number of tag bits in each address is:",
    ["6", "10", "16", "26"], 2,
    "The block offset needs log₂ 64 = 6 bits. The cache has 64 KB/64 B = 1,024 lines, so the index needs log₂ 1,024 = 10 bits. The tag is what remains: 32 − 10 − 6 = 16 bits, stored with each line to confirm which block it holds. "
    "A 2-way set-associative cache of the same size would halve the sets, taking one bit from the index and adding it to the tag.",
    "Computer Systems, memory hierarchy (direct-mapped cache fields)", 2))

page = 4096
offset = int(math.log2(page))
vpn_bits = 32 - offset
assert (offset, vpn_bits) == (12, 20)
qs.append(Q(nid("computer"), "computer", "virtual memory",
    "A system uses 32-bit virtual addresses and 4 KB pages. The number of bits in the virtual page number, and the size of the page offset, are:",
    ["20-bit page number, 12-bit offset", "12-bit page number, 20-bit offset", "22-bit page number, 10-bit offset", "16-bit page number, 16-bit offset"], 0,
    "A 4 KB page holds 2¹² bytes, so 12 address bits select the byte within the page and the remaining 32 − 12 = 20 bits name the page, giving 2²⁰ = 1,048,576 pages per address space. "
    "The page table translates the 20-bit virtual page number to a physical frame number; the offset passes through unchanged.",
    "Computer Systems, memory hierarchy (paging, address translation)", 1))

qs.append(Q(nid("computer"), "computer", "page faults",
    "A page fault occurs when a program:",
    ["references a virtual page that is not currently in physical memory", "references an address outside its address space", "divides by zero", "finds the data it needs in the cache"], 0,
    "The memory management unit raises a page fault when the page table entry for the referenced page is marked not present; the operating system then loads the page from disk, updates the page table, and restarts the instruction. "
    "An access outside the address space is a protection fault (a segmentation fault); divide by zero is an arithmetic exception; a cache hit is the opposite of a fault.",
    "Computer Systems, memory hierarchy (virtual memory, page faults)", 1))

qs.append(Q(nid("computer"), "computer", "direct memory access",
    "The main purpose of direct memory access (DMA) is to:",
    ["transfer blocks of data between an I/O device and memory without the CPU moving each word", "let the CPU access memory faster than the cache", "give the CPU direct control of every byte transferred to a device", "replace interrupts with polling"], 0,
    "A DMA controller takes over the bus and moves a block between a device and memory on its own, interrupting the CPU only when the whole transfer is done, so the CPU is free during long transfers such as disk and network I/O. "
    "Without DMA, programmed I/O makes the CPU copy every word itself; interrupts tell the CPU when a device needs attention, and polling has the CPU ask repeatedly.",
    "Computer Systems, I/O (DMA, interrupts, polling)", 1))

qs.append(Q(nid("computer"), "computer", "interrupts versus polling",
    "Compared with polling, interrupt-driven I/O has the advantage that:",
    ["the CPU does other work until a device signals that it needs service", "no context switching is ever needed", "device response time is always slower", "it needs no hardware support in the processor"], 0,
    "With polling the CPU repeatedly checks a status register, wasting cycles while the device is busy. With interrupts the device asserts a signal when it is ready; the CPU saves its state, runs the handler, and resumes, so the time in between is useful. "
    "The cost is the hardware and the context-switch overhead of each interrupt, which is why very fast, predictable devices are sometimes polled.",
    "Computer Systems, I/O (interrupts)", 1))

word = 0x40400000
value = struct.unpack(">f", struct.pack(">I", word))[0]
assert value == 3.0
qs.append(Q(nid("computer"), "computer", "IEEE 754 representation",
    "The 32-bit pattern 0x40400000, interpreted as an IEEE 754 single-precision number, has the value:",
    ["1.5", "2.0", "3.0", "6.0"], 2,
    "0x40400000 = 0100 0000 0100 0000 ... in binary. Sign bit 0 (positive); exponent field 1000 0000 = 128, so the exponent is 128 − 127 = 1; fraction field 100 0000 ... so the significand is 1.1₂ = 1.5. Value = +1.5 × 2¹ = 3.0. "
    "1.5 forgets the exponent; 6.0 would need an exponent field of 129 (0x40C00000).",
    "Computer Systems, data representation (IEEE 754 single precision)", 2))

le = struct.pack("<I", 0x12345678)
assert le[0] == 0x78
qs.append(Q(nid("computer"), "computer", "byte order",
    "The 32-bit value 0x12345678 is stored at address 1000 on a little-endian machine. The byte at address 1000 is:",
    ["0x12", "0x34", "0x56", "0x78"], 3,
    "Little-endian stores the least significant byte at the lowest address, so memory reads 78 56 34 12 from address 1000 upward. A big-endian machine stores 12 34 56 78. Network protocols use big-endian (network byte order), which is why hosts convert with functions such as htonl.",
    "Computer Systems, data representation (endianness)", 1))

assert ord("C") == 67
qs.append(Q(nid("computer"), "computer", "ASCII",
    "In ASCII, the letter A is 65 (0x41). The code for the letter C is:",
    ["0x43", "0x63", "0x42", "0x03"], 0,
    "Uppercase letters are consecutive from 0x41, so C = 0x41 + 2 = 0x43 = 67. Lowercase letters start at 0x61, exactly 0x20 higher, so case conversion is a matter of setting or clearing bit 5: c = 0x63. "
    "The option 0x03 is a control character (end of text).",
    "Computer Systems, data representation (ASCII)", 1))

k_stages, n_instr = 5, 100
cycles = k_stages + n_instr - 1
opts, ans = numeric_options(float(cycles), [100.0, 105.0, 500.0], "")
qs.append(Q(nid("computer"), "computer", "pipelining",
    "An ideal 5-stage pipeline with no stalls executes 100 instructions. The number of clock cycles needed is:",
    opts, ans,
    f"The first instruction takes 5 cycles to pass through all stages; after that one instruction completes every cycle, so the total is k + (n − 1) = 5 + 99 = {fmt(float(cycles))} cycles. Without pipelining the same work would take 5 × 100 = 500 cycles, a speedup approaching 5 for long instruction streams. "
    f"The option 105 adds k instead of k − 1.",
    "Computer Systems, architecture (pipeline timing)", 2))

bus_bytes, bus_f = 8, 200e6
bw_mem = bus_bytes * bus_f
opts, ans = numeric_options(bw_mem / 1e9, [bus_f / 1e9, 64 * bus_f / 1e9, 3.2], "GB/s")
qs.append(Q(nid("computer"), "computer", "memory bandwidth",
    "A memory bus is 64 bits wide and transfers one word every cycle at 200 MHz. Its peak bandwidth is most nearly:",
    opts, ans,
    f"64 bits is 8 bytes per transfer, so the peak bandwidth is 8 bytes × 200 × 10⁶ transfers/s = {fmt(bw_mem/1e9)} GB/s. A double-data-rate bus transferring on both clock edges would double it. "
    f"The option {fmt(64*bus_f/1e9)} GB/s multiplies by bits instead of bytes; {fmt(bus_f/1e9)} GB/s counts one byte per transfer; 3.2 GB/s would be the double-data-rate figure.",
    "Computer Systems, architecture (bus bandwidth)", 1))

assert len(qs) == 37, len(qs)
write_batch(qs)
