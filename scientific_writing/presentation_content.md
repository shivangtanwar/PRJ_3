# Literature Review: Cost-Recall Tradeoffs in Automated Smart Contract Security Analysis

---

## Slide 1 — Title

**Title:** Literature Review on Cost-Recall Tradeoffs in Automated Smart Contract Security Analysis

**Subtitle:** Course: Scientific Writing (SKL-4801)

**Group Members:** Shivang & Vansh Jaitly

**Date:** April 2026

---

## Slide 2 — Introduction and Motivation

### The Stakes
- Smart contracts on Ethereum manage **over $100 billion** in digital assets
- Security breaches have caused **$6B+ in losses** since 2016 (DAO hack, Parity wallet, Ronin bridge)
- Once deployed, smart contracts are **immutable** — vulnerabilities cannot be patched

### The Problem
- Developers embed security analysis tools into **CI/CD pipelines** for pre-deployment scanning
- Three dominant analysis paradigms exist:
  - **Static analysis** (e.g., Slither) — fast, pattern-based detection (~1–2s per contract)
  - **Symbolic execution** (e.g., Mythril) — thorough, path-based analysis (~80s mean, up to 240s)
  - **Property-based fuzzing** (e.g., Echidna) — tests user-defined invariants via randomized inputs
- **Key assumption under question:** Combining heterogeneous tools yields better security coverage
- **But does this hold** when CI pipelines impose hard time budgets, and tools crash or timeout?

---

## Slide 3 — Overview and Critical Analysis of Literature

### Category 1: Large-Scale Tool Comparisons
| Study | Tools | Scale | Key Finding | Limitation |
|-------|-------|-------|-------------|------------|
| Durieux et al. [1] | 9 tools | 47,587 contracts | Only 42% vulns detected by all tools combined; Mythril was most accurate at 27% | No failure rates, no cost analysis |
| SmartBugs 2.0 [7] | 19 tools | 3.25M analyses | Standardized execution framework enabling reproducible comparison | Failure rates partially mentioned but not formalized |

### Category 2: Bug Injection & Effectiveness Studies
| Study | Approach | Key Finding | Limitation |
|-------|----------|-------------|------------|
| Ghaleb & Pattabiraman [3] | Bug injection via SolidiFI on 6 tools | 129–4,137 bugs missed per tool; high false negatives | Tests detection capability only — no operational constraints |
| Zhang et al. [6] | 516 real-world exploits (2021–2022) | 80%+ are "Machine Unauditable Bugs" (MUBs) | Categorizes what tools *can't* detect, not operational reliability |

### Category 3: Hybrid / Combined Pipelines
| Study | Combination | Key Finding | Limitation |
|-------|-------------|-------------|------------|
| MPro [8] | Slither + Mythril at algorithm level | N-times faster than standalone Mythril for depth-n vulns | No pipeline-level cost or failure evaluation |
| ConFuzzius [2] | Fuzzing + symbolic execution | F1 = 94.6% — highest overall accuracy in one benchmark | Single hybrid tool, not a multi-tool pipeline evaluation |
| GNNSE [11] | GNN pre-screen + symbolic execution | Pre-screens high-risk contracts before deep analysis | ML-based routing — no cost-recall tradeoff evaluation |

### Category 4: Empirical "Does It Work?" Studies
| Study | Key Question | Key Finding | Limitation |
|-------|-------------|-------------|------------|
| Perez & Livshits [5] | Are flagged vulnerabilities actually exploited? | Only 1.98% of 23,327 "vulnerable" contracts were exploited | Challenges *value* of detection, not reliability |
| Perez & Livshits [10] | Does anyone care about smart contract vulnerabilities? | Low exploitation rates despite widespread flagging | No operational evaluation |

### Common Limitation Across All Studies
> **No study distinguishes conditional recall (detection on completed analyses) from operational recall (detection under CI constraints). Tool failure rates are not treated as first-class metrics.**

---

## Slide 4 — Research Gap

### What Has Been Achieved ✓
- Multiple tool comparison studies covering 9–25 tools [1][3][7]
- Detection capability (recall, precision, F1) is well-documented per tool
- Hybrid approaches combining static + symbolic + fuzzing are explored [2][8]
- Comprehensive vulnerability taxonomies exist (192 vuln types, 219 tools catalogued) [9]

### What Is Missing ✗
- No study distinguishes **conditional recall** (on completed analyses) from **operational recall** (under CI constraints)
- Tool **failure rates** (timeouts, crashes) are not treated as first-class evaluation metrics
- **Cost-recall tradeoffs** across execution policies are not quantified
- **Routing/gating strategies** for multi-tool pipelines are not empirically evaluated
- The role of property-based fuzzing (Echidna) in complementing static + symbolic pipelines is underexplored

