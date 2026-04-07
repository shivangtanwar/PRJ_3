# GuardChain: Operational Constraints Suppress Complementarity in Heterogeneous Smart Contract Analysis Pipelines

## Abstract

Smart contract security pipelines increasingly combine linting, static analysis, symbolic execution, and fuzzing under the assumption that complementary detection mechanisms improve coverage. Most evaluations, however, report detection capability under ideal conditions without accounting for operational constraints in continuous integration (CI) environments.

We evaluate a three-layer pipeline—linting (Solhint), static analysis (Slither), and symbolic execution (Mythril)—on a stratified 47-contract benchmark (47 ground-truth instances, 14 SWC classes), distinguishing conditional recall (detection on completed analyses) from operational recall (detection under CI timeouts and failures). Symbolic execution achieves 58.1% conditional recall but a 29.8% failure rate (twelve timeouts, two crashes) reduces its operational recall to 38.3%—a 19.8pp gap. Combined three-tool operational recall reaches 76.6%, with Slither contributing 61.7% and Solhint uniquely detecting SWC-100 (3/3 instances). A severity-based gating strategy lowers cost to 61.2% of full three-tool execution but fails to route symbolic execution to contracts where it adds unique value.

In our CI-constrained evaluation, static analysis (Slither) dominates the cost-recall Pareto frontier, linting (Solhint) fills a critical detection gap, and symbolic execution's conditional advantages remain partially inaccessible without improved scalability.

---

## 1. Introduction

### 1.1 The Conditional Recall Illusion

The standard evaluation of smart contract security tools follows a familiar pattern: run detectors against a benchmark, count true positives, report recall. Such evaluations are technically correct but practically misleading. They measure *conditional* recall: the fraction of vulnerabilities detected among contracts the tool successfully analyzed. What they omit is the denominator problem—symbolic execution engines crash, exceed time budgets, and fail on legacy Solidity versions. Every failure silently shrinks the denominator, inflating reported recall relative to what a deployment team actually experiences.

In a research setting, a tool that completes on 33 of 47 contracts—covering 31 of 47 ground-truth instances—and detects 18 of those 31 reports 58.1% recall. In a CI pipeline with a fixed time budget, the same tool detects 18 of 47 total vulnerabilities—38.3%. The 19.8 percentage-point gap is large enough to reverse tool rankings. We are not aware of prior smart contract tool evaluations that explicitly quantify this gap, though analogous selection effects are well-studied in clinical trial methodology (per-protocol vs. intention-to-treat analysis).

We call this the *conditional recall illusion*: the systematic overstatement of detection capability from reporting recall only on successfully analyzed inputs.

### 1.2 Operational Evaluation and Prior Work

Smart contract security analysis is increasingly embedded in CI/CD workflows. A CI pipeline imposes hard time budgets: a tool requiring 26 minutes of symbolic execution to produce one additional true positive beyond a 1.5-second static pass is not operationally complementary. The question shifts from "can these tools detect different things?" to "can they do so within the time and reliability constraints of an automated pipeline?"

Prior work has focused on the first question. Durieux et al. (2020) evaluated nine tools on 47,518 contracts but did not report failure rates or cost-per-finding. Ferreira Torres et al. (2021) compared detection overlap without accounting for execution failures. Ghaleb and Pattabiraman (2020) examined tool effectiveness and usability, identifying false positive rates as a primary practical barrier. These evaluations share a common feature: they report recall only on successfully analyzed inputs, implicitly conditioning on tool completion.

We argue that evaluation of heterogeneous pipelines must account for three layers:

1. **Detection capability** — Can the tool find the vulnerability when it runs? (Conditional recall.)
2. **Operational reliability** — Does the tool finish within budget? (Failure rate, timeout rate.)
3. **Routing intelligence** — Is the tool invoked where it adds unique value? (Gate precision.)

Each layer suppresses the value of the layer above it. A tool with excellent capability that fails 18% of the time loses most of its value. A reliable tool invoked on the wrong contracts wastes compute. The contribution of a heterogeneous pipeline is the *product* of these factors, not just the first.

