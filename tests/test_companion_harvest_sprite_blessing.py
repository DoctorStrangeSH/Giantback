"""Harvest Sprite Blessing must safely accelerate the existing saved farm."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
WORLD = (ROOT / "World.server.luau").read_text(encoding="utf-8")
HUD = (ROOT / "HUD.client.luau").read_text(encoding="utf-8")
START = WORLD.index("local harvestSpriteReadyAt = {}")
END = WORLD.index("event.OnServerEvent:Connect(function(player, action, payload)", START)
ABILITY = WORLD[START:END]


class HarvestSpriteBlessingTests(unittest.TestCase):
    def test_requires_owned_equipped_sprite_and_ready_online_profile(self):
        for marker in (
            'player:GetAttribute("Ready") ~= true',
            'player:GetAttribute("HarvestSprite") ~= true',
            'player:GetAttribute("Companion") ~= "HarvestSprite"',
            "if not session.online then",
        ):
            self.assertIn(marker, ABILITY)

    def test_requires_player_to_be_near_their_own_farm(self):
        self.assertIn("local cityModel = session.cityModel", ABILITY)
        self.assertIn('cityModel:FindFirstChild(plotId)', ABILITY)
        self.assertIn("Magnitude <= 24", ABILITY)

    def test_mutation_rarity_controls_a_bounded_growth_reduction(self):
        for marker in (
            '["Необычный"] = 0.08',
            '["Редкий"] = 0.10',
            '["Эпический"] = 0.12',
            '["Легендарный"] = 0.14',
        ):
            self.assertIn(marker, ABILITY)
        self.assertIn("HARVEST_SPRITE_MAX_REDUCTION = 90", ABILITY)
        self.assertIn("math.min(HARVEST_SPRITE_MAX_REDUCTION", ABILITY)

    def test_only_existing_unripe_unlocked_crops_are_changed(self):
        self.assertIn("isFarmPlotUnlocked(farm, plotId)", ABILITY)
        self.assertIn("cropDefinitions[state.cropId]", ABILITY)
        self.assertIn("if remaining > 0 then", ABILITY)
        self.assertIn("state.readyAt = math.max(os.time(), state.readyAt - reduction)", ABILITY)

    def test_requires_at_least_one_growing_crop_and_uses_cooldown(self):
        self.assertIn("if next(snapshots) == nil then", ABILITY)
        self.assertIn("HARVEST_SPRITE_COOLDOWN = 180", ABILITY)
        self.assertIn("harvestSpriteReadyAt[player] = now + HARVEST_SPRITE_COOLDOWN", ABILITY)

    def test_save_is_serialized_and_failed_save_rolls_back_timestamps(self):
        self.assertIn("session.economyBusy = true", ABILITY)
        self.assertIn("session.farmActionBusy[plotId] = true", ABILITY)
        self.assertIn("if not save(player) then", ABILITY)
        self.assertIn("state.readyAt = previousReadyAt", ABILITY)
        self.assertIn("session.economyBusy = false", ABILITY)

    def test_existing_farm_inventory_and_harvest_reward_logic_is_untouched(self):
        self.assertIn("local function interactFarmPlot(player, ownerUserId, plotId)", WORLD)
        self.assertIn("session.inventory[definition.harvestItemId] = (session.inventory[definition.harvestItemId] or 0) + definition.reward", WORLD)
        self.assertIn("addDailyQuestProgress(player, \"Harvest\", definition.reward, false)", WORLD)

    def test_server_dispatch_and_pet_profile_button_exist(self):
        self.assertIn('if action == "ActivateHarvestBlessing" then', WORLD)
        self.assertIn("activateHarvestSprite(player)", WORLD)
        self.assertIn('button(harvestCard, "ActivateHarvestBlessing"', HUD)
        self.assertIn('event:FireServer("ActivateHarvestBlessing")', HUD)

    def test_no_client_supplied_crop_ids_or_time_values_are_trusted(self):
        self.assertIn("local function activateHarvestSprite(player)", ABILITY)
        self.assertNotIn("payload", ABILITY)
        self.assertIn("state.readyAt", ABILITY)


if __name__ == "__main__":
    unittest.main()
