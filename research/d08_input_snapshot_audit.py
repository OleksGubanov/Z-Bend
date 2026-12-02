"""Host-only verifier for the D08 original-input snapshot sidecar."""
from __future__ import annotations
import argparse, hashlib, json, math, re
from pathlib import Path
from typing import Mapping
from research.d08_birth_pair_contract import BASELINE_COMMIT, BASELINE_SOURCE_SHA256, BLENDER_BUILD, BLENDER_VERSION, PairContractError, validate_manifest

HEX64 = re.compile(r"^[0-9a-f]{64}$")
DOMAINS = {"POINT": "points", "EDGE": "edges", "FACE": "faces", "CORNER": "corners"}
class AuditError(ValueError): pass

def canonical(value):
    def clean(v):
        if isinstance(v, (list, tuple)): return [clean(x) for x in v]
        if isinstance(v, dict): return {str(k): clean(x) for k, x in sorted(v.items(), key=lambda p: str(p[0]))}
        if isinstance(v, float) and not math.isfinite(v): raise AuditError("non-finite float")
        if isinstance(v, (str, int, float, bool)) or v is None: return v
        raise AuditError(f"unsupported value type: {type(v).__name__}")
    raw = json.dumps(clean(value), sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(raw.encode()).hexdigest()

def file_sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""): h.update(chunk)
    return h.hexdigest()

def read_json(path):
    try: value = json.loads(Path(path).read_text(encoding="utf-8"), parse_constant=lambda x: (_ for _ in ()).throw(AuditError(f"invalid JSON constant: {x}")))
    except (UnicodeDecodeError, json.JSONDecodeError) as e: raise AuditError(f"invalid JSON: {Path(path).name}") from e
    if not isinstance(value, dict): raise AuditError(f"JSON object required: {Path(path).name}")
    return value

def safe_file(root, name):
    if not isinstance(name, str) or Path(name).name != name or "/" in name or "\\" in name: raise AuditError("unsafe artifact filename")
    p = root / name
    if p.is_symlink() or not p.is_file() or p.resolve().parent != root.resolve(): raise AuditError(f"missing/unsafe artifact: {name}")
    return p

def validate_snapshot(s):
    if s.get("schema_version") != 1: raise AuditError("unsupported snapshot schema")
    c = s.get("counts")
    if not isinstance(c, dict): raise AuditError("snapshot counts missing")
    for k in ("points", "edges", "faces", "corners"):
        if not isinstance(c.get(k), int) or isinstance(c.get(k), bool) or c[k] < 0: raise AuditError(f"invalid count: {k}")
    v, e, f, loops = (s.get(k) for k in ("vertices", "edges", "faces", "loops"))
    if not all(isinstance(x, list) for x in (v, e, f, loops)): raise AuditError("topology arrays missing")
    if [len(v), len(e), len(f), len(loops)] != [c["points"], c["edges"], c["faces"], c["corners"]]: raise AuditError("array/count mismatch")
    for key, rows in (("vertices", v), ("edges", e), ("faces", f), ("loops", loops)):
        if any(not isinstance(x, dict) or x.get("index") != i for i, x in enumerate(rows)): raise AuditError(f"invalid local indices: {key}")
    for i, edge in enumerate(e):
        ends = edge.get("vertices")
        if not isinstance(ends, list) or len(ends) != 2 or any(not isinstance(x, int) or x < 0 or x >= len(v) for x in ends): raise AuditError(f"invalid edge endpoints: {i}")
    attrs = s.get("attributes")
    if not isinstance(attrs, list): raise AuditError("attributes missing")
    for a in attrs:
        domain = a.get("domain") if isinstance(a, dict) else None
        values = a.get("values") if isinstance(a, dict) else None
        if domain not in DOMAINS or not isinstance(values, list) or len(values) != c[DOMAINS[domain]]: raise AuditError("attribute domain/count mismatch")
    m = s.get("matrix_world")
    if not isinstance(m, list) or len(m) != 4 or any(not isinstance(row, list) or len(row) != 4 for row in m): raise AuditError("matrix_world must be 4x4")
    topology = {"point_ids": [int(x["identity"]) for x in v], "edge_ids_endpoints": [(int(x["identity"]), tuple(x["vertices"])) for x in e], "face_ids_loops": [(int(x["identity"]), tuple(x["vertices"]), tuple(x["edges"])) for x in f], "loop_links": [(int(x["vertex"]), int(x["edge"])) for x in loops]}
    geometry = {"points": [(x["co"], x.get("normal")) for x in v], "faces": [x.get("normal") for x in f], "corners": [x.get("normal") for x in loops]}
    payload = {"uv_layers": s.get("uv_layers"), "materials": s.get("materials"), "attributes": attrs}
    for key, expected in (("topology_sha256", canonical(topology)), ("geometry_sha256", canonical(geometry)), ("payload_sha256", canonical(payload))):
        if s.get(key) != expected: raise AuditError(f"{key} mismatch")
    body = dict(s); stored = body.pop("snapshot_sha256", None)
    if not isinstance(stored, str) or not HEX64.fullmatch(stored) or canonical(body) != stored: raise AuditError("snapshot_sha256 mismatch")
    return stored

