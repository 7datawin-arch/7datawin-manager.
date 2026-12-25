#!/usr/bin/env python3
"""Render one verified LessonSpec JSON into multi-channel Somali class assets.

Generates:
  - telegram_post.txt     (mobile-first Gen-Z Somali broadcast, <=4096 chars per chunk)
  - telegram_polls.json   (Telegram Bot API sendPoll quiz payloads)
  - whatsapp_post.txt     (WhatsApp Channel / Community formatted lesson)
  - substack_lesson.html  (Substack lesson HTML with collapsible quiz answers & Somali CTAs)
  - flashcards.csv        (Anki / Quizlet UTF-8 spaced-repetition deck)
"""

from __future__ import annotations

import argparse
import csv
import html
import json
import sys
from pathlib import Path
from typing import Any

# Import sibling deterministic validator
SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from verify_lesson import verify_spec  # noqa: E402


TELEGRAM_MAX_CHARS = 4096


def chunk_message(text: str, limit: int = TELEGRAM_MAX_CHARS) -> list[str]:
    if len(text) <= limit:
        return [text]
    chunks: list[str] = []
    cur = ""
    for para in text.split("\n\n"):
        candidate = f"{cur}\n\n{para}".strip() if cur else para
        if len(candidate) <= limit:
            cur = candidate
        else:
            if cur:
                chunks.append(cur)
            cur = para
    if cur:
        chunks.append(cur)
    return chunks


def render_telegram_text(data: dict[str, Any]) -> str:
    lang_badge = "🇬🇧 ENGLISH" if data["language"].lower() == "english" else f"🇸🇦 CARABI ({data.get('dialect_tag', 'MSA')})"
    lines = [
        f"🔥 {data['title_somali']}",
        f"📌 {lang_badge} • Heerka {data['level'].upper()} • Casharka #{data['lesson_id']}",
        "",
        data["hook_somali"],
        "",
        f"🎯 Hadafka maanta: {data['micro_goal_somali']}",
        "",
        "📚 ERAYADA & WEERAHA MAANTA:",
    ]
    for i, v in enumerate(data["vocabulary"], start=1):
        lines.append(f"{i}. {v['target']} — ({v['pronunciation']})")
        lines.append(f"   🇸🇴 {v['somali_meaning']}")
        lines.append(f"   💬 Tusaale: {v['example_target']}")
        lines.append(f"   ↳ {v['example_somali']}")
        lines.append("")

    g = data["grammar_tip"]
    lines.extend(
        [
            f"💡 XEEBTA NAXWAHA — {g['title_somali']}:",
            g["rule_somali"],
            f"✅ Sax: {g['correct_example']}",
            f"❌ Qalad badan: {g['common_mistake']}",
            "",
            "🗣️ WADA-HADAL GAABAN (REAL LIFE):",
        ]
    )
    for t in data["dialogue"]:
        lines.append(f"• {t['speaker']}: {t['target_line']}")
        lines.append(f"  ({t['somali_line']})")

    lines.extend(
        [
            "",
            f"📝 LAYLIGAAGA MAANTA: {data['homework_somali']}",
            "",
            "👇 Hoos u deg oo ka jawaab Quiz-ka si aad isku tijaabiso!",
            "🔗 Koorsooyin & AI Automation: https://somaliadmin.substack.com | GitHub: https://github.com/Faratoon",
        ]
    )
    return "\n".join(lines).strip() + "\n"


def render_telegram_polls(data: dict[str, Any]) -> list[dict[str, Any]]:
    polls = []
    for i, q in enumerate(data["quiz"], start=1):
        polls.append(
            {
                "question": f"Q{i}: {q['question_somali']}",
                "options": q["options"],
                "type": "quiz",
                "is_anonymous": True,
                "correct_option_id": q["correct_index"],
                "explanation": q["explanation_somali"],
                "tests_item": q["tests_item"],
            }
        )
    return polls


