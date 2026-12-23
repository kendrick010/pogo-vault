"""
Fetches Pokemon GO base stats and maximum CP data from PogoAPI.

Combines the following endpoints:
    - /api/v1/pokemon_stats.json
    - /api/v1/pokemon_max_cp.json

Generates a combined JSON keyed by lowercase Pokémon name.
"""

import requests


BASE_URL = "https://pogoapi.net/api/v1"

STATS_URL = f"{BASE_URL}/pokemon_stats.json"
MAX_CP_URL = f"{BASE_URL}/pokemon_max_cp.json"


def fetch_json(url: str) -> list[dict]:
    """Fetch JSON data from a PogoAPI endpoint."""
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return response.json()


def load_pokemon() -> dict[str, dict]:
    """Fetch and combine Pokémon stats and maximum CP data."""

    # Fetch base stats and maximum CP datasets.
    stats_data = fetch_json(STATS_URL)
    max_cp_data = fetch_json(MAX_CP_URL)

    # Index maximum CP data by Pokédex number for efficient lookup.
    max_cp_lookup = {pokemon["id"]: pokemon["max_cp"] for pokemon in max_cp_data}

    pokemon_data = {}

    for pokemon in stats_data:
        # Extract Pokémon information.
        dex_num = pokemon["id"]
        name = pokemon["name"]
        key = name.lower()

        # Build the combined Pokémon entry.
        pokemon_data[key] = {
            "dex_num": dex_num,
            "name": name,
            "stats": {
                "attack": int(pokemon["base_attack"]),
                "defense": int(pokemon["base_defense"]),
                "stamina": int(pokemon["base_stamina"]),
            },
            "max_cp": max_cp_lookup.get(dex_num),
        }

    return pokemon_data
