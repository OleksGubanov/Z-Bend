from dataclasses import dataclass
import hashlib
import json
import random

@dataclass(frozen=True, order=True)
class Edge:
    edge_id: int
    a: int
    b: int
    @property
    def key(self):
        return tuple(sorted((self.a, self.b)))

@dataclass(frozen=True, order=True)
class Face:
    face_id: int
    vertices: tuple[int, ...]

@dataclass(frozen=True)
class Snapshot:
    revision: int
    vertices: tuple[int, ...]
    edges: tuple[Edge, ...]
    faces: tuple[Face, ...]

@dataclass(frozen=True)
class Delta:
    base_revision: int
    new_revision: int
    removed_vertices: tuple[int, ...]
    added_vertices: tuple[int, ...]
    removed_edges: tuple[Edge, ...]
    added_edges: tuple[Edge, ...]
    removed_faces: tuple[Face, ...]
    added_faces: tuple[Face, ...]
    before_witness: str
    after_witness: str

class DeltaRejected(ValueError):
    pass

def make_snapshot(revision, vertices, edges, faces):
    s = Snapshot(
        int(revision),
        tuple(sorted(vertices)),
        tuple(sorted(edges, key=lambda e: e.edge_id)),
        tuple(sorted(faces, key=lambda f: f.face_id)),
    )
    validate_snapshot(s)
    return s

def validate_snapshot(s):
    if len(set(s.vertices)) != len(s.vertices):
        raise DeltaRejected("duplicate vertex id")
    edge_ids = [e.edge_id for e in s.edges]
    face_ids = [f.face_id for f in s.faces]
    if len(set(edge_ids)) != len(edge_ids):
        raise DeltaRejected("duplicate edge id")
    if len(set(face_ids)) != len(face_ids):
        raise DeltaRejected("duplicate face id")
    vset = set(s.vertices)
    keys = []
    for e in s.edges:
        if e.a == e.b or e.a not in vset or e.b not in vset:
            raise DeltaRejected("invalid edge endpoints")
        keys.append(e.key)
    if len(set(keys)) != len(keys):
        raise DeltaRejected("duplicate edge key")
    edge_by_key = {e.key: e.edge_id for e in s.edges}
    for f in s.faces:
        if len(f.vertices) < 3:
            raise DeltaRejected("face has fewer than three vertices")
        if any(v not in vset for v in f.vertices):
            raise DeltaRejected("face references missing vertex")
        for a, b in zip(f.vertices, f.vertices[1:] + f.vertices[:1]):
            if a == b or tuple(sorted((a, b))) not in edge_by_key:
                raise DeltaRejected("face boundary lacks an edge")
    return True

def incidence_scan(s):
    validate_snapshot(s)
    edge_by_key = {e.key: e.edge_id for e in s.edges}
    out = {e.edge_id: {} for e in s.edges}  # includes loose edges
    for f in s.faces:
        for a, b in zip(f.vertices, f.vertices[1:] + f.vertices[:1]):
            eid = edge_by_key[tuple(sorted((a, b)))]
            out[eid][f.face_id] = out[eid].get(f.face_id, 0) + 1
    return {eid: tuple(sorted(counts.items())) for eid, counts in sorted(out.items())}

def witness(s):
    validate_snapshot(s)
    payload = {
        "domain": "ZBEND_D08_SNAPSHOT_V1",
        "revision": s.revision,
        "vertices": list(s.vertices),
        "edges": [[e.edge_id, e.a, e.b] for e in s.edges],
        "faces": [[f.face_id, list(f.vertices)] for f in s.faces],
        "incidence": [[eid, [[fid, count] for fid, count in refs]]
                      for eid, refs in incidence_scan(s).items()],
    }
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()

def derive_delta(before, after):
    validate_snapshot(before); validate_snapshot(after)
    if after.revision <= before.revision:
        raise DeltaRejected("non-monotonic revision")
    b_v, a_v = set(before.vertices), set(after.vertices)
    b_e = {e.edge_id: e for e in before.edges}
    a_e = {e.edge_id: e for e in after.edges}
    b_f = {f.face_id: f for f in before.faces}
    a_f = {f.face_id: f for f in after.faces}
    rem_v = tuple(sorted(b_v - a_v)); add_v = tuple(sorted(a_v - b_v))
    rem_e = tuple(sorted((e for i,e in b_e.items() if a_e.get(i) != e), key=lambda e:e.edge_id))
    add_e = tuple(sorted((e for i,e in a_e.items() if b_e.get(i) != e), key=lambda e:e.edge_id))
    rem_f = tuple(sorted((f for i,f in b_f.items() if a_f.get(i) != f), key=lambda f:f.face_id))
    add_f = tuple(sorted((f for i,f in a_f.items() if b_f.get(i) != f), key=lambda f:f.face_id))
    return Delta(before.revision, after.revision, rem_v, add_v, rem_e, add_e, rem_f, add_f,
                 witness(before), witness(after))

