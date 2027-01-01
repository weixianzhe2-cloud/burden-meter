"""Compute the Digital Burden Index for one or many notices."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

from .deadline import score_deadline
from .rules import DIMENSION_NAMES, Hit, score_rules

MAX_PER_DIMENSION = 20


@dataclass
class BurdenReport:
    title: str
    total: int
    dimensions: dict[str, int]
    hits: list[Hit] = field(default_factory=list)

    @property
    def level(self) -> str:
        if self.total >= 70:
            return "重度增负"
        if self.total >= 45:
            return "明显增负"
        if self.total >= 25:
            return "轻度增负"
        return "负担较轻"


def measure(text: str, now: datetime | None = None, title: str | None = None) -> BurdenReport:
    now = now or datetime.now()
    hits = score_rules(text) + score_deadline(text, now)
    dimensions = {name: 0 for name in DIMENSION_NAMES}
    for hit in hits:
        dimensions[hit.dimension] = min(MAX_PER_DIMENSION,
                                        dimensions[hit.dimension] + hit.points)
    if title is None:
        lines = [ln.strip() for ln in text.strip().splitlines() if ln.strip()]
        title = lines[0][:50] if lines else "未命名通知"
    return BurdenReport(title=title, total=sum(dimensions.values()),
                        dimensions=dimensions, hits=hits)


def measure_many(texts: list[str], now: datetime | None = None) -> list[BurdenReport]:
    return [measure(t, now) for t in texts]
