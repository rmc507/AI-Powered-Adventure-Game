"""Checks the rules without any AI. Run: python3 -m unittest"""

import tempfile
import unittest
from unittest.mock import patch

import dave
import rules
from world import DEALS, FOES, ITEMS, MOTIVES, PEOPLE, PLACES, QUEST


class TestRules(unittest.TestCase):
    def setUp(self):
        self.game = rules.new_game("Robert")

    def walk(self, *ways):
        for way in ways:
            result = rules.go(self.game, way)
        return result

    def test_world_has_no_typos(self):
        for deal in DEALS.values():
            self.assertIn(deal["who"], [*PEOPLE, *FOES])
            for field in ("gift", "needs", "gives"):
                self.assertIn(deal.get(field), [None, *ITEMS])
        for step in QUEST:
            self.assertIn(step["done"], [*DEALS, *FOES, "home", "truth"])
        self.assertTrue(set(MOTIVES) <= set(PEOPLE))
        for place in PLACES.values():
            self.assertTrue(set(place["items"]) <= set(ITEMS))

    def test_dungeon_is_locked(self):
        self.assertIn("locked", self.walk("up"))
        self.assertEqual(rules.place(self.game), "town")

    def test_enemy_guards_items(self):
        self.walk("down", "left")
        rules.take(self.game, "silver flute")
        self.assertEqual(self.game["bag"], [])

    def test_defending_softens_the_big_hit(self):
        self.walk("right", "up")
        self.game["round"] = 2
        rules.defend(self.game)
        self.assertEqual(self.game["health"], 20 - 10 // 3)
        with patch("random.randint", return_value=5):
            self.assertIn("for 10", rules.attack(self.game))

    def test_losing(self):
        self.walk("left")
        self.game["health"] = 1
        with patch("random.randint", return_value=1):
            rules.attack(self.game)
        self.assertEqual((rules.place(self.game), self.game["health"], self.game["gold"]), ("town", 20, 5))

    def test_rude_players_get_no_deals(self):
        self.assertEqual(rules.open_deals(self.game, "Kaelin"), ["confession"])
        rules.change_trust(self.game, "Kaelin", -1)
        self.assertEqual(rules.open_deals(self.game, "Kaelin"), [])

    def test_the_whole_quest_can_be_won(self):
        game = self.game
        rules.buy(game, "sword")
        rules.make_deal(game, "confession")
        with patch("random.randint", return_value=6):
            self.walk("down", "left")
            rules.attack(game)
            rules.take(game, "silver flute")
            self.walk("up", "up")
            rules.attack(game)
            rules.take(game, "boar meat")
        self.walk("down", "right", "right")
        rules.give(game, "silver flute", "Mirelle")
        self.walk("up")
        rules.give(game, "boar meat", "wolf")
        rules.take(game, "worn crown")
        self.assertNotIn("Eryndor", rules.people_here(game))
        self.walk("left")
        self.assertEqual(rules.open_deals(game, "guardian"), ["duty"])
        rules.make_deal(game, "duty")
        self.assertIn("Eryndor", rules.people_here(game))
        rules.make_deal(game, "forgiveness")
        self.assertIn("Eryndor is home!", self.walk("down"))
        self.assertIn("was right", rules.accuse(game, game["culprit"]))
        self.assertIsNone(rules.next_step(game))

    def test_only_the_culprit_is_contradicted(self):
        for _ in range(200):
            culprit, alibis = rules.new_mystery()
            liars = [name for name, story in alibis.items() if alibis[story["with"]]["with"] != name]
            self.assertEqual(liars, [culprit])

    def test_only_one_accusation(self):
        self.game["done"] += ["forgiveness", "home"]
        innocent = next(name for name in MOTIVES if name != self.game["culprit"])
        self.assertIn("innocent", rules.accuse(self.game, innocent))
        self.assertIn("nobody to accuse", rules.accuse(self.game, self.game["culprit"]))


class TestDave(unittest.TestCase):
    def test_dave_remembers_five_lives(self):
        with tempfile.TemporaryDirectory() as folder, patch("dave.FILE", folder + "/dave.json"):
            self.assertEqual(dave.secret("Robert"), "")
            for number in range(7):
                game = rules.new_game("Robert")
                game["deeds"].append(f"Deed {number}.")
                dave.remember_life(game)
            self.assertEqual(len(dave.lives()), 5)
            self.assertIn("Deed 6.", dave.secret("Robert"))
            dave.forget()
            self.assertEqual(dave.lives(), [])


if __name__ == "__main__":
    unittest.main()
