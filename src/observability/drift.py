"""Madde 9 — Kalite/gecikme/maliyet takibi + drift tespiti + alarm.

Canlıda iş bitmez. Model sağlayıcı modeli sessizce günceller ya da kullanıcı
soru tarzı değişir → ajan bozulur = DRIFT. Bunu yakalamak için haftalık eval
(golden dataset) koşturulur ve baseline ile karşılaştırılır.
"""
from __future__ import annotations
from dataclasses import dataclass


@dataclass
class Baseline:
    task_completion_rate: float
    p95_latency_ms: float
    avg_cost_usd: float


@dataclass
class Alert:
    metric: str
    baseline: float
    current: float
    severity: str   # "warn" | "critical"


def detect_drift(baseline: Baseline, current: Baseline,
                 quality_drop=0.05, latency_mult=1.5, cost_mult=2.0) -> list[Alert]:
    """Baseline'a göre bozulma varsa alarm üret (Grafana/Slack'e gider)."""
    alerts: list[Alert] = []

    drop = baseline.task_completion_rate - current.task_completion_rate
    if drop >= quality_drop:
        alerts.append(Alert("task_completion_rate", baseline.task_completion_rate,
                            current.task_completion_rate,
                            "critical" if drop >= 0.1 else "warn"))

    if current.p95_latency_ms > baseline.p95_latency_ms * latency_mult:
        alerts.append(Alert("p95_latency_ms", baseline.p95_latency_ms,
                            current.p95_latency_ms, "warn"))

    if current.avg_cost_usd > baseline.avg_cost_usd * cost_mult:
        # tool'u gereksiz yere çok çağırıyor olabilir
        alerts.append(Alert("avg_cost_usd", baseline.avg_cost_usd,
                            current.avg_cost_usd, "warn"))
    return alerts


def format_alerts(alerts: list[Alert]) -> str:
    if not alerts:
        return "✅ drift yok"
    lines = ["🚨 DRIFT ALARMI:"]
    for a in alerts:
        lines.append(f"  [{a.severity}] {a.metric}: {a.baseline} → {a.current}")
    return "\n".join(lines)
