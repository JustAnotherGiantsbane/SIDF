#!/usr/bin/env python3
"""Validate SIDF object instances against the schema and cross-object rules.

Usage:
    python3 tools/validate.py [PATH ...]

PATH may be a file or a directory (searched recursively for *.json).
Defaults to the examples/ directory.

Checks:
  1. JSON Schema (draft 2020-12) validation against schema/sidf-0.1.schema.json.
  2. Unique object ids across the validated set.
  3. References (*_id, *_ids, provenance, supersedes, created_by, assessed_by,
     assigned_to) resolve to an object in the set. A pinned reference
     ``<uuid>@<revision>`` resolves when the base uuid exists.
  4. Basic temporal ordering: from/start <= until/end, created_at <= updated_at.

Exit code 0 when clean, 1 when any error is found.
"""

from __future__ import annotations

import json
import pathlib
import re
import sys

from jsonschema import Draft202012Validator, FormatChecker

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCHEMA_PATH = ROOT / "schema" / "sidf-0.1.schema.json"
DEFAULT_PATH = ROOT / "examples"

UUID_RE = re.compile(
    r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$"
)

REF_KEYS = {"created_by", "assessed_by", "assigned_to", "provenance", "supersedes"}
TEMPORAL_PAIRS = [
    ("valid_from", "valid_until"),
    ("occurred_from", "occurred_until"),
    ("observed_from", "observed_until"),
    ("horizon_start", "horizon_end"),
    ("start", "end"),
    ("created_at", "updated_at"),
]


def validator_for(data, top_validator, schema, object_types):
    """Return a validator scoped to the object's declared type.

    The top-level schema dispatches via ``oneOf`` over 19 object types, which
    produces unhelpful "not valid under any of the given schemas" messages
    (and noise from unrelated branches). When ``object_type`` is a known type,
    validate against that type's definition directly instead.
    """
    ot = data.get("object_type") if isinstance(data, dict) else None
    if ot in object_types:
        scoped = {
            "$schema": schema["$schema"],
            "$defs": schema["$defs"],
            "$ref": f"#/$defs/{ot}",
        }
        return Draft202012Validator(scoped, format_checker=FormatChecker())
    return top_validator


def iter_json_files(paths):
    for p in paths:
        p = pathlib.Path(p)
        if p.is_dir():
            yield from sorted(p.rglob("*.json"))
        elif p.suffix == ".json":
            yield p


def walk_refs(node, key=None):
    """Yield candidate reference strings from *_id, *_ids and named ref fields."""
    if isinstance(node, dict):
        for k, v in node.items():
            yield from walk_refs(v, k)
    elif isinstance(node, list):
        for item in node:
            yield from walk_refs(item, key)
    elif isinstance(node, str) and key:
        if (key.endswith("_id") or key.endswith("_ids") or key in REF_KEYS) and UUID_RE.match(
            node.split("@", 1)[0]
        ):
            yield key, node


def check_temporal(obj, errors):
    for a, b in TEMPORAL_PAIRS:
        va, vb = obj.get(a), obj.get(b)
        if isinstance(va, str) and isinstance(vb, str) and va > vb:
            errors.append(f"temporal: {a} {va} is after {b} {vb}")
    # time_range nested values
    for tr_key in ("referenced_time", "baseline_period", "measurement_period"):
        tr = obj.get(tr_key)
        if isinstance(tr, dict):
            s, e = tr.get("start"), tr.get("end")
            if isinstance(s, str) and isinstance(e, str) and s > e:
                errors.append(f"temporal: {tr_key}.start {s} is after {tr_key}.end {e}")


def main(argv):
    paths = argv[1:] or [DEFAULT_PATH]
    schema = json.loads(SCHEMA_PATH.read_text())
    validator = Draft202012Validator(schema, format_checker=FormatChecker())

    object_types = {r["$ref"].rsplit("/", 1)[-1] for r in schema["oneOf"]}

    objects = {}
    per_file = {}
    errors = []

    for path in iter_json_files(paths):
        try:
            data = json.loads(path.read_text())
        except json.JSONDecodeError as exc:
            errors.append(f"{path}: invalid JSON: {exc}")
            continue
        per_file[path] = data
        if not isinstance(data, dict):
            errors.append(f"{path}: top-level value must be an object")
            continue
        active = validator_for(data, validator, schema, object_types)
        for err in sorted(active.iter_errors(data), key=lambda e: list(e.path)):
            loc = "/".join(str(x) for x in err.path) or "(root)"
            errors.append(f"{path}: schema: {loc}: {err.message}")
        oid = data.get("id")
        if isinstance(oid, str):
            if oid in objects:
                errors.append(f"{path}: duplicate id {oid} (also in {objects[oid]})")
            objects[oid] = path

    # cross-object checks
    for path, data in per_file.items():
        if not isinstance(data, dict):
            continue
        local = []
        for key, value in walk_refs(data):
            base = value.split("@", 1)[0]
            if base not in objects:
                local.append(f"reference: {key} -> {value} has no target in the validated set")
        check_temporal(data, local)
        for msg in local:
            errors.append(f"{path}: {msg}")

    if errors:
        print(f"FAIL — {len(errors)} problem(s) in {len(per_file)} file(s)")
        for e in errors:
            print("  " + e)
        return 1
    print(f"OK — {len(per_file)} object file(s), {len(objects)} unique id(s), all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
