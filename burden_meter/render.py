"""Render burden reports as Markdown, CSV, or a monthly summary."""
from __future__ import annotations

import csv
import io
from collections import Counter

from .meter import BurdenReport
from .rules import DIMENSION_NAMES


def _bar(score: int, width: int = 10) -> str:
    filled = round(score / 20 * width)
    return "█" * filled + "░" * (width - filled)


def render_report(report: BurdenReport) -> str:
    lines = [f"## {report.title}",
             f"**增负指数 {report.total}/100 · {report.level}**", ""]
    for key, name in DIMENSION_NAMES.items():
        score = report.dimensions[key]
        lines.append(f"- {name} {_bar(score)} {score}/20")
    if report.hits:
        lines.append("")
        lines.append("计分依据（可逐条核对原文）：")
        for hit in sorted(report.hits, key=lambda h: -h.points):
            lines.append(f"- [{DIMENSION_NAMES[hit.dimension]} +{hit.points}] "
                         f"{hit.reason}：「…{hit.evidence}…」")
    return "\n".join(lines)


def render_summary(reports: list[BurdenReport]) -> str:
    if not reports:
        return "无通知。"
    avg = sum(r.total for r in reports) / len(reports)
    levels = Counter(r.level for r in reports)
    dim_avg = {name: sum(r.dimensions[k] for r in reports) / len(reports)
               for k, name in DIMENSION_NAMES.items()}
    worst = max(reports, key=lambda r: r.total)
    lines = [f"# 增负月报：{len(reports)} 条通知，平均指数 {avg:.1f}/100", "",
             "等级分布：" + "，".join(f"{k} {v} 条" for k, v in levels.items()), "",
             "各维度平均分："]
    for name, value in sorted(dim_avg.items(), key=lambda kv: -kv[1]):
        lines.append(f"- {name} {value:.1f}/20")
    lines += ["", f"最重的一条：《{worst.title}》{worst.total}/100（{worst.level}）", ""]
    lines += [render_report(r) + "\n" for r in sorted(reports, key=lambda r: -r.total)]
    return "\n".join(lines)


def render_csv(reports: list[BurdenReport]) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["title", "total", "level", *DIMENSION_NAMES.values()])
    for r in reports:
        writer.writerow([r.title, r.total, r.level,
                         *[r.dimensions[k] for k in DIMENSION_NAMES]])
    return buf.getvalue()