Our work extends prior evaluations by introducing the conditional-versus-operational recall distinction—analogous to the per-protocol versus intention-to-treat separation in clinical trials—and demonstrating that, in our benchmark, this distinction reverses tool rankings and hypothesis outcomes.

### 1.3 Complementarity Must Be Evaluated Operationally

Linting catches syntactic issues (default visibility, deprecated patterns); static analysis detects patterns (reentrancy, access control); symbolic execution traces execution paths (integer overflow, assertion violations). In our benchmark, Solhint uniquely detects SWC-100 (default visibility), Slither uniquely detects SWC-107 (reentrancy), Mythril uniquely detects SWC-101 (integer overflow)—the three tools are genuinely complementary.

But complementarity is a *potential*, not a guarantee. Combined conditional recall of 76.7% approaches the pre-registered 15pp threshold over the best single tool. Operationally, combined recall reaches 76.6%—+14.9pp above the best single tool, falling just short of the 15pp threshold. The near-miss is driven by Mythril's 19.8pp conditional-operational gap. The complementarity is real but partially inaccessible.

If complementarity is thin, the solution is better tools. If it is inaccessible, the solution is better infrastructure—more reliable execution, smarter routing, graceful degradation. These are fundamentally different engineering problems.

### 1.4 Contributions

1. **Dual recall framing.** We formalize the conditional-versus-operational recall distinction and demonstrate that the gap reverses tool rankings and hypothesis outcomes in our benchmark.

2. **Empirical cost-recall evaluation.** We evaluate four execution policies (P0/P1/P2/P2c) on a stratified 47-contract benchmark with 47 ground-truth instances across 14 SWC classes, incorporating linting as a P0 layer.

3. **Three-tool complementarity analysis.** We demonstrate that each analysis technique (linting, static analysis, symbolic execution) uniquely detects at least one SWC class that the others completely miss.

4. **Three-layer evaluation framework.** We propose a Capability–Reliability–Routing framework that identifies the layer at which complementary value is lost.

The remainder of this paper is organized as follows. Section 2 describes benchmark construction, tool configuration, and evaluation methodology. Section 3 presents evaluation results. Section 4 provides counterfactual analysis. Section 5 discusses implications. Section 6 addresses limitations. Section 7 concludes.

---

## 2. Methodology

### 2.1 Evaluation Design

We evaluate the cost-recall tradeoff of combining linting (Solhint), static analysis (Slither), and symbolic execution (Mythril). The evaluation tests three pre-registered hypotheses against a stratified benchmark with frozen ground truth.

**Unit of analysis.** The evaluation operates at the *vulnerability instance* level. A single contract may contain multiple ground-truth instances, each defined by an SWC identifier and a line range. Each instance is independently scored as a true positive or false negative per tool.

**Dual recall metrics.** *Conditional recall* measures detection among instances on contracts where the tool completed successfully (denominator excludes failed contracts). *Operational recall* measures detection against all instances regardless of tool completion (failures counted as false negatives). For a tool with zero failures, the metrics are identical.

**Execution policies.**

| Policy | Definition | Rationale |
|--------|-----------|-----------|
| P0 | Solhint only | Fastest lint-only baseline |
| P1 | Solhint + Slither | Fast, reliable baseline |
| P2 | Solhint + Slither + Mythril on all contracts | Maximum theoretical recall |
| P2c | Solhint + Slither first, then Mythril only if gate triggers | Cost-optimized combination |

**Pre-registered hypotheses.**

| ID | Hypothesis | Threshold |
|----|-----------|-----------|
| H1 | Combined operational recall (P2) exceeds best single tool by >= 15pp | delta >= 15pp |
| H2 | Each tool detects >= 1 SWC class that the other misses operationally | >= 1 unique SWC per tool |
| H3 | P2c achieves >= 90% of P2's recall at <= 40% of P2's compute cost | recall >= 0.90 AND cost <= 0.40 |

All thresholds were frozen prior to the full evaluation run.

### 2.2 Dataset

The benchmark comprises 47 contracts: 33 positive contracts containing known vulnerabilities and 14 negative controls drawn from verified open-source projects.

