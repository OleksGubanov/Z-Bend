"""Strict host-side shape guard for frozen Z-Bend D08 birth snapshots.

The 0.1.0 birth schema provides per-snapshot mesh indices, not persistent
POINT/EDGE identities. This independent guard validates raw witness types,
local identity metadata, and birth-attribute agreement before the existing
bridge is allowed to build the canonical report. It never infers cross-
snapshot correspondence and never changes product geometry.
"""
from __future__ import annotations

import math
from typing import Any, Callable, Mapping


class BirthSnapshotGuardError(ValueError):
    """The native witness is malformed or internally inconsistent."""


_PROFILES = {
    "slice": ("Z_Bend_SliceBirth", "Z_Bend_EdgeBirth", "Z_Bend_SliceBirthX"),
    "planar_support": (
        "Z_Bend_SupportBirth", "Z_Bend_EdgeBirth", "Z_Bend_SupportBirthStation"
    ),
}


def _profile_fields(profile: Any) -> tuple[str, str, str, str]:
    if isinstance(profile, str):
        name = profile
        fields = _PROFILES.get(name)
    else:
        name = getattr(profile, "name", None)
        fields = _PROFILES.get(name) if isinstance(name, str) else None
        if fields is not None:
            supplied = (
                getattr(profile, "point_birth_attribute", None),
                getattr(profile, "edge_birth_attribute", None),
                getattr(profile, "station_attribute", None),
            )
            if supplied != fields:
                raise BirthSnapshotGuardError("profile object disagrees with frozen 0.1.0 schema")
    if fields is None:
        raise BirthSnapshotGuardError(f"unknown or unsupported frozen birth profile: {name!r}")
    return (name, *fields)


def _exact_int(value: Any, label: str, *, minimum: int | None = None) -> int:
    if type(value) is not int:
        raise BirthSnapshotGuardError(f"{label} must be an integer (bool/float rejected)")
    if minimum is not None and value < minimum:
        raise BirthSnapshotGuardError(f"{label} must be >= {minimum}")
    return value


def _exact_bool(value: Any, label: str) -> bool:
    if type(value) is not bool:
        raise BirthSnapshotGuardError(f"{label} must be a Boolean")
    return value