def render_whatsapp_text(data: dict[str, Any]) -> str:
    lang_badge = "ENGLISH" if data["language"].lower() == "english" else f"CARABI ({data.get('dialect_tag', 'MSA')})"
    lines = [
        f"*{data['title_somali']}*",
        f"_{lang_badge} | Heerka {data['level'].upper()} | #{data['lesson_id']}_",
        "",
        data["hook_somali"],
        "",
        f"*Hadafka maanta:* {data['micro_goal_somali']}",
        "",
        "*Erayada Maanta:*",
    ]
    for i, v in enumerate(data["vocabulary"], start=1):
        lines.append(f"{i}. *{v['target']}* ({v['pronunciation']}) = {v['somali_meaning']}")
        lines.append(f"   Tusaale: {v['example_target']}")
        lines.append(f"   Af-Soomaali: {v['example_somali']}")

    g = data["grammar_tip"]
    lines.extend(
        [
            "",
            f"*Naxwaha Fudud — {g['title_somali']}:*",
            g["rule_somali"],
            f"Sax: {g['correct_example']}",
            f"Ka digtoonow: {g['common_mistake']}",
            "",
            "*Wada-hadal Gaaban:*",
        ]
    )
    for t in data["dialogue"]:
        lines.append(f"- *{t['speaker']}:* {t['target_line']} ({t['somali_line']})")

    lines.extend(["", "*Quiz Degdeg ah (Jawaabaha hoos ka eeg):*"])
    answers = []
    letters = ["A", "B", "C", "D"]
    for i, q in enumerate(data["quiz"], start=1):
        lines.append(f"{i}) {q['question_somali']}")
        for idx, opt in enumerate(q["options"]):
            lines.append(f"   {letters[idx]}) {opt}")
        ans_letter = letters[q["correct_index"]]
        answers.append(f"{i}-{ans_letter} ({q['explanation_somali']})")

    lines.extend(
        [
            "",
            f"*Layliga Maanta:* {data['homework_somali']}",
            "",
            "*Furaha Jawaabaha:* " + " | ".join(answers),
        ]
    )
    return "\n".join(lines).strip() + "\n"


def render_substack_html(data: dict[str, Any]) -> str:
    esc = html.escape
    is_ar = data["language"].lower() == "arabic"
    dir_attr = ' dir="rtl" lang="ar"' if is_ar else ' lang="en"'
    lang_label = f"Carabi — {data.get('dialect_tag', 'MSA')}" if is_ar else "English"

    rows = []
    for v in data["vocabulary"]:
        rows.append(
            "  <tr>\n"
            f"    <td{dir_attr}><strong>{esc(v['target'])}</strong></td>\n"
            f"    <td>{esc(v['pronunciation'])}</td>\n"
            f"    <td>{esc(v['somali_meaning'])}</td>\n"
            f"    <td><span{dir_attr}>{esc(v['example_target'])}</span><br /><em>{esc(v['example_somali'])}</em></td>\n"
            "  </tr>"
        )

    dialogue_items = []
    for t in data["dialogue"]:
        dialogue_items.append(
            f"  <li><strong>{esc(t['speaker'])}:</strong> <span{dir_attr}>{esc(t['target_line'])}</span> "
            f"— <em>{esc(t['somali_line'])}</em></li>"
        )

    letters = ["A", "B", "C", "D"]
    quiz_blocks = []
    answer_items = []
    for i, q in enumerate(data["quiz"], start=1):
        opts = "".join(f"<li>{letters[idx]}) {esc(opt)}</li>" for idx, opt in enumerate(q["options"]))
        quiz_blocks.append(f"<p><strong>{i}. {esc(q['question_somali'])}</strong></p><ul>{opts}</ul>")
        ans_l = letters[q["correct_index"]]
        ans_text = q["options"][q["correct_index"]]
        answer_items.append(
            f"  <li><strong>Q{i}: {ans_l} ({esc(ans_text)})</strong> — {esc(q['explanation_somali'])}</li>"
        )

    g = data["grammar_tip"]
    return (
        f"<p><strong>{esc(lang_label)} • Heerka {esc(data['level'].upper())} • Casharka #{esc(data['lesson_id'])}</strong></p>\n"
        f"<p>{esc(data['hook_somali'])}</p>\n"
        f"<p><strong>🎯 Hadafka maanta:</strong> {esc(data['micro_goal_somali'])}</p>\n\n"
        "<h3>📚 Erayada &amp; Weeraha Maanta</h3>\n"
        "<table>\n"
        "  <thead><tr><th>Eray / Weer</th><th>Ku-dhawaaqis</th><th>Af-Soomaali</th><th>Tusaale</th></tr></thead>\n"
        "  <tbody>\n"
        + "\n".join(rows)
        + "\n  </tbody>\n</table>\n\n"
        f"<h3>💡 Naxwaha Fudud: {esc(g['title_somali'])}</h3>\n"
        f"<p>{esc(g['rule_somali'])}</p>\n"
        "<ul>\n"
        f"  <li>✅ <strong>Sax:</strong> <span{dir_attr}>{esc(g['correct_example'])}</span></li>\n"
        f"  <li>❌ <strong>Qalad caan ah:</strong> {esc(g['common_mistake'])}</li>\n"
        "</ul>\n\n"
        "<h3>🗣️ Wada-hadal Gaaban</h3>\n"
        "<ul>\n"
        + "\n".join(dialogue_items)
        + "\n</ul>\n\n"
        "<h3>🧪 Quiz Degdeg ah</h3>\n"
        + "\n".join(quiz_blocks)
        + "\n<details><summary><strong>🔍 Furaha Jawaabaha (Riix si aad u aragto)</strong></summary>\n<ol>\n"
        + "\n".join(answer_items)
        + "\n</ol></details>\n\n"
        f"<p><strong>📝 Layliga Maanta:</strong> {esc(data['homework_somali'])}</p>\n\n"
        "<hr />\n"
        "<p><strong>Ku biir bulshada &amp; ilaha kale:</strong></p>\n"
        "<ul>\n"
        '  <li>🎓 <strong>Koorsooyin &amp; AI Automation:</strong> <a href="https://somaliadmin.substack.com">somaliadmin.substack.com</a></li>\n'
        '  <li>💻 <strong>Mashaariicda &amp; Skills (GitHub):</strong> <a href="https://github.com/Faratoon">github.com/Faratoon</a></li>\n'
        '  <li>🎧 <strong>Buugaag Cod ah:</strong> <a href="https://dhegeysobuug.substack.com">dhegeysobuug.substack.com</a></li>\n'
        '  <li>📚 <strong>Maktabadda Soomaalida:</strong> <a href="https://somalilibrary.substack.com">somalilibrary.substack.com</a></li>\n'
        '  <li>📲 <strong>Telegram:</strong> <a href="https://t.me/audiosomalibooks">@audiosomalibooks</a> &amp; <a href="https://t.me/Somalibooks">@Somalibooks</a></li>\n'
        "</ul>\n"
    )


