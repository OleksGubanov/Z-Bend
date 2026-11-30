from __future__ import annotations

import json
import math
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from research.d08_float32_birth_audit import (  # noqa: E402
    EPS, edge_birth_exact64, edge_birth_f32, f32, point_same_exact64,
    point_same_f32, project_exact64, project_reconstructed_f32,
    project_relative_f32,
)


def next_f32_up(value: float) -> float:
    import struct
    bits = struct.unpack("<I", struct.pack("<f", f32(value)))[0]
    return struct.unpack("<f", struct.pack("<I", bits + 1))[0]


class ManifestTests(unittest.TestCase):
    def test_00_manifest_pins_exact_frozen_release(self):
        manifest = json.loads((ROOT / "research" / "d08_float32_birth_audit_manifest.json").read_text())
        self.assertEqual(manifest["baseline"]["commit"], "367aacffa24b4267b82b87262c35d538a687687f")
        self.assertEqual(manifest["baseline"]["source_blob"], "1b972f313b8d2697274e28d194aad6d59c8f344c")
        self.assertEqual(manifest["baseline"]["source_sha256"], "6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5")
        self.assertEqual(manifest["scope"]["eps"], 1e-6)
        self.assertFalse(manifest["scope"]["product_source_modified"])
        self.assertFalse(manifest["scope"]["sample_nearest_selection_modelled"])


class PointWitnessTests(unittest.TestCase):
    def test_01_exact_point_inherits_within_eps(self):
        self.assertTrue(point_same_f32((0.0, 0.0, 0.0), (0.0, 0.0, 0.0)))

    def test_02_binary32_eps_boundary_is_inclusive(self):
        self.assertTrue(point_same_f32((f32(EPS), 0.0, 0.0), (0.0, 0.0, 0.0)))

    def test_03_next_binary32_value_above_eps_is_outside(self):
        self.assertFalse(point_same_f32((next_f32_up(EPS), 0.0, 0.0), (0.0, 0.0, 0.0)))

    def test_04_point_double_oracle_is_explicitly_separate(self):
        a = (0.0, 0.0, 0.0)
        b = (f32(EPS), 0.0, 0.0)
        self.assertEqual(point_same_f32(b, a), point_same_exact64(b, a))


class EdgeWitnessTests(unittest.TestCase):
    def test_05_split_piece_inherits_selected_predecessor_birth(self):
        prior = ((0.0, 0.0, 0.0), (0.0, 1.0, 0.0), 5)
        self.assertEqual(edge_birth_f32(
            (0.0, 0.25, 0.0), (0.0, 0.75, 0.0), prior, 1.0
        ), 5)

    def test_06_new_edge_requires_both_endpoints_on_current_plane(self):
        prior = ((-1.0, 0.0, 0.0), (-1.0, 1.0, 0.0), 0)
        self.assertEqual(edge_birth_f32(
            (0.0, 0.0, 0.0), (0.0, 1.0, 0.0), prior, 0.0
        ), 9)
        self.assertEqual(edge_birth_f32(
            (0.0, 0.0, 0.0), (2.0 * EPS, 1.0, 0.0), prior, 0.0
        ), -1)

    def test_07_midpoint_on_predecessor_blocks_new_birth(self):
        prior = ((0.0, -1.0, 0.0), (0.0, 1.0, 0.0), 0)
        self.assertEqual(edge_birth_f32(
            (0.0, -0.5, 0.0), (0.0, 0.5, 0.0), prior, 0.0
        ), 0)

    def test_08_unknown_predecessor_birth_is_not_promoted(self):
        prior = ((0.0, 0.0, 0.0), (0.0, 1.0, 0.0), -1)
        self.assertEqual(edge_birth_f32(
            (0.0, 0.25, 0.0), (0.0, 0.75, 0.0), prior, 1.0
        ), -1)

    def test_09_reconstructed_q_can_lose_exact_endpoint_witness(self):
        a = (0.0, -143.87547302246094, 0.0)
        b = (0.0, 47.69315719604492, 0.0)
        reconstructed = project_reconstructed_f32(b, a, b)
        relative = project_relative_f32(b, a, b)
        exact = project_exact64(b, a, b)
        self.assertGreater(reconstructed[0], EPS)
        self.assertEqual(relative[0], 0.0)
        self.assertEqual(exact[0], 0.0)

    def test_10_relative_residual_repairs_that_specific_endpoint_case(self):
        a = (0.0, -143.87547302246094, 0.0)
        b = (0.0, 47.69315719604492, 0.0)
        prior = (a, b, 5)
        self.assertEqual(edge_birth_f32(a, b, prior, 1.0), -1)
        self.assertEqual(edge_birth_f32(a, b, prior, 1.0, relative_residual=True), 5)
        self.assertEqual(edge_birth_exact64(a, b, prior, 1.0), 5)

    def test_11_relative_residual_is_not_safe_at_extreme_coordinates(self):
        prior = (
            (-953723.875, 760070.0, -18135748.0),
            (13168066.0, 15540235.0, -11118334.0),
            5,
        )
        oa = (4046366.5, 5993271.0, -15651098.0)
        ob = (7915941.0, 10043250.0, -13728225.0)
        self.assertEqual(edge_birth_f32(oa, ob, prior, 0.0, relative_residual=True), 5)
        self.assertEqual(edge_birth_exact64(oa, ob, prior, 0.0), -1)

    def test_12_degenerate_predecessor_has_no_projection_witness(self):
        point = (0.0, 0.0, 0.0)
        self.assertIsNone(project_reconstructed_f32(point, point, point))
        self.assertIsNone(project_relative_f32(point, point, point))

    def test_13_eps_is_not_changed_by_the_candidate(self):
        self.assertEqual(f32(EPS), f32(0.000001))
        self.assertTrue(project_relative_f32(
            (0.0, 0.0, EPS), (0.0, -1.0, 0.0), (0.0, 1.0, 0.0)
        )[0] <= f32(EPS))


if __name__ == "__main__":
    unittest.main()
