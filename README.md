# ☁️ Cloud Infrastructure Observability Dashboard

A Python-based cloud monitoring and observability system that scrapes infrastructure metrics, evaluates them against SLO thresholds, fires severity-based alerts, and renders a Grafana-inspired HTML dashboard with live sparkline charts.

Built as part of academic projects at RNSIT Bengaluru, with real AWS CloudWatch and Azure Monitor integration stubs ready for production use.

---

## Features

- **Prometheus-style metric collection** — scrapes CPU, memory, latency, availability, error rate, and RPS per service
- **SLO/SLI tracking** — monitors availability % against defined service level objectives
- **Threshold-based alerting** — CRITICAL / WARNING alerts with configurable thresholds (like Grafana alert rules)
- **SQLite time-series storage** — persists all metric snapshots for trend analysis and post-incident review
- **Live HTML dashboard** — Grafana-inspired dark dashboard with SVG sparklines, auto-refreshes every 30s
- **AWS & Azure stubs** — ready-to-plug integration points for real cloud SDKs (boto3, azure-monitor-query)

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.8+ |
| Storage | SQLite (time-series schema) |
| Alerting | Custom threshold engine |
| Dashboard | HTML + CSS + SVG (zero frontend deps) |
| Cloud Stubs | AWS CloudWatch (boto3), Azure Monitor |

---

## Project Structure

```
cloud-metrics-dashboard/
├── main.py                  # Entry point
├── src/
│   ├── collector.py         # Metric scraper (simulated + real cloud stubs)
│   ├── alerter.py           # SLO threshold alert engine
│   ├── db.py                # SQLite time-series database
│   └── dashboard.py         # HTML dashboard generator
├── data/                    # SQLite DB stored here
├── reports/                 # Generated HTML dashboards
└── requirements.txt
```

---

## Quick Start

```bash
# Clone the repo
git clone https://github.com/arunsomashekar7/cloud-metrics-dashboard.git
cd cloud-metrics-dashboard

# No external dependencies — uses Python stdlib only
# Run simulation and open dashboard in browser
python main.py

# Live continuous collection mode (polls every 10s)
python main.py --collect

# Regenerate dashboard from existing DB
python main.py --dashboard
```

---

## Alert Thresholds (configurable in `src/alerter.py`)

| Metric | Warning | Critical |
|---|---|---|
| CPU % | > 70% | > 90% |
| Memory % | > 75% | > 90% |
| Latency (ms) | > 300ms | > 800ms |
| Error Count | > 10 | > 50 |
| Availability % | < 99% | < 95% |
| Requests/sec | > 1000 | > 1500 |

---

## Connecting Real Cloud Sources

**AWS CloudWatch (boto3):**
```python
pip install boto3
# Configure credentials: aws configure
# Then update src/collector.py → fetch_aws_cloudwatch()
```

**Azure Monitor:**
```python
pip install azure-monitor-query azure-identity
# Configure: az login
# Then update src/collector.py → fetch_azure_monitor()
```

---

## Sample Output

```
============================================================
   CLOUD METRICS DASHBOARD — Arun S
============================================================
[*] Simulating cloud metric collection (6 polling rounds)...

    Round 1/6 — scraping metrics...
  [CRITICAL] 2026-04-24 10:05:12 | web-server-01 | cpu_percent = 93.2 (exceeds critical threshold 90)
  [WARNING]  2026-04-24 10:05:12 | db-primary | latency_ms = 412.5 (exceeds warning threshold 300)

[*] Collected 180 metric data points.
[*] Alerts triggered: 7
[*] Dashboard saved → reports/dashboard_20260424_100514.html
```

---

## Author

**Arun S** — Cybersecurity Undergraduate, RNSIT Bengaluru  
[linkedin.com/in/arunsomashekar7](https://linkedin.com/in/arunsomashekar7) | [github.com/arunsomashekar7](https://github.com/arunsomashekar7)
