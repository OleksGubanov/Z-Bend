"""Read-only evaluated-mesh witness adapter for isolated Z-Bend D08 probes.

This module is intentionally importable in CPython: bpy is imported only by
capture_evaluated_object(). It never edits an object, mesh, modifier, or node
tree. A probe object must expose the desired stage as the output of its final
Geometry Nodes modifier. The adapter does not infer or rewire internal stages.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping, Sequence

SCHEMA_VERSION = 1
_INTEGER_TYPES = {"INT", "INT8"}
_ATTRIBUTE_FIELDS = {
    "FLOAT": "value", "INT": "value", "INT8": "value", "BOOLEAN": "value",
    "FLOAT_VECTOR": "vector", "FLOAT2": "vector",
    "FLOAT_COLOR": "color", "BYTE_COLOR": "color",
}
_DOMAIN_COUNTS = {"POINT": "vertices", "EDGE": "edges", "FACE": "polygons", "CORNER": "loops"}


class WitnessError(RuntimeError):
    """The evaluated mesh cannot provide a complete, trustworthy witness."""


@dataclass(frozen=True)
class WitnessConfig:
    point_identity_attribute: str | None = None
    edge_identity_attribute: str | None = None
    face_identity_attribute: str | None = None
    point_birth_attribute: str | None = None
    edge_birth_attribute: str | None = None
    strict_all_attributes: bool = True
    strict_normals: bool = True


def _finite_number(value: Any, label: str) -> float:
    result = float(value)
    if not math.isfinite(result):
        raise WitnessError(f"non-finite numeric value in {label}")
    return result


def _vector(value: Any, label: str) -> tuple[float, ...]:
    try:
        result = tuple(_finite_number(component, label) for component in value)
    except TypeError as exc:
        raise WitnessError(f"{label} is not iterable") from exc
    if not result:
        raise WitnessError(f"{label} is empty")
    return result


def _canonical(value: Any) -> Any:
    if isinstance(value, (tuple, list)):
        return [_canonical(v) for v in value]
    if isinstance(value, dict):
        return {str(k): _canonical(v) for k, v in sorted(value.items(), key=lambda item: str(item[0]))}
    if isinstance(value, float):
        if not math.isfinite(value):
            raise WitnessError("non-finite float cannot be hashed")
        return value
    if isinstance(value, (str, int, bool)) or value is None:
        return value
    raise WitnessError(f"unsupported canonical value type: {type(value).__name__}")


def canonical_digest(value: Any) -> str:
    payload = json.dumps(_canonical(value), sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _attribute_map(mesh: Any) -> dict[str, Any]:
    attrs = getattr(mesh, "attributes", None)
    if attrs is None:
        raise WitnessError("mesh.attributes is unavailable; cannot certify arbitrary attributes")
    result: dict[str, Any] = {}
    for attr in attrs:
        name = str(getattr(attr, "name", ""))
        if not name or name in result:
            raise WitnessError(f"missing or duplicate attribute name: {name!r}")
        result[name] = attr
    return result


def _domain_count(mesh: Any, domain: str) -> int:
    field = _DOMAIN_COUNTS.get(domain)
    if field is None:
        raise WitnessError(f"unsupported mesh attribute domain: {domain}")
    return len(getattr(mesh, field))


def _read_attribute(attr: Any) -> dict[str, Any]:
    name, domain, data_type = str(attr.name), str(attr.domain), str(attr.data_type)
    field = _ATTRIBUTE_FIELDS.get(data_type)
    if field is None:
        raise WitnessError(f"attribute {name!r} has unsupported data type {data_type!r}")
    values = []
    for index, item in enumerate(attr.data):
        raw = getattr(item, field, None)
        if raw is None:
            raise WitnessError(f"attribute {name!r}[{index}] lacks {field!r}")
        if data_type in _INTEGER_TYPES:
            values.append(int(raw))
        elif data_type == "BOOLEAN":
            values.append(bool(raw))
        elif data_type == "FLOAT":
            values.append(_finite_number(raw, f"attribute {name}[{index}]"))
        else:
            values.append(list(_vector(raw, f"attribute {name}[{index}]")))
    return {"name": name, "domain": domain, "data_type": data_type, "values": values}


def _named_int_values(attrs: Mapping[str, Any], name: str | None, domain: str, count: int) -> tuple[int, ...] | None:
    if name is None:
        return None
    attr = attrs.get(name)
    if attr is None:
        raise WitnessError(f"required identity/birth attribute {name!r} is missing")
    if str(attr.domain) != domain or str(attr.data_type) not in _INTEGER_TYPES:
        raise WitnessError(f"attribute {name!r} must be INT/INT8 on {domain}")
    try:
        values = tuple(int(item.value) for item in attr.data)
    except (AttributeError, TypeError, ValueError) as exc:
        raise WitnessError(f"attribute {name!r} does not expose integer values") from exc
    if len(values) != count:
        raise WitnessError(f"attribute {name!r} length {len(values)} != {domain} count {count}")
    return values


def _unique(values: Sequence[int], label: str) -> None:
    if len(set(values)) != len(values):
        raise WitnessError(f"duplicate {label} values in one evaluated mesh")


def _normal(item: Any, label: str) -> list[float] | None:
    if item is None:
        return None
    return list(_vector(getattr(item, "vector", item), label))


def snapshot_mesh(mesh: Any, config: WitnessConfig = WitnessConfig(), matrix_world: Any = None) -> dict[str, Any]:
    """Create a JSON-safe, immutable-by-value snapshot from an evaluated Mesh."""
    vertices, edges = list(mesh.vertices), list(mesh.edges)
    polygons, loops = list(mesh.polygons), list(mesh.loops)
    attrs = _attribute_map(mesh)
    attr_records, unsupported = [], []
    for name in sorted(attrs):
        try:
            record = _read_attribute(attrs[name])
            if len(record["values"]) != _domain_count(mesh, record["domain"]):
                raise WitnessError(f"attribute {name!r} length does not match its domain")
            attr_records.append(record)
        except WitnessError:
            if config.strict_all_attributes:
                raise
            unsupported.append(name)

    point_ids = _named_int_values(attrs, config.point_identity_attribute, "POINT", len(vertices))
    edge_ids = _named_int_values(attrs, config.edge_identity_attribute, "EDGE", len(edges))
    face_ids = _named_int_values(attrs, config.face_identity_attribute, "FACE", len(polygons))
    point_birth = _named_int_values(attrs, config.point_birth_attribute, "POINT", len(vertices))
    edge_birth = _named_int_values(attrs, config.edge_birth_attribute, "EDGE", len(edges))
    stable_point_ids, stable_edge_ids, stable_face_ids = point_ids is not None, edge_ids is not None, face_ids is not None
    pkeys = point_ids if stable_point_ids else tuple(range(len(vertices)))
    ekeys = edge_ids if stable_edge_ids else tuple(range(len(edges)))
    fkeys = face_ids if stable_face_ids else tuple(range(len(polygons)))
    if stable_point_ids: _unique(pkeys, "POINT identity")
    if stable_edge_ids: _unique(ekeys, "EDGE identity")
    if stable_face_ids: _unique(fkeys, "FACE identity")

    vertex_records = []
    for i, vertex in enumerate(vertices):
        normal = getattr(vertex, "normal", None)
        if config.strict_normals and normal is None:
            raise WitnessError(f"vertex[{i}] normal is unavailable")
        vertex_records.append({
            "index": i, "identity": int(pkeys[i]), "identity_is_stable": stable_point_ids,
            "birth": None if point_birth is None else int(point_birth[i]),
            "co": list(_vector(vertex.co, f"vertex[{i}].co")),
            "normal": _normal(normal, f"vertex[{i}].normal"),
        })

    edge_records = []
    for i, edge in enumerate(edges):
        a, b = int(edge.vertices[0]), int(edge.vertices[1])
        if a < 0 or b < 0 or a >= len(vertices) or b >= len(vertices) or a == b:
            raise WitnessError(f"edge[{i}] has invalid endpoint indices {(a, b)}")
        edge_records.append({
            "index": i, "identity": int(ekeys[i]), "identity_is_stable": stable_edge_ids,
            "vertices": list(sorted((int(pkeys[a]), int(pkeys[b])))),
            "birth": None if edge_birth is None else int(edge_birth[i]),
            "seam": bool(getattr(edge, "use_seam", False)),
            "sharp": bool(getattr(edge, "use_edge_sharp", False)),
        })

    corner_normals = getattr(mesh, "corner_normals", None)
    if corner_normals is not None and len(corner_normals) != len(loops):
        raise WitnessError("mesh.corner_normals length does not match loop count")
    loop_records = []
    for i, loop in enumerate(loops):
        vi, ei = int(loop.vertex_index), int(loop.edge_index)
        if vi < 0 or vi >= len(vertices) or ei < 0 or ei >= len(edges):
            raise WitnessError(f"loop[{i}] references an invalid vertex/edge")
        normal = corner_normals[i] if corner_normals is not None else getattr(loop, "normal", None)
        if config.strict_normals and normal is None:
            raise WitnessError(f"loop[{i}] normal is unavailable")
        loop_records.append({
            "index": i, "vertex": int(pkeys[vi]), "edge": int(ekeys[ei]),
            "normal": _normal(normal, f"loop[{i}].normal"),
        })

    face_records = []
    for i, polygon in enumerate(polygons):
        start, total = int(polygon.loop_start), int(polygon.loop_total)
        if start < 0 or total < 0 or start + total > len(loops):
            raise WitnessError(f"polygon[{i}] has invalid loop range")
        normal = getattr(polygon, "normal", None)
        if config.strict_normals and normal is None:
            raise WitnessError(f"polygon[{i}] normal is unavailable")
        face_loops = loop_records[start:start + total]
        polygon_vertices = tuple(int(v) for v in polygon.vertices)
        if len(face_loops) != total or any(v < 0 or v >= len(vertices) for v in polygon_vertices):
            raise WitnessError(f"polygon[{i}] has invalid vertices or incomplete loop range")
        expected = tuple(int(pkeys[v]) for v in polygon_vertices)
        if tuple(int(record["vertex"]) for record in face_loops) != expected:
            raise WitnessError(f"polygon[{i}] loop vertex order disagrees with polygon vertex order")
        face_records.append({
            "index": i, "identity": int(fkeys[i]), "identity_is_stable": stable_face_ids,
            "vertices": list(expected), "edges": [int(record["edge"]) for record in face_loops],
            "loops": list(range(start, start + total)),
            "material_index": int(getattr(polygon, "material_index", 0)),
            "smooth": bool(getattr(polygon, "use_smooth", False)),
            "normal": _normal(normal, f"polygon[{i}].normal"),
        })

    uv_layers = []
    for layer in getattr(mesh, "uv_layers", ()):
        if len(layer.data) != len(loops):
            raise WitnessError(f"UV layer {layer.name!r} length does not match loop count")
        uv_layers.append({
            "name": str(layer.name), "active": bool(getattr(layer, "active", False)),
            "active_render": bool(getattr(layer, "active_render", False)),
            "values": [list(_vector(item.uv, f"uv:{layer.name}[{i}]")) for i, item in enumerate(layer.data)],
        })
    materials = [None if m is None else str(getattr(m, "name", "")) for m in getattr(mesh, "materials", ())]
    matrix = None if matrix_world is None else [list(_vector(row, "matrix_world row")) for row in matrix_world]
    snapshot = {
        "schema_version": SCHEMA_VERSION,
        "counts": {"points": len(vertices), "edges": len(edges), "faces": len(polygons), "corners": len(loops)},
        "identity": {"point": stable_point_ids, "edge": stable_edge_ids, "face": stable_face_ids},
        "birth_attributes": {"point": point_birth is not None, "edge": edge_birth is not None},
        "vertices": vertex_records, "edges": edge_records, "faces": face_records, "loops": loop_records,
        "uv_layers": uv_layers, "materials": materials, "attributes": attr_records,
        "unsupported_attributes": unsupported,
    }
    if matrix is not None: snapshot["matrix_world"] = matrix
    topology = {
        "point_ids": [int(v["identity"]) for v in vertex_records],
        "edge_ids_endpoints": [(int(e["identity"]), tuple(e["vertices"])) for e in edge_records],
        "face_ids_loops": [(int(f["identity"]), tuple(f["vertices"]), tuple(f["edges"])) for f in face_records],
        "loop_links": [(int(x["vertex"]), int(x["edge"])) for x in loop_records],
    }
    geometry = {
        "points": [(v["co"], v["normal"]) for v in vertex_records],
        "faces": [f["normal"] for f in face_records],
        "corners": [x["normal"] for x in loop_records],
    }
    snapshot["topology_sha256"] = canonical_digest(topology)
    snapshot["geometry_sha256"] = canonical_digest(geometry)
    snapshot["payload_sha256"] = canonical_digest({"uv_layers": uv_layers, "materials": materials, "attributes": attr_records})
    snapshot["snapshot_sha256"] = canonical_digest(snapshot)
    return snapshot


def certify_point_edge_birth(snapshot: Mapping[str, Any]) -> dict[str, Any]:
    """Accept only positive POINT births with exactly two matching incident EDGE births."""
    if not snapshot.get("identity", {}).get("point") or not snapshot.get("identity", {}).get("edge"):
        raise WitnessError("stable POINT and EDGE identity attributes are required")
    if not snapshot.get("birth_attributes", {}).get("point") or not snapshot.get("birth_attributes", {}).get("edge"):
        raise WitnessError("POINT and EDGE birth attributes are required")
    point_births = {int(v["identity"]): v.get("birth") for v in snapshot["vertices"]}
    incident = {key: [] for key in point_births}
    for edge in snapshot["edges"]:
        for endpoint in edge["vertices"]: incident[int(endpoint)].append(edge)
    accepted, rejected = [], []
    for point_id, birth_id in point_births.items():
        if birth_id is None or int(birth_id) <= 0: continue
        around = incident[point_id]
        record = {"point_id": point_id, "birth_id": int(birth_id), "edge_ids": sorted(int(e["identity"]) for e in around)}
        (accepted if len(around) == 2 and all(e.get("birth") == birth_id for e in around) else rejected).append(record)
    return {"accepted": accepted, "rejected": rejected, "accepted_count": len(accepted), "rejected_count": len(rejected)}


def certify_edge_rebind(before: Mapping[str, Any], after: Mapping[str, Any]) -> list[dict[str, Any]]:
    """Report same EDGE identity with changed endpoint identity; requires stable IDs."""
    for snap, label in ((before, "before"), (after, "after")):
        if not snap.get("identity", {}).get("point") or not snap.get("identity", {}).get("edge"):
            raise WitnessError(f"{label} snapshot lacks stable POINT/EDGE identities")
    old = {int(e["identity"]): e for e in before["edges"]}
    new = {int(e["identity"]): e for e in after["edges"]}
    return [{
        "edge_id": key, "before_endpoints": list(old[key]["vertices"]),
        "after_endpoints": list(new[key]["vertices"]),
        "before_birth": old[key].get("birth"), "after_birth": new[key].get("birth"),
    } for key in sorted(old.keys() & new.keys()) if tuple(old[key]["vertices"]) != tuple(new[key]["vertices"])]


def capture_evaluated_object(obj: Any, depsgraph: Any, config: WitnessConfig = WitnessConfig(), required_modifier_name: str | None = None) -> dict[str, Any]:
    """Capture final output of a mesh object's last Geometry Nodes modifier."""
    if getattr(obj, "type", None) != "MESH": raise WitnessError("probe object must be a mesh object")
    modifiers = list(getattr(obj, "modifiers", ()))
    if not modifiers: raise WitnessError("probe object has no modifiers")
    last = modifiers[-1]
    if getattr(last, "type", None) != "NODES": raise WitnessError("last modifier must be Geometry Nodes")
    if required_modifier_name is not None and getattr(last, "name", None) != required_modifier_name:
        raise WitnessError("last Geometry Nodes modifier name does not match")
    evaluated = obj.evaluated_get(depsgraph)
    try:
        mesh = evaluated.to_mesh(preserve_all_data_layers=True, depsgraph=depsgraph)
        if mesh is None: raise WitnessError("evaluated object returned no mesh")
        return snapshot_mesh(mesh, config=config, matrix_world=getattr(evaluated, "matrix_world", None))
    finally:
        evaluated.to_mesh_clear()


