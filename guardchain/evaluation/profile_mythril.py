"""Mythril profiling runner for Week 1.

Runs Mythril on a set of contracts and records:
- Wall-clock time per contract
- Whether it timed out
- Whether output included line numbers
- Exit code / crash info
- Solver settings used

Outputs: artifacts/profiling/mythril_profile.json + mythril_profile.csv

Usage:
    python -m guardchain.evaluation.profile_mythril \
        --contracts evaluation/benchmark/positive/ \
        --timeout 300 \
        --output artifacts/profiling/
"""

import argparse
import csv
import json
import os
import subprocess
import time
from pathlib import Path
from datetime import datetime


MYTHRIL_DOCKER_IMAGE = "scanners-mythril"

# Map pragma major.minor to installed solc version
SOLC_VERSION_MAP = {
    "0.8": "0.8.28",
    "0.7": "0.7.6",
    "0.6": "0.6.12",
}


def detect_solc_version(contract_path: str) -> str:
    """Detect required solc version from pragma solidity line."""
    import re
    try:
        with open(contract_path) as f:
            for line in f:
                m = re.search(r'pragma\s+solidity\s+[\^~>=<]*\s*(0\.\d+)', line)
                if m:
                    major_minor = m.group(1)  # e.g. "0.8", "0.7"
                    return SOLC_VERSION_MAP.get(major_minor, "0.8.28")
    except Exception:
        pass
    return "0.8.28"  # default


def profile_contract(contract_path: str, timeout: int,
                     docker_image: str = MYTHRIL_DOCKER_IMAGE) -> dict:
    """Run Mythril on a single contract and record profiling data."""
    abs_path = os.path.abspath(contract_path)
    contract_dir = os.path.dirname(abs_path)
    contract_name = os.path.basename(abs_path)
    solc_version = detect_solc_version(abs_path)

    result = {
        "contract": contract_name,
        "contract_path": contract_path,
        "timeout_setting": timeout,
        "solc_version": solc_version,
        "wall_clock_seconds": 0.0,
        "timed_out": False,
        "exit_code": -1,
        "has_line_numbers": False,
        "num_issues": 0,
        "crash": False,
        "error_message": "",
        "solver": "z3",  # Mythril default
    }

    cmd = [
        "docker", "run", "--rm",
        "-e", f"SOLC_VERSION={solc_version}",
        "-v", f"{contract_dir}:/contracts:ro",
        docker_image,
        "analyze", f"/contracts/{contract_name}",
        "--execution-timeout", str(timeout),
        "-o", "json",
        "--solver-timeout", "30000",
    ]

    start = time.monotonic()
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout + 60,  # Extra buffer for Docker overhead
        )
        elapsed = time.monotonic() - start
        result["wall_clock_seconds"] = round(elapsed, 2)
        result["exit_code"] = proc.returncode

        if proc.returncode == 0:
            try:
                output = json.loads(proc.stdout)
                issues = output.get("issues", [])
                result["num_issues"] = len(issues)
                result["has_line_numbers"] = any(
                    issue.get("lineno", 0) > 0 for issue in issues
                )
            except json.JSONDecodeError:
                result["crash"] = True
                result["error_message"] = "Invalid JSON output"
        else:
            # Mythril returns exit code 1 when it finds vulnerabilities.
            # This is NOT a crash — try to parse JSON from stdout or stderr.
            parsed = False
            for stream in (proc.stdout, proc.stderr):
                if not stream or not stream.strip():
                    continue
                try:
                    output = json.loads(stream)
                    issues = output.get("issues", [])
                    result["num_issues"] = len(issues)
                    result["has_line_numbers"] = any(
                        issue.get("lineno", 0) > 0 for issue in issues
                    )
                    parsed = True
                    break
                except (json.JSONDecodeError, ValueError):
                    continue

            if not parsed:
                result["crash"] = True
                result["error_message"] = (
                    proc.stderr[:500] if proc.stderr
                    else f"Exit code {proc.returncode}, no valid JSON"
                )

    except subprocess.TimeoutExpired:
        elapsed = time.monotonic() - start
        result["wall_clock_seconds"] = round(elapsed, 2)
        result["timed_out"] = True
        result["error_message"] = f"Timed out after {timeout}s"

    except Exception as e:
        elapsed = time.monotonic() - start
        result["wall_clock_seconds"] = round(elapsed, 2)
        result["crash"] = True
        result["error_message"] = str(e)

    return result


