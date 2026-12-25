#!/usr/bin/env python3
"""Deterministic anti-hallucination validator for Somali English & Arabic lessons.

Blocks broken Arabic harakaat, Latin/Arabic script contamination, ungrounded examples,
off-syllabus quiz questions, invalid answer keys, placeholders, and Telegram poll overflows.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


VALID_LANGUAGES = {"english", "arabic"}
VALID_LEVELS = {"A1", "A2", "B1", "B2", "C1"}

ARABIC_LETTER_RE = re.compile(r"[\u0621-\u064A\u0671-\u06D3]")
ARABIC_HARAKAAT_RE = re.compile(r"[\u064B-\u0652\u0670]")
LATIN_LETTER_RE = re.compile(r"[A-Za-z]")
PLACEHOLDER_RE = re.compile(r"\b(TODO|TBD|FIXME|LOREM IPSUM)\b|\[insert\b|\[placeholder\b", re.IGNORECASE)

# Strip Arabic diacritics for matching target word inside example sentence
STRIP_HARAKAAT_RE = re.compile(r"[\u064B-\u065F\u0670\u06D6-\u06ED]")


def strip_arabic_diacritics(text: str) -> str:
    return STRIP_HARAKAAT_RE.sub("", text)


def normalize_arabic_for_match(text: str) -> str:
    s = strip_arabic_diacritics(text)
    s = s.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ى", "ي").replace("ة", "ه")
    return s


def check_placeholders(obj: Any, path: str, errors: list[str]) -> None:
    if isinstance(obj, str):
        if PLACEHOLDER_RE.search(obj):
            errors.append(f"{path}: contains unfinished placeholder text")
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            check_placeholders(item, f"{path}[{i}]", errors)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            check_placeholders(v, f"{path}.{k}", errors)


def verify_spec(data: dict[str, Any], allow_unvoweled: bool = False) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    check_placeholders(data, "lesson", errors)

    required_str = [
        "lesson_id",
        "language",
        "level",
        "title_somali",
        "micro_goal_somali",
        "hook_somali",
        "homework_somali",
    ]
    for field in required_str:
        if not isinstance(data.get(field), str) or not data[field].strip():
            errors.append(f"Missing or empty required string field: '{field}'")

    language = str(data.get("language", "")).strip().lower()
    if language not in VALID_LANGUAGES:
        errors.append(f"Invalid language '{language}'; must be one of {sorted(VALID_LANGUAGES)}")

    level = str(data.get("level", "")).strip().upper()
    if level not in VALID_LEVELS:
        errors.append(f"Invalid CEFR level '{level}'; must be one of {sorted(VALID_LEVELS)}")

    if language == "arabic":
        dialect_tag = str(data.get("dialect_tag", "")).strip()
        if not dialect_tag:
            errors.append("Arabic lessons require 'dialect_tag' (e.g. 'MSA (Fusha)' or 'Egyptian') to prevent MSA/dialect mixing")

    # Vocabulary checks
    vocab = data.get("vocabulary")
    taught_targets: set[str] = set()
    if not isinstance(vocab, list) or not (3 <= len(vocab) <= 6):
        errors.append("Field 'vocabulary' must contain 3 to 6 core items (bite-sized micro-lesson rule)")
    else:
        for idx, item in enumerate(vocab, start=1):
            prefix = f"vocabulary[{idx}]"
            if not isinstance(item, dict):
                errors.append(f"{prefix}: must be an object")
                continue

            target = str(item.get("target", "")).strip()
            somali_meaning = str(item.get("somali_meaning", "")).strip()
            pron = str(item.get("pronunciation", "")).strip()
            ex_target = str(item.get("example_target", "")).strip()
            ex_somali = str(item.get("example_somali", "")).strip()

            for fname, val in (
                ("target", target),
                ("somali_meaning", somali_meaning),
                ("pronunciation", pron),
                ("example_target", ex_target),
                ("example_somali", ex_somali),
            ):
                if not val:
                    errors.append(f"{prefix}.{fname}: required and non-empty")

            if not target:
                continue

            if target in taught_targets:
                errors.append(f"{prefix}.target: duplicate vocabulary item '{target}'")
            taught_targets.add(target)

            if language == "arabic":
                if not ARABIC_LETTER_RE.search(target):
                    errors.append(f"{prefix}.target: must contain Arabic script")
                if LATIN_LETTER_RE.search(target):
                    errors.append(f"{prefix}.target: Latin letter contamination inside Arabic field '{target}'")
                if not allow_unvoweled and not ARABIC_HARAKAAT_RE.search(target):
                    errors.append(f"{prefix}.target: missing Arabic harakaat/tashkeel on '{target}'")

                if ex_target:
                    if not ARABIC_LETTER_RE.search(ex_target):
                        errors.append(f"{prefix}.example_target: must contain Arabic script")
                    if LATIN_LETTER_RE.search(ex_target):
                        errors.append(f"{prefix}.example_target: Latin letter contamination inside Arabic sentence")
                    if not allow_unvoweled and not ARABIC_HARAKAAT_RE.search(ex_target):
                        errors.append(f"{prefix}.example_target: missing Arabic harakaat/tashkeel on example sentence")

                if pron and ARABIC_LETTER_RE.search(pron):
                    errors.append(f"{prefix}.pronunciation: transliteration must use Somali-friendly Latin letters, not Arabic script")

                # Verify target root/word appears in its own example
                if ex_target:
                    norm_target = normalize_arabic_for_match(target)
                    norm_ex = normalize_arabic_for_match(ex_target)
                    core_tokens = [tok for tok in re.split(r"\s+", norm_target) if len(tok) >= 2]
                    if core_tokens and not any(tok in norm_ex for tok in core_tokens):
                        warnings.append(f"{prefix}: target '{target}' does not appear verbatim in example_target (check agreement/conjugation)")

            elif language == "english":
                if ARABIC_LETTER_RE.search(target):
                    errors.append(f"{prefix}.target: unexpected Arabic script in English lesson")
                if ex_target:
                    target_words = [w.lower() for w in re.findall(r"[A-Za-z']+", target) if len(w) >= 3]
                    ex_lower = ex_target.lower()
                    if target_words and not any(w[:4] in ex_lower for w in target_words):
                        errors.append(
                            f"{prefix}: target '{target}' is not grounded in its own example_target '{ex_target}'"
                        )

    # Grammar tip checks
    gtip = data.get("grammar_tip")
    if not isinstance(gtip, dict):
        errors.append("Missing required object: 'grammar_tip'")
    else:
        for f in ("title_somali", "rule_somali", "correct_example", "common_mistake"):
            if not str(gtip.get(f, "")).strip():
                errors.append(f"grammar_tip.{f}: required and non-empty")

    # Dialogue checks
    dialogue = data.get("dialogue")
    if not isinstance(dialogue, list) or not (2 <= len(dialogue) <= 8):
        errors.append("Field 'dialogue' must contain 2 to 8 natural turns")
    else:
        for idx, turn in enumerate(dialogue, start=1):
            prefix = f"dialogue[{idx}]"
            if not isinstance(turn, dict):
                errors.append(f"{prefix}: must be an object")
                continue
            for f in ("speaker", "target_line", "somali_line"):
                if not str(turn.get(f, "")).strip():
                    errors.append(f"{prefix}.{f}: required and non-empty")
            if language == "arabic":
                tl = str(turn.get("target_line", ""))
                if tl and LATIN_LETTER_RE.search(tl):
                    errors.append(f"{prefix}.target_line: Latin letter contamination inside Arabic dialogue")
                if tl and not allow_unvoweled and not ARABIC_HARAKAAT_RE.search(tl):
                    errors.append(f"{prefix}.target_line: missing harakaat/tashkeel in Arabic dialogue")

    # Quiz & Answer Key checks (including Telegram Bot API sendPoll limits!)
    quiz = data.get("quiz")
    if not isinstance(quiz, list) or not (2 <= len(quiz) <= 5):
        errors.append("Field 'quiz' must contain 2 to 5 verified questions")
    else:
        allowed_refs = set(taught_targets) | {"grammar_tip"}
        for idx, q in enumerate(quiz, start=1):
            prefix = f"quiz[{idx}]"
            if not isinstance(q, dict):
                errors.append(f"{prefix}: must be an object")
                continue
            question = str(q.get("question_somali", "")).strip()
            options = q.get("options")
            correct_idx = q.get("correct_index")
            explanation = str(q.get("explanation_somali", "")).strip()
            tests_item = str(q.get("tests_item", "")).strip()

            if not question:
                errors.append(f"{prefix}.question_somali: required")
            elif len(question) > 300:
                errors.append(f"{prefix}.question_somali: {len(question)} chars exceeds Telegram poll limit (300)")

            if not isinstance(options, list) or not (3 <= len(options) <= 4):
                errors.append(f"{prefix}.options: must have 3 or 4 choices")
            else:
                cleaned = [str(o).strip() for o in options]
                if any(not o for o in cleaned):
                    errors.append(f"{prefix}.options: empty option found")
                if len(set(o.lower() for o in cleaned)) != len(cleaned):
                    errors.append(f"{prefix}.options: duplicate options found")
                for o_i, opt in enumerate(cleaned):
                    if len(opt) > 100:
                        errors.append(f"{prefix}.options[{o_i}]: exceeds Telegram poll option limit (100 chars)")

                if not isinstance(correct_idx, int) or isinstance(correct_idx, bool) or not (0 <= correct_idx < len(cleaned)):
                    errors.append(f"{prefix}.correct_index: must be valid integer index 0..{len(cleaned) - 1}")

            if not explanation:
                errors.append(f"{prefix}.explanation_somali: required so students learn why the answer is right")
            elif len(explanation) > 200:
                errors.append(f"{prefix}.explanation_somali: {len(explanation)} chars exceeds Telegram poll explanation limit (200)")

            if not tests_item:
                errors.append(f"{prefix}.tests_item: must cite a taught vocabulary 'target' or 'grammar_tip'")
            elif tests_item not in allowed_refs:
                errors.append(
                    f"{prefix}.tests_item: '{tests_item}' is NOT in this lesson's taught vocabulary or 'grammar_tip' (off-syllabus quiz blocked)"
                )

    # Verification metadata recommendation
    if not data.get("verified_sources"):
        warnings.append("Consider adding 'verified_sources' (dictionary/curriculum references) for auditability")

    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify a Somali English/Arabic LessonSpec JSON against hallucinations.")
    parser.add_argument("--input", required=True, help="Path to LessonSpec JSON file")
    parser.add_argument("--allow-unvoweled", action="store_true", help="Allow unvoweled Arabic (C1 advanced only)")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit machine-readable JSON report")
    args = parser.parse_args()

    in_path = Path(args.input)
    if not in_path.exists():
        print(f"ERROR: File not found: {in_path}", file=sys.stderr)
        return 1

    data = json.loads(in_path.read_text(encoding="utf-8"))
    errors, warnings = verify_spec(data, allow_unvoweled=args.allow_unvoweled)

    if args.as_json:
        print(json.dumps({"ok": not errors, "errors": errors, "warnings": warnings}, ensure_ascii=False, indent=2))
    else:
        if errors:
            print(f"FAIL: {in_path} ({len(errors)} error(s), {len(warnings)} warning(s))", file=sys.stderr)
            for e in errors:
                print(f"  [ERROR] {e}", file=sys.stderr)
            for w in warnings:
                print(f"  [WARN]  {w}", file=sys.stderr)
        else:
            print(f"PASS: {in_path} (0 errors, {len(warnings)} warning(s))")
            for w in warnings:
                print(f"  [WARN]  {w}")

    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
