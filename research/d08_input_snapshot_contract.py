"""Strict host-side validation for the immutable D08 input-object snapshot.

The snapshot schema is emitted by d08_blender53_native_witness.snapshot_mesh.
This module verifies the exact file bytes and the witness's internal canonical
hashes without importing Blender or changing geometry.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import Any, Mapping

class InputSnapshotError(ValueError):
    """Saved source-mesh snapshot is missing, unsafe, or internally inconsistent."""

def _canonical(value: Any) -> Any:
    if isinstance(value, (tuple, list)):
        return [_canonical(item) for item in value]
    if isinstance(value, dict):
        return {str(key): _canonical(item) for key, item in sorted(value.items(), key=lambda pair: str(pair[0]))}
    if isinstance(value, float):
        if not math.isfinite(value):
            raise InputSnapshotError("non-finite float")
        return value
    if isinstance(value, (str, int, bool)) or value is None:
        return value
    raise InputSnapshotError(f"unsupported canonical value type: {type(value).__name__}")

def canonical_digest(value: Any) -> str:
    payload = json.dumps(_canonical(value), sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()

def snapshot_file_bytes(snapshot: Mapping[str, Any]) -> bytes:
    try:
        return (json.dumps(snapshot, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise InputSnapshotError("snapshot is not strict JSON") from exc

def _sha(value: Any, label: str) -> str:
    if not isinstance(value, str) or len(value) != 64 or any(ch not in "0123456789abcdef" for ch in value):
        raise InputSnapshotError(f"{label} must be lowercase SHA-256")
    return value

def _count(value: Any, label: str) -> int:
    if not isinstance(value, int) or isinstance(value, bool) or value < 0:
        raise InputSnapshotError(f"{label} must be a non-negative integer")
    return value

def _finite_tree(value: Any, label: str) -> None:
    if isinstance(value, bool) or value is None or isinstance(value, str) or isinstance(value, int):
        return
    if isinstance(value, float):
        if not math.isfinite(value):
            raise InputSnapshotError(f"{label} contains a non-finite float")
        return
    if isinstance(value, (list, tuple)):
        for index, item in enumerate(value):
            _finite_tree(item, f"{label}[{index}]")
        return
    if isinstance(value, dict):
        for key, item in value.items():
            _finite_tree(item, f"{label}.{key}")
        return
    raise InputSnapshotError(f"{label} contains unsupported value {type(value).__name__}")

def validate_input_snapshot(snapshot: Mapping[str, Any]) -> dict[str, Any]:
    if not isinstance(snapshot, Mapping) or snapshot.get("schema_version") != 1:
        raise InputSnapshotError("unsupported input snapshot schema")
    counts = snapshot.get("counts")
    if not isinstance(counts, Mapping):
        raise InputSnapshotError("input snapshot counts missing")
    names = {"points": "vertices", "edges": "edges", "faces": "faces", "corners": "loops"}
    clean_counts = {key: _count(counts.get(key), f"counts.{key}") for key in names}
    arrays = {}
    for key, field in names.items():
        values = snapshot.get(field)
        if not isinstance(values, list) or len(values) != clean_counts[key]:
            raise InputSnapshotError(f"{field} count mismatch")
        arrays[key] = values
    identity = snapshot.get("identity")
    births = snapshot.get("birth_attributes")
    if identity != {"point": False, "edge": False, "face": False}:
        raise InputSnapshotError("source snapshot must use snapshot-local identity only")
    if births != {"point": False, "edge": False}:
        raise InputSnapshotError("source snapshot must not claim evaluated birth attributes")
    if snapshot.get("unsupported_attributes") != []:
        raise InputSnapshotError("source snapshot has unsupported user attributes")
    attrs = snapshot.get("attributes")
    if not isinstance(attrs, list):
        raise InputSnapshotError("source snapshot attributes missing")
    domain_counts = {"POINT": clean_counts["points"], "EDGE": clean_counts["edges"],
                     "FACE": clean_counts["faces"], "CORNER": clean_counts["corners"]}
    seen_names = set()
    for index, attr in enumerate(attrs):
        if not isinstance(attr, Mapping):
            raise InputSnapshotError(f"attribute[{index}] malformed")
        name, domain, data_type, values = attr.get("name"), attr.get("domain"), attr.get("data_type"), attr.get("values")
        if not isinstance(name, str) or not name or name in seen_names:
            raise InputSnapshotError("attribute names missing or duplicated")
        seen_names.add(name)
        if domain not in domain_counts or not isinstance(data_type, str) or not data_type:
            raise InputSnapshotError(f"attribute {name!r} domain/type invalid")
        if not isinstance(values, list) or len(values) != domain_counts[domain]:
            raise InputSnapshotError(f"attribute {name!r} value count mismatch")
        _finite_tree(values, f"attribute {name}")
    for i, vertex in enumerate(arrays["points"]):
        if not isinstance(vertex, Mapping) or vertex.get("index") != i or vertex.get("identity") != i:
            raise InputSnapshotError("source POINT indices must be dense and snapshot-local")
        if vertex.get("identity_is_stable") is not False or vertex.get("birth") is not None:
            raise InputSnapshotError("source POINT identity/birth scope is invalid")
        _finite_tree(vertex.get("co"), f"vertex[{i}].co")
        _finite_tree(vertex.get("normal"), f"vertex[{i}].normal")
    for i, edge in enumerate(arrays["edges"]):
        if not isinstance(edge, Mapping) or edge.get("index") != i or edge.get("identity") != i:
            raise InputSnapshotError("source EDGE indices must be dense and snapshot-local")
        if edge.get("identity_is_stable") is not False or edge.get("birth") is not None:
            raise InputSnapshotError("source EDGE identity/birth scope is invalid")
        ends = edge.get("vertices")
        if not isinstance(ends, list) or len(ends) != 2 or ends[0] == ends[1]:
            raise InputSnapshotError(f"edge[{i}] endpoints invalid")
        if any(not isinstance(x, int) or isinstance(x, bool) or x < 0 or x >= clean_counts["points"] for x in ends):
            raise InputSnapshotError(f"edge[{i}] endpoint out of range")
    for i, loop in enumerate(arrays["corners"]):
        if not isinstance(loop, Mapping) or loop.get("index") != i:
            raise InputSnapshotError("source CORNER indices must be dense")
        if not isinstance(loop.get("vertex"), int) or not 0 <= loop["vertex"] < clean_counts["points"]:
            raise InputSnapshotError(f"loop[{i}] vertex out of range")
        if not isinstance(loop.get("edge"), int) or not 0 <= loop["edge"] < clean_counts["edges"]:
            raise InputSnapshotError(f"loop[{i}] edge out of range")
    for i, face in enumerate(arrays["faces"]):
        if not isinstance(face, Mapping) or face.get("index") != i or face.get("identity") != i:
            raise InputSnapshotError("source FACE indices must be dense and snapshot-local")
        if face.get("identity_is_stable") is not False:
            raise InputSnapshotError("source FACE identity scope is invalid")
        if not isinstance(face.get("vertices"), list) or not isinstance(face.get("edges"), list) or not isinstance(face.get("loops"), list):
            raise InputSnapshotError(f"face[{i}] topology records malformed")
        if len(face["vertices"]) != len(face["edges"]) or len(face["vertices"]) != len(face["loops"]):
            raise InputSnapshotError(f"face[{i}] loop arity mismatch")
        if any(not isinstance(v, int) or v < 0 or v >= clean_counts["points"] for v in face["vertices"]):
            raise InputSnapshotError(f"face[{i}] vertex out of range")
        if any(not isinstance(e, int) or e < 0 or e >= clean_counts["edges"] for e in face["edges"]):
            raise InputSnapshotError(f"face[{i}] edge out of range")
        if any(not isinstance(loop, int) or loop < 0 or loop >= clean_counts["corners"] for loop in face["loops"]):
            raise InputSnapshotError(f"face[{i}] loop out of range")
    uv_layers = snapshot.get("uv_layers")
    materials = snapshot.get("materials")
    if not isinstance(uv_layers, list) or not isinstance(materials, list):
        raise InputSnapshotError("source UV/material payload missing")
    _finite_tree(uv_layers, "uv_layers")
    _finite_tree(materials, "materials")
    if "matrix_world" not in snapshot:
        raise InputSnapshotError("source snapshot matrix_world is required")
    if "matrix_world" in snapshot:
        matrix = snapshot["matrix_world"]
        if not isinstance(matrix, list) or len(matrix) != 4 or any(not isinstance(row, list) or len(row) != 4 for row in matrix):
            raise InputSnapshotError("matrix_world must be a 4x4 matrix")
        _finite_tree(matrix, "matrix_world")
    topology = {
        "point_ids": [int(v["identity"]) for v in arrays["points"]],
        "edge_ids_endpoints": [(int(e["identity"]), tuple(e["vertices"])) for e in arrays["edges"]],
        "face_ids_loops": [(int(f["identity"]), tuple(f["vertices"]), tuple(f["edges"])) for f in arrays["faces"]],
        "loop_links": [(int(x["vertex"]), int(x["edge"])) for x in arrays["corners"]],
    }
    geometry = {
        "points": [(v["co"], v["normal"]) for v in arrays["points"]],
        "faces": [f.get("normal") for f in arrays["faces"]],
        "corners": [x.get("normal") for x in arrays["corners"]],
    }
    payload = {"uv_layers": uv_layers, "materials": materials, "attributes": attrs}
    for key, value in (("topology_sha256", topology), ("geometry_sha256", geometry), ("payload_sha256", payload)):
        if canonical_digest(value) != _sha(snapshot.get(key), key):
            raise InputSnapshotError(f"{key} does not match source snapshot payload")
    snapshot_sha = _sha(snapshot.get("snapshot_sha256"), "snapshot_sha256")
    body = dict(snapshot)
    body.pop("snapshot_sha256", None)
    if canonical_digest(body) != snapshot_sha:
        raise InputSnapshotError("input snapshot canonical digest mismatch")
    return {
        "snapshot_sha256": snapshot_sha,
        "counts": clean_counts,
        "attribute_count": len(attrs),
        "uv_layer_count": len(uv_layers),
        "material_slot_count": len(materials),
        "has_matrix_world": "matrix_world" in snapshot,
    }

def validate_input_snapshot_file(path: Path, *, expected_file_sha256: str | None = None,
                                 expected_snapshot_sha256: str | None = None) -> dict[str, Any]:
    path = Path(path)
    if path.is_symlink() or not path.is_file():
        raise InputSnapshotError("input snapshot file missing or unsafe")
    raw = path.read_bytes()
    file_sha = hashlib.sha256(raw).hexdigest()
    if expected_file_sha256 is not None and file_sha != _sha(expected_file_sha256, "expected file SHA-256"):
        raise InputSnapshotError("input snapshot file SHA-256 mismatch")
    def reject_constant(value: str):
        raise InputSnapshotError(f"non-standard JSON constant: {value}")
    try:
        snapshot = json.loads(raw.decode("utf-8"), parse_constant=reject_constant)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise InputSnapshotError("input snapshot is not valid UTF-8 JSON") from exc
    result = validate_input_snapshot(snapshot)
    if expected_snapshot_sha256 is not None and result["snapshot_sha256"] != _sha(expected_snapshot_sha256, "expected snapshot SHA-256"):
        raise InputSnapshotError("input snapshot canonical SHA-256 mismatch")
    result["file_sha256"] = file_sha
    return result