def run_profiling(contracts_dir: str, timeout: int,
                  output_dir: str) -> list[dict]:
    """Profile all .sol files in a directory."""
    contracts_path = Path(contracts_dir)
    sol_files = sorted(contracts_path.glob("**/*.sol"))

    if not sol_files:
        print(f"No .sol files found in {contracts_dir}")
        return []

    print(f"Profiling {len(sol_files)} contracts with {timeout}s timeout...")
    results = []

    for i, sol_file in enumerate(sol_files, 1):
        print(f"[{i}/{len(sol_files)}] {sol_file.name}... ", end="", flush=True)
        result = profile_contract(str(sol_file), timeout)
        results.append(result)

        status = "✓" if not result["crash"] and not result["timed_out"] else "✗"
        print(f"{status} {result['wall_clock_seconds']}s "
              f"({result['num_issues']} issues)")

    return results


def write_results(results: list[dict], output_dir: str):
    """Write profiling results to JSON and CSV."""
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    # JSON (full detail)
    json_path = out_path / "mythril_profile.json"
    with open(json_path, "w") as f:
        json.dump({
            "timestamp": datetime.now().isoformat(),
            "n_contracts": len(results),
            "results": results,
            "summary": compute_summary(results),
        }, f, indent=2)

    # CSV (for quick inspection)
    csv_path = out_path / "mythril_profile.csv"
    if results:
        fieldnames = list(results[0].keys())
        with open(csv_path, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(results)

    print(f"\nResults written to:")
    print(f"  JSON: {json_path}")
    print(f"  CSV:  {csv_path}")


def compute_summary(results: list[dict]) -> dict:
    """Compute summary statistics for the profiling run."""
    if not results:
        return {}

    times = [r["wall_clock_seconds"] for r in results
             if not r["crash"] and not r["timed_out"]]
    crashes = [r for r in results if r["crash"]]
    timeouts = [r for r in results if r["timed_out"]]
    with_lines = [r for r in results if r["has_line_numbers"]]

    summary = {
        "total_contracts": len(results),
        "successful": len(times),
        "crashed": len(crashes),
        "timed_out": len(timeouts),
        "has_line_numbers": len(with_lines),
        "pct_with_line_numbers": f"{len(with_lines)/max(len(results),1)*100:.1f}%",
    }

    if times:
        sorted_times = sorted(times)
        summary.update({
            "mean_seconds": round(sum(times) / len(times), 2),
            "median_seconds": round(sorted_times[len(sorted_times) // 2], 2),
            "p90_seconds": round(sorted_times[int(len(sorted_times) * 0.9)], 2),
            "min_seconds": round(min(times), 2),
            "max_seconds": round(max(times), 2),
        })

    return summary


def print_summary_table(results: list[dict]):
    """Print a human-readable summary table."""
    summary = compute_summary(results)

    print("\n" + "=" * 60)
    print("MYTHRIL PROFILING SUMMARY")
    print("=" * 60)
    print(f"  Contracts profiled:  {summary.get('total_contracts', 0)}")
    print(f"  Successful:          {summary.get('successful', 0)}")
    print(f"  Crashed:             {summary.get('crashed', 0)}")
    print(f"  Timed out:           {summary.get('timed_out', 0)}")
    print(f"  With line numbers:   {summary.get('has_line_numbers', 0)} "
          f"({summary.get('pct_with_line_numbers', 'N/A')})")

    if summary.get("mean_seconds"):
        print(f"\n  Mean time:           {summary['mean_seconds']}s")
        print(f"  Median time:         {summary['median_seconds']}s")
        print(f"  P90 time:            {summary['p90_seconds']}s")
        print(f"  Min / Max:           {summary['min_seconds']}s / "
              f"{summary['max_seconds']}s")

    print("=" * 60)

    # H3 feasibility check
    if summary.get("mean_seconds") and summary["mean_seconds"] > 1200:
        print("\n⚠️  ALERT: Mean Mythril runtime > 20 min.")
        print("   H3 thresholds may need adjustment.")
        print("   Consider lowering --execution-timeout.")


def main():
    parser = argparse.ArgumentParser(
        description="Profile Mythril runtime on benchmark contracts"
    )
    parser.add_argument("--contracts", required=True,
                        help="Directory containing .sol files")
    parser.add_argument("--timeout", type=int, default=300,
                        help="Mythril execution timeout in seconds (default: 300)")
    parser.add_argument("--output", default="artifacts/profiling",
                        help="Output directory for results")
    args = parser.parse_args()

    results = run_profiling(args.contracts, args.timeout, args.output)

    if results:
        write_results(results, args.output)
        print_summary_table(results)


if __name__ == "__main__":
    main()
