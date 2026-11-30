"""Dewdrop Rain accelerates only the nearest growing crop on the owner's farm."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
WORLD = (ROOT / "World.server.luau").read_text(encoding="utf-8")
HUD = (ROOT / "HUD.client.luau").read_text(encoding="utf-8")
START = WORLD.index("local dewdropRainReadyAt = {}")
END = WORLD.index("local function activateHarvestSprite(player)", START)
ABILITY = WORLD[START:END]


class DewdropRainTests(unittest.TestCase):
    def test_requires_ready_online_profile_and_equipped_owned_dewdrop(self):
        self.assertIn('player:GetAttribute("Ready") ~= true', ABILITY)
        self.assertIn("not session.online", ABILITY)
        self.assertIn('player:GetAttribute("Dewdrop") ~= true', ABILITY)
        self.assertIn('player:GetAttribute("Companion") ~= "Dewdrop"', ABILITY)

    def test_uses_existing_owned_farm_and_unlocked_plots(self):
        self.assertIn("session.city and session.city.farm", ABILITY)
        self.assertIn("session.cityModel", ABILITY)
        self.assertIn("isFarmPlotUnlocked(farm, plotId)", ABILITY)
        self.assertIn('FindFirstChild("PromptAnchor")', ABILITY)

    def test_only_selects_nearest_growing_crop_within_24_studs(self):
        self.assertIn("state.readyAt > os.time()", ABILITY)
        self.assertIn("distance <= 24", ABILITY)
        self.assertIn("distance < nearestDistance", ABILITY)
        self.assertIn("not session.farmActionBusy[plotId]", ABILITY)

    def test_mutation_tiers_grant_fixed_bounded_water_boosts(self):
        for value in ("= 30,", "= 45,", "= 60,", "= 75,"):
            self.assertIn(value, ABILITY)
        self.assertIn("math.min(seconds, math.max(0, math.floor(previousReadyAt - os.time())))", ABILITY)

    def test_does_not_change_crop_identity_or_reward(self):
        self.assertNotIn("state.cropId =", ABILITY)
        self.assertNotIn("session.inventory", ABILITY)
        self.assertNotIn("definition.reward", ABILITY)

    def test_persists_growth_change_and_rolls_back_on_save_failure(self):
        self.assertIn("nearestState.readyAt = math.max(os.time(), previousReadyAt - reduction)", ABILITY)
        self.assertIn("if not save(player) then", ABILITY)
        self.assertIn("nearestState.readyAt = previousReadyAt", ABILITY)
        self.assertIn("Живительный дождь не сохранился", ABILITY)

    def test_busy_locks_and_cooldown_are_server_owned(self):
        self.assertIn("session.economyBusy = true", ABILITY)
        self.assertIn("session.farmActionBusy[nearestPlotId] = true", ABILITY)
        self.assertIn("DEWDROP_RAIN_COOLDOWN = 90", ABILITY)
        self.assertIn("dewdropRainReadyAt[player] = now + DEWDROP_RAIN_COOLDOWN", ABILITY)

    def test_hud_card_sends_only_named_action(self):
        self.assertIn('button(rainCard, "ActivateDewdropRain"', HUD)
        self.assertIn('event:FireServer("ActivateDewdropRain")', HUD)
        self.assertNotIn('FireServer("ActivateDewdropRain",', HUD)

    def test_player_cooldown_state_is_cleaned(self):
        self.assertIn("dewdropRainReadyAt[player] = nil", ABILITY)


if __name__ == "__main__":
    unittest.main()
