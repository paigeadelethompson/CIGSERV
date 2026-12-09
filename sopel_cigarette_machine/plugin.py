"""Sopel plugin: an IRC cigarette machine.

Commands (with the ``'`` prefix configured in ``[core] prefix``):

* ``'cigs``  -- show the full brand selection
* ``'buy``   -- buy a pack (optionally ``'buy Camel``)
* ``'smoke`` -- take a drag; the cigarette gets shorter every time
"""

from __future__ import annotations

import random
from dataclasses import dataclass

from sopel import plugin

from . import art

CIGARETTE_LENGTH = 24
SMOKE_STEP = 3


@dataclass
class Cigarette:
    brand: str
    length: int = CIGARETTE_LENGTH


# (channel-or-nick, nick) -> the cigarette that user is working on
_SMOKERS: dict[tuple[str, str], Cigarette] = {}


def _key(trigger) -> tuple[str, str]:
    return (trigger.sender, trigger.nick.lower())


def _find_brand(text: str) -> str | None:
    """Resolve a user-typed brand, allowing unambiguous prefixes."""
    wanted = text.strip().lower()
    if not wanted:
        return None

    for brand in art.BRANDS:
        if brand.lower() == wanted:
            return brand

    matches = [brand for brand in art.BRANDS if brand.lower().startswith(wanted)]
    return matches[0] if len(matches) == 1 else None


@plugin.command("cigs")
@plugin.example("'cigs")
def cigs(bot, trigger):
    """Show every brand in the machine."""
    bot.say("The machine is stocked with:")
    for line in art.brand_menu():
        bot.say(line)


@plugin.command("buy")
@plugin.example("'buy", "'buy Camel")
def buy(bot, trigger):
    """Buy a pack of cigarettes (and pick one out)."""
    requested = (trigger.group(2) or "").strip()

    if requested:
        brand = _find_brand(requested)
        if brand is None:
            bot.reply(
                "The machine doesn't stock %r. Try 'cigs for the selection."
                % requested
            )
            return
    else:
        brand = random.choice(list(art.BRANDS))

    for line in art.pack_art(brand):
        bot.say(line)

    _SMOKERS[_key(trigger)] = Cigarette(brand)
    colored = art.colorize(brand, art.brand_color(brand), bold=True)
    bot.say("One pack of %s in your pocket. Try 'smoke." % colored)


@plugin.command("smoke")
@plugin.example("'smoke")
def smoke(bot, trigger):
    """Take a drag; the cigarette burns down a little each time."""
    key = _key(trigger)
    cigarette = _SMOKERS.get(key)

    if cigarette is None or cigarette.length <= 0:
        brand = random.choice(list(art.BRANDS))
        cigarette = Cigarette(brand)
        _SMOKERS[key] = cigarette
        colored = art.colorize(brand, art.brand_color(brand), bold=True)
        bot.say("You light up a %s." % colored)

    for line in art.cigarette_art(
        cigarette.brand, cigarette.length, CIGARETTE_LENGTH
    ):
        bot.say(line)

    cigarette.length = max(0, cigarette.length - SMOKE_STEP)
    if cigarette.length == 0:
        bot.say("Down to the filter.")