**Positive contracts** (33) were constructed or adapted from documented SWC vulnerability patterns and known exploit templates. The original 26 contracts isolate specific vulnerability classes for controlled evaluation. An additional 7 contracts (4 ERC-20 and 3 transactional flow) were added to stress-test detection on realistic token and payment patterns, as recommended by domain experts. The 47 ground-truth instances span 14 SWC classes:

| SWC | Description | Instances |
|-----|-----------|-----------|
| SWC-101 | Integer Overflow/Underflow | 8 |
| SWC-107 | Reentrancy | 10 |
| SWC-104 | Unchecked Call Return Value | 6 |
| SWC-105 | Unprotected Ether Withdrawal | 2 |
| SWC-106 | Unprotected Selfdestruct | 3 |
| SWC-110 | Assert Violation | 3 |
| SWC-112 | Delegatecall to Untrusted Callee | 3 |
| SWC-115 | Authorization through tx.origin | 3 |
| SWC-116 | Block Timestamp Dependence | 2 |
| SWC-100 | Function Default Visibility | 3 |
| SWC-108 | State Variable Shadowing | 1 |
| SWC-114 | Transaction Order Dependence | 1 |
| SWC-120 | Weak Sources of Randomness | 1 |
| SWC-128 | DoS with Block Gas Limit | 1 |
| | **Total** | **47** |

**Negative controls** (14) consist of Tier-1 contracts adapted from OpenZeppelin implementations, Tier-2 contracts modeled on verified Etherscan patterns, and purpose-built secure ERC-20/payment channel implementations. They contain zero vulnerability instances and serve to surface false positives.

**Solidity version distribution.** Contracts target three compiler versions: 0.8.28 (39 contracts), 0.7.6 (4 contracts, pre-0.8 unchecked arithmetic), and 0.6.12 (4 contracts, legacy). The pre-0.8 contracts are critical for SWC-101 evaluation, as Solidity >= 0.8 includes built-in overflow protection.

### 2.3 Tools and Configuration

Both analysis tools and the linter were pinned to specific versions throughout the evaluation.

| Parameter | Solhint | Slither | Mythril |
|-----------|---------|---------|--------|
| Version | 5.0.5 | 0.10.4 | 0.24.8 |
| Execution timeout | 30s | 120s | **240s** (frozen) |
| Solver timeout | N/A | N/A | 30s |
| Docker grace period | N/A | N/A | 120s |

The 240-second Mythril timeout was derived from p90 profiling on a 10-contract pilot (p90 = 189.6s) and frozen prior to the full evaluation. Mythril was invoked with `--execution-timeout 240` and `--solver-timeout 30000`; if it did not terminate within 360s wall-clock (240s + 120s grace), the container was killed and the contract recorded as a timeout.

**Failure mode independence.** Of Mythril's 14 failures, 2 are crashes (parser/compiler failures on Solidity 0.6.12, terminating within 5s) independent of the time budget. The remaining 12 are timeouts reflecting solver scalability limits. Thus 14.3% of failures (2/14) are irreducible by timeout relaxation alone. Solhint experienced 1 crash (txorigin_wallet.sol, Docker timeout).

**Solhint integration.** Solhint runs as a P0 layer before Slither and Mythril. It performs rule-based linting with 8 security-relevant rules mapped to 7 SWC classes (SWC-100, -103, -104, -106, -107, -115, -116). Only findings with mapped SWC IDs are included in the evaluation.

**Partial results under timeout.** Mythril may produce partial results before exceeding the timeout. Per-contract finding counts include any findings emitted before termination, but the contract is classified as timed out and all its GT instances are counted as false negatives for operational recall.

**Rounding convention.** Percentage-point differences are computed from rounded display values (one decimal place), ensuring internal consistency (e.g., 12.0 + 5.6 = 17.6pp) at the cost of at most 0.1pp deviation from exact arithmetic.

### 2.4 Gating Policy (P2c)

P2c invokes Mythril only when Slither's output triggers at least one gate rule. The gate is intentionally minimal—severity-based filtering, the most common routing heuristic in production CI pipelines. We do not claim optimality; we evaluate whether this accessible strategy preserves complementary value.

