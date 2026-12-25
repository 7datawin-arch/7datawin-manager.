# Somali Agent Skills

Open-source, deterministic **Agent Skills** built for Somali creators, educators, and AI automation builders—designed to produce clean, reliable, hallucination-free workflows across Substack, Telegram, WhatsApp, and Anki.

**Ku soo dhowow!** Kaydkan waxaa ku jira **Agent Skills** diyaar ah oo la xaqiijiyay, loona dhisay hal-abuurayaasha, macallimiinta, iyo dhisayaasha **AI Automation** ee Soomaalida.

---

## Included Skills

### 1. [`somali-substack-publisher`](skills/somali-substack-publisher/SKILL.md)

Organize, style, format, schedule, and publish Somali-language Substack publications—built from real production workflows for [`dhegeysobuug.substack.com`](https://dhegeysobuug.substack.com) (Podcast-tab Somali audiobooks) and [`somaliadmin.substack.com`](https://somaliadmin.substack.com) (structured Loom video courses & `AI Automation`).

- **Non-destructive cleanup**: Unpublish posts to Drafts and hide unused nav tabs without ever deleting posts, sections, or subscribers.
- **Explicit third-party audiobook attribution**: Credits external voice/recording rights holders naturally in Somali with clean clickable hyperlinks on their name (`Xuquuqda duubista iyo codka waxaa iska leh: [Maracadde Show](...)`), never bare raw YouTube URLs.
- **Loom video course workaround**: Linked animated Loom GIF preview + native Substack CTA button (solving Substack's lack of native Loom iframe embeds).
- **Lightweight ~3s looping promo GIFs**: Portable Python + Pillow generator (`scripts/make_promo_gif.py`) with uncropped proportional cover art, animated audio waveform, and `<500 KB` adaptive palette output.
- **Deterministic post & schedule builders**: `scripts/build_substack_post.py` (HTML, Markdown, SEO metadata, standing Somali CTAs) and `scripts/plan_schedule.py` (timezone-aware native Substack scheduling with duplicate slug/URL checks).

### 2. [`somali-language-class-automation`](skills/somali-language-class-automation/SKILL.md)

Build, verify, and automate **hallucination-free English and Arabic classes** for large Somali student communities (200K+ learners) in an authentic, mobile-first **Gen-Z Somali** teaching style.

- **Hard anti-hallucination verification gate** (`scripts/verify_lesson.py`): Blocks missing Arabic harakaat/tashkeel (`تشكيل`), Latin/Arabic script contamination, ungrounded vocabulary examples, off-syllabus quiz questions, invalid answer keys, placeholder text, and Telegram poll character overflows.
- **Single source of truth -> Multi-channel pack** (`scripts/render_class_pack.py`): Deterministically renders one verified `LessonSpec` JSON into:
  - `telegram_post.txt` (mobile broadcast, auto-chunked `<= 4096` chars)
  - `telegram_polls.json` (Telegram Bot API `sendPoll` quiz payloads)
  - `whatsapp_post.txt` (WhatsApp Channel / Community lesson + compact answer key)
  - `substack_lesson.html` (RTL Arabic support, collapsible quiz answers, Somali CTAs)
  - `flashcards.csv` (Anki / Quizlet UTF-8 spaced-repetition deck)
- **Automated cohort & spaced-repetition calendar** (`scripts/build_cohort_schedule.py`): Generates 7-day or 28/30-day schedules (Mon/Wed/Fri lessons, Tue/Thu quizzes, Sat speaking challenge, Sun weekly review) with exact UTC/local timestamps.

---

## Quick Start

All bundled scripts use portable **Python 3** (`pathlib`, UTF-8). Only `make_promo_gif.py` requires Pillow (`pip install pillow`).

### Validate & Render an English or Arabic Class Pack

```bash
python3 skills/somali-language-class-automation/scripts/verify_lesson.py \
  --input skills/somali-language-class-automation/templates/arabic-lesson.json

python3 skills/somali-language-class-automation/scripts/render_class_pack.py \
  --input skills/somali-language-class-automation/templates/arabic-lesson.json \
  --outdir ./out/arabic-lesson-01
```

### Build a Somali Substack Loom Lesson & Promo GIF

```bash
python3 skills/somali-substack-publisher/scripts/build_substack_post.py \
  --type loom-lesson \
  --input skills/somali-substack-publisher/templates/loom-course-lesson.json \
  --outdir ./out/substack-lesson-01

python3 skills/somali-substack-publisher/scripts/make_promo_gif.py \
  --output ./out/promo.gif \
  --title "AI Automation Af-Soomaali" \
  --subtitle "Agent Skills & Koorsooyin Bilaash ah" \
  --badge "SOMALI ADMIN • AI AUTOMATION" \
  --footer-left "somaliadmin.substack.com" \
  --footer-pill "Baro AI Automation" \
  --theme navy-automation
```

---

## Repository Structure

```text
somali-agent-skills/
├── README.md
├── LICENSE
├── packages/
│   └── somali-substack-publisher.skill
└── skills/
    ├── somali-substack-publisher/
    │   ├── SKILL.md
    │   ├── scripts/       # build_substack_post.py, make_promo_gif.py, plan_schedule.py
    │   ├── references/    # publications-and-ctas.md, substack-editor-patterns.md
    │   └── templates/     # loom-course-lesson.json, audiobook-episode.json
    └── somali-language-class-automation/
        ├── SKILL.md
        ├── scripts/       # verify_lesson.py, render_class_pack.py, build_cohort_schedule.py
        ├── references/    # anti-hallucination-rubric.md, genz-somali-style-guide.md, channel-automation-specs.md
        └── templates/     # english-lesson.json, arabic-lesson.json
```

---

## Ecosystem & Community

- **Courses & AI Automation:** [somaliadmin.substack.com](https://somaliadmin.substack.com)
- **Somali Audiobooks (Podcasts):** [dhegeysobuug.substack.com](https://dhegeysobuug.substack.com)
- **Somali Digital Library:** [somalilibrary.substack.com](https://somalilibrary.substack.com)
- **Telegram Channels:** [@audiosomalibooks](https://t.me/audiosomalibooks) & [@Somalibooks](https://t.me/Somalibooks)
- **More Open-Source Projects:** [github.com/Faratoon](https://github.com/Faratoon)

## License

MIT License — see [LICENSE](LICENSE).