### THE RESEARCH GAP
> Existing evaluations measure detection capability under ideal conditions, but CI/CD pipelines impose hard time budgets. **The gap between theoretical capability and operational reliability — and its impact on the value of combining heterogeneous tools — remains unquantified.**

---

## Slide 5 — Proposed Direction

### Research Question
*Does combining heterogeneous analysis tools (static analysis + symbolic execution + property-based fuzzing) yield meaningfully better vulnerability detection than a single tool under CI-constrained conditions, and can severity-based gating reduce the compute overhead of the combined approach while preserving recall?*

### Pre-Registered Hypotheses
| ID | Hypothesis | Threshold |
|----|-----------|-----------|
| **H1** | Combined operational recall exceeds best single tool by ≥15 percentage points | Δ ≥ 15pp |
| **H2** | Each tool detects ≥1 SWC class that the others miss | ≥1 unique SWC per tool |
| **H3** | Gated policy achieves ≥90% of full recall at ≤40% compute cost | recall ≥ 0.90 AND cost ≤ 0.40 |

### Proposed Approach (GuardChain Pipeline)
- Build a **unified pipeline** integrating three tools:
  - **Slither** (static analysis, v0.10.4) — fast baseline
  - **Mythril** (symbolic execution, v0.24.8) — deep path analysis
  - **Echidna** (property-based fuzzing, v2.2.5) — invariant testing
- Evaluate on a **38-contract SWC-stratified benchmark** (36 ground-truth instances, 13 SWC classes)
- Introduce **dual recall metrics**: conditional (capability) vs. operational (reliability)
- Compare **three execution policies**: single-tool (P1), full combined (P2), severity-gated (P2c)

### Expected Outcomes
- Quantify the **conditional-operational recall gap** and demonstrate how failures reverse tool rankings
- Determine the **cost-recall Pareto frontier** for heterogeneous security pipelines
- Evaluate whether **severity-based gating** can effectively route expensive analysis to where it adds value

---

## Slide 6 — References (IEEE Format)

[1] T. Durieux, J. F. Ferreira, R. Abreu, and P. Cruz, "Empirical Review of Automated Analysis Tools on 47,587 Ethereum Smart Contracts," in *Proc. ICSE*, 2020, pp. 530–540. doi: 10.1145/3377811.3380338

[2] C. Ferreira Torres, A. K. Iannillo, A. Gervais, and R. State, "ConFuzzius: A Data Dependency-Aware Hybrid Fuzzer for Smart Contracts," in *Proc. IEEE EuroS&P*, 2021, pp. 103–119. doi: 10.1109/EuroSP51992.2021.00018

[3] A. Ghaleb and K. Pattabiraman, "How Effective Are Smart Contract Analysis Tools? Evaluating Smart Contract Static Analysis Tools Using Bug Injection," in *Proc. ISSTA*, 2020, pp. 415–427. doi: 10.1145/3395363.3397385

[4] M. Mossberg et al., "Manticore: A User-Friendly Symbolic Execution Framework for Binaries and Smart Contracts," in *Proc. ASE*, 2019. doi: 10.1109/ASE.2019.00133

[5] D. Perez and B. Livshits, "Smart Contract Vulnerabilities: Vulnerable Does Not Imply Exploited," in *Proc. USENIX Security*, 2021, pp. 1325–1341.

[6] Z. Zhang, B. Zhang, W. Xu, and Z. Lin, "Demystifying Exploitable Bugs in Smart Contracts," in *Proc. ICSE*, 2023, pp. 615–627. doi: 10.1109/ICSE48619.2023.00061

[7] J. F. Ferreira, P. Cruz, T. Durieux, and R. Abreu, "SmartBugs 2.0: An Execution Framework for Weakness Detection in Ethereum Smart Contracts," in *Proc. ASE*, 2023.

[8] W. Zhang et al., "MPro: Combining Static and Symbolic Analysis for Scalable Testing of Smart Contract," in *Proc. IEEE ISSRE*, 2019, pp. 456–462. doi: 10.1109/ISSRE.2019.00052

[9] E. Iuliano and D. Di Nucci, "Smart Contract Vulnerabilities, Tools, and Benchmarks: An Updated Systematic Literature Review," *arXiv preprint*, 2024.

[10] D. Perez and B. Livshits, "Smart Contract Vulnerabilities: Does Anyone Care?" *arXiv preprint*, 2019.

[11] GNNSE: "Combining Graph Neural Networks with Symbolic Execution for Smart Contract Vulnerability Detection," *Computer Systems Science and Engineering*, 2024.
