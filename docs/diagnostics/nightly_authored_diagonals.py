"""Recover emitted quad diagonals and compare independently reflected pairs on imported modules."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Vector, kdtree

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tests"), str(ROOT)]
import blender_53_architecture as qa
import z_bend as z

TOLERANCE = 1e-5


def source_faces(sample, ids):
    """Match geometry, material and every source UV corner on a single face."""
    start = 0
    for face, material in zip(sample["faces"], sample["materials"]):
        points = tuple(ids[sample["vertices"][i]] for i in face)
        corners = tuple((point, tuple(tuple(uv[start+j]) for uv in sample["uv"].values()))
                        for j, point in enumerate(points))
        yield points, corners, material
        start += len(face)


def actual_diagonals(bent, triangles, ids):
    assert Counter(bent["vertices"]) == Counter(triangles["vertices"]), "Vertex geometry changed"
    assert list(bent["uv"]) == list(triangles["uv"]), "UV layout changed"
    emitted = Counter((frozenset(corners), material) for _, corners, material in source_faces(triangles, ids))
    quads = {}
    for index, (face, corners, material) in enumerate(source_faces(bent, ids)):
        if len(set(face)) != 4 or len(face) != 4:
            continue
        pieces = []
        for omit in range(4):
            child = corners[:omit] + corners[omit+1:]
            if emitted[frozenset(child), material] == 1:
                pieces.append(set(p for p, uv in child))
        if len(pieces) == 2 and len(pieces[0] & pieces[1]) == 2:
            diagonal = frozenset(pieces[0] & pieces[1])
            if diagonal in (frozenset((face[0],face[2])),frozenset((face[1],face[3]))):
                quads[index] = diagonal
    return quads


def reflected_pairs(bent, positions, ids, origin, normal):
    tree = kdtree.KDTree(len(positions))
    for i, p in enumerate(positions):
        tree.insert(p, i)
    tree.balance()
    partner = {}
    for i, p in enumerate(positions):
        v = Vector(p)
        matches = tree.find_range(v - 2*normal.dot(v-origin)*normal, TOLERANCE)
        if len(matches) == 1:
            partner[i] = matches[0][1]
    quads = {}
    by_vertices = defaultdict(list)
    for idx, (face, _, _) in enumerate(source_faces(bent, ids)):
        if len(face) == 4 and len(set(face)) == 4:
            quads[idx] = face
            by_vertices[frozenset(face)].append(idx)
    pairs = []
    for idx, face in quads.items():
        if not all(i in partner and partner.get(partner[i]) == i for i in face):
            continue
        matches = by_vertices[frozenset(partner[i] for i in face)]
        if len(matches) == 1 and matches[0] > idx and len(by_vertices[frozenset(face)]) == 1:
            pairs.append((idx, matches[0]))
    return pairs, partner, len(quads)


def strip_signs(diagonals, positions, guide):
    """Read the longitudinal station and vertical sign from an actual panel diagonal."""
    signs = {}
    for edge in diagonals.values():
        points = [positions[i] for i in edge]
        def station(v):
            return min(range(len(guide)), key=lambda i:(v[0]-guide[i].x)**2 + (v[1]-guide[i].y)**2)
        a, b = sorted(points, key=station)
        i, j = station(a), station(b)
        assert j == i + 1 and i not in signs and abs(b[2]-a[2]) > 1., (i,j,a,b)
        signs[i] = 1 if b[2] > a[2] else -1
    assert sorted(signs) == list(range(len(guide)-1)), signs
    return [signs[i] for i in sorted(signs)]


def joined_panel(mesh):
    """Derived control: dissolve only the imported square panel's one interior diagonal."""
    copy = mesh.copy()
    bm = bmesh.new()
    try:
        bm.from_mesh(copy)
        diagonal, = [edge for edge in bm.edges if len(edge.link_faces) == 2]
        assert len(bm.faces) == 2
        bmesh.ops.dissolve_edges(bm,edges=[diagonal],use_verts=False)
        assert len(bm.faces) == 1 and len(bm.verts) == 4
        bm.to_mesh(copy)
        copy.update()
    finally:
        bm.free()
    return copy


