"""Console entry point for CIGSERV.

Runs Sopel against ``~/.CIGSERV/default.cfg`` unless a config is given on the
command line or through ``SOPEL_CONFIG``.
"""

from __future__ import annotations

import os
import sys
from collections.abc import Sequence

from sopel.cli.run import main as sopel_main

DEFAULT_CONFIG = "~/.CIGSERV/default.cfg"

_SUBCOMMANDS = ("start", "configure", "stop", "restart")
_GLOBAL_OPTIONS = ("-h", "--help", "-V", "--version")


def _has_config_option(args: Sequence[str]) -> bool:
    return any(
        arg in ("-c", "--config") or arg.startswith("--config=") for arg in args
    )


def _with_default_config(args: Sequence[str]) -> list[str]:
    args = list(args)
    if _has_config_option(args) or os.environ.get("SOPEL_CONFIG"):
        return args
    if args and args[0] in _GLOBAL_OPTIONS:
        return args

    config_args = ["--config", os.path.expanduser(DEFAULT_CONFIG)]
    if args and args[0] in _SUBCOMMANDS:
        return [args[0], *config_args, *args[1:]]
    return [*config_args, *args]


def main(argv: Sequence[str] | None = None) -> int | None:
    """Run Sopel with the CIGSERV configuration by default."""
    args = sys.argv[1:] if argv is None else argv
    return sopel_main(_with_default_config(args))