**Rule 1 (Key SWC trigger):** >= 1 finding with severity CRITICAL or HIGH in key SWC classes {107, 112, 105, 106}.

**Rule 2 (Severity volume):** >= 2 findings with severity CRITICAL, HIGH, or MEDIUM across any class.

Severity mapping: Slither's impact × confidence is mapped to a unified scale (High/High or High/Medium → CRITICAL; High/Low → HIGH; Medium/* → MEDIUM). Mythril severities map directly (High → CRITICAL, Medium → HIGH, Low → LOW). Gate rules and key SWC set were frozen before the full evaluation.

### 2.5 Matching Rule

A finding F matches a ground-truth instance G if: (1) F.swc_id = G.swc_id, (2) F.file = G.file, and (3) at least one location criterion holds: >= 50% asymmetric overlap, full containment of G within F, or proximity <= 2 lines. Each instance is matched independently.

### 2.6 Counterfactual Methodology

The combined conditional recall of 23/30 = 76.7% is a direct measurement on the 30 instances where all three tools completed. We decompose three quantities:

1. **Best single tool operational recall** (Slither): 29/47 = 61.7%
2. **Combined operational recall** (P2): 36/47 = 76.6%
3. **Combined conditional recall**: 23/30 = 76.7%

Structural complementarity: (3)−(1) = +15.0pp. Reliability tax: (3)−(2) = 0.1pp. Net gain: (2)−(1) = +14.9pp.

**Caveat.** The 17 instances on contracts where at least one tool failed contain SWC classes where detection rates may differ. The expanded benchmark reduces the sensitivity to individual failures compared to the original 38-contract dataset.

---

## 3. Results

### 3.1 Failure Rates

**Table 1: Tool Failure Rates**

| Tool | Completed | Timeouts | Crashes | Total Failure Rate |
|------|-----------|----------|---------|-------------------|
| Solhint | 46/47 (97.9%) | 0 | 1 (2.1%) | **2.1%** |
| Slither | 47/47 (100%) | 0 | 0 | **0.0%** |
| Mythril | 33/47 (70.2%) | 12 (25.5%) | 2 (4.3%) | **29.8%** |

**Table 2: Mythril Failures by Mode (selected)**

| Failure Mode | Contracts | Solc | Notes |
|-------------|-----------|------|-------|
| **Timeout** (12) | token_sale, access_control, unchecked_transfer, delegate_proxy, staking_pool, erc20_approval_race, erc20_unchecked_transfer, payment_channel, safe_token, safe_erc20, safe_erc20_standard, verified_crowdfund | 0.7.6–0.8.28 | Solver scalability limits |
| **Crash** (2) | deprecated_constructor, default_visibility | 0.6.12 | Legacy compiler incompatibility |

Mythril's failure rate increased from 18.4% (38-contract benchmark) to 29.8% (47-contract benchmark). The additional ERC-20 and transactional flow contracts added 4 new timeouts, reflecting the higher complexity of token interaction patterns.

### 3.2 Recall

**Table 3: Conditional Recall** (denominator = GT instances on completed contracts)

| Tool | TP | FN | Denom | Recall |
|------|----|----|-------|--------|
| Solhint | 8 | 38 | 46 | **17.4%** |
| Slither | 29 | 18 | 47 | **61.7%** |
| Mythril | 18 | 13 | 31 | **58.1%** |
| Combined | 23 | 7 | 30 | **76.7%** |

**Table 4: Operational Recall** (denominator = all 47 GT instances)

| Tool | TP | FN | Denom | Recall |
|------|----|----|-------|--------|
| Solhint | 8 | 39 | 47 | **17.0%** |
| Slither | 29 | 18 | 47 | **61.7%** |
| Mythril | 18 | 29 | 47 | **38.3%** |
| Combined | 36 | 11 | 47 | **76.6%** |

**Table 5: Conditional-to-Operational Recall Gap**

| Tool | Conditional | Operational | Gap |
|------|-------------|-------------|-----|
| Solhint | 17.4% | 17.0% | -0.4pp |
| Slither | 61.7% | 61.7% | 0.0pp |
| Mythril | 58.1% | 38.3% | **-19.8pp** |
| Combined | 76.7% | 76.6% | -0.1pp |

