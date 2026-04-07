# GuardChain — Evaluation Specification (v4 — FINAL)

> **Status**: FROZEN after benchmark contracts are locked. No changes post-lock.

---

## Research Question

*To what extent does combining heterogeneous smart contract analysis techniques — static analysis, symbolic execution, and property-based fuzzing — improve vulnerability detection coverage over individual tools, and what are the precision and computational cost tradeoffs of combined analysis in CI/CD-integrated security pipelines?*

## Hypotheses

| ID | Hypothesis | Threshold |
|---|---|---|
| **H1** | Combined recall ≥15% higher than best single tool | If <15%: valid negative |
| **H2** | Each tool detects ≥1 SWC class where it outperforms the others | If false: report redundancy |
| **H3** | P2c achieves ≥90% of full recall at ≤40% compute time | If false: gating not viable |

**Pre-registered. No post-hoc adjustment.**

### H3 Tiered Execution — Four Policies

| Policy | Logic | Type |
|---|---|---|
| **P1** | Slither only | Fixed |
| **P2** | Slither + Mythril always | Fixed |
| **P2c** | Slither always + Mythril gated | Conditional |
| **P3** | All three tools | Fixed |

#### P2c: Slither-Gated Mythril

Run Slither on contract C. Let S = Slither findings **after taxonomy mapping and unified severity mapping**.

Run Mythril on C iff either:
1. ∃ f ∈ S : f.swc_id ∈ {SWC-107, SWC-112, SWC-105, SWC-106} AND f.unified_severity ∈ {HIGH, CRITICAL}
2. |{ f ∈ S : f.unified_severity ∈ {MEDIUM, HIGH, CRITICAL} }| ≥ 2

Otherwise: skip Mythril for C.

> [!NOTE]
> Mythril cannot selectively analyze missed cases — gating is contract-level (run or skip entirely).

---

## Unit of Analysis

**Finding-level**: `Finding = (SWC_ID, file_path, line_range)`

### Matching Rule

Match tool finding F to ground-truth instance G iff:
1. Same `SWC_ID` (after taxonomy mapping) AND same `file_path`
2. AND any of:
   - `overlap(F, G) / length(G) ≥ 0.50` — asymmetric overlap
   - `G ⊆ F` — ground-truth span fully contained in tool span
   - `min_distance_between_spans(F, G) ≤ 2` lines — for minor line-number disagreements

---

## Unified Severity Mapping

> Unified severities used for gating, CI gate, and reporting. Raw tool severities preserved in artifacts.

### Slither (severity × confidence → unified)

| Native Severity | Confidence | → Unified |
|---|---|---|
| High | High or Medium | **CRITICAL** |
| High | Low | **HIGH** |
| Medium | Any | **MEDIUM** |
| Low / Informational | Any | **LOW** |

### Mythril (severity → unified)

| Native | → Unified |
|---|---|
| High | **CRITICAL** |
| Medium | **HIGH** |
| Low | **LOW** |

### Echidna (property category → unified, pre-registered)

| Property Category | → Unified |
|---|---|
| Fund-loss invariant (balance, withdrawal) | **CRITICAL** |
| Access-control invariant | **HIGH** |
| Other invariant | **MEDIUM** |

> [!IMPORTANT]
> Echidna property categories are **pre-registered** before writing properties. No post-hoc reclassification.

---

## Taxonomy Mapping

| Slither Detector | Mythril SWC | Echidna | → Unified SWC |
|---|---|---|---|
| `reentrancy-eth` | SWC-107 | Property violation | SWC-107 |
| `reentrancy-no-eth` | SWC-107 | — | SWC-107 |
| `suicidal` | SWC-106 | — | SWC-106 |
| `uninitialized-state` | SWC-109 | — | SWC-109 |
| `arbitrary-send-eth` | SWC-105 | — | SWC-105 |
| `controlled-delegatecall` | SWC-112 | — | SWC-112 |
| *(full mapping in appendix)* | | | |

**Unmappable findings**: reported separately, excluded from cross-tool metrics.

---

## Dataset

### Counting

- `N_contracts`: distinct contract files (~38)
- `N_instances`: total ground-truth vulnerability instances (≥28)
- `N_instances_per_class`: per SWC class

**Recall = TP_instances / (TP_instances + FN_instances)** — over instances, not contracts.

### Positive Set

