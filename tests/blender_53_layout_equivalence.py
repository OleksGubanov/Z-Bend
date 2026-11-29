"""Compare both prereleases in official Blender 5.3.0, including all generated groups."""
from collections import Counter
from hashlib import sha256
import importlib.util
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tests"), str(ROOT)]
import blender_53_architecture as qa


def group_signature(tree):
    nodes = []
    for node in tree.nodes:
        if node.type == "FRAME":
            continue
        child = node.node_tree["Z_Bend_stage"] if node.type == "GROUP" else None
        paired = node.paired_output.name if node.type == "REPEAT_INPUT" and node.paired_output else None
        options = {k: getattr(node, k) for k in
                   ("operation", "data_type", "domain", "input_type", "mode", "solver")
                   if hasattr(node, k)}
        if hasattr(node, "enum_items"):
            options["menu"] = [item.name for item in node.enum_items]
        defaults = {}
        for socket in node.inputs:
            if socket.is_linked or not socket.enabled or not hasattr(socket, "default_value"):
                continue
            v = socket.default_value
            if isinstance(v, bpy.types.ID):
                v = v.name
            elif v is not None and not isinstance(v, (int, float, str, bool)):
                v = list(v)
            defaults[socket.identifier] = v
        nodes.append((node.name, node.bl_idname, child, paired, options, defaults))
    links = [(l.from_node.name, l.from_socket.identifier, l.to_node.name, l.to_socket.identifier,
              l.multi_input_sort_id if l.to_socket.is_multi_input else None) for l in tree.links]
    payload = json.dumps([sorted(nodes, key=lambda n:n[0]), sorted(links)], separators=(",",":"), sort_keys=True)
    return dict(nodes=len(nodes), links=len(links), sha256=sha256(payload.encode()).hexdigest())


def build(source):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    spec = importlib.util.spec_from_file_location("release_generator", source)
    gen = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = gen
    spec.loader.exec_module(gen)
    models = {name:qa.source_mesh(qa.ASSETS / file, setup) for name,(file,setup) in qa.MODELS.items()}
    obj = bpy.data.objects.new("Release comparison", models["wall_3m"])
    bpy.context.scene.collection.objects.link(obj)
    mod, report = gen.generate(obj)
    assert not report["errors"], report
    groups = {}
    positions = {}
    for tree in bpy.data.node_groups:
        if "Z_Bend_stage" not in tree:
            continue
        stage = tree["Z_Bend_stage"]
        groups[stage] = group_signature(tree)
        positions[stage] = {node.name: tuple(round(value, 3) for value in node.location_absolute)
                            for node in tree.nodes if node.type != "FRAME"}
    assert set(groups) == {s["stage"] for s in report["stages"]}
    ids = json.loads(mod.node_group["Z_Bend_public_socket_ids"])
    panels = [p.name for p in mod.node_group.interface.items_tree if p.item_type == "PANEL"]

    def settings(**values):
        for key,val in values.items():
            getattr(mod.properties.inputs, ids[key]).value = val

    snapshots = {}
    settings(angle=math.pi/2, origin_anchor="Corner", anchor_offset=(.25,-.125,.5))
    for name,data in models.items():
        obj.data = data
        source_mesh = qa.snapshot(data)
        for mode in ("Bend", "Planar Y", "Symmetric", "Symmetric Alternate"):
            supports = mode == "Planar Y"
            tri = mode.startswith("Symmetric")
            settings(axis="Y" if supports else "Z", support_start=supports, support_end=supports,
                     triangulate=tri, tri_method=mode if tri else "Beauty")
            result = qa.evaluated(obj)
            qa.payload_valid(source_mesh, result)
            assert not mod.node_warnings, (name, mode, [w.message for w in mod.node_warnings])
            snapshots[name+"/"+mode] = result
        assert qa.snapshot(data) == source_mesh
    return groups, ids, panels, snapshots, positions


def main(baseline, output):
    assert tuple(bpy.app.version) == (5,3,0)
    old, old_ids, old_panels, reference, old_positions = build(baseline)
    new, new_ids, panels, candidate, new_positions = build(ROOT / "z_bend.py")
    changed = sorted(k for k in set(old) | set(new) if old.get(k) != new.get(k))
    assert not changed, ("Logical graph changed",changed)
    assert old_ids == new_ids
    assert old_panels[-1] == "Final Position" and panels == ["Final Position", *old_panels[:-1]]
    rows = []
    for key,before in reference.items():
        after = candidate[key]
        error = qa.translated(before, after, Vector((0.,0.,0.)))
        assert error < 1e-6, (key,error)
        rows.append(dict(case=key, vertices=len(after["vertices"]), faces=len(after["faces"]),
                         face_sizes=dict(Counter(map(len,after["faces"]))), coordinate_error=error))
    data = dict(build=bpy.app.build_hash.decode(), version=list(bpy.app.version),
                baseline_sha256=sha256(baseline.read_bytes()).hexdigest(),
                generator_sha256=sha256((ROOT / "z_bend.py").read_bytes()).hexdigest(),
                groups=new, public_socket_ids=new_ids, panels=panels, geometry=rows,
                changed_layout_groups=sorted(k for k in new if old_positions[k] != new_positions[k]),
                same_layout_groups=sorted(k for k in new if old_positions[k] == new_positions[k]))
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(data,indent=2,allow_nan=False)+"\n")
    print(f"ZB_RELEASE_COMPARE {len(new)} groups, {len(new_ids)} controls, {len(rows)} geometry comparisons",flush=True)


if __name__ == "__main__":
    base, dest = sys.argv[sys.argv.index("--")+1:]
    main(Path(base),Path(dest))
