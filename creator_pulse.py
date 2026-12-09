#!/usr/bin/env python3
"""creator-pulse: turn a CSV of social video stats into a one-page Markdown report.

No dependencies beyond the Python standard library.

Usage:
    python creator_pulse.py stats.csv
    python creator_pulse.py stats.csv -o report.md --top 5 --by platform
"""
from __future__ import annotations

import argparse
import csv
import sys
from dataclasses import dataclass
from pathlib import Path
from statistics import mean, median

__version__ = "0.1.0"

REQUIRED = ("title", "views", "likes", "comments", "shares")


@dataclass
class Post:
    title: str
    views: int
    likes: int
    comments: int
    shares: int
    platform: str = ""
    date: str = ""

    @property
    def interactions(self) -> int:
        return self.likes + self.comments + self.shares

    @property
    def engagement_rate(self) -> float:
        """Interactions divided by views, as a percentage."""
        return 100.0 * self.interactions / self.views if self.views else 0.0


def _to_int(value: str, field: str, line: int) -> int:
    cleaned = (value or "0").strip().replace(",", "").replace(" ", "").replace("_", "")
    try:
        number = int(float(cleaned))
    except ValueError as exc:
        raise ValueError(f"line {line}: '{field}' is not a number: {value!r}") from exc
    if number < 0:
        raise ValueError(f"line {line}: '{field}' cannot be negative")
    return number


def load_posts(path: Path) -> list[Post]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        headers = {h.strip().lower() for h in (reader.fieldnames or [])}
        missing = [c for c in REQUIRED if c not in headers]
        if missing:
            raise ValueError(f"missing column(s): {', '.join(missing)}")
        posts = []
        for line, raw in enumerate(reader, start=2):
            row = {(k or "").strip().lower(): (v or "").strip() for k, v in raw.items()}
            if not any(row.values()):
                continue
            posts.append(
                Post(
                    title=row["title"] or f"(untitled, line {line})",
                    views=_to_int(row["views"], "views", line),
                    likes=_to_int(row["likes"], "likes", line),
                    comments=_to_int(row["comments"], "comments", line),
                    shares=_to_int(row["shares"], "shares", line),
                    platform=row.get("platform", ""),
                    date=row.get("date", ""),
                )
            )
    if not posts:
        raise ValueError("no data rows found")
    return posts


def fmt(n: float) -> str:
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    if n >= 1_000:
        return f"{n / 1_000:.1f}K"
    return f"{n:.0f}"


def summarize(posts: list[Post]) -> dict:
    views = [p.views for p in posts]
    total_views = sum(views)
    total_inter = sum(p.interactions for p in posts)
    return {
        "posts": len(posts),
        "total_views": total_views,
        "avg_views": mean(views),
        "median_views": median(views),
        "engagement": 100.0 * total_inter / total_views if total_views else 0.0,
        "share_rate": 100.0 * sum(p.shares for p in posts) / total_views if total_views else 0.0,
    }


def build_report(posts: list[Post], top: int = 3, by: str | None = None) -> str:
    s = summarize(posts)
    lines = [
        "# Creator Pulse report",
        "",
        f"**{s['posts']} posts** · **{fmt(s['total_views'])} views** · "
        f"**{s['engagement']:.2f}% engagement**",
        "",
        "## Key numbers",
        "",
        "| Metric | Value |",
        "|---|---|",
        f"| Average views per post | {fmt(s['avg_views'])} |",
        f"| Median views per post | {fmt(s['median_views'])} |",
        f"| Engagement rate (likes + comments + shares / views) | {s['engagement']:.2f}% |",
        f"| Share rate | {s['share_rate']:.2f}% |",
        "",
    ]

    def table(title: str, items: list[Post]) -> None:
        lines.extend([f"## {title}", "", "| # | Post | Views | Engagement |", "|---|---|---|---|"])
        for i, p in enumerate(items, 1):
            lines.append(f"| {i} | {p.title} | {fmt(p.views)} | {p.engagement_rate:.2f}% |")
        lines.append("")

    n = min(top, len(posts))
    table(f"Top {n} by views", sorted(posts, key=lambda p: p.views, reverse=True)[:n])
    table(f"Top {n} by engagement", sorted(posts, key=lambda p: p.engagement_rate, reverse=True)[:n])

    # Hidden gems: above-median engagement but below-median reach -> worth boosting or reposting.
    med_eng = median(p.engagement_rate for p in posts)
    gems = [p for p in posts if p.views < s["median_views"] and p.engagement_rate > med_eng]
    if gems:
        gems.sort(key=lambda p: p.engagement_rate, reverse=True)
        lines.extend(["## Hidden gems", "", "Strong engagement but below-median reach — good candidates to repost or boost:", ""])
        lines.extend(f"- **{p.title}** — {p.engagement_rate:.2f}% engagement on {fmt(p.views)} views" for p in gems[:n])
        lines.append("")

    if by:
        key = by.lower()
        groups: dict[str, list[Post]] = {}
        for p in posts:
            groups.setdefault(getattr(p, key, "") or "(none)", []).append(p)
        lines.extend([f"## By {key}", "", f"| {key.capitalize()} | Posts | Views | Engagement |", "|---|---|---|---|"])
        for name, items in sorted(groups.items(), key=lambda kv: -sum(p.views for p in kv[1])):
            g = summarize(items)
            lines.append(f"| {name} | {g['posts']} | {fmt(g['total_views'])} | {g['engagement']:.2f}% |")
        lines.append("")

    lines.append(f"_Generated by creator-pulse {__version__}._")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Turn a CSV of video stats into a Markdown report.")
    parser.add_argument("csv", type=Path, help="CSV with columns: title, views, likes, comments, shares (optional: platform, date)")
    parser.add_argument("-o", "--output", type=Path, help="write the report to this file instead of stdout")
    parser.add_argument("--top", type=int, default=3, help="how many posts in each ranking (default: 3)")
    parser.add_argument("--by", choices=["platform", "date"], help="add a breakdown by this column")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    args = parser.parse_args(argv)

    try:
        posts = load_posts(args.csv)
    except (OSError, ValueError) as exc:
        print(f"creator-pulse: error: {exc}", file=sys.stderr)
        return 1

    report = build_report(posts, top=max(1, args.top), by=args.by)
    if args.output:
        args.output.write_text(report, encoding="utf-8")
        print(f"Report written to {args.output}")
    else:
        sys.stdout.write(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
