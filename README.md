# sopel-cigarette-machine

An IRC cigarette machine for [Sopel](https://sopel.chat/). It stocks a
selection of brands (with Unicode pseudo-logos and varieties), vends packs as
ASCII art, and tracks a cigarette as it burns down puff by puff.

![CIGSERV running in IRC](CIGSERV.png)

## Commands

The commands use the apostrophe prefix (`'`):

| Command | What it does |
| --- | --- |
| `'cigs` | Show the machine's brand selection (two columns, colored) |
| `'buy` | Buy a random pack and get a cigarette |
| `'buy Camel` | Buy a specific brand (unambiguous prefixes work, e.g. `'buy luck`) |
| `'smoke` | Take a drag; the cigarette gets shorter every time |

`'smoke` tracks the cigarette on its own — you don't need to `'buy` first. It
lights a fresh one when you have none (or when the last one is spent), then
burns it down until it hits the filter.

State is kept per channel (or private message) and per nick, in memory, so it
resets when the bot restarts.

## Install

Requires Python 3.9+ and [Poetry](https://python-poetry.org/).

```sh
poetry install
```

Install the package into the same environment as Sopel's so the
`sopel.plugins` entry point is discovered:

```sh
poetry add sopel
poetry install
```

## Configure

Copy `sopel.cfg.example` to `~/.CIGSERV/default.cfg` (or your Sopel config) and
fill in the nick, server, and channel. The important parts:

```ini
[core]
prefix = '
help_prefix = '
nick = CIGSERV
host = ircd.chat
port = 6697
use_ssl = true
owner = yournick
enable =
    cigserv
channels =
    "#tcpdirect"

# Outbound flood limiter: burst the menu, then 60 lines/second.
flood_burst_lines = 120
flood_refill_rate = 60
flood_penalty_ratio = 0
```

`prefix` is a regex, but a plain apostrophe needs no escaping. The `enable`
list makes the cigarette machine the only loaded plugin (Sopel always loads
its `coretasks` plugin, which handles the IRC protocol).

## Run

```sh
poetry run CIGSERV
```

`CIGSERV` runs Sopel against `~/.CIGSERV/default.cfg` by default. Pass a
different config through the usual Sopel options:

```sh
poetry run CIGSERV --config /path/to/default.cfg
```

## Development

The art module has no Sopel dependency, so its tests run on their own:

```sh
poetry run pytest
```
