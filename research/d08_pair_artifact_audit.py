"""Host-only integrity verifier for the four D08 paired probe snapshots."""
from __future__ import annotations
import argparse, hashlib, json, math, re
from pathlib import Path

BASELINE_COMMIT = "367aacffa24b4267b82b87262c35d538a687687f"
BASELINE_SOURCE_SHA256 = "6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5"
BLENDER_VERSION, BLENDER_BUILD = "5.3.0", "02f0899d78e3"
HEX64 = re.compile(r"^[0-9a-f]{64}$")
PROFILES = {
    "slice": ("Z_Bend_SliceBirth", "Z_Bend_SliceBirthX", "Z_Bend_EdgeBirth"),
    "planar_support": ("Z_Bend_SupportBirth", "Z_Bend_SupportBirthStation", "Z_Bend_EdgeBirth"),
}

class AuditError(ValueError):
    pass

def digest(value):
    def clean(v):
        if isinstance(v, (list, tuple)): return [clean(x) for x in v]
        if isinstance(v, dict): return {str(k): clean(x) for k, x in sorted(v.items(), key=lambda p: str(p[0]))}
        if isinstance(v, float) and not math.isfinite(v): raise AuditError("non-finite float")
        if isinstance(v, (str, int, float, bool)) or v is None: return v
        raise AuditError(f"unsupported value type: {type(v).__name__}")
    raw = json.dumps(clean(value), sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(raw.encode()).hexdigest()

def file_hash(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""): h.update(block)
    return h.hexdigest()

def read_json(path):
    p = Path(path)
    if p.is_symlink() or not p.is_file(): raise AuditError(f"missing/non-regular file: {p.name}")
    def bad_constant(v): raise AuditError(f"non-standard JSON constant: {v}")
    try: value = json.loads(p.read_text(encoding="utf-8"), parse_constant=bad_constant)
    except (UnicodeDecodeError, json.JSONDecodeError) as e: raise AuditError(f"invalid JSON: {p.name}") from e
    if not isinstance(value, dict): raise AuditError(f"JSON object required: {p.name}")
    return value

def require_sha(v, label):
    if not isinstance(v, str) or not HEX64.fullmatch(v): raise AuditError(f"invalid SHA-256: {label}")
    return v

def child(root, name, suffix):
    if not isinstance(name, str) or Path(name).name != name or "/" in name or "\\" in name or not name.endswith(suffix):
        raise AuditError("unsafe artifact filename")
    p = root / name
    if p.is_symlink() or not p.is_file() or p.resolve().parent != root.resolve(): raise AuditError(f"missing/unsafe artifact: {name}")
    return p

def validate_snapshot(s, profile):
    if s.get("schema_version") != 1: raise AuditError("snapshot schema mismatch")
    c = s.get("counts")
    arrays = {"points": s.get("vertices"), "edges": s.get("edges"), "faces": s.get("faces"), "corners": s.get("loops")}
    if not isinstance(c, dict): raise AuditError("snapshot counts missing")
    for k, a in arrays.items():
        if not isinstance(c.get(k), int) or isinstance(c[k], bool) or c[k] < 0 or not isinstance(a, list) or len(a) != c[k]:
            raise AuditError(f"snapshot count mismatch: {k}")
    if s.get("identity") != {"point": False, "edge": False, "face": False}: raise AuditError("expected snapshot-local identity only")
    if s.get("birth_attributes") != {"point": True, "edge": True}: raise AuditError("POINT/EDGE birth payload missing")
    attrs = s.get("attributes")
    if not isinstance(attrs, list): raise AuditError("generic attributes missing")
    amap = {}
    domain_counts = {"POINT": c["points"], "EDGE": c["edges"], "FACE": c["faces"], "CORNER": c["corners"]}
    for a in attrs:
        if not isinstance(a, dict) or not isinstance(a.get("name"), str) or a["name"] in amap: raise AuditError("duplicate/malformed attribute")
        if a.get("domain") not in domain_counts or not isinstance(a.get("data_type"), str): raise AuditError("attribute domain/type invalid")
        if not isinstance(a.get("values"), list) or len(a["values"]) != domain_counts[a["domain"]]: raise AuditError("attribute value count invalid")
        amap[a["name"]] = a
    pb, station, eb = PROFILES[profile]
    specs = ((pb, "POINT", {"INT", "INT8"}, c["points"]), (station, "POINT", {"FLOAT"}, c["points"]), (eb, "EDGE", {"INT", "INT8"}, c["edges"]))
    for name, domain, types, n in specs:
        a = amap.get(name)
        if a is None or a["domain"] != domain or a["data_type"] not in types or len(a["values"]) != n: raise AuditError(f"birth schema mismatch: {name}")
    if s.get("unsupported_attributes") != []: raise AuditError("strict attribute capture was incomplete")
    pvals, svals, evals = amap[pb]["values"], amap[station]["values"], amap[eb]["values"]
    incident = {i: [] for i in range(c["points"])}
    for i, v in enumerate(arrays["points"]):
        if v.get("index") != i or v.get("identity") != i or v.get("identity_is_stable") is not False: raise AuditError("POINT index is not snapshot-local/dense")
        if not isinstance(v.get("birth"), int) or isinstance(v["birth"], bool) or v["birth"] != pvals[i]: raise AuditError("POINT birth mismatch")
        if isinstance(svals[i], bool) or not isinstance(svals[i], (int, float)) or not math.isfinite(float(svals[i])): raise AuditError("station is not finite")
    for i, e in enumerate(arrays["edges"]):
        if e.get("index") != i or e.get("identity") != i or e.get("identity_is_stable") is not False: raise AuditError("EDGE index is not snapshot-local/dense")
        if not isinstance(e.get("birth"), int) or isinstance(e["birth"], bool) or e["birth"] != evals[i]: raise AuditError("EDGE birth mismatch")
        ends = e.get("vertices")
        if not isinstance(ends, list) or len(ends) != 2 or ends[0] == ends[1] or any(not isinstance(x, int) or isinstance(x, bool) or x not in incident for x in ends): raise AuditError("EDGE endpoints invalid")
        for x in ends: incident[x].append((i, evals[i]))
    accepted, rejected = [], []
    for i, v in enumerate(arrays["points"]):
        birth = pvals[i]
        if birth <= 0: continue
        around = incident[i]
        rec = {"point_key": i, "birth_id": birth, "station": float(svals[i]), "edge_keys": sorted(k for k, _ in around)}
        if len(around) == 2 and all(b == birth for _, b in around): accepted.append(rec)
        else:
            rec["rejection"] = "incident_edge_count" if len(around) != 2 else "edge_birth_mismatch"
            rejected.append(rec)
    cert = {"profile": profile, "identity_scope": "snapshot-local-index", "cross_snapshot_edge_rebind_comparable": False,
            "accepted": accepted, "rejected": rejected, "accepted_count": len(accepted), "rejected_count": len(rejected)}
    topo = {"point_ids": [int(v["identity"]) for v in arrays["points"]],
            "edge_ids_endpoints": [(int(e["identity"]), tuple(e["vertices"])) for e in arrays["edges"]],
            "face_ids_loops": [(int(f["identity"]), tuple(f["vertices"]), tuple(f["edges"])) for f in arrays["faces"]],
            "loop_links": [(int(x["vertex"]), int(x["edge"])) for x in arrays["corners"]]}
    geom = {"points": [(v["co"], v["normal"]) for v in arrays["points"]], "faces": [f["normal"] for f in arrays["faces"]], "corners": [x["normal"] for x in arrays["corners"]]}
    payload = {"uv_layers": s.get("uv_layers"), "materials": s.get("materials"), "attributes": attrs and s["attributes"]}
    for key, value in (("topology_sha256", topo), ("geometry_sha256", geom), ("payload_sha256", payload)):
        if digest(value) != require_sha(s.get(key), key): raise AuditError(f"internal {key} mismatch")
    return c, cert

def verify(manifest_path, out_dir, source_path, blend_path):
    manifest = read_json(manifest_path); root = Path(out_dir)
    if root.is_symlink() or not root.is_dir(): raise AuditError("evidence directory missing/unsafe")
    for label, path in (("source", Path(source_path)), ("blend", Path(blend_path))):
        if path.is_symlink() or not path.is_file(): raise AuditError(f"{label} file missing/unsafe")
    root = root.resolve(); msha = file_hash(Path(manifest_path)); ssha = file_hash(Path(source_path)); bsha = file_hash(Path(blend_path))
    if ssha != BASELINE_SOURCE_SHA256: raise AuditError("source is not exact frozen 0.1.0")
    if manifest.get("schema_version") != 1 or manifest.get("baseline_commit") != BASELINE_COMMIT or manifest.get("baseline_source_sha256") != ssha: raise AuditError("manifest baseline mismatch")
    fixture = manifest.get("fixture_id"); probes = manifest.get("probes")
    expected = {(p, s) for p in PROFILES for s in ("boolean", "post_cleanup")}
    if not isinstance(fixture, str) or not fixture or not isinstance(probes, list) or len(probes) != 4: raise AuditError("manifest incomplete")
    normalized, seen, objects = [], set(), set()
    for p in probes:
        pair = (p.get("profile"), p.get("stage")) if isinstance(p, dict) else None
        if pair not in expected or pair in seen or not isinstance(p.get("object"), str) or not p["object"] or p["object"] in objects or not isinstance(p.get("modifier"), str) or not p["modifier"]: raise AuditError("manifest probe invalid/duplicate")
        seen.add(pair); objects.add(p["object"]); normalized.append(p)
    if seen != expected: raise AuditError("manifest profile/stage coverage incomplete")
    normalized.sort(key=lambda x: (x["profile"], x["stage"]))
    summary = read_json(child(root, "pair_summary.json", ".json")); runtime = summary.get("runtime")
    if summary.get("schema_version") != 1 or summary.get("baseline_commit") != BASELINE_COMMIT or summary.get("baseline_source_sha256") != ssha or summary.get("fixture_id") != fixture or summary.get("fixture_manifest_sha256") != msha or summary.get("blend_sha256") != bsha: raise AuditError("pair summary baseline/fixture hashes mismatch")
    input_sha = require_sha(summary.get("input_object_snapshot_sha256"), "input snapshot hash")
    if not isinstance(runtime, dict) or runtime.get("version") != BLENDER_VERSION or BLENDER_BUILD not in str(runtime.get("build_hash")): raise AuditError("pair summary runtime mismatch")
    if summary.get("probe_count") != 4 or summary.get("stage_deltas_are_aggregate_only") is not True or summary.get("seam_policy") != "UNRESOLVED_OWNER_DECISION": raise AuditError("pair summary scope/policy mismatch")
    if summary.get("cross_snapshot_edge_rebind") != {"status":"NOT_COMPARABLE", "reason":"0.1.0 D08 does not store persistent POINT/EDGE identity attributes"}: raise AuditError("cross-snapshot identity overclaim")
    if summary.get("probe_blend_path") and Path(summary["probe_blend_path"]).resolve() != Path(blend_path).resolve(): raise AuditError(".blend path mismatch")
    if summary.get("source_path") and Path(summary["source_path"]).resolve() != Path(source_path).resolve(): raise AuditError("source path mismatch")
    out, seen_files = [], set()
    for p in normalized:
        profile, stage = p["profile"], p["stage"]; stem = f"{profile}__{stage}"
        report = read_json(child(root, stem + ".report.json", ".report.json")); snap_name = stem + ".snapshot.json"
        if report.get("snapshot_file") != snap_name or snap_name in seen_files: raise AuditError("report snapshot path mismatch")
        seen_files.add(snap_name); snap = read_json(child(root, snap_name, ".snapshot.json"))
        if report.get("schema_version") != 1: raise AuditError("probe report schema mismatch")
        for k, v in (("baseline_commit", BASELINE_COMMIT), ("baseline_source_sha256", ssha), ("fixture_id", fixture), ("fixture_manifest_sha256", msha), ("blend_sha256", bsha), ("input_object_snapshot_sha256", input_sha), ("object", p["object"]), ("modifier", p["modifier"]), ("profile", profile), ("stage", stage)):
            if report.get(k) != v: raise AuditError(f"report metadata mismatch: {k}")
        if report.get("runtime") != runtime: raise AuditError("report runtime mismatch")
        sh = require_sha(snap.get("snapshot_sha256"), "snapshot hash")
        body = dict(snap); body.pop("snapshot_sha256", None)
        if digest(body) != sh or report.get("snapshot_sha256") != sh: raise AuditError("snapshot digest/report mismatch")
        counts, cert = validate_snapshot(snap, profile)
        if report.get("counts") != counts or report.get("identity_scope") != "snapshot-local-index" or report.get("cross_snapshot_edge_rebind_comparable") is not False or report.get("birth_certificate") != cert: raise AuditError("report certificate/counts mismatch")
        out.append({"profile":profile,"stage":stage,"object":p["object"],"modifier":p["modifier"],"snapshot_file":snap_name,"snapshot_sha256":sh,"counts":counts,"accepted_candidates":cert["accepted_count"],"rejected_candidates":cert["rejected_count"],"identity_scope":"snapshot-local-index"})
    out.sort(key=lambda x:(x["profile"],x["stage"]))
    if len(seen_files) != 4 or summary.get("probes") != out: raise AuditError("summary probe records mismatch")
    by = {(x["profile"],x["stage"]):x for x in out}; deltas = {}
    for profile in PROFILES:
        a,b = by[(profile,"boolean")],by[(profile,"post_cleanup")]
        deltas[profile] = {"accepted_candidate_count_delta":b["accepted_candidates"]-a["accepted_candidates"],"rejected_candidate_count_delta":b["rejected_candidates"]-a["rejected_candidates"],"point_count_delta":b["counts"]["points"]-a["counts"]["points"],"edge_count_delta":b["counts"]["edges"]-a["counts"]["edges"],"face_count_delta":b["counts"]["faces"]-a["counts"]["faces"],"corner_count_delta":b["counts"]["corners"]-a["counts"]["corners"]}
    if summary.get("stage_deltas") != deltas: raise AuditError("stage deltas mismatch")
    return {"status":"ARTIFACT_INTEGRITY_PASS","native_geometry_status":"NOT_EVALUATED_BY_HOST_AUDITOR","baseline_commit":BASELINE_COMMIT,"baseline_source_sha256":ssha,"fixture_manifest_sha256":msha,"blend_sha256":bsha,"input_object_snapshot_sha256":input_sha,"input_hash_scope":"consistent_only_not_recomputed_no_input_snapshot_file","verified_snapshots":4,"recomputed_birth_certificates":4,"cross_snapshot_edge_rebind":"NOT_COMPARABLE","seam_policy":"UNRESOLVED_OWNER_DECISION"}

def main(argv=None):
    ap=argparse.ArgumentParser(description="Verify D08 paired probe artifacts without Blender")
    for name in ("manifest","out-dir","source","blend"): ap.add_argument("--"+name,required=True,type=Path)
    ap.add_argument("--report",type=Path); a=ap.parse_args(argv)
    result=verify(a.manifest,a.out_dir,a.source,a.blend); text=json.dumps(result,sort_keys=True,indent=2)+"\n"
    if a.report: a.report.write_text(text,encoding="utf-8")
    else: print(text,end="")
    return 0

if __name__ == "__main__":
    try: raise SystemExit(main())
    except (AuditError,OSError) as exc:
        print(f"D08_PAIR_AUDIT_FAIL: {exc}"); raise SystemExit(17)
