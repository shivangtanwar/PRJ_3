"""End-to-end pipeline: Slither → P2c gate → Mythril → unified report.

Implements the GuardChain 2-phase deterministic gating pipeline:
  Phase 1: Slither (fast, static)
  P2c Gate: Decide if Mythril is needed based on Slither findings
  Phase 2: Mythril (slow, symbolic) — only if gated in
  Output: Unified report with all artifacts

P2c Gating Rules (Eval Spec v4):
  Rule 1: Slither reports ≥1 CRITICAL/HIGH finding → run Mythril
  Rule 2: Slither reports ≥2 MEDIUM+ findings → run Mythril
  Otherwise: skip Mythril (fast path)

Usage:
    python -m guardchain.pipeline.runner --contract evaluation/benchmark/samples/reentrancy.sol \
        --timeout 180 --output artifacts/demo/
"""

import argparse
import json
import os
import re
import subprocess
import time
from dataclasses import asdict
from datetime import datetime
from enum import Enum
from pathlib import Path

import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from guardchain.core.models import (
    Finding, ToolName, UnifiedSeverity, LineRange, ScanResult
)
from guardchain.parsers.slither_parser import parse_slither_output
from guardchain.parsers.mythril_parser import parse_mythril_output


# ── Solc version detection ────────────────────────────────────────────────

SOLC_VERSION_MAP = {
    "0.8": "0.8.28",
    "0.7": "0.7.6",
    "0.6": "0.6.12",
}


def detect_solc_version(contract_path: str) -> str:
    """Detect required solc version from pragma solidity line."""
    try:
        with open(contract_path) as f:
            for line in f:
                m = re.search(r'pragma\s+solidity\s+[\^~>=<]*\s*(0\.\d+)', line)
                if m:
                    major_minor = m.group(1)
                    return SOLC_VERSION_MAP.get(major_minor, "0.8.28")
    except Exception:
        pass
    return "0.8.28"


# ── P2c Gating Logic ─────────────────────────────────────────────────────

CRITICAL_HIGH = {UnifiedSeverity.CRITICAL, UnifiedSeverity.HIGH}
MEDIUM_PLUS = {UnifiedSeverity.CRITICAL, UnifiedSeverity.HIGH, UnifiedSeverity.MEDIUM}


def p2c_gate(findings: list[Finding]) -> dict:
    """Evaluate P2c gating rules against Slither findings.
    
    Returns dict with:
        mythril_ran: bool — whether Mythril should run
        trigger_rule: str — "rule1" | "rule2" | "none"
        n_critical_high: int
        n_medium_plus: int
    """
    n_critical_high = sum(
        1 for f in findings if f.unified_severity in CRITICAL_HIGH
    )
    n_medium_plus = sum(
        1 for f in findings if f.unified_severity in MEDIUM_PLUS
    )
    
    result = {
        "mythril_ran": False,
        "trigger_rule": "none",
        "n_critical_high": n_critical_high,
        "n_medium_plus": n_medium_plus,
        "total_slither_findings": len(findings),
    }
    
    # Rule 1: ≥1 CRITICAL or HIGH
    if n_critical_high >= 1:
        result["mythril_ran"] = True
        result["trigger_rule"] = "rule1"
        return result
    
    # Rule 2: ≥2 MEDIUM+
    if n_medium_plus >= 2:
        result["mythril_ran"] = True
        result["trigger_rule"] = "rule2"
        return result
    
    return result


# ── Scanner Runners ───────────────────────────────────────────────────────

def run_slither(contract_path: str, solc_version: str, output_path: str) -> tuple[list[Finding], float, str]:
    """Run Slither in Docker and return (findings, elapsed_seconds, error)."""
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
        
        # Slither outputs JSON to stdout even on non-zero exit
        output = proc.stdout.strip()
        if output:
            with open(output_path, "w") as f:
                f.write(output)
            findings = parse_slither_output(output_path)
            return findings, elapsed, ""
        else:
            return [], elapsed, proc.stderr[:500] if proc.stderr else "No output"
    except subprocess.TimeoutExpired:
        elapsed = round(time.monotonic() - start, 2)
        return [], elapsed, "Timeout"
    except Exception as e:
        elapsed = round(time.monotonic() - start, 2)
        return [], elapsed, str(e)


