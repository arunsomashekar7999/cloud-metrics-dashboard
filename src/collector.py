"""
Metric Collector
================
Simulates cloud resource metric scraping (AWS CloudWatch / Azure Monitor / OCI style).
In a real deployment, replace the simulate_* methods with actual SDK calls:
  - AWS:   boto3.client('cloudwatch').get_metric_statistics(...)
  - Azure: azure.monitor.MonitorClient.metrics.list(...)
  - OCI:   oci.monitoring.MonitoringClient.summarize_metrics_data(...)
"""

import random
from datetime import datetime


SERVICES = {
    "web-server-01":    {"baseline_cpu": 35, "baseline_mem": 55},
    "api-gateway":      {"baseline_cpu": 45, "baseline_mem": 60},
    "db-primary":       {"baseline_cpu": 25, "baseline_mem": 75},
    "auth-service":     {"baseline_cpu": 20, "baseline_mem": 40},
    "monitoring-agent": {"baseline_cpu": 10, "baseline_mem": 30},
}


class MetricCollector:
    def __init__(self):
        self._tick = 0

    def collect(self):
        self._tick += 1
        metrics = []
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        for service, baseline in SERVICES.items():
            # Inject a spike every ~5 ticks for realism
            spike = self._tick % 5 == 0 and random.random() < 0.3

            cpu  = self._jitter(baseline["baseline_cpu"], spike=spike, max_val=100)
            mem  = self._jitter(baseline["baseline_mem"], spike=spike, max_val=100)
            rps  = random.randint(80, 500) if not spike else random.randint(800, 2000)
            lat  = random.uniform(20, 150) if not spike else random.uniform(400, 1200)
            avail = 100.0 if not spike else round(random.uniform(85.0, 99.5), 2)
            errs = random.randint(0, 5) if not spike else random.randint(20, 80)

            for metric, value in [
                ("cpu_percent",      cpu),
                ("memory_percent",   mem),
                ("requests_per_sec", rps),
                ("latency_ms",       round(lat, 2)),
                ("availability_pct", avail),
                ("error_count",      errs),
            ]:
                metrics.append({
                    "timestamp": now,
                    "service":   service,
                    "metric":    metric,
                    "value":     value,
                    "region":    "ap-south-1",   # Bengaluru
                })

        return metrics

    def _jitter(self, base, spike=False, max_val=100):
        if spike:
            val = base + random.uniform(30, 55)
        else:
            val = base + random.uniform(-8, 8)
        return round(min(max(val, 0), max_val), 2)


# ── Real cloud integration stubs ──────────────────────────────────────────────

def fetch_aws_cloudwatch(namespace, metric_name, instance_id, period=60):
    """
    Stub: replace with real boto3 call.
    import boto3
    client = boto3.client('cloudwatch', region_name='ap-south-1')
    response = client.get_metric_statistics(
        Namespace=namespace,
        MetricName=metric_name,
        Dimensions=[{'Name': 'InstanceId', 'Value': instance_id}],
        StartTime=datetime.utcnow() - timedelta(seconds=period),
        EndTime=datetime.utcnow(),
        Period=period,
        Statistics=['Average']
    )
    return response['Datapoints'][0]['Average'] if response['Datapoints'] else None
    """
    raise NotImplementedError("Configure boto3 credentials to use real AWS metrics.")


def fetch_azure_monitor(resource_id, metric_name):
    """
    Stub: replace with real azure-monitor-query call.
    from azure.monitor.query import MetricsQueryClient
    from azure.identity import DefaultAzureCredential
    client = MetricsQueryClient(DefaultAzureCredential())
    result = client.query_resource(resource_id, [metric_name])
    return result.metrics[0].timeseries[0].data[-1].average
    """
    raise NotImplementedError("Configure Azure credentials to use real Azure Monitor metrics.")
