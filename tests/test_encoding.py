"""Behavioral checks using abstract IDs and coordinates, without plot templates."""

import json
from pathlib import Path
import subprocess
import sys
import unittest

SCRIPTS = Path(__file__).absolute().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
from check_encoding import (
    check_aligned_positions, check_batch, check_category_colors,
    check_connections, check_disjoint_intervals, check_required_ids,
    check_visible_range,
)


class EncodingTests(unittest.TestCase):
    def test_coverage_checks_interior_and_allows_repeated_marks(self):
        check_required_ids([1, 2, 3], [1, 2, 2, 3])
        with self.assertRaisesRegex(ValueError, "1 of 3"):
            check_required_ids([1, 2, 3], [1, 3])

    def test_bounds_reversed_and_nonfinite(self):
        check_visible_range([("left", 0), ("right", 10)], [10, 0])
        for value in (-1, 11, float("nan"), float("inf")):
            with self.subTest(value=value), self.assertRaises(ValueError):
                check_visible_range([("endpoint", value)], [0, 10])

    def test_category_colors_and_local_override(self):
        check_category_colors(["a"], {"a": "#000000FF"}, {"a": "#000000"})
        check_category_colors(["a"], {"a": "#123456"}, {"a": "#000000"},
                              overrides={"a": "#123456"})
        with self.assertRaises(ValueError):
            check_category_colors(["a"], {"a": "#123456"}, {"a": "#000000"})

    def test_alignment_joins_by_id_and_allows_scoped_subset(self):
        check_aligned_positions([("a", .2), ("b", .8)],
                                [("b", .8), ("extra", .5), ("a", .2)],
                                tolerance=0, units="normalized position")

    def test_alignment_detects_wrong_order_offset_and_missing(self):
        for observed in [[("a", .8), ("b", .2)],
                         [("a", .21), ("b", .81)], [("a", .2)]]:
            with self.subTest(observed=observed), self.assertRaises(ValueError):
                check_aligned_positions([("a", .2), ("b", .8)], observed,
                                        tolerance=.001, units="normalized position")

    def test_reversed_axis_requires_real_transform(self):
        reference = [("a", .2), ("b", .8)]
        reversed_data_positions = [("a", 8), ("b", 2)]
        observed = [(key, (10 - value) / 10) for key, value in reversed_data_positions]
        check_aligned_positions(reference, observed, tolerance=1e-10, units="normalized position")
        with self.assertRaises(ValueError):
            check_aligned_positions(reference, [(key, value / 10) for key, value in reversed_data_positions],
                                    tolerance=1e-10, units="normalized position")

    def test_alignment_tolerance_and_duplicate_ids(self):
        check_aligned_positions([(1, 0)], [(1, .01)], tolerance=.02, units="pt")
        for reference, observed in [([(1, 0), (1, 0)], [(1, 0)]),
                                    ([(1, 0)], [(1, 0), (1, 0)])]:
            with self.subTest(), self.assertRaisesRegex(ValueError, "duplicate ID"):
                check_aligned_positions(reference, observed, tolerance=0, units="pt")

    def test_invalid_coordinate_options_and_inputs(self):
        for tolerance, units in [(-1, "pt"), (float("nan"), "pt"), (True, "pt"), (0, "")]:
            with self.subTest(), self.assertRaises(ValueError):
                check_aligned_positions([(1, 0)], [(1, 0)], tolerance=tolerance, units=units)
        for rows in [None, [], [(1, float("inf"))], [(1, "0")], [(1, 2, 3)], [([], 0)],
                     [{"id": 1, "position": 0}]]:
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                check_aligned_positions(rows, [(1, 0)], tolerance=0, units="pt")

    def test_connections_preserve_repetition_many_to_one_and_self(self):
        expected = [("p", "a", "c"), ("q", "a", "c"), ("r", "b", "c"), ("s", "c", "c")]
        check_connections(expected, list(reversed(expected)))
        with self.assertRaises(ValueError):
            check_connections(expected, expected[1:])

    def test_connection_direction_and_endpoint_ownership(self):
        expected = [(1, "a", "b")]
        check_connections(expected, [(1, "b", "a")], directed=False)
        for observed in [[(1, "b", "a")], [(1, "a", "c")], [],
                         [(1, "a", "b"), (2, "a", "b")]]:
            with self.subTest(observed=observed), self.assertRaises(ValueError):
                check_connections(expected, observed)

    def test_connections_reject_duplicate_ids_and_invalid_endpoints(self):
        for observed in [[(1, "a", "b"), (1, "a", "b")], [(1, [], "b")], None]:
            with self.subTest(observed=observed), self.assertRaises(ValueError):
                check_connections([(1, "a", "b")], observed)
        with self.assertRaises(ValueError):
            check_connections([], [])
        with self.assertRaises(ValueError):
            check_connections([(1, "a", "b")], [(1, "a", "b")], directed="false")

    def test_identity_alone_does_not_certify_geometric_attachment(self):
        check_connections([(1, "a", "b")], [(1, "a", "b")])
        with self.assertRaises(ValueError):
            check_aligned_positions([("start", 0), ("end", 10)],
                                    [("start", 3), ("end", 10)], tolerance=0, units="pt")

    def test_intervals_touching_separate_regions_and_zero_extent(self):
        check_disjoint_intervals([
            ("x", "b", 1, 2), ("x", "a", 0, 1), ("x", "zero", .5, .5),
            ("y", "a", 0, 2),
        ], tolerance=0, units="position")

    def test_interval_tolerance(self):
        intervals = [(0, "a", 0, 1), (0, "b", .99, 2)]
        check_disjoint_intervals(intervals, tolerance=.02, units="position")
        with self.assertRaises(ValueError):
            check_disjoint_intervals(intervals, tolerance=.001, units="position")

    def test_nested_intervals_do_not_escape_adjacent_comparison(self):
        with self.assertRaisesRegex(ValueError, "2 problem"):
            check_disjoint_intervals([(0, "outer", 0, 10), (0, "small", 1, 2),
                                      (0, "later", 3, 4)], tolerance=0, units="position")

    def test_intervals_reject_invalid_extents(self):
        for intervals in [None, [], [(0, "a", 2, 1)], [(0, "a", 0, float("nan"))],
                          [([], "a", 0, 1)], [(0, "a", 0)]]:
            with self.subTest(intervals=intervals), self.assertRaises(ValueError):
                check_disjoint_intervals(intervals, tolerance=0, units="position")

    def test_diagnostics_count_failures_but_bound_examples(self):
        with self.assertRaises(ValueError) as result:
            check_aligned_positions([(i, i) for i in range(100)], [], tolerance=0, units="pt")
        message = str(result.exception)
        self.assertIn("100 problem", message)
        self.assertEqual(message.count("missing"), 5)

    def test_batch_allows_intentional_overlay_without_interval_check(self):
        check_batch([
            {"check": "coverage", "args": {"required": ["a", "b"], "observed": ["a", "b"]}},
            {"check": "alignment", "args": {
                "reference": [["a", 0], ["b", 0]], "observed": [["b", 0], ["a", 0]],
                "tolerance": 0, "units": "pt"}},
        ])

    def test_batch_reports_multiple_failed_jobs(self):
        with self.assertRaisesRegex(ValueError, "2 problem"):
            check_batch([
                {"check": "coverage", "args": {"required": [1], "observed": []}},
                {"check": "range", "args": {"positions": [[1, -1]], "limits": [0, 1]}},
            ])
        for jobs in [[], {}, [None], [{"check": "unknown", "args": {}}]]:
            with self.subTest(jobs=jobs), self.assertRaises(ValueError):
                check_batch(jobs)

    def run_cli(self, check, payload):
        return subprocess.run([sys.executable, "-B", "-X", "utf8", str(SCRIPTS / "check_encoding.py"), check],
                              input=json.dumps(payload), capture_output=True, text=True, encoding="utf-8")

    def test_cli_compatibility_and_batch(self):
        jobs = [
            {"check": "coverage", "args": {"required": [1], "observed": [1, 1]}},
            {"check": "range", "args": {"positions": [[1, 0]], "limits": [1, 0]}},
            {"check": "colors", "args": {"labels": ["a"], "applied": {"a": "#000000"},
                                          "registered": {"a": "#000000"}}},
            {"check": "alignment", "args": {"reference": [[1, 0]], "observed": [[1, 0]],
                                             "tolerance": 0, "units": "pt"}},
            {"check": "connections", "args": {"expected": [[1, "甲", "乙"]],
                                               "observed": [[1, "甲", "乙"]]}},
            {"check": "intervals", "args": {"intervals": [["区域", "a", 0, 1]],
                                             "tolerance": 0, "units": "pt"}},
        ]
        for job in jobs:
            result = self.run_cli(job["check"], job["args"])
            self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.run_cli("batch", jobs).returncode, 0)
        result = self.run_cli("batch", [{"check": "range", "name": "端点", "args": {
            "positions": [["甲", -1]], "limits": [0, 1]}}])
        self.assertEqual(result.returncode, 1)
        self.assertIn("端点", result.stderr)


if __name__ == "__main__":
    unittest.main()
