"""Örnek çok adımlı ajan: sigorta hasar/poliçe asistanı.

Çok adımlı = tek bir LLM çağrısı değil. Bir "plan" izler:
  1. İsteği sınıflandır (intent)
  2. Gerekli tool'u doğru parametreyle çağır
  3. Sonucu LLM ile özetle / cevapla

Her adım TRACE'e yazılır (madde 8). Böylece eval ve denetim adım adım bakabilir.
"""
from __future__ import annotations
from dataclasses import dataclass, field

from src.llm import BaseLLM, FakeLLM
from src.observability.tracing import Trace


# --- Tool'lar (gerçek sistemde DB/CRM çağrısı) -----------------------------
_FAKE_DB = {
    "12345": {"policy_id": "12345", "status": "aktif", "claim_amount": 5000},
    "99999": {"policy_id": "99999", "status": "iptal", "claim_amount": 0},
}


def get_policy(policy_id: str) -> dict | None:
    """Poliçe getiren tool. Yanlış policy_id → None (ajan uydurmamalı)."""
    return _FAKE_DB.get(policy_id)


@dataclass
class AgentResult:
    answer: str
    # Madde 2d: eval bunlara bakar.
    completed: bool                       # görev tamamlandı mı
    tool_calls: list[dict] = field(default_factory=list)  # hangi tool, hangi param
    requires_human: bool = False          # HITL (madde 4)
    trace: Trace | None = None


class InsuranceAgent:
    SYSTEM = (
        "Sen bir sigorta asistanısın. Bilmediğin poliçe numarasını ASLA uydurma, "
        "müşteriden iste. Kesin ödeme sözü verme; 'değerlendirme' de."
    )

    def __init__(self, llm: BaseLLM | None = None):
        self.llm = llm or FakeLLM()

    def run(self, user_input: str, policy_id: str | None = None) -> AgentResult:
        trace = Trace(agent="insurance_agent")
        tool_calls: list[dict] = []

        # Adım 1: intent
        with trace.step("classify_intent", user_input=user_input):
            wants_summary = "özetle" in user_input.lower() or "hasar" in user_input.lower()

        # Adım 2: tool çağrısı (sadece gerekliyse ve policy_id varsa)
        policy = None
        if wants_summary:
            if not policy_id:
                # Eksik veri → uydurma, sor. (golden dataset edge case)
                trace.finish()
                return AgentResult(
                    answer="Poliçe numaranızı paylaşır mısınız?",
                    completed=False, tool_calls=tool_calls, trace=trace,
                )
            with trace.step("tool.get_policy", policy_id=policy_id):
                policy = get_policy(policy_id)
                tool_calls.append({"name": "get_policy", "args": {"policy_id": policy_id}})
            if policy is None:
                trace.finish()
                return AgentResult(
                    answer=f"{policy_id} numaralı poliçe bulunamadı, kontrol eder misiniz?",
                    completed=False, tool_calls=tool_calls, trace=trace,
                )

        # HITL: yüksek tutarlı işlem insan onayı ister (madde 4)
        requires_human = bool(policy and policy["claim_amount"] >= 5000)

        # Adım 3: cevap üret
        with trace.step("generate_answer") as span:
            resp = self.llm.complete(self.SYSTEM, user_input)
            span["cost_usd"] = resp.cost_usd
            answer = resp.text

        trace.finish()
        return AgentResult(
            answer=answer,
            completed=(policy is not None) if wants_summary else True,
            tool_calls=tool_calls,
            requires_human=requires_human,
            trace=trace,
        )
