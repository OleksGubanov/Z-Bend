"""Compare two independent full modifiers in Blender 5.3.0.
blender -b -t 2 --factory-startup --python-exit-code 17 -P tests/blender_53_optimization.py -- dev3.py report.json [--timing]
"""
from collections import Counter
from hashlib import sha256
import importlib.util
import json
import math
from pathlib import Path
from statistics import median
import sys
from time import perf_counter

import bpy

assert bpy.app.version == (5, 3, 0) and bpy.app.build_hash == b"02f0899d78e3"
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]
import z_bend as current
import blender_53_architecture as qa

args = sys.argv[sys.argv.index("--") + 1:]
baseline, destination = map(Path, args[:2])
timing = "--timing" in args
base_hash = sha256(baseline.read_bytes()).hexdigest()
assert base_hash in {
    "2748833e2340922272e61dde265fec1603b1b48003affadaab61ba4c5798b4dd",  # dev.3
    "506f7c95047e2fe0ef0fe6eafc3324233944d945f1decbee7cd428d0953e3e0f",  # dev.4
}
spec = importlib.util.spec_from_file_location("z_bend_reference", baseline)
reference = sys.modules[spec.name] = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reference)
assert [vars(p) for p in current.PARAMS] == [vars(p) for p in reference.PARAMS]
bpy.ops.wm.read_factory_settings(use_empty=True)
models = {name: qa.source_mesh(qa.ASSETS / file, use) for name, (file, use) in qa.MODELS.items()}
# Linked mesh users can both become dirty on a single modifier edit.
# Keep independent datablocks for A and B throughout warmup and timing.
sources = (models, {name: mesh.copy() for name, mesh in models.items()})
targets = []
graphs = []
for module, library in zip((reference, current), sources):
    obj = bpy.data.objects.new(module.VERSION, library["window_frame"])
    bpy.context.scene.collection.objects.link(obj)
    mod, report = module.generate(obj)
    assert not report["errors"] and report["modifier_inputs_verified"] == 51
    ids = json.loads(mod.node_group["Z_Bend_public_socket_ids"])
    targets.append((obj, mod, ids))
    graphs.append(dict(groups=len(report["stages"]),
                       **{k: sum(s[k] for s in report["stages"]) for k in ("nodes", "links", "frames")}))
assert targets[0][2] == targets[1][2]
rows = []
result = dict(version=list(bpy.app.version), build=bpy.app.build_hash.decode(),
              baseline_sha256=base_hash, source_sha256=sha256((ROOT / "z_bend.py").read_bytes()).hexdigest(),
              test_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
              fixtures={k: sha256((qa.ASSETS / f).read_bytes()).hexdigest() for k, (f, _) in qa.MODELS.items()},
              graphs=graphs, socket_ids=targets[1][2], timing=timing, cases=rows)


def signature(mesh):
    # Compare oriented corner cycles and their multiplicity, allowing edge reindexing.
    points = [tuple(v.co) for v in mesh.vertices]
    edges = Counter((tuple(sorted(points[k] for k in e.vertices)), e.use_seam, e.use_edge_sharp)
                    for e in mesh.edges)
    faces = Counter()
    for poly in mesh.polygons:
        corners = tuple((points[mesh.loops[j].vertex_index],
                         tuple(tuple(layer.data[j].uv) for layer in mesh.uv_layers),
                         tuple(round(v, 7) for v in mesh.corner_normals[j].vector))
                        for j in poly.loop_indices)
        mat = mesh.materials[poly.material_index] if mesh.materials else None
        faces[min(corners[j:] + corners[:j] for j in range(len(corners))),
              mat.name if mat else None, poly.use_smooth] += 1
    return (Counter(points), edges, faces, tuple(l.name for l in mesh.uv_layers),
            sorted((a.name, a.domain, a.data_type) for a in mesh.attributes if not a.name.startswith(".")))