def validate_birth_snapshot_contract(snapshot: Mapping[str, Any], profile: Any) -> dict[str, Any]:
    """Validate raw types, dense indices, identity flags and attribute agreement."""
    profile_name, point_attr, edge_attr, station_attr = _profile_fields(profile)
    if not isinstance(snapshot, Mapping):
        raise BirthSnapshotGuardError("snapshot must be a mapping")
    if _exact_int(snapshot.get("schema_version"), "schema_version") != 1:
        raise BirthSnapshotGuardError("unsupported native witness schema version")

    counts = snapshot.get("counts")
    if not isinstance(counts, Mapping):
        raise BirthSnapshotGuardError("snapshot counts are missing")
    clean_counts = {
        key: _exact_int(counts.get(key), f"counts.{key}", minimum=0)
        for key in ("points", "edges", "faces", "corners")
    }
    records_by_domain = {
        "POINT": snapshot.get("vertices"),
        "EDGE": snapshot.get("edges"),
        "FACE": snapshot.get("faces"),
        "CORNER": snapshot.get("loops"),
    }
    count_key = {"POINT": "points", "EDGE": "edges", "FACE": "faces", "CORNER": "corners"}
    for domain, records in records_by_domain.items():
        if not isinstance(records, list):
            raise BirthSnapshotGuardError(f"{domain} records are missing")
        if len(records) != clean_counts[count_key[domain]]:
            raise BirthSnapshotGuardError(f"{domain} record count disagrees with header")

    identity = snapshot.get("identity")
    if not isinstance(identity, Mapping):
        raise BirthSnapshotGuardError("identity metadata is missing")
    stable_flags = {
        domain: _exact_bool(identity.get(key), f"identity.{key}")
        for domain, key in (("POINT", "point"), ("EDGE", "edge"), ("FACE", "face"))
    }

    attributes = snapshot.get("attributes")
    if not isinstance(attributes, list):
        raise BirthSnapshotGuardError("generic attribute records are missing")
    attr_by_name: dict[str, Mapping[str, Any]] = {}
    domain_counts = {
        "POINT": clean_counts["points"], "EDGE": clean_counts["edges"],
        "FACE": clean_counts["faces"], "CORNER": clean_counts["corners"],
    }
    for position, record in enumerate(attributes):
        if not isinstance(record, Mapping):
            raise BirthSnapshotGuardError(f"attribute[{position}] must be a mapping")
        name = record.get("name")
        if not isinstance(name, str) or not name or name in attr_by_name:
            raise BirthSnapshotGuardError(f"attribute[{position}] has a missing or duplicate name")
        domain = record.get("domain")
        if domain not in domain_counts:
            raise BirthSnapshotGuardError(f"attribute {name!r} has an unsupported domain")
        values = record.get("values")
        if not isinstance(values, list) or len(values) != domain_counts[domain]:
            raise BirthSnapshotGuardError(f"attribute {name!r} length disagrees with its domain")
        attr_by_name[name] = record

    required = (
        (point_attr, "POINT", {"INT", "INT8"}, "point_birth"),
        (edge_attr, "EDGE", {"INT", "INT8"}, "edge_birth"),
        (station_attr, "POINT", {"FLOAT"}, "station"),
    )
    checked_values: dict[str, list[Any]] = {}
    for name, domain, allowed_types, role in required:
        record = attr_by_name.get(name)
        if record is None:
            raise BirthSnapshotGuardError(f"required attribute {name!r} is missing")
        if record.get("domain") != domain or record.get("data_type") not in allowed_types:
            raise BirthSnapshotGuardError(f"attribute {name!r} has the wrong domain or data type")
        values = record["values"]
        if role in {"point_birth", "edge_birth"}:
            for index, value in enumerate(values):
                _exact_int(value, f"{name}[{index}]")
        else:
            for index, value in enumerate(values):
                if type(value) not in (int, float) or not math.isfinite(float(value)):
                    raise BirthSnapshotGuardError(f"{name}[{index}] must be finite numeric FLOAT data")
        checked_values[role] = values

    point_birth_by_key: dict[int, int] = {}
    station_by_key: dict[int, float] = {}
    point_keys: set[int] = set()
    for index, record in enumerate(records_by_domain["POINT"]):
        if not isinstance(record, Mapping):
            raise BirthSnapshotGuardError(f"POINT[{index}] must be a mapping")
        local_index = _exact_int(record.get("index"), f"POINT[{index}].index", minimum=0)
        if local_index != index:
            raise BirthSnapshotGuardError("POINT indices must be dense and ordered within the snapshot")
        key = _exact_int(record.get("identity"), f"POINT[{index}].identity")
        flag = _exact_bool(record.get("identity_is_stable"), f"POINT[{index}].identity_is_stable")
        if flag != stable_flags["POINT"]:
            raise BirthSnapshotGuardError("POINT identity flag disagrees with snapshot metadata")
        if not flag and key != index:
            raise BirthSnapshotGuardError("snapshot-local POINT identity must equal its array index")
        if key in point_keys:
            raise BirthSnapshotGuardError("duplicate POINT identity within snapshot")
        point_keys.add(key)
        birth = _exact_int(record.get("birth"), f"POINT[{index}].birth")
        if birth != checked_values["point_birth"][index]:
            raise BirthSnapshotGuardError("POINT birth record disagrees with configured attribute")
        station = checked_values["station"][index]
        point_birth_by_key[key] = birth
        station_by_key[key] = float(station)

    edge_birth_by_key: dict[int, int] = {}
    edge_keys: set[int] = set()
    for index, record in enumerate(records_by_domain["EDGE"]):
        if not isinstance(record, Mapping):
            raise BirthSnapshotGuardError(f"EDGE[{index}] must be a mapping")
        local_index = _exact_int(record.get("index"), f"EDGE[{index}].index", minimum=0)
        if local_index != index:
            raise BirthSnapshotGuardError("EDGE indices must be dense and ordered within the snapshot")
        key = _exact_int(record.get("identity"), f"EDGE[{index}].identity")
        flag = _exact_bool(record.get("identity_is_stable"), f"EDGE[{index}].identity_is_stable")
        if flag != stable_flags["EDGE"]:
            raise BirthSnapshotGuardError("EDGE identity flag disagrees with snapshot metadata")
        if not flag and key != index:
            raise BirthSnapshotGuardError("snapshot-local EDGE identity must equal its array index")
        if key in edge_keys:
            raise BirthSnapshotGuardError("duplicate EDGE identity within snapshot")
        edge_keys.add(key)
        birth = _exact_int(record.get("birth"), f"EDGE[{index}].birth")
        if birth != checked_values["edge_birth"][index]:
            raise BirthSnapshotGuardError("EDGE birth record disagrees with configured attribute")
        endpoints = record.get("vertices")
        if not isinstance(endpoints, list) or len(endpoints) != 2:
            raise BirthSnapshotGuardError(f"EDGE[{index}] must have exactly two endpoint keys")
        a = _exact_int(endpoints[0], f"EDGE[{index}].vertices[0]")
        b = _exact_int(endpoints[1], f"EDGE[{index}].vertices[1]")
        if a == b or a not in point_keys or b not in point_keys:
            raise BirthSnapshotGuardError(f"EDGE[{index}] references an invalid POINT identity")
        edge_birth_by_key[key] = birth

    both_stable = stable_flags["POINT"] and stable_flags["EDGE"]
    return {
        "profile": profile_name,
        "counts": clean_counts,
        "point_birth_by_key": point_birth_by_key,
        "edge_birth_by_key": edge_birth_by_key,
        "station_by_key": station_by_key,
        "point_keys": tuple(sorted(point_keys)),
        "edge_keys": tuple(sorted(edge_keys)),
        "identity_scope": "stable-attributes" if both_stable else "snapshot-local-index",
        "cross_snapshot_edge_rebind_comparable": both_stable,
        "point_identity_stable": stable_flags["POINT"],
        "edge_identity_stable": stable_flags["EDGE"],
    }


