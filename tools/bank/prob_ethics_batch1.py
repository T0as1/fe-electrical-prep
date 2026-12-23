"""Probability and Statistics (prob-002 to prob-012, 11) and Ethics and
Professional Practice (ethics-002 to ethics-012, 11).

Probability sub-topics: central tendency and dispersion; distributions
(binomial, normal, Poisson, uniform, exponential); expected value;
estimation (confidence intervals). Ethics sub-topics: codes of ethics,
competence, sealing work, conflicts of interest, confidentiality, gifts,
whistleblowing, licensure, contracts, intellectual property, expert testimony.

Run from the repo root:  python3 tools/bank/prob_ethics_batch1.py
"""
import math
import statistics

from common import Q, fmt, numeric_options, write_batch

qs: list[Q] = []
counters = {"prob": 1, "ethics": 1}


def nid(area: str) -> str:
    counters[area] += 1
    return f"{area}-{counters[area]:03d}"


def phi(z: float) -> float:
    """Standard normal CDF."""
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


# ====================================================== Probability and Statistics
data = [2, 3, 3, 7, 10]
assert statistics.median(data) == 3 and statistics.mean(data) == 5
qs.append(Q(nid("prob"), "prob", "central tendency",
    "For the data set {2, 3, 3, 7, 10}, the median is:",
    ["3", "5", "7", "10"], 0,
    "Sort the values (they already are) and take the middle one: with five values the median is the third, 3. The mean is (2 + 3 + 3 + 7 + 10)/5 = 5 and the mode is also 3. "
    "The median is less affected by the outlier 10 than the mean is, which is why it is preferred for skewed data.",
    "Probability and Statistics, measures of central tendency", 1))

data2 = [2, 4, 4, 4, 5, 5, 7, 9]
s_sample = statistics.stdev(data2)
s_pop = statistics.pstdev(data2)
opts, ans = numeric_options(s_sample, [s_pop, statistics.variance(data2), 4.0], "")
qs.append(Q(nid("prob"), "prob", "standard deviation",
    "A sample consists of the eight values 2, 4, 4, 4, 5, 5, 7 and 9. The sample standard deviation is most nearly:",
    opts, ans,
    f"The mean is 40/8 = 5. The squared deviations are 9, 1, 1, 1, 0, 0, 4, 16, summing to 32. For a sample, divide by n − 1 = 7: s² = 32/7 = {fmt(statistics.variance(data2))}, so s = {fmt(s_sample)}. "
    f"Dividing by n = 8 gives the population standard deviation {fmt(s_pop)}, which is the option 2; {fmt(statistics.variance(data2))} is the variance, not its square root.",
    "Probability and Statistics, measures of dispersion (sample standard deviation)", 2))

p_bin = math.comb(5, 2) * 0.3**2 * 0.7**3
p_le2 = sum(math.comb(5, k) * 0.3**k * 0.7**(5 - k) for k in range(3))
opts, ans = numeric_options(p_bin, [0.3**2 * 0.7**3, 0.3**2, p_le2], "")
qs.append(Q(nid("prob"), "prob", "binomial distribution",
    "A component fails a test with probability 0.3, independently of the others. In a batch of 5, the probability that exactly 2 fail is most nearly:",
    opts, ans,
    f"Binomial: P(X = 2) = C(5, 2) p² (1 − p)³ = 10 × 0.09 × 0.343 = {fmt(p_bin)}. The combination counts the 10 ways to choose which two of the five fail. "
    f"The option {fmt(0.3**2*0.7**3)} forgets the combination factor; 0.09 is p² alone; {fmt(p_le2)} is the probability of at most 2 failures, a different question.",
    "Probability and Statistics, probability distributions (binomial)", 2))

p_norm = 1 - phi(1.5)
opts, ans = numeric_options(p_norm, [phi(1.5), 0.1587, 0.5], "")
qs.append(Q(nid("prob"), "prob", "normal distribution",
    "A quantity is normally distributed with mean 100 and standard deviation 10. The probability that a value exceeds 115 is most nearly:",
    opts, ans,
    f"Standardize: z = (115 − 100)/10 = 1.5. From the standard normal table, Φ(1.5) = {fmt(phi(1.5), sig=4)}, so P(Z > 1.5) = 1 − {fmt(phi(1.5), sig=4)} = {fmt(p_norm)}. "
    f"The option {fmt(phi(1.5))} is the probability of being below 115; 0.1587 is P(Z > 1), one standard deviation instead of one and a half.",
    "Probability and Statistics, probability distributions (normal, z-scores)", 2))

