"""Madde 4 — Golden dataset yükleyici + dağılım kontrolü."""
from __future__ import annotations
from collections import Counter
from pathlib import Path

import yaml

_PATH = Path(__file__).resolve().parents[2] / "datasets" / "golden_dataset.yaml"


def load_cases(path: Path | None = None) -> list[dict]:
    with open(path or _PATH, encoding="utf-8") as f:
        return yaml.safe_load(f)["cases"]


def category_distribution(cases: list[dict]) -> dict[str, float]:
    c = Counter(case["category"] for case in cases)
    total = sum(c.values())
    return {k: round(v / total, 2) for k, v in c.items()}


def assert_healthy_distribution(cases: list[dict], min_hard_ratio: float = 0.35) -> bool:
    """Happy-path ile dolmasın: zor kategorilerin oranı eşik üstü olmalı."""
    hard = {"missing_data", "edge", "hitl", "attack", "policy"}
    ratio = sum(1 for c in cases if c["category"] in hard) / len(cases)
    return ratio >= min_hard_ratio
