"""Check rules against the inventory database with SQL WHERE clauses."""

import sqlite3
from pathlib import Path

TABLE = "pokemon"
NUMERIC = {"cp", "hp", "iv_attack", "iv_defense", "iv_stamina"}
FIELDS = NUMERIC | {"name", "lucky"}
SQL_OPS = {"==": "=", "!=": "!=", ">=": ">=", "<=": "<=", ">": ">", "<": "<"}
ORDER = {
    "cp": "cp DESC",
    "name": "name ASC",
    "iv_total": "(iv_attack + iv_defense + iv_stamina) DESC",
}


def _condition(cond: dict, params: list) -> str:
    field, op, value = cond["field"], cond["op"], cond["value"]
    if field not in FIELDS:
        raise ValueError(f"unknown field {field!r}")
    if op not in SQL_OPS:
        raise ValueError(f"unknown operator {op!r}")
    if field == "lucky":
        value = int(bool(value))
    elif field in NUMERIC:
        value = int(value)
    else:
        value = str(value).lower()
    params.append(value)
    return f"{field} {SQL_OPS[op]} ?"


def _where(include: list, exclude: list, params: list) -> str:
    parts = [_condition(c, params) for c in include]
    parts += [f"NOT ({_condition(c, params)})" for c in exclude]
    return " AND ".join(parts) or "1 = 1"


def dry_run(db_path: Path, include: list, exclude: list | None = None,
            sort_by: str = "cp", limit: int = 10) -> dict:
    if sort_by not in ORDER:
        raise ValueError(f"unknown sort {sort_by!r}")
    params: list = []
    where = _where(include, exclude or [], params)

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        count = conn.execute(
            f"SELECT COUNT(*) FROM {TABLE} WHERE {where}", params
        ).fetchone()[0]
        rows = conn.execute(
            f"SELECT name, cp, hp, lucky, iv_attack, iv_defense, iv_stamina "
            f"FROM {TABLE} WHERE {where} ORDER BY {ORDER[sort_by]} LIMIT ?",
            [*params, limit],
        ).fetchall()
    finally:
        conn.close()

    sample = []
    for r in rows:
        d = dict(r)
        d["lucky"] = bool(d["lucky"])
        sample.append(d)
    return {"count": count, "sample": sample}