#!/bin/bash
# =============================================================
# JMeter Performance Test Runner
# Runs the test plan and generates HTML + custom SLA reports
# =============================================================

set -e

JMETER_HOME="${JMETER_HOME:-/opt/apache-jmeter}"
TEST_PLAN="test-plans/reqres-performance-test.jmx"
RESULTS_DIR="reports"
RESULTS_CSV="$RESULTS_DIR/results.csv"
HTML_REPORT="$RESULTS_DIR/html-dashboard"

echo ""
echo "=============================================="
echo "  JMeter Performance Test Runner"
echo "  $(date '+%Y-%m-%d %H:%M:%S')"
echo "=============================================="

# Clean previous results
echo "  Cleaning previous results..."
rm -rf "$RESULTS_DIR"
mkdir -p "$RESULTS_DIR"

# Run JMeter in non-GUI mode
echo "  Running JMeter test plan..."
echo "  Test Plan: $TEST_PLAN"
echo ""

$JMETER_HOME/bin/jmeter \
    -n \
    -t "$TEST_PLAN" \
    -l "$RESULTS_CSV" \
    -e \
    -o "$HTML_REPORT" \
    -Jjmeter.save.saveservice.output_format=csv

echo ""
echo "  JMeter execution complete."

# Run Python SLA analysis
echo ""
echo "  Running SLA analysis..."
python3 scripts/analyse_results.py "$RESULTS_CSV" "$RESULTS_DIR/sla-report.json"

echo ""
echo "  Reports generated:"
echo "    HTML Dashboard: $HTML_REPORT/index.html"
echo "    CSV Results:    $RESULTS_CSV"
echo "    SLA Report:     $RESULTS_DIR/sla-report.json"
echo ""
