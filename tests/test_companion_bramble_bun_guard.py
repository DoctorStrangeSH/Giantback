"""Bramble Bun's guard must mitigate the existing server hazard damage paths."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
WORLD = (ROOT / "World.server.luau").read_text(encoding="utf-8")
HUD = (ROOT / "HUD.client.luau").read_text(encoding="utf-8")
START = WORLD.index("local brambleGuardUntil = {}")
END = WORLD.index("local harvestSpriteReadyAt = {}", START)
ABILITY = WORLD[START:END]


class BrambleBunGuardTests(unittest.TestCase):
    def test_requires_owned_equipped_companion_and_live_character(self):
        self.assertIn('player:GetAttribute("Ready") ~= true', ABILITY)
        self.assertIn('player:GetAttribute("BrambleBun") ~= true', ABILITY)
        self.assertIn('player:GetAttribute("Companion") ~= "BrambleBun"', ABILITY)
        self.assertIn('humanoid.Health <= 0', ABILITY)

    def test_only_activates_in_supported_dungeon_zones(self):
        self.assertIn('player:GetAttribute("InRootvault") ~= true', ABILITY)
        self.assertIn('player:GetAttribute("InCrystalGrotto") ~= true', ABILITY)
        self.assertIn('player:GetAttribute("InCrystalEcho") ~= true', ABILITY)

    def test_mutation_rarity_controls_damage_reduction(self):
        for value in ("0.15", "0.20", "0.25", "0.30"):
            self.assertIn(value, ABILITY)
        self.assertIn("math.floor(damage * reduction + 0.5)", ABILITY)
        self.assertIn("damage = math.max(1, damage - prevented)", ABILITY)

    def test_guard_duration_and_cooldown_are_server_owned(self):
        self.assertIn("BRAMBLE_GUARD_DURATION = 12", ABILITY)
        self.assertIn("BRAMBLE_GUARD_COOLDOWN = 60", ABILITY)
        self.assertIn("brambleGuardUntil[player] = now + duration", ABILITY)
        self.assertIn("brambleGuardReadyAt[player] = now + BRAMBLE_GUARD_COOLDOWN", ABILITY)

    def test_existing_crystal_fall_and_rootvault_trap_damage_use_guard_helper(self):
        self.assertIn("applyCompanionHazardDamage(player, humanoid, 18)", WORLD)
        self.assertIn("applyCompanionHazardDamage(player, humanoid, math.clamp", WORLD)
        self.assertEqual(WORLD.count("humanoid:TakeDamage("), 1)

    def test_server_dispatch_and_profile_button_exist(self):
        self.assertIn('if action == "ActivateBrambleGuard" then', WORLD)
        self.assertIn("activateBrambleGuard(player)", WORLD)
        self.assertIn('button(guardCard, "ActivateBrambleGuard"', HUD)
        self.assertIn('event:FireServer("ActivateBrambleGuard")', HUD)

    def test_cooldown_state_is_cleaned_up(self):
        self.assertIn("brambleGuardUntil[player] = nil", ABILITY)
        self.assertIn("brambleGuardReadyAt[player] = nil", ABILITY)


if __name__ == "__main__":
    unittest.main()
