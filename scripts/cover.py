#!/usr/bin/env python3
"""Compose a book cover: a background, the author, the title, an optional line and emblem.

    cover.py make --author A --title T --out books/01/cover/cover-r1.jpg [--line "Соль и колокола · Книга 1"]
                  [--background parchment | "#24324a-#0b1018" | art.png] [--emblem emblem.svg] [options]
    cover.py check FILE [--min 200x285] [--max-mb 15]

The text is set with a real font, never drawn by an image model: models misspell names. `\\n` in the title is
a line break. Needs ImageMagick (`magick`, or `convert` of version 6), and `rsvg-convert` for an SVG emblem.
Exit 0 = written and within the site's limits, 1 = outside a limit, 2 = cannot run.
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

FONTS = {
    "regular": ("/System/Library/Fonts/Supplemental/Times New Roman.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf", "/usr/share/fonts/TTF/DejaVuSerif.ttf"),
    "bold": ("/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf",
             "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", "/usr/share/fonts/TTF/DejaVuSerif-Bold.ttf"),
}
GRADIENT_RE = re.compile(r"(#[0-9a-fA-F]{6})(?:-(#[0-9a-fA-F]{6}))?")


class CoverError(Exception):
    pass


def magick(*args) -> str:
    tool = shutil.which("magick") or shutil.which("convert")
    if not tool:
        raise CoverError("ImageMagick is not installed (macOS: brew install imagemagick librsvg)")
    r = subprocess.run([tool, *map(str, args)], capture_output=True, text=True)
    if r.returncode:
        raise CoverError(f"ImageMagick failed: {r.stderr.strip()[:600]}")
    return r.stdout.strip()


def size_of(text: str) -> tuple[int, int]:
    m = re.fullmatch(r"(\d+)x(\d+)", text.lower())
    if not m:
        raise CoverError(f"expected WIDTHxHEIGHT, found '{text}'")
    return int(m[1]), int(m[2])


def parchment(out: Path, w: int, h: int, seed: int, tmp: Path) -> None:
    """Aged paper: mottled fibre, darker blotches, burnt edges, fine grain."""
    full = ("-size", f"{w}x{h}")
    qw, qh = max(w // 4, 1), max(h // 4, 1)  # wide blurs at quarter size: the same look, much sooner
    small, big, back = ("-size", f"{qw}x{qh}"), max(qw, qh), ("-resize", f"{w}x{h}!")
    magick(*full, "-seed", seed, "plasma:fractal", "-colorspace", "gray", "-blur", "0x3", "-auto-level",
           "-level", "20%,80%", tmp / "noise.png")
    magick(*small, "-seed", seed + 4, "plasma:fractal", "-colorspace", "gray", "-blur", f"0x{big / 30:.1f}",
           "-auto-level", *back, tmp / "blot.png")
    magick(tmp / "noise.png", tmp / "blot.png", "-compose", "multiply", "-composite", "-auto-level",
           "-level", "0%,100%,1.6", "+level-colors", "#b98d4f,#f4e2b4", tmp / "base.png")
    m = big // 30
    magick(*small, "xc:black", "-fill", "white", "-draw", f"rectangle {m},{m} {qw - m},{qh - m}",
           "-blur", f"0x{big / 20:.1f}", *back, tmp / "edge.png")
    magick(*full, "-seed", seed + 9, "xc:", "+noise", "Random", "-colorspace", "gray", "-blur", "0x0.6",
           "-level", "40%,60%", tmp / "grain.png")
    magick(tmp / "base.png", "(", tmp / "edge.png", "+level-colors", "#5e3a12,white", ")", "-compose", "multiply",
           "-composite", "(", tmp / "grain.png", "+level-colors", "#e2d6bc,white", ")", "-compose", "multiply",
           "-composite", out)


def background(kind: str, out: Path, w: int, h: int, seed: int, tmp: Path) -> None:
    if kind == "parchment":
        return parchment(out, w, h, seed, tmp)
    if m := GRADIENT_RE.fullmatch(kind):
        magick("-size", f"{w}x{h}", f"gradient:{m[1]}-{m[2] or m[1]}", out)
    elif Path(kind).is_file():  # cropped to fill the cover, centred
        magick(kind, "-resize", f"{w}x{h}^", "-gravity", "center", "-extent", f"{w}x{h}", out)
    else:
        raise CoverError(f"no such background: {kind}")


def frame(canvas: Path, w: int, h: int, ink: str) -> None:
    outer, inner, s = round(w * 0.045), round(w * 0.06), round(w * 0.01)
    shapes = [f"rectangle {o},{o} {w - o},{h - o}" for o in (outer, inner)]
    shapes += [f"rectangle {x - s},{y - s} {x + s},{y + s}" for x in (outer, w - outer) for y in (outer, h - outer)]
    magick(canvas, "-fill", "none", "-stroke", ink, "-strokewidth", max(1, round(w * 0.003)),
           *(a for shape in shapes for a in ("-draw", shape)), canvas)


def text(canvas: Path, words: str, font: str, box: tuple[int, int], y: int, ink: str, cap: int, tmp: Path) -> None:
    """Set text into a box as large as fits, up to `cap` points; its top at `y`."""
    tile = tmp / "text.png"
    # Escaped: a % or a leading @ in a title is text, not an instruction to ImageMagick.
    words = words.replace("\\n", "\n").replace("\\", "\\\\").replace("%", "%%")
    words = "\\" + words if words.startswith("@") else words
    style = ("-background", "none", "-fill", ink, "-font", font, "-gravity", "center")
    magick(*style, "-size", f"{box[0]}x{box[1]}", f"caption:{words}", tile)
    if float(magick(tile, "-format", "%[caption:pointsize]", "info:") or 0) > cap:
        magick(*style, "-pointsize", cap, "-size", f"{box[0]}x", f"caption:{words}", tile)
    magick(canvas, tile, "-gravity", "north", "-geometry", f"+0+{y}", "-compose", "over", "-composite", canvas)


def emblem(canvas: Path, src: str, width: int, middle: int, tmp: Path) -> None:
    tile = tmp / "emblem.png"
    if not Path(src).is_file():
        raise CoverError(f"no such emblem: {src}")
    if src.lower().endswith(".svg"):
        # ImageMagick's own SVG renderer silently draws nothing for many files.
        if not shutil.which("rsvg-convert"):
            raise CoverError("an SVG emblem needs rsvg-convert (macOS: brew install librsvg), or pass a PNG")
        r = subprocess.run(["rsvg-convert", "-w", str(width), "-o", str(tile), src], capture_output=True, text=True)
        if r.returncode:
            raise CoverError(f"rsvg-convert failed on {src}: {r.stderr.strip()}")
    else:
        magick(src, "-background", "none", "-resize", f"{width}x{width}", tile)
    if float(magick(tile, "-alpha", "extract", "-format", "%[fx:mean]", "info:")) == 0:
        raise CoverError(f"the emblem {src} came out empty")
    top = middle - int(magick(tile, "-format", "%h", "info:")) // 2
    magick(canvas, tile, "-gravity", "north", "-geometry", f"+0+{top}", "-compose", "over", "-composite", canvas)


def check(path: Path, low: str, max_mb: float) -> int:
    if not path.is_file():
        raise CoverError(f"no such file: {path}")
    w, h = map(int, magick(path, "-format", "%w %h", "info:").split())
    min_w, min_h = size_of(low)
    mb = path.stat().st_size / 1048576
    wrong = [f"smaller than {low}"] * (w < min_w or h < min_h) + [f"over {max_mb:g} MB"] * (mb > max_mb)
    print(f"{path}: {w}x{h} ratio={w / h:.3f} {mb:.2f} MB; limits {low}, {max_mb:g} MB: {', '.join(wrong) or 'OK'}")
    return 1 if wrong else 0


def make(a) -> int:
    for label, font in (("--font", a.font), ("--font-title", a.font_title)):
        if not font or not Path(font).is_file():
            raise CoverError(f"{label}: no font file; pass a TTF or OTF that has the book's alphabet")
    w, h = size_of(a.size)
    out = Path(a.out)
    if out.exists() and not a.force:
        raise CoverError(f"{out} exists: a new round gets a new name")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        canvas = tmp / "canvas.miff"  # uncompressed: a noisy PNG takes seconds to save at every step
        background(a.background, canvas, w, h, a.seed, tmp)
        if a.scrim:  # soft bands behind the text; blurred, so no hard edge shows
            bands = [f"rectangle -50,{round(h * y0)} {w + 50},{round(h * y1)}" for y0, y1 in ((0.08, 0.32), (0.86, 0.93))]
            layer = tmp / "scrim.png"
            magick("-size", f"{w}x{h}", "xc:none", "-fill", a.scrim, *(x for b in bands for x in ("-draw", b)),
                   "-blur", f"0x{round(h * 0.025)}", "-channel", "A", "-evaluate", "multiply", "0.6", "+channel", layer)
            magick(canvas, layer, "-compose", "over", "-composite", canvas)
        if not a.no_frame:
            frame(canvas, w, h, a.ink)
        wide = round(w * 0.78)
        text(canvas, a.author.upper(), a.font, (wide, round(h * 0.085)), round(h * a.author_y), a.ink, round(h * 0.06), tmp)
        text(canvas, a.title, a.font_title, (wide, round(h * a.title_h)), round(h * a.title_y), a.ink, round(h * 0.065), tmp)
        if a.emblem:
            emblem(canvas, a.emblem, round(w * a.emblem_width), round(h * a.emblem_y), tmp)
        if a.line:
            text(canvas, a.line, a.font, (round(w * 0.7), round(h * 0.04)), round(h * a.line_y), a.ink, round(h * 0.028), tmp)
        magick(canvas, "-colorspace", "sRGB", "-strip", "-quality", 92, out)
    return check(out, a.min, a.max_mb)


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    m, c = sub.add_parser("make"), sub.add_parser("check")
    c.add_argument("file", type=Path)
    for p in (m, c):
        p.add_argument("--min", default="200x285", help="the site's smallest size")
        p.add_argument("--max-mb", type=float, default=15)
    m.add_argument("--author", required=True)
    m.add_argument("--title", required=True)
    m.add_argument("--out", required=True)
    m.add_argument("--line", help="the bottom line, word for word: series and number, or nothing")
    m.add_argument("--background", default="parchment", help="parchment, #rrggbb, #rrggbb-#rrggbb, or an image")
    m.add_argument("--emblem", help="SVG or PNG between the title and the bottom line")
    m.add_argument("--scrim", metavar="COLOUR", help="soft bands of this colour behind the text, for busy art")
    m.add_argument("--ink", default="#1b120a", help="colour of text and frame")
    m.add_argument("--no-frame", action="store_true")
    m.add_argument("--font", default=next((f for f in FONTS["regular"] if Path(f).is_file()), None))
    m.add_argument("--font-title", default=next((f for f in FONTS["bold"] if Path(f).is_file()), None))
    m.add_argument("--size", default="1200x1800")
    m.add_argument("--seed", type=int, default=7, help="another parchment")
    m.add_argument("--force", action="store_true", help="overwrite --out")
    for name, value in (("author-y", 0.10), ("title-y", 0.20), ("title-h", 0.13), ("emblem-y", 0.60),
                        ("emblem-width", 0.55), ("line-y", 0.875)):
        m.add_argument(f"--{name}", type=float, default=value, help=f"fraction of the cover (default {value})")
    a = ap.parse_args(argv)
    try:
        return make(a) if a.cmd == "make" else check(a.file, a.min, a.max_mb)
    except CoverError as e:
        print(f"cannot run: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