def _parse_args(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Read-only D08 evaluated mesh witness (Blender 5.3 only)")
    parser.add_argument("--object", required=True)
    parser.add_argument("--modifier", required=True)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--point-id-attribute")
    parser.add_argument("--edge-id-attribute")
    parser.add_argument("--face-id-attribute")
    parser.add_argument("--point-birth-attribute")
    parser.add_argument("--edge-birth-attribute")
    return parser.parse_args(list(argv))


def blender_main(argv: Sequence[str] | None = None) -> int:
    try:
        import bpy  # type: ignore
    except Exception as exc:
        raise WitnessError("this command must run inside Blender's Python") from exc
    args = _parse_args(sys.argv[sys.argv.index("--") + 1:] if argv is None and "--" in sys.argv else (argv or ()))
    version = bpy.app.version_string
    raw_hash = getattr(bpy.app, "build_hash", b"")
    build_hash = raw_hash.decode("ascii", "replace") if isinstance(raw_hash, bytes) else str(raw_hash)
    if tuple(bpy.app.version[:3]) != (5, 3, 0) or "02f0899d78e3" not in build_hash:
        raise WitnessError(f"wrong Blender runtime: version={version}, build_hash={build_hash!r}")
    obj = bpy.data.objects.get(args.object)
    if obj is None: raise WitnessError(f"object {args.object!r} not found")
    depsgraph = bpy.context.evaluated_depsgraph_get()
    config = WitnessConfig(args.point_id_attribute, args.edge_id_attribute, args.face_id_attribute,
                           args.point_birth_attribute, args.edge_birth_attribute)
    snap = capture_evaluated_object(obj, depsgraph, config, args.modifier)
    report = {"runtime": {"version": version, "build_hash": build_hash},
              "object": args.object, "modifier": args.modifier, "snapshot": snap}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(blender_main())
    except WitnessError as exc:
        print(f"D08_WITNESS_ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
