"""
Fetches Pokemon GO base stats and CP multipliers from PogoAPI.

Uses the following endpoints:
    - /api/v1/pokemon_stats.json
    - /api/v1/cp_multiplier.json
"""

import requests

BASE_URL = "https://pogoapi.net/api/v1"
STATS_URL = f"{BASE_URL}/pokemon_stats.json"
CPM_URL = f"{BASE_URL}/cp_multiplier.json"


def fetch_json(url: str) -> list[dict]:
    """Fetch JSON data from a PogoAPI endpoint."""
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return response.json()


def load_pokemon() -> dict[str, dict]:
    """Fetch Pokémon stats data."""
    stats_data = fetch_json(STATS_URL)

    pokemon_data = {}

    for pokemon in stats_data:
        name = pokemon["pokemon_name"]
        key = name.lower()

        # Keep the Normal form when multiple forms exist.
        if key in pokemon_data and pokemon["form"] != "Normal":
            continue

        pokemon_data[key] = {
            "dex_num": pokemon["pokemon_id"],
            "name": name,
            "stats": {
                "attack": int(pokemon["base_attack"]),
                "defense": int(pokemon["base_defense"]),
                "stamina": int(pokemon["base_stamina"]),
            },
        }

    return pokemon_data


def load_cpm() -> dict[float, float]:
    """Fetch Pokémon CP multipliers."""
    cpm_data = fetch_json(CPM_URL)

    return {
        float(entry["level"]): float(entry["multiplier"])
        for entry in cpm_data
    }