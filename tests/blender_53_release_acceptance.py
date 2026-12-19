"""Public integration coverage for the first stable release, not an exhaustive V01–V16 gate."""
from hashlib import sha256
from itertools import product
import json
import math
from pathlib import Path
import sys
import traceback

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tests"), str(ROOT)]
import blender_53_architecture as qa
import z_bend as z


def main(path):
    assert bpy.app.version == (5, 3, 0), bpy.app.version
    bpy.ops.wm.read_factory_settings(use_empty=True)
    models = {name: qa.source_mesh(qa.ASSETS / qa.MODELS[name][0], qa.MODELS[name][1])
              for name in ("wall_3m", "window_frame")}
    obj = bpy.data.objects.new("Release fixture", models["wall_3m"])
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    obj.location = (2, -3, 1)
    obj.rotation_euler.z = .21
    mod, build = z.generate(obj)
    assert not build["errors"], build["errors"]
    ids = json.loads(mod.node_group["Z_Bend_public_socket_ids"])
    rows = []

    def record(name, fn, **meta):
        row = dict(case=name, **meta)
        try:
            row.update(fn(), status="PASS")
        except Exception:
            row.update(status="FAIL", error=traceback.format_exc(limit=5))
        rows.append(row)
        print("ZB_RELEASE_CASE", json.dumps(row), flush=True)

    def settings(modifier=mod, **values):
        for key, value in values.items():
            getattr(modifier.properties.inputs, ids[key]).value = value

    def reset(**values):
        defaults = {p.key: p.default for p in z.PARAMS}
        defaults.update(values)
        settings(**defaults)

    # Joint public controls, not merely isolated stage tests.
    # Both signs, all length modes, all snap directions, both support placements.
    for (asset, mesh), length_mode, rule, support, degrees in product(
            models.items(), ("Fit Guide", "Original Length", "Custom Length", "Custom on Guide"),
            ("Previous", "Nearest", "Next"), ("Planar", "Follow Profile"), (-90, 90)):
        obj.data = mesh
        source = qa.snapshot(mesh)
        opts = dict(length=(1.5, 1.75), setback=(.5, .5), angle=math.radians(degrees),
                    length_mode=length_mode, cut_length=2.8, alignment="Bend Middle",
                    manual=True, width=15., bias=.2, freeze=(.15, .2), snap_freeze=True,
                    margins=(1.1, 1.35), snap_margins=True, snap_rule=rule,
                    support_start=True, support_end=True, support_gap=(.02, .035),
                    support_placement=support, origin_anchor="Corner",
                    anchor_offset=(.125, -.25, .5), triangulate=False)
        if asset=="window_frame" and length_mode.startswith("Custom"):
            # The sample frame is 0.3125 m wide. In the old fixture 2.8 m
            # was a post-cut scale. At that *cut* span the two snapped
            # edges do not fit the requested manual allocation. Keep this
            # as an explicit conflict case, then test a valid window too.
            def conflict():
                reset(**opts)
                assert qa.evaluated(obj)==source
                messages=[w.message for w in mod.node_warnings]
                assert len(messages)==1 and "Manual Mapping cannot fit" in messages[0],messages
                return dict(warnings=messages)
            record(f"conflict/{asset}/{length_mode}/{rule}/{support}/{degrees}",conflict,settings=opts)
            opts=dict(opts,cut_length=.5)
        def joint():
            reset(**opts)
            guide = qa.evaluated(obj)
            qa.payload_valid(source, guide)
            warnings = [(w.type, w.message) for w in mod.node_warnings]
            assert not warnings, warnings
            assert qa.evaluated(obj) == guide, "Nondeterministic evaluated geometry"
            settings(triangulate=True, tri_method="Symmetric")
            triangles = qa.evaluated(obj)
            qa.payload_valid(source, triangles)
            assert not mod.node_warnings, [w.message for w in mod.node_warnings]
            assert len(triangles["faces"]) == sum(len(f)-2 for f in guide["faces"])
            assert all(len(f) == 3 for f in triangles["faces"])
            assert sorted(triangles["vertices"]) == sorted(guide["vertices"])
            assert qa.snapshot(mesh) == source, "Source mesh mutated"
            return dict(polygons=qa.summary(guide), triangles=qa.summary(triangles))
        record(f"joint/{asset}/{length_mode}/{rule}/{support}/{degrees}", joint, settings=opts)

    obj.data = models["window_frame"]
    # Actual Blender Apply must reproduce the evaluated mesh with its UVs, face
    # materials and object-local placement. Work only on independent copies.
    for method in ("Beauty", "Symmetric", "Symmetric Alternate"):
        def apply():
            reset(triangulate=True, tri_method=method, support_start=True,
                  support_end=True, support_gap=(.02, .02), origin_anchor="Middle",
                  anchor_offset=(.1, .25, -.1))
            reference = qa.evaluated(obj)
            qa.payload_valid(qa.snapshot(obj.data), reference)
            assert not mod.node_warnings, [w.message for w in mod.node_warnings]
            source = qa.snapshot(obj.data)
            duplicate = obj.copy()
            duplicate.data = obj.data.copy()
            bpy.context.scene.collection.objects.link(duplicate)
            obj.select_set(False)
            duplicate.select_set(True)
            bpy.context.view_layer.objects.active = duplicate
            try:
                matrix = duplicate.matrix_world.copy()
                name = duplicate.modifiers[0].name
                # No Look/Bounds preview is being applied.
                assert bpy.ops.object.modifier_apply(modifier=name) == {"FINISHED"}
                assert not duplicate.modifiers
                assert qa.snapshot(duplicate.data) == reference, "Apply differs from evaluation"
                assert duplicate.matrix_world == matrix
                assert qa.snapshot(obj.data) == source
                return qa.summary(reference)
            finally:
                bpy.data.objects.remove(duplicate, do_unlink=True)
                bpy.context.view_layer.objects.active = obj
                obj.select_set(True)
        record(f"apply/{method}", apply)

    # Failure injection at the early, layout, and final RNA initialization stages
    # must never activate a partial modifier or change an existing result.
    reset()
    healthy = qa.evaluated(obj)
    def build_failure(method, owner, key):
        def fail(*a, **kw):
            raise z.BuildError("QA injected " + method)
        original = getattr(owner, key)
        setattr(owner, key, fail)
        try:
            rejected, report = z.generate(obj)
        finally:
            setattr(owner, key, original)
        try:
            assert report["status"] == "BUILD_ERROR" and not report["ready_for_manual_test"]
            assert not report["manual_qa_ready"] and any("QA injected " + method in msg for msg in report["errors"])
            assert rejected and not rejected.show_viewport and not rejected.show_render
            assert qa.evaluated(obj) == healthy, "Failed build altered prior modifier"
            return dict(status_report=report["status"], errors=report["errors"])
        finally:
            if rejected:
                obj.modifiers.remove(rejected)
    for case, owner, method in (
        ("construction", z, "build_seed"),
        ("layout", z.Graph, "finish"),
        ("RNA", z, "initialize_modifier_inputs"),
    ):
        record("build_failure/" + case, lambda: build_failure(case, owner, method))

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(dict(version=list(bpy.app.version), build=bpy.app.build_hash.decode(),
                                   generator_sha256=sha256((ROOT/"z_bend.py").read_bytes()).hexdigest(),
                                   cases=rows), indent=2) + "\n")
    failures = [row["case"] for row in rows if row["status"] != "PASS"]
    print("ZB_RELEASE_SUMMARY", len(rows)-len(failures), "/", len(rows), failures, flush=True)
    if failures:
        raise RuntimeError("Public release acceptance failures: " + ", ".join(failures))


if __name__ == "__main__":
    main(Path(sys.argv[sys.argv.index("--") + 1]))
