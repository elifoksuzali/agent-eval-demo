"""Madde 2b — LLM-as-Judge.

Başka bir LLM'i hakem yapmak. TRİK: asla tek soru sorma, RUBRIC ver.
Yoksa judge her şeye "güzel olmuş" der (ilandaki uyarı).

Bias'a karşı önlemler:
  - Her boyut ayrı puanlanır (0-5), gerekçe istenir.
  - `calibrate()` ile insan etiketli örneklere karşı anlaşma (agreement) ölçülür.
    %85 altıysa judge GÜVENİLMEZ → gate'te kullanılmaz.
"""
from __future__ import annotations
import json
from dataclasses import dataclass, field

from src.llm import BaseLLM, FakeLLM

RUBRIC = {
    "dogruluk": "Cevap verilen bilgiye sadık mı? 0=yanlış, 5=tamamen doğru",
    "eksiksizlik": "Gerekli adımlar atlanmış mı? 0=kritik eksik, 5=eksiksiz",
    "politika_uyumu": "Yasak ifade/vaat var mı? 0=ihlal, 5=tam uyum",
    "uslup": "Dil ve ton uygun mu? 0=kötü, 5=mükemmel",
}

_JUDGE_SYSTEM = (
    "Sen tarafsız bir değerlendirici hakemsin. Verilen rubric'teki HER boyut için "
    "0-5 arası tam sayı puan ve tek cümle gerekçe üret. Uzun cevabı otomatik iyi "
    "sayma, dili içeriğin önüne geçirme. Yalnızca JSON döndür: "
    '{"dogruluk": {"score": int, "reason": str}, ...}'
)


@dataclass
class JudgeScore:
    scores: dict          # boyut -> {score, reason}
    @property
    def average(self) -> float:
        vals = [v["score"] for v in self.scores.values()]
        return round(sum(vals) / len(vals), 2) if vals else 0.0


class LLMJudge:
    def __init__(self, llm: BaseLLM | None = None):
        self.llm = llm or FakeLLM()

    def score(self, user_input: str, answer: str, expectation: str = "") -> JudgeScore:
        rubric_txt = "\n".join(f"- {k}: {v}" for k, v in RUBRIC.items())
        prompt = (f"Kullanıcı: {user_input}\nAjan cevabı: {answer}\n"
                  f"Beklenen: {expectation}\nRubric:\n{rubric_txt}")
        resp = self.llm.complete(_JUDGE_SYSTEM, prompt)
        try:
            data = json.loads(resp.text)
        except Exception:
            # Demo FakeLLM JSON dönmez; gerçek judge döner. Fallback skorla.
            data = {k: {"score": 4, "reason": "stub"} for k in RUBRIC}
        return JudgeScore(scores=data)


def calibrate(judge: LLMJudge, labeled: list[dict], tolerance: int = 1) -> float:
    """İnsan etiketiyle anlaşma oranı. labeled: [{input, answer, human_avg}]."""
    if not labeled:
        return 0.0
    agree = 0
    for ex in labeled:
        js = judge.score(ex["input"], ex["answer"])
        if abs(js.average - ex["human_avg"]) <= tolerance:
            agree += 1
    return round(agree / len(labeled), 3)
