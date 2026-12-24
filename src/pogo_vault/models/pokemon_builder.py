from pathlib import Path

from pogo_vault.models.models import Appraisal, Pokemon, PokemonStats
from pogo_vault.mechanics import calculate_cp, estimate_cpm


class PokemonBuilder:

    @staticmethod
    def build(
        name: str,
        source: Path,
        appraisal: Appraisal,
        raw_stats: dict,
        cpms: dict[float, float],   # from load_cpm()
    ) -> Pokemon:

        stats = PokemonStats(
            base_attack=raw_stats["stats"]["attack"],
            base_defense=raw_stats["stats"]["defense"],
            base_stamina=raw_stats["stats"]["stamina"],
        )

        ivs = appraisal.ivs

        if any(v is None for v in (ivs.attack, ivs.defense, ivs.stamina)):
            raise ValueError("Cannot calculate CP without health and all three IVs")
        if appraisal.hp is None:
            raise ValueError("Cannot calculate CP without HP")

        # Estimate the CPM from the HP window, then compute CP from it.
        base = (stats.base_attack, stats.base_defense, stats.base_stamina)
        iv_tuple = (ivs.attack, ivs.defense, ivs.stamina)
        
        cpm = estimate_cpm(appraisal.hp, stats.base_stamina, ivs.stamina, cpms)
        appraisal.cp = calculate_cp(*base, *iv_tuple, cpm)

        pokemon = Pokemon(
            name=name,
            source=source,
            appraisal=appraisal,
            stats=stats,
        )

        errors = pokemon.validate()

        if errors:
            raise ValueError(
                f"Invalid Pokémon {name}: {'; '.join(errors)}"
            )

        return pokemon