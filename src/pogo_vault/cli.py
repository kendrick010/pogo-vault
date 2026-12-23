"""Command-line interface for pogo-vault."""

from __future__ import annotations

import argparse
from collections.abc import Sequence

from pogo_vault.commands.ingest import add_ingest_parser, run_ingest
from pogo_vault.commands.query import add_query_parser, run_query
from pogo_vault.commands.sample import add_sample_parser, run_sample_frames


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pogo-vault",
        description="",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    add_sample_parser(subparsers)
    add_ingest_parser(subparsers)
    add_query_parser(subparsers)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    handlers = {"sample": run_sample_frames, "ingest": run_ingest, "query": run_query}

    return handlers[args.command](args)


if __name__ == "__main__":
    raise SystemExit(main())
