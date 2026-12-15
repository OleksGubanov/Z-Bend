"""Inspect all reachable Z-Bend stages in a freshly generated, reopened blend.
blender -b --factory-startup FILE.blend --python-exit-code 17 -P tests/blender_53_connections.py -- out.json
"""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

import bpy

assert bpy.app.version == (5, 3, 0) and bpy.app.build_hash == b"02f0899d78e3"
root = bpy.context.object.modifiers[0].node_group
report = json.loads(root["Z_Bend_BuildReport"])
stages = {s["stage"]: s for s in report["stages"]}
groups, calls = {}, defaultdict(list)
pending = [root]
while pending:
    tree = pending.pop()
    stage = tree["Z_Bend_stage"]
    if stage in groups:
        assert groups[stage] == tree
        continue
    groups[stage] = tree
    for node in tree.nodes:
        if node.type == "GROUP":
            calls[node.node_tree].append(node)
            pending.append(node.node_tree)
assert set(groups) == set(stages)
rows = {}
for stage, tree in groups.items():
    saved = stages[stage]
    nodes = {n for n in tree.nodes if n.type != "FRAME"}
    assert len(nodes) == saved["nodes"] and len(tree.links) == saved["links"]
    upstream = defaultdict(list)
    spans = []
    for link in tree.links:
        assert link.is_valid and not link.is_muted
        a, b = link.from_node, link.to_node
        upstream[b].append(a)
        dx = b.location_absolute.x - a.location_absolute.x
        assert dx > 0, (stage, a.name, b.name)
        spans.append(round(dx / 345))
    for n in nodes:
        if n.type == "REPEAT_INPUT":
            upstream[n.paired_output].append(n)
    pending = [n for n in nodes if n.type == "GROUP_OUTPUT" or n.bl_idname == "GeometryNodeWarning"]
    seen = set()
    while pending:
        node = pending.pop()
        if node not in seen:
            seen.add(node)
            pending.extend(upstream[node])
    assert seen == nodes, (stage, [n.name for n in nodes - seen])
    exposed = {s.identifier for s in tree.interface.items_tree if s.item_type == "SOCKET"}
    unused = set()
    if tree != root:
        requested = {s.identifier for call in calls[tree] for s in call.outputs if s.is_linked}
        read = {s.identifier for n in nodes if n.type == "GROUP_INPUT" for s in n.outputs if s.is_linked}
        unused = exposed - requested - read
    rows[stage] = dict(nodes=len(nodes), links=len(spans), column_spans=sum(spans),
                       over_four_columns=sum(s > 4 for s in spans), inputs_and_outputs=len(exposed),
                       unused_private_ports=len(unused), estimated_obstructions=saved["estimated_blocked_after"],
                       warnings=sum(n.bl_idname == "GeometryNodeWarning" for n in nodes))
totals = Counter()
for row in rows.values():
    totals.update(row)
ids = json.loads(root["Z_Bend_public_socket_ids"])
public = {s.identifier for s in root.interface.items_tree if s.item_type == "SOCKET" and s.in_out == "INPUT"}
assert len(public) == 52 and len(set(ids.values())) == len(ids) == 51
assert set(ids.values()) < public and totals["warnings"] == 8
if report["checkpoint"] == "G3-81-CONNECTIONS":
    assert totals["unused_private_ports"] == 0
out = dict(build=bpy.app.build_hash.decode(), version=report["release_version"],
           groups=len(groups), totals=totals, socket_ids=ids, stages=rows)


# Exercise the actual saved D11 groups. Pairs have opposite winding and
# distinct cyclic starts. The mirror of corner k is (shift - k) modulo n.
def check_ngons(tree):
    mesh = bpy.data.meshes.new("Mirrored polygons")
    obj = bpy.data.objects.new("D11 fixture", mesh)
    bpy.context.scene.collection.objects.link(obj)
    points, faces, shift = [], [], []
    for n in range(5, 13):
        polygon = [(float(2+k), float(128*n+k*k), 0.) for k in range(n)]
        offset = n // 2
        for sign in (1, -1):
            start = len(points)
            points.extend((sign*x, y, z) for x, y, z in polygon)
            faces.append([start+(k if sign == 1 else (offset-k) % n) for k in range(n)])
            shift.append(offset)
    mesh.from_pydata(points, [], faces)
    ones = [1] * len(faces)
    for key, values in (("GeneralCycleScope", ones), ("ConvexScope", ones),
                        ("MatchReciprocal", ones), ("MatchShift", shift),
                        ("MatchFace", [i ^ 1 for i in range(len(faces))])):
        attr = mesh.attributes.new("Z_Bend_"+key, "INT", "FACE")
        attr.data.foreach_set("value", values)
    mesh.update()
    mod = obj.modifiers.new("Check reflected triangles", "NODES")
    mod.node_group = tree
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    result = obj.evaluated_get(dg).data
    flags = {k: [v.value for v in result.attributes["Z_Bend_"+k].data]
             for k in ("NgonNativeOK", "NgonEmitted")}
    assert not list(mod.node_warnings) and flags["NgonEmitted"] == ones
    assert [list(p.vertices) for p in result.polygons] == faces
    assert [tuple(v.co) for v in result.vertices] == points
    bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.meshes.remove(mesh)
    return flags


out["ngon_evidence"] = {mode: check_ngons(groups[f"D11 Actual n-gon {mode} compatibility witness"])
                        for mode in ("BEAUTY", "CLIP", "CLIP fan")}
Path(sys.argv[-1]).write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
print("ZB_CONNECTIONS", out["version"], len(groups), totals)
