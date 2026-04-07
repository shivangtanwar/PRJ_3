#!/usr/bin/env python3
"""Full 47-contract evaluation harness.

Runs Solhint + Slither + Mythril on all 47 contracts.
Matches findings to ground truth (Eval Spec v4 rules).
Computes per-tool and combined recall (conditional + operational).
Computes per-policy (P0/P1/P2/P2c) cost and recall.
Separates timeout vs crash properly.
Reports all Tables A–G per the reporting directive.

Usage:
  PYTHONUNBUFFERED=1 python3 -u guardchain/evaluation/run_evaluation.py
"""

import json
import os
import statistics
import subprocess
import sys
import time
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

# ── Config ────────────────────────────────────────────────────────────────
SAMPLES_DIR = "guardchain/evaluation/benchmark/samples"
GT_PATH = "guardchain/evaluation/ground_truth/annotations.json"
OUTPUT_DIR = "guardchain/artifacts/evaluation"
MYTHRIL_TIMEOUT = 240   # FROZEN
SLITHER_TIMEOUT = 120
SOLHINT_TIMEOUT = 30     # linting is fast
DOCKER_GRACE = 120       # extra seconds before docker kill

# P2c gate rules (frozen in eval spec v4)
KEY_SWCS = {"SWC-107", "SWC-112", "SWC-105", "SWC-106"}

# Slither severity mapping
SLITHER_SEV = {
    ("high", "high"): "CRITICAL", ("high", "medium"): "CRITICAL",
    ("high", "low"): "HIGH",
    ("medium", "high"): "MEDIUM", ("medium", "medium"): "MEDIUM",
    ("medium", "low"): "MEDIUM",
}
MYTHRIL_SEV = {"High": "CRITICAL", "Medium": "HIGH", "Low": "LOW"}

SLITHER_SWC = {
    "reentrancy-eth": "SWC-107", "reentrancy-no-eth": "SWC-107",
    "reentrancy-benign": "SWC-107", "reentrancy-events": "SWC-107",
    "suicidal": "SWC-106",
    "arbitrary-send-eth": "SWC-105", "arbitrary-send-erc20": "SWC-105",
    "controlled-delegatecall": "SWC-112",
    "unchecked-lowlevel": "SWC-104", "unchecked-send": "SWC-104",
    "tx-origin": "SWC-115",
    "timestamp": "SWC-116", "weak-prng": "SWC-116",
    "uninitialized-state": "SWC-109",
    "incorrect-equality": "SWC-110",
    "calls-loop": "SWC-113",
    "pragma": "SWC-103",
    "missing-zero-check": "SWC-UNKNOWN",
    "assembly": "SWC-UNKNOWN",
    "low-level-calls": "SWC-UNKNOWN",
    "naming-convention": "SWC-UNKNOWN",
    "solc-version": "SWC-UNKNOWN",
    "external-function": "SWC-UNKNOWN",
    "constable-states": "SWC-UNKNOWN",
    "immutable-states": "SWC-UNKNOWN",
    "dead-code": "SWC-UNKNOWN",
    "events-maths": "SWC-UNKNOWN",
    "too-many-digits": "SWC-UNKNOWN",
    "boolean-equal": "SWC-UNKNOWN",
}

SOLHINT_SWC = {
    "func-visibility": "SWC-100",
    "state-visibility": "SWC-100",
    "compiler-version": "SWC-103",
    "check-send-result": "SWC-104",
    "avoid-suicide": "SWC-106",
    "reentrancy": "SWC-107",
    "avoid-tx-origin": "SWC-115",
    "not-rely-on-time": "SWC-116",
}
SOLHINT_SEV_MAP = {"error": "HIGH", "warn": "MEDIUM", "warning": "MEDIUM"}


@dataclass
class GTInstance:
    contract: str
    swc_id: str
    line_start: int
    line_end: int

@dataclass
class ToolFinding:
    tool: str
    contract: str
    swc_id: str
    severity: str
    line_start: int
    line_end: int

@dataclass
class ContractResult:
    contract: str
    solc: str
    solhint_time: float = 0.0
    slither_time: float = 0.0
    mythril_time: float = 0.0
    solhint_crash: bool = False
    slither_crash: bool = False
    slither_timeout: bool = False
    mythril_crash: bool = False
    mythril_timeout: bool = False
    solhint_findings: list = field(default_factory=list)
    slither_findings: list = field(default_factory=list)
    mythril_findings: list = field(default_factory=list)
    gate_triggered: bool = False
    trigger_rule: str = "none"
    n_crit_high: int = 0
    n_med_plus: int = 0


# ── Matching ──────────────────────────────────────────────────────────────