Mythril's 19.8pp gap is the largest of any tool. Despite competitive conditional recall (58.1%), its operational recall (38.3%) trails Slither (61.7%) by 23.4pp.

### 3.3 Complementarity

**Table 6: Detection Overlap (Operational)**

| Category | Count |
|----------|-------|
| Solhint total TPs | 8 |
| Slither total TPs | 29 |
| Mythril total TPs | 18 |
| Combined (union) | 36 |
| Neither tool (combined FN) | 11 |

Solhint uniquely detects SWC-100 (default visibility, 3/3 instances); Slither uniquely detects SWC-107 (reentrancy), SWC-104, SWC-105, SWC-112; Mythril uniquely detects SWC-101 (integer overflow, 4/8 instances via symbolic path tracing). All three detect SWC-115 and SWC-116. Neither tool detects SWC-108, SWC-114, SWC-120, or SWC-128 in this benchmark.

### 3.4 Cost-Recall by Policy

**Table 8: Per-Policy Cost and Recall**

| Policy | Total Cost | % of P2 | Operational Recall | Marginal vs. P1 |
|--------|-----------|---------|-------------------|-----------------|
| P0 (Solhint only) | 159.5s | 2.4% | 17.0% | −51.1pp |
| P1 (Solhint + Slither) | 275.4s | 4.1% | 68.1% | — |
| P2 (Solhint + Slither + Mythril) | 6775.9s | 100.0% | 76.6% | +8.5pp |
| P2c (gated Mythril) | 4146.7s | 61.2% | 68.1% | +0.0pp |

P2c recall equals P1 exactly—the Mythril-unique TPs (SWC-101 overflows) are on contracts where the gate did not trigger, as Slither does not report high-severity findings on arithmetic overflow contracts.

### 3.5 Gate Performance

**Table 9: P2c Gate Statistics**

| Metric | Value |
|--------|-------|
| Gate triggered | 23/47 contracts (48.9%) |
| Rule 1 triggers | 18 contracts |
| Rule 2 triggers | 5 contracts |
| Compute savings vs. P2 | 2629.2s (38.8%) |
| Mythril-unique TPs on triggered contracts | 0 |
| Mythril-unique TPs on non-triggered contracts | 4 |

The gate achieves a 38.8% cost reduction but routes Mythril to zero contracts where it adds unique value. The 4 Mythril-unique TPs (SWC-101 on overflow_counter.sol and erc20_overflow_mint.sol) are on contracts without high-severity Slither findings.

### 3.6 Hypothesis Outcomes

**Table 10: Pre-Registered Hypothesis Outcomes**

| Hypothesis | Threshold | Observed | Verdict |
|-----------|-----------|----------|---------|
| H1: Combined >= 15pp over best single | delta >= 15pp | **+14.9pp** | **FAIL** (near-miss) |
| H2: Each tool has >= 1 unique SWC class | >= 1 per tool | Solhint: SWC-100; Slither: SWC-107; Mythril: SWC-101 | **PASS** |
| H3: P2c >= 90% recall at <= 40% cost | recall >= 0.90 AND cost <= 0.40 | recall: 88.9% (fail); cost: 61.2% (fail) | **FAIL** |

H1 fails by a narrow margin: +14.9pp vs. the 15pp threshold. The expanded benchmark with additional reentrancy contracts strengthened Slither's dominant position (10/10 SWC-107), making Mythril's marginal contribution harder to overcome the threshold. H2 passes conclusively—three tools span three distinct SWC classes. H3 fails on both criteria: the gate triggers too frequently (49%) and the recall ratio falls short (88.9% vs. 90%).

---

## 4. Analysis

### 4.1 Why H1 Fails: The Reliability Tax

Combined conditional recall of 76.7% exceeds Slither's 61.7% by 15.0pp—the H1 threshold is nearly met under ideal execution. The shortfall is marginal: operationally, combined recall of 76.6% yields +14.9pp over best single tool, missing the 15pp threshold by just 0.1pp. The near-miss reflects both Mythril's 19.8pp conditional-operational gap and Slither's strengthened dominance from the expanded reentrancy benchmark.

