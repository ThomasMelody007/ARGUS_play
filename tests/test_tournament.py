import unittest
from argus_play.tournament import Cup
class CupTests(unittest.TestCase):
    def test_equal_weight(self):
        c=Cup(("bowling","golf"))
        c.award([50,25],5)
        c.award([250,500],5)
        self.assertEqual(c.totals,[150,150])
        self.assertEqual(c.winners,[0,1])
