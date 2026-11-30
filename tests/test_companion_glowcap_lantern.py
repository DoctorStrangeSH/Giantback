"""Glowcap Lantern must be server-authoritative and reveal only nearby Rootvault traps."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
WORLD = (ROOT / "World.server.luau").read_text(encoding="utf-8")
HUD = (ROOT / "HUD.client.luau").read_text(encoding="utf-8")
START = WORLD.index("local glowcapLanternReadyAt = {}")
END = WORLD.index("local function rollCompanionGift(biomeName, companionLevel, bondStage)", START)
ABILITY = WORLD[START:END]


class GlowcapLanternTests(unittest.TestCase):
    def test_requires_owned_equipped_glowcap_and_live_character(self):
        self.assertIn('player:GetAttribute("Ready") ~= true', ABILITY)
        self.assertIn('player:GetAttribute("Glowcap") ~= true', ABILITY)
        self.assertIn('player:GetAttribute("Companion") ~= "Glowcap"', ABILITY)
        self.assertIn("humanoid.Health <= 0", ABILITY)

    def test_only_activates_in_dusk_or_rootvault(self):
        self.assertIn('isPositionInsideBiome(root.Position, "Dusk")', ABILITY)
        self.assertIn("rootvaultInside[player] == true", ABILITY)
        self.assertIn("not inRootvault and not inDusk", ABILITY)

    def test_mutation_rarity_controls_light_and_reveal_radius(self):
        for value in ("= 22,", "= 26,", "= 30,", "= 34,"):
            self.assertIn(value, ABILITY)
        self.assertIn('light.Range = radius', ABILITY)

    def test_lantern_is_timed_and_has_server_cooldown(self):
        self.assertIn("GLOWCAP_LANTERN_DURATION = 12", ABILITY)
        self.assertIn("GLOWCAP_LANTERN_COOLDOWN = 60", ABILITY)
        self.assertIn("glowcapLanternReadyAt[player] = now + GLOWCAP_LANTERN_COOLDOWN", ABILITY)
        self.assertIn("workspace:GetServerTimeNow() < untilTime", ABILITY)

    def test_only_nearby_rootvault_traps_are_revealed(self):
        self.assertIn('workspace:FindFirstChild("Rootvault")', ABILITY)
        self.assertIn('trap:GetAttribute("TrapDamage") ~= nil', ABILITY)
        self.assertIn("(trap.Position - root.Position).Magnitude <= radius", ABILITY)
        self.assertIn('highlight.Name = "GlowcapHazardReveal"', ABILITY)

    def test_prism_sense_resource_nodes_are_not_modified(self):
        self.assertNotIn("PrismSenseHidden", ABILITY)
        self.assertNotIn("ResourceNodes", ABILITY)

    def test_light_and_highlights_are_cleaned_up(self):
        self.assertIn("if light.Parent then light:Destroy() end", ABILITY)
        self.assertIn("highlight:Destroy()", ABILITY)
        self.assertIn("glowcapLanternReadyAt[player] = nil", ABILITY)

    def test_hud_card_sends_only_the_named_action(self):
        self.assertIn('button(lanternCard, "ActivateGlowcapLantern"', HUD)
        self.assertIn('event:FireServer("ActivateGlowcapLantern")', HUD)
        self.assertNotIn('FireServer("ActivateGlowcapLantern",', HUD)


if __name__ == "__main__":
    unittest.main()
