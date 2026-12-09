"""ASCII art and IRC color helpers for the cigarette machine.

This module deliberately has no Sopel imports so the rendering can be tested
on its own.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

RESET = "\x0f"
BOLD = "\x02"

# mIRC color numbers understood by mainstream IRC clients.
COLOR = {
    "white": 0,
    "black": 1,
    "blue": 2,
    "green": 3,
    "red": 4,
    "brown": 5,
    "purple": 6,
    "orange": 7,
    "yellow": 8,
    "light green": 9,
    "cyan": 10,
    "light cyan": 11,
    "light blue": 12,
    "pink": 13,
    "grey": 14,
    "light grey": 15,
}

# White cork speckles for the orange filter: combining marks (with a space
# base) plus one literal dot, so the flecks read at both top and bottom.
_CORK_CELLS = (" \u030e", " \u0321", " \u0300", " \u0309", " \u0337", ".")

@dataclass(frozen=True)
class Variety:
    """One offering on the shelf, e.g. ``Reds`` or ``Wide Lights``."""

    label: str
    color: int
    logo_color: int | None = None


@dataclass(frozen=True)
class Brand:
    """A brand's pseudo-logo and the varieties the machine stocks.

    Logos follow each brand's real iconography: Marlboro's red roof, Camel's
    camel, Lucky Strike's red bullseye, Winston's eagle, etc.
    """

    logo: str
    logo_color: int
    varieties: tuple[Variety, ...]
    logo_bg: int | None = None


# The machine's selection.
BRANDS: dict[str, Brand] = {
    "Marlboro": Brand("🭫", COLOR["red"], (
        Variety("Reds", COLOR["white"]),
        Variety("Lights", COLOR["white"], COLOR["yellow"]),
        Variety("Menthol", COLOR["white"], COLOR["green"]),
    )),
    "Camel": Brand("🐪", COLOR["yellow"], (
        Variety("Wide", COLOR["white"]),
        Variety("Wide Lights", COLOR["white"], COLOR["blue"]),
        Variety("Menthol", COLOR["white"], COLOR["green"]),
    )),
    "Lucky Strike": Brand("⬤", COLOR["red"], (
        Variety("Original", COLOR["white"]),
        Variety("Lights", COLOR["white"]),
    ), logo_bg=COLOR["black"]),
    "Newport": Brand("🌿", COLOR["green"], (
        Variety("Original", COLOR["white"]),
        Variety("Menthol", COLOR["white"]),
        Variety("Lights", COLOR["white"]),
    )),
    "Pall Mall": Brand("⚜", COLOR["red"], (
        Variety("Original", COLOR["white"]),
        Variety("Red", COLOR["white"]),
        Variety("Lights", COLOR["white"]),
    )),
    "American Spirit": Brand("🪶", COLOR["brown"], (
        Variety("Yellow", COLOR["white"]),
        Variety("Blue", COLOR["white"]),
        Variety("Orange", COLOR["white"]),
        Variety("Menthol", COLOR["white"]),
    )),
    "Parliament": Brand("♛", COLOR["light blue"], (
        Variety("Original", COLOR["white"]),
        Variety("Lights", COLOR["white"]),
        Variety("Menthol", COLOR["white"]),
    )),
    "Benson & Hedges": Brand("◈", COLOR["yellow"], (
        Variety("Original", COLOR["white"]),
        Variety("Lights", COLOR["white"]),
        Variety("Menthol", COLOR["white"]),
    )),
    "Dunhill": Brand("◆", COLOR["light cyan"], (
        Variety("Original", COLOR["white"]),
        Variety("Lights", COLOR["white"]),
        Variety("Menthol", COLOR["white"]),
    )),
    "Salem": Brand("🍃", COLOR["green"], (
        Variety("Original", COLOR["white"]),
        Variety("Lights", COLOR["white"]),
    )),
    "Winston": Brand("🦅", COLOR["yellow"], (
        Variety("Red", COLOR["white"]),
        Variety("Lights", COLOR["white"]),
        Variety("Menthol", COLOR["white"]),
    )),
    "Export A": Brand("🍁", COLOR["red"], (
        Variety("Original", COLOR["white"]),
        Variety("Lights", COLOR["white"]),
    )),
}


def brand_color(brand: str) -> int:
    """Return the color of *brand*'s logo, used for its name in messages."""
    info = BRANDS.get(brand)
    if info:
        return info.logo_color
    return COLOR["light grey"]


