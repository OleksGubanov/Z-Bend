import unittest
from types import SimpleNamespace as NS

from research.d08_blender53_native_witness import (
    WitnessConfig, WitnessError, snapshot_mesh, certify_point_edge_birth,
    certify_edge_rebind, canonical_digest, capture_evaluated_object,
)


class AttrValue:
    def __init__(self, **kwargs):
        self.__dict__.update(kwargs)


class Attribute:
    def __init__(self, name, domain, data_type, values, field="value"):
        self.name, self.domain, self.data_type = name, domain, data_type
        self.data = [AttrValue(**{field: value}) for value in values]


class Mesh:
    def __init__(self, point_ids=(10, 20, 30), edge_ids=(100, 101), point_birth=(0, 77, 0), edge_birth=(77, 77), third_edge=False):
        self.vertices = [NS(co=(0.0, 0.0, 0.0), normal=(0.0, 0.0, 1.0)),
                         NS(co=(1.0, 0.0, 0.0), normal=(0.0, 0.0, 1.0)),
                         NS(co=(2.0, 0.0, 0.0), normal=(0.0, 0.0, 1.0))]
        self.edges = [NS(vertices=(0, 1), use_seam=False, use_edge_sharp=False),
                      NS(vertices=(1, 2), use_seam=True, use_edge_sharp=True)]
        if third_edge:
            self.edges.append(NS(vertices=(1, 0), use_seam=False, use_edge_sharp=False))
        self.loops = [NS(vertex_index=0, edge_index=0, normal=(0,0,1)),
                      NS(vertex_index=1, edge_index=1, normal=(0,0,1)),
                      NS(vertex_index=2, edge_index=1, normal=(0,0,1))]
        self.polygons = [NS(vertices=(0,1,2), loop_start=0, loop_total=3, material_index=0, use_smooth=True, normal=(0,0,1))]
        self.attributes = [
            Attribute("point_id", "POINT", "INT", point_ids),
            Attribute("edge_id", "EDGE", "INT", edge_ids if not third_edge else (100,101,102)),
            Attribute("point_birth", "POINT", "INT", point_birth),
            Attribute("edge_birth", "EDGE", "INT", edge_birth if not third_edge else (77,77,0)),
            Attribute("custom_float", "POINT", "FLOAT", (0.25,0.5,0.75)),
        ]
        self.uv_layers = [NS(name="UVMap", data=[NS(uv=(0,0)), NS(uv=(1,0)), NS(uv=(1,1))], active=True, active_render=True)]
        self.materials = [NS(name="MatA")]


def cfg():
    return WitnessConfig("point_id", "edge_id", None, "point_birth", "edge_birth")


