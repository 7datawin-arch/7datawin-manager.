# Multi-Channel Automation Specs (Telegram, WhatsApp, Substack, Anki)

## 1. Telegram Bot API Automation

`scripts/render_class_pack.py` outputs:
- `telegram_post.txt` (auto-chunked to `<= 4096` chars if needed, matching Telegram `sendMessage` limit).
- `telegram_polls.json` (array of `sendPoll` payloads with `type: "quiz"`, validated against Telegram's strict limits: `question <= 300 chars`, each `option <= 100 chars`, `explanation <= 200 chars`).

### Example Bot API Delivery Sequence

1. Send `telegram_post.txt` via `POST /bot<TOKEN>/sendMessage` (`chat_id` = class channel/group).
2. Wait 2–3 seconds, then iterate over `telegram_polls.json` and call `POST /bot<TOKEN>/sendPoll` for each quiz item so students get immediate green/red feedback and Somali explanations.
3. Never hardcode bot tokens inside lesson files or repositories; load `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` from environment variables or saved secrets.

## 2. WhatsApp Channels & Communities

- Use `whatsapp_post.txt` (`*bold*`, `_italic_`, clean numbered lines).
- Quiz answer key sits at the bottom in one compact line so students can try answering first before checking.

## 3. Substack Structured Archive

- Use `substack_lesson.html` to publish a permanent searchable archive on `somaliadmin.substack.com`.
- Includes RTL (`dir="rtl" lang="ar"`) attributes automatically for Arabic lessons, a clean vocabulary table, a collapsible `<details>` answer key, and standing Somali CTAs (`somaliadmin.substack.com`, `github.com/Faratoon`, `dhegeysobuug.substack.com`, `somalilibrary.substack.com`, `@audiosomalibooks`, `@Somalibooks`).

## 4. Spaced-Repetition Flashcards (Anki / Quizlet)

- Import `flashcards.csv` directly into Anki or Quizlet (UTF-8 encoded with Arabic harakaat preserved).
- Combine with `scripts/build_cohort_schedule.py` Sunday `weekly_review` slots so students review all 3 lessons from that week before starting new vocabulary on Monday.