ev = 0.2 * 10 + 0.8 * (-2)
assert abs(ev - 0.4) < 1e-12
opts, ans = ["−$1.60", "$0.40", "$2.00", "$4.00"], 1
qs.append(Q(nid("prob"), "prob", "expected value",
    "In a game you win $10 with probability 0.2 and lose $2 with probability 0.8. The expected value of one play is most nearly:",
    opts, ans,
    f"E = Σ x P(x) = (10)(0.2) + (−2)(0.8) = 2 − 1.6 = $0.40: on average the game pays 40 cents per play, so it favors the player over many plays even though losing is the more likely outcome. "
    f"The option $2.00 counts only the winning branch; −$1.60 only the losing branch.",
    "Probability and Statistics, expected value", 1))

pa, pb = 0.5, 0.4
p_or = pa + pb - pa * pb
opts, ans = numeric_options(p_or, [pa + pb, pa * pb, 0.6], "")
qs.append(Q(nid("prob"), "prob", "independent events",
    "Two independent events have probabilities P(A) = 0.5 and P(B) = 0.4. The probability that at least one of them occurs is most nearly:",
    opts, ans,
    f"For independent events P(A and B) = P(A)P(B) = 0.20, and P(A or B) = P(A) + P(B) − P(A and B) = 0.5 + 0.4 − 0.2 = {fmt(p_or)}. "
    f"Equivalently, 1 − P(neither) = 1 − (0.5)(0.6) = 0.7. The option 0.9 adds the probabilities and double-counts the overlap; 0.2 is the probability of both.",
    "Probability and Statistics, probability (independent events, union)", 1))

prev, sens, spec = 0.01, 0.99, 0.95
ppv = prev * sens / (prev * sens + (1 - prev) * (1 - spec))
opts, ans = numeric_options(ppv, [sens, 0.95, 0.05], "")
qs.append(Q(nid("prob"), "prob", "Bayes' theorem",
    "A fault is present in 1% of units. A test detects a fault that is present with probability 0.99 and gives a false alarm on a good unit with probability 0.05. The probability that a unit which tests positive actually has the fault is most nearly:",
    opts, ans,
    f"Bayes' theorem: P(fault | positive) = P(positive | fault) P(fault)/P(positive) = (0.99 × 0.01)/(0.99 × 0.01 + 0.05 × 0.99) = 0.0099/(0.0099 + 0.0495) = {fmt(ppv)}. "
    f"Because faults are rare, most positives are false alarms from the 99% of good units. The option 0.99 is the test's sensitivity, which is the reverse conditional probability.",
    "Probability and Statistics, probability (Bayes' theorem)", 3))

p_pois = math.exp(-2)
opts, ans = numeric_options(p_pois, [2 * math.exp(-2), 0.5, 0.0183], "")
qs.append(Q(nid("prob"), "prob", "Poisson distribution",
    "Requests arrive at a server at an average rate of 2 per minute, following a Poisson process. The probability that no request arrives in a given minute is most nearly:",
    opts, ans,
    f"Poisson with λ = 2: P(X = 0) = e^(−λ) λ⁰/0! = e⁻² = {fmt(p_pois)}. The probability of exactly one arrival would be 2e⁻² = {fmt(2*math.exp(-2))}. "
    f"The option 0.0183 is e⁻⁴, for a two-minute interval; 0.5 is a guess with no basis.",
    "Probability and Statistics, probability distributions (Poisson)", 2))

var_u = (10 - 0) ** 2 / 12
opts, ans = numeric_options(var_u, [5.0, 2.89, 100.0], "")
qs.append(Q(nid("prob"), "prob", "uniform distribution",
    "A random variable is uniformly distributed between 0 and 10. Its variance is most nearly:",
    opts, ans,
    f"For a continuous uniform distribution on [a, b], the mean is (a + b)/2 = 5 and the variance is (b − a)²/12 = 100/12 = {fmt(var_u)}, so the standard deviation is {fmt(math.sqrt(var_u))}. "
    f"The option 5 is the mean; 2.89 is the standard deviation; 100 is (b − a)² without the 12.",
    "Probability and Statistics, probability distributions (continuous uniform)", 1))

moe = 1.96 * 10 / math.sqrt(100)
opts, ans = numeric_options(moe, [1.645, 19.6, 0.196], "")
qs.append(Q(nid("prob"), "prob", "confidence intervals",
    "A sample of 100 measurements has a mean of 50. The population standard deviation is known to be 10. The margin of error of a 95% confidence interval for the population mean is most nearly:",
    opts, ans,
    f"The standard error of the mean is σ/√n = 10/√100 = 1. For 95% confidence with σ known, z = 1.96, so the margin of error is 1.96 × 1 = {fmt(moe)} and the interval is 50 ± 1.96, from 48.0 to 52.0. "
    f"The option 1.645 is the z-value for 90% confidence; 19.6 forgets to divide σ by √n.",
    "Probability and Statistics, estimation (confidence interval for the mean)", 2))

