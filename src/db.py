"""
Metrics Database — SQLite
=========================
Persists all collected cloud metrics and triggered alerts.
Schema follows Prometheus-style (timestamp, service, metric, value).
"""

import sqlite3
from datetime import datetime


class MetricsDB:
    def __init__(self, path="data/metrics.db"):
        self.path = path
        self.conn = sqlite3.connect(path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self):
        self.conn.executescript("""
            CREATE TABLE IF NOT EXISTS metrics (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                service   TEXT,
                metric    TEXT,
                value     REAL,
                region    TEXT DEFAULT 'ap-south-1'
            );
            CREATE TABLE IF NOT EXISTS alerts (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp  TEXT,
                service    TEXT,
                metric     TEXT,
                value      REAL,
                threshold  REAL,
                severity   TEXT,
                message    TEXT
            );
            CREATE INDEX IF NOT EXISTS idx_metrics_service  ON metrics(service);
            CREATE INDEX IF NOT EXISTS idx_metrics_metric   ON metrics(metric);
            CREATE INDEX IF NOT EXISTS idx_alerts_severity  ON alerts(severity);
        """)
        self.conn.commit()

    def insert_metric(self, data):
        self.conn.execute(
            "INSERT INTO metrics (timestamp, service, metric, value, region) VALUES (?,?,?,?,?)",
            (data["timestamp"], data["service"], data["metric"], data["value"], data.get("region",""))
        )
        self.conn.commit()

    def insert_alert(self, data):
        self.conn.execute(
            "INSERT INTO alerts (timestamp, service, metric, value, threshold, severity, message) VALUES (?,?,?,?,?,?,?)",
            (data["timestamp"], data["service"], data["metric"], data["value"],
             data["threshold"], data["severity"], data["message"])
        )
        self.conn.commit()

    def count(self):
        return self.conn.execute("SELECT COUNT(*) FROM metrics").fetchone()[0]

    def get_latest_per_service(self):
        """Return most recent value for each service+metric combo."""
        rows = self.conn.execute("""
            SELECT service, metric, value, timestamp
            FROM metrics
            WHERE id IN (
                SELECT MAX(id) FROM metrics GROUP BY service, metric
            )
            ORDER BY service, metric
        """).fetchall()
        return [dict(r) for r in rows]

    def get_time_series(self, service, metric, limit=20):
        rows = self.conn.execute(
            "SELECT timestamp, value FROM metrics WHERE service=? AND metric=? ORDER BY id DESC LIMIT ?",
            (service, metric, limit)
        ).fetchall()
        return [dict(r) for r in reversed(rows)]

    def get_alerts(self):
        return [dict(r) for r in self.conn.execute(
            "SELECT * FROM alerts ORDER BY id DESC"
        ).fetchall()]

    def get_sli_summary(self):
        """Average availability per service."""
        rows = self.conn.execute("""
            SELECT service, AVG(value) as avg_avail
            FROM metrics WHERE metric='availability_pct'
            GROUP BY service
        """).fetchall()
        return {r["service"]: round(r["avg_avail"], 2) for r in rows}