def main(path):
    assert tuple(bpy.app.version) == (5, 3, 0), bpy.app.version
    bpy.ops.wm.read_factory_settings(use_empty=True)
    meshes = {name: qa.source_mesh(qa.ASSETS/file, setup) for name,(file,setup) in qa.MODELS.items()}
    meshes["quad_panel_control"] = joined_panel(meshes["wall_3m"])
    obj = bpy.data.objects.new("Authored diagonals", meshes["wall_3m"])
    bpy.context.scene.collection.objects.link(obj)
    mod, build = z.generate(obj)
    if build["errors"]:
        raise RuntimeError(build["errors"])
    keys = json.loads(mod.node_group["Z_Bend_public_socket_ids"])
    def settings(**fields):
        for name, value in fields.items():
            getattr(mod.properties.inputs,keys[name]).value = value
    settings(axis="Z", invert=False, origin_anchor="Start", length=(1.5,1.5), setback=(.5,.5))
    rows = []
    for name, mesh in meshes.items():
        obj.data = mesh
        settings(preview="Bent Guide", triangulate=False)
        guide = [Vector(p) for p in qa.evaluated(obj)["vertices"]]
        incoming = (guide[1]-guide[0]).normalized()
        outgoing = (guide[-1]-guide[-2]).normalized()
        normal = (incoming+outgoing).normalized()
        origin = (guide[0]+guide[-1])*.5
        settings(preview="Result")
        bent = qa.evaluated(obj)
        qa.payload_valid(qa.snapshot(mesh),bent)
        positions = list(dict.fromkeys(bent["vertices"]))
        ids = {p:i for i,p in enumerate(positions)}
        pairs, partner, quads = reflected_pairs(bent,positions,ids,origin,normal)
        filename = qa.MODELS["wall_3m" if name == "quad_panel_control" else name][0]
        row = dict(asset=name, source=filename, source_sha256=sha256((qa.ASSETS/filename).read_bytes()).hexdigest(),
                   preparation="Derived regression: dissolve one coplanar source diagonal" if name == "quad_panel_control" else qa.MODELS[name][1],
                   eligible_quads=quads, unique_mirror_pairs=len(pairs),
                   mirror_origin=list(origin), mirror_normal=list(normal), methods={})
        diagonals = {}
        for mode in ("Beauty","Symmetric","Symmetric Alternate"):
            settings(triangulate=True,tri_method=mode)
            triangles = qa.evaluated(obj)
            qa.payload_valid(qa.snapshot(mesh),triangles)
            assert all(len(f)==3 for f in triangles["faces"])
            assert len(triangles["faces"])==sum(len(f)-2 for f in bent["faces"])
            modes = diagonals[mode] = actual_diagonals(bent,triangles,ids)
            unresolved = []
            mismatch = []
            for a,b in pairs:
                if a not in modes or b not in modes:
                    unresolved.append([a,b])
                elif frozenset(partner[i] for i in modes[a]) != modes[b]:
                    mismatch.append([a,b])
            row["methods"][mode] = dict(recovered_quads=len(modes), triangles=len(triangles["faces"]),
                verified_pairs=len(pairs)-len(unresolved)-len(mismatch),
                unresolved_pairs=unresolved, mismatched_pairs=mismatch)
        for first,second in (("Symmetric","Beauty"),("Symmetric","Symmetric Alternate")):
            A,B=diagonals[first],diagonals[second]
            row[first+" versus "+second] = dict(compared=len(A.keys()&B.keys()),
                different=sum(A[k]!=B[k] for k in A.keys()&B.keys()))
        if name == "quad_panel_control":
            row["strip_signs"] = {m:strip_signs(d,positions,guide) for m,d in diagonals.items()}
        row["status"] = "PASS"
        rows.append(row)
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(dict(version=list(bpy.app.version), build=bpy.app.build_hash.decode(),
                    generator_sha256=sha256((ROOT/"z_bend.py").read_bytes()).hexdigest(),
                    tolerance=TOLERANCE, cases=rows), indent=2)+"\n")
    control = rows[-1]
    assert control["asset"] == "quad_panel_control" and control["unique_mirror_pairs"] == 5
    assert all(control["methods"][m]["verified_pairs"] == 5 for m in ("Symmetric","Symmetric Alternate"))
    assert control["methods"]["Beauty"]["mismatched_pairs"], "Missing negative control"
    signs = control["strip_signs"]["Symmetric Alternate"]
    assert all(a != b for a,b in zip(signs, signs[1:])), signs
    assert control["Symmetric versus Symmetric Alternate"]["different"] > 0
    if any(r["methods"][m]["mismatched_pairs"] for m in ("Symmetric","Symmetric Alternate") for r in rows):
        raise RuntimeError("An emitted diagonal differs from its unique geometric mirror")


if __name__ == "__main__":
    main(Path(sys.argv[sys.argv.index("--")+1]))
