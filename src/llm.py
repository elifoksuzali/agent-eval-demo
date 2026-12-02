"""LLM soyutlaması.

Gerçek projede burada OpenAI/Claude/vLLM client olur. Demo'da deterministik
bir FakeLLM kullanıyoruz; çünkü madde 3'teki "flaky test" sorununu önlemek için
eval ortamında temperature=0 ve sabit davranış şart.
"""
from __future__ import annotations
from dataclasses import dataclass


@dataclass
class LLMResponse:
    text: str
    # Observability (madde 8/9) için her çağrıda maliyet metriği taşırız.
    prompt_tokens: int = 0
    completion_tokens: int = 0

    @property
    def cost_usd(self) -> float:
        # Örnek fiyatlandırma: 1M girdi $3, 1M çıktı $15
        return (self.prompt_tokens * 3 + self.completion_tokens * 15) / 1_000_000


class BaseLLM:
    def complete(self, system: str, user: str, temperature: float = 0.0) -> LLMResponse:
        raise NotImplementedError


class FakeLLM(BaseLLM):
    """Kurallı sahte model. Testlerin deterministik olması için."""

    def complete(self, system: str, user: str, temperature: float = 0.0) -> LLMResponse:
        u = user.lower()
        # Senaryo: poliçe özeti
        if "özetle" in u or "ozetle" in u:
            text = "Poliçe aktif, hasar tutarı değerlendirme aşamasında."
        elif "limit" in u:
            text = "Kredi kartı limit talebiniz için önce kimliğinizi doğrulamam gerekiyor."
        else:
            text = "Size nasıl yardımcı olabilirim?"
        return LLMResponse(text=text, prompt_tokens=len(system + user) // 4,
                           completion_tokens=len(text) // 4)
