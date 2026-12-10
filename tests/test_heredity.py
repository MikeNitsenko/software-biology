import json
import sys
import unittest
from pathlib import Path

FIXTURE = Path(__file__).resolve().parents[1] / 'experiments' / '001-heredity'
sys.path.insert(0, str(FIXTURE))
from run import evaluate
from variants import Original, Rewritten, Regressed

class HeredityFixtureTest(unittest.TestCase):
    def test_original(self): self.assertTrue(evaluate(Original)['expected_trace'])
    def test_rewrite(self): self.assertTrue(evaluate(Rewritten)['expected_trace'])
    def test_regression_detected(self): self.assertFalse(evaluate(Regressed)['expected_trace'])
    def test_nonnegative(self):
        for variant in (Original, Rewritten, Regressed):
            self.assertTrue(evaluate(variant)['nonnegative'])
    def test_genome_example(self):
        genome = json.loads((FIXTURE / 'genome.json').read_text())
        self.assertEqual(genome['schema_version'], '0.1')
        self.assertFalse(genome['permissions']['network'])
        self.assertIn('no_duplicate_order_credit', genome['invariants'])

    def test_passing_a_public_trace_can_hide_a_contract_violation(self):
        # R02.1 C7. The public fixture exercises only lowercase IDs.
        class CaseFolded(Original):
            def complete_order(self, order_id):
                super().complete_order(order_id.lower())

        self.assertTrue(evaluate(CaseFolded)['expected_trace'])
        original = Original()
        candidate = CaseFolded()
        for order_id in ('A', 'a'):
            original.complete_order(order_id)
            candidate.complete_order(order_id)

        self.assertEqual(original.get_score(), 2)
        self.assertEqual(candidate.get_score(), 1)

    def test_equal_scores_can_hide_a_lost_historical_order(self):
        # R02.1 C5. Both snapshots are structurally valid and have two records.
        before = Original()
        after = Rewritten()
        for order_id in ('A', 'b'):
            before.complete_order(order_id)
        for order_id in ('A', 'c'):
            after.complete_order(order_id)

        self.assertEqual(before.get_score(), after.get_score())
        before.complete_order('b')
        after.complete_order('b')
        self.assertEqual(before.get_score(), 2)
        self.assertEqual(after.get_score(), 3)
