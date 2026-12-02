# Madde 6/7 — Eval'ler izole, tekrarlanabilir ortamda koşsun (CI + on-prem).
FROM python:3.11-slim

WORKDIR /app
COPY pyproject.toml ./
COPY src ./src
COPY datasets ./datasets
COPY tests ./tests

RUN pip install --no-cache-dir -e ".[dev]"

# Eval ortamı deterministik olsun diye (madde 3: flaky önleme)
ENV LLM_TEMPERATURE=0 PYTHONHASHSEED=0

# Container'ın işi: testleri + quality gate'i koşmak, exit kodunu CI'a vermek.
CMD ["sh", "-c", "pytest -q && python -m src.evals.quality_gate"]