class NativeWitnessHostTests(unittest.TestCase):
    def test_snapshot_captures_topology_uv_materials_and_user_attributes(self):
        snap = snapshot_mesh(Mesh(), cfg())
        self.assertEqual(snap["counts"], {"points":3,"edges":2,"faces":1,"corners":3})
        self.assertEqual(snap["uv_layers"][0]["values"], [[0.0,0.0],[1.0,0.0],[1.0,1.0]])
        self.assertEqual(snap["materials"], ["MatA"])
        self.assertIn("custom_float", [a["name"] for a in snap["attributes"]])
        self.assertEqual(len(snap["snapshot_sha256"]), 64)

    def test_point_edge_birth_requires_exact_degree_two_matching_pair(self):
        snap = snapshot_mesh(Mesh(), cfg())
        report = certify_point_edge_birth(snap)
        self.assertEqual(report["accepted_count"], 1)
        self.assertEqual(report["accepted"][0]["edge_ids"], [100,101])
        bad = snapshot_mesh(Mesh(third_edge=True), cfg())
        self.assertEqual(certify_point_edge_birth(bad)["rejected_count"], 1)

    def test_same_edge_id_endpoint_rebind_is_explicit(self):
        before = snapshot_mesh(Mesh(), cfg())
        after_mesh = Mesh()
        after_mesh.edges[0] = NS(vertices=(0,2), use_seam=False, use_edge_sharp=False)
        after = snapshot_mesh(after_mesh, cfg())
        rebinds = certify_edge_rebind(before, after)
        self.assertEqual(rebinds, [{"edge_id":100,"before_endpoints":[10,20],"after_endpoints":[10,30],"before_birth":77,"after_birth":77}])

    def test_missing_or_wrong_domain_identity_fails_closed(self):
        mesh = Mesh()
        mesh.attributes = [a for a in mesh.attributes if a.name != "point_id"]
        with self.assertRaises(WitnessError):
            snapshot_mesh(mesh, cfg())
        mesh = Mesh()
        mesh.attributes[0] = Attribute("point_id", "EDGE", "INT", (10,20,30))
        with self.assertRaises(WitnessError):
            snapshot_mesh(mesh, cfg())

    def test_duplicate_stable_ids_fail_closed(self):
        with self.assertRaises(WitnessError):
            snapshot_mesh(Mesh(point_ids=(1,1,3)), cfg())

    def test_nonfinite_coordinates_fail_closed(self):
        mesh = Mesh()
        mesh.vertices[1].co = (float("nan"),0,0)
        with self.assertRaises(WitnessError):
            snapshot_mesh(mesh, cfg())

    def test_digest_is_mapping_order_independent(self):
        self.assertEqual(canonical_digest({"b":2,"a":1}), canonical_digest({"a":1,"b":2}))

    def test_to_mesh_clear_runs_after_success(self):
        mesh = Mesh()
        class Evaluated:
            matrix_world = None
            def __init__(self): self.cleared = False
            def to_mesh(self, **kwargs): return mesh
            def to_mesh_clear(self): self.cleared = True
        evaluated = Evaluated()
        obj = NS(type="MESH", modifiers=[NS(type="NODES", name="D08 Probe")], evaluated_get=lambda dg:evaluated)
        snap = capture_evaluated_object(obj, object(), cfg(), "D08 Probe")
        self.assertIn("snapshot_sha256", snap)
        self.assertTrue(evaluated.cleared)

    def test_to_mesh_clear_runs_after_snapshot_failure(self):
        mesh = Mesh()
        mesh.vertices[0].co = (float("inf"),0,0)
        class Evaluated:
            matrix_world = None
            def __init__(self): self.cleared = False
            def to_mesh(self, **kwargs): return mesh
            def to_mesh_clear(self): self.cleared = True
        evaluated = Evaluated()
        obj = NS(type="MESH", modifiers=[NS(type="NODES", name="D08 Probe")], evaluated_get=lambda dg:evaluated)
        with self.assertRaises(WitnessError):
            capture_evaluated_object(obj, object(), cfg(), "D08 Probe")
        self.assertTrue(evaluated.cleared)

    def test_nonfinal_or_wrong_modifier_rejected(self):
        obj = NS(type="MESH", modifiers=[NS(type="NODES", name="D08 Probe"), NS(type="SUBSURF", name="Subsurf")])
        with self.assertRaises(WitnessError):
            capture_evaluated_object(obj, object(), cfg(), "D08 Probe")

    def test_birth_certification_requires_stable_ids(self):
        snap = snapshot_mesh(Mesh(), WitnessConfig(point_birth_attribute="point_birth", edge_birth_attribute="edge_birth"))
        with self.assertRaises(WitnessError):
            certify_point_edge_birth(snap)

    def test_birth_certification_requires_both_birth_attributes(self):
        snap = snapshot_mesh(Mesh(), WitnessConfig("point_id", "edge_id", None, "point_birth", None))
        with self.assertRaises(WitnessError):
            certify_point_edge_birth(snap)

    def test_missing_evaluated_mesh_still_clears_temporary_mesh(self):
        class Evaluated:
            matrix_world = None
            def __init__(self): self.cleared = False
            def to_mesh(self, **kwargs): return None
            def to_mesh_clear(self): self.cleared = True
        evaluated = Evaluated()
        obj = NS(type="MESH", modifiers=[NS(type="NODES", name="D08 Probe")], evaluated_get=lambda dg:evaluated)
        with self.assertRaises(WitnessError):
            capture_evaluated_object(obj, object(), cfg(), "D08 Probe")
        self.assertTrue(evaluated.cleared)

    def test_unsupported_attribute_type_fails_closed(self):
        mesh = Mesh()
        mesh.attributes.append(Attribute("opaque", "POINT", "OPAQUE", (1,2,3)))
        with self.assertRaises(WitnessError):
            snapshot_mesh(mesh, cfg())

    def test_polygon_loop_order_mismatch_fails_closed(self):
        mesh = Mesh()
        mesh.loops[0].vertex_index = 1
        with self.assertRaises(WitnessError):
            snapshot_mesh(mesh, cfg())

    def test_topology_and_geometry_digests_are_separate(self):
        before = snapshot_mesh(Mesh(), cfg())
        moved_mesh = Mesh()
        moved_mesh.vertices[0].co = (-1.0, 0.0, 0.0)
        moved = snapshot_mesh(moved_mesh, cfg())
        self.assertEqual(before["topology_sha256"], moved["topology_sha256"])
        self.assertNotEqual(before["geometry_sha256"], moved["geometry_sha256"])

    def test_snapshot_does_not_mutate_source_mesh(self):
        mesh = Mesh()
        before = tuple(tuple(v.co) for v in mesh.vertices)
        snapshot_mesh(mesh, cfg())
        self.assertEqual(before, tuple(tuple(v.co) for v in mesh.vertices))


if __name__ == "__main__":
    unittest.main()
