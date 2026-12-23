"""Checks the rules without any AI. Run: python -m unittest"""

import unittest
from unittest.mock import patch

import game as g


class TestRules(unittest.TestCase):
    def setUp(self):
        self.game = g.new_game()
        self.game["hideout"] = "dungeon"

    def test_edge_of_map(self):
        g.move(self.game, "up")
        self.assertEqual(g.place(self.game), "dungeon")
        self.assertEqual(g.move(self.game, "up"), "You can't go that way.")

    def test_walk_to_a_far_place(self):
        g.move(self.game, "bridge")
        self.assertEqual(g.place(self.game), "bridge")

    def test_gold_limits_shopping(self):
        g.buy(self.game, "sword")
        self.assertEqual((self.game["bag"], self.game["gold"]), (["sword"], 2))
        g.buy(self.game, "shield")
        self.assertEqual(self.game["bag"], ["sword"])

    def test_cannot_take_what_is_not_here(self):
        g.take(self.game, "dagger")
        self.assertEqual(self.game["bag"], [])

    def test_potion_heals_and_is_used_up(self):
        self.game.update(bag=["potion"], health=15)
        g.use(self.game, "potion")
        self.assertEqual((self.game["health"], self.game["bag"]), (20, []))

    def test_losing_a_fight(self):
        self.game["health"] = 1
        g.move(self.game, "up")
        with patch("random.randint", return_value=3):
            g.attack(self.game, "guardian")
        self.assertEqual((g.place(self.game), self.game["health"], self.game["gold"]), ("town", 20, 5))

    def test_winning_the_game(self):
        g.move(self.game, "up")
        with patch("random.randint", return_value=6):
            for _ in range(3):
                g.attack(self.game, "guardian")
        self.assertTrue(self.game["found"])
        self.assertIn("YOU WIN", g.move(self.game, "down"))


if __name__ == "__main__":
    unittest.main()
