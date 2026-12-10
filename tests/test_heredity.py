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
