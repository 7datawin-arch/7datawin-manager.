#!/usr/bin/env python3
"""Build validated, Substack-ready HTML, Markdown, and SEO metadata for Somali publications.

Supports three post modes:
  - loom-lesson:   Structured Loom video course lesson (linked animated GIF + native CTA button)
  - ai-automation: AI Automation / tech post featuring GitHub showcase CTA
  - audiobook:     Concise, algorithm-friendly Somali audiobook notes for Podcast-tab episodes
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path
from typing import Any
from urllib.parse import urlparse


STANDING_LINKS = {
    "dhegeysobuug": "https://dhegeysobuug.substack.com",
    "somalilibrary": "https://somalilibrary.substack.com",
    "somaliadmin": "https://somaliadmin.substack.com",
    "github": "https://github.com/Faratoon",
    "tg_audio": "https://t.me/audiosomalibooks",
    "tg_books": "https://t.me/Somalibooks",
}


def slugify(text: str) -> str:
    """Create a clean ASCII URL slug from Somali/Latin text."""
    text = text.lower().strip()
    text = re.sub(r"['’`]", "", text)
    text = re.sub(r"[^a-z0-9]+", "-", text)
    text = re.sub(r"-{2,}", "-", text).strip("-")
    return text


def is_valid_http_url(url: str) -> bool:
    try:
        parsed = urlparse(url)
        return parsed.scheme in ("http", "https") and bool(parsed.netloc)
    except Exception:
        return False


def is_youtube_url(url: str) -> bool:
    try:
        host = urlparse(url).netloc.lower()
        return host in ("youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be")
    except Exception:
        return False


def build_cta_html(include_github: bool = True) -> str:
    items = [
        f'🎧 <strong>Buugaag Cod ah (Audiobooks):</strong> <a href="{STANDING_LINKS["dhegeysobuug"]}">dhegeysobuug.substack.com</a>',
        f'📚 <strong>Maktabadda Soomaalida:</strong> <a href="{STANDING_LINKS["somalilibrary"]}">somalilibrary.substack.com</a>',
        f'🎓 <strong>Koorsooyin &amp; AI Automation:</strong> <a href="{STANDING_LINKS["somaliadmin"]}">somaliadmin.substack.com</a>',
    ]
    if include_github:
        items.append(
            f'💻 <strong>Mashaariicda &amp; Skills (GitHub):</strong> <a href="{STANDING_LINKS["github"]}">github.com/Faratoon</a>'
        )
    items.append(
        f'📲 <strong>Telegram:</strong> <a href="{STANDING_LINKS["tg_audio"]}">@audiosomalibooks</a> &amp; '
        f'<a href="{STANDING_LINKS["tg_books"]}">@Somalibooks</a>'
    )
    li_block = "\n".join(f"  <li>{item}</li>" for item in items)
    return (
        "<hr />\n"
        "<p><strong>Ku biir bulshada &amp; ilaha kale:</strong></p>\n"
        f"<ul>\n{li_block}\n</ul>"
    )


def build_cta_md(include_github: bool = True) -> str:
    lines = [
        "---",
        "",
        "**Ku biir bulshada & ilaha kale:**",
        f"- 🎧 **Buugaag Cod ah (Audiobooks):** [dhegeysobuug.substack.com]({STANDING_LINKS['dhegeysobuug']})",
        f"- 📚 **Maktabadda Soomaalida:** [somalilibrary.substack.com]({STANDING_LINKS['somalilibrary']})",
        f"- 🎓 **Koorsooyin & AI Automation:** [somaliadmin.substack.com]({STANDING_LINKS['somaliadmin']})",
    ]
    if include_github:
        lines.append(
            f"- 💻 **Mashaariicda & Skills (GitHub):** [github.com/Faratoon]({STANDING_LINKS['github']})"
        )
    lines.append(
        f"- 📲 **Telegram:** [@audiosomalibooks]({STANDING_LINKS['tg_audio']}) & [@Somalibooks]({STANDING_LINKS['tg_books']})"
    )
    return "\n".join(lines)


def validate_common(data: dict[str, Any]) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    for field in ("title", "subtitle"):
        if not str(data.get(field, "")).strip():
            errors.append(f"Missing required field: '{field}'")

    seo_title = str(data.get("seoTitle") or data.get("title") or "").strip()
    seo_desc = str(data.get("seoDesc") or "").strip()
    if len(seo_title) > 65:
        warnings.append(f"seoTitle is {len(seo_title)} chars (recommended <= 60 chars)")
    if not seo_desc:
        errors.append("Missing required field: 'seoDesc'")
    elif len(seo_desc) < 80 or len(seo_desc) > 165:
        warnings.append(f"seoDesc is {len(seo_desc)} chars (recommended 110-160 chars)")

    tags = data.get("tags", [])
    if not isinstance(tags, list) or len(tags) < 2:
        warnings.append("Provide 3-5 consistent tags in 'tags'")

    slug = str(data.get("slug") or slugify(str(data.get("title", ""))))
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
        errors.append(f"Invalid ASCII slug: '{slug}'")

    return errors, warnings


def render_loom_lesson(data: dict[str, Any]) -> tuple[str, str, list[str]]:
    errors: list[str] = []
    loom_url = str(data.get("loomUrl") or data.get("url") or "").strip()
    thumb_url = str(data.get("thumbUrl") or data.get("thumb") or "").strip()
    intro = str(data.get("intro", "")).strip()
    duration = str(data.get("duration", "5 daqiiqo")).strip()
    btn_text = str(data.get("btnText") or f"▶ Daawo Casharka (Loom — {duration})").strip()
    bullets = data.get("bullets", [])

    if not is_valid_http_url(loom_url):
        errors.append("Valid 'loomUrl' (or 'url') is required for loom-lesson")
    if thumb_url and not is_valid_http_url(thumb_url):
        errors.append("Invalid 'thumbUrl' (or 'thumb')")
    if not intro:
        errors.append("Missing required field: 'intro'")

    html_parts = [f"<p>{html.escape(intro)}</p>"]
    md_parts = [intro, ""]

    if thumb_url:
        alt = html.escape(str(data.get("title", "Cashar Muuqaal ah")))
        html_parts.append(
            f'<p><a href="{html.escape(loom_url, quote=True)}" target="_blank" rel="noopener">'
            f'<img src="{html.escape(thumb_url, quote=True)}" alt="{alt}" /></a></p>'
        )
        md_parts.append(f"[![{data.get('title', 'Cashar Muuqaal ah')}]({thumb_url})]({loom_url})")
        md_parts.append("")

    # Native Substack CTA button marker + fallback link
    html_parts.append(
        f'<p class="button-wrapper" data-attrs=\'{{}}\'>'
        f'<a class="button primary" href="{html.escape(loom_url, quote=True)}">{html.escape(btn_text)}</a></p>'
    )
    md_parts.append(f"**[{btn_text}]({loom_url})**")
    md_parts.append("")

    if isinstance(bullets, list) and bullets:
        html_parts.append("<p><strong>Waxyaabaha aad casharkan ku baranayso:</strong></p>")
        li_items = []
        md_parts.append("**Waxyaabaha aad casharkan ku baranayso:**")
        for b in bullets:
            if isinstance(b, dict):
                label = str(b.get("label", "")).strip()
                text = str(b.get("text", "")).strip()
                li_items.append(f"  <li><strong>{html.escape(label)}:</strong> {html.escape(text)}</li>")
                md_parts.append(f"- **{label}:** {text}")
            else:
                li_items.append(f"  <li>{html.escape(str(b))}</li>")
                md_parts.append(f"- {b}")
        html_parts.append("<ul>\n" + "\n".join(li_items) + "\n</ul>")
        md_parts.append("")

    include_gh = bool(data.get("includeGithub", True))
    html_parts.append(build_cta_html(include_github=include_gh))
    md_parts.append(build_cta_md(include_github=include_gh))

    return "\n\n".join(html_parts) + "\n", "\n".join(md_parts) + "\n", errors


def render_ai_automation(data: dict[str, Any]) -> tuple[str, str, list[str]]:
    errors: list[str] = []
    hook = str(data.get("hook") or data.get("intro") or "").strip()
    sections = data.get("sections", [])
    visual_url = str(data.get("visualUrl", "")).strip()
    visual_alt = str(data.get("visualAlt", "AI Automation visual")).strip()
    github_url = str(data.get("githubUrl") or STANDING_LINKS["github"]).strip()
    btn_text = str(data.get("btnText") or "💻 Arag Mashaariicda & Skills-ka (GitHub)").strip()

    if not hook:
        errors.append("Missing required field: 'hook' (or 'intro')")
    if not isinstance(sections, list) or not sections:
        errors.append("Provide at least one section in 'sections' for ai-automation")
    if visual_url and not is_valid_http_url(visual_url):
        errors.append("Invalid 'visualUrl'")
    if not is_valid_http_url(github_url):
        errors.append("Invalid 'githubUrl'")

    html_parts = [f"<p>{html.escape(hook)}</p>"]
    md_parts = [hook, ""]

    if visual_url:
        html_parts.append(
            f'<p><img src="{html.escape(visual_url, quote=True)}" alt="{html.escape(visual_alt, quote=True)}" /></p>'
        )
        md_parts.append(f"![{visual_alt}]({visual_url})")
        md_parts.append("")

    for sec in sections:
        heading = str(sec.get("heading", "")).strip()
        body = str(sec.get("body", "")).strip()
        points = sec.get("points", [])
        if heading:
            html_parts.append(f"<h3>{html.escape(heading)}</h3>")
            md_parts.append(f"### {heading}")
            md_parts.append("")
        if body:
            html_parts.append(f"<p>{html.escape(body)}</p>")
            md_parts.append(body)
            md_parts.append("")
        if isinstance(points, list) and points:
            li_items = [f"  <li>{html.escape(str(p))}</li>" for p in points]
            html_parts.append("<ul>\n" + "\n".join(li_items) + "\n</ul>")
            md_parts.extend(f"- {p}" for p in points)
            md_parts.append("")

    html_parts.append(
        f'<p class="button-wrapper"><a class="button primary" href="{html.escape(github_url, quote=True)}">'
        f"{html.escape(btn_text)}</a></p>"
    )
    md_parts.append(f"**[{btn_text}]({github_url})**")
    md_parts.append("")

    html_parts.append(build_cta_html(include_github=True))
    md_parts.append(build_cta_md(include_github=True))
    return "\n\n".join(html_parts) + "\n", "\n".join(md_parts) + "\n", errors


def render_audiobook(data: dict[str, Any]) -> tuple[str, str, list[str]]:
    errors: list[str] = []
    hook = str(data.get("hook", "")).strip()
    episodes = data.get("episodes", [])
    playlist_url = str(data.get("playlistUrl", "")).strip()
    playlist_label = str(data.get("playlistLabel", "")).strip()
    podcast_url = str(data.get("podcastUrl", "")).strip()
    author = str(data.get("author", "")).strip()
    rights_holder = str(data.get("rightsHolder") or data.get("narrator") or "").strip()
    third_party = data.get("thirdPartyRecording")
    promo_gif = str(data.get("promoGifUrl", "")).strip()

    if not hook:
        errors.append("Missing required field: 'hook'")
    if not isinstance(episodes, list) or not episodes:
        errors.append("Provide a numbered list of episodes in 'episodes'")
    if playlist_url and not is_valid_http_url(playlist_url):
        errors.append("Invalid 'playlistUrl'")
    if podcast_url and not is_valid_http_url(podcast_url):
        errors.append("Invalid 'podcastUrl'")
    if promo_gif and not is_valid_http_url(promo_gif):
        errors.append("Invalid 'promoGifUrl'")
    if not author:
        errors.append("Missing required field: 'author'")

    # Default to third-party attribution whenever an external YouTube URL is used unless explicitly False
    is_third_party = bool(third_party) if third_party is not None else is_youtube_url(playlist_url)
    if is_third_party and playlist_url and not rights_holder:
        errors.append(
            "Third-party/YouTube audiobook links require 'rightsHolder' (or 'narrator') "
            "so the voice/recording owner is explicitly credited."
        )

    html_parts = [f"<p>{html.escape(hook)}</p>"]
    md_parts = [hook, ""]

    if promo_gif:
        alt = str(data.get("title", "Buug Cod ah"))
        html_parts.append(
            f'<p><img src="{html.escape(promo_gif, quote=True)}" alt="{html.escape(alt, quote=True)}" /></p>'
        )
        md_parts.append(f"![{alt}]({promo_gif})")
        md_parts.append("")

    html_parts.append("<p><strong>🎧 Qaybaha Buugga:</strong></p>")
    md_parts.append("**🎧 Qaybaha Buugga:**")
    ol_items = []
    for idx, ep in enumerate(episodes, start=1):
        ep_text = str(ep).strip()
        ol_items.append(f"  <li>{html.escape(ep_text)}</li>")
        md_parts.append(f"{idx}. {ep_text}")
    html_parts.append("<ol>\n" + "\n".join(ol_items) + "\n</ol>")
    md_parts.append("")

    # Never render bare raw URLs; always use clean clickable hyperlinks and explicit third-party rights attribution
    if is_third_party and rights_holder:
        if playlist_url:
            html_parts.append(
                f'<p><strong>🎙️ Xuquuqda duubista iyo codka waxaa iska leh:</strong> '
                f'<a href="{html.escape(playlist_url, quote=True)}" target="_blank" rel="noopener">'
                f'{html.escape(rights_holder)}</a></p>'
            )
            md_parts.append(
                f"**🎙️ Xuquuqda duubista iyo codka waxaa iska leh:** [{rights_holder}]({playlist_url})"
            )
        else:
            html_parts.append(
                f"<p><strong>🎙️ Xuquuqda duubista iyo codka waxaa iska leh:</strong> "
                f"{html.escape(rights_holder)}</p>"
            )
            md_parts.append(f"**🎙️ Xuquuqda duubista iyo codka waxaa iska leh:** {rights_holder}")
        md_parts.append("")
    elif playlist_url:
        link_label = playlist_label or "Dhegeyso dhammaan qaybaha (dhegeysobuug.substack.com)"
        html_parts.append(
            f'<p><strong>▶ Liiska Dhammaan Qaybaha:</strong> '
            f'<a href="{html.escape(playlist_url, quote=True)}">{html.escape(link_label)}</a></p>'
        )
        md_parts.append(f"**▶ Liiska Dhammaan Qaybaha:** [{link_label}]({playlist_url})")
        md_parts.append("")

    if podcast_url:
        pod_label = "Dhegeyso taxanaha oo dhan (dhegeysobuug.substack.com)"
        html_parts.append(
            f'<p><strong>🎧 Dhammaan Qaybaha Podcast-ka:</strong> '
            f'<a href="{html.escape(podcast_url, quote=True)}">{html.escape(pod_label)}</a></p>'
        )
        md_parts.append(f"**🎧 Dhammaan Qaybaha Podcast-ka:** [{pod_label}]({podcast_url})")
        md_parts.append("")

    credits_parts = [f"Qore: {author}"]
    if rights_holder and not is_third_party:
        credits_parts.append(f"Duubista: {rights_holder}")
    credits_line = " • ".join(credits_parts)
    html_parts.append(f"<p><strong>Xogta Buugga:</strong> {html.escape(credits_line)}</p>")
    md_parts.append(f"**Xogta Buugga:** {credits_line}")
    md_parts.append("")

    include_gh = bool(data.get("includeGithub", False))
    html_parts.append(build_cta_html(include_github=include_gh))
    md_parts.append(build_cta_md(include_github=include_gh))
    return "\n\n".join(html_parts) + "\n", "\n".join(md_parts) + "\n", errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Build validated Somali Substack post assets.")
    parser.add_argument("--type", required=True, choices=["loom-lesson", "ai-automation", "audiobook"])
    parser.add_argument("--input", required=True, help="Path to input JSON file")
    parser.add_argument("--outdir", required=True, help="Directory to write post.html, post.md, metadata.json")
    args = parser.parse_args()

    in_path = Path(args.input)
    out_dir = Path(args.outdir)

    if not in_path.exists():
        print(f"ERROR: Input file not found: {in_path}", file=sys.stderr)
        return 1

    data = json.loads(in_path.read_text(encoding="utf-8"))
    errors, warnings = validate_common(data)

    if args.type == "loom-lesson":
        post_html, post_md, type_errors = render_loom_lesson(data)
        target_pub = "somaliadmin.substack.com"
        editor_tab = "Posts"
    elif args.type == "ai-automation":
        post_html, post_md, type_errors = render_ai_automation(data)
        target_pub = "somaliadmin.substack.com"
        editor_tab = "Posts (AI Automation section)"
    else:
        post_html, post_md, type_errors = render_audiobook(data)
        target_pub = "dhegeysobuug.substack.com"
        editor_tab = "Podcast tab (Podcasting Manager — NOT regular text post)"

    errors.extend(type_errors)

    if errors:
        print("VALIDATION FAILED:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    slug = str(data.get("slug") or slugify(str(data["title"])))
    metadata = {
        "postType": args.type,
        "targetPublication": target_pub,
        "editorTab": editor_tab,
        "title": data["title"],
        "subtitle": data["subtitle"],
        "slug": slug,
        "seoTitle": data.get("seoTitle") or data["title"],
        "seoDesc": data["seoDesc"],
        "tags": data.get("tags", []),
        "warnings": warnings,
    }

    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "post.html").write_text(post_html, encoding="utf-8")
    (out_dir / "post.md").write_text(post_md, encoding="utf-8")
    (out_dir / "metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    print(f"OK: Generated {out_dir / 'post.html'}, {out_dir / 'post.md'}, {out_dir / 'metadata.json'}")
    for warn in warnings:
        print(f"WARNING: {warn}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
