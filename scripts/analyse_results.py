#!/usr/bin/env python3
"""
JMeter Results Analyser
Parses JMeter CSV results and generates an SLA compliance report
with summary statistics, percentile analysis, and pass/fail verdicts.

Author: Sai Sharanya Rangineni
"""

import csv
import sys
import json
from datetime import datetime
from collections import defaultdict

# Force UTF-8 output so Unicode box/emoji chars render on Windows
sys.stdout.reconfigure(encoding="utf-8")


# SLA thresholds (milliseconds)
SLA_CONFIG = {
    "response_time_p95": 2000,
    "response_time_p99": 3000,
    "error_rate_max": 1.0,       # percentage
    "throughput_min": 5.0,       # requests per second
}


def parse_results(csv_path: str) -> list[dict]:
    """Parse JMeter CSV results file into a list of dictionaries."""
    results = []
    with open(csv_path, "r") as f:
        reader = csv.DictReader(f)
        for row in reader:
            results.append({
                "timestamp": int(row.get("timeStamp", 0)),
                "elapsed": int(row.get("elapsed", 0)),
                "label": row.get("label", ""),
                "response_code": row.get("responseCode", ""),
                "success": row.get("success", "").lower() == "true",
                "bytes": int(row.get("bytes", 0)),
                "thread_name": row.get("threadName", ""),
                "latency": int(row.get("Latency", 0)),
                "connect": int(row.get("Connect", 0)),
            })
    return results


def calculate_percentile(values: list[int], percentile: float) -> float:
    """Calculate a given percentile from a sorted list of values."""
    if not values:
        return 0
    sorted_vals = sorted(values)
    index = int(len(sorted_vals) * percentile / 100)
    return sorted_vals[min(index, len(sorted_vals) - 1)]


def analyse(results: list[dict]) -> dict:
    """Analyse JMeter results and produce summary statistics per endpoint."""
    by_label = defaultdict(list)
    for r in results:
        by_label[r["label"]].append(r)

    analysis = {}
    for label, entries in by_label.items():
        times = [e["elapsed"] for e in entries]
        errors = [e for e in entries if not e["success"]]
        total = len(entries)

        # Time range for throughput calculation
        timestamps = [e["timestamp"] for e in entries]
        duration_sec = (max(timestamps) - min(timestamps)) / 1000 if len(timestamps) > 1 else 1

        analysis[label] = {
            "total_requests": total,
            "successful": total - len(errors),
            "failed": len(errors),
            "error_rate": round(len(errors) / total * 100, 2) if total else 0,
            "avg_response_ms": round(sum(times) / total, 1) if total else 0,
            "min_response_ms": min(times) if times else 0,
            "max_response_ms": max(times) if times else 0,
            "p50_ms": calculate_percentile(times, 50),
            "p90_ms": calculate_percentile(times, 90),
            "p95_ms": calculate_percentile(times, 95),
            "p99_ms": calculate_percentile(times, 99),
            "throughput_rps": round(total / duration_sec, 2) if duration_sec > 0 else 0,
        }

    return analysis


def check_sla(analysis: dict) -> dict:
    """Check each endpoint against SLA thresholds and return verdicts."""
    verdicts = {}
    for label, stats in analysis.items():
        checks = {
            "p95_under_threshold": stats["p95_ms"] <= SLA_CONFIG["response_time_p95"],
            "p99_under_threshold": stats["p99_ms"] <= SLA_CONFIG["response_time_p99"],
            "error_rate_acceptable": stats["error_rate"] <= SLA_CONFIG["error_rate_max"],
            "throughput_sufficient": stats["throughput_rps"] >= SLA_CONFIG["throughput_min"],
        }
        verdicts[label] = {
            "checks": checks,
            "overall": all(checks.values()),
            "status": "PASS" if all(checks.values()) else "FAIL",
        }
    return verdicts


def print_report(analysis: dict, verdicts: dict):
    """Print a formatted SLA compliance report to stdout."""
    print("=" * 72)
    print("  PERFORMANCE TEST RESULTS - SLA COMPLIANCE REPORT")
    print(f"  Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 72)

    for label in analysis:
        stats = analysis[label]
        verdict = verdicts[label]

        print(f"\n  Endpoint: {label}")
        print(f"  {'─' * 60}")
        print(f"  Total Requests:    {stats['total_requests']}")
        print(f"  Successful:        {stats['successful']}")
        print(f"  Failed:            {stats['failed']}")
        print(f"  Error Rate:        {stats['error_rate']}%")
        print(f"  Throughput:        {stats['throughput_rps']} req/s")
        print(f"  Avg Response:      {stats['avg_response_ms']} ms")
        print(f"  Min / Max:         {stats['min_response_ms']} / {stats['max_response_ms']} ms")
        print(f"  P50 / P90:         {stats['p50_ms']} / {stats['p90_ms']} ms")
        print(f"  P95 / P99:         {stats['p95_ms']} / {stats['p99_ms']} ms")
        print(f"  SLA Status:        {'✅ PASS' if verdict['overall'] else '❌ FAIL'}")

        if not verdict["overall"]:
            failed_checks = [k for k, v in verdict["checks"].items() if not v]
            for fc in failed_checks:
                print(f"    ⚠ Failed: {fc}")

    # Overall summary
    total_pass = sum(1 for v in verdicts.values() if v["overall"])
    total_fail = len(verdicts) - total_pass

    print(f"\n{'=' * 72}")
    print(f"  SUMMARY: {total_pass} PASSED | {total_fail} FAILED | {len(verdicts)} TOTAL")
    overall = "✅ ALL SLAs MET" if total_fail == 0 else "❌ SLA VIOLATIONS DETECTED"
    print(f"  OVERALL: {overall}")
    print(f"{'=' * 72}\n")


def save_json_report(analysis: dict, verdicts: dict, output_path: str):
    """Save analysis and SLA verdicts as a JSON report."""
    report = {
        "generated_at": datetime.now().isoformat(),
        "sla_config": SLA_CONFIG,
        "endpoints": {},
    }
    for label in analysis:
        report["endpoints"][label] = {
            **analysis[label],
            "sla_verdict": verdicts[label],
        }
    with open(output_path, "w") as f:
        json.dump(report, f, indent=2)
    print(f"  JSON report saved to: {output_path}")


if __name__ == "__main__":
    csv_path = sys.argv[1] if len(sys.argv) > 1 else "reports/results.csv"
    json_output = sys.argv[2] if len(sys.argv) > 2 else "reports/sla-report.json"

    print(f"\n  Reading results from: {csv_path}\n")
    results = parse_results(csv_path)

    if not results:
        print("  No results found. Run JMeter tests first.")
        sys.exit(1)

    analysis = analyse(results)
    verdicts = check_sla(analysis)
    print_report(analysis, verdicts)
    save_json_report(analysis, verdicts, json_output)

    # Exit with error code if any SLA violations
    if any(not v["overall"] for v in verdicts.values()):
        sys.exit(1)
