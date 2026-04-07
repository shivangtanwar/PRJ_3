#!/usr/bin/env python3
"""Full pipeline profiling: Slither → P2c gate → Mythril on locked 10-contract set.

Outputs:
  artifacts/profiling/mythril_profile_10.csv
  artifacts/profiling/mythril_profile_10.json
  artifacts/profiling/p2c_gate_table.csv
  Console summary block with all required metrics.

Usage:
  PYTHONPATH=. python3 -u guardchain/evaluation/profile_full_pipeline.py
"""

import csv
import json
import math
import os
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

# ── Locked 10-contract set ────────────────────────────────────────────────
# 8 positives + 2 negatives. DO NOT modify without justification.

CONTRACTS = [
    # (filename, solc_version, loc, category)
    ("reentrancy.sol",       "0.8.28", 32,  "positive"),
    ("overflow.sol",         "0.7.6",  28,  "positive"),
    ("simple_dao.sol",       "0.6.12", 57,  "positive"),
    ("access_control.sol",   "0.8.28", 53,  "positive"),
    ("timelock_vault.sol",   "0.8.28", 78,  "positive"),
    ("delegate_proxy.sol",   "0.8.28", 47,  "positive"),
    ("token_sale.sol",       "0.7.6",  67,  "positive"),
    ("multisig_wallet.sol",  "0.8.28", 127, "positive"),
    ("safe_token.sol",       "0.8.28", 61,  "negative"),
    ("oz_vault.sol",         "0.8.28", 65,  "negative"),
]

SAMPLES_DIR = "guardchain/evaluation/benchmark/samples"
OUTPUT_DIR  = "guardchain/artifacts/profiling"
MYTHRIL_TIMEOUT = 180  # seconds


# ── Severity mapping (mirrors core/severity.py) ──────────────────────────

SLITHER_SEV_MAP = {
    ("high", "high"): "CRITICAL", ("high", "medium"): "CRITICAL",
    ("high", "low"): "HIGH",
    ("medium", "high"): "MEDIUM", ("medium", "medium"): "MEDIUM",
    ("medium", "low"): "MEDIUM",
}


def classify_slither_finding(impact: str, confidence: str) -> str:
    """Return unified severity for a Slither detector."""
    key = (impact.lower().strip(), confidence.lower().strip())
    return SLITHER_SEV_MAP.get(key, "LOW")


# ── Runners ───────────────────────────────────────────────────────────────

def run_slither(contract_path: str, solc_version: str) -> dict:
    """Run Slither, return structured result."""
    abs_path = os.path.abspath(contract_path)
    contract_dir = os.path.dirname(abs_path)
    contract_name = os.path.basename(abs_path)

    cmd = [
        "docker", "run", "--rm",
        "-e", f"SOLC_VERSION={solc_version}",
        "-v", f"{contract_dir}:/contracts:ro",
        "scanners-slither",
        f"/contracts/{contract_name}",
        "--json", "/dev/stdout",
        "--solc-remaps", "",
    ]

    start = time.monotonic()
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        elapsed = round(time.monotonic() - start, 2)

        findings = []
        if proc.stdout.strip():
            try:
                data = json.loads(proc.stdout)
                for det in data.get("results", {}).get("detectors", []):
                    impact = det.get("impact", "")
                    confidence = det.get("confidence", "")
                    unified = classify_slither_finding(impact, confidence)
                    findings.append({
                        "check": det.get("check", ""),
                        "impact": impact,
                        "confidence": confidence,
                        "unified_severity": unified,
                    })
            except (json.JSONDecodeError, KeyError):
                pass

        return {
            "elapsed": elapsed,
            "findings": findings,
            "n_findings": len(findings),
            "error": "" if findings or proc.returncode == 0 else (proc.stderr[:200] if proc.stderr else "no output"),
        }
    except subprocess.TimeoutExpired:
        return {"elapsed": 120.0, "findings": [], "n_findings": 0, "error": "timeout"}
    except Exception as e:
        return {"elapsed": 0.0, "findings": [], "n_findings": 0, "error": str(e)[:200]}


