"""Strict exact-integer checks for D08 source-snapshot topology indices.

Research-only prototype. The frozen input snapshot contract currently uses
isinstance(value, int) or equality for several index fields; in Python,
bool is a subclass of int and compares equal to 0/1. This guard rejects bool,
float, negative and out-of-range topology indices without coercion.
It does not evaluate Blender geometry or alter the product.
"""
from __future__ import annotations
from typing import Any, Mapping


class ExactIndexError(ValueError):
    """A serialized topology index is not an exact in-range integer."""


def _exact_nonnegative(value: Any, label: str, upper: int) -> int:
    if type(value) is not int or value < 0 or value >= upper:
        raise ExactIndexError(f"{label} must be an exact integer in [0, {upper})")
    return value


def _exact_dense(value: Any, expected: int, label: str) -> None:
    if type(value) is not int or value != expected:
        raise ExactIndexError(f"{label} must be the exact dense integer {expected}")


def validate_source_topology_indices(snapshot: Mapping[str, Any]) -> dict[str, int]:
    """Validate exact types and ranges for every source topology index field.

    This is deliberately narrower than the complete input-snapshot validator:
    hashes, attributes, UV/material payloads, normals and transforms remain
    owned by d08_input_snapshot_contract.validate_input_snapshot.
    """
    if not isinstance(snapshot, Mapping) or snapshot.get("schema_version") != 1:
        raise ExactIndexError("unsupported source snapshot schema")
    counts = snapshot.get("counts")
    if not isinstance(counts, Mapping):
        raise ExactIndexError("source snapshot counts missing")
    clean = {}
    for key in ("points", "edges", "faces", "corners"):
        value = counts.get(key)
        if type(value) is not int or value < 0:
            raise ExactIndexError(f"counts.{key} must be an exact non-negative integer")
        clean[key] = value
    arrays = {
        "points": snapshot.get("vertices"),
        "edges": snapshot.get("edges"),
        "faces": snapshot.get("faces"),
        "corners": snapshot.get("loops"),
    }
    for key, records in arrays.items():
        if not isinstance(records, list) or len(records) != clean[key]:
            raise ExactIndexError(f"{key} record count mismatch")
        for index, record in enumerate(records):
            if not isinstance(record, Mapping):
                raise ExactIndexError(f"{key}[{index}] must be a mapping")
            _exact_dense(record.get("index"), index, f"{key}[{index}].index")

    for i, point in enumerate(arrays["points"]):
        _exact_dense(point.get("identity"), i, f"POINT[{i}].identity")
    for i, edge in enumerate(arrays["edges"]):
        _exact_dense(edge.get("identity"), i, f"EDGE[{i}].identity")
        endpoints = edge.get("vertices")
        if not isinstance(endpoints, list) or len(endpoints) != 2:
            raise ExactIndexError(f"EDGE[{i}].vertices must contain two indices")
        a = _exact_nonnegative(endpoints[0], f"EDGE[{i}].vertices[0]", clean["points"])
        b = _exact_nonnegative(endpoints[1], f"EDGE[{i}].vertices[1]", clean["points"])
        if a == b:
            raise ExactIndexError(f"EDGE[{i}] has identical endpoints")
    for i, loop in enumerate(arrays["corners"]):
        _exact_nonnegative(loop.get("vertex"), f"CORNER[{i}].vertex", clean["points"])
        _exact_nonnegative(loop.get("edge"), f"CORNER[{i}].edge", clean["edges"])
    for i, face in enumerate(arrays["faces"]):
        _exact_dense(face.get("identity"), i, f"FACE[{i}].identity")
        vertices, edges, loops = face.get("vertices"), face.get("edges"), face.get("loops")
        if not isinstance(vertices, list) or not isinstance(edges, list) or not isinstance(loops, list):
            raise ExactIndexError(f"FACE[{i}] topology lists are required")
        if len(vertices) != len(edges) or len(vertices) != len(loops):
            raise ExactIndexError(f"FACE[{i}] topology arity mismatch")
        for j, value in enumerate(vertices):
            _exact_nonnegative(value, f"FACE[{i}].vertices[{j}]", clean["points"])
        for j, value in enumerate(edges):
            _exact_nonnegative(value, f"FACE[{i}].edges[{j}]", clean["edges"])
        for j, value in enumerate(loops):
            _exact_nonnegative(value, f"FACE[{i}].loops[{j}]", clean["corners"])
    return clean
