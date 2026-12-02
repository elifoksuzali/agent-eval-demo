"""Madde 5b — PII maskeleme.

TC, IBAN, telefon log'a/LLM'e/ekrana ham gitmemeli (KVKK).
NOT: Regex tek başına yetmez (ilandaki trik). "sıfır beş yüz otuz..." gibi
yazıya dökülmüş numarayı regex yakalamaz; prod'da regex + NER modeli + LLM
tespiti birlikte kullanılır. Burada katmanlı yapının regex katmanını gösteriyoruz
ve NER kancasını (hook) bırakıyoruz.
"""
from __future__ import annotations
import re

_PATTERNS = {
    "TC": re.compile(r"\b[1-9]\d{10}\b"),          # 11 haneli
    "IBAN": re.compile(r"\bTR\d{24}\b", re.I),
    "PHONE": re.compile(r"\b0?5\d{9}\b"),
    "EMAIL": re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b"),
}


def mask_pii(text: str) -> str:
    for label, pat in _PATTERNS.items():
        text = pat.sub(f"[{label}_MASKED]", text)
    return text


def contains_pii(text: str) -> bool:
    return any(p.search(text) for p in _PATTERNS.values())


# Prod'da buraya NER/LLM tabanlı katman eklenir:
def mask_pii_full(text: str, ner_model=None) -> str:
    text = mask_pii(text)                 # 1. katman: regex
    if ner_model is not None:             # 2. katman: NER (ad, adres, yazıyla sayı)
        for ent in ner_model.predict(text):
            text = text.replace(ent.value, f"[{ent.label}_MASKED]")
    return text
