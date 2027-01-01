"""Deadline pressure: how tight, and does it eat evenings/weekends?"""
from __future__ import annotations

import re
from datetime import datetime, timedelta

from .rules import Hit

_CN = {"一": 1, "二": 2, "两": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7}


def _hours_until_deadline(text: str, now: datetime) -> float | None:
    m = re.search(r"(\d+)\s*(小时|个小时)内", text)
    if m:
        return float(m.group(1))
    if re.search(r"今天|今晚|当日", text) and re.search(r"前|截止|报送|上报|反馈", text):
        end = now.replace(hour=17, minute=0)
        return max(0.5, (end - now).total_seconds() / 3600)
    if "明天" in text:
        return 24.0
    m = re.search(r"(\d+|[一二两三四五六七])\s*个?(工作日|天|日)内", text)
    if m:
        days = int(m.group(1)) if m.group(1).isdigit() else _CN.get(m.group(1), 1)
        return days * 24.0
    m = re.search(r"(?:(\d{4})年)?(\d{1,2})月(\d{1,2})[日号]", text)
    if m:
        year = int(m.group(1)) if m.group(1) else now.year
        target = now.replace(year=year, month=int(m.group(2)), day=int(m.group(3)),
                             hour=17, minute=0)
        if target < now and not m.group(1):
            target = target.replace(year=year + 1)
        return (target - now).total_seconds() / 3600
    return None


def score_deadline(text: str, now: datetime) -> list[Hit]:
    hits: list[Hit] = []
    hours = _hours_until_deadline(text, now)
    if hours is not None:
        if hours <= 4:
            hits.append(Hit("deadline", 14, f"约{hours:.0f}小时内截止", "极紧时限"))
        elif hours <= 24:
            hits.append(Hit("deadline", 10, f"约{hours:.0f}小时内截止", "一天内截止"))
        elif hours <= 72:
            hits.append(Hit("deadline", 6, f"约{hours / 24:.0f}天内截止", "三天内截止"))
        elif hours <= 24 * 7:
            hits.append(Hit("deadline", 3, f"约{hours / 24:.0f}天内截止", "一周内截止"))
    if re.search(r"今晚|晚上\d|夜间|下班前|周末|节假日|假期", text):
        hits.append(Hit("deadline", 5, "涉及晚间/周末/假期", "占用休息时间"))
    if re.search(r"逾期.{0,10}(考核|通报|追责|扣分|问责)", text):
        hits.append(Hit("deadline", 5, "逾期与考核挂钩", "逾期惩罚压力"))
    if re.search(r"紧急|特急|加急|立即|马上", text):
        hits.append(Hit("deadline", 4, "紧急措辞", "紧急动员式通知"))
    return hits
