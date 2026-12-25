import unittest
from argus_play.statistics import summarize
class StatisticsTests(unittest.TestCase):
    def test_summary(self):
        s=summarize([{"game":"golf","scores":[20,30]},{"game":"golf","scores":[45]},None,{"game":"tennis","scores":["bad"]}])
        self.assertEqual(s["matches"],2)
        self.assertEqual(s["best"],{"golf":45})
        self.assertEqual(s["achievements"],["First match"])
