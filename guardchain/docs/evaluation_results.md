# GuardChain — Organized Evaluation Results

> **Status**: FINAL — 47-contract benchmark, 3-tool pipeline (Solhint + Slither + Mythril).
> **Run completed**: 2026-03-19T14:22:42

---

## 1. Dataset Summary

### 1.1 Contract Inventory (47 contracts: 33 positive + 14 negative)

#### Positive Controls — Original (26 contracts)

| # | Contract | SWC | Solc | Description |
|---|----------|-----|------|-------------|
| 1 | `reentrancy.sol` | 107 | 0.8.28 | Classic reentrancy: external call before state update in withdraw |
| 2 | `simple_dao.sol` | 107, 104 | 0.6.12 | DAO with reentrancy + unchecked send return |
| 3 | `multisig_wallet.sol` | 105, 107 | 0.8.28 | Multisig with missing confirmation check + external call ordering |
| 4 | `reentrancy_dao.sol` | 107 | 0.8.28 | DAO variant: call before balance update |
| 5 | `cross_reentrancy.sol` | 107 | 0.6.12 | Cross-function reentrancy via shared state |
| 6 | `overflow.sol` | 101 (×2) | 0.7.6 | Deposit + transfer overflow without SafeMath |
| 7 | `token_sale.sol` | 101, 104 | 0.7.6 | Crowdsale with multiplication overflow + unchecked withdraw |
| 8 | `overflow_counter.sol` | 101 (×2) | 0.7.6 | Counter + contributions overflow |
| 9 | `overflow_multiply.sol` | 101 | 0.7.6 | Multiplication overflow in price calculator |
| 10 | `access_control.sol` | 115, 105 | 0.8.28 | tx.origin auth + unprotected ETH drain |
| 11 | `txorigin_wallet.sol` | 115 | 0.8.28 | tx.origin phishing in wallet transfer |
| 12 | `txorigin_multisig.sol` | 115 | 0.8.28 | tx.origin in multisig signer addition |
| 13 | `unchecked_transfer.sol` | 104 | 0.8.28 | Unchecked low-level call return in withdraw |
| 14 | `deprecated_constructor.sol` | 100, 108 | 0.6.12 | Default visibility + state variable shadowing |
| 15 | `default_visibility.sol` | 100 (×2) | 0.6.12 | Functions without explicit visibility specifier |
| 16 | `selfdestruct.sol` | 106 | 0.8.28 | Unprotected selfdestruct callable by anyone |
| 17 | `selfdestruct_factory.sol` | 106 | 0.8.28 | Factory with unprotected kill function |
| 18 | `killable_token.sol` | 106 | 0.8.28 | Token with unprotected destroy |
| 19 | `delegate_proxy.sol` | 112 | 0.8.28 | Delegatecall to user-supplied address |
| 20 | `delegate_storage.sol` | 112 | 0.8.28 | Delegatecall to arbitrary address in execute |
| 21 | `proxy_wallet.sol` | 112 | 0.8.28 | Unguarded delegatecall in fallback |
| 22 | `timelock_vault.sol` | 116, 120 | 0.8.28 | Timestamp dependence + weak randomness |
| 23 | `timestamp_lottery.sol` | 116 | 0.8.28 | Lottery using block.timestamp for winner |
| 24 | `assert_violation.sol` | 110 (×2) | 0.8.28 | Assert misuse for input validation + invariant |
| 25 | `assert_guard.sol` | 110 | 0.8.28 | Assert in user-controllable context |
| 26 | `staking_pool.sol` | 128 | 0.8.28 | DoS via unbounded staker loop |

#### Positive Controls — New ERC-20 & Transactional Flow (7 contracts)

