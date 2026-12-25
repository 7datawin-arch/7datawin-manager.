#!/usr/bin/env python3
"""Plan and validate native Substack publishing schedules from a JSON list of posts/lessons.

Generates exact UTC and local timestamps (default: Mon/Thu 10:00 America/Edmonton),
checks for duplicate slugs/URLs, and exports JSON + Markdown calendar views.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo


WEEKDAY_MAP = {
    "mon": 0,
    "tue": 1,
    "wed": 2,
    "thu": 3,
    "fri": 4,
    "sat": 5,
    "sun": 6,
}


def parse_weekdays(spec: str) -> set[int]:
    days: set[int] = set()
    for token in spec.split(","):
        key = token.strip().lower()[:3]
        if key not in WEEKDAY_MAP:
            raise ValueError(f"Unknown weekday token: '{token}'")
        days.add(WEEKDAY_MAP[key])
    if not days:
        raise ValueError("At least one weekday is required")
    return days


def next_slots(start_date: str, time_hm: str, tz_name: str, weekdays: set[int], count: int) -> list[datetime]:
    tz = ZoneInfo(tz_name)
    hour, minute = (int(x) for x in time_hm.split(":"))
    cur = datetime.strptime(start_date, "%Y-%m-%d").replace(hour=hour, minute=minute, tzinfo=tz)
    slots: list[datetime] = []
    while len(slots) < count:
        if cur.weekday() in weekdays:
            slots.append(cur)
        cur = cur + timedelta(days=1)
    return slots


def main() -> int:
    parser = argparse.ArgumentParser(description="Build a verified Substack native scheduling plan.")
    parser.add_argument("--input", required=True, help="Input JSON array of posts/lessons")
    parser.add_argument("--output-json", required=True, help="Output schedule JSON path")
    parser.add_argument("--output-md", default="", help="Optional Markdown summary table path")
    parser.add_argument("--start", required=True, help="Start date YYYY-MM-DD (inclusive)")
    parser.add_argument("--days", default="mon,thu", help="Comma-separated weekdays (default: mon,thu)")
    parser.add_argument("--time", default="10:00", help="Local publish time HH:MM (default: 10:00)")
    parser.add_argument("--tz", default="America/Edmonton", help="IANA timezone (default: America/Edmonton)")
    args = parser.parse_args()

    in_path = Path(args.input)
    if not in_path.exists():
        print(f"ERROR: Input file not found: {in_path}", file=sys.stderr)
        return 1

    items = json.loads(in_path.read_text(encoding="utf-8"))
    if not isinstance(items, list) or not items:
        print("ERROR: Input JSON must be a non-empty array", file=sys.stderr)
        return 1

    weekdays = parse_weekdays(args.days)
    slots = next_slots(args.start, args.time, args.tz, weekdays, len(items))

    seen_slugs: set[str] = set()
    seen_urls: set[str] = set()
    errors: list[str] = []
    planned: list[dict] = []

    for idx, (item, local_dt) in enumerate(zip(items, slots), start=1):
        utc_dt = local_dt.astimezone(ZoneInfo("UTC"))
        slug = str(item.get("slug", "")).strip()
        url = str(item.get("loomUrl") or item.get("url") or "").strip()

        if slug:
            if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
                errors.append(f"Item #{idx}: invalid ASCII slug '{slug}'")
            if slug in seen_slugs:
                errors.append(f"Item #{idx}: duplicate slug '{slug}'")
            seen_slugs.add(slug)

        if url:
            if url in seen_urls:
                errors.append(f"Item #{idx}: duplicate URL '{url}'")
            seen_urls.add(url)

        entry = dict(item)
        entry["slotNumber"] = idx
        entry["scheduleUtc"] = utc_dt.strftime("%Y-%m-%dT%H:%M")
        entry["scheduleLocal"] = local_dt.strftime(f"%a, %b %d, %Y, %I:%M %p ({args.tz}, UTC%z)")
        planned.append(entry)

    if errors:
        print("SCHEDULE VALIDATION FAILED:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    out_json = Path(args.output_json)
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(planned, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if args.output_md:
        md_lines = [
            f"# Substack Schedule Plan ({args.tz})",
            "",
            "| # | Local Time | UTC | Title | Slug |",
            "|---|---|---|---|---|",
        ]
        for row in planned:
            md_lines.append(
                f"| {row['slotNumber']} | {row['scheduleLocal']} | `{row['scheduleUtc']}` | "
                f"{row.get('title', '')} | `{row.get('slug', '')}` |"
            )
        out_md = Path(args.output_md)
        out_md.parent.mkdir(parents=True, exist_ok=True)
        out_md.write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    print(f"OK: Planned {len(planned)} Substack slots -> {out_json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
