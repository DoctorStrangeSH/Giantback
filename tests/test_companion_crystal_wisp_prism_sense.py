"""Crystal Wisp Prism Sense must be activatable, bounded and server-authoritative."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
WORLD = (ROOT / "World.server.luau").read_text(encoding="utf-8")
HUD = (ROOT / "HUD.client.luau").read_text(encoding="utf-8")
START = WORLD.index("local prismSenseReadyAt = {}")
END = WORLD.index("event.OnServerEvent:Connect(function(player, action, payload)", START)
SENSE = WORLD[START:END]


class CrystalWispPrismSenseTests(unittest.TestCase):
    def test_activation_requires_owned_equipped_wisp_and_ready_profile(self):
        for marker in (
            'player:GetAttribute("Ready") ~= true',
            'player:GetAttribute("CrystalWisp") ~= true',
            'player:GetAttribute("Companion") ~= "CrystalWisp"',
            'player:GetAttribute("InCrystalGrotto") ~= true',
            'player:GetAttribute("InCrystalEcho") ~= true',
        ):
            self.assertIn(marker, SENSE)

    def test_ability_has_a_bounded_duration_and_cooldown(self):
        self.assertIn("PRISM_SENSE_BASE_DURATION = 18", SENSE)
        self.assertIn("PRISM_SENSE_COOLDOWN = 55", SENSE)
        self.assertIn("prismSenseReadyAt[player] = now + PRISM_SENSE_COOLDOWN", SENSE)
        self.assertIn('player:SetAttribute("PrismSenseUntil", untilTime)', SENSE)

    def test_mutation_rarity_extends_duration_by_small_fixed_steps(self):
        for marker in (
            '["Необычный"] = 0',
            '["Редкий"] = 2',
            '["Эпический"] = 4',
            '["Легендарный"] = 6',
        ):
            self.assertIn(marker, SENSE)

    def test_only_hidden_grotto_nodes_are_revealed_and_then_hidden_again(self):
        self.assertIn('glade:FindFirstChild("CrystalGrotto")', SENSE)
        self.assertIn('model:GetAttribute("PrismSenseHidden") == true', SENSE)
        self.assertIn('descendant.Transparency = 1', SENSE)
        self.assertIn('descendant.Enabled = revealed', SENSE)

    def test_server_action_dispatches_activation(self):
        self.assertIn('if action == "ActivatePrismSense" then', WORLD)
        self.assertIn("activatePrismSense(player)", WORLD)

    def test_companion_profile_exposes_the_existing_ability(self):
        self.assertIn('selectedPet.id == "CrystalWisp" and owned', HUD)
        self.assertIn('button(prismCard, "ActivatePrismSense"', HUD)
        self.assertIn('event:FireServer("ActivatePrismSense")', HUD)

    def test_existing_hidden_resource_collection_still_checks_server_timer(self):
        self.assertIn('player:GetAttribute("PrismSenseUntil")) or 0) < workspace:GetServerTimeNow()', WORLD)
        self.assertIn('def.hiddenByPrismSense and', WORLD)


if __name__ == "__main__":
    unittest.main()