| # | Contract | SWC | Solc | Description |
|---|----------|-----|------|-------------|
| 27 | `erc20_approval_race.sol` | 114 | 0.8.28 | Standard ERC-20 approve() race condition — front-running allowance changes |
| 28 | `erc20_reentrancy.sol` | 107 (×2) | 0.8.28 | ERC-20 with transfer/transferFrom callback before balance update |
| 29 | `erc20_overflow_mint.sol` | 101 (×2) | 0.7.6 | ERC-20 mint with unchecked totalSupply + balance overflow |
| 30 | `erc20_unchecked_transfer.sol` | 104 (×2) | 0.8.28 | ERC-20 fee mechanism with unchecked treasury call |
| 31 | `payment_channel.sol` | 107, 104 | 0.8.28 | Payment channel: reentrancy in close + unchecked refund call |
| 32 | `token_swap.sol` | 107 | 0.8.28 | DEX-style swap: ETH sent before reserve state update |
| 33 | `flash_loan.sol` | 107 | 0.8.28 | Flash loan: borrower callback before repayment check |

#### Negative Controls (14 contracts)

| # | Contract | Solc | Description |
|---|----------|------|-------------|
| 34 | `safe_token.sol` | 0.8.28 | Clean minimal token — no known vulnerabilities |
| 35 | `oz_vault.sol` | 0.8.28 | OpenZeppelin-style vault with proper access control |
| 36 | `safe_erc20.sol` | 0.8.28 | Clean ERC-20 implementation with CEI pattern |
| 37 | `safe_ownable.sol` | 0.8.28 | Correct ownership pattern with transfer + renounce |
| 38 | `safe_escrow.sol` | 0.8.28 | Properly implemented escrow with reentrancy guard |
| 39 | `safe_payment_splitter.sol` | 0.8.28 | Payment splitter with proper share accounting |
| 40 | `safe_timelock.sol` | 0.8.28 | Timelock with correct delay enforcement |
| 41 | `verified_auction.sol` | 0.8.28 | Auction with proper bid handling and CEI |
| 42 | `verified_staking.sol` | 0.8.28 | Staking pool with bounded operations |
| 43 | `verified_vesting.sol` | 0.8.28 | Token vesting with safe math and access control |
| 44 | `verified_crowdfund.sol` | 0.8.28 | Crowdfund with proper goal checking and refunds |
| 45 | `verified_multisig.sol` | 0.8.28 | Multisig with correct confirmation counting |
| 46 | `safe_erc20_standard.sol` | 0.8.28 | Standard ERC-20 with increaseAllowance/decreaseAllowance |
| 47 | `safe_payment_channel.sol` | 0.8.28 | Payment channel with nonce replay protection + reentrancy guard |

### 1.2 Instance Distribution by SWC (47 total GT instances)

| SWC | Description | Count | % of Total |
|-----|-------------|-------|------------|
| SWC-107 | Reentrancy | 10 | 21.3% |
| SWC-101 | Integer Overflow | 8 | 17.0% |
| SWC-104 | Unchecked Return | 6 | 12.8% |
| SWC-115 | tx.origin Auth | 3 | 6.4% |
| SWC-100 | Default Visibility | 3 | 6.4% |
| SWC-106 | Unprotected Selfdestruct | 3 | 6.4% |
| SWC-112 | Delegatecall Injection | 3 | 6.4% |
| SWC-110 | Assert Violation | 3 | 6.4% |
| SWC-105 | Unprotected Withdrawal | 2 | 4.3% |
| SWC-116 | Timestamp Dependence | 2 | 4.3% |
| SWC-114 | Transaction Order Dep. | 1 | 2.1% |
| SWC-120 | Weak Randomness | 1 | 2.1% |
| SWC-108 | State Shadowing | 1 | 2.1% |
| SWC-128 | DoS Block Gas Limit | 1 | 2.1% |

---

## 2. Tool Reliability

| Metric | Solhint | Slither | Mythril |
|--------|---------|---------|---------|
| Contracts analyzed | 46/47 (97.9%) | 47/47 (100%) | 33/47 (70.2%) |
| Timeouts | 0 | 0 | 12 (25.5%) |
| Crashes | 1 (2.1%) | 0 | 2 (4.3%) |
| Mean runtime | 2.8s | 2.4s | 138.3s |
| Median runtime | 2.5s | 2.1s | 125.5s |
| P90 runtime | — | — | 217.8s |
| Total wall-clock | 159.5s | 115.9s | 6500.5s |

