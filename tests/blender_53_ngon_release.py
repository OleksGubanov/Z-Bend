"""Independent public mirrored polygon acceptance. Not a test of native modes alone."""
from collections import Counter
from hashlib import sha256
import json
import math
from pathlib import Path
import random
import sys
import traceback

import bpy
from mathutils import Vector
from mathutils.kdtree import KDTree

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"tests"),str(ROOT)]
import blender_53_architecture as qa
import z_bend as z


def fixture(n, concave, permutation):
    # Two opposite polygons on straight shoulders. All diagonals have
    # a valid reflected counterpart; simple concave/star polygons are included.
    half=[]
    for i in range(n):
        angle=2*math.pi*i/n
        radius=.14 if concave and i%2 else .34
        half.append((-1.16+radius*math.cos(angle),0.,radius*math.sin(angle)))
    points=half+[(-x,y,zz) for x,y,zz in half]
    faces=[tuple(range(n)),tuple(reversed(range(n,2*n)))]
    if permutation:
        rng=random.Random(17+n)
        order=list(range(2*n));rng.shuffle(order)
        inv={old:new for new,old in enumerate(order)}
        points=[points[i] for i in order]
        faces=[tuple(inv[i] for i in face[2:]+face[:2]) for face in faces[::-1]]
    m=bpy.data.meshes.new(f"Paired polygon {n}")
    m.from_pydata(points,[],faces)
    m.update()
    m.materials.append(bpy.data.materials.new(f"Pair {n}"))
    uv=m.uv_layers.new(name="Pair UV")
    for loop in m.loops:
        x,y,zz=m.vertices[loop.vertex_index].co
        uv.data[loop.index].uv=(x,zz)
    marker=m.attributes.new(qa.EDGE_MARKER,"INT","EDGE")
    marker.data.foreach_set("value",range(1,len(m.edges)+1))
    return m


def main(path):
    assert bpy.app.version==(5,3,0)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obj=bpy.data.objects.new("N-gon release fixture",fixture(5,False,False))
    bpy.context.scene.collection.objects.link(obj)
    mod,build=z.generate(obj)
    assert not build["errors"]
    ids=json.loads(mod.node_group["Z_Bend_public_socket_ids"])
    def settings(**values):
        for key,value in values.items():getattr(mod.properties.inputs,ids[key]).value=value
    rows=[]
    for n in (5,6,7,8):
        for concave in (False,True):
            for permuted in (False,True):
                data=fixture(n,concave,permuted);obj.data=data
                settings(angle=math.pi/2,length=(1.5,1.5),setback=(.2,.2),preview="Bent Guide",triangulate=False)
                guide=[Vector(p) for p in qa.evaluated(obj)["vertices"]]
                normal=((guide[1]-guide[0]).normalized()+(guide[-1]-guide[-2]).normalized()).normalized()
                origin=(guide[0]+guide[-1])*.5
                settings(preview="Result")
                bent=qa.evaluated(obj)
                # Test should exercise actual n-gons, not only quads made by prior slicing.
                assert sorted(map(len,bent["faces"]))==[n,n], (n,bent["faces"])
                positions=bent["vertices"]
                tree=KDTree(len(positions))
                for j,p in enumerate(positions):tree.insert(p,j)
                tree.balance()
                partner={}
                for i,p in enumerate(positions):
                    v=Vector(p)
                    choices=tree.find_range(v-2*normal.dot(v-origin)*normal,1e-5)
                    assert len(choices)==1,(i,choices)
                    partner[i]=choices[0][1]
                assert all(partner[partner[i]]==i and partner[i]!=i for i in partner)
                point_ids={p:i for i,p in enumerate(positions)}
                for method in ("Symmetric","Symmetric Alternate"):
                    row=dict(n=n,concave=concave,permuted=permuted,method=method)
                    try:
                        settings(triangulate=True,tri_method=method)
                        out=qa.evaluated(obj)
                        row["warnings"]=[w.message for w in mod.node_warnings]
                        assert not row["warnings"], row["warnings"]
                        assert Counter(out["vertices"])==Counter(positions)
                        assert len(out["faces"])==2*(n-2) and all(len(f)==3 for f in out["faces"])
                        tri={frozenset(point_ids[out["vertices"][i]] for i in f) for f in out["faces"]}
                        assert {frozenset(partner[i] for i in f) for f in tri}==tri,"Child triangle symmetry mismatch"
                        qa.payload_valid(qa.snapshot(data),out)
                        row["status"]="PASS"
                    except AssertionError:
                        row.update(status="FAIL",error=traceback.format_exc(limit=2))
                    rows.append(row)
                    print("ZB_NGON_RELEASE",json.dumps(row),flush=True)
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(dict(version=list(bpy.app.version),build=bpy.app.build_hash.decode(),
        generator_sha256=sha256(Path(z.__file__).read_bytes()).hexdigest(),cases=rows),indent=2)+"\n")
    failures=[r for r in rows if r["status"]!="PASS"]
    print("ZB_NGON_SUMMARY",len(rows)-len(failures),"/",len(rows),flush=True)
    if failures:raise RuntimeError("Unresolved mirrored polygons")


if __name__=="__main__":
    main(Path(sys.argv[sys.argv.index("--")+1]))
