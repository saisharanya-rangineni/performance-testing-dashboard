# ⚡ Performance Testing Dashboard

[![Performance Tests](https://github.com/saisharanya-rangineni/performance-testing-dashboard/actions/workflows/performance-tests.yml/badge.svg)](https://github.com/saisharanya-rangineni/performance-testing-dashboard/actions/workflows/performance-tests.yml)
![JMeter](https://img.shields.io/badge/JMeter_5.6-D22128?logo=apachejmeter&logoColor=white)
![Python](https://img.shields.io/badge/Python_3.11-3776AB?logo=python&logoColor=white)
![Shell](https://img.shields.io/badge/Bash-4EAA25?logo=gnubash&logoColor=white)

A complete performance testing solution built with **Apache JMeter**, featuring smoke and load test profiles, SLA threshold validation, automated HTML dashboards, and a custom **Python-based SLA compliance analyser** with CI/CD integration via GitHub Actions.

> **Note:** This project is built for portfolio and demonstration purposes only. No proprietary or company-related information, code, or projects have been used. All tests run against the publicly available [ReqRes API](https://reqres.in/).

---

## 🏗️ Architecture

```
performance-testing-dashboard/
├── test-plans/                         # JMeter test plans
│   └── reqres-performance-test.jmx     # Smoke + Load test scenarios
├── scripts/
│   ├── run-tests.sh                    # Test execution runner
│   └── analyse_results.py             # Python SLA compliance analyser
├── reports/                            # Generated reports (gitignored)
│   ├── html-dashboard/                 # JMeter HTML dashboard
│   ├── results.csv                     # Raw JMeter results
│   └── sla-report.json                 # SLA compliance report
├── .github/workflows/                  # CI/CD pipeline
│   └── performance-tests.yml
└── README.md
```

## ✨ Key Features

| Feature | Description |
|---|---|
| **Smoke Test Profile** | 5 concurrent users, 30s duration for baseline metrics |
| **Load Test Profile** | 25 concurrent users, 60s duration simulating peak traffic |
| **SLA Assertions** | In-test response time thresholds (2s smoke, 3s load) |
| **Python SLA Analyser** | Custom script calculating P50/P90/P95/P99 percentiles |
| **SLA Compliance Report** | Automated PASS/FAIL verdicts against configurable thresholds |
| **HTML Dashboard** | JMeter's built-in interactive dashboard with charts |
| **JSON Reports** | Machine-readable results for trend analysis |
| **CI/CD Pipeline** | GitHub Actions with artifact uploads for all reports |
| **Multi-Endpoint** | Tests GET (list, single), POST (create) endpoints |

## 🚀 Getting Started

### Prerequisites

| Tool | Version | Download |
|---|---|---|
| Java | 17+ | [Adoptium](https://adoptium.net/) |
| Apache JMeter | 5.6+ | [jmeter.apache.org](https://jmeter.apache.org/download_jmeter.cgi) |
| Python | 3.9+ | [python.org](https://www.python.org/downloads/) |
| ReqRes API Key | Free | [app.reqres.in/api-keys](https://app.reqres.in/api-keys) |

> **API Key:** ReqRes now requires a free API key. Sign up at [app.reqres.in/api-keys](https://app.reqres.in/api-keys) and copy your key. The test plan reads it from the `API_KEY` variable (see step 2 below).

### Installation

```bash
# Clone the repository
git clone https://github.com/saisharanya-rangineni/performance-testing-dashboard.git
cd performance-testing-dashboard
```

### Running Tests — Windows (PowerShell)

**Step 1 — Verify Java is installed**
```powershell
java -version
```

**Step 2 — Set your ReqRes API key in the test plan**

Open [test-plans/reqres-performance-test.jmx](test-plans/reqres-performance-test.jmx) and replace `YOUR_API_KEY_HERE` with your key in the `API_KEY` variable, or pass it at runtime (Step 3).

**Step 3 — Run JMeter**
```powershell
# Clean previous reports
Remove-Item -Recurse -Force reports -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force -Path reports | Out-Null

# Run JMeter (replace YOUR_API_KEY with your key if not set in the .jmx)
& "C:\Program Files\apache-jmeter-5.6.3\bin\jmeter.bat" `
  -n `
  -t "test-plans/reqres-performance-test.jmx" `
  -l "reports/results.csv" `
  -e `
  -o "reports/html-dashboard" `
  -Jjmeter.save.saveservice.output_format=csv
```

**Step 4 — Run SLA analysis**
```powershell
python scripts/analyse_results.py reports/results.csv reports/sla-report.json
```

**Step 5 — Open the HTML dashboard**
```powershell
Start-Process "reports/html-dashboard/index.html"
```

---

### Running Tests — Linux / macOS (Bash)

```bash
# Set JMeter path if not at /opt/apache-jmeter
export JMETER_HOME=/path/to/apache-jmeter

# Run the full test suite
chmod +x scripts/run-tests.sh
bash scripts/run-tests.sh
```

> The bash script expects `API_KEY` to be pre-set in the `.jmx` file, or pass `-JAPI_KEY=your_key` to the JMeter command inside `run-tests.sh`.

### Viewing Reports

| Report | Location |
|---|---|
| HTML Dashboard | `reports/html-dashboard/index.html` |
| Raw CSV Results | `reports/results.csv` |
| SLA JSON Report | `reports/sla-report.json` |

## 🧪 Test Scenarios

### Smoke Test (Baseline)
| Parameter | Value |
|---|---|
| Concurrent Users | 5 |
| Ramp-Up | 5 seconds |
| Duration | 30 seconds |
| SLA Threshold | < 2000ms |
| Endpoints | GET List Users, GET Single User, POST Create User |

### Load Test (Peak Traffic)
| Parameter | Value |
|---|---|
| Concurrent Users | 25 |
| Ramp-Up | 30 seconds |
| Duration | 60 seconds |
| SLA Threshold | < 3000ms |
| Start Delay | 35s (after smoke completes) |
| Endpoints | GET List Users |

## 📊 SLA Configuration

The Python analyser checks results against these thresholds:

| Metric | Threshold | Description |
|---|---|---|
| P95 Response Time | ≤ 2000ms | 95th percentile must be under 2 seconds |
| P99 Response Time | ≤ 3000ms | 99th percentile must be under 3 seconds |
| Error Rate | ≤ 1.0% | Maximum acceptable error rate |
| Throughput | ≥ 5 req/s | Minimum sustained throughput |

### Sample SLA Report Output

```
========================================================================
  PERFORMANCE TEST RESULTS - SLA COMPLIANCE REPORT
  Generated: 2026-04-28 23:34:15
========================================================================

  Endpoint: GET List Users
  ────────────────────────────────────────────────────────────────
  Total Requests:    113
  Successful:        113
  Failed:            0
  Error Rate:        0.0%
  Throughput:        3.79 req/s
  Avg Response:      349.6 ms
  Min / Max:         111 / 1107 ms
  P50 / P90:         336 / 373 ms
  P95 / P99:         728 / 992 ms
  SLA Status:        ✅ PASS (response times)

  Endpoint: GET List Users - Load
  ────────────────────────────────────────────────────────────────
  Total Requests:    1399
  Successful:        1307
  Failed:            92
  Error Rate:        6.58%
  Throughput:        23.33 req/s
  Avg Response:      841.3 ms
  Min / Max:         108 / 21387 ms
  P50 / P90:         346 / 1526 ms
  P95 / P99:         3353 / 7341 ms
  SLA Status:        ❌ FAIL (P95/P99 breached under 25-user peak load)

========================================================================
  SUMMARY: 0 PASSED | 4 FAILED | 4 TOTAL
  OVERALL: ❌ SLA VIOLATIONS DETECTED
========================================================================
```

> **Note:** SLA failures under peak load are expected with the free ReqRes tier — the API rate-limits under high concurrency. Smoke test endpoints (5 users) consistently pass response time SLAs.

## ⚙️ CI/CD Pipeline

The GitHub Actions workflow:

1. Installs JMeter 5.6.3 and Python 3.11
2. Runs the full test plan (smoke + load)
3. Generates JMeter HTML dashboard
4. Runs Python SLA compliance analysis
5. Uploads all reports as artifacts (30-day retention)
6. Fails the pipeline if SLA violations are detected

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Apache JMeter 5.6 | Load and performance testing |
| Python 3.11 | Custom SLA analysis and reporting |
| Bash | Test execution orchestration |
| GitHub Actions | CI/CD pipeline |
| JMeter HTML Dashboard | Visual performance metrics |

## 📝 License

This project is licensed under the MIT License.

---

**Author:** [Sai Sharanya Rangineni](https://saisharanya-rangineni.github.io/) | [LinkedIn](https://www.linkedin.com/in/sai-sharanya-r-27b003257/)
