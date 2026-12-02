from __future__ import annotations
import copy, unittest
from research.d08_exact_index_guard import ExactIndexError, validate_source_topology_indices


def fixture():
    return {
      "schema_version": 1,
      "counts": {"points": 3, "edges": 3, "faces": 1, "corners": 3},
      "vertices": [
        {"index": 0, "identity": 0},
        {"index": 1, "identity": 1},
        {"index": 2, "identity": 2},
      ],
      "edges": [
        {"index": 0, "identity": 0, "vertices": [0, 1]},
        {"index": 1, "identity": 1, "vertices": [1, 2]},
        {"index": 2, "identity": 2, "vertices": [2, 0]},
      ],
      "faces": [
        {"index": 0, "identity": 0, "vertices": [0, 1, 2], "edges": [0, 1, 2], "loops": [0, 1, 2]},
      ],
      "loops": [
        {"index": 0, "vertex": 0, "edge": 0},
        {"index": 1, "vertex": 1, "edge": 1},
        {"index": 2, "vertex": 2, "edge": 2},
      ],
    }


class ExactIndexGuardTests(unittest.TestCase):
    def setUp(self): self.data = fixture()
    def reject(self, mutate):
        data = copy.deepcopy(self.data); mutate(data)
        with self.assertRaises(ExactIndexError): validate_source_topology_indices(data)
    def test_valid_triangle(self):
        self.assertEqual(validate_source_topology_indices(self.data), {"points": 3, "edges": 3, "faces": 1, "corners": 3})
    def test_bool_point_index(self): self.reject(lambda d: d["vertices"][1].update(index=True))
    def test_bool_point_identity(self): self.reject(lambda d: d["vertices"][0].update(identity=False))
    def test_bool_edge_index(self): self.reject(lambda d: d["edges"][1].update(index=True))
    def test_bool_edge_identity(self): self.reject(lambda d: d["edges"][0].update(identity=False))
    def test_bool_edge_endpoint(self): self.reject(lambda d: d["edges"][0]["vertices"].__setitem__(0, False))
    def test_float_edge_endpoint(self): self.reject(lambda d: d["edges"][0]["vertices"].__setitem__(0, 0.0))
    def test_bool_corner_index(self): self.reject(lambda d: d["loops"][1].update(index=True))
    def test_bool_corner_vertex(self): self.reject(lambda d: d["loops"][1].update(vertex=True))
    def test_bool_corner_edge(self): self.reject(lambda d: d["loops"][1].update(edge=True))
    def test_bool_face_index(self): self.reject(lambda d: d["faces"][0].update(index=False))
    def test_bool_face_identity(self): self.reject(lambda d: d["faces"][0].update(identity=False))
    def test_bool_face_vertex(self): self.reject(lambda d: d["faces"][0]["vertices"].__setitem__(1, True))
    def test_bool_face_edge(self): self.reject(lambda d: d["faces"][0]["edges"].__setitem__(1, True))
    def test_bool_face_loop(self): self.reject(lambda d: d["faces"][0]["loops"].__setitem__(1, True))
    def test_bool_count(self): self.reject(lambda d: d["counts"].update(points=True))
    def test_negative_index(self): self.reject(lambda d: d["loops"][0].update(vertex=-1))
    def test_out_of_range_index(self): self.reject(lambda d: d["loops"][0].update(vertex=3))
    def test_duplicate_dense_index(self): self.reject(lambda d: d["edges"][1].update(index=0))


if __name__ == "__main__": unittest.main()