def run_mythril(contract_path: str, solc_version: str, timeout: int,
                output_path: str) -> tuple[list[Finding], float, str]:
    """Run Mythril in Docker and return (findings, elapsed_seconds, error)."""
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
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout + 60)
        elapsed = round(time.monotonic() - start, 2)
        
        # Try stdout first, then stderr (Mythril outputs to stdout on exit 1)
        output = None
        for stream in (proc.stdout, proc.stderr):
            if stream and stream.strip():
                try:
                    json.loads(stream)
                    output = stream
                    break
                except (json.JSONDecodeError, ValueError):
                    continue
        
        if output:
            with open(output_path, "w") as f:
                f.write(output)
            findings = parse_mythril_output(output_path)
            return findings, elapsed, ""
        else:
            return [], elapsed, proc.stderr[:500] if proc.stderr else "No JSON output"
    except subprocess.TimeoutExpired:
        elapsed = round(time.monotonic() - start, 2)
        return [], elapsed, "Timeout"
    except Exception as e:
        elapsed = round(time.monotonic() - start, 2)
        return [], elapsed, str(e)


# ── Report Generation ─────────────────────────────────────────────────────

class EnumEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Enum):
            return obj.value
        return super().default(obj)


def finding_to_dict(f: Finding) -> dict:
    """Convert Finding to JSON-serializable dict."""
    return {
        "tool": f.tool.value,
        "swc_id": f.swc_id,
        "unified_severity": f.unified_severity.value,
        "file_path": f.file_path,
        "line_range": {"start": f.line_range.start, "end": f.line_range.end},
        "description": f.description,
        "raw_severity": f.raw_severity,
        "raw_confidence": f.raw_confidence,
    }


def generate_report(contract_path: str, solc_version: str,
                    slither_findings: list[Finding], slither_time: float,
                    mythril_findings: list[Finding], mythril_time: float,
                    gate_decision: dict, timeout: int,
                    output_dir: str):
    """Generate unified report JSON with all findings and metadata."""
    all_findings = slither_findings + mythril_findings
    
    # Group findings by SWC
    by_swc: dict[str, list] = {}
    for f in all_findings:
        by_swc.setdefault(f.swc_id, []).append(finding_to_dict(f))
    
    report = {
        "timestamp": datetime.now().isoformat(),
        "contract": os.path.basename(contract_path),
        "contract_path": contract_path,
        "solc_version": solc_version,
        "timeout_setting": timeout,
        "pipeline": {
            "slither": {
                "ran": True,
                "elapsed_seconds": slither_time,
                "num_findings": len(slither_findings),
            },
            "p2c_gate": gate_decision,
            "mythril": {
                "ran": gate_decision["mythril_ran"],
                "elapsed_seconds": mythril_time if gate_decision["mythril_ran"] else 0,
                "num_findings": len(mythril_findings),
            },
        },
        "summary": {
            "total_findings": len(all_findings),
            "unique_swc_ids": sorted(by_swc.keys()),
            "by_severity": {
                sev.value: sum(1 for f in all_findings if f.unified_severity == sev)
                for sev in UnifiedSeverity
            },
        },
        "findings_by_swc": by_swc,
        "all_findings": [finding_to_dict(f) for f in all_findings],
        "metadata": {
            "tool_versions": {
                "slither": "0.10.4",
                "mythril": "0.24.8" if gate_decision["mythril_ran"] else "skipped",
            },
            "solc_version": solc_version,
            "mythril_timeout": timeout,
            "hard_cap": 300,
        },
    }
    
    # Write report
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    
    report_path = out_path / "unified_report.json"
    with open(report_path, "w") as f:
        json.dump(report, f, indent=2, cls=EnumEncoder)
    
    # Write normalized findings
    findings_path = out_path / "findings.json"
    with open(findings_path, "w") as f:
        json.dump([finding_to_dict(f) for f in all_findings], f, indent=2, cls=EnumEncoder)
    
    print(f"\n{'='*60}")
    print(f"UNIFIED REPORT: {os.path.basename(contract_path)}")
    print(f"{'='*60}")
    print(f"  Slither:   {len(slither_findings)} findings in {slither_time}s")
    print(f"  P2c gate:  mythril_ran={gate_decision['mythril_ran']}  "
          f"trigger={gate_decision['trigger_rule']}")
    if gate_decision["mythril_ran"]:
        print(f"  Mythril:   {len(mythril_findings)} findings in {mythril_time}s")
    else:
        print(f"  Mythril:   SKIPPED (fast path)")
    print(f"\n  Total findings:  {len(all_findings)}")
    print(f"  Unique SWCs:     {', '.join(sorted(by_swc.keys()))}")
    for sev in UnifiedSeverity:
        count = sum(1 for f in all_findings if f.unified_severity == sev)
        if count > 0:
            print(f"    {sev.value}: {count}")
    print(f"\n  Artifacts saved to: {out_path}/")
    print(f"    unified_report.json")
    print(f"    findings.json")
    print(f"    slither_raw.json")
    if gate_decision["mythril_ran"]:
        print(f"    mythril_raw.json")
    print(f"{'='*60}")
    
    return report


