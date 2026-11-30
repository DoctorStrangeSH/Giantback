"""Mutation habitat talents add a bounded, server-authoritative search bonus."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
WORLD = (ROOT / "World.server.luau").read_text(encoding="utf-8")
HUD = (ROOT / "HUD.client.luau").read_text(encoding="utf-8")


class MutationHabitatTalentTests(unittest.TestCase):
    def test_bonus_chance_scales_with_mutation_rarity(self):
        self.assertIn('["Необычный"] = 5', WORLD)
        self.assertIn('["Редкий"] = 10', WORLD)
        self.assertIn('["Эпический"] = 20', WORLD)
        self.assertIn('["Легендарный"] = 30', WORLD)

    def test_bonus_only_applies_in_the_exact_mutation_habitat(self):
        self.assertIn("definition.biome ~= biomeName then return 0", WORLD)
        self.assertIn("getMutationGiftBonusChance(mutationDefinition, biomeName)", WORLD)

    def test_lineage_and_mutation_bonus_never_stack(self):
        self.assertIn("not hasLineageBonus and mutationBonusChance > 0", WORLD)
        self.assertIn("if hasLineageBonus or hasMutationBonus then amount += 1 end", WORLD)

    def test_extra_item_is_part_of_the_existing_atomic_reward_save(self):
        self.assertIn("session.inventory[reward.itemId] = previousAmount + amount", WORLD)
        self.assertIn("if not saved then", WORLD)
        self.assertIn("session.inventory[reward.itemId] = previousAmount", WORLD)

    def test_player_feedback_explains_the_mutation_bonus(self):
        self.assertIn("Мутация помогла найти дополнительный предмет!", WORLD)
        self.assertIn("Наследственный признак добавил предмет!", WORLD)

    def test_companion_profile_shows_the_actual_mutation_bonus_and_habitat(self):
        self.assertIn('local mutationBiome = player:GetAttribute("Companion_" .. selectedPet.id .. "_MutationBiome")', HUD)
        self.assertIn('addInfo("ТАЛАНТ МУТАЦИИ", mutationTalentText, 58)', HUD)
        self.assertIn('"шанс +1 предмету: "', HUD)


if __name__ == "__main__":
    unittest.main()