def colorize(
    text: str,
    fg: int | None = None,
    bg: int | None = None,
    *,
    bold: bool = False,
) -> str:
    """Wrap *text* in IRC formatting codes."""
    if fg is None and bg is None and not bold:
        return text

    out = BOLD if bold else ""
    if fg is not None:
        out += f"\x03{fg:02d}"
        if bg is not None:
            out += f",{bg:02d}"
    return out + text + RESET


_FORMAT_CODES = re.compile(r"\x03\d{0,2}(?:,\d{1,2})?|[\x02\x0f\x16\x1d\x1f]")


def _visible_width(text: str) -> int:
    """Approximate the on-screen width of *text*, ignoring IRC formatting."""
    text = _FORMAT_CODES.sub("", text)
    width = 0
    for ch in text:
        if unicodedata.combining(ch):
            continue
        if unicodedata.east_asian_width(ch) in ("W", "F") or ord(ch) >= 0x1F000:
            width += 2
        else:
            width += 1
    return width


def brand_menu(columns: int = 2) -> list[str]:
    """Return the colored brand selection, one variety per cell.

    Varieties are laid out in *columns* (default two) down each row.
    """
    entries = []
    for name, brand in BRANDS.items():
        for variety in brand.varieties:
            logo_color = (
                variety.logo_color
                if variety.logo_color is not None
                else brand.logo_color
            )
            logo = colorize(brand.logo, logo_color, brand.logo_bg)
            text = f"{name} {variety.label}".strip()
            entries.append(logo + " " + colorize(text, variety.color, bold=True))

    if columns <= 1:
        return entries

    gap = 3
    col_width = max(_visible_width(entry) for entry in entries) + gap
    rows = []
    for start in range(0, len(entries), columns):
        chunk = entries[start : start + columns]
        line = ""
        for i, entry in enumerate(chunk):
            line += entry
            if i < len(chunk) - 1:
                line += " " * (col_width - _visible_width(entry))
        rows.append(line.rstrip())
    return rows


def pack_art(brand: str) -> list[str]:
    """Return a full ASCII cigarette pack for *brand*."""
    fg = brand_color(brand)
    name = brand.upper()
    width = max(30, len(name) + 10)  # front width, including the side borders
    inner = width - 2

    def front(content: str) -> str:
        return "|" + content.ljust(inner) + "| |"

    lines = [
        " " + "_" * width,
        "/" + " " * (width - 1) + "/|",
        front(""),
        front(colorize(name.center(inner), fg, bold=True)),
        front(""),
        front("-" * inner),
    ]

    # A little window of cigarettes inside the pack.
    box_outer = 20
    box_inner = box_outer - 2
    pad = " " * ((inner - box_outer) // 2)
    sticks = "  " + " ".join(["||"] * 5) + "  "
    lines += [
        front(""),
        front(pad + "_" * box_outer + pad),
        front(pad + "|" + " " * box_inner + "|" + pad),
        front(pad + "|" + sticks + "|" + pad),
        front(pad + "|" + sticks + "|" + pad),
        front(pad + "|" + sticks + "|" + pad),
        front(pad + "|" + " " * box_inner + "|" + pad),
        front(pad + "|" + "_" * box_inner + "|" + pad),
        front(""),
        front(colorize("20 CIGARETTES".center(inner), COLOR["light grey"])),
        "|" + "_" * inner + "|/",
    ]
    return lines


# The second cherry character flickers between red and orange across puffs.
_CHERRY_COLORS = (COLOR["red"], COLOR["orange"])
_cherry_count = 0


def cigarette_art(brand: str, length: int, total: int) -> list[str]:
    """Return a lit cigarette on one line, shrinking with *length*.

    The filter sits on the left and the burning tip on the right, so the
    paper between them gets shorter as the cigarette is smoked.
    """
    global _cherry_count

    length = max(0, min(length, total))

    # Cork filter: orange background with white speckles.
    filter_ = "".join(
        colorize(cell, COLOR["white"], COLOR["orange"])
        for cell in _CORK_CELLS
    )

    if length == 0:
        return [filter_ + colorize("▚", COLOR["grey"])]

    # White paper, then the lit end: a red cherry (▞), a second cherry that
    # alternates red/orange, and dark-grey ash (▚), with grey smoke.
    paper = colorize("█" * length, COLOR["white"])
    cherry_first = colorize("▞", COLOR["red"], bold=True)
    cherry_second = colorize(
        "▞", _CHERRY_COLORS[_cherry_count % 2], bold=True
    )
    _cherry_count += 1
    ash = colorize("▚", COLOR["grey"])
    smoke = colorize("~ \u0321 \u0300~", COLOR["grey"])
    return [filter_ + paper + cherry_first + cherry_second + ash + smoke]