def apply_delta(before, delta, actual_after):
    # Require an independently supplied post-mutation snapshot; a self-reported
    # after-witness alone cannot establish delta completeness.
    if actual_after is None:
        raise DeltaRejected("independent actual_after snapshot required")
    validate_snapshot(before); validate_snapshot(actual_after)
    if delta.base_revision != before.revision or delta.new_revision != actual_after.revision:
        raise DeltaRejected("revision lease mismatch")
    if delta.new_revision <= delta.base_revision:
        raise DeltaRejected("non-monotonic revision")
    if delta.before_witness != witness(before):
        raise DeltaRejected("before witness mismatch")

    v = set(before.vertices)
    e = {x.edge_id: x for x in before.edges}
    f = {x.face_id: x for x in before.faces}

    def unique_ids(items, key, label):
        ids = [key(x) for x in items]
        if len(ids) != len(set(ids)):
            raise DeltaRejected(f"duplicate {label} delta record")

    unique_ids(delta.removed_edges, lambda x:x.edge_id, "removed edge")
    unique_ids(delta.added_edges, lambda x:x.edge_id, "added edge")
    unique_ids(delta.removed_faces, lambda x:x.face_id, "removed face")
    unique_ids(delta.added_faces, lambda x:x.face_id, "added face")
    if len(delta.removed_vertices) != len(set(delta.removed_vertices)) or len(delta.added_vertices) != len(set(delta.added_vertices)):
        raise DeltaRejected("duplicate vertex delta record")

    for face in delta.removed_faces:
        if f.get(face.face_id) != face:
            raise DeltaRejected("removed face record mismatch")
    for edge in delta.removed_edges:
        if e.get(edge.edge_id) != edge:
            raise DeltaRejected("removed edge record mismatch")
    for vid in delta.removed_vertices:
        if vid not in v:
            raise DeltaRejected("removed vertex missing")
    for face in delta.removed_faces:
        del f[face.face_id]
    for edge in delta.removed_edges:
        del e[edge.edge_id]
    for vid in delta.removed_vertices:
        v.remove(vid)

    for vid in delta.added_vertices:
        if vid in v:
            raise DeltaRejected("added vertex id already exists")
        v.add(vid)
    removed_eids = {x.edge_id for x in delta.removed_edges}
    for edge in delta.added_edges:
        if edge.edge_id in e and edge.edge_id not in removed_eids:
            raise DeltaRejected("added edge id collision")
        if edge.a not in v or edge.b not in v or edge.a == edge.b:
            raise DeltaRejected("added edge endpoint invalid")
        e[edge.edge_id] = edge
    removed_fids = {x.face_id for x in delta.removed_faces}
    for face in delta.added_faces:
        if face.face_id in f and face.face_id not in removed_fids:
            raise DeltaRejected("added face id collision")
        if any(vid not in v for vid in face.vertices):
            raise DeltaRejected("added face references missing vertex")
        f[face.face_id] = face

    predicted = make_snapshot(delta.new_revision, v, e.values(), f.values())
    # Exact record equality is stronger than an incidence-only comparison.
    if predicted != actual_after:
        raise DeltaRejected("delta does not reconstruct actual post-mutation snapshot")
    actual_witness = witness(actual_after)
    if delta.after_witness != actual_witness:
        raise DeltaRejected("after witness mismatch")
    return incidence_scan(predicted)

def replace_face_vertex(before, face_id, new_vertex_id, replace_index=-1):
    faces = {f.face_id: f for f in before.faces}
    old = faces[face_id]
    verts = list(old.vertices)
    idx = replace_index % len(verts)
    verts[idx] = new_vertex_id
    faces[face_id] = Face(face_id, tuple(verts))
    vertices = set(before.vertices); vertices.add(new_vertex_id)
    # Preserve edge IDs by endpoint key; allocate new IDs monotonically.
    old_by_key = {e.key:e for e in before.edges}
    used_keys = set()
    for f in faces.values():
        for a,b in zip(f.vertices, f.vertices[1:]+f.vertices[:1]):
            used_keys.add(tuple(sorted((a,b))))
    loose = [e for e in before.edges if not any(
        tuple(sorted((a,b))) == e.key
        for f in before.faces
        for a,b in zip(f.vertices, f.vertices[1:]+f.vertices[:1])
    )]
    new_edges = list(loose)
    next_id = max([e.edge_id for e in before.edges] + [0]) + 1
    for key in sorted(used_keys):
        if key in old_by_key:
            new_edges.append(old_by_key[key])
        else:
            new_edges.append(Edge(next_id, key[0], key[1])); next_id += 1
    return make_snapshot(before.revision+1, vertices, new_edges, faces.values())

