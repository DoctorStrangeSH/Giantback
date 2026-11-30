"""Moss Turtle Sanctuary must be a server-authoritative, interruptible Grove recovery."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
WORLD = (ROOT / "World.server.luau").read_text(encoding="utf-8")
HUD = (ROOT / "HUD.client.luau").read_text(encoding="utf-8")
START = WORLD.index("local mossTurtleShelterReadyAt = {}")
END = WORLD.index("local function rollCompanionGift(biomeName, companionLevel, bondStage)", START)
ABILITY = WORLD[START:END]


class MossTurtleSanctuaryTests(unittest.TestCase):
    def test_requires_owned_equipped_turtle_and_live_ready_character(self):
        self.assertIn('player:GetAttribute("Ready") ~= true', ABILITY)
        self.assertIn('player:GetAttribute("MossTurtle") ~= true', ABILITY)
        self.assertIn('player:GetAttribute("Companion") ~= "MossTurtle"', ABILITY)
        self.assertIn("humanoid.Health <= 0", ABILITY)

    def test_only_works_in_the_existing_grove_biome(self):
        self.assertIn('isPositionInsideBiome(root.Position, "Grove")', ABILITY)
        self.assertIn("безопасной Роще", ABILITY)

    def test_full_health_does_not_consume_the_cooldown(self):
        full_health = ABILITY.index("if humanoid.Health >= humanoid.MaxHealth then")
        cooldown = ABILITY.index("mossTurtleShelterReadyAt[player] = now +")
        self.assertLess(full_health, cooldown)

    def test_mutation_bonus_is_bounded_to_twelve_total_healing(self):
        for value in ("= 1,", "= 2,", "= 3,", "= 4,"):
            self.assertIn(value, ABILITY)
        self.assertIn("math.min(12, 8 + (mossTurtleShelterBonus[rarity] or 0))", ABILITY)

    def test_recovery_is_gradual_and_interrupts_when_damage_is_taken(self):
        self.assertIn("MOSS_TURTLE_SHELTER_TICKS = 4", ABILITY)
        self.assertIn("for tickIndex = 1, MOSS_TURTLE_SHELTER_TICKS do", ABILITY)
        self.assertIn("humanoid.Health < previousHealth - 0.01", ABILITY)
        self.assertIn("Тихая гавань прервана", ABILITY)

    def test_leaving_grove_unequipping_or_respawning_stops_the_channel(self):
        self.assertIn('player.Character ~= character', ABILITY)
        self.assertIn('player:GetAttribute("Companion") ~= "MossTurtle"', ABILITY)
        self.assertIn('not isPositionInsideBiome(root.Position, "Grove")', ABILITY)

    def test_server_cooldown_and_remote_dispatch_are_present(self):
        self.assertIn("MOSS_TURTLE_SHELTER_COOLDOWN = 60", ABILITY)
        self.assertIn('if action == "ActivateMossTurtleShelter" then', WORLD)
        self.assertIn("activateMossTurtleShelter(player)", WORLD)

    def test_profile_card_sends_no_client_heal_values(self):
        self.assertIn('button(shelterCard, "ActivateMossTurtleShelter"', HUD)
        self.assertIn('event:FireServer("ActivateMossTurtleShelter")', HUD)
        self.assertNotIn("FireServer(\"ActivateMossTurtleShelter\",", HUD)

    def test_cooldown_state_is_cleaned_up(self):
        self.assertIn("mossTurtleShelterReadyAt[player] = nil", ABILITY)


if __name__ == "__main__":
    unittest.main()