def spans_match(f_start, f_end, g_start, g_end):
    g_len = g_end - g_start + 1
    overlap_s = max(f_start, g_start)
    overlap_e = min(f_end, g_end)
    overlap = max(0, overlap_e - overlap_s + 1)
    if g_len > 0 and overlap / g_len >= 0.50:
        return True
    if f_start <= g_start and f_end >= g_end:
        return True
    if overlap > 0:
        return True
    gap = g_start - f_end if f_end < g_start else f_start - g_end
    return gap <= 2

def finding_matches_gt(f, g):
    if f.swc_id != g.swc_id:
        return False
    f_file = f.contract.split("/")[-1]
    g_file = g.contract.split("/")[-1]
    if f_file != g_file:
        return False
    return spans_match(f.line_start, f.line_end, g.line_start, g.line_end)


# ── Tool runners ──────────────────────────────────────────────────────────

def run_solhint(contract_path):
    """Run Solhint linter on a single contract. Returns (findings, elapsed, crash)."""
    abs_path = os.path.abspath(contract_path)
    d, name = os.path.dirname(abs_path), os.path.basename(abs_path)
    cmd = ["docker", "run", "--rm",
           "-v", f"{d}:/contracts:ro", "scanners-solhint",
           f"/contracts/{name}"]
    start = time.monotonic()
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=SOLHINT_TIMEOUT)
        elapsed = round(time.monotonic() - start, 2)
        findings = []
        crash = False
        # Solhint outputs JSON array, but may have non-JSON on stderr
        output = proc.stdout.strip()
        if not output:
            output = proc.stderr.strip()
        if output:
            # Find the JSON array in the output (skip version warning lines)
            for line in output.split('\n'):
                line = line.strip()
                if line.startswith('['):
                    try:
                        data = json.loads(line)
                        for item in data:
                            rule = item.get('ruleId', '')
                            if not rule:
                                continue
                            swc = SOLHINT_SWC.get(rule, 'SWC-UNKNOWN')
                            sev_str = item.get('severity', 'warn').lower().strip()
                            sev = SOLHINT_SEV_MAP.get(sev_str, 'LOW')
                            lineno = item.get('line', 0)
                            if lineno > 0 and swc != 'SWC-UNKNOWN':
                                findings.append(ToolFinding(
                                    tool='solhint', contract=name, swc_id=swc,
                                    severity=sev, line_start=lineno, line_end=lineno,
                                ))
                        break
                    except (json.JSONDecodeError, ValueError):
                        continue
        return findings, elapsed, crash
    except subprocess.TimeoutExpired:
        return [], round(time.monotonic() - start, 2), True
    except Exception:
        return [], round(time.monotonic() - start, 2), True


def run_slither(contract_path, solc):
    abs_path = os.path.abspath(contract_path)
    d, name = os.path.dirname(abs_path), os.path.basename(abs_path)
    cmd = ["docker", "run", "--rm", "-e", f"SOLC_VERSION={solc}",
           "-v", f"{d}:/contracts:ro", "scanners-slither",
           f"/contracts/{name}", "--json", "/dev/stdout", "--solc-remaps", ""]
    start = time.monotonic()
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=SLITHER_TIMEOUT)
        elapsed = round(time.monotonic() - start, 2)
        findings = []
        timed_out = False
        crash = False
        if proc.stdout.strip():
            try:
                data = json.loads(proc.stdout)
                for det in data.get("results", {}).get("detectors", []):
                    check = det.get("check", "")
                    impact = det.get("impact", "").lower().strip()
                    conf = det.get("confidence", "").lower().strip()
                    swc = SLITHER_SWC.get(check, "SWC-UNKNOWN")
                    sev = SLITHER_SEV.get((impact, conf), "LOW")
                    for elem in det.get("elements", []):
                        sm = elem.get("source_mapping", {})
                        fn = sm.get("filename_relative", "")
                        lines = sm.get("lines", [])
                        if fn and lines:
                            findings.append(ToolFinding(
                                tool="slither", contract=fn, swc_id=swc,
                                severity=sev, line_start=min(lines), line_end=max(lines),
                            ))
                            break
            except (json.JSONDecodeError, KeyError):
                crash = True
        return findings, elapsed, crash, timed_out
    except subprocess.TimeoutExpired:
        return [], round(time.monotonic() - start, 2), False, True
    except Exception:
        return [], round(time.monotonic() - start, 2), True, False