def certify_birth_snapshot(snapshot: Mapping[str, Any], profile: Any) -> dict[str, Any]:
    """Apply the frozen local positive-birth / exactly-two-matching-edges rule."""
    validated = validate_birth_snapshot_contract(snapshot, profile)
    incident: dict[int, list[tuple[int, int]]] = {key: [] for key in validated["point_keys"]}
    for edge in snapshot["edges"]:
        edge_key = int(edge["identity"])
        birth = validated["edge_birth_by_key"][edge_key]
        for endpoint in edge["vertices"]:
            incident[int(endpoint)].append((edge_key, birth))
    accepted, rejected = [], []
    for point_key, birth_id in validated["point_birth_by_key"].items():
        if birth_id <= 0:
            continue
        around = incident[point_key]
        record = {
            "point_key": point_key,
            "birth_id": birth_id,
            "station": validated["station_by_key"][point_key],
            "edge_keys": sorted(edge_key for edge_key, _ in around),
        }
        if len(around) == 2 and all(edge_birth == birth_id for _, edge_birth in around):
            accepted.append(record)
        else:
            record["rejection"] = "incident_edge_count" if len(around) != 2 else "edge_birth_mismatch"
            rejected.append(record)
    return {
        "profile": validated["profile"],
        "identity_scope": validated["identity_scope"],
        "cross_snapshot_edge_rebind_comparable": validated["cross_snapshot_edge_rebind_comparable"],
        "accepted": accepted,
        "rejected": rejected,
        "accepted_count": len(accepted),
        "rejected_count": len(rejected),
    }


def build_guarded_birth_probe_report(
    snapshot: Mapping[str, Any], profile: Any, stage: str,
    *, bridge_builder: Callable[[Mapping[str, Any], Any, str], Mapping[str, Any]] | None = None,
) -> dict[str, Any]:
    """Build a report and optionally require exact equality with the old bridge."""
    if stage not in {"boolean", "post_cleanup"}:
        raise BirthSnapshotGuardError("stage must be 'boolean' or 'post_cleanup'")
    certificate = certify_birth_snapshot(snapshot, profile)
    report = {
        "schema_version": 1,
        "stage": stage,
        "profile": certificate["profile"],
        "identity_scope": certificate["identity_scope"],
        "cross_snapshot_edge_rebind_comparable": certificate["cross_snapshot_edge_rebind_comparable"],
        "snapshot_sha256": snapshot.get("snapshot_sha256"),
        "counts": dict(snapshot["counts"]),
        "birth_certificate": certificate,
    }
    if bridge_builder is not None:
        reference = bridge_builder(snapshot, profile, stage)
        if dict(reference) != report:
            raise BirthSnapshotGuardError("strict guard and frozen bridge report disagree")
    return report


def _canonical(value: Any) -> Any:
    if isinstance(value, (tuple, list)):
        return [_canonical(item) for item in value]
    if isinstance(value, dict):
        return {str(key): _canonical(item) for key, item in sorted(value.items(), key=lambda pair: str(pair[0]))}
    if isinstance(value, float):
        if not math.isfinite(value):
            raise BirthSnapshotGuardError("non-finite float cannot be hashed")
        return value
    if isinstance(value, (str, int, bool)) or value is None:
        return value
    raise BirthSnapshotGuardError(f"unsupported snapshot value type: {type(value).__name__}")