def run_mythril(contract_path: str, solc_version: str, timeout: int) -> dict:
    """Run Mythril, return structured result."""
    abs_path = os.path.abspath(contract_path)
    contract_dir = os.path.dirname(abs_path)
    contract_name = os.path.basename(abs_path)

    cmd = [
        "docker", "run", "--rm",
        "-e", f"SOLC_VERSION={solc_version}",
        "-v", f"{contract_dir}:/contracts:ro",
        "scanners-mythril",
        "analyze", f"/contracts/{contract_name}",
        "--execution-timeout", str(timeout),
        "-o", "json",
        "--solver-timeout", "30000",
    ]

    start = time.monotonic()
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout + 120)
        elapsed = round(time.monotonic() - start, 2)

        timed_out = elapsed >= (timeout - 5)  # within 5s of timeout = effectively timed out

        # Parse JSON from stdout or stderr
        issues = []
        has_line_numbers = False
        crash = False
        json_found = False

        for stream in (proc.stdout, proc.stderr):
            if not stream or not stream.strip():
                continue
            try:
                data = json.loads(stream)
                json_found = True
                if data.get("success") is True or "issues" in data:
                    issues = data.get("issues", [])
                    has_line_numbers = any(
                        isinstance(i.get("lineno"), int) and i["lineno"] > 0
                        for i in issues
                    )
                elif data.get("success") is False:
                    crash = True
                break
            except (json.JSONDecodeError, ValueError):
                continue

        if not json_found and proc.returncode not in (0, 1):
            crash = True

        return {
            "elapsed": elapsed,
            "timed_out": timed_out,
            "crash": crash,
            "exit_code": proc.returncode,
            "n_issues": len(issues),
            "has_line_numbers": has_line_numbers,
            "error": "",
        }
    except subprocess.TimeoutExpired:
        elapsed = round(time.monotonic() - start, 2)
        return {
            "elapsed": elapsed,
            "timed_out": True,
            "crash": False,
            "exit_code": -1,
            "n_issues": 0,
            "has_line_numbers": False,
            "error": "subprocess timeout",
        }
    except Exception as e:
        elapsed = round(time.monotonic() - start, 2)
        return {
            "elapsed": elapsed,
            "timed_out": False,
            "crash": True,
            "exit_code": -1,
            "n_issues": 0,
            "has_line_numbers": False,
            "error": str(e)[:200],
        }


# ── P2c Gate ──────────────────────────────────────────────────────────────

def p2c_gate(slither_findings: list) -> dict:
    """Apply P2c gating rules. Returns gate decision."""
    n_crit_high = sum(1 for f in slither_findings if f["unified_severity"] in ("CRITICAL", "HIGH"))
    n_med_plus = sum(1 for f in slither_findings if f["unified_severity"] in ("CRITICAL", "HIGH", "MEDIUM"))

    if n_crit_high >= 1:
        return {"mythril_ran": True, "trigger_rule": "rule1", "n_crit_high": n_crit_high, "n_med_plus": n_med_plus}
    if n_med_plus >= 2:
        return {"mythril_ran": True, "trigger_rule": "rule2", "n_crit_high": n_crit_high, "n_med_plus": n_med_plus}
    return {"mythril_ran": False, "trigger_rule": "none", "n_crit_high": n_crit_high, "n_med_plus": n_med_plus}


# ── Statistics ────────────────────────────────────────────────────────────

def percentile(values: list, p: float) -> float:
    """Compute p-th percentile (0-100)."""
    if not values:
        return 0.0
    sorted_v = sorted(values)
    k = (len(sorted_v) - 1) * p / 100.0
    f = math.floor(k)
    c = math.ceil(k)
    if f == c:
        return sorted_v[int(k)]
    return sorted_v[f] * (c - k) + sorted_v[c] * (k - f)


# ── Main ──────────────────────────────────────────────────────────────────

