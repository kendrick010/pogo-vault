"""Tool definitions the agent can call."""

CONDITION_LIST = {
    "type": "array",
    "items": {
        "type": "object",
        "properties": {
            "field": {"type": "string"},
            "op": {"type": "string", "enum": ["==", "!=", ">=", "<=", ">", "<"]},
            "value": {},
        },
        "required": ["field", "op", "value"],
    },
}

RULE_PARAMETERS = {
    "type": "object",
    "properties": {
        "include": CONDITION_LIST,
        "exclude": CONDITION_LIST,
        "sort_by": {"type": "string", "enum": ["cp", "name", "iv_total"]},
    },
    "required": ["include"],
}

DRY_RUN_TOOL = {
    "type": "function",
    "function": {
        "name": "dry_run",
        "description": "Check rules against the inventory. Returns the match count and the first 10 matches.",
        "parameters": RULE_PARAMETERS,
    },
}

SUBMIT_RULES_TOOL = {
    "type": "function",
    "function": {
        "name": "submit_rules",
        "description": "Submit the final rule set. Ends the query.",
        "parameters": RULE_PARAMETERS,
    },
}

TOOL_DEFINITIONS = [DRY_RUN_TOOL, SUBMIT_RULES_TOOL]