"""Generate an inventory search query for selecting and/or transferring."""

from __future__ import annotations

import argparse
from pathlib import Path

from pogo_vault.commands.utils.inventory_check import inventory_check
from pogo_vault.config import get_config
from pogo_vault.llm.agent import PogoAgent
from pogo_vault.rule_compiler import compile_rules


def add_query_parser(subparsers: argparse._SubParsersAction) -> None:
    parser = subparsers.add_parser(
        "query",
        help="Search the ingested inventory.",
    )
    parser.add_argument(
        "request",
        type=str,
        help="Natural language query about their Pokemon GO inventory.",
    )
    parser.add_argument(
        "inventory",
        type=inventory_check,
        help="Inventory sqlite path.",
    )
    parser.add_argument(
        "--export",
        type=Path,
        metavar=get_config().workspace_dir / "query.txt",
        help="Write the search query to this text file instead.",
    )


def run_query(args: argparse.Namespace) -> int:
    """Ask the agent for rules matching the request, compile them, and print or export the query.

    Prints the query to stdout unless --export is given, in which case it is
    written to that file. Returns 0 on success. Errors from the agent propagate
    to the caller.
    """
    agent = PogoAgent(Path(args.inventory))
    rules = agent.find_rules(args.request)
    search_query = compile_rules(rules)

    if args.export is None:
        print(search_query)
    else:
        args.export.write_text(search_query + "\n", encoding="utf-8")
        print(f"Wrote search query to {args.export}")

    return 0