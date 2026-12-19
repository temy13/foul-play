from fp.battle.state import Battle, Pokemon
from fp.data.sets.smogon import SmogonSets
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
    def _battle(self):
        battle = Battle(None)
        battle.generation = "gen9"
        battle.mode = StandardBattleMode()
        battle.team_preview = False
        battle.opponent.active = Pokemon("charizard", 100)
        return battle

    def test_mega_without_a_count_is_treated_as_unused(self):
        battle, sets = self._battle(), SmogonSets()
        sets.all_pkmn_counts = {"charizard": {"raw_count": 100}}
        formes = battle.mode.opponent_possible_mega_evolutions(battle, sets)
        assert [count for *_, count in formes] == [0, 0]

    def test_sampling_works_when_no_mega_has_a_count(self):
        battle, sets = self._battle(), SmogonSets()
        sets.all_pkmn_counts = {"charizard": {"raw_count": 100}}
        battle.mode.sample_mega_evolution(battle, 0, sets)
        assert battle.opponent.active.item in ("charizarditex", "charizarditey")


class TestFormeReachedFromSeveralBaseFormes:
    def test_zygarde_mega_does_not_break_the_lookup(self, monkeypatch):
        sets = SmogonSets()
        stats = {"Zygarde-Mega": stats_entry(10), "Garchomp": stats_entry(100)}
        monkeypatch.setattr(sets, "_get_smogon_stats_json", lambda url: stats)
        infos = sets._get_pokemon_information("unused", ["zygarde"])
        assert "zygardemega" in infos and "garchomp" not in infos