def case(name, model="window_frame", **options):
    for (obj, mod, ids), library in zip(targets, sources):
        obj.data = library[model]
        for p in current.PARAMS:
            getattr(mod.properties.inputs, ids[p.key]).value = options.get(p.key, p.default)
        obj.update_tag()
    assert targets[0][0].data != targets[1][0].data
    bpy.context.view_layer.update()  # neither object remains dirty
    samples = [[], []]
    for rep in range(12 if timing else 1):
        scores = [None, None]
        for j in ((0, 1) if rep % 2 == 0 else (1, 0)):
            obj, mod, ids = targets[j]
            # Same two angles in both orders, two unrecorded warmups.
            if timing:
                getattr(mod.properties.inputs, ids["angle"]).value = math.radians(89 + ((rep // 2) % 2))
            obj.update_tag()
            start = perf_counter()
            dg = bpy.context.evaluated_depsgraph_get()
            dg.update()
            evaluated = obj.evaluated_get(dg)
            elapsed = 1000 * (perf_counter() - start)
            if timing and rep >= 2:
                samples[j].append(round(elapsed, 4))
            mesh = evaluated.to_mesh(preserve_all_data_layers=True, depsgraph=dg)
            try:
                counts = [len(mesh.vertices), len(mesh.edges), len(mesh.polygons)]
                messages = sorted((w.type, w.message) for w in mod.node_warnings)
                scores[j] = (signature(mesh), messages)
            finally:
                evaluated.to_mesh_clear()
        assert scores[0] == scores[1], (name, rep, counts, messages)
    row = dict(case=name, model=model, options=options, counts=counts, messages=messages, equal=True)
    if timing:
        row.update(samples_ms=samples, medians_ms=[median(a) for a in samples])
    rows.append(row)
    destination.write_text(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n")
    print("ZB_AB", name, counts, row.get("medians_ms", []), messages, flush=True)


zones = dict(thickness_compensation=0., thickness_start=100., thickness_end=100.,
             thickness_zones=(.4, .4), thickness_transition=(.2, .2))
for mode in current.BY_KEY["preview"].entries:
    case("default/" + mode, preview=mode)
    case("zones/" + mode, preview=mode, **zones)
if timing:
    for n in (1, 4, 12, 24):
        case(f"segments/{n}", segments=n)
    case("cleanup-off", cleanup_cuts=False)
    case("snap-end", **dict(zones, thickness_snap=True, thickness_zones=(0., .95), segments=24))
    for method in current.BY_KEY["tri_method"].entries:
        case(method, triangulate=True, tri_method=method)
    for model in ("wall_3m", "wall_opening", "cornice"):
        case(model, model)
        case(model + "/flat", model, preview="Flat Guide")
else:
    for rule in current.BY_KEY["snap_rule"].entries:
        for i, pair in enumerate(((1.1, 0.), (0., 1.1), (1.1, 1.1), (.01, 0.), (0., .01))):
            case(f"snap/{rule}/{i}", **dict(zones, thickness_zones=pair, thickness_snap=True,
                                             snap_rule=rule, thickness_transition=(.1, .1)))
    for n in (1, 2, 8, 12, 24):
        for sign in (-1, 1):
            case(f"shoulder/{n}/{sign}", "wall_thick", angle=sign * math.pi/2, segments=n, **zones)
    for mode in current.BY_KEY["preview"].entries:
        case("mixed/" + mode, "wall_opening", preview=mode, axis="Y", invert=True, only_selective=True,
             triangulate=True, support_start=True, support_end=True, anchor_offset=(.25, .5, .125), **zones)
        case("invalid/" + mode, preview=mode, manual=True, width=-100., **zones)
        case("none/" + mode, preview=mode, selective=False, **zones)
    for i, patch in enumerate((
        dict(thickness_transition=(0., 0.)), dict(thickness_zones=(2., 2.)),
        dict(thickness_zones=(.900001, 0.)), dict(thickness_zones=(1.1, 1.1)),
        dict(thickness_compensation=56., thickness_start=22., thickness_end=91.),
        dict(thickness_compensation=100.), dict(segments=1, angle=0.),
        dict(margins=(1.1, 1.2)), dict(margins=(1.1, 1.2), snap_margins=True),
        dict(freeze=(.4, .5), snap_freeze=True, manual=True, width=-15.),
        dict(length_mode="Original Length", alignment="Bend Middle", placement=.1),
        dict(length_mode="Custom Length", custom_length=1.6, placement=.4, bias=-.2, manual=True),
        dict(bounds_mode="Custom", bounds_min=(2., .5, 1.), bounds_max=(-2., -.5, -1.)),
        dict(only_selective=True, show_bounds=True), dict(axis="X", mirror_y=True, mirror_z=True),
        dict(angle=math.radians(140)), dict(profile=.31, setback=(.55, .35)),
        dict(triangulate=True, support_start=True, support_end=True, support_placement="Follow Profile"),
        dict(triangulate=True, tri_method="Symmetric Alternate", support_start=True, support_end=True),
        dict(cleanup_cuts=False, optimize=False, curve_depth=.07),
    )):
        case(f"edges/{i}", **dict(zones, **patch))
print("ZB_AB_DONE", len(rows), flush=True)