rel = math.exp(-0.001 * 500)
opts, ans = numeric_options(rel, [0.5, 1 - rel, 0.95], "")
qs.append(Q(nid("prob"), "prob", "exponential distribution",
    "A component has a constant failure rate of 0.001 failures per hour, so its lifetime is exponentially distributed. The probability that it survives 500 hours is most nearly:",
    opts, ans,
    f"For an exponential lifetime the reliability is R(t) = e^(−λt) = e^(−0.001 × 500) = e^(−0.5) = {fmt(rel)}. The mean time to failure is 1/λ = 1,000 hours, and the chance of surviving to the mean is only e⁻¹ = 0.368. "
    f"The option {fmt(1-rel)} is the probability of failing before 500 hours; 0.5 assumes a linear 500/1,000.",
    "Probability and Statistics, probability distributions (exponential, reliability)", 2))

# ================================================= Ethics and Professional Practice
qs.append(Q(nid("ethics"), "ethics", "codes of ethics",
    "According to the codes of ethics of the engineering profession, an engineer's foremost obligation is to:",
    ["hold paramount the safety, health and welfare of the public", "act as a faithful agent of the employer", "protect the reputation of the profession", "complete projects within budget and schedule"], 0,
    "Every major engineering code places public safety, health and welfare first; loyalty to employer and client, honesty toward the profession, and competent performance all follow, and none of them may override the first. "
    "When they conflict, as when an employer wants a hazard ignored, the public comes first.",
    "Ethics and Professional Practice, codes of ethics (paramount duty)", 1))

qs.append(Q(nid("ethics"), "ethics", "competence",
    "An electrical engineer is asked by a client to design the structural steel for a small building, work outside the engineer's training and experience. The engineer should:",
    ["decline, or arrange for a qualified structural engineer to perform and take responsibility for that work", "accept, since a licensed engineer may practice in any discipline", "accept and learn the subject from textbooks during the project", "accept if the client signs a waiver of liability"], 0,
    "Engineers must practice only in areas of their competence. The ethical course is to decline the structural design or to bring in a qualified engineer who takes responsible charge of it. A license does not confer competence in every field, and a client's waiver does not remove the duty to the public who will use the building.",
    "Ethics and Professional Practice, codes of ethics (practice within competence)", 1))

qs.append(Q(nid("ethics"), "ethics", "sealing documents",
    "A licensed professional engineer may apply their seal to engineering drawings only if the drawings:",
    ["were prepared by the engineer or under the engineer's direct supervision and responsible charge", "were prepared by any licensed engineer in the same firm", "have been reviewed and approved by the client", "were checked by the engineer after being prepared by an unlicensed consultant elsewhere"], 0,
    "A seal certifies that the work was done under the sealing engineer's responsible charge: the engineer directed the work and can answer for every decision in it. Sealing work prepared by others without that supervision (plan stamping) is a violation of the model rules in every jurisdiction and grounds for losing the license. "
    "Client approval has nothing to do with the engineer's professional certification.",
    "Ethics and Professional Practice, professional responsibility (seals and responsible charge)", 1))

qs.append(Q(nid("ethics"), "ethics", "conflicts of interest",
    "An engineer evaluating bids for a client learns that one bidder is a company in which the engineer's spouse holds a large investment. The engineer should:",
    ["disclose the interest to the client promptly and let the client decide how to proceed", "say nothing, provided the evaluation is done fairly", "evaluate the bids but recuse from the final recommendation only", "withdraw from the project without explanation"], 0,
    "Codes of ethics require engineers to disclose all known or potential conflicts of interest that could influence, or appear to influence, their judgment. The client is then informed and can decide whether the engineer continues. "
    "Silence, even with honest intent, leaves the client unable to protect its own interests and exposes the engineer if the connection surfaces later.",
    "Ethics and Professional Practice, ethical considerations (conflicts of interest)", 1))

qs.append(Q(nid("ethics"), "ethics", "confidentiality",
    "While working for a client, an engineer learns details of the client's unreleased product. A competitor later offers the engineer a consulting job and asks about those details. The engineer should:",
    ["refuse to disclose the confidential information, with or without the new job", "disclose it, because the earlier project is finished", "disclose it only if the competitor pays for the information", "disclose it if the first client is not told"], 0,
    "Engineers must not reveal confidential information about the business affairs or technical processes of a present or former client or employer without consent. The duty survives the end of the engagement. "
    "The only exceptions are where disclosure is required by law or needed to protect the public.",
    "Ethics and Professional Practice, ethical considerations (confidentiality)", 1))