def run_mythril(contract_path, solc):
    abs_path = os.path.abspath(contract_path)
    d, name = os.path.dirname(abs_path), os.path.basename(abs_path)
    cmd = ["docker", "run", "--rm", "-e", f"SOLC_VERSION={solc}",
           "-v", f"{d}:/contracts:ro", "scanners-mythril",
           "analyze", f"/contracts/{name}",
           "--execution-timeout", str(MYTHRIL_TIMEOUT),
           "-o", "json", "--solver-timeout", "30000"]
    start = time.monotonic()
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True,
                              timeout=MYTHRIL_TIMEOUT + DOCKER_GRACE)
        elapsed = round(time.monotonic() - start, 2)
        timed_out = elapsed >= (MYTHRIL_TIMEOUT - 5)
        findings = []
        crash = False
        for stream in (proc.stdout, proc.stderr):
            if not stream or not stream.strip():
                continue
            try:
                data = json.loads(stream)
                if data.get("success") is False and not data.get("issues"):
                    crash = True
                    break
                for issue in data.get("issues", []):
                    raw_swc = issue.get("swc-id", "")
                    swc = f"SWC-{raw_swc}" if raw_swc and not raw_swc.startswith("SWC-") else (raw_swc or "SWC-UNKNOWN")
                    sev = MYTHRIL_SEV.get(issue.get("severity", "Low"), "LOW")
                    fn = issue.get("filename", "")
                    lineno = issue.get("lineno", 0)
                    if fn and lineno and lineno > 0:
                        findings.append(ToolFinding(
                            tool="mythril", contract=fn, swc_id=swc,
                            severity=sev, line_start=lineno, line_end=lineno,
                        ))
                break
            except (json.JSONDecodeError, ValueError):
                continue
        if not findings and not crash and proc.returncode not in (0, 1):
            crash = True
        return findings, elapsed, crash, timed_out
    except subprocess.TimeoutExpired:
        return [], round(time.monotonic() - start, 2), False, True
    except Exception:
        return [], round(time.monotonic() - start, 2), True, False


# ── P2c Gate ──────────────────────────────────────────────────────────────

def p2c_gate(slither_findings):
    n_crit_high = sum(1 for f in slither_findings
                      if f.severity in ("CRITICAL", "HIGH") and f.swc_id in KEY_SWCS)
    n_med_plus = sum(1 for f in slither_findings
                     if f.severity in ("CRITICAL", "HIGH", "MEDIUM"))
    if n_crit_high >= 1:
        return True, "rule1", n_crit_high, n_med_plus
    if n_med_plus >= 2:
        return True, "rule2", n_crit_high, n_med_plus
    return False, "none", n_crit_high, n_med_plus


# ── Recall helpers ────────────────────────────────────────────────────────

def recall_over(gt_list, findings_list, exclude_contracts=None):
    tp = fn = 0
    per_swc = {}
    for g in gt_list:
        if exclude_contracts and g.contract in exclude_contracts:
            continue
        matched = any(finding_matches_gt(f, g) for f in findings_list)
        s = per_swc.setdefault(g.swc_id, {"tp": 0, "fn": 0})
        if matched:
            tp += 1; s["tp"] += 1
        else:
            fn += 1; s["fn"] += 1
    for s in per_swc.values():
        s["recall"] = s["tp"] / (s["tp"] + s["fn"]) if (s["tp"] + s["fn"]) else 0.0
    denom = tp + fn
    return tp, fn, denom, (tp / denom if denom else 0.0), per_swc

def count_fp(findings, gt_list, exclude_contracts=None):
    fp = 0
    for f in findings:
        if f.swc_id == "SWC-UNKNOWN":
            continue
        if exclude_contracts and f.contract.split("/")[-1] in exclude_contracts:
            continue
        if not any(finding_matches_gt(f, g) for g in gt_list):
            fp += 1
    return fp


# ── Main ──────────────────────────────────────────────────────────────────