def canonical_snapshot_digest(snapshot: Mapping[str, Any]) -> str:
    """Recompute the witness digest before its snapshot_sha256 field is added."""
    import hashlib
    import json

    payload = dict(snapshot)
    payload.pop("snapshot_sha256", None)
    encoded = json.dumps(
        _canonical(payload), sort_keys=True, separators=(",", ":"),
        ensure_ascii=False, allow_nan=False,
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def audit_probe_payload(
    snapshot: Mapping[str, Any], report: Mapping[str, Any],
    profile: Any, stage: str, *, snapshot_name: str | None = None,
    bridge_builder: Callable[[Mapping[str, Any], Any, str], Mapping[str, Any]] | None = None,
) -> dict[str, Any]:
    """Independently recertify one saved snapshot and its paired report."""
    if not isinstance(report, Mapping):
        raise BirthSnapshotGuardError("probe report must be a mapping")
    expected = build_guarded_birth_probe_report(
        snapshot, profile, stage, bridge_builder=bridge_builder
    )
    digest = snapshot.get("snapshot_sha256")
    if not isinstance(digest, str) or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
        raise BirthSnapshotGuardError("snapshot_sha256 must be lowercase SHA-256 hex")
    if canonical_snapshot_digest(snapshot) != digest:
        raise BirthSnapshotGuardError("saved snapshot canonical digest mismatch")
    for key in (
        "schema_version", "stage", "profile", "identity_scope",
        "cross_snapshot_edge_rebind_comparable", "snapshot_sha256", "counts",
        "birth_certificate",
    ):
        if report.get(key) != expected.get(key):
            raise BirthSnapshotGuardError(f"probe report {key} disagrees with independent snapshot audit")
    if snapshot_name is not None and report.get("snapshot_file") != snapshot_name:
        raise BirthSnapshotGuardError("report snapshot_file does not match the paired snapshot")
    return {
        "profile": expected["profile"],
        "stage": stage,
        "snapshot_sha256": digest,
        "accepted_candidates": expected["birth_certificate"]["accepted_count"],
        "rejected_candidates": expected["birth_certificate"]["rejected_count"],
        "identity_scope": expected["identity_scope"],
        "cross_snapshot_edge_rebind_comparable": expected["cross_snapshot_edge_rebind_comparable"],
        "status": "BIRTH_SNAPSHOT_AUDIT_PASS",
    }


def _load_json(path):
    import json
    def reject_constant(value):
        raise BirthSnapshotGuardError(f"non-standard JSON numeric constant {value!r}")
    try:
        return json.loads(path.read_text(encoding="utf-8"), parse_constant=reject_constant)
    except BirthSnapshotGuardError:
        raise
    except (OSError, UnicodeError, ValueError) as exc:
        raise BirthSnapshotGuardError(f"cannot read JSON artifact {path.name!r}: {exc}") from exc


def audit_pair_folder(
    out_dir, *, bridge_builder: Callable[[Mapping[str, Any], Any, str], Mapping[str, Any]] | None = None
) -> dict[str, Any]:
    """Audit all four fixed probe pairs in a completed pair-runner output folder."""
    from pathlib import Path

    root = Path(out_dir)
    if root.is_symlink() or not root.is_dir():
        raise BirthSnapshotGuardError("probe output path must be a real directory")
    summary_path = root / "pair_summary.json"
    if summary_path.is_symlink() or not summary_path.is_file():
        raise BirthSnapshotGuardError("pair_summary.json is missing or symlinked")
    _load_json(summary_path)  # The full summary contract remains owned by the pair artifact auditor.
    results = []
    for profile in ("slice", "planar_support"):
        for stage in ("boolean", "post_cleanup"):
            stem = f"{profile}__{stage}"
            snapshot_path = root / f"{stem}.snapshot.json"
            report_path = root / f"{stem}.report.json"
            for path in (snapshot_path, report_path):
                if path.is_symlink() or not path.is_file():
                    raise BirthSnapshotGuardError(f"required probe artifact {path.name!r} is missing or symlinked")
            snapshot = _load_json(snapshot_path)
            report = _load_json(report_path)
            results.append(audit_probe_payload(
                snapshot, report, profile, stage,
                snapshot_name=snapshot_path.name, bridge_builder=bridge_builder,
            ))
    return {
        "schema_version": 1,
        "study": "D08_FOUR_PROBE_BIRTH_SNAPSHOT_GUARD",
        "probe_count": len(results),
        "results": results,
        "status": "ALL_FOUR_BIRTH_SNAPSHOT_AUDITS_PASS",
    }


def main(argv=None) -> int:
    import argparse
    import json
    import sys

    parser = argparse.ArgumentParser(description="Read-only audit of four D08 birth snapshots")
    parser.add_argument("--out-dir", required=True)
    args = parser.parse_args(argv)
    try:
        from research.d08_birth_profile_bridge import build_birth_probe_report
        result = audit_pair_folder(args.out_dir, bridge_builder=build_birth_probe_report)
    except (BirthSnapshotGuardError, OSError, ValueError) as exc:
        print(f"D08_BIRTH_SNAPSHOT_GUARD_FAIL: {exc}", file=sys.stderr)
        return 2
    sys.stdout.write(json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
