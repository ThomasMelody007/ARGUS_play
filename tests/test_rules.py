import unittest
from argus_play.rules import Match, bowl_score, golf_score, tennis_score

class RulesTests(unittest.TestCase):
    def test_two_player_turns_and_winner(self):
        match = Match(players=2, max_rounds=2)
        for score in (8, 4, 6, 2):
            match.award(score)
        self.assertEqual(match.scores, [14, 6])
        self.assertEqual(match.winner, 0)
        match.award(99)
        self.assertEqual(match.scores, [14, 6])

    def test_tie(self):
        match = Match(players=2, max_rounds=1)
        match.award(5)
        match.award(5)
        self.assertEqual(match.winner, -1)

    def test_scores_are_bounded(self):
        self.assertEqual(bowl_score(.5, 1), 10)
        self.assertEqual(bowl_score(0, 0), 0)
        self.assertEqual(golf_score(.5, 1), 100)
        self.assertEqual(tennis_score(.5, 1), 10)

if __name__ == '__main__':
    unittest.main()
