"""
Cloud Infrastructure Observability Dashboard
=============================================
Collects cloud resource metrics (real or simulated), stores them in SQLite,
detects availability/performance anomalies, and serves an HTML dashboard.

Usage:
    python main.py              # Simulate cloud metrics + open dashboard
    python main.py --collect    # Run continuous metric collection (Ctrl+C to stop)
    python main.py --dashboard  # Regenerate dashboard from existing DB
"""

import argparse
import time
import webbrowser
import os
from src.collector import MetricCollector
from src.db import MetricsDB
from src.alerter import AlertEngine
from src.dashboard import generate_dashboard


def run_simulation(db, alerter, rounds=6):
    collector = MetricCollector()
    print("\n[*] Simulating cloud metric collection (6 polling rounds)...\n")
    for i in range(rounds):
        print(f"    Round {i+1}/{rounds} — scraping metrics...")
        metrics = collector.collect()
        for m in metrics:
            db.insert_metric(m)
            alerter.evaluate(m)
        time.sleep(0.5)
    print(f"\n[*] Collected {db.count()} metric data points.")
    print(f"[*] Alerts triggered: {alerter.alert_count}")


def run_live(db, alerter, interval=10):
    collector = MetricCollector()
    print(f"\n[*] Live collection mode — polling every {interval}s (Ctrl+C to stop)\n")
    try:
        while True:
            metrics = collector.collect()
            for m in metrics:
                db.insert_metric(m)
                alerter.evaluate(m)
            time.sleep(interval)
    except KeyboardInterrupt:
        print("\n[*] Collection stopped.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Cloud Metrics Observability Dashboard")
    parser.add_argument("--collect", action="store_true", help="Live continuous collection")
    parser.add_argument("--dashboard", action="store_true", help="Only regenerate dashboard")
    args = parser.parse_args()

    print("\n" + "="*60)
    print("   CLOUD METRICS DASHBOARD — Arun S (github.com/arunsomashekar7)")
    print("="*60)

    os.makedirs("data", exist_ok=True)
    os.makedirs("reports", exist_ok=True)

    db      = MetricsDB("data/metrics.db")
    alerter = AlertEngine(db)

    if args.collect:
        run_live(db, alerter)
    elif not args.dashboard:
        run_simulation(db, alerter)

    path = generate_dashboard(db, alerter)
    print(f"\n[*] Dashboard saved → {path}")

    abs_path = os.path.abspath(path)
    print(f"[*] Opening in browser: file://{abs_path}\n")
    webbrowser.open(f"file://{abs_path}")
    print("="*60 + "\n")
