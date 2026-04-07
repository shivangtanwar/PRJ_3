# GuardChain Literature Review — Presentation Guide

> **Mid-Term Presentation: Scientific Writing (SKL-4801)**
> Duration: ~10–12 minutes + Q&A

---

## Slide 1: Title Slide (~30 seconds)

**What to say:**
- "Our literature review covers cost-recall tradeoffs in automated smart contract security analysis."
- "Specifically, we investigate whether combining multiple security tools — static analyzers and symbolic executors — actually delivers better vulnerability detection in real-world CI/CD pipelines."

**Note:** Fill in your group member names and date before presenting.

---

## Slide 2: Introduction and Motivation (~2 minutes)

**Talking points:**
1. Start with the **stakes**: "Smart contracts on Ethereum manage over $100 billion in assets. Security vulnerabilities have caused losses exceeding $6 billion — this is not an academic exercise."
2. Explain the **three paradigms**:
   - "Static analysis, like Slither, is fast — 1 to 2 seconds per contract. It pattern-matches known vulnerabilities."
   - "Symbolic execution, like Mythril, is thorough — it explores execution paths using constraint solving, but takes 80+ seconds on average."
   - "Property-based fuzzing, like Echidna, tests user-defined invariants through randomized inputs — it catches what others specify but can't detect."
3. State the **assumption being questioned**: "The common assumption in the field is: more tools = better coverage. But nobody asks whether this holds when you have a CI pipeline with a fixed time budget."

---

## Slide 3: Literature Overview (~3–4 minutes)

**This is the core of the presentation. Walk through each category:**

### Category 1 — Large-Scale Comparisons
- "Durieux et al. in 2020 ran 9 tools on nearly 48,000 contracts. Only 42% of known vulnerabilities were detected by all tools combined. But they didn't report how often tools failed or crashed."
- "SmartBugs 2.0 in 2023 extended this to 19 tools with a standardized framework. Again, failure rates were only partially mentioned."

### Category 2 — Bug Injection Studies
- "Ghaleb and Pattabiraman injected known bugs into contracts. They found that tools missed between 129 and 4,137 injected bugs. But this only tests detection *capability* — not what happens when tools time out."
- "Zhang et al. went further — they studied 516 real-world exploits and found 80% are fundamentally undetectable by automated tools. These are 'Machine Unauditable Bugs.'"

### Category 3 — Hybrid Pipelines
- "MPro combined Slither and Mythril — the same two tools we study — but at the algorithm level. They don't ask 'does this pipeline deliver value under cost constraints?'"
- "ConFuzzius is a hybrid fuzzer with impressive accuracy (F1 = 94.6%), but it's a single tool, not a pipeline evaluation."

### Category 4 — Empirical Studies
- "Perez and Livshits showed that only 2% of flagged-vulnerable contracts were actually exploited. This challenges the *value* of detection. Our work challenges the *reliability* of detection."

### Key takeaway
- "Across all this work, there's a shared blind spot: nobody reports what happens when tools fail. Nobody quantifies cost-per-finding. Nobody evaluates routing strategies."

---

## Slide 4: Research Gap (~2 minutes)

**Talking points:**
1. Acknowledge what exists: "The field has good coverage of *what tools can detect* under ideal conditions."
2. State the gap clearly: "What's missing is the gap between theoretical capability and operational reliability. When a symbolic executor times out on 18% of contracts, the recall you report is not the recall you get in a CI pipeline."
3. Emphasize: "No prior work formalizes the distinction between conditional recall — detection on contracts that completed — and operational recall — detection across all contracts including failures."
4. This is analogous to clinical trials: "Per-protocol analysis vs. intention-to-treat analysis. The clinical trial community solved this decades ago. The smart contract security field has not adopted this distinction."

---

## Slide 5: Proposed Direction (~2 minutes)

**Talking points:**
1. State your research question clearly.
2. Walk through the three hypotheses — these are pre-registered, meaning you committed to them before running the evaluation:
   - "H1 asks: is the combined approach at least 15 percentage points better?"
   - "H2 asks: does each tool find something unique?"
   - "H3 asks: can a smart gating strategy cut cost while preserving most of the recall?"
3. Describe the approach: "We build a unified pipeline, evaluate on a benchmark of 38 contracts with 36 known vulnerability instances across 13 SWC classes."
4. Expected outcome: "We expect to be able to quantify the exact gap between what tools *can* detect and what they *do* detect under CI constraints."

---

## Slide 6: References (~30 seconds)

- "All references are in IEEE format with DOIs."
- Don't read them out — just acknowledge they're there.

---

## Likely Viva Questions and Answers

### Q: Why only 2 tools? Why not more?
**A:** "We intentionally trade breadth for depth. Existing studies compare 9–25 tools superficially. We compare 2 tools deeply — measuring failure rates, cost, and routing — which no prior study does."

### Q: Is 38 contracts enough?
**A:** "It's a controlled benchmark, not a production survey. With 36 ground-truth instances, our recall estimates have wide confidence intervals (~±15pp), which we acknowledge as a limitation. The contribution is the evaluation framework, not the specific numbers."

### Q: What is SWC?
**A:** "SWC stands for Smart Contract Weakness Classification — it's the standard taxonomy for Ethereum vulnerabilities, maintained by the Ethereum foundation. Each vulnerability type gets an ID like SWC-107 for reentrancy."

### Q: Why is this a negative result study?
**A:** "Two of our three hypotheses fail. That's actually the point — it shows that the naive assumption 'more tools = better' doesn't hold under operational constraints. Negative results are valuable because they prevent teams from wasting compute resources."

### Q: How is your work different from MPro?
**A:** "MPro integrates Slither and Mythril at the algorithm level to find deeper bugs. We evaluate them as independent pipeline components. MPro asks 'can we build a better tool?' — we ask 'does combining existing tools deliver operational value?'"