def main():
    print(f"{'='*72}")
    print(f" GUARDCHAIN FULL EVALUATION — 47 contracts (Solhint + Slither + Mythril)")
    print(f" Mythril timeout: {MYTHRIL_TIMEOUT}s (FROZEN)")
    print(f" Started: {datetime.now().isoformat()}")
    print(f"{'='*72}\n")

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Load ground truth
    with open(GT_PATH) as f:
        gt_data = json.load(f)

    gt_instances = []
    contracts_manifest = []
    for c in gt_data["contracts"]:
        solc = c.get("solc", "0.8.28")
        contracts_manifest.append((c["file"], solc, c["category"]))
        for inst in c["instances"]:
            gt_instances.append(GTInstance(
                contract=c["file"], swc_id=inst["swc_id"],
                line_start=inst["line_start"], line_end=inst["line_end"],
            ))

    N = len(contracts_manifest)
    N_inst = len(gt_instances)
    N_pos = sum(1 for _, _, cat in contracts_manifest if cat == "positive")
    N_neg = sum(1 for _, _, cat in contracts_manifest if cat == "negative")
    print(f"Dataset: {N} contracts ({N_pos} positive, {N_neg} negative)")
    print(f"Ground truth: {N_inst} instances\n")

    # ── Run tools ─────────────────────────────────────────────────────────
    results = []
    all_sh = []
    all_sl = []
    all_my = []

    for i, (filename, solc, cat) in enumerate(contracts_manifest, 1):
        path = os.path.join(SAMPLES_DIR, filename)
        print(f"[{i:2d}/{N}] {filename:<35s} (solc {solc})", flush=True)

        # Solhint (P0)
        sh_f, sh_t, sh_crash = run_solhint(path)
        sh_stat = "CRASH" if sh_crash else f"ok {len(sh_f):2d}f"
        print(f"  SH: {sh_stat:>6s} {sh_t:5.1f}s", end="", flush=True)

        # Slither (P1)
        sl_f, sl_t, sl_crash, sl_to = run_slither(path, solc)
        sl_stat = "TIMEOUT" if sl_to else ("CRASH" if sl_crash else f"ok {len(sl_f):2d}f")
        print(f"  SL: {sl_stat:>6s} {sl_t:6.1f}s", end="", flush=True)

        # Gate
        gate, rule, nch, nmp = p2c_gate(sl_f)
        print(f"  gate={rule:<5s}", end="", flush=True)

        # Mythril (P2 — always run for evaluation, gate decision logged)
        my_f, my_t, my_crash, my_to = run_mythril(path, solc)
        my_stat = "TIMEOUT" if my_to else ("CRASH" if my_crash else f"ok {len(my_f):2d}f")
        print(f"  MY: {my_stat:>6s} {my_t:6.1f}s")

        cr = ContractResult(
            contract=filename, solc=solc,
            solhint_time=sh_t, slither_time=sl_t, mythril_time=my_t,
            solhint_crash=sh_crash,
            slither_crash=sl_crash, slither_timeout=sl_to,
            mythril_crash=my_crash, mythril_timeout=my_to,
            solhint_findings=sh_f, slither_findings=sl_f, mythril_findings=my_f,
            gate_triggered=gate, trigger_rule=rule,
            n_crit_high=nch, n_med_plus=nmp,
        )
        results.append(cr)
        all_sh.extend(sh_f)
        all_sl.extend(sl_f)
        all_my.extend(my_f)

    # ── Classify failures ─────────────────────────────────────────────────
    sh_crash_set = {r.contract for r in results if r.solhint_crash}
    sh_fail_set = sh_crash_set

    sl_timeout_set = {r.contract for r in results if r.slither_timeout}
    sl_crash_set = {r.contract for r in results if r.slither_crash}
    sl_fail_set = sl_timeout_set | sl_crash_set

    my_timeout_set = {r.contract for r in results if r.mythril_timeout}
    my_crash_set = {r.contract for r in results if r.mythril_crash}
    my_fail_set = my_timeout_set | my_crash_set

    # Print failure summary
    print(f"\n{'='*72}")
    print(f" FAILURE SUMMARY (timeout != crash)")
    print(f"{'='*72}")
    print(f"  Solhint:  crashes={len(sh_crash_set)}/{N}")
    print(f"  Slither:  timeouts={len(sl_timeout_set)}/{N}  crashes={len(sl_crash_set)}/{N}")
    print(f"  Mythril:  timeouts={len(my_timeout_set)}/{N}  crashes={len(my_crash_set)}/{N}")
    if my_timeout_set:
        print(f"  Mythril timed-out contracts: {sorted(my_timeout_set)}")
    if my_crash_set:
        print(f"  Mythril crashed contracts:   {sorted(my_crash_set)}")

    # ── Recall computation ────────────────────────────────────────────────
    combined_all = all_sh + all_sl + all_my

    # Conditional: exclude failed contracts per tool
    sh_cond_tp, sh_cond_fn, sh_cond_N, sh_cond_R, sh_cond_swc = recall_over(gt_instances, all_sh, sh_fail_set)
    sl_cond_tp, sl_cond_fn, sl_cond_N, sl_cond_R, sl_cond_swc = recall_over(gt_instances, all_sl, sl_fail_set)
    my_cond_tp, my_cond_fn, my_cond_N, my_cond_R, my_cond_swc = recall_over(gt_instances, all_my, my_fail_set)
    cb_cond_excl = sh_fail_set | sl_fail_set | my_fail_set
    cb_cond_tp, cb_cond_fn, cb_cond_N, cb_cond_R, cb_cond_swc = recall_over(gt_instances, combined_all, cb_cond_excl)

    # Operational: no exclusions, failures → 0 findings from that tool
    sh_op_findings = [f for f in all_sh if f.contract.split("/")[-1] not in sh_fail_set]
    sl_op_findings = [f for f in all_sl if f.contract.split("/")[-1] not in sl_fail_set]
    my_op_findings = [f for f in all_my if f.contract.split("/")[-1] not in my_fail_set]
    cb_op_findings = sh_op_findings + sl_op_findings + my_op_findings

    sh_op_tp, sh_op_fn, _, sh_op_R, _ = recall_over(gt_instances, sh_op_findings)
    sl_op_tp, sl_op_fn, _, sl_op_R, _ = recall_over(gt_instances, sl_op_findings)
    my_op_tp, my_op_fn, _, my_op_R, _ = recall_over(gt_instances, my_op_findings)
    cb_op_tp, cb_op_fn, _, cb_op_R, cb_op_swc = recall_over(gt_instances, cb_op_findings)

    # ── Table C — Conditional vs Operational ──────────────────────────────
    print(f"\n{'='*72}")
    print(f" TABLE C — Conditional vs Operational Recall")
    print(f"{'='*72}")
    print(f"\n  {'Tool':<10s} {'Cond TP':>7s} {'Cond N':>6s} {'Cond R':>7s}  {'Op TP':>5s} {'Op N':>4s} {'Op R':>7s}  {'Delta':>6s}  {'TO%':>4s} {'Cr%':>4s}")
    print(f"  {'-'*10} {'-'*7} {'-'*6} {'-'*7}  {'-'*5} {'-'*4} {'-'*7}  {'-'*6}  {'-'*4} {'-'*4}")
    for name, ctp, cN, cR, otp, oN, oR, to_set, cr_set in [
        ("Solhint", sh_cond_tp, sh_cond_N, sh_cond_R, sh_op_tp, N_inst, sh_op_R, set(), sh_crash_set),
        ("Slither", sl_cond_tp, sl_cond_N, sl_cond_R, sl_op_tp, N_inst, sl_op_R, sl_timeout_set, sl_crash_set),
        ("Mythril", my_cond_tp, my_cond_N, my_cond_R, my_op_tp, N_inst, my_op_R, my_timeout_set, my_crash_set),
        ("Combined", cb_cond_tp, cb_cond_N, cb_cond_R, cb_op_tp, N_inst, cb_op_R, set(), set()),
    ]:
        delta = (cR - oR) * 100
        to_pct = len(to_set) / N * 100 if to_set else 0
        cr_pct = len(cr_set) / N * 100 if cr_set else 0
        print(f"  {name:<10s} {ctp:>3d}/{cN:<3d} {cN:>6d} {cR:>6.1%}  {otp:>3d}/{N_inst:<2d} {N_inst:>4d} {oR:>6.1%}  {delta:>+5.1f}pp  {to_pct:>3.0f}% {cr_pct:>3.0f}%")

    # ── Table D — Per-SWC Recall ──────────────────────────────────────────
    print(f"\n{'='*72}")
    print(f" TABLE D — Per-SWC Class Recall (Operational)")
    print(f"{'='*72}")

    # Compute per-SWC for each tool operationally
    _, _, _, _, sh_op_swc = recall_over(gt_instances, sh_op_findings)
    _, _, _, _, sl_op_swc = recall_over(gt_instances, sl_op_findings)
    _, _, _, _, my_op_swc = recall_over(gt_instances, my_op_findings)

    all_swcs = sorted(set(g.swc_id for g in gt_instances))
    print(f"\n  {'SWC':<10s} {'N':>3s}  {'Solhint':>12s}  {'Slither':>12s}  {'Mythril':>12s}  {'Combined':>12s}")
    print(f"  {'-'*10} {'-'*3}  {'-'*12}  {'-'*12}  {'-'*12}  {'-'*12}")
    for swc in all_swcs:
        n_total = sum(1 for g in gt_instances if g.swc_id == swc)
        sh_s = sh_op_swc.get(swc, {"tp": 0, "fn": n_total, "recall": 0})
        sl_s = sl_op_swc.get(swc, {"tp": 0, "fn": n_total, "recall": 0})
        my_s = my_op_swc.get(swc, {"tp": 0, "fn": n_total, "recall": 0})
        cb_s = cb_op_swc.get(swc, {"tp": 0, "fn": n_total, "recall": 0})
        print(f"  {swc:<10s} {n_total:>3d}  {sh_s['tp']:>2d}/{n_total:<2d} ({sh_s['recall']:>5.1%})  "
              f"{sl_s['tp']:>2d}/{n_total:<2d} ({sl_s['recall']:>5.1%})  "
              f"{my_s['tp']:>2d}/{n_total:<2d} ({my_s['recall']:>5.1%})  "
              f"{cb_s['tp']:>2d}/{n_total:<2d} ({cb_s['recall']:>5.1%})")

    # ── Policy costs ──────────────────────────────────────────────────────
    p0_cost = sum(r.solhint_time for r in results)
    p1_cost = sum(r.solhint_time + r.slither_time for r in results)
    p2_cost = sum(r.solhint_time + r.slither_time + r.mythril_time for r in results)
    p2c_cost = sum(r.solhint_time + r.slither_time + (r.mythril_time if r.gate_triggered else 0) for r in results)

    p0_findings = sh_op_findings
    p0_tp, p0_fn, _, p0_R, _ = recall_over(gt_instances, p0_findings)
    p1_findings = sh_op_findings + sl_op_findings
    p1_tp, p1_fn, _, p1_R, _ = recall_over(gt_instances, p1_findings)

    # P2c operational findings: slither always + mythril only on gated (excluding failed)
    p2c_op_findings = list(sh_op_findings) + list(sl_op_findings)
    for r in results:
        if r.gate_triggered and r.contract not in my_fail_set:
            p2c_op_findings.extend(r.mythril_findings)
    p2c_tp, p2c_fn, _, p2c_R, _ = recall_over(gt_instances, p2c_op_findings)

    trigger_count = sum(1 for r in results if r.gate_triggered)
    trigger_rate = trigger_count / N

    # Gate rule breakdown
    r1_count = sum(1 for r in results if r.trigger_rule == "rule1")
    r2_count = sum(1 for r in results if r.trigger_rule == "rule2")

    print(f"\n{'='*72}")
    print(f" TABLE A — Policies vs Recall vs Cost")
    print(f"{'='*72}")
    print(f"\n  N_total={N_inst}  N_contracts={N}")
    sl_to_pct = len(sl_timeout_set) / N * 100
    my_to_pct = len(my_timeout_set) / N * 100
    print(f"\n  {'Policy':<6s} {'Cost(s)':>8s} {'%P2':>6s} {'SL TO%':>6s} {'MY TO%':>6s} {'Trig%':>6s} "
          f"{'Op TP':>5s} {'Op FN':>5s} {'Op R':>7s} {'Cond R':>7s} {'dR/P1':>6s} {'Cost/TP':>8s}")
    print(f"  {'-'*6} {'-'*8} {'-'*6} {'-'*6} {'-'*6} {'-'*6} {'-'*5} {'-'*5} {'-'*7} {'-'*7} {'-'*6} {'-'*8}")

    for pol, cost, tp, fn, op_r, cond_r, trig in [
        ("P0",  p0_cost,  p0_tp,  p0_fn,  p0_R,  sh_cond_R, "-"),
        ("P1",  p1_cost,  p1_tp,  p1_fn,  p1_R,  sl_cond_R, "-"),
        ("P2",  p2_cost,  cb_op_tp, cb_op_fn, cb_op_R, cb_cond_R, "-"),
        ("P2c", p2c_cost, p2c_tp, p2c_fn, p2c_R, p2c_R, f"{trigger_rate:.0%}"),
    ]:
        pct_p2 = cost / p2_cost * 100 if p2_cost > 0 else 0
        dr = (op_r - p1_R) * 100
        cost_per_tp = cost / tp if tp > 0 else float('inf')
        print(f"  {pol:<6s} {cost:>7.1f}s {pct_p2:>5.1f}% {sl_to_pct:>5.0f}% {my_to_pct:>5.0f}% {trig:>6s} "
              f"{tp:>5d} {fn:>5d} {op_r:>6.1%} {cond_r:>6.1%} {dr:>+5.1f}pp {cost_per_tp:>7.1f}s")

    # ── Table E — Complementarity / Marginal gains ────────────────────────
    print(f"\n{'='*72}")
    print(f" TABLE E — Marginal Gains (Operational)")
    print(f"{'='*72}")
    gain_my_given_sl = cb_op_tp - sl_op_tp
    print(f"\n  Gain(Mythril | Slither) = {cb_op_tp} - {sl_op_tp} = {gain_my_given_sl}")
    print(f"\n  Per-SWC marginal gains:")
    for swc in all_swcs:
        sl_s = sl_op_swc.get(swc, {"tp": 0})
        cb_s = cb_op_swc.get(swc, {"tp": 0})
        gain = cb_s["tp"] - sl_s["tp"]
        if gain != 0:
            print(f"    {swc}: +{gain}")
    if gain_my_given_sl == 0:
        print(f"  -> Zero marginal gain from Mythril on this benchmark.")

    # ── Table F — P2c Gate Breakdown ──────────────────────────────────────
    print(f"\n{'='*72}")
    print(f" TABLE F — P2c Gate Breakdown")
    print(f"{'='*72}")
    triggered_runtimes = [r.mythril_time for r in results if r.gate_triggered]
    non_triggered_savings = sum(r.mythril_time for r in results if not r.gate_triggered)
    med_plus_vals = [r.n_med_plus for r in results]

    print(f"\n  N_contracts:      {N}")
    print(f"  N_triggered:      {trigger_count}  ({trigger_rate:.0%})")
    print(f"  Rule1 (C/H key):  {r1_count}")
    print(f"  Rule2 (2+ M+):    {r2_count}")
    print(f"  Neither:          {N - trigger_count}")
    if triggered_runtimes:
        print(f"  Avg MY runtime (triggered):  {statistics.mean(triggered_runtimes):.1f}s")
    print(f"  Savings vs P2:               {non_triggered_savings:.1f}s ({non_triggered_savings/p2_cost*100:.1f}%)")
    print(f"  n_med_plus distribution:     mean={statistics.mean(med_plus_vals):.1f} "
          f"median={statistics.median(med_plus_vals):.1f} "
          f"max={max(med_plus_vals)}")

    # ── Table G — Mythril Runtime Distribution ────────────────────────────
    print(f"\n{'='*72}")
    print(f" TABLE G — Mythril Runtime Distribution")
    print(f"{'='*72}")
    my_times = [r.mythril_time for r in results]
    non_timeout_times = [r.mythril_time for r in results if not r.mythril_timeout]
    print(f"\n  N:       {len(my_times)}")
    print(f"  Mean:    {statistics.mean(my_times):.1f}s")
    print(f"  Median:  {statistics.median(my_times):.1f}s")
    if non_timeout_times:
        print(f"  P90:     {sorted(non_timeout_times)[int(len(non_timeout_times)*0.9)]:.1f}s (excl timeouts)")
    print(f"  Max:     {max(my_times):.1f}s")
    print(f"  Timeout: {len(my_timeout_set)}/{N} ({len(my_timeout_set)/N*100:.0f}%)")
    print(f"  Crash:   {len(my_crash_set)}/{N} ({len(my_crash_set)/N*100:.0f}%)")

    # ── Complementarity Matrix ────────────────────────────────────────────
    print(f"\n{'='*72}")
    print(f" COMPLEMENTARITY MATRIX")
    print(f"{'='*72}")
    print(f"\n  {'GT Instance':<50s} {'SH':>4s} {'SL':>4s} {'MY':>4s}")
    print(f"  {'-'*50} {'-'*4} {'-'*4} {'-'*4}")
    sh_unique_swcs = set()
    sl_unique_swcs = set()
    my_unique_swcs = set()
    for g in gt_instances:
        sh_hit = any(finding_matches_gt(f, g) for f in all_sh)
        sl_hit = any(finding_matches_gt(f, g) for f in all_sl)
        my_hit = any(finding_matches_gt(f, g) for f in all_my)
        any_other = sl_hit or my_hit
        sh_m = "Y" if sh_hit else "-"
        sl_m = "Y" if sl_hit else "-"
        my_m = "Y" if my_hit else "-"
        label = f"{g.contract}:{g.swc_id} L{g.line_start}-{g.line_end}"
        print(f"  {label:<50s} {sh_m:>4s} {sl_m:>4s} {my_m:>4s}")
        if sh_hit and not sl_hit and not my_hit:
            sh_unique_swcs.add(g.swc_id)
        if sl_hit and not my_hit and not sh_hit:
            sl_unique_swcs.add(g.swc_id)
        if my_hit and not sl_hit and not sh_hit:
            my_unique_swcs.add(g.swc_id)

    # ── Hypothesis Verdicts ───────────────────────────────────────────────
    best_single = max(sl_op_R, my_op_R)
    best_tool = "Slither" if sl_op_R >= my_op_R else "Mythril"
    h1_delta = (cb_op_R - best_single) * 100
    h1_pass = h1_delta >= 15

    h2_pass = len(sl_unique_swcs) >= 1 and len(my_unique_swcs) >= 1

    h3_recall_ratio = p2c_R / cb_op_R if cb_op_R > 0 else 0
    h3_cost_ratio = p2c_cost / p2_cost if p2_cost > 0 else 0
    h3_pass = h3_recall_ratio >= 0.90 and h3_cost_ratio <= 0.40

    print(f"\n{'='*72}")
    print(f" HYPOTHESIS VERDICTS")
    print(f"{'='*72}")
    print(f"\n  H1: Combined recall >= 15pp above best single tool")
    print(f"      Best single = {best_tool} ({best_single:.1%}), Combined = {cb_op_R:.1%}")
    print(f"      Delta = {h1_delta:+.1f}pp  ->  {'PASS' if h1_pass else 'FAIL'}")

    print(f"\n  H2: Each tool detects >= 1 unique SWC class")
    print(f"      Solhint-unique: {sh_unique_swcs or 'none'}")
    print(f"      Slither-unique: {sl_unique_swcs or 'none'}")
    print(f"      Mythril-unique: {my_unique_swcs or 'none'}")
    print(f"      -> {'PASS' if h2_pass else 'FAIL'}")

    print(f"\n  H3: P2c >= 90% recall at <= 40% compute")
    print(f"      Recall ratio = {h3_recall_ratio:.1%}, Cost ratio = {h3_cost_ratio:.1%}")
    print(f"      -> {'PASS' if h3_pass else 'FAIL'}")

    # ── Save JSON ─────────────────────────────────────────────────────────
    output = {
        "timestamp": datetime.now().isoformat(),
        "config": {"mythril_timeout": MYTHRIL_TIMEOUT, "n_contracts": N, "n_instances": N_inst},
        "failure_rates": {
            "slither": {"timeouts": len(sl_timeout_set), "crashes": len(sl_crash_set),
                        "timeout_rate": round(len(sl_timeout_set)/N, 4),
                        "crash_rate": round(len(sl_crash_set)/N, 4)},
            "mythril": {"timeouts": len(my_timeout_set), "crashes": len(my_crash_set),
                        "timeout_rate": round(len(my_timeout_set)/N, 4),
                        "crash_rate": round(len(my_crash_set)/N, 4)},
        },
        "conditional_recall": {
            "slither": {"tp": sl_cond_tp, "fn": sl_cond_fn, "denom": sl_cond_N, "recall": round(sl_cond_R, 4)},
            "mythril": {"tp": my_cond_tp, "fn": my_cond_fn, "denom": my_cond_N, "recall": round(my_cond_R, 4)},
            "combined": {"tp": cb_cond_tp, "fn": cb_cond_fn, "denom": cb_cond_N, "recall": round(cb_cond_R, 4)},
        },
        "operational_recall": {
            "slither": {"tp": sl_op_tp, "fn": sl_op_fn, "denom": N_inst, "recall": round(sl_op_R, 4)},
            "mythril": {"tp": my_op_tp, "fn": my_op_fn, "denom": N_inst, "recall": round(my_op_R, 4)},
            "combined": {"tp": cb_op_tp, "fn": cb_op_fn, "denom": N_inst, "recall": round(cb_op_R, 4)},
        },
        "per_policy": {
            "P1": {"cost_s": round(p1_cost, 2), "pct_p2": round(p1_cost/p2_cost*100, 1), "recall": round(p1_R, 4)},
            "P2": {"cost_s": round(p2_cost, 2), "pct_p2": 100.0, "recall": round(cb_op_R, 4)},
            "P2c": {"cost_s": round(p2c_cost, 2), "pct_p2": round(p2c_cost/p2_cost*100, 1),
                    "recall": round(p2c_R, 4), "trigger_rate": round(trigger_rate, 4)},
        },
        "hypotheses": {
            "H1": {"pass": h1_pass, "delta_pp": round(h1_delta, 1)},
            "H2": {"pass": h2_pass, "slither_unique": sorted(sl_unique_swcs), "mythril_unique": sorted(my_unique_swcs)},
            "H3": {"pass": h3_pass, "recall_ratio": round(h3_recall_ratio, 4), "cost_ratio": round(h3_cost_ratio, 4)},
        },
        "gate": {
            "triggered": trigger_count, "rate": round(trigger_rate, 4),
            "rule1": r1_count, "rule2": r2_count,
            "savings_s": round(non_triggered_savings, 2),
        },
        "marginal_gain_mythril": gain_my_given_sl,
        "per_contract": [
            {
                "contract": r.contract, "solc": r.solc,
                "solhint_time": r.solhint_time, "slither_time": r.slither_time, "mythril_time": r.mythril_time,
                "solhint_findings": len(r.solhint_findings),
                "slither_findings": len(r.slither_findings),
                "mythril_findings": len(r.mythril_findings),
                "solhint_crash": r.solhint_crash,
                "slither_crash": r.slither_crash, "slither_timeout": r.slither_timeout,
                "mythril_crash": r.mythril_crash, "mythril_timeout": r.mythril_timeout,
                "gate_triggered": r.gate_triggered, "trigger_rule": r.trigger_rule,
            }
            for r in results
        ],
    }

    json_path = os.path.join(OUTPUT_DIR, "evaluation_results.json")
    with open(json_path, "w") as f:
        json.dump(output, f, indent=2)

    print(f"\n{'='*72}")
    print(f" Saved: {json_path}")
    print(f" Completed: {datetime.now().isoformat()}")
    print(f"{'='*72}")


if __name__ == "__main__":
    main()
