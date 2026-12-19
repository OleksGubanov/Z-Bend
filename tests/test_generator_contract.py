"""Host-only contract tests. Importing z_bend never imports bpy."""
import math
import unittest
from types import SimpleNamespace
import z_bend as z


class GeneratorContract(unittest.TestCase):
    def test_manifest_ids_order_and_count(self):
        self.assertEqual(len(z.PARAMS),61)
        self.assertEqual(len(z.BY_KEY),61)
        self.assertEqual(z.BY_KEY["length_mode"].entries,("Fit Guide","Original Length","Custom Length","Custom on Guide"))
        self.assertEqual(z.BY_KEY["cut_length"].default,0.)
        self.assertNotIn("custom_length",z.BY_KEY)
        self.assertNotIn("Final Length",[p.label for p in z.PARAMS])
        self.assertEqual(z.BY_KEY["radius"].kind,"DIST")
        self.assertEqual(z.BY_KEY["radius"].default,.5)
        self.assertEqual(z.PARAMS[0].key,"selective")
        self.assertFalse(z.BY_KEY["invert_selective"].default)
        self.assertEqual(z.BY_KEY["transit_mode"].default,"Automatic")
        self.assertEqual(z.BY_KEY["transit_mode"].entries,("Automatic","Manual"))
        self.assertTrue(z.BY_KEY["transit_symmetric"].default)
        for key in ("transit_position","transit_end_position"):
            self.assertEqual(z.BY_KEY[key].limits,(0.,100.))
        self.assertEqual([name for name,_ in z.PANELS[:2]],["Final Position","Orientation"])
        self.assertEqual([p.key for p in z.PARAMS if p.panel=="Final Position"],["origin_anchor","anchor_offset"])
        self.assertEqual(z.BY_KEY["anchor_offset"].default,(0.,0.,0.))
        self.assertEqual(z.BY_KEY["placement"].panel,"Mapping")
        self.assertEqual({p.panel for p in z.PARAMS if p.panel},set(dict(z.PANELS)))
        self.assertEqual([k for k,_ in z.PANELS],["Final Position","Orientation","Guide Shape",
                         "Thickness Compensation","Bounds","Mapping","Freeze","Straight Margins",
                         "Supports","Topology","Advanced"])
        self.assertEqual([p.key for p in z.PARAMS if p.label=="Distance"],["freeze","margins"])

    def test_exact_angle_and_defaults(self):
        self.assertEqual(z.BY_KEY["axis"].entries,("X","Y","Z"))
        self.assertEqual(z.BY_KEY["axis"].default,"Z")
        self.assertEqual(z.BY_KEY["origin_anchor"].default,"Start")
        self.assertEqual(z.BY_KEY["origin_anchor"].entries,("Start","Middle","End","Corner"))
        self.assertEqual(z.BY_KEY["show_bounds"].panel,"Bounds")
        self.assertFalse(z.BY_KEY["show_bounds"].default)
        self.assertFalse(z.BY_KEY["only_selective"].default)
        self.assertEqual(z.BY_KEY["only_selective"].panel,"Advanced")
        self.assertEqual(z.BY_KEY["preview"].entries,("Result","Bent Guide","Flat Guide","Prepared Mesh","Sliced Mesh","Slicing Cutters"))
        self.assertEqual(z.BY_KEY["angle"].limits,(-math.pi,math.pi))
        self.assertEqual(z.BY_KEY["angle"].default,math.pi/2)
        self.assertEqual(z.BY_KEY["length"].default,(1.5,0.))
        self.assertEqual(z.BY_KEY["setback"].default,(.5,0.))
        self.assertEqual(z.BY_KEY["segments"].limits,(1,None))
        self.assertEqual(z.BY_KEY["width"].limits,(-100.,100.))
        self.assertEqual(z.BY_KEY["tri_method"].default,"Symmetric")

    def test_separate_pair_semantics(self):
        self.assertEqual(z.INHERITED,{"length","setback","straight_length","support_gap"})
        self.assertEqual(z.INDEPENDENT,{"freeze","margins","thickness_start_cuts","thickness_end_cuts"})
        self.assertFalse(z.INHERITED & z.INDEPENDENT)
        self.assertEqual({p.key for p in z.PARAMS if p.kind=="PAIR"},z.INHERITED|z.INDEPENDENT)

    def test_two_independent_cut_intervals(self):
        pairs=[p for p in z.PARAMS if p.panel=="Thickness Compensation" and p.kind=="PAIR"]
        self.assertEqual([p.label for p in pairs],["Start Transit","End Transit"])
        self.assertNotIn("thickness_snap",z.BY_KEY)
        for side in ("start","end"):
            key="thickness_"+side+"_"
            self.assertEqual(z.BY_KEY[key+"scale"].default,100.)
            self.assertEqual(z.BY_KEY[key+"scale"].limits,(50.,150.))
            self.assertEqual(z.BY_KEY[key+"pivot"].default,.5)
            self.assertEqual(z.BY_KEY[key+"pivot"].limits,(0.,1.))
            self.assertEqual(z.BY_KEY[key+"angles"].default,(0.,0.))
        for p in pairs:
            self.assertEqual(p.default,(0.,0.))
            self.assertEqual(p.limits,(0.,None))
            self.assertIn(p.key,z.INDEPENDENT)
        # Check the same min/max expressions that build the native graph.
        class ScalarGraph:
            def math(self,key,op,a,b):
                return {"MINIMUM":min,"MAXIMUM":max}[op](a,b)
        for x,y,expected in ((1.235,1.485,(1.235,1.485)),(.81,0.,(0.,.81)),
                             (0.,0.,(0.,0.)),(.6,.6,(.6,.6)),(.81,.22,(.22,.81))):
            for a,b in ((x,y),(y,x)):
                self.assertEqual(z.ordered_transition_cuts(ScalarGraph(),"Cuts",a,b),expected)

    def test_menu_defaults_and_types(self):
        for p in z.PARAMS:
            with self.subTest(key=p.key):
                self.assertIn(p.kind,z.TYPES)
                if p.kind=="MENU":
                    self.assertIn(p.default,p.entries)
                    self.assertEqual(len(set(p.entries)),len(p.entries))

    def test_completed_layout_handles_late_links_and_shared_inputs(self):
        names=["out","late","middle","left","right","source","local"]
        edges=[("middle","out"),("right","middle"),("left","middle"),
               ("source","left"),("source","right"),("local","late"),("late","out")]
        columns,depth=z.layout_columns(names,edges)
        self.assertEqual(sorted(n for column in columns for n in column),sorted(names))
        self.assertTrue(all(depth[a]<depth[b] for a,b in edges))
        self.assertEqual(z.layout_columns(names,edges),(columns,depth))
        heights={name:100+i*37 for i,name in enumerate(names)}
        centers=z.layout_centers(columns,depth,heights,edges)
        for column in columns:
            for a,b in zip(column,column[1:]):
                self.assertGreaterEqual(centers[b]-centers[a]+1e-8,(heights[a]+heights[b])/2+64)
        with self.assertRaises(z.BuildError):
            z.layout_columns(names,edges+[("out","source")])

    def test_frame_lane_order_reduces_forced_crossings(self):
        lanes={"Top":[["a","b"],[],["c","d"]]}
        depth={"a":0,"b":0,"c":2,"d":2}
        edges=[("a","d"),("b","c")]
        z.order_frame_lanes(lanes,depth,edges)
        self.assertEqual(lanes["Top"][0],["b","a"])
        self.assertEqual(lanes["Top"][2],["c","d"])
        self.assertEqual(sorted(name for band in lanes["Top"] for name in band),["a","b","c","d"])

    def test_long_wire_clears_middle_node_without_altering_endpoints(self):
        columns=[["source","lower"],["middle"],["target"]]
        depth={name:i for i,column in enumerate(columns) for name in column}
        sizes=dict.fromkeys(depth,100.)
        widths=dict.fromkeys(depth,200.)
        tops={"source":0.,"lower":420.,"middle":0.,"target":0.}
        result,before,after=z.clear_wire_lanes(columns,depth,sizes,widths,{},[("source","target")],tops)
        self.assertEqual((before,after),(1,0))
        self.assertEqual([result[n] for n in ("source","target")],[0.,0.])

    def test_compact_single_row_leaves_a_lane_for_bypass_links(self):
        columns = [["inputs"], ["plan"], ["join"], ["output"]]
        depth = {name: index for index, (name,) in enumerate(columns)}
        heights = {"inputs": 341., "plan": 341., "join": 316., "output": 166.}
        tops = {name: -height / 2 for name, height in heights.items()}
        edges = [("inputs", "plan"), ("plan", "join"), ("join", "output")]
        edges.extend([("inputs", "join")] * 4)
        result, before, after = z.clear_wire_lanes(
            columns, depth, heights, dict.fromkeys(depth, 245.), {}, edges, tops)
        self.assertEqual((before, after), (4, 0))
        self.assertNotEqual(result["plan"], tops["plan"])

    def test_version_guard(self):
        for v in ((5,3,0),(5,3,12)):
            z.require_target(SimpleNamespace(app=SimpleNamespace(version=v)))
        for v in ((4,3,2),(5,2,0),(5,4,0),(6,0,0)):
            with self.assertRaises(z.BuildError):
                z.require_target(SimpleNamespace(app=SimpleNamespace(version=v)))

    def test_distinct_technical_constants(self):
        self.assertEqual((z.EPS_MERGE,z.EPS_GUIDE,z.MIN_ZERO_SPAN,z.RESERVE),(1e-6,1e-5,1e-4,.02))

    def test_endpoint_straight_margin_conversion(self):
        # Execute the same expression builder with a scalar evaluator;
        # proves the conversion, not Blender runtime or the Snap solver.
        class ScalarGraph:
            def math(self,key,op,a,b):
                return {"MAXIMUM":max,"SUBTRACT":lambda x,y:x-y}[op](a,b)
        for A,B,L,x,y,expected in (
            (1.,3.,4.5,0.,0.,(0.,0.)),
            (1.,3.,4.5,.5,1.5,(0.,0.)),
            (1.,3.,4.5,1.,1.5,(0.,0.)),
            (1.,3.,4.5,1.25,0.,(.25,0.)),
            (1.,3.,4.5,.5,2.,(0.,.5)),
            (1.,3.,4.5,1.25,2.,(.25,.5)),
            (0.,2.,2.,.25,.5,(.25,.5)),
            (1.,3.,4.5,10.,20.,(9.,18.5)),
        ):
            with self.subTest(A=A,B=B,L=L,x=x,y=y):
                self.assertEqual(z.straight_margin_conversions(ScalarGraph(),A,B,L,x,y),expected)
        self.assertEqual(z.BY_KEY["margins"].default,(0.,0.))
        self.assertIn("outer endpoint",z.BY_KEY["margins"].description)