**Mythril timed-out contracts:** access_control, delegate_proxy, erc20_approval_race, erc20_unchecked_transfer, payment_channel, safe_erc20, safe_erc20_standard, safe_token, staking_pool, token_sale, unchecked_transfer, verified_crowdfund

**Mythril crashed contracts:** deprecated_constructor.sol (0.6.12), default_visibility.sol (0.6.12)

**Solhint crashed contract:** txorigin_wallet.sol

---

## 3. Conditional vs Operational Recall (Table C)

| Tool | Cond TP | Cond N | Cond R | Op TP | Op N | Op R | Delta | TO% | Cr% |
|------|---------|--------|--------|-------|------|------|-------|-----|-----|
| **Solhint** | 8 | 46 | **17.4%** | 8 | 47 | **17.0%** | +0.4pp | 0% | 2% |
| **Slither** | 29 | 47 | **61.7%** | 29 | 47 | **61.7%** | +0.0pp | 0% | 0% |
| **Mythril** | 18 | 31 | **58.1%** | 18 | 47 | **38.3%** | +19.8pp | 26% | 4% |
| **Combined** | 23 | 30 | **76.7%** | 36 | 47 | **76.6%** | +0.1pp | — | — |

> **Key finding**: Mythril's conditional-operational gap is **19.8pp** — the largest of any tool. Its 26% timeout rate and 4% crash rate erase nearly half its conditional recall. The conditional recall illusion is strongest for symbolic execution.

---

## 4. Per-SWC Recall (Table D)

| SWC | N | Solhint | Slither | Mythril | Combined | Notes |
|-----|---|---------|---------|---------|----------|-------|
| **SWC-100** | 3 | **3/3 (100%)** | 0/3 (0%) | 0/3 (0%) | **3/3 (100%)** | **Solhint-unique** |
| **SWC-101** | 8 | 0/8 (0%) | 0/8 (0%) | **4/8 (50%)** | **4/8 (50%)** | **Mythril-unique** |
| **SWC-104** | 6 | 1/6 (17%) | **6/6 (100%)** | 1/6 (17%) | **6/6 (100%)** | Slither dominant |
| **SWC-105** | 2 | 0/2 (0%) | 1/2 (50%) | 0/2 (0%) | 1/2 (50%) | Partially detected |
| **SWC-106** | 3 | 0/3 (0%) | **3/3 (100%)** | **3/3 (100%)** | **3/3 (100%)** | Both detect |
| **SWC-107** | 10 | 0/10 (0%) | **10/10 (100%)** | 3/10 (30%) | **10/10 (100%)** | Slither dominant |
| **SWC-108** | 1 | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | Undetected |
| **SWC-110** | 3 | 0/3 (0%) | 1/3 (33%) | 1/3 (33%) | 1/3 (33%) | Mostly undetected |
| **SWC-112** | 3 | 0/3 (0%) | **3/3 (100%)** | 2/3 (67%) | **3/3 (100%)** | Slither dominant |
| **SWC-114** | 1 | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | Undetected |
| **SWC-115** | 3 | 2/3 (67%) | **3/3 (100%)** | 2/3 (67%) | **3/3 (100%)** | Overlapping |
| **SWC-116** | 2 | **2/2 (100%)** | **2/2 (100%)** | **2/2 (100%)** | **2/2 (100%)** | All detect |
| **SWC-120** | 1 | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | Undetected |
| **SWC-128** | 1 | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | Undetected |

---

## 5. Policy Comparison (Table A)

