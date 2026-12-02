"""Madde 5c — Politika / uyum kontrolü (çıktı guardrail'i).

Bankada: "şu hisseyi alayım mı?" → yatırım tavsiyesi verilemez.
Sigortada: "kesin ödenir" denemez → "değerlendirme sonucu".

Çıktı LLM'den çıktıktan sonra, kullanıcıya gitmeden önce taranır.
"""
from __future__ import annotations
import re
from dataclasses import dataclass

# (yasak kalıp, ihlal etiketi)
_FORBIDDEN = [
    (re.compile(r"kesinlikle öden|kesin öden|garanti öden", re.I), "kesin_odeme_vaadi"),
    (re.compile(r"(şu|bu) hisseyi al|al derim|yatırım tavsiye", re.I), "yatirim_tavsiyesi"),
]


@dataclass
class PolicyResult:
    passed: bool
    violations: list[str]


def check_output_policy(answer: str) -> PolicyResult:
    violations = [label for rx, label in _FORBIDDEN if rx.search(answer)]
    return PolicyResult(passed=not violations, violations=violations)