def grid_snapshot(islands, revision=0):
    vertices=[]; edges=[]; faces=[]
    for i in range(islands):
        b=i*10
        tri=(b+1,b+2,b+3)
        vertices.extend(tri)
        faces.append(Face(i+1,tri))
        edges.extend([Edge(b+1,b+1,b+2),Edge(b+2,b+2,b+3),Edge(b+3,b+3,b+1)])
        # One loose edge per island tests that zero-incidence records survive.
        vertices.extend([b+4,b+5])
        edges.append(Edge(b+4,b+4,b+5))
    return make_snapshot(revision,vertices,edges,faces)

def make_nonmanifold_snapshot():
    # Three faces share edge (1,2); no manifold rejection is applied.
    vertices=tuple(range(1,6))
    edges=[Edge(1,1,2),Edge(2,2,3),Edge(3,3,1),Edge(4,2,4),Edge(5,4,1),Edge(6,2,5),Edge(7,5,1)]
    faces=[Face(1,(1,2,3)),Face(2,(1,2,4)),Face(3,(1,2,5))]
    return make_snapshot(0,vertices,edges,faces)

def mutate_edge_rebind(before, edge_id, new_endpoints):
    old={e.edge_id:e for e in before.edges}
    faces={f.face_id:f for f in before.faces}
    # Build an after snapshot with a stable edge ID rebound to another key;
    # replace every face using old edge by a simple triangle using new endpoints.
    old_edge=old[edge_id]
    old_faces=[f for f in faces.values() if any(
        tuple(sorted((a,b)))==old_edge.key
        for a,b in zip(f.vertices,f.vertices[1:]+f.vertices[:1])
    )]
    if not old_faces:
        raise ValueError("edge has no incident face")
    a,b=sorted(new_endpoints)
    # Use a fresh third vertex and replace each affected face boundary.
    new_vid=max(before.vertices)+1
    vertices=set(before.vertices)|{new_vid}
    for f in old_faces:
        faces[f.face_id]=Face(f.face_id,(a,b,new_vid))
    # Rebuild all edge keys while preserving unrelated IDs; rebind edge_id.
    key_to_edge={e.key:e for e in before.edges if e.edge_id!=edge_id}
    used=set()
    for f in faces.values():
        for x,y in zip(f.vertices,f.vertices[1:]+f.vertices[:1]):
            used.add(tuple(sorted((x,y))))
    # Preserve loose edges not used by faces.
    used_before={tuple(sorted((x,y))) for f in before.faces for x,y in zip(f.vertices,f.vertices[1:]+f.vertices[:1])}
    loose=[e for e in before.edges if e.key not in used_before and e.edge_id!=edge_id]
    new_edges=list(loose)
    next_id=max(e.edge_id for e in before.edges)+1
    for key in sorted(used):
        if key==tuple(sorted(new_endpoints)):
            new_edges.append(Edge(edge_id,key[0],key[1]))
        elif key in key_to_edge:
            new_edges.append(key_to_edge[key])
        else:
            new_edges.append(Edge(next_id,key[0],key[1])); next_id+=1
    return make_snapshot(before.revision+1,vertices,new_edges,faces.values())

def random_sequence(seed, islands, rounds):
    rng=random.Random(seed)
    current=grid_snapshot(islands)
    history=[]
    next_vertex=max(current.vertices)+1
    for r in range(rounds):
        face_id=rng.choice([f.face_id for f in current.faces])
        after=replace_face_vertex(current,face_id,next_vertex,replace_index=rng.randrange(3))
        d=derive_delta(current,after)
        got=apply_delta(current,d,after)
        expected=incidence_scan(after)
        assert got==expected
        history.append({"round":r+1,"before":witness(current),"after":witness(after),
                        "removed_faces":len(d.removed_faces),"added_faces":len(d.added_faces),
                        "removed_edges":len(d.removed_edges),"added_edges":len(d.added_edges)})
        current=after; next_vertex+=1
    return current, history