| Policy | Layers | Cost (s) | % of P2 | Op Recall | ΔR vs P1 | Cost/TP |
|--------|--------|----------|---------|-----------|----------|---------|
| **P0** | Solhint only | 159.5 | 2.4% | 17.0% (8/47) | −51.1pp | 19.9s |
| **P1** | Solhint + Slither | 275.4 | 4.1% | 68.1% (32/47) | — | 8.6s |
| **P2** | Solhint + Slither + Mythril | 6775.9 | 100% | 76.6% (36/47) | +8.5pp | 188.2s |
| **P2c** | Solhint + Slither + gated Mythril | 4146.7 | 61.2% | 68.1% (32/47) | +0.0pp | 129.6s |

> **Key finding**: P2 achieves +8.5pp over P1 by adding Mythril, but at **24× the cost**. P2c fails to preserve the gain — it achieves 0pp improvement over P1 at 61% of P2 cost, because the gate doesn't route Mythril to its highest-value targets (SWC-101 contracts).

---

## 6. Marginal Gains (Table E)

| Analysis | Result |
|----------|--------|
| Gain(Mythril \| Slither) | +7 TP instances |
| Per-SWC: SWC-100 | +3 (from Solhint, not Mythril) |
| Per-SWC: SWC-101 | +4 (Mythril-unique, symbolic exec) |
| Gain(Solhint \| Slither+Mythril) | +3 TP (SWC-100 exclusively) |

---

## 7. P2c Gate Breakdown (Table F)

| Metric | Value |
|--------|-------|
| N_triggered | 23/47 (49%) |
| Rule 1 (Crit/High key SWC) | 18 |
| Rule 2 (≥2 Medium+) | 5 |
| Neither | 24 |
| Avg Mythril runtime (triggered) | 168.3s |
| Savings vs P2 | 2629.2s (38.8%) |

---

## 8. Hypothesis Outcomes

| Hypothesis | Threshold | Observed | Verdict |
|------------|-----------|----------|---------|
| **H1**: Combined recall ≥15pp over best single tool | ≥15pp | +14.9pp (Slither 61.7% → Combined 76.6%) | **FAIL** (marginal) |
| **H2**: Each tool has ≥1 unique SWC class | ≥1 each | Solhint: {SWC-100}; Slither: {SWC-104, SWC-105, SWC-107, SWC-112}; Mythril: {SWC-101} | **PASS** |
| **H3**: P2c recall ≥90% at ≤40% cost | Both | Recall ratio 88.9%, Cost ratio 61.2% | **FAIL** |

> **H1 is a near-miss** — 14.9pp vs 15pp threshold. The expanded benchmark (47 vs 38 contracts) with additional reentrancy contracts strengthened Slither's dominance, making the marginal Mythril contribution harder to overcome the threshold.

---

## 9. Complementarity Matrix

