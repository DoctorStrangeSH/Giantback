"""The Moon Moth's restorative pulse is server-authoritative and habitat-gated."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
WORLD = (ROOT / "World.server.luau").read_text(encoding="utf-8")
CLIENT = (ROOT / "Album.client.luau").read_text(encoding="utf-8")
START = WORLD.index("-- The Moth's first active gameplay talent")
END = WORLD.index("\nlocal function rollCompanionGift", START)
MEND = WORLD[START:END]


class MothLunarMendTests(unittest.TestCase):
    def test_requires_ready_owned_and_equipped_moth(self):
        for marker in (
            'player:GetAttribute("Ready") == true',
            'player:GetAttribute("Moth") == true',
            'player:GetAttribute("Companion") == "Moth"',
        ):
            self.assertIn(marker, MEND)

    def test_only_activates_in_the_dusk_biome(self):
        self.assertIn('isPositionInsideBiome(root.Position, "Dusk")', MEND)

    def test_heal_is_capped_and_never_exceeds_max_health(self):
        self.assertIn("local healAmount = math.min(MOTH_LUNAR_MEND_BASE + mutationBonus, 10)", MEND)
        self.assertIn("humanoid.Health = math.min(humanoid.MaxHealth, beforeHealth + healAmount)", MEND)
        self.assertIn("humanoid.Health < humanoid.MaxHealth", MEND)

    def test_mutation_rarity_improves_heal_by_a_small_bounded_amount(self):
        for marker in (
            '["Необычный"] = 1',
            '["Редкий"] = 2',
            '["Эпический"] = 3',
            '["Легендарный"] = 4',
        ):
            self.assertIn(marker, MEND)

    def test_cooldown_starts_only_after_successful_health_restoration(self):
        self.assertIn("local MOTH_LUNAR_MEND_COOLDOWN = 45", MEND)
        self.assertIn("if restored > 0 then", MEND)
        self.assertIn("mothLunarMendReadyAt[player] = now + MOTH_LUNAR_MEND_COOLDOWN", MEND)

    def test_visual_pulse_is_replicated_and_client_side_only(self):
        self.assertIn('player:SetAttribute("MothLunarMendUntil", workspace:GetServerTimeNow() + 2.4)', MEND)
        self.assertIn('GetAttributeChangedSignal("MothLunarMendUntil")', CLIENT)
        self.assertIn("playMothAbilityBurst(models[player])", CLIENT)

    def test_player_cooldown_state_is_cleaned_up(self):
        self.assertIn("mothLunarMendReadyAt[player] = nil", MEND)


if __name__ == "__main__":
    unittest.main()