qs.append(Q(nid("ethics"), "ethics", "gifts and inducements",
    "A supplier competing for a contract that an engineer will help award offers the engineer an all-expenses-paid holiday. The engineer should:",
    ["decline the offer, because it could influence or appear to influence the award", "accept it, as long as the contract decision is made on merit", "accept it and declare it as income", "accept it if other bidders are offered the same"], 0,
    "Codes of ethics prohibit soliciting or accepting gifts or other valuable consideration from parties dealing with the engineer's client or employer in connection with the engineer's work. The appearance of influence is enough; a fair decision afterward does not cure it. "
    "A token item of nominal value, such as a branded pen, is generally allowed; a holiday is not.",
    "Ethics and Professional Practice, ethical considerations (gifts)", 1))

qs.append(Q(nid("ethics"), "ethics", "public safety and whistleblowing",
    "An engineer discovers that a product already on the market has a defect that could injure users. The employer, after being informed in writing, refuses to act. The engineer's appropriate next step is to:",
    ["report the hazard to the appropriate regulatory authority", "do nothing further, having fulfilled the duty by informing the employer", "post the defect on social media to warn the public", "resign quietly and sign a nondisclosure agreement"], 0,
    "When the employer will not address a danger to the public, the duty to hold public safety paramount requires the engineer to notify the authority that can act, such as a product-safety regulator. Informing the employer is the first step, not the last. "
    "Public posting bypasses the bodies able to verify and remedy the hazard and can expose the engineer to defamation claims; resignation leaves the danger in place.",
    "Ethics and Professional Practice, public protection (reporting hazards)", 2))

qs.append(Q(nid("ethics"), "ethics", "licensure",
    "The principal purpose of professional engineering licensure, administered by state licensing boards, is to:",
    ["protect the public health, safety and welfare by ensuring that practitioners meet minimum standards", "increase the earnings of licensed engineers by limiting competition", "certify that an engineer is an expert in every branch of engineering", "replace the need for engineers to follow a code of ethics"], 0,
    "Licensing laws exist to protect the public: a license attests that the holder has met education, examination and experience requirements, and the board can discipline or remove those who practice negligently or unethically. "
    "Passing the FE exam leads to certification as an engineer-in-training; the PE license follows the PE exam and the required years of progressive experience.",
    "Ethics and Professional Practice, public protection and regulatory issues (licensure)", 1))

qs.append(Q(nid("ethics"), "ethics", "contracts",
    "For a contract to be legally enforceable, it must generally have:",
    ["an offer, an acceptance, and consideration exchanged by competent parties for a lawful purpose", "a written document signed by both parties and notarized", "a fixed price and a completion date", "the approval of a licensed engineer"], 0,
    "A contract forms when one party makes an offer, the other accepts it, and each gives something of value (consideration), with the parties legally competent and the purpose lawful. Many contracts need not be in writing at all, though construction contracts usually are, and notarization is not a general requirement. "
    "Price and schedule are common terms, but their absence does not void an agreement.",
    "Ethics and Professional Practice, agreements and contracts (elements of a contract)", 1))

qs.append(Q(nid("ethics"), "ethics", "intellectual property",
    "A firm develops a novel manufacturing process and also writes the control software for it. The form of intellectual-property protection that applies to each is, respectively:",
    ["a patent for the process and copyright for the software's code", "copyright for the process and a patent for the software's code", "a trademark for both", "a trade secret for the process and a trademark for the software"], 0,
    "Patents protect new, useful and non-obvious inventions, including processes, for a limited term (20 years from filing in the United States) in exchange for public disclosure. Copyright protects original works of authorship, which includes source code, automatically from creation. "
    "A trademark protects a brand identifier, not a technology; a trade secret is an alternative to a patent only if the process can be kept confidential.",
    "Ethics and Professional Practice, intellectual property (patents, copyright, trademarks)", 2))

qs.append(Q(nid("ethics"), "ethics", "expert testimony",
    "An engineer retained as an expert witness in a lawsuit should:",
    ["give objective, truthful testimony based on adequate knowledge of the facts and technical competence", "advocate for the party that is paying the fee", "withhold findings that would hurt the retaining party's case", "testify on any technical matter the attorney asks about, whether or not it is within the engineer's expertise"], 0,
    "Codes of ethics require engineers to be objective and truthful in professional reports, statements and testimony, and to express opinions only when founded on adequate knowledge and competence. An expert serves the tribunal's understanding, not the client's advocacy; the attorney does the advocating.",
    "Ethics and Professional Practice, professional responsibility (expert testimony)", 1))

assert len(qs) == 22, len(qs)
write_batch(qs)
