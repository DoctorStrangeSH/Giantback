"""Fox cache collection must commit reward, seed, cache state and cooldown atomically."""
from pathlib import Path
import unittest

WORLD = (Path(__file__).resolve().parents[1] / "World.server.luau").read_text(encoding="utf-8")
START = WORLD.index("local function collectFoxCache(player, cacheId)")
END = WORLD.index("\nlocal explorationMilestoneCoins", START)
FOX = WORLD[START:END]


class FoxCacheTransactionTests(unittest.TestCase):
    def test_collection_requires_owned_active_cache_and_equipped_fox(self):
        for marker in (
            "foxCacheIdSet[cacheId]",
            "session.foxCacheActiveId ~= cacheId",
            'player:GetAttribute("Companion") ~= "Fox"',
            '(root.Position - anchor.Position).Magnitude > 10',
        ):
            self.assertIn(marker, FOX)

    def test_collection_rejects_offline_profile_and_concurrent_economy_write(self):
        self.assertIn("if not session.online then", FOX)
        self.assertIn("if session.economyBusy then", FOX)

    def test_reward_and_search_state_are_snapshotted_before_mutation(self):
        for marker in (
            "local previousAmount =",
            "local previousSeed =",
            "local previousCacheId = session.foxCacheActiveId",
            "local previousSearchCount = session.foxSearchCount",
            "local previousReadyAt = session.foxSearchReadyAt",
        ):
            self.assertIn(marker, FOX)

    def test_failed_save_rolls_back_item_seed_cache_count_and_cooldown(self):
        rollback = FOX[FOX.index("if not save(player) then"):]
        for marker in (
            "session.inventory[itemId] = previousAmount",
            "session.foxCacheActiveId = previousCacheId",
            "session.foxSearchCount = previousSearchCount",
            "session.foxSearchReadyAt = previousReadyAt",
            'player:SetAttribute("Seed", previousSeed)',
            "syncInventory(player)",
            "syncFoxScout(player)",
            "session.economyBusy = false",
        ):
            self.assertIn(marker, rollback)

    def test_progress_and_experience_are_awarded_only_after_save(self):
        save_at = FOX.index("if not save(player) then")
        quest_at = FOX.index('addDailyQuestProgress(player, "Scout", 1)')
        xp_at = FOX.index('awardCompanionXp(player, "Fox", 30)')
        self.assertLess(save_at, quest_at)
        self.assertLess(save_at, xp_at)
        self.assertIn("session.economyBusy = false", FOX)


if __name__ == "__main__":
    unittest.main()
