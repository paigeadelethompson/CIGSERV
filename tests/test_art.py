from __future__ import annotations

import re

from sopel_cigarette_machine import art

_COLOR = re.compile(r"\x03\d{1,2}(?:,\d{1,2})?")


def _plain(text: str) -> str:
    text = _COLOR.sub("", text)
    for code in (art.RESET, art.BOLD):
        text = text.replace(code, "")
    return text


def test_brand_menu_covers_every_brand():
    menu = "\n".join(art.brand_menu())
    plain = _plain(menu)
    for brand in art.BRANDS:
        assert brand in plain


def test_pack_contains_brand_name():
    pack = "\n".join(art.pack_art("Marlboro"))
    assert "MARLBORO" in _plain(pack)
    assert "20 CIGARETTES" in _plain(pack)


def test_cigarette_shrinks():
    full = _plain("\n".join(art.cigarette_art("Camel", 24, 24)))
    half = _plain("\n".join(art.cigarette_art("Camel", 12, 24)))
    butt = _plain("\n".join(art.cigarette_art("Camel", 0, 24)))

    assert "█" * 24 in full
    assert "█" * 12 in half
    assert "█" * 2 not in butt
    assert "\u0300" in butt
    assert "▞▞" in full
    assert "~" in full


def test_cigarette_is_one_line():
    assert len(art.cigarette_art("Camel", 24, 24)) == 1
    assert len(art.cigarette_art("Camel", 0, 24)) == 1


def test_unknown_brand_still_renders():
    pack = "\n".join(art.pack_art("Unlisted Brand"))
    assert "UNLISTED BRAND" in _plain(pack)
