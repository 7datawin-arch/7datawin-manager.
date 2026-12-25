#!/usr/bin/env python3
"""Generate a lightweight (~3s) looping comic-editorial / audiobook promo GIF for Substack.

Portable across Linux, macOS, and Windows (Python 3 + Pillow).
Preserves cover aspect ratio with zero cropping and caps adaptive palette colors
to stay lightweight (<500 KB) for fast email & mobile Substack rendering.
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


PALETTES = {
    "teal-editorial": {
        "bg": (15, 118, 110),
        "panel_right": (20, 126, 118),
        "panel_left": (12, 93, 91),
        "panel_outline": (69, 170, 157),
        "cream": (255, 246, 224),
        "accent": (232, 190, 92),
        "white": (255, 255, 255),
        "dark": (8, 70, 67),
        "rule": (90, 184, 167),
    },
    "navy-automation": {
        "bg": (15, 23, 42),
        "panel_right": (30, 41, 59),
        "panel_left": (17, 29, 52),
        "panel_outline": (56, 189, 248),
        "cream": (241, 245, 249),
        "accent": (250, 204, 21),
        "white": (255, 255, 255),
        "dark": (15, 23, 42),
        "rule": (71, 85, 105),
    },
}


FONT_CANDIDATES = {
    "sans_bold": [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/Library/Fonts/Arial Bold.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
        "C:/Windows/Fonts/segoeuib.ttf",
    ],
    "sans": [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/Library/Fonts/Arial.ttf",
        "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/segoeui.ttf",
    ],
    "serif_bold": [
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
        "/System/Library/Fonts/Supplemental/Georgia Bold.ttf",
        "/Library/Fonts/Georgia Bold.ttf",
        "C:/Windows/Fonts/georgiab.ttf",
        "C:/Windows/Fonts/timesbd.ttf",
    ],
}


def load_font(style: str, size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for candidate in FONT_CANDIDATES.get(style, []):
        p = Path(candidate)
        if p.exists():
            try:
                return ImageFont.truetype(str(p), size)
            except OSError:
                continue
    return ImageFont.load_default()


def wrap_lines(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, max_w: int, max_lines: int = 2) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        trial = f"{cur} {w}".strip()
        bbox = draw.textbbox((0, 0), trial, font=font)
        if bbox[2] - bbox[0] <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
            if len(lines) == max_lines - 1:
                break
    if cur:
        lines.append(cur)
    return lines[:max_lines]


def generate_gif(
    output_path: Path,
    title: str,
    subtitle: str,
    badge: str,
    credits: str,
    footer_left: str,
    footer_pill: str,
    cover_path: Path | None = None,
    theme: str = "teal-editorial",
    frames_count: int = 8,
    duration_ms: int = 375,
    colors: int = 28,
) -> Path:
    W, H = 960, 540
    pal = PALETTES[theme]

    f_badge = load_font("sans_bold", 14)
    f_title = load_font("serif_bold", 34)
    f_sub = load_font("sans", 16)
    f_credit = load_font("sans", 13)
    f_foot = load_font("sans", 14)
    f_small = load_font("sans_bold", 12)

    cover = None
    cw = ch = 0
    if cover_path and cover_path.exists():
        src = Image.open(cover_path).convert("RGB")
        max_w, max_h = 265, 440
        scale = min(max_w / src.width, max_h / src.height)
        cw, ch = round(src.width * scale), round(src.height * scale)
        cover = src.resize((cw, ch), Image.Resampling.LANCZOS)

    left_x = 344 if cover else 64
    right_edge = 902
    text_max_w = right_edge - left_x - 10

    frames: list[Image.Image] = []
    for i in range(frames_count):
        t = i / frames_count
        im = Image.new("RGB", (W, H), pal["bg"])
        d = ImageDraw.Draw(im)

        panel_x1 = 312 if cover else 32
        split_x = 618 if cover else 480
        d.rounded_rectangle(
            (panel_x1, 22, 938, 518),
            radius=24,
            fill=pal["panel_right"],
            outline=pal["panel_outline"],
            width=2,
        )
        d.rounded_rectangle((panel_x1, 22, split_x, 518), radius=24, fill=pal["panel_left"])

        if cover:
            shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            sd = ImageDraw.Draw(shadow)
            cx_pos, cy_pos = 34, (H - ch) // 2
            sd.rounded_rectangle(
                (cx_pos + 5, cy_pos + 7, cx_pos + cw + 5, cy_pos + ch + 7),
                radius=6,
                fill=(0, 0, 0, 110),
            )
            shadow = shadow.filter(ImageFilter.GaussianBlur(8))
            im = Image.alpha_composite(im.convert("RGBA"), shadow).convert("RGB")
            im.paste(cover, (cx_pos, cy_pos))
            d = ImageDraw.Draw(im)

        # Top badge
        bx, by = left_x, 52
        bb = d.textbbox((0, 0), badge, font=f_badge)
        d.rounded_rectangle((bx - 12, by - 7, bx + (bb[2] - bb[0]) + 12, by + 24), radius=12, fill=pal["accent"])
        d.text((bx, by), badge, font=f_badge, fill=pal["dark"])

        # Title lines
        title_lines = wrap_lines(d, title, f_title, text_max_w, max_lines=2)
        ty = 100
        for idx, line in enumerate(title_lines):
            fill_c = pal["cream"] if idx == 0 else pal["white"]
            d.text((left_x, ty), line, font=f_title, fill=fill_c)
            ty += 44

        d.line((left_x, 198, right_edge, 198), fill=pal["accent"], width=2)

        # Subtitle + credits
        sub_lines = wrap_lines(d, subtitle, f_sub, text_max_w, max_lines=2)
        sy = 213
        for idx, line in enumerate(sub_lines):
            d.text((left_x, sy), line, font=f_sub, fill=pal["cream"] if idx == 0 else pal["accent"])
            sy += 24

        if credits:
            cred_lines = wrap_lines(d, credits, f_credit, text_max_w, max_lines=2)
            cy_text = 274
            for line in cred_lines:
                d.text((left_x, cy_text), line, font=f_credit, fill=pal["white"])
                cy_text += 20

        # Animated waveform bars
        base_y = 385
        start_x = left_x + 4
        bar_w = 7
        gap = 7
        play_cx, play_cy = 880, 385
        avail_w = (play_cx - 56) - start_x
        bars = max(12, avail_w // (bar_w + gap))
        for k in range(bars):
            phase = 2 * math.pi * (k / bars)
            amp = 13 + 25 * (0.5 + 0.5 * math.sin(2 * math.pi * t + phase * 2.4))
            amp *= 0.72 + 0.28 * math.sin(math.pi * k / max(1, bars - 1))
            xx = start_x + k * (bar_w + gap)
            color = pal["accent"] if k % 5 == 0 else pal["cream"]
            d.rounded_rectangle((xx, base_y - amp, xx + bar_w, base_y + amp), radius=3, fill=color)

        # Pulsing play button
        pulse = 1.0 + 0.06 * math.sin(2 * math.pi * t)
        r = int(30 * pulse)
        d.ellipse((play_cx - r, play_cy - r, play_cx + r, play_cy + r), fill=pal["accent"], outline=pal["cream"], width=2)
        tri = [(play_cx - 7, play_cy - 12), (play_cx + 13, play_cy), (play_cx - 7, play_cy + 12)]
        d.polygon(tri, fill=pal["dark"])

        # Footer rule & pill
        d.line((left_x, 443, right_edge, 443), fill=pal["rule"], width=1)
        d.text((left_x, 461), footer_left, font=f_foot, fill=pal["cream"])

        if footer_pill:
            tb = d.textbbox((0, 0), footer_pill, font=f_small)
            pw = (tb[2] - tb[0]) + 24
            px2 = 916
            px1 = px2 - pw
            d.rounded_rectangle((px1, 457, px2, 487), radius=15, fill=pal["dark"], outline=pal["accent"], width=1)
            d.text((px1 + 12, 465), footer_pill, font=f_small, fill=pal["accent"])

        frames.append(im.convert("P", palette=Image.Palette.ADAPTIVE, colors=colors))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(
        output_path,
        save_all=True,
        append_images=frames[1:],
        duration=duration_ms,
        loop=0,
        optimize=True,
        disposal=2,
    )
    return output_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a lightweight ~3s Substack editorial promo GIF.")
    parser.add_argument("--output", required=True, help="Output .gif path")
    parser.add_argument("--title", required=True, help="Main Somali title")
    parser.add_argument("--subtitle", required=True, help="Subtitle / episode count")
    parser.add_argument("--badge", default="SOMALI PODCASTS • BUUG COD AH")
    parser.add_argument("--credits", default="")
    parser.add_argument("--footer-left", default="dhegeysobuug.substack.com")
    parser.add_argument("--footer-pill", default="Dhegeyso Podcast")
    parser.add_argument("--cover", default="", help="Optional cover image path (fit without cropping)")
    parser.add_argument("--theme", choices=list(PALETTES.keys()), default="teal-editorial")
    parser.add_argument("--frames", type=int, default=8)
    parser.add_argument("--duration-ms", type=int, default=375, help="Frame duration in ms (8*375ms = 3.0s)")
    parser.add_argument("--colors", type=int, default=28)
    args = parser.parse_args()

    out = Path(args.output)
    cover = Path(args.cover) if args.cover else None
    if cover and not cover.exists():
        print(f"ERROR: Cover image not found: {cover}", file=sys.stderr)
        return 1

    generate_gif(
        output_path=out,
        title=args.title,
        subtitle=args.subtitle,
        badge=args.badge,
        credits=args.credits,
        footer_left=args.footer_left,
        footer_pill=args.footer_pill,
        cover_path=cover,
        theme=args.theme,
        frames_count=args.frames,
        duration_ms=args.duration_ms,
        colors=args.colors,
    )
    size_kb = out.stat().st_size / 1024
    total_sec = (args.frames * args.duration_ms) / 1000
    print(f"OK: {out} ({size_kb:.1f} KB, {total_sec:.2f}s loop)")
    if size_kb > 600:
        print("WARNING: GIF exceeds 600 KB; consider lowering --colors or --frames for faster email loading.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
