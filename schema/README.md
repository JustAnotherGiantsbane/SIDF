# SIDF machine-readable schema — 0.1 (first pass)

First pass at issue [#1](https://github.com/JustAnotherGiantsbane/SIDF/issues/1):
a JSON Schema (draft 2020-12) for the 19 logical object types of SIDF v0.1
§2–§8, plus a validator and validated examples. It is a **logical** schema:
no storage, index or migration design is implied.

## Files

| Path | What it is |
|---|---|
| `sidf-0.1.schema.json` | Envelope + 19 object types, `$defs` for shared shapes (`reference`, `timestamp`, `time_range`, `score`, …) |
| `../examples/15.3-object-trace/` | 23 fictional objects from the §15.3 end-to-end trace, extended to cover all 19 types |
| `../tools/validate.py` | Schema validation + cross-object checks; exit 0 on clean |
| `../.github/workflows/validate.yml` | CI: runs the validator on every push and PR |

Run it:

```bash
pip install jsonschema
python3 tools/validate.py
```

## What this pass fixes

- **Envelope required set.** Every object requires the 10 envelope fields
  `id`, `object_type`, `schema_version`, `revision`, `title`, `created_at`,
  `updated_at`, `recorded_at`, `created_by`, `record_status`. Everything else
  is optional at this stage. Type-specific required fields are the minimum for
  the object to mean anything (e.g. `claim` requires `artifact_id`,
  `claim_text`, `verification_status`).
- **Identifiers.** `id` is a UUID. Any reference is a UUID, optionally pinned
  to a revision as `<uuid>@<revision>` (§3.1: "an evidence reference should
  pin the revision used when reproducing an assessment").
- **Time.** RFC 3339 UTC with a trailing `Z`; unknown values are `null`, never
  a substitute date (v0.1 §3.1).
- **Slugged enums from the document.** Collection domains (§9.1), TLP 2.0
  (§16.1), `record_status` (§3), event codes (§9.2), relationship predicates
  and families (§7.1), entity types (§6.1), source types (§4.1), confidence
  (§10.1), the 16 scoring dimensions (§12), and the type-local enums.
- **Closed objects.** `unevaluatedProperties: false` on every object type, so
  a misspelled field is an error rather than a silent extension. Domain
  extensions go under `extensions` (unvalidated object for now; registry is
  issue #3).
- **No redeclared envelope fields.** `relationship` and `condition` do not
  redeclare `valid_from`/`valid_until`: they inherit the envelope once (§3.1).

## Proposed global rule: judgment fields are views

v0.1 defines some quantities both as stored fields and as assessment history.
The schema marks these fields as **derived views of the latest Assessment**;
they are never the independent source of truth:

| Field | Type | Assessment source |
|---|---|---|
| `reliability` | Source | assessment of type `source_reliability` |
| `historical_accuracy` | Source | same |
| `information_credibility` | Claim | assessment of type `information_credibility` |
| `likelihood`, `confidence`, `potential_significance` | Hypothesis | latest hypothesis assessment |
| `confidence`, `relationship_status` | Relationship | latest relationship assessment |

This is a rule a write path must enforce; JSON Schema cannot. It is recorded
here so issue #1 or a schema 0.2 revision can decide it once rather than
per field.

## Decisions taken here that v0.1 left open (all arguable)

1. **Requiredness** is deliberately minimal. `required` currently marks only
   what is needed for an object to be meaningful; tightening is issue #1 work.
2. **Participant roles** add `subject` and `other` to the doc's list (§6.2
   says roles "include", not "are limited to").
3. **`value` fields** (`claim.value`, `observation.value`) accept any JSON
   scalar/object/array so typed literals do not force a premature type system.
4. **Enum slugs** are lowercase `snake_case` (e.g. `affected_organization`,
   `intelligence_espionage`). Display names stay in the prose document.
5. **`extensions`** is an open object until the extension registry exists (#3).
6. **`predicate`** on Claim is a free string; Relationship uses the controlled
   predicate enum. Claim predicates are not yet a vocabulary.

## Checked by `tools/validate.py` beyond JSON Schema

- ids unique across the validated set;
- every reference (`*_id`, `*_ids`, `provenance`, `supersedes`, `created_by`,
  `assessed_by`, `assigned_to`) resolves to an object in the set (base UUID
  for pinned references);
- ordering `valid_from ≤ valid_until`, `occurred_from ≤ occurred_until`,
  `observed_from ≤ observed_until`, `horizon_start ≤ horizon_end`,
  `created_at ≤ updated_at`, time-range `start ≤ end`.

## Not covered yet

- **Predicate endpoint constraints** (allowed subject/object types, inverse,
  symmetry, transitivity) — v0.1 §7.1 defers these to the vocabulary work (#3).
- **Storage, revision history, append-only enforcement** — issue #2.
- **Migration policy** — `schema_version` currently just pins `0.1`.
- **Assessment-derived consistency** (above) — write-path work, not schema.
- **TLP closure over provenance** — governance (#7), not schema.
