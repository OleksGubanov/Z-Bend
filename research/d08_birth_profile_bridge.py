"""Bind frozen Z-Bend 0.1.0 birth attributes to the read-only D08 witness.

This module is host-importable and deliberately does not import bpy or the
native witness adapter. It certifies incidence only within one snapshot when
persistent POINT/EDGE identities are absent. It never infers cross-snapshot
EDGE identity or endpoint rebind from array indices.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Any, Callable, Mapping


class BirthProfileError(ValueError):
    """The selected profile or evaluated snapshot is not certifiable."""


@dataclass(frozen=True)
class BirthProfile:
    name: str
    point_birth_attribute: str
    edge_birth_attribute: str
    station_attribute: str


_PROFILES = {
    "slice": BirthProfile(
        "slice", "Z_Bend_SliceBirth", "Z_Bend_EdgeBirth", "Z_Bend_SliceBirthX"
    ),
    "planar_support": BirthProfile(
        "planar_support", "Z_Bend_SupportBirth", "Z_Bend_EdgeBirth",
        "Z_Bend_SupportBirthStation"
    ),
}


def resolve_profile(name: str) -> BirthProfile:
    try:
        return _PROFILES[name]
    except KeyError as exc:
        raise BirthProfileError(f"unknown D08 birth profile: {name!r}") from exc


def witness_config_kwargs(profile: BirthProfile | str) -> dict[str, Any]:
    """Return kwargs for the frozen native witness WitnessConfig dataclass."""
    selected = resolve_profile(profile) if isinstance(profile, str) else profile
    if selected not in _PROFILES.values():
        raise BirthProfileError("profile is not one of the frozen 0.1.0 schemas")
    return {
        "point_identity_attribute": None,
        "edge_identity_attribute": None,
        "face_identity_attribute": None,
        "point_birth_attribute": selected.point_birth_attribute,
        "edge_birth_attribute": selected.edge_birth_attribute,
        "strict_all_attributes": True,
        "strict_normals": True,
    }


def _attribute_index(snapshot: Mapping[str, Any]) -> dict[str, Mapping[str, Any]]:
    records = snapshot.get("attributes")
    if not isinstance(records, list):
        raise BirthProfileError("snapshot has no complete generic attribute records")
    result: dict[str, Mapping[str, Any]] = {}
    for record in records:
        if not isinstance(record, Mapping):
            raise BirthProfileError("malformed attribute record")
        name = record.get("name")
        if not isinstance(name, str) or not name or name in result:
            raise BirthProfileError(f"missing or duplicate attribute name: {name!r}")
        result[name] = record
    return result


def _require_attribute(
    attrs: Mapping[str, Mapping[str, Any]], name: str, domain: str,
    types: set[str], expected_count: int
) -> list[Any]:
    record = attrs.get(name)
    if record is None:
        raise BirthProfileError(f"required attribute {name!r} is missing")
    if record.get("domain") != domain or record.get("data_type") not in types:
        raise BirthProfileError(
            f"attribute {name!r} must be {sorted(types)} on {domain}"
        )
    values = record.get("values")
    if not isinstance(values, list) or len(values) != expected_count:
        actual = len(values) if isinstance(values, list) else "non-list"
        raise BirthProfileError(
            f"attribute {name!r} length {actual} != {domain} count {expected_count}"
        )
    return values


def validate_birth_profile_snapshot(
    snapshot: Mapping[str, Any], profile: BirthProfile | str
) -> dict[str, Any]:
    selected = resolve_profile(profile) if isinstance(profile, str) else profile
    if snapshot.get("schema_version") != 1:
        raise BirthProfileError("unsupported native witness schema version")
    counts = snapshot.get("counts")
    if not isinstance(counts, Mapping):
        raise BirthProfileError("snapshot counts are missing")
    points, edges = snapshot.get("vertices"), snapshot.get("edges")
    if not isinstance(points, list) or not isinstance(edges, list):
        raise BirthProfileError("snapshot POINT/EDGE records are missing")
    point_count, edge_count = int(counts.get("points", -1)), int(counts.get("edges", -1))
    if len(points) != point_count or len(edges) != edge_count:
        raise BirthProfileError("snapshot record counts disagree with count header")

    attrs = _attribute_index(snapshot)
    point_birth_values = _require_attribute(
        attrs, selected.point_birth_attribute, "POINT", {"INT", "INT8"}, point_count
    )
    edge_birth_values = _require_attribute(
        attrs, selected.edge_birth_attribute, "EDGE", {"INT", "INT8"}, edge_count
    )
    station_values = _require_attribute(
        attrs, selected.station_attribute, "POINT", {"FLOAT"}, point_count
    )

    point_keys: dict[int, int] = {}
    point_birth_by_key: dict[int, int] = {}
    station_by_key: dict[int, float] = {}
    for position, record in enumerate(points):
        index = int(record.get("index", -1))
        key = int(record.get("identity", -1))
        if index != position:
            raise BirthProfileError("POINT record indices are not dense snapshot-local indices")
        if key in point_keys:
            raise BirthProfileError("duplicate POINT key within snapshot")
        birth = record.get("birth")
        if not isinstance(birth, int) or isinstance(birth, bool) or birth != int(point_birth_values[position]):
            raise BirthProfileError("POINT birth record disagrees with configured attribute")
        station = station_values[position]
        if isinstance(station, bool) or not isinstance(station, (int, float)) or not math.isfinite(float(station)):
            raise BirthProfileError("station attribute contains a non-finite/non-numeric value")
        point_keys[key] = index
        point_birth_by_key[key] = birth
        station_by_key[key] = float(station)

    edge_keys: set[int] = set()
    edge_birth_by_key: dict[int, int] = {}
    for position, record in enumerate(edges):
        index = int(record.get("index", -1))
        key = int(record.get("identity", -1))
        if index != position:
            raise BirthProfileError("EDGE record indices are not dense snapshot-local indices")
        if key in edge_keys:
            raise BirthProfileError("duplicate EDGE key within snapshot")
        birth = record.get("birth")
        if not isinstance(birth, int) or isinstance(birth, bool) or birth != int(edge_birth_values[position]):
            raise BirthProfileError("EDGE birth record disagrees with configured attribute")
        endpoints = record.get("vertices")
        if not isinstance(endpoints, list) or len(endpoints) != 2:
            raise BirthProfileError("EDGE must contain exactly two endpoint keys")
        if int(endpoints[0]) == int(endpoints[1]) or any(int(v) not in point_keys for v in endpoints):
            raise BirthProfileError("EDGE references an invalid or unknown POINT key")
        edge_keys.add(key)
        edge_birth_by_key[key] = birth

    identity = snapshot.get("identity", {})
    stable = bool(identity.get("point")) and bool(identity.get("edge"))
    return {
        "profile": selected,
        "point_birth_by_key": point_birth_by_key,
        "edge_birth_by_key": edge_birth_by_key,
        "station_by_key": station_by_key,
        "point_keys": tuple(point_keys),
        "edge_keys": tuple(edge_birth_by_key),
        "identity_scope": "stable-attributes" if stable else "snapshot-local-index",
        "cross_snapshot_edge_rebind_comparable": stable,
    }


def certify_profile_births(
    snapshot: Mapping[str, Any], profile: BirthProfile | str
) -> dict[str, Any]:
    """Apply the frozen local predicate without inventing persistent mesh IDs."""
    validated = validate_birth_profile_snapshot(snapshot, profile)
    selected: BirthProfile = validated["profile"]
    point_births = validated["point_birth_by_key"]
    station_by_key = validated["station_by_key"]
    incident: dict[int, list[tuple[int, int]]] = {key: [] for key in point_births}
    for edge in snapshot["edges"]:
        edge_key = int(edge["identity"])
        birth = validated["edge_birth_by_key"][edge_key]
        for endpoint in edge["vertices"]:
            incident[int(endpoint)].append((edge_key, birth))

    accepted, rejected = [], []
    for point_key, birth_id in point_births.items():
        if birth_id <= 0:
            continue
        around = incident[point_key]
        record = {
            "point_key": point_key,
            "birth_id": birth_id,
            "station": station_by_key[point_key],
            "edge_keys": sorted(edge_key for edge_key, _ in around),
        }
        if len(around) == 2 and all(edge_birth == birth_id for _, edge_birth in around):
            accepted.append(record)
        else:
            record["rejection"] = (
                "incident_edge_count" if len(around) != 2 else "edge_birth_mismatch"
            )
            rejected.append(record)
    return {
        "profile": selected.name,
        "identity_scope": validated["identity_scope"],
        "cross_snapshot_edge_rebind_comparable": validated["cross_snapshot_edge_rebind_comparable"],
        "accepted": accepted,
        "rejected": rejected,
        "accepted_count": len(accepted),
        "rejected_count": len(rejected),
    }


def build_birth_probe_report(
    snapshot: Mapping[str, Any], profile: BirthProfile | str, stage: str
) -> dict[str, Any]:
    if stage not in {"boolean", "post_cleanup"}:
        raise BirthProfileError("stage must be 'boolean' or 'post_cleanup'")
    result = certify_profile_births(snapshot, profile)
    return {
        "schema_version": 1,
        "stage": stage,
        "profile": result["profile"],
        "identity_scope": result["identity_scope"],
        "cross_snapshot_edge_rebind_comparable": result["cross_snapshot_edge_rebind_comparable"],
        "snapshot_sha256": snapshot.get("snapshot_sha256"),
        "counts": dict(snapshot["counts"]),
        "birth_certificate": result,
    }


def capture_birth_probe(
    obj: Any, depsgraph: Any, profile: BirthProfile | str, stage: str,
    required_modifier_name: str,
    capture: Callable[..., Mapping[str, Any]],
    config_factory: Callable[..., Any],
) -> dict[str, Any]:
    selected = resolve_profile(profile) if isinstance(profile, str) else profile
    config = config_factory(**witness_config_kwargs(selected))
    snapshot = capture(obj, depsgraph, config, required_modifier_name)
    return build_birth_probe_report(snapshot, selected, stage)
