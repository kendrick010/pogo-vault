# AGENTS.md
 
Instructions for coding agents working in this repository. Read this before changing code.
 
## What this project is
 
`pogo-vault` reads Pokémon GO appraisal screen recordings, extracts each Pokémon's name, HP, IVs and lucky flag, stores them in SQLite, and turns a natural-language request into rules. Those rules are dry-run against the inventory, then compiled into an in-game search string.
 
Pipeline: `ingest` (video → frames → appraisal records) → `query` (request → agent → rules → dry run → compiler → search string).
 
## Layout
 
- `src/pogo_vault/` — package code
  - `ingestion/` — `bars.py` (IV bars), `ocr.py` (name, HP, lucky), `frames.py` (card-based frame extraction)
  - `mechanics.py` — HP, CP, CPM range, level matching, CPM estimation
  - `models/` — `Pokemon`, `Appraisal`, `PokemonStats`, `PokemonBuilder`
  - `llm/` — `agent.py` (`PogoAgent`), `tools.py`, `prompts.py`
  - `commands/` — CLI handlers (`ingest`, `query`)
  - `rule_compiler.py` — rules → search string
- `tests/` — `unit/`, `integration/`, `fixtures/`
- `data/` — reference data, not committed
- `Makefile` — the supported entry points
 
If a path above doesn't exist, search for the module before creating a new one.
 
## Commands
 
Use `uv` and `make`. Do not call `pip` or `python` directly.
 
- `make install` — set up the environment
- `make test` — run the test suite
- `make format` / `make format-check` — Ruff formatting
- `make ingest RECORDING=path.mov` — one recording per run
- `make query REQUEST="..." INVENTORY=inventory.db [EXPORT=file.txt]`
 
Run `make test` and `make format-check` before you finish a change.
 
## Game mechanics (read before touching `mechanics.py`)
 
These formulas are the source of truth. Do not change them to make a test pass.
 
- **HP** = `max(10, floor((base_stamina + iv_stamina) * cpm))`
- **CP** = `max(10, floor((base_attack + iv_attack) * sqrt(base_defense + iv_defense) * sqrt(base_stamina + iv_stamina) * cpm² / 10))`
- **HP is floored**, so the true CPM is not a single value. It lies in `[hp / total, (hp + 1) / total)`.
- **Do not derive CPM as `hp / total`.** That is the bottom of the range, not the multiplier. It gives CP that is too low.
- **Several levels can match one HP.** Use `match_levels` to get every candidate. Set `appraisal.cp` only when all candidates agree on one CP.
- **Estimate CPM** with `estimate_cpm`: the midpoint of the HP window, snapped to the nearest table value.
- **Level and CP are estimates.** Keep the candidate list when the match is ambiguous, and say so in any output that uses them.
- **Regional forms** (e.g. Hisuian) have different base stats under the same species name. Do not assume the regular form's stats apply.
 
## Data and secrets
 
- Never commit `.env`, API keys, or `inventory.db`.
- Screenshots and recordings can show locations, dates and nicknames. Keep them in `tests/fixtures/`, and do not publish them.
- `GROQ_API_KEY` comes from the environment. Never hardcode it or print it.
- The CPM table is fetched from a URL by `load_cpm()`. Tests that need it should skip cleanly when it's unavailable, or use a fixture.
 
## LLM agent rules
 
- The agent must call `dry_run` before `submit_rules`. Do not return rules as plain text.
- `dry_run` queries SQLite with allow-listed fields and operators. Do not build SQL from raw model output.
- Only `rule_compiler.py` produces the search string. Do not hand-write search tokens elsewhere.
- Search tokens come from a community cheat sheet and are not verified in-game. Mark any change to token output as unverified.
- Model tool-call failures (for example, `tool_use_failed`) should be retried or surfaced, not silently ignored.
 
## Tests
 
- Unit tests don't need screenshots, recordings or network access.
- Integration tests read real fixtures. They skip when fixtures are missing; they must not fail because of that.
- Guide JSON files in `tests/fixtures/screenshots/guides/` are the ground truth for appraisal values. Do not edit a guide to make a test pass. If a guide looks wrong, say so.
- When you add a test for a bug, make the test fail on the old behavior first.
 
## Things not to build
 
- No automation of the game client (auto-clickers, gesture scripts, or anything that drives the app). Pokémon GO prohibits third-party automation.
- No scraping of paid services or third-party exports.
 
## Workflow
 
1. Read the relevant module and its tests before editing.
2. Make the smallest change that fixes the problem.
3. Run `make test` and `make format-check`.
4. Report what you changed, what you ran, and anything you could not verify (for example, in-game search syntax or fixtures that aren't in the repo).
 