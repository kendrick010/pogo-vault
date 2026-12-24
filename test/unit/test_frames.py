from pogo_vault.ingestion.frames import FrameAppraisal
from pogo_vault.models.models import Appraisal, PokemonIV


def _card(name="psyduck", hp=50, attack=10, source=None) -> FrameAppraisal:
    return FrameAppraisal(
        name=name,
        appraisal=Appraisal(hp=hp, ivs=PokemonIV(attack, 10, 10)),
        source=source,
    )


def test_frame_appraisals_match_on_name_hp_and_ivs():
    assert _card(source="a.png") == _card(source="b.png")


def test_frame_appraisals_differ_when_identity_fields_differ():
    assert _card() != _card(name="magikarp")
    assert _card() != _card(hp=51)
    assert _card() != _card(attack=11)
    assert _card() != "psyduck"
