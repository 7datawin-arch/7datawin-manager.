---
name: somali-substack-publisher
description: Organize, style, format, schedule, and publish Somali-language Substack publications including dhegeysobuug.substack.com (Podcast-tab audiobooks) and somaliadmin.substack.com (Loom video courses and AI Automation). Use when creating or polishing Somali Substack drafts, publishing audiobooks via the Podcasting Manager, embedding Loom lessons without native iframes (linked animated GIF + native CTA button), generating lightweight ~3-second editorial promo GIFs or Somali infographics, performing non-destructive cleanups, configuring SEO metadata/slugs/tags, or batch-scheduling posts natively on Substack.
---

# Somali Substack Publisher

Publish clean, mobile-friendly, algorithm-ready Somali Substack posts, video courses, and audiobook episodes without destructive edits or broken embeds.

## Core Rules

1. **Route to the right publication and tab** (details in [references/publications-and-ctas.md](references/publications-and-ctas.md)):
   - `dhegeysobuug.substack.com` -> Exclusively Somali audiobooks uploaded via the **Podcast tab / Podcasting Manager**, never plain text posts with inserted audio.
   - `somaliadmin.substack.com` -> Structured courses (Loom video series) and `AI Automation` posts; always promote `https://github.com/Faratoon` in AI Automation posts, drafts, and CTAs.
2. **Third-party audiobook attribution (permanent rule)**: When an audiobook recording or voice belongs to a third party (such as `Maracadde Show`), NEVER display their YouTube playlist as a bare raw URL (`YouTube Playlist: https://...`) or present it as the publication owner's own YouTube channel. Always explicitly credit the voice/recording rights holder in natural Somali with a short, clean clickable hyperlink on their name—for example: `Xuquuqda duubista iyo codka waxaa iska leh: [Maracadde Show](https://youtube.com/playlist?list=...)`.
3. **Non-destructive cleanup only**: Unpublish off-topic posts back to **Drafts** and hide unused navigation tabs in **Settings**. Never delete posts, sections, or subscribers.
4. **Human Somali style**: Write concise, warm Somali with light emojis—short hook, scannable bullets or numbered episodes, zero filler.
5. **Always include visuals & CTAs**: Pair each post or lesson with a lightweight ~3s looping promo GIF or a small Somali topic infographic, and end with the standing Somali CTA block (`dhegeysobuug.substack.com`, `somalilibrary.substack.com`, `somaliadmin.substack.com`, `https://github.com/Faratoon` where relevant, `@audiosomalibooks`, `@Somalibooks`).

## Workflow Selection

- **Creating a Loom course lesson, AI Automation post, or audiobook notes?** -> Follow **1. Build Validated Post Content**.
- **Generating a ~3s looping promo GIF?** -> Follow **2. Generate Editorial Promo GIF**.
- **Batch-scheduling a series on Substack?** -> Follow **3. Plan & Verify Native Schedule**.
- **Tidying an existing publication?** -> Follow the non-destructive cleanup steps in [references/publications-and-ctas.md](references/publications-and-ctas.md).

## 1. Build Validated Post Content

1. Copy a starter spec from `templates/loom-course-lesson.json` or `templates/audiobook-episode.json` and fill in the exact Somali content, Loom/playlist URLs, SEO fields, slug, and tags.
2. Run `scripts/build_substack_post.py` using Python 3 (resolve paths relative to this skill directory):

```bash
python3 "<skill-dir>/scripts/build_substack_post.py" \
  --type loom-lesson \
  --input "<path-to-lesson.json>" \
  --outdir "<output-dir>"
```

Supported `--type` values: `loom-lesson`, `ai-automation`, `audiobook`.

3. Review `post.html`, `post.md`, and `metadata.json` in `<output-dir>`. Fix any validation errors or SEO length warnings before pasting into Substack.
4. Apply the exact Substack editor steps in [references/substack-editor-patterns.md](references/substack-editor-patterns.md) (especially linking the animated Loom GIF + adding a native Substack CTA button, since Substack does not render Loom iframes natively).

## 2. Generate Editorial Promo GIF

Generate a lightweight (~3s, `<500 KB`) 960x540 looping promo GIF with animated audio waveform, pulsing play button, and uncropped proportional cover art:

```bash
python3 "<skill-dir>/scripts/make_promo_gif.py" \
  --output "<output.gif>" \
  --title "Afgembigii Dhicisoobey" \
  --subtitle "Qisada Shirqoolkii Turkiga • 12 Qaybood" \
  --badge "SOMALI PODCASTS • BUUG COD AH" \
  --credits "Qore: Kamaal A. Cali • Duubista: Maracadde Show" \
  --footer-left "dhegeysobuug.substack.com" \
  --footer-pill "Dhegeyso Podcast • 12 Qaybood" \
  --cover "<optional-cover.png>" \
  --theme teal-editorial
```

- Use `--theme teal-editorial` for `dhegeysobuug.substack.com` audiobooks and `--theme navy-automation` for `somaliadmin.substack.com` AI Automation / Loom promos.
- Omit `--cover` when creating a text-focused course or AI Automation banner.
- Inspect the rendered GIF visually before uploading to Substack to confirm text spacing and uncropped cover framing.

## 3. Plan & Verify Native Schedule

For multi-lesson courses or episode drops, generate a validated schedule before touching the Substack scheduler:

```bash
python3 "<skill-dir>/scripts/plan_schedule.py" \
  --input "<lessons-array.json>" \
  --output-json "<schedule.json>" \
  --output-md "<schedule.md>" \
  --start "2026-12-28" \
  --days "mon,thu" \
  --time "10:00" \
  --tz "America/Edmonton"
```

1. Confirm zero duplicate slugs or duplicate Loom URLs.
2. Schedule each post in Substack's native scheduler using the exact local date/time from `<schedule.json>`.
3. Verify the **Dashboard -> Posts -> Scheduled** queue matches `<schedule.md>` in chronological order before finishing.

## Bundled Resources

- `scripts/build_substack_post.py` — Validates fields/SEO/URLs and generates Substack HTML, Markdown, and editor metadata.
- `scripts/make_promo_gif.py` — Cross-platform Pillow generator for ~3s looping comic-editorial/audiobook promo GIFs.
- `scripts/plan_schedule.py` — Timezone-aware batch schedule planner and duplicate checker.
- `references/publications-and-ctas.md` — Publication routing, palettes, non-destructive cleanup rules, and standing Somali CTA blocks.
- `references/substack-editor-patterns.md` — Loom iframe workaround, Podcast-tab rules, SEO panel checklist, and scheduler checks.
- `templates/loom-course-lesson.json` & `templates/audiobook-episode.json` — Ready-to-edit JSON templates.
