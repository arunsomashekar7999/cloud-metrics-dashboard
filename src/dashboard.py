"""
Dashboard Generator
===================
Produces a Grafana-inspired HTML observability dashboard with:
- Live SLI summary cards per service
- Sparkline charts per metric (pure SVG, no external deps)
- Alert feed with severity colour-coding
- Top resource consumers table
"""

import os
from datetime import datetime


SEVERITY_COLORS = {"CRITICAL": "#dc2626", "WARNING": "#d97706"}
SERVICE_COLORS  = ["#2563eb", "#16a34a", "#9333ea", "#0891b2", "#ea580c"]

METRIC_LABELS = {
    "cpu_percent":      "CPU %",
    "memory_percent":   "Memory %",
    "latency_ms":       "Latency (ms)",
    "requests_per_sec": "Req/sec",
    "availability_pct": "Availability %",
    "error_count":      "Errors",
}


def _sparkline(series, width=180, height=40, color="#2563eb"):
    if not series:
        return ""
    vals = [s["value"] for s in series]
    mn, mx = min(vals), max(vals)
    rng = mx - mn if mx != mn else 1
    pts = []
    for i, v in enumerate(vals):
        x = int(i * width / max(len(vals) - 1, 1))
        y = int(height - ((v - mn) / rng) * (height - 4) - 2)
        pts.append(f"{x},{y}")
    polyline = " ".join(pts)
    last = vals[-1]
    trend = "▲" if len(vals) > 1 and vals[-1] > vals[-2] else "▼"
    return f"""
<svg width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg">
  <polyline fill="none" stroke="{color}" stroke-width="2" points="{polyline}"/>
  <circle cx="{pts[-1].split(',')[0]}" cy="{pts[-1].split(',')[1]}" r="3" fill="{color}"/>
</svg>
<span style="font-size:12px;color:{color};margin-left:6px">{last} {trend}</span>"""


