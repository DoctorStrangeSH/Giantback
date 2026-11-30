"""Mutation-specific keepsakes must be earned in the matching biome and persist safely."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
WORLD = (ROOT / "World.server.luau").read_text(encoding="utf-8")
HUD = (ROOT / "HUD.client.luau").read_text(encoding="utf-8")


class CompanionMutationKeepsakeTests(unittest.TestCase):
    def test_keepsake_is_bound_to_the_companions_current_allowlisted_mutation(self):
        self.assertIn("local function normalizeCompanionMutationKeepsakes(raw, mutations)", WORLD)
        self.assertIn("mutationId == mutations[companionId]", WORLD)
        self.assertIn("companionMutationLookup[companionId][mutationId]", WORLD)

    def test_keepsake_requires_a_successful_search_in_the_mutations_native_biome(self):
        self.assertIn('local mutationId = session.companionMutations[companionId]', WORLD)
        self.assertIn("mutationDefinition.biome == biomeName", WORLD)
        self.assertIn("previousKeepsake ~= mutationId", WORLD)
        self.assertIn("if discoveredKeepsake then", WORLD)
        self.assertIn('player:SetAttribute("Companion_" .. companionId .. "_KeepsakeFound", true)', WORLD)

    def test_keepsake_and_reward_roll_back_together_when_profile_save_fails(self):
        self.assertIn("local previousKeepsake = session.companionMutationKeepsakes[companionId]", WORLD)
        self.assertIn("session.companionMutationKeepsakes[companionId] = previousKeepsake", WORLD)
        self.assertIn("if not saved then", WORLD)
        self.assertIn("session.inventory[reward.itemId] = previousAmount", WORLD)

    def test_keepsake_is_persisted_inside_existing_companion_record(self):
        self.assertIn("savedCompanion.keepsake = session.companionMutationKeepsakes[companionId]", WORLD)
        self.assertIn("savedKeepsakes[id] = saved.keepsake", WORLD)
        self.assertIn("normalizeCompanionMutationKeepsakes(", WORLD)
        self.assertIn("companionMutationKeepsakes = {}", WORLD)

    def test_server_replicates_saved_state_and_album_displays_it(self):
        self.assertIn('"Companion_" .. id .. "_KeepsakeFound"', WORLD)
        self.assertIn('"Companion_" .. id .. "_KeepsakeMutation"', WORLD)
        self.assertIn("discoveredKeepsakes", HUD)
        self.assertIn("РЕЛИКВИЯ НАЙДЕНА", HUD)
        self.assertIn("РЕЛИКВИЯ НЕ НАЙДЕНА", HUD)
        self.assertIn("MutationKeepsakeStatus", HUD)

    def test_keepsake_is_not_a_second_inventory_reward_or_a_client_selected_item(self):
        self.assertIn("session.companionMutationKeepsakes[companionId] = mutationId", WORLD)
        self.assertNotIn('event:FireServer("ClaimMutationKeepsake"', HUD)
        self.assertNotIn('action == "ClaimMutationKeepsake"', WORLD)


if __name__ == "__main__":
    unittest.main()
