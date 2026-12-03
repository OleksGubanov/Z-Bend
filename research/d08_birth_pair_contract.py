"""Host-side contract for paired D08 Boolean/post-cleanup birth probes.

The 0.1.0 source has no persistent POINT/EDGE IDs for these stages. This
module validates that four native snapshots are paired correctly without
inventing cross-snapshot correspondence. It does not implement a seam policy.
"""
from __future__ import annotations

import hashlib
import re
from typing import Any, Mapping, Sequence

BASELINE_COMMIT = "367aacffa24b4267b82b87262c35d538a687687f"
BASELINE_SOURCE_SHA256 = "6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5"
BLENDER_VERSION = "5.3.0"
BLENDER_BUILD = "02f0899d78e3"
PROFILE_STAGES = {
    ("slice", "boolean"),
    ("slice", "post_cleanup"),
    ("planar_support", "boolean"),
    ("planar_support", "post_cleanup"),
}
_HEX64 = re.compile(r"^[0-9a-f]{64}$")


class PairContractError(ValueError):
    """A D08 paired-probe manifest or report is incomplete or inconsistent."""


def valid_sha256(value: Any, label: str) -> str:
    if not isinstance(value, str) or not _HEX64.fullmatch(value):
        raise PairContractError(f"{label} must be a lowercase SHA-256 hex digest")
    return value


def sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def _nonempty(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise PairContractError(f"{label} must be a non-empty string")
    return value


def _nonnegative_int(value: Any, label: str) -> int:
    if not isinstance(value, int) or isinstance(value, bool) or value < 0:
        raise PairContractError(f"{label} must be a non-negative integer")
    return value


def _require_schema_v1(value: Any, label: str) -> None:
    """Require JSON schema version 1 as an exact integer, never bool/float."""
    if type(value) is not int or value != 1:
        raise PairContractError(f"{label} must be the integer schema version 1")


def validate_manifest(manifest: Mapping[str, Any]) -> dict[str, Any]:
    if not isinstance(manifest, Mapping):
        raise PairContractError("unsupported or malformed paired-probe manifest")
    _require_schema_v1(manifest.get("schema_version"), "manifest.schema_version")
    if manifest.get("baseline_commit") != BASELINE_COMMIT:
        raise PairContractError("manifest is not pinned to exact 0.1.0 commit")
    if manifest.get("baseline_source_sha256") != BASELINE_SOURCE_SHA256:
        raise PairContractError("manifest source SHA-256 does not match exact 0.1.0")
    fixture_id = _nonempty(manifest.get("fixture_id"), "fixture_id")
    probes = manifest.get("probes")
    if not isinstance(probes, list) or len(probes) != 4:
        raise PairContractError("manifest must contain exactly four probe objects")
    seen_objects: set[str] = set()
    seen_pairs: set[tuple[str, str]] = set()
    normalized = []
    for index, probe in enumerate(probes):
        if not isinstance(probe, Mapping):
            raise PairContractError(f"probe[{index}] must be an object")
        profile = probe.get("profile")
        stage = probe.get("stage")
        pair = (profile, stage)
        if pair not in PROFILE_STAGES:
            raise PairContractError(f"probe[{index}] has an unsupported profile/stage")
        if pair in seen_pairs:
            raise PairContractError(f"duplicate profile/stage pair: {pair}")
        seen_pairs.add(pair)
        object_name = _nonempty(probe.get("object"), f"probe[{index}].object")
        modifier_name = _nonempty(probe.get("modifier"), f"probe[{index}].modifier")
        if object_name in seen_objects:
            raise PairContractError(f"probe object must be unique: {object_name}")
        seen_objects.add(object_name)
        normalized.append({
            "profile": profile, "stage": stage,
            "object": object_name, "modifier": modifier_name,
        })
    if seen_pairs != PROFILE_STAGES:
        raise PairContractError("manifest must cover Slice and Planar Support at both stages")
    return {
        "schema_version": 1,
        "baseline_commit": BASELINE_COMMIT,
        "baseline_source_sha256": BASELINE_SOURCE_SHA256,
        "fixture_id": fixture_id,
        "probes": sorted(normalized, key=lambda p: (p["profile"], p["stage"])),
    }


def _validate_report(report: Mapping[str, Any], probe: Mapping[str, Any],
                     fixture_id: str, manifest_sha256: str, blend_sha256: str,
                     input_object_snapshot_sha256: str) -> dict[str, Any]:
    if not isinstance(report, Mapping):
        raise PairContractError("probe report has unsupported schema")
    _require_schema_v1(report.get("schema_version"), "report.schema_version")
    for key, expected in (
        ("baseline_commit", BASELINE_COMMIT),
        ("baseline_source_sha256", BASELINE_SOURCE_SHA256),
        ("fixture_id", fixture_id),
        ("fixture_manifest_sha256", manifest_sha256),
        ("blend_sha256", blend_sha256),
        ("input_object_snapshot_sha256", input_object_snapshot_sha256),
        ("object", probe["object"]),
        ("modifier", probe["modifier"]),
        ("profile", probe["profile"]),
        ("stage", probe["stage"]),
    ):
        actual = report.get(key)
        if actual != expected:
            raise PairContractError(f"probe report {key} does not match manifest/fixture")
    valid_sha256(report.get("snapshot_sha256"), "snapshot_sha256")
    runtime = report.get("runtime")
    if not isinstance(runtime, Mapping):
        raise PairContractError("probe report has no runtime identity")
    if runtime.get("version") != BLENDER_VERSION:
        raise PairContractError("probe report uses the wrong Blender version")
    build = runtime.get("build_hash")
    if not isinstance(build, str) or BLENDER_BUILD not in build:
        raise PairContractError("probe report uses the wrong Blender build")
    if report.get("identity_scope") != "snapshot-local-index":
        raise PairContractError("0.1.0 D08 probe must declare snapshot-local identity")
    if report.get("cross_snapshot_edge_rebind_comparable") is not False:
        raise PairContractError("cross-snapshot EDGE rebind must remain uncertified")
    counts = report.get("counts")
    if not isinstance(counts, Mapping):
        raise PairContractError("probe report has no mesh counts")
    clean_counts = {
        key: _nonnegative_int(counts.get(key), f"counts.{key}")
        for key in ("points", "edges", "faces", "corners")
    }
    cert = report.get("birth_certificate")
    if not isinstance(cert, Mapping) or cert.get("profile") != probe["profile"]:
        raise PairContractError("birth certificate profile does not match probe")
    if cert.get("identity_scope") != "snapshot-local-index":
        raise PairContractError("birth certificate identity scope is inconsistent")
    if cert.get("cross_snapshot_edge_rebind_comparable") is not False:
        raise PairContractError("birth certificate overclaims cross-snapshot identity")
    accepted = _nonnegative_int(cert.get("accepted_count"), "accepted_count")
    rejected = _nonnegative_int(cert.get("rejected_count"), "rejected_count")
    if not isinstance(cert.get("accepted"), list) or len(cert["accepted"]) != accepted:
        raise PairContractError("accepted candidate count does not match records")
    if not isinstance(cert.get("rejected"), list) or len(cert["rejected"]) != rejected:
        raise PairContractError("rejected candidate count does not match records")
    snapshot_file = _nonempty(report.get("snapshot_file"), "snapshot_file")
    if "/" in snapshot_file or "\\" in snapshot_file or not snapshot_file.endswith(".snapshot.json"):
        raise PairContractError("snapshot_file must be a local .snapshot.json filename")
    return {
        "profile": probe["profile"], "stage": probe["stage"],
        "object": probe["object"], "modifier": probe["modifier"],
        "snapshot_file": snapshot_file,
        "snapshot_sha256": report["snapshot_sha256"],
        "counts": clean_counts,
        "accepted_candidates": accepted,
        "rejected_candidates": rejected,
        "identity_scope": "snapshot-local-index",
    }


def build_pair_summary(manifest: Mapping[str, Any], reports: Sequence[Mapping[str, Any]],
                       *, manifest_sha256: str, blend_sha256: str,
                       input_object_snapshot_sha256: str) -> dict[str, Any]:
    normalized = validate_manifest(manifest)
    manifest_sha256 = valid_sha256(manifest_sha256, "fixture_manifest_sha256")
    blend_sha256 = valid_sha256(blend_sha256, "blend_sha256")
    input_object_snapshot_sha256 = valid_sha256(input_object_snapshot_sha256, "input_object_snapshot_sha256")
    if not isinstance(reports, Sequence) or len(reports) != 4:
        raise PairContractError("exactly four native reports are required")
    by_object: dict[str, Mapping[str, Any]] = {}
    for report in reports:
        if not isinstance(report, Mapping):
            raise PairContractError("native report must be an object")
        name = report.get("object")
        if not isinstance(name, str) or name in by_object:
            raise PairContractError("native report object names must be unique")
        by_object[name] = report
    if set(by_object) != {p["object"] for p in normalized["probes"]}:
        raise PairContractError("native report objects do not match the manifest")
    summaries = []
    for probe in normalized["probes"]:
        summaries.append(_validate_report(
            by_object[probe["object"]], probe, normalized["fixture_id"],
            manifest_sha256, blend_sha256, input_object_snapshot_sha256,
        ))
    indexed = {(x["profile"], x["stage"]): x for x in summaries}
    deltas = {}
    for profile in ("slice", "planar_support"):
        before = indexed[(profile, "boolean")]
        after = indexed[(profile, "post_cleanup")]
        deltas[profile] = {
            "accepted_candidate_count_delta": after["accepted_candidates"] - before["accepted_candidates"],
            "rejected_candidate_count_delta": after["rejected_candidates"] - before["rejected_candidates"],
            "point_count_delta": after["counts"]["points"] - before["counts"]["points"],
            "edge_count_delta": after["counts"]["edges"] - before["counts"]["edges"],
            "face_count_delta": after["counts"]["faces"] - before["counts"]["faces"],
            "corner_count_delta": after["counts"]["corners"] - before["counts"]["corners"],
        }
    return {
        "schema_version": 1,
        "baseline_commit": normalized["baseline_commit"],
        "baseline_source_sha256": normalized["baseline_source_sha256"],
        "fixture_id": normalized["fixture_id"],
        "fixture_manifest_sha256": manifest_sha256,
        "blend_sha256": blend_sha256,
        "input_object_snapshot_sha256": input_object_snapshot_sha256,
        "runtime": {"version": BLENDER_VERSION, "build_hash": BLENDER_BUILD},
        "probe_count": 4,
        "probes": sorted(summaries, key=lambda x: (x["profile"], x["stage"])),
        "stage_deltas_are_aggregate_only": True,
        "cross_snapshot_edge_rebind": {
            "status": "NOT_COMPARABLE",
            "reason": "0.1.0 D08 does not store persistent POINT/EDGE identity attributes",
        },
        "stage_deltas": deltas,
        "seam_policy": "UNRESOLVED_OWNER_DECISION",
    }
