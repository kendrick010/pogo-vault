import argparse


def add_query_parser(subparsers: argparse._SubParsersAction) -> None:
    parser = subparsers.add_parser(
        "query",
        help="Search the ingested inventory.",
    )


def run_query(args: argparse.Namespace) -> int:
    return 0