def main():
    print(f"{'='*70}")
    print(f"GUARDCHAIN FULL PIPELINE PROFILING — {len(CONTRACTS)} contracts")
    print(f"Mythril timeout: {MYTHRIL_TIMEOUT}s | Started: {datetime.now().isoformat()}")
    print(f"{'='*70}\n")

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    results = []

    for i, (filename, solc, loc, category) in enumerate(CONTRACTS, 1):
        contract_path = os.path.join(SAMPLES_DIR, filename)
        print(f"[{i}/{len(CONTRACTS)}] {filename} (solc {solc}, {loc} LoC, {category})")

        # Phase 1: Slither
        print(f"  Slither...", end=" ", flush=True)
        sl = run_slither(contract_path, solc)
        print(f"{'✓' if not sl['error'] else '✗'} {sl['n_findings']} findings, {sl['elapsed']}s")

        # P2c Gate
        gate = p2c_gate(sl["findings"])
        print(f"  P2c gate: mythril_ran={gate['mythril_ran']} trigger={gate['trigger_rule']} "
              f"(C/H={gate['n_crit_high']}, M+={gate['n_med_plus']})")

        # Phase 2: Mythril (always run for profiling, but log gate decision)
        print(f"  Mythril (always-run for profiling)...", end=" ", flush=True)
        my = run_mythril(contract_path, solc, MYTHRIL_TIMEOUT)
        status = "TIMEOUT" if my["timed_out"] else ("CRASH" if my["crash"] else "✓")
        print(f"{status} {my['n_issues']} issues, {my['elapsed']}s")

        total_time = round(sl["elapsed"] + my["elapsed"], 2)
        gated_time = round(sl["elapsed"] + (my["elapsed"] if gate["mythril_ran"] else 0), 2)

        row = {
            "contract": filename,
            "loc": loc,
            "solc": solc,
            "category": category,
            "slither_time": sl["elapsed"],
            "slither_findings": sl["n_findings"],
            "mythril_ran_gate": gate["mythril_ran"],
            "trigger_rule": gate["trigger_rule"],
            "n_crit_high": gate["n_crit_high"],
            "n_med_plus": gate["n_med_plus"],
            "mythril_time": my["elapsed"],
            "mythril_timed_out": my["timed_out"],
            "mythril_crash": my["crash"],
            "mythril_issues": my["n_issues"],
            "mythril_has_lines": my["has_line_numbers"],
            "mythril_exit_code": my["exit_code"],
            "total_time_always": total_time,
            "total_time_gated": gated_time,
        }
        results.append(row)
        print()

    # ── Write CSV ─────────────────────────────────────────────────────────
    csv_path = os.path.join(OUTPUT_DIR, "mythril_profile_10.csv")
    with open(csv_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)

    # ── Write JSON ────────────────────────────────────────────────────────
    json_path = os.path.join(OUTPUT_DIR, "mythril_profile_10.json")
    with open(json_path, "w") as f:
        json.dump({"timestamp": datetime.now().isoformat(), "timeout": MYTHRIL_TIMEOUT,
                    "n_contracts": len(results), "results": results}, f, indent=2)

    # ── P2c Gate Table CSV ────────────────────────────────────────────────
    gate_csv = os.path.join(OUTPUT_DIR, "p2c_gate_table.csv")
    gate_fields = ["contract", "loc", "solc", "slither_time", "mythril_ran_gate",
                   "trigger_rule", "mythril_time", "total_time_gated"]
    with open(gate_csv, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=gate_fields)
        writer.writeheader()
        for r in results:
            row = {k: r[k] for k in gate_fields}
            if not r["mythril_ran_gate"]:
                row["mythril_time"] = ""
            writer.writerow(row)

    # ── Summary Block ─────────────────────────────────────────────────────
    N = len(results)
    mythril_times = [r["mythril_time"] for r in results]
    timeouts = sum(1 for r in results if r["mythril_timed_out"])
    crashes = sum(1 for r in results if r["mythril_crash"])
    non_fail = [r for r in results if not r["mythril_crash"]]
    with_lines = sum(1 for r in non_fail if r["mythril_has_lines"])
    with_lines_pct = (with_lines / len(non_fail) * 100) if non_fail else 0

    mean_t = sum(mythril_times) / N
    median_t = percentile(mythril_times, 50)
    p90_t = percentile(mythril_times, 90)
    max_t = max(mythril_times)

    sorted_by_time = sorted(results, key=lambda r: r["mythril_time"], reverse=True)

    triggered = sum(1 for r in results if r["mythril_ran_gate"])
    trigger_rate = triggered / N
    rule1_count = sum(1 for r in results if r["trigger_rule"] == "rule1")
    rule2_count = sum(1 for r in results if r["trigger_rule"] == "rule2")

    # Timeout freeze decision
    if p90_t <= 120:
        frozen_timeout = 180
    elif p90_t <= 200:
        frozen_timeout = 240
    else:
        frozen_timeout = 300

    # H3 viability
    if trigger_rate <= 0.30:
        h3_verdict = "VERY PLAUSIBLE"
    elif trigger_rate <= 0.45:
        h3_verdict = "UNCERTAIN — depends on Mythril runtime distribution"
    else:
        h3_verdict = "PROBABLY DEAD — negative-result finding"

    print(f"\n{'='*70}")
    print(f"MYTHRIL PROFILE SUMMARY — {N} contracts, timeout={MYTHRIL_TIMEOUT}s")
    print(f"{'='*70}")
    print(f"  N             = {N}")
    print(f"  Mean           = {mean_t:.1f}s")
    print(f"  Median         = {median_t:.1f}s")
    print(f"  P90            = {p90_t:.1f}s")
    print(f"  Max            = {max_t:.1f}s")
    print(f"  Timeouts       = {timeouts}/{N} ({timeouts/N*100:.0f}%)")
    print(f"  Crashes        = {crashes}/{N} ({crashes/N*100:.0f}%)")
    print(f"  % with lines   = {with_lines_pct:.0f}% (of {len(non_fail)} non-crash)")
    print(f"\n  Top 3 slowest:")
    for j, r in enumerate(sorted_by_time[:3], 1):
        print(f"    {j}. {r['contract']:25s} {r['mythril_time']:7.1f}s  solc={r['solc']}")

    print(f"\n{'='*70}")
    print(f"P2C GATE TRIGGER TABLE — {N} contracts")
    print(f"{'='*70}")
    print(f"  {'Contract':<25s} {'LoC':>4s} {'Solc':<7s} {'Sl_t':>5s} {'Gate':>5s} {'Rule':<6s} {'My_t':>6s} {'Total':>6s}")
    print(f"  {'-'*25} {'-'*4} {'-'*7} {'-'*5} {'-'*5} {'-'*6} {'-'*6} {'-'*6}")
    for r in results:
        my_t_str = f"{r['mythril_time']:5.1f}s" if r["mythril_ran_gate"] else "  —  "
        total_str = f"{r['total_time_gated']:5.1f}s"
        gate_str = "YES" if r["mythril_ran_gate"] else "NO"
        print(f"  {r['contract']:<25s} {r['loc']:>4d} {r['solc']:<7s} {r['slither_time']:>4.1f}s {gate_str:>5s} {r['trigger_rule']:<6s} {my_t_str:>6s} {total_str:>6s}")

    print(f"\n  Trigger rate   = {triggered}/{N} = {trigger_rate:.0%}")
    print(f"  Rule1 triggers = {rule1_count}/{N} ({rule1_count/N*100:.0f}%)")
    print(f"  Rule2 triggers = {rule2_count}/{N} ({rule2_count/N*100:.0f}%)")

    print(f"\n{'='*70}")
    print(f"DECISIONS")
    print(f"{'='*70}")
    print(f"  Timeout freeze = {frozen_timeout}s  (p90={p90_t:.1f}s)")
    print(f"  H3 viability   = {h3_verdict}  (trigger_rate={trigger_rate:.0%})")
    print(f"  Rule1 vs Rule2 = {rule1_count} vs {rule2_count}")
    if rule2_count > rule1_count:
        print(f"  ⚠ Rule2 dominates — severity/density gating may be too permissive")
    print(f"{'='*70}")
    print(f"\nArtifacts saved:")
    print(f"  {csv_path}")
    print(f"  {json_path}")
    print(f"  {gate_csv}")


if __name__ == "__main__":
    main()
