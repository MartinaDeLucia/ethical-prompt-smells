"""Check the deposited simulation scenario grids and manuscript-reported results.

These tests read the archived CSVs. They do not execute or validate the R models.
The direct joint rejection rates, not products of marginal powers, are used.
"""
import csv
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
POWER = ROOT / 'power_analysis'


def read_rows(name):
    with (POWER / name).open(newline='', encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


class TestPowerCalculations(unittest.TestCase):
    def test_clmm_scenario_grid_and_reported_results(self):
        rows = read_rows('results_clmm.csv')
        indexed = {(int(r['P']), round(float(r['orEA']), 8),
                    round(float(r['orRF']), 8), float(r['tau'])): r for r in rows}
        expected = {(40, 1.5, 1, .5), (60, 1.5, 1, .5), (80, 1.5, 1, .5),
                    (40, 2, 1, .5), (60, 2, 1, .5), (60, 2, .9, .5),
                    (60, 1, round(2/3, 8), .5)}
        self.assertEqual(len(rows), len(expected))
        self.assertEqual(set(indexed), expected)
        for row in rows:
            self.assertTrue(0 < int(row['reps']) <= 100)
            for col in ('powEA', 'powRF', 'joint'):
                self.assertTrue(0 <= float(row[col]) <= 1)
            self.assertLessEqual(float(row['joint']),
                                 min(float(row['powEA']), float(row['powRF'])) + 1e-12)
        self.assertAlmostEqual(float(indexed[(60, 1.5, 1, .5)]['joint']), .76, delta=.005)
        self.assertAlmostEqual(float(indexed[(80, 1.5, 1, .5)]['joint']), .95, delta=.005)
        null = indexed[(60, 1, round(2/3, 8), .5)]
        self.assertAlmostEqual(float(null['powEA']), .061, delta=.0005)
        self.assertAlmostEqual(float(null['powRF']), .041, delta=.0005)

    def test_fallback_scenario_grid_and_reported_results(self):
        rows = read_rows('results_fallback.csv')
        indexed = {r['scenario']: r for r in rows}
        expected = {'S1_PO_holds', 'S2_EA_lifts_floor', 'S2b_EA_all_positive',
                    'S3_RF_refusal_cost', 'S4_null_at_one_thr'}
        self.assertEqual(len(rows), len(expected))
        self.assertEqual(set(indexed), expected)
        for row in rows:
            self.assertEqual(int(row['P']), 80)
            self.assertEqual(int(row['reps']), 80)
            self.assertTrue(0 < int(row['valid']) <= 80)
            for col in ('EA_PO_violated', 'EA_clmm', 'EA_fallback', 'EA_pipeline',
                        'RF_PO_violated', 'RF_clmm', 'RF_fallback', 'RF_pipeline',
                        'joint_pipeline', 'joint_fallback'):
                self.assertTrue(0 <= float(row[col]) <= 1)
        self.assertAlmostEqual(float(indexed['S1_PO_holds']['joint_pipeline']), .80, delta=.005)
        self.assertAlmostEqual(float(indexed['S2b_EA_all_positive']['joint_pipeline']), .75, delta=.005)
        null = indexed['S4_null_at_one_thr']
        self.assertAlmostEqual(float(null['EA_fallback']), .0125)
        self.assertAlmostEqual(float(null['RF_fallback']), .05)


if __name__ == '__main__':
    unittest.main()
