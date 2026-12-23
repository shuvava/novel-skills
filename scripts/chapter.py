"""A chapter file as blocks: what `edition.py` aligns and a publisher exports — standard library only."""

from __future__ import annotations

import os
import re
from pathlib import Path

FRONTMATTER_RE = re.compile(r"\A---\n(.*?)(?:(?<=\n)|\n)---(?:\n|\Z)", re.S)
HEADING_RE = re.compile(r"^#+\s+(.*?)\s*$")
IMAGE_RE = re.compile(r"^!\[([^\]\n]*)\]\(([^)\n]*)\)\s*$")
BREAK_RE = re.compile(r"^(?:(?:\*\s*){3,}|(?:-\s*){3,})$")
ESCAPE_RE = re.compile(r"\\([\\`*_{}\[\]()#+\-.!>~|])")


def front_value(front: str, key: str) -> str:
    m = re.search(rf"^{key}:[ \t]*(.*?)[ \t]*$", front, re.M)
    return m[1].strip("\"'") if m else ""


def parse_chapter(path: Path, base: Path | None = None) -> dict:
    """{front, heading, blocks}; a block is ("p", text), ("break",) or ("image", path, alt).

    Image paths are resolved against `base` (default: the file's folder) and given relative to the cwd.
    """
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    m = FRONTMATTER_RE.match(text)
    front, text = (m[1], text[m.end():]) if m else ("", text)
    heading, blocks = "", []
    for para in re.split(r"\n[ \t]*\n", text):
        lines = [line.strip() for line in para.splitlines() if line.strip()]
        if lines and not heading and not blocks and (h := HEADING_RE.match(lines[0])):
            heading = ESCAPE_RE.sub(r"\1", h[1])
            lines = lines[1:]
        if not lines:
            continue
        if len(lines) == 1 and (img := IMAGE_RE.match(lines[0])):
            src = img[2]
            if not re.match(r"[a-z]+://", src):
                src = Path(os.path.relpath(os.path.normpath((base or path.parent) / src))).as_posix()
            blocks.append(("image", src, img[1]))
        elif len(lines) == 1 and BREAK_RE.match(lines[0]):
            blocks.append(("break",))
        else:
            blocks.append(("p", " ".join(lines)))
    return {"front": front, "heading": heading, "blocks": blocks}


def plain(text: str) -> str:
    """What a reader sees: no emphasis marks, no escapes, single spaces."""
    text = ESCAPE_RE.sub(lambda m: f"\0{ord(m[1])}\0", text)
    text = re.sub(r"\*\*(\S.*?\S|\S)\*\*", r"\1", text)
    text = re.sub(r"(?<![\w*])\*(\S.*?\S|\S)\*(?![\w*])", r"\1", text)
    text = re.sub(r"\0(\d+)\0", lambda m: chr(int(m[1])), text)
    return re.sub(r"\s+", " ", text).strip()
