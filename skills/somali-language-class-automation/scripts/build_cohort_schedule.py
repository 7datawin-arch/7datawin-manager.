#!/usr/bin/env python3
"""Generate deterministic multi-week automated schedules for Somali English & Arabic cohorts.

Built-in spaced-repetition weekly cadence:
  - Mon / Wed / Fri: New Micro-Lesson (lesson)
  - Tue / Thu:       Interactive Quiz & Flashcard Drill (practice_quiz)
  - Sat:             Real-Life Dialogue & Voice-Note Challenge (speaking_challenge)
  - Sun:             Weekly Spaced-Repetition Review (weekly_review)
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo


WEEKDAY_SLOTS = {
    0: ("lesson", "Cashar Cusub (Micro-Lesson)", ["telegram", "whatsapp", "substack"]),
    1: ("practice_quiz", "Quiz & Ku-celcelis (Active Recall)", ["telegram_poll", "whatsapp"]),
    2: ("lesson", "Cashar Cusub (Micro-Lesson)", ["telegram", "whatsapp", "substack"]),
    3: ("practice_quiz", "Quiz & Ku-celcelis (Active Recall)", ["telegram_poll", "whatsapp"]),
    4: ("lesson", "Cashar Cusub (Micro-Lesson)", ["telegram", "whatsapp", "substack"]),
    5: ("speaking_challenge", "Tijaabo Hadal / Voice-Note Challenge", ["telegram", "whatsapp"]),
    6: ("weekly_review", "Dib-u-eegis Todobaadle (Spaced Repetition)", ["telegram", "whatsapp", "flashcards_csv"]),
}


def main() -> int:
    parser = argparse.ArgumentParser(description="Build an automated Somali English/Arabic cohort schedule.")
    parser.add_argument("--cohort", required=True, help="Cohort name (e.g., english-a2-cohort-01)")
    parser.add_argument("--language", required=True, choices=["english", "arabic"])
    parser.add_argument("--level", required=True, choices=["A1", "A2", "B1", "B2", "C1"])
    parser.add_argument("--start", required=True, help="Start date YYYY-MM-DD")
    parser.add_argument("--days", type=int, default=28, help="Number of cohort days (default: 28)")
    parser.add_argument("--time", default="18:00", help="Daily broadcast local time HH:MM (default: 18:00)")
    parser.add_argument("--tz", default="Africa/Mogadishu", help="IANA timezone (default: Africa/Mogadishu)")
    parser.add_argument("--outdir", required=True, help="Output directory for cohort_schedule.json and .md")
    args = parser.parse_args()

    tz = ZoneInfo(args.tz)
    hour, minute = (int(x) for x in args.time.split(":"))
    start_dt = datetime.strptime(args.start, "%Y-%m-%d").replace(hour=hour, minute=minute, tzinfo=tz)

    lesson_num = 0
    week_lessons: list[str] = []
    schedule: list[dict] = []

    for offset in range(args.days):
        dt = start_dt + timedelta(days=offset)
        utc_dt = dt.astimezone(ZoneInfo("UTC"))
        slot_type, label, channels = WEEKDAY_SLOTS[dt.weekday()]

        lesson_ref = ""
        review_refs: list[str] = []
        if slot_type == "lesson":
            lesson_num += 1
            lesson_ref = f"{args.language[:2].upper()}-{args.level}-L{lesson_num:02d}"
            week_lessons.append(lesson_ref)
        elif slot_type == "practice_quiz" and week_lessons:
            review_refs = [week_lessons[-1]]
        elif slot_type == "speaking_challenge" and week_lessons:
            review_refs = list(week_lessons)
        elif slot_type == "weekly_review":
            review_refs = list(week_lessons)
            week_lessons = []

        schedule.append(
            {
                "day": offset + 1,
                "dateLocal": dt.strftime("%Y-%m-%d (%a)"),
                "timeLocal": dt.strftime(f"%H:%M {args.tz}"),
                "scheduleUtc": utc_dt.strftime("%Y-%m-%dT%H:%MZ"),
                "slotType": slot_type,
                "labelSomali": label,
                "lessonId": lesson_ref or None,
                "reviewLessonIds": review_refs,
                "channels": channels,
            }
        )

    out_dir = Path(args.outdir)
    out_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "cohort": args.cohort,
        "language": args.language,
        "level": args.level,
        "timezone": args.tz,
        "totalDays": args.days,
        "totalNewLessons": lesson_num,
        "events": schedule,
    }
    json_path = out_dir / "cohort_schedule.json"
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    md_lines = [
        f"# Cohort Schedule: {args.cohort} ({args.language.title()} {args.level})",
        "",
        f"- **Timezone:** `{args.tz}` | **Broadcast time:** `{args.time}`",
        f"- **Total days:** {args.days} | **New micro-lessons:** {lesson_num}",
        "",
        "| Day | Date | UTC | Activity | Lesson / Review | Channels |",
        "|---|---|---|---|---|---|",
    ]
    for ev in schedule:
        ref = ev["lessonId"] or (", ".join(ev["reviewLessonIds"]) if ev["reviewLessonIds"] else "—")
        md_lines.append(
            f"| {ev['day']} | {ev['dateLocal']} | `{ev['scheduleUtc']}` | {ev['labelSomali']} | "
            f"`{ref}` | {', '.join(ev['channels'])} |"
        )

    md_path = out_dir / "cohort_schedule.md"
    md_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    print(f"OK: Generated {args.days}-day cohort schedule ({lesson_num} lessons) -> {json_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