# ── Main ──────────────────────────────────────────────────────────────────

def run_pipeline(contract_path: str, timeout: int, output_dir: str):
    """Run the full pipeline on a single contract."""
    solc_version = detect_solc_version(contract_path)
    
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    
    contract_name = os.path.basename(contract_path)
    print(f"Pipeline: {contract_name} (solc {solc_version})")
    
    # Phase 1: Slither
    print(f"\n[Phase 1] Slither...", end=" ", flush=True)
    slither_output = str(out / "slither_raw.json")
    slither_findings, slither_time, slither_err = run_slither(
        contract_path, solc_version, slither_output
    )
    if slither_err:
        print(f"ERROR: {slither_err}")
    else:
        print(f"✓ {len(slither_findings)} findings in {slither_time}s")
    
    # P2c Gate
    gate_decision = p2c_gate(slither_findings)
    print(f"[P2c Gate] mythril_ran={gate_decision['mythril_ran']}  "
          f"trigger={gate_decision['trigger_rule']}  "
          f"(CRIT/HIGH={gate_decision['n_critical_high']}, "
          f"MED+={gate_decision['n_medium_plus']})")
    
    # Phase 2: Mythril (conditional)
    mythril_findings = []
    mythril_time = 0.0
    if gate_decision["mythril_ran"]:
        print(f"[Phase 2] Mythril (timeout={timeout}s)...", end=" ", flush=True)
        mythril_output = str(out / "mythril_raw.json")
        mythril_findings, mythril_time, mythril_err = run_mythril(
            contract_path, solc_version, timeout, mythril_output
        )
        if mythril_err:
            print(f"ERROR: {mythril_err}")
        else:
            print(f"✓ {len(mythril_findings)} findings in {mythril_time}s")
    else:
        print(f"[Phase 2] Mythril SKIPPED (fast path)")
    
    # Generate report
    report = generate_report(
        contract_path, solc_version,
        slither_findings, slither_time,
        mythril_findings, mythril_time,
        gate_decision, timeout, output_dir
    )
    
    return report


def main():
    parser = argparse.ArgumentParser(
        description="GuardChain end-to-end pipeline: Slither → P2c gate → Mythril → report"
    )
    parser.add_argument("--contract", required=True,
                        help="Path to .sol file")
    parser.add_argument("--timeout", type=int, default=180,
                        help="Mythril execution timeout in seconds (default: 180)")
    parser.add_argument("--output", default="artifacts/demo",
                        help="Output directory for artifacts")
    args = parser.parse_args()
    
    run_pipeline(args.contract, args.timeout, args.output)


if __name__ == "__main__":
    main()