| SWC Class | Description | Min Contracts | Source |
|---|---|---|---|
| SWC-107 | Reentrancy | 4 | SWC Registry + not-so-smart-contracts |
| SWC-101 | Integer Overflow | 4 | SWC Registry |
| SWC-115 | tx.origin Auth | 3 | SWC Registry |
| SWC-104 | Unchecked Return | 3 | SWC Registry + not-so-smart-contracts |
| SWC-106 | Unprotected Selfdestruct | 3 | SWC Registry |
| SWC-112 | Delegatecall Injection | 3 | not-so-smart-contracts |
| SWC-100 | Default Visibility | 2 | SWC Registry |
| SWC-116 | Timestamp Dependence | 2 | SWC Registry |
| SWC-105 | Ether Withdrawal | 2 | not-so-smart-contracts |
| SWC-110 | Assert Violation | 2 | SWC Registry |

### Negative Set

| Tier | Count | Source | Label |
|---|---|---|---|
| 1 | 5 | OpenZeppelin v5.x | Strong negative |
| 2 | 5 | Etherscan verified | Weak negative |

> [!WARNING]
> Tier 2 = "no known public exploit evidence." FP rates against Tier 2 reported separately.

### Reporting: raw counts mandatory (`"2/3 (66.7%)"`)

---

## TP / FP / FN Rules

> FN tracked **per-tool** and **combined**, per ground-truth instance.

```
For each contract C:
  For each ground-truth instance G:
    For each tool T:
      If any F by T matches G → TP(T, G.swc_id)
      Else → FN(T, G.swc_id)
    If no tool matched G → FN_combined(G.swc_id)

  For each tool T:
    For each finding F by T:
      If F matches no ground-truth instance → FP(T, F.swc_id)
```

**Per-tool recall(T)** = TP(T) / (TP(T) + FN(T))
**Combined recall** = (N_instances − FN_combined) / N_instances

---

## Tool Crash Policy — Dual Recall

| Metric | Crash Handling | Purpose |
|---|---|---|
| **Conditional recall** | Exclude crashed contracts | Detection quality on analyzable contracts |
| **Operational recall** | Crashes → all GT instances count as FN | Real-world CI reliability |

Both reported. Crash rate per tool as separate metric.

> *"Operational precision is not computed. Crashes produce zero findings, which would artificially inflate precision. Instead, crash rate is reported as a standalone reliability metric."*

---

## Severity Model — Calibration/Validation Split

```
CompositeScore = Σ (tool_weight[tool][swc] × confidence × class_weight[swc])
```

| Subset | N | Purpose |
|---|---|---|
| Calibration | 10 | Derive tool_weight |
| Validation | 5 (disjoint) | Spearman ρ |

Assigned before tools run, stratified by SWC class.

Interpretation: ρ on 5 points is noisy. Report ρ + scatterplot + qualitative divergences. Do not overclaim.

---

## Freeze Checklist

> [!CAUTION]
> Everything below MUST be frozen before the first benchmark run. Any mid-experiment change invalidates "pre-registered" claims.

### Dataset & Ground Truth
- [ ] `manifest.json` — contracts + sources + commit hashes/addresses
- [ ] Ground-truth annotations format + rules
- [ ] Calibration/validation split assignment (contract IDs)

### Toolchain Environment
- [ ] Slither version + Docker image digest
- [ ] Mythril version + timeout + max depth + solver settings + Docker digest
- [ ] Echidna version + seed + time budget + number of runs + Docker digest
- [ ] Python version + `requirements.lock`
- [ ] `solc` version per contract

### Evaluation Logic
- [ ] Taxonomy mapping table (detector → SWC)
- [ ] Unified severity mapping table (as defined above)
- [ ] Matching rule parameters (overlap=0.50, containment, gap=2)
- [ ] Dedup rule (instance key = SWC + file + span)
- [ ] Crash policy (conditional + operational recall)
- [ ] P2c gate conditions (formal definition above)
- [ ] Echidna property categories + severity assignments

### Reporting Format
- [ ] Raw counts + percentages
- [ ] Conditional + operational recall
- [ ] Crash rate per tool

---

## Limitations

1. Dataset (~38 contracts, N instances) limits generalizability. No significance tests.
2. Tier 2 negatives = weak (no known exploit ≠ clean).
3. Ground-truth: SWC labels + manual verification; human error possible.
4. Tool versions frozen; future versions may differ.
5. Echidna bounded by property quality.
6. Severity model may overfit 10-contract calibration set.
7. Framing: *"Within the constraints of our curated benchmark..."*
8. Classes with ≤3 samples: percentages unstable; raw counts shown.

---

## Novelty Claim (Honest)

> [!CAUTION]
> Prior comparative tool evaluations exist. We do not claim first comparison.

**We claim**:
1. SWC-stratified benchmark with per-instance matching, asymmetric overlap + containment rules, calibrated weighting with separate validation
2. Empirical complementarity matrix (P/R/F1 per tool per class)
3. Conditional tiered CI policy (P2c) with cost-recall frontier
4. Dual recall (conditional + operational) — honest DevSecOps reliability framing
5. Reproducible pipeline with all experimental artifacts
