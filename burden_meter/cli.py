"""CLI: score the digital burden of Chinese work notices.

    burden-meter notice.txt
    burden-meter --text "请于今天下班前登录系统填报，并截图发群里，逾期通报"
    cat month/*.txt | burden-meter --summary --csv month.csv
Multiple notices in one input are separated by a line of ---.
"""
from __future__ import annotations

import argparse
import sys
from datetime import datetime

from .meter import measure_many
from .render import render_csv, render_report, render_summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="burden-meter",
        description="Measure the digital burden （增负指数） hidden in Chinese work notices.")
    parser.add_argument("files", nargs="*", help="notice text files (default: stdin)")
    parser.add_argument("--text", help="a single notice given inline")
    parser.add_argument("--summary", action="store_true", help="monthly summary view")
    parser.add_argument("--csv", metavar="PATH", help="also write scores to CSV")
    args = parser.parse_args(argv)

    if args.text:
        chunks = [args.text]
    elif args.files:
        chunks = []
        for path in args.files:
            with open(path, encoding="utf-8") as fh:
                chunks.extend(fh.read().split("\n---\n"))
    else:
        chunks = sys.stdin.read().split("\n---\n")
    chunks = [c.strip() for c in chunks if c.strip()]
    if not chunks:
        print("no notice text given", file=sys.stderr)
        return 1

    reports = measure_many(chunks, datetime.now())
    if args.summary or len(reports) > 1:
        print(render_summary(reports))
    else:
        print(render_report(reports[0]))
    if args.csv:
        with open(args.csv, "w", encoding="utf-8", newline="") as fh:
            fh.write(render_csv(reports))
        print(f"csv written: {args.csv}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