def verify(manifest_path, out_dir, source_path, blend_path):
    manifest_path, out_dir, source_path, blend_path = map(Path, (manifest_path, out_dir, source_path, blend_path))
    for p in (manifest_path, source_path, blend_path):
        if p.is_symlink() or not p.is_file(): raise AuditError(f"missing/unsafe input file: {p.name}")
    if file_sha(source_path) != BASELINE_SOURCE_SHA256: raise AuditError("source is not exact frozen 0.1.0 z_bend.py")
    if out_dir.is_symlink() or not out_dir.is_dir(): raise AuditError("output directory missing or unsafe")
    mb = manifest_path.read_bytes(); manifest = read_json(manifest_path); norm = validate_manifest(manifest)
    msha, bsha = hashlib.sha256(mb).hexdigest(), file_sha(blend_path)
    snap_path = safe_file(out_dir, "input_object.snapshot.json")
    report = read_json(safe_file(out_dir, "input_object.report.json"))
    summary = read_json(safe_file(out_dir, "pair_summary.json"))
    snap = read_json(snap_path); ssha = validate_snapshot(snap); fsha = file_sha(snap_path)
    runtime = {"version": BLENDER_VERSION, "build_hash": BLENDER_BUILD}
    meta = {"schema_version": 1, "baseline_commit": BASELINE_COMMIT, "baseline_source_sha256": BASELINE_SOURCE_SHA256, "fixture_id": norm["fixture_id"], "fixture_manifest_sha256": msha, "blend_sha256": bsha, "input_object_snapshot_sha256": ssha, "input_snapshot_file_sha256": fsha, "snapshot_file": "input_object.snapshot.json", "runtime": runtime}
    if any(report.get(k) != v for k, v in meta.items()): raise AuditError("input snapshot report metadata mismatch")
    if report.get("object_count") != 4 or report.get("status") != "INPUT_SNAPSHOT_CAPTURED" or report.get("scope") != "ORIGINAL_MESH_AND_OBJECT_TRANSFORM_BEFORE_PROBE_MODIFIER": raise AuditError("input snapshot report status/scope mismatch")
    objects = report.get("objects")
    if not isinstance(objects, list) or len(objects) != 4: raise AuditError("four input objects required")
    for item, probe in zip(objects, norm["probes"]):
        if not isinstance(item, dict) or item.get("object") != probe["object"] or item.get("modifier") != probe["modifier"] or item.get("snapshot_sha256") != ssha or item.get("counts") != snap.get("counts"): raise AuditError("probe object input snapshots are not identical or manifest-paired")
    smeta = {"schema_version": 1, "baseline_commit": BASELINE_COMMIT, "baseline_source_sha256": BASELINE_SOURCE_SHA256, "fixture_id": norm["fixture_id"], "fixture_manifest_sha256": msha, "blend_sha256": bsha, "input_object_snapshot_sha256": ssha, "runtime": runtime, "probe_count": 4, "stage_deltas_are_aggregate_only": True, "seam_policy": "UNRESOLVED_OWNER_DECISION", "cross_snapshot_edge_rebind": {"status": "NOT_COMPARABLE", "reason": "0.1.0 D08 does not store persistent POINT/EDGE identity attributes"}}
    if any(summary.get(k) != v for k, v in smeta.items()): raise AuditError("pair summary metadata mismatch")
    expected = {(p["profile"], p["stage"], p["object"], p["modifier"]) for p in norm["probes"]}
    got = {(p.get("profile"), p.get("stage"), p.get("object"), p.get("modifier")) for p in summary.get("probes", []) if isinstance(p, dict)}
    if got != expected: raise AuditError("pair summary probes do not match manifest")
    for p in norm["probes"]:
        name = f"{p['profile']}__{p['stage']}.report.json"; r = read_json(safe_file(out_dir, name))
        fields = {"baseline_commit": BASELINE_COMMIT, "baseline_source_sha256": BASELINE_SOURCE_SHA256, "fixture_id": norm["fixture_id"], "fixture_manifest_sha256": msha, "blend_sha256": bsha, "input_object_snapshot_sha256": ssha, "runtime": runtime, "object": p["object"], "modifier": p["modifier"], "profile": p["profile"], "stage": p["stage"], "identity_scope": "snapshot-local-index", "cross_snapshot_edge_rebind_comparable": False}
        if any(r.get(k) != v for k, v in fields.items()): raise AuditError(f"paired report mismatch: {name}")
        if not isinstance(r.get("snapshot_sha256"), str) or not HEX64.fullmatch(r["snapshot_sha256"]): raise AuditError(f"bad output snapshot digest: {name}")
    return {"status": "INPUT_PROVENANCE_PASS", "native_geometry_status": "NOT_EVALUATED_BY_HOST_AUDITOR", "input_objects": 4, "pair_reports": 4, "input_object_snapshot_sha256": ssha, "input_snapshot_file_sha256": fsha, "cross_snapshot_point_edge_identity": "NOT_COMPARABLE", "seam_policy": "UNRESOLVED_OWNER_DECISION"}

def main(argv=None):
    p = argparse.ArgumentParser(description="Host-only D08 input snapshot provenance audit")
    p.add_argument("--manifest", required=True, type=Path); p.add_argument("--out-dir", required=True, type=Path); p.add_argument("--source", required=True, type=Path); p.add_argument("--blend", required=True, type=Path); p.add_argument("--report", type=Path)
    a = p.parse_args(argv); result = json.dumps(verify(a.manifest, a.out_dir, a.source, a.blend), sort_keys=True, indent=2) + "\n"
    if a.report: a.report.write_text(result, encoding="utf-8")
    else: print(result, end="")
    return 0
if __name__ == "__main__":
    try: raise SystemExit(main())
    except (AuditError, PairContractError, OSError) as e: print(f"D08_INPUT_SNAPSHOT_AUDIT_FAIL: {e}"); raise SystemExit(17)