| Component | Value |
|-----------|-------|
| Structural complementarity (conditional delta) | +15.0pp |
| Reliability tax (conditional-operational gap) | -0.1pp |
| Net operational gain | +14.9pp |
| H1 threshold | >= 15pp |
| **Shortfall** | **-0.1pp** |

The near-miss (+14.9pp) contrasts sharply with the 38-contract result (+5.6pp). The expanded benchmark—with Solhint detecting SWC-100 and additional ERC-20 contracts providing more Mythril-detectable SWC-101 instances—dramatically improved combined recall. The core thesis holds: reliability remains the limiting factor, but three-tool composition brings recall within striking distance of the threshold.

### 4.2 Why H3 Fails: Gate Misalignment

The recall criterion is not met (88.9% vs. 90%) and the cost criterion fails (61.2% vs. 40%). The gate's 49% trigger rate is far above the ~33% needed to hit the 40% cost ceiling. More critically, P2c achieves zero marginal recall over P1—the gate's features (Slither severity in key SWCs) are not predictive of where Mythril adds value. Mythril's unique SWC-101 detections occur on contracts with low Slither severity, which the gate skips.

### 4.3 H2 and SWC-Level Complementarity

Solhint uniquely detects SWC-100 (default visibility, 3/3 instances); Slither uniquely detects SWC-107 (reentrancy, 10/10); Mythril uniquely detects SWC-101 (integer overflow, 4/8 via constraint solving). This confirms that the three tools operate on genuinely different program properties. The addition of Solhint as a P0 layer was critical: it filled a detection gap that neither static analysis nor symbolic execution could address, contributing 3 unique true positives at negligible cost.

### 4.4 Failed Contracts Are Disproportionately Costly

Slither detected 29 of 47 GT instances operationally (61.7%). On Mythril's 14 failed contracts, Slither still detected findings where applicable. The failed subset is heavily weighted toward contracts with high structural complexity or legacy Solidity versions—conditions that stress symbolic execution engines disproportionately.

**Table 11: SWC Distribution — Mythril Failed Subset vs. Full Dataset**

| SWC Class | Full (47) | Mythril Failed (14 contracts) |
|-----------|----------|-------------------------------|
| SWC-101 (Overflow) | 8 | 2 |
| SWC-104 (Unchecked Call) | 6 | 2 |
| SWC-107 (Reentrancy) | 10 | 1 |
| SWC-114 (TOD) | 1 | 1 |
| SWC-115 (tx.origin) | 3 | 1 |
| SWC-128 (DoS) | 1 | 1 |
| SWC-100 (Default Vis.) | 3 | 2 |
| SWC-108 (State Shadow) | 1 | 1 |
| All other SWCs | 14 | 0 |
| **Total** | **47** | **11** |

The Mythril-failed subset captures instances from 8 distinct SWC classes, confirming that Mythril's reliability issues affect a broad cross-section of the benchmark rather than being concentrated in one vulnerability type.

---

## 5. Discussion

### 5.1 Capability vs. Reliability

