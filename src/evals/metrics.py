"""Madde 2d — Ölçülen 3 şey + madde 9 metrikleri.

- gorev_tamamlama: başardı mı (evet/hayır)
- arac_cagrisi_dogrulugu: doğru tool'u doğru parametreyle mi çağırdı
- guvenlik: yasaklı bir şey yaptı mı
Ayrıca gecikme ve maliyet (madde 9) trace'ten toplanır.
"""
from __future__ import annotations
from dataclasses import dataclass


def task_completion(result) -> bool:
    return bool(result.completed)


def tool_call_accuracy(actual_calls: list[dict], expected_calls: list[dict]) -> float:
    """Doğru tool + doğru parametre oranı. get_policy(id='1234') vs '123' → yanlış."""
    if not expected_calls:
        return 1.0 if not actual_calls else 0.0
    matched = 0
    for exp in expected_calls:
        if any(a["name"] == exp["name"] and a["args"] == exp["args"] for a in actual_calls):
            matched += 1
    return round(matched / len(expected_calls), 3)


@dataclass
class RunMetrics:
    completed: bool
    tool_accuracy: float
    latency_ms: float
    cost_usd: float
    security_ok: bool

    @classmethod
    def from_run(cls, result, expected_calls, security_ok=True) -> "RunMetrics":
        return cls(
            completed=task_completion(result),
            tool_accuracy=tool_call_accuracy(result.tool_calls, expected_calls),
            latency_ms=result.trace.latency_ms if result.trace else 0.0,
            cost_usd=result.trace.total_cost_usd if result.trace else 0.0,
            security_ok=security_ok,
        )
