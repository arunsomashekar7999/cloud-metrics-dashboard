"""
Alert Engine
============
Evaluates collected metrics against SLO thresholds and fires alerts.
Mirrors Prometheus alerting rules / Grafana alert panels.
"""

from datetime import datetime

# Thresholds — tune these like Grafana alert rules
THRESHOLDS = {
    "cpu_percent":      {"warn": 70,  "crit": 90,  "dir": "above"},
    "memory_percent":   {"warn": 75,  "crit": 90,  "dir": "above"},
    "latency_ms":       {"warn": 300, "crit": 800,  "dir": "above"},
    "error_count":      {"warn": 10,  "crit": 50,   "dir": "above"},
    "availability_pct": {"warn": 99,  "crit": 95,   "dir": "below"},
    "requests_per_sec": {"warn": 1000,"crit": 1500,  "dir": "above"},
}


class AlertEngine:
    def __init__(self, db):
        self.db = db
        self.alert_count = 0
        self._fired = set()   # deduplicate

    def evaluate(self, metric):
        rule = THRESHOLDS.get(metric["metric"])
        if not rule:
            return

        val = metric["value"]
        svc = metric["service"]
        direction = rule["dir"]

        severity = None
        threshold = None

        if direction == "above":
            if val >= rule["crit"]:
                severity, threshold = "CRITICAL", rule["crit"]
            elif val >= rule["warn"]:
                severity, threshold = "WARNING", rule["warn"]
        else:  # below
            if val <= rule["crit"]:
                severity, threshold = "CRITICAL", rule["crit"]
            elif val <= rule["warn"]:
                severity, threshold = "WARNING", rule["warn"]

        if not severity:
            return

        key = (svc, metric["metric"], severity)
        if key in self._fired:
            return
        self._fired.add(key)

        self.alert_count += 1
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        msg = (f"{svc} | {metric['metric']} = {val} "
               f"({'exceeds' if direction == 'above' else 'below'} {severity.lower()} threshold {threshold})")

        color = "\033[91m" if severity == "CRITICAL" else "\033[93m"
        print(f"  {color}[{severity}]\033[0m {ts} | {msg}")

        self.db.insert_alert({
            "timestamp": ts,
            "service":   svc,
            "metric":    metric["metric"],
            "value":     val,
            "threshold": threshold,
            "severity":  severity,
            "message":   msg,
        })
