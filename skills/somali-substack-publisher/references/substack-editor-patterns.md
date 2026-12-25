# Substack Editor Patterns & Workarounds

## 1. Loom Video Embeds (No Native Iframe Preview)

Substack strips raw Loom `<iframe>` tags and shows plain links instead of video players. Use this reliable pattern for every Loom lesson:

1. Obtain the Loom share URL (`https://www.loom.com/share/<video_id>`) and animated thumbnail GIF (`https://cdn.loom.com/sessions/thumbnails/<video_id>-<hash>.gif`), or generate a custom ~3s promo GIF via `scripts/make_promo_gif.py`.
2. Insert the animated GIF into the Substack editor and attach the Loom share URL as the image click-through link.
3. Immediately below the GIF, insert a **native Substack Button** (`Insert → Button → Custom button`) with label `▶ Daawo Casharka (Loom — X daqiiqo)` pointing to the same Loom share URL.
4. Follow with 2–4 concise Somali bullet takeaways and the standing Somali CTA block.

## 2. Audiobook Episodes (Podcast Tab Only)

For `dhegeysobuug.substack.com`:

1. Open **Dashboard → Podcast → New episode** (not **Posts → New post**).
2. Upload the audio file in the Podcasting Manager audio uploader and set the episode number/season.
3. Add a lightweight ~3s looping promo GIF (`scripts/make_promo_gif.py`) with proportional cover art (zero cropping).
4. Keep episode notes concise and algorithm-friendly: short hook (1–2 sentences), numbered episode list, clean clickable playlist/rights attribution, author credit, and standing Somali CTA. Avoid filler paragraphs.
5. **Third-party voice/recording rights attribution**:
   - NEVER paste a third-party YouTube playlist as a bare raw URL (`YouTube Playlist: https://...`) or make it look like the publication owner's own YouTube channel.
   - Always credit the voice/recording rights holder explicitly in natural Somali and place the YouTube URL as a short clickable hyperlink on their name:
     - `🎙️ **Xuquuqda duubista iyo codka waxaa iska leh:** [Maracadde Show](https://www.youtube.com/playlist?list=...)`
   - Never display raw long `https://...` URLs in episode notes; always use short, clean clickable text links.

## 3. Visuals & Infographics

- Pair posts and lessons with either a ~3s looping comic-editorial promo GIF (`960×540`, adaptive 24–32 colors, target `<500 KB`) or a clean Somali topic infographic.
- Always preserve cover art proportions (`min(max_w/w, max_h/h)`); never center-crop book titles or author names.

## 4. SEO Panel & Tags Checklist

Before publishing or scheduling, open **Settings** inside the Substack post editor:

- **URL slug**: Lowercase ASCII Somali slug (`casharka-1aad-hordhac-dulmarka-substack`), no diacritics or spaces.
- **SEO Title**: <= 60 characters, front-loaded with the Somali keyword and series name.
- **SEO Description**: 110–160 characters summarizing the lesson or audiobook clearly in Somali.
- **Tags**: 3–5 consistent tags per series (e.g., `Substack`, `Somali`, `Baro Substack`, `Koorso`, `Loom`).
- **Section**: Assign the matching section (`Baro Substack`, `AI Automation`, etc.) so homepage tabs stay clean.

## 5. Native Substack Scheduling Verification

1. Generate the schedule table with `scripts/plan_schedule.py` so every slot has verified local and UTC timestamps and unique slugs/URLs.
2. In the editor, click **Continue → Schedule time to email and publish**, enter the exact date and time, and confirm the timezone displayed by Substack matches the plan.
3. After scheduling a batch, open **Dashboard → Posts → Scheduled** and verify every lesson appears in chronological order with the right title, section, and send time.