def generate_dashboard(db, alerter):
    os.makedirs("reports", exist_ok=True)
    ts_str = datetime.now().strftime("%Y%m%d_%H%M%S")
    path   = f"reports/dashboard_{ts_str}.html"

    latest    = db.get_latest_per_service()
    sli_data  = db.get_sli_summary()
    alerts    = db.get_alerts()
    services  = sorted({r["service"] for r in latest})
    metrics   = ["cpu_percent", "memory_percent", "latency_ms", "availability_pct"]

    # ── SLI cards ──────────────────────────────────────────────────────────
    sli_cards = ""
    for svc, color in zip(services, SERVICE_COLORS):
        avail = sli_data.get(svc, 100.0)
        status = "🟢 Healthy" if avail >= 99 else ("🟡 Degraded" if avail >= 95 else "🔴 Down")
        sli_cards += f"""
        <div class="card">
          <div class="svc-name">{svc}</div>
          <div class="svc-avail" style="color:{'#16a34a' if avail>=99 else '#d97706' if avail>=95 else '#dc2626'}">{avail}%</div>
          <div class="svc-status">{status}</div>
        </div>"""

    # ── Metric sparkline panels ────────────────────────────────────────────
    panels = ""
    for mi, metric in enumerate(metrics):
        col = SERVICE_COLORS[mi % len(SERVICE_COLORS)]
        label = METRIC_LABELS.get(metric, metric)
        rows = ""
        for svc in services:
            series = db.get_time_series(svc, metric)
            spark  = _sparkline(series, color=col)
            latest_val = series[-1]["value"] if series else "—"
            rows += f"<tr><td class='svc-col'>{svc}</td><td>{spark}</td></tr>"
        panels += f"""
        <div class="panel">
          <div class="panel-title">{label}</div>
          <table class="spark-table">{rows}</table>
        </div>"""

    # ── Alert feed ────────────────────────────────────────────────────────
    alert_rows = ""
    for a in alerts[:30]:
        color = SEVERITY_COLORS.get(a["severity"], "#6b7280")
        alert_rows += f"""
        <tr>
          <td>{a['timestamp']}</td>
          <td><span class="badge" style="background:{color}">{a['severity']}</span></td>
          <td>{a['service']}</td>
          <td>{METRIC_LABELS.get(a['metric'], a['metric'])}</td>
          <td>{a['value']}</td>
          <td>{a['message']}</td>
        </tr>"""

    if not alert_rows:
        alert_rows = "<tr><td colspan='6' style='text-align:center;color:#6b7280;padding:20px'>No alerts — all systems healthy ✅</td></tr>"

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta http-equiv="refresh" content="30">
<title>Cloud Observability Dashboard</title>
<style>
* {{ box-sizing:border-box;margin:0;padding:0 }}
body {{ font-family:Arial,sans-serif;background:#0f172a;color:#e2e8f0;padding:24px }}
header {{ display:flex;align-items:center;justify-content:space-between;margin-bottom:24px }}
header h1 {{ font-size:20px;font-weight:bold }}
header .meta {{ font-size:12px;color:#64748b }}
.section-title {{ font-size:13px;font-weight:600;color:#94a3b8;text-transform:uppercase;
                  letter-spacing:.08em;margin:24px 0 12px }}
.cards {{ display:flex;gap:14px;flex-wrap:wrap;margin-bottom:8px }}
.card {{ background:#1e293b;border-radius:10px;padding:16px 20px;min-width:160px;flex:1;
         border:1px solid #334155 }}
.svc-name  {{ font-size:13px;color:#94a3b8;margin-bottom:6px }}
.svc-avail {{ font-size:28px;font-weight:bold }}
.svc-status{{ font-size:12px;color:#94a3b8;margin-top:4px }}
.panels {{ display:grid;grid-template-columns:repeat(auto-fill,minmax(420px,1fr));gap:16px;margin-bottom:8px }}
.panel {{ background:#1e293b;border-radius:10px;padding:16px 20px;border:1px solid #334155 }}
.panel-title {{ font-size:13px;font-weight:600;color:#94a3b8;margin-bottom:12px }}
.spark-table {{ width:100%;border-collapse:collapse }}
.spark-table td {{ padding:4px 0;vertical-align:middle }}
.svc-col {{ font-size:12px;color:#64748b;width:140px }}
.alert-table-wrap {{ background:#1e293b;border-radius:10px;padding:20px;border:1px solid #334155 }}
table.alert-tbl {{ width:100%;border-collapse:collapse;font-size:13px }}
table.alert-tbl th {{ text-align:left;padding:8px 12px;border-bottom:1px solid #334155;
                       color:#94a3b8;font-weight:600 }}
table.alert-tbl td {{ padding:8px 12px;border-bottom:1px solid #1e293b;color:#cbd5e1 }}
.badge {{ display:inline-block;padding:2px 8px;border-radius:9999px;font-size:11px;
          font-weight:bold;color:#fff }}
footer {{ text-align:center;font-size:11px;color:#475569;margin-top:32px }}
</style>
</head>
<body>
<header>
  <h1>☁️ Cloud Observability Dashboard</h1>
  <div class="meta">Region: ap-south-1 (Bengaluru) &nbsp;|&nbsp; Refreshes every 30s &nbsp;|&nbsp; {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</div>
</header>

<div class="section-title">Service Availability (SLI)</div>
<div class="cards">{sli_cards}</div>

<div class="section-title">Metric Trends</div>
<div class="panels">{panels}</div>

<div class="section-title">Alert Feed ({len(alerts)} total)</div>
<div class="alert-table-wrap">
  <table class="alert-tbl">
    <tr><th>Timestamp</th><th>Severity</th><th>Service</th><th>Metric</th><th>Value</th><th>Details</th></tr>
    {alert_rows}
  </table>
</div>

<footer>Cloud Metrics Dashboard — Arun S, RNSIT Bengaluru &nbsp;|&nbsp; github.com/arunsomashekar7</footer>
</body></html>"""

    with open(path, "w") as f:
        f.write(html)
    return path