def write_flashcards_csv(data: dict[str, Any], out_path: Path) -> None:
    tags = f"somali-class,{data['language'].lower()},{data['level'].upper()},{data['lesson_id']}"
    with out_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Front", "Back", "Pronunciation", "Example", "Example_Somali", "Language", "Level", "Tags"])
        for v in data["vocabulary"]:
            writer.writerow(
                [
                    v["target"],
                    v["somali_meaning"],
                    v["pronunciation"],
                    v["example_target"],
                    v["example_somali"],
                    data["language"],
                    data["level"],
                    tags,
                ]
            )


def main() -> int:
    parser = argparse.ArgumentParser(description="Render a verified Somali English/Arabic class pack for all channels.")
    parser.add_argument("--input", required=True, help="Path to LessonSpec JSON")
    parser.add_argument("--outdir", required=True, help="Output directory")
    parser.add_argument("--allow-unvoweled", action="store_true", help="Allow unvoweled Arabic (C1 only)")
    parser.add_argument("--skip-verify", action="store_true", help="Bypass verification gate (not recommended)")
    args = parser.parse_args()

    in_path = Path(args.input)
    if not in_path.exists():
        print(f"ERROR: File not found: {in_path}", file=sys.stderr)
        return 1

    data = json.loads(in_path.read_text(encoding="utf-8"))

    if not args.skip_verify:
        errors, warnings = verify_spec(data, allow_unvoweled=args.allow_unvoweled)
        if errors:
            print("BLOCKED: Lesson failed anti-hallucination verification:", file=sys.stderr)
            for err in errors:
                print(f"  [ERROR] {err}", file=sys.stderr)
            return 1
        for w in warnings:
            print(f"  [WARN] {w}")

    out_dir = Path(args.outdir)
    out_dir.mkdir(parents=True, exist_ok=True)

    tg_text = render_telegram_text(data)
    tg_chunks = chunk_message(tg_text, TELEGRAM_MAX_CHARS)
    if len(tg_chunks) == 1:
        (out_dir / "telegram_post.txt").write_text(tg_chunks[0], encoding="utf-8")
    else:
        for idx, ch in enumerate(tg_chunks, start=1):
            (out_dir / f"telegram_post_part{idx}.txt").write_text(ch + "\n", encoding="utf-8")
        (out_dir / "telegram_post.txt").write_text(tg_text, encoding="utf-8")

    polls = render_telegram_polls(data)
    (out_dir / "telegram_polls.json").write_text(json.dumps(polls, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out_dir / "whatsapp_post.txt").write_text(render_whatsapp_text(data), encoding="utf-8")
    (out_dir / "substack_lesson.html").write_text(render_substack_html(data), encoding="utf-8")
    write_flashcards_csv(data, out_dir / "flashcards.csv")

    print(
        f"OK: Rendered class pack in {out_dir} "
        f"(telegram_post.txt [{len(tg_chunks)} chunk(s)], telegram_polls.json [{len(polls)} polls], "
        f"whatsapp_post.txt, substack_lesson.html, flashcards.csv)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
