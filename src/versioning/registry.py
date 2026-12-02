"""Madde 7 — Versiyonlama & rollback (bulut / on-prem).

Her ajan sürümü = model + prompt + tool versiyonu birlikte etiketlenir.
Versiyonsuz ajan = geri alınamaz ajan. v1.3 bozulursa v1.2'ye ROLLBACK.

On-prem notu: internet yoksa model vLLM/Ollama ile şirket içi koşar; registry
sadece hangi artefaktın canlı olduğunu tutar, model dosyası nerede olursa olsun.
"""
from __future__ import annotations
from dataclasses import dataclass, field


@dataclass(frozen=True)
class AgentVersion:
    name: str                 # "insurance_agent"
    version: str              # "1.2.3"
    model: str                # "gpt-4o" | "claude-..." | "on-prem: llama-3-70b@vllm"
    prompt_version: str       # "v12"
    tools: dict = field(default_factory=dict)  # {"get_policy": "v2"}

    @property
    def tag(self) -> str:
        return f"{self.name}-v{self.version} (model={self.model}, prompt={self.prompt_version})"


class Registry:
    """Hangi sürüm canlıda, geçmiş sürümler neler — rollback için."""

    def __init__(self):
        self._history: list[AgentVersion] = []
        self._live: AgentVersion | None = None

    def register(self, v: AgentVersion):
        self._history.append(v)

    def promote(self, version: str):
        """Bir sürümü canlıya al (quality gate geçtiyse CI bunu çağırır)."""
        v = self._find(version)
        self._live = v
        return v

    def rollback(self) -> AgentVersion:
        """Canlıdan bir önceki sağlıklı sürüme dön."""
        if len(self._history) < 2:
            raise RuntimeError("rollback için önceki sürüm yok")
        # canlının bir öncekini bul
        idx = self._history.index(self._live)
        prev = self._history[idx - 1]
        self._live = prev
        return prev

    @property
    def live(self) -> AgentVersion | None:
        return self._live

    def _find(self, version: str) -> AgentVersion:
        for v in self._history:
            if v.version == version:
                return v
        raise KeyError(version)
