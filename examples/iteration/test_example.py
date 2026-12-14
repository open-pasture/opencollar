import unittest

from example import compare, evaluate


class IterationTest(unittest.TestCase):
    def test_regression_blocks_aggregate_gain(self):
        control = evaluate(6)
        candidate = evaluate(3)
        self.assertEqual((sum(control.values()), sum(candidate.values())), (3, 4))
        self.assertEqual(compare(control, candidate), (["brief_jostle"], "REJECT"))

    def test_improvement_without_regression(self):
        self.assertEqual(compare(evaluate(6), evaluate(4)), ([], "ACCEPT"))

    def test_unchanged_results(self):
        self.assertEqual(compare(evaluate(6), evaluate(6)), ([], "REJECT"))
