import pytest

from fp.battle.state import Battle, Pokemon
from fp.data.sets.smogon import SmogonSets
from fp.modes.bss import BSSMode
from fp.modes.standard_battle import StandardBattleMode


def stats_entry(raw_count):
    return {
        "Raw count": raw_count,
        "Abilities": {},
        "Items": {},
        "Moves": {},
        "Spreads": {},
        "Tera Types": {},
        "Teammates": {},
        "Checks and Counters": {},
    }


class TestMegaMissingFromUsageStats:
    def _battle(self, mode):
        battle = Battle(None)
        battle.generation = "gen9"
        battle.mode = mode
        battle.team_preview = False
        battle.opponent.active = Pokemon("charizard", 100)
        battle.opponent.active.revealed = True
        return battle

    def _sets(self, counts):
        sets = SmogonSets()
        sets.all_pkmn_counts = {name: {"raw_count": n} for name, n in counts.items()}
        return sets

    @pytest.mark.parametrize("mode", [StandardBattleMode, BSSMode])
    def test_mega_missing_from_the_stats_is_not_assumed(self, mode):
        battle = self._battle(mode())
        sets = self._sets({"charizard": 20, "charizardmegay": 30})
        formes = battle.mode.opponent_possible_mega_evolutions(battle, sets)
        assert [(mega, count) for _, (mega, _), count in formes] == [
            ("charizardmegay", 30)
        ]

    @pytest.mark.parametrize("mode", [StandardBattleMode, BSSMode])
    def test_sampling_works_when_no_forme_has_a_count(self, mode):
        battle = self._battle(mode())
        battle.mode.sample_mega_evolution(battle, 0, self._sets({}))
        assert battle.opponent.active.item in ("charizarditex", "charizarditey")


class TestFormeReachedFromSeveralBaseFormes:
    def test_zygarde_mega_does_not_break_the_lookup(self, monkeypatch):
        sets = SmogonSets()
        stats = {"Zygarde-Mega": stats_entry(10), "Garchomp": stats_entry(100)}
        monkeypatch.setattr(sets, "_get_smogon_stats_json", lambda url: stats)
        infos = sets._get_pokemon_information("unused", ["zygarde"])
        assert "zygardemega" in infos and "garchomp" not in infos
