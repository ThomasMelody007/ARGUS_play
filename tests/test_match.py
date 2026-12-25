import unittest
from argus_play.rules import Match

class MatchTests(unittest.TestCase):
    def test_five_round_single_player(self):
        m = Match(players=1)
        for n in (1, 2, 3, 4, 5):
            m.award(n)
        self.assertEqual(m.scores, [15])
        self.assertTrue(m.finished)
        self.assertEqual(m.winner, 0)

    def test_two_player_each_gets_five_turns(self):
        m = Match(players=2)
        for _ in range(10):
            m.award(1)
        self.assertEqual(m.scores, [5, 5])
        self.assertTrue(m.finished)
        self.assertEqual(m.winner, -1)

    def test_negative_points_cannot_reduce_score(self):
        m = Match(players=1, max_rounds=1)
        m.award(-20)
        self.assertEqual(m.scores, [0])

    def test_invalid_player_count(self):
        with self.assertRaises(ValueError): Match(players=3)
