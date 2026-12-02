# agent-eval-demo

Bir AI ajan platformu ilanındaki 9 maddenin her birini çalışan koda döken mini bir
"AI Ajan Kalite & Observability" platformu. Örnek domain: **sigorta hasar ajanı**.

## İlan maddesi → dosya eşlemesi

| # | İlan maddesi | Dosya |
|---|--------------|-------|
| 1 | Kalite standartları & canlıya çıkış kararı | `src/evals/quality_gate.py` |
| 2 | Çok adımlı ajan eval yöntemleri | `src/evals/deterministic.py`, `llm_judge.py`, `metrics.py` |
| 3 | Test framework kurmak/sürdürmek | `tests/test_agent_eval.py`, `pyproject.toml` |
| 4 | Test suite & golden dataset | `datasets/golden_dataset.yaml`, `src/evals/dataset.py` |
| 5 | Guardrail'ler (girdi/çıktı) | `src/guardrails/` |
| 6 | Eval → CI/CD | `.github/workflows/eval.yml`, `docker/Dockerfile` |
| 7 | Bulut/on-prem, versiyonlama, rollback | `src/versioning/registry.py` |
| 8 | Observability: trace, log, alarm, audit | `src/observability/tracing.py` |
| 9 | Kalite/gecikme/maliyet + drift | `src/observability/drift.py` |

## Mimari fikir (neden böyle?)

```
Kullanıcı girdisi
      │
      ▼
[GUARDRAIL - girdi]  ← injection tespiti, PII maskeleme  (madde 5)
      │
      ▼
[AJAN]  ← çok adımlı: doğrula → sorgula → cevapla        (örnek ajan)
  │  her adım TRACE edilir                                (madde 8)
      ▼
[GUARDRAIL - çıktı] ← PII maskeleme, politika kontrolü    (madde 5)
      │
      ▼
   Cevap + trace

Offline (CI'da):
  Golden Dataset (madde 4)
      │
      ▼
  EVAL = deterministik + LLM-judge + metrik  (madde 2)
      │
      ▼
  QUALITY GATE  → eşik altıysa deploy DUR     (madde 1 + 6)

Online (canlıda, haftalık):
  Trace logları → DRIFT tespiti → alarm        (madde 9 + 8)
```

## Çalıştırma

```bash
pip install -e .
pytest -q                 # tüm eval testleri
python -m src.evals.quality_gate   # quality gate örnek koşusu
```

> Not: LLM çağrıları `FakeLLM` ile stub'lanmıştır; gerçek sağlayıcıyı
> `src/llm.py` içinden değiştirebilirsin. Amaç mimariyi göstermek.
