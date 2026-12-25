---
name: somali-language-class-automation
description: Build, verify, and automate hallucination-free English and Arabic classes for Somali learners at scale in an authentic Gen-Z Somali teaching style. Use whenever creating structured English or Arabic micro-lessons, checking Arabic harakaat/tashkeel and English collocations, preventing AI linguistic hallucinations and broken quiz answer keys, rendering multi-channel class packs (Telegram broadcasts + native quiz polls, WhatsApp Channel posts, Substack HTML lessons, Anki/Quizlet flashcard CSVs), or generating automated multi-week spaced-repetition cohort schedules.
---

# Somali Language Class Automation

Produce reliable, hallucination-free English and Arabic lessons for large Somali student communities in warm, mobile-first Gen-Z Somali—verified by a deterministic validation gate before rendering to any channel.

## Anti-Hallucination Pipeline (Never Skip)

Always follow this exact three-stage sequence so unverified linguistics or broken quiz keys never reach students:

1. **Author one structured `LessonSpec` JSON** (grounded in [references/anti-hallucination-rubric.md](references/anti-hallucination-rubric.md) and [references/genz-somali-style-guide.md](references/genz-somali-style-guide.md)).
2. **Pass the hard verification gate** (`scripts/verify_lesson.py`). Fix every `[ERROR]` until exit code is `0`.
3. **Render all student channels from that single verified JSON** (`scripts/render_class_pack.py`)—never re-generate or manually rewrite channel copies separately.

## Workflow Selection

- **Creating a new English or Arabic micro-lesson?** -> Follow **1. Author & Verify LessonSpec**, then **2. Render Multi-Channel Class Pack**.
- **Planning a 7-day or 28/30-day automated class cohort?** -> Follow **3. Generate Automated Cohort Schedule**.
- **Connecting outputs to Telegram Bot API, WhatsApp, Substack, or Anki?** -> Read [references/channel-automation-specs.md](references/channel-automation-specs.md).

## 1. Author & Verify LessonSpec

1. Start from `templates/english-lesson.json` or `templates/arabic-lesson.json`.
2. Enforce strict linguistic rules from [references/anti-hallucination-rubric.md](references/anti-hallucination-rubric.md):
   - Keep every lesson to **1 micro-goal** and **3–6 core vocabulary items**.
   - **Arabic lessons**: Explicitly declare `dialect_tag` (`MSA (Fusha)` vs a named dialect), include complete **harakaat/tashkeel** on all A1–B2 Arabic words, examples, and dialogue turns, and provide Somali-friendly Latin transliteration (`x = ح`, `c = ع`, `q = ق`).
   - **English lessons**: Address Somali L1 traps (`p/b`, articles, collocations), ground every target word in its own example sentence, and include clear pronunciation cues.
   - **Quizzes**: Every question must set `tests_item` to an exact taught `vocabulary[].target` or `"grammar_tip"` (zero off-syllabus questions) and fit Telegram's poll length caps (`question <= 300`, `option <= 100`, `explanation <= 200`).
   - **Zero invented facts**: Never fabricate etymologies, fake idioms, or unverified citations.
3. Run the deterministic verification gate:

```bash
python3 "<skill-dir>/scripts/verify_lesson.py" --input "<lesson.json>"
```

Pass `--allow-unvoweled` only for C1 advanced Arabic reading texts. Do not publish or render until verification prints `PASS`.

## 2. Render Multi-Channel Class Pack

Generate synchronized Telegram, WhatsApp, Substack, and Anki assets from the verified JSON:

```bash
python3 "<skill-dir>/scripts/render_class_pack.py" \
  --input "<lesson.json>" \
  --outdir "<output-dir>"
```

Outputs created in `<output-dir>`:
- `telegram_post.txt` — Scannable Gen-Z Somali broadcast (auto-chunked at `<= 4096` chars).
- `telegram_polls.json` — Telegram Bot API `sendPoll` (`type: "quiz"`) JSON payloads with verified `correct_option_id` and Somali explanations.
- `whatsapp_post.txt` — Ready-to-post WhatsApp Channel/Community message with compact answer key.
- `substack_lesson.html` — Structured Substack lesson HTML (RTL Arabic support, collapsible `<details>` answers, standing Somali CTAs).
- `flashcards.csv` — UTF-8 Anki/Quizlet spaced-repetition deck.

## 3. Generate Automated Cohort Schedule

Build a deterministic weekly/monthly cohort calendar with built-in spaced repetition (Mon/Wed/Fri new micro-lessons, Tue/Thu active-recall quizzes, Sat speaking challenge, Sun weekly review):

```bash
python3 "<skill-dir>/scripts/build_cohort_schedule.py" \
  --cohort "english-a2-cohort-01" \
  --language english \
  --level A2 \
  --start "2027-01-04" \
  --days 28 \
  --time "18:00" \
  --tz "Africa/Mogadishu" \
  --outdir "<schedule-dir>"
```

Outputs `cohort_schedule.json` (with exact UTC timestamps for bot/cron triggers) and `cohort_schedule.md` (readable calendar table).

## Bundled Resources

- `scripts/verify_lesson.py` — Hard anti-hallucination gate (Arabic harakaat, script purity, example grounding, syllabus-locked quizzes, Telegram API bounds).
- `scripts/render_class_pack.py` — Single-source-of-truth multi-channel renderer (Telegram, WhatsApp, Substack HTML, Anki CSV).
- `scripts/build_cohort_schedule.py` — Timezone-aware automated cohort & spaced-repetition schedule builder.
- `references/anti-hallucination-rubric.md` — English & Arabic linguistic accuracy rules for Somali learners.
- `references/genz-somali-style-guide.md` — Authentic Gen-Z Somali teaching tone and mobile micro-lesson rules.
- `references/channel-automation-specs.md` — Telegram Bot API, WhatsApp, Substack, and Anki wiring notes.
- `templates/english-lesson.json` & `templates/arabic-lesson.json` — Verified starter templates.