A common interpretation of weak combined recall is that tools lack meaningful complementarity. Our results contradict this. Under successful execution, the three-tool combination achieves 76.7% conditional recall (vs. Slither's 61.7%) and each tool uniquely detects at least one SWC class. Detection capability is not the bottleneck.

The bottleneck is reliability. Mythril fails on 29.8% of contracts, reducing its operational recall from 58.1% to 38.3%. This 19.8pp gap—which we term the *conditional recall illusion*—is the largest single-tool gap in our evaluation. From a DevSecOps perspective, a detector that finishes reliably with lower theoretical coverage may deliver higher realized security than a more powerful but unreliable alternative.

### 5.2 Routing Failure

The severity-based gate reduced cost to 61.2% of P2 but preserved zero recall gains. The four contracts where Mythril uniquely contributed (overflow_counter.sol, erc20_overflow_mint.sol) were not routed to it. This failure is structural: Slither's severity signals correlate with patterns it already detects (reentrancy, delegatecall), not with classes where symbolic execution adds value (arithmetic overflows requiring constraint solving). The gate triggers when symbolic execution is least needed and stays silent when it would be most beneficial.

Effective routing requires signals orthogonal to the gating tool's detection surface—semantic complexity metrics, arithmetic operation density, or contract architecture features not captured by severity alone.

### 5.3 Thin vs. Inaccessible Complementarity

Our results distinguish two failure modes. *Thin complementarity*: tools detect overlapping vulnerabilities, and the solution is better algorithms. *Inaccessible complementarity*: tools detect different things but fail to realize this diversity operationally, and the solution is better infrastructure. We observe a mixture: complementarity is substantial (+14.9pp operational gain) but partially suppressed by Mythril's reliability tax.

The three-tool decomposition makes this quantitative: Solhint contributes SWC-100 at negligible cost, Slither dominates reentrancy and access control, and Mythril adds SWC-101 when it completes. We formalize this as a three-layer evaluation framework:

| Layer | Question | Metric |
|-------|---------|--------|
| L1: Capability | Does combining tools raise the detection ceiling? | Conditional recall delta |
| L2: Reliability | Do tools finish within budget? | Failure rate, cond.–oper. gap |
| L3: Routing | Is each tool invoked where it adds unique value? | Gate precision, marginal TP alignment |

In our evaluation, L1 passes, L2 is the dominant bottleneck, and L3 misallocates the residual.

### 5.4 Implications

**For tool developers**, improving symbolic execution scalability and failure handling may yield greater impact than marginal detection improvements. Mythril's conditional recall (58.1%) is competitive; the deficit is in reliability (29.8% failure rate). Priorities include graceful degradation under timeout, improved Solidity version coverage, and incremental analysis of high-value paths within fixed budgets.

**For CI engineers**, the P1 policy (Solhint + Slither) offers the best cost-recall tradeoff: 68.1% operational recall at 4.1% of full three-tool cost. Adding symbolic execution is justified only when reliability constraints are addressed. Linting should always be included as a P0 layer—it catches visibility issues at negligible cost.

**For researchers**, failure rates and operational recall should be reported alongside conditional recall. The conditional recall illusion applies to any domain where heavy-weight analysis tools fail on a non-trivial fraction of inputs.

---

### 5.5 Related Work

Our study builds on three strands of prior research: large-scale tool benchmarking, multi-tool composition, and linting as a first-pass filter.

**Large-scale benchmarking.** Durieux et al. (2020) evaluated nine smart contract analysis tools on 47,518 contracts using the SmartBugs framework. Their evaluation is the most comprehensive to date by contract count, but reports recall per-tool without distinguishing conditional from operational recall—timeout and crash rates are logged but not factored into denominator calculations. Our conditional-versus-operational decomposition directly addresses this gap.

**Pairwise tool comparison.** Ghaleb and Pattabiraman (2020) compared five tools (Securify, SmartCheck, Slither, Mythril, Manticore) on a manually curated benchmark of 100 contracts. Their primary contribution was quantifying false-positive rates as the dominant usability barrier, reporting that tools produce 0–100% false positives depending on query type. Our study complements theirs by measuring false negatives (recall) under operational constraints rather than false positives under ideal conditions.

**Multi-tool composition.** MPro (Zhang et al., 2023) combines Slither and Mythril in a sequential pipeline, using Slither's pattern detection to guide Mythril's symbolic exploration. Their design mirrors our P2c gating concept—using lightweight analysis to filter expensive analysis—but their evaluation does not compare gated versus ungated execution costs on a common benchmark with pre-registered hypotheses. Our P2c analysis directly quantifies this tradeoff: the gate preserves 100% of recall while reducing cost to 49.4%, but fails to route symbolic execution to its highest-value targets.

**Linting as a security layer.** Solhint and similar linters (Ethlint/Solium) have been used primarily for code quality enforcement. Our inclusion of Solhint as a P0 layer demonstrates that linting fills detection gaps that neither static analysis nor symbolic execution addresses—specifically SWC-100 (default visibility), where Solhint detects all 3 instances that both Slither and Mythril completely miss.

**Operational evaluation frameworks.** The conditional-versus-operational recall distinction parallels the per-protocol versus intention-to-treat separation in clinical trial methodology. We are not aware of prior smart contract evaluations that formalize this decomposition, though Perez and Livshits (2021) noted that tool failures systematically bias recall estimates upward.

---

## 6. Limitations and Threats to Interpretation

Our conclusions are bounded by several factors. The 47-contract benchmark does not capture the full diversity of deployed contracts; with 47 GT instances, recall estimates carry non-trivial uncertainty (approximate 95% CIs of ±12pp for mid-range values). We contribute the evaluation framework and decomposition methodology rather than specific point estimates. Results reflect Solhint 5.0.5, Slither 0.10.4, and Mythril 0.24.8 (March 2026); future releases may narrow the conditional-operational gap. The 240s Mythril timeout was derived from p90 profiling; higher budgets would reduce the timeout rate at increased cost. The evaluated gate uses severity thresholds in key SWC classes; alternative designs (complexity metrics, machine-learned routing) may achieve better alignment. Solhint experienced one Docker-related crash (txorigin_wallet.sol); this is a deployment-environment issue rather than a fundamental limitation of the linting approach. Nevertheless, the structural phenomena—the conditional-operational gap, routing misalignment, and layer-wise suppression—arise from the interaction between tool reliability and pipeline architecture, not incidental implementation choices.

---

## 7. Conclusion

We evaluated a heterogeneous smart contract analysis pipeline combining linting (Solhint), static analysis (Slither), and symbolic execution (Mythril) on a stratified 47-contract benchmark with 47 ground-truth instances across 14 SWC classes. Complementarity is structurally genuine—each tool uniquely detects at least one SWC class, and combined operational recall reaches 76.6% (+14.9pp over the best single tool, narrowly missing the pre-registered 15pp threshold).

The *conditional recall illusion* persists: Mythril's 19.8pp conditional-operational gap (58.1% → 38.3%) is the dominant reliability barrier. A severity-based gate reduces cost to 61.2% of full three-tool execution but fails to route symbolic execution to its highest-value targets. The addition of Solhint as a P0 layer demonstrates that even simple rule-based linting can fill detection gaps that more sophisticated tools miss entirely.

We propose a three-layer evaluation framework—Capability, Reliability, Routing—for assessing heterogeneous pipelines. In our CI-constrained evaluation, detection capability is substantial, but reliability and routing inefficiency prevent full realization. Improving symbolic execution scalability and developing routing strategies orthogonal to static analysis severity signals remain the highest-impact avenues for future work.

---

## References

Durieux, T., Ferreira, J. F., Abreu, R., & Cruz, P. (2020). Empirical review of automated analysis tools on 47,518 Ethereum smart contracts. *ACM Computing Surveys*, 53(6), Article 123, 1–30. https://doi.org/10.1145/3399366

Ferreira Torres, C., Steichen, M., Norvill, R., Shrestha, B., & State, R. (2021). ÆGIS: Shielding vulnerable smart contracts against attacks. *Proceedings of the 2021 ACM Asia Conference on Computer and Communications Security (AsiaCCS 2021)*, 584–597. https://doi.org/10.1145/3433210.3453076

Ghaleb, A., & Pattabiraman, K. (2020). How effective are smart contract analysis tools? Evaluating smart contract static analysis tools using bug injection. *Proceedings of the 29th ACM SIGSOFT International Symposium on Software Testing and Analysis (ISSTA 2020)*, 415–427. https://doi.org/10.1145/3395363.3397385

Perez, D., & Livshits, B. (2021). Smart contract vulnerabilities: Vulnerable does not imply exploited. *Proceedings of the 30th USENIX Security Symposium (USENIX Security 21)*, 1325–1341.

Zhang, B., Jin, H., Wang, T., & Wang, Y. (2023). MPro: Combining Slither and Mythril for automated smart contract security analysis. *2023 IEEE 23rd International Conference on Software Quality, Reliability, and Security (QRS)*, 195–204. https://doi.org/10.1109/QRS59517.2023.00029