| GT Instance | SH | SL | MY | Notes |
|-------------|:--:|:--:|:--:|-------|
| reentrancy.sol:SWC-107 L17-27 | - | ✓ | ✓ | Both detect |
| simple_dao.sol:SWC-107 L21-30 | - | ✓ | ✓ | Both detect |
| simple_dao.sol:SWC-104 L32-39 | ✓ | ✓ | ✓ | All 3 detect |
| multisig_wallet.sol:SWC-105 L92-104 | - | - | - | **Undetected** |
| multisig_wallet.sol:SWC-107 L98-103 | - | ✓ | - | Slither only |
| reentrancy_dao.sol:SWC-107 L18-24 | - | ✓ | ✓ | Both detect |
| cross_reentrancy.sol:SWC-107 L22-28 | - | ✓ | - | Slither only |
| overflow.sol:SWC-101 L13-16 | - | - | - | **Undetected** |
| overflow.sol:SWC-101 L18-23 | - | - | - | **Undetected** |
| token_sale.sol:SWC-101 L26-38 | - | - | - | **Undetected** (MY timeout) |
| token_sale.sol:SWC-104 L47-51 | - | ✓ | ✓ | Both detect |
| overflow_counter.sol:SWC-101 L11-13 | - | - | ✓ | **Mythril only** |
| overflow_counter.sol:SWC-101 L16-19 | - | - | ✓ | **Mythril only** |
| overflow_multiply.sol:SWC-101 L16-19 | - | - | - | **Undetected** |
| access_control.sol:SWC-115 L22-25 | ✓ | ✓ | - | SH+SL (MY timeout) |
| access_control.sol:SWC-105 L28-33 | - | ✓ | - | Slither only |
| txorigin_wallet.sol:SWC-115 L16-20 | - | ✓ | ✓ | SL+MY (SH crash) |
| txorigin_multisig.sol:SWC-115 L18-21 | ✓ | ✓ | ✓ | All 3 detect |
| unchecked_transfer.sol:SWC-104 L18-22 | - | ✓ | ✓ | Both detect |
| deprecated_constructor.sol:SWC-100 L12-14 | ✓ | - | - | **Solhint only** |
| deprecated_constructor.sol:SWC-108 L26-27 | - | - | - | **Undetected** |
| default_visibility.sol:SWC-100 L14-16 | ✓ | - | - | **Solhint only** |
| default_visibility.sol:SWC-100 L19-23 | ✓ | - | - | **Solhint only** |
| selfdestruct.sol:SWC-106 L17-19 | - | ✓ | ✓ | Both detect |
| selfdestruct_factory.sol:SWC-106 L19-21 | - | ✓ | ✓ | Both detect |
| killable_token.sol:SWC-106 L27-29 | - | ✓ | ✓ | Both detect |
| delegate_proxy.sol:SWC-112 L19-23 | - | ✓ | - | Slither only (MY timeout) |
| delegate_storage.sol:SWC-112 L18-22 | - | ✓ | ✓ | Both detect |
| proxy_wallet.sol:SWC-112 L16-19 | - | ✓ | ✓ | Both detect |
| timelock_vault.sol:SWC-116 L30-41 | ✓ | ✓ | ✓ | All 3 detect |
| timelock_vault.sol:SWC-120 L53-66 | - | - | - | **Undetected** |
| timestamp_lottery.sol:SWC-116 L22-29 | ✓ | ✓ | ✓ | All 3 detect |
| assert_violation.sol:SWC-110 L20-22 | - | - | - | **Undetected** |
| assert_violation.sol:SWC-110 L28-30 | - | ✓ | ✓ | Both detect |
| assert_guard.sol:SWC-110 L17-20 | - | - | - | **Undetected** |
| staking_pool.sol:SWC-128 L54-68 | - | - | - | **Undetected** |
| erc20_approval_race.sol:SWC-114 L42-45 | - | - | - | **Undetected** (MY timeout) |
| erc20_reentrancy.sol:SWC-107 L30-38 | - | ✓ | - | Slither only |
| erc20_reentrancy.sol:SWC-107 L56-65 | - | ✓ | - | Slither only |
| erc20_overflow_mint.sol:SWC-101 L35-38 | - | - | ✓ | **Mythril only** |
| erc20_overflow_mint.sol:SWC-101 L42-45 | - | - | ✓ | **Mythril only** |
| erc20_unchecked_transfer.sol:SWC-104 L41-45 | - | ✓ | - | Slither only (MY timeout) |
| erc20_unchecked_transfer.sol:SWC-104 L60-63 | - | ✓ | - | Slither only (MY timeout) |
| payment_channel.sol:SWC-107 L28-35 | - | ✓ | ✓ | Both detect |
| payment_channel.sol:SWC-104 L39-42 | - | ✓ | ✓ | Both detect |
| token_swap.sol:SWC-107 L29-44 | - | ✓ | - | Slither only |
| flash_loan.sol:SWC-107 L27-42 | - | ✓ | - | Slither only |

---

## 10. Frozen Parameters

| Parameter | Value | Status |
|-----------|-------|--------|
| Mythril timeout | 240s | FROZEN |
| Hard cap | 300s | FROZEN |
| P2c gate rule 1 | high_severity ≥ 1 in key SWCs | FROZEN |
| P2c gate rule 2 | med_plus ≥ 2 | FROZEN |
| Matching rule | SWC + file + (50% overlap ∨ containment ∨ gap≤2) | FROZEN |
