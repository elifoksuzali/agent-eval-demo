"""Madde 8 — Observability: tracing, loglama, audit.

Gerçek projede bunun yerine LangSmith / Langfuse / OpenTelemetry kullanılır.
Burada aynı fikrin minimal hali: her ajan koşusu = bir Trace, içinde adımlar
(span). Her adım ne kadar sürdü, ne parametre aldı, ne kadara mal oldu kayıtlı.

ÖNEMLİ (KVKK): loglara ham PII yazılmaz. `_redact` ile girdiler maskelenir.
Denetçi "3 ay önce ne dedin" derse (audit izi) trace.to_audit_log() döner.
"""
from __future__ import annotations
import time
import uuid
from contextlib import contextmanager
from dataclasses import dataclass, field

from src.guardrails.pii_masking import mask_pii


@dataclass
class Span:
    name: str
    start: float
    end: float | None = None
    attrs: dict = field(default_factory=dict)

    @property
    def duration_ms(self) -> float:
        return round((self.end - self.start) * 1000, 2) if self.end else 0.0


@dataclass
class Trace:
    agent: str
    trace_id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])
    spans: list[Span] = field(default_factory=list)
    started: float = field(default_factory=time.time)
    ended: float | None = None

    @contextmanager
    def step(self, name: str, **attrs):
        """Bir adımı ölç. attrs içindeki her değer PII'ye karşı maskelenir."""
        span = Span(name=name, start=time.time(),
                    attrs={k: mask_pii(str(v)) for k, v in attrs.items()})
        self.spans.append(span)
        try:
            yield span.attrs       # adım içinden ek attr yazılabilir
        finally:
            span.end = time.time()

    def finish(self):
        self.ended = time.time()

    @property
    def latency_ms(self) -> float:
        end = self.ended or time.time()
        return round((end - self.started) * 1000, 2)

    @property
    def total_cost_usd(self) -> float:
        return round(sum(float(s.attrs.get("cost_usd", 0)) for s in self.spans), 6)

    def to_audit_log(self) -> dict:
        """Denetçiye verilecek, PII'den arındırılmış kayıt."""
        return {
            "trace_id": self.trace_id,
            "agent": self.agent,
            "latency_ms": self.latency_ms,
            "cost_usd": self.total_cost_usd,
            "steps": [
                {"name": s.name, "duration_ms": s.duration_ms, "attrs": s.attrs}
                for s in self.spans
            ],
        }
