"""Host-only contract tests. Importing z_bend never imports bpy."""
import math
import unittest
from types import SimpleNamespace
import z_bend as z


class GeneratorContract(unittest.TestCase):
    def test_manifest_ids_order_and_count(self):
        self.assertEqual(len(z.PARAMS),42)
        self.assertEqual(len(z.BY_KEY),42)
        self.assertEqual(z.PARAMS[0].key,"selective")
        self.assertEqual(z.PARAMS[-1].key,"realize")
        self.assertEqual(tuple(dict.fromkeys(p.panel for p in z.PARAMS if p.panel)),tuple(k for k,_ in z.PANELS))
        self.assertEqual([p.key for p in z.PARAMS if p.label=="Distance"],["freeze","margins"])

    def test_exact_angle_and_defaults(self):
        self.assertEqual(z.BY_KEY["axis"].entries,("X","Y","Z"))
        self.assertEqual(z.BY_KEY["axis"].default,"Z")
        self.assertEqual(z.BY_KEY["show_bounds"].panel,"Bounds")
        self.assertFalse(z.BY_KEY["show_bounds"].default)
        self.assertEqual(z.BY_KEY["preview"].entries,("Result","Bent Guide","Flat Guide","Prepared Mesh","Sliced Mesh"))
        self.assertEqual(z.BY_KEY["angle"].limits,(-math.pi,math.pi))
        self.assertEqual(z.BY_KEY["angle"].default,math.pi/2)
        self.assertEqual(z.BY_KEY["length"].default,(1.5,0.))
        self.assertEqual(z.BY_KEY["setback"].default,(.5,0.))
        self.assertEqual(z.BY_KEY["segments"].limits,(1,None))
        self.assertEqual(z.BY_KEY["width"].limits,(-100.,None))
        self.assertEqual(z.BY_KEY["tri_method"].default,"Symmetric")

    def test_separate_pair_semantics(self):
        self.assertEqual(z.INHERITED,{"length","setback","radius","straight_length","support_gap"})
        self.assertEqual(z.INDEPENDENT,{"freeze","margins"})
        self.assertFalse(z.INHERITED & z.INDEPENDENT)
        self.assertEqual({p.key for p in z.PARAMS if p.kind=="PAIR"},z.INHERITED|z.INDEPENDENT)

    def test_menu_defaults_and_types(self):
        for p in z.PARAMS:
            with self.subTest(key=p.key):
                self.assertIn(p.kind,z.TYPES)
                if p.kind=="MENU":
                    self.assertIn(p.default,p.entries)
                    self.assertEqual(len(set(p.entries)),len(p.entries))

    def test_version_guard(self):
        for v in ((5,3,0),(5,3,12)):
            z.require_target(SimpleNamespace(app=SimpleNamespace(version=v)))
        for v in ((4,3,2),(5,2,0),(5,4,0),(6,0,0)):
            with self.assertRaises(z.BuildError):
                z.require_target(SimpleNamespace(app=SimpleNamespace(version=v)))

    def test_distinct_technical_constants(self):
        self.assertEqual((z.EPS_MERGE,z.EPS_GUIDE,z.MIN_ZERO_SPAN,z.RESERVE),(1e-6,1e-5,1e-4,.02))
