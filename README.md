# SIDF — Security Intelligence and Discovery Framework

A cross-domain security intelligence discovery engine with an auditable historical
intelligence repository. The point is **discovery through correlation**, not news
aggregation or event tracking.

Working draft; a walking-skeleton store exists (see [Status](#status)).

## Start here

- [docs/SIDF-v0.1-data-schema.md](docs/SIDF-v0.1-data-schema.md) — the v0.1 design:
  19 logical object types across six layers (collection, evidence, knowledge,
  correlation, analysis), a universal object envelope, taxonomies, temporal model,
  governance requirements and a phased roadmap.
- [docs/reviews/2026-12-21-initial-review.md](docs/reviews/2026-12-21-initial-review.md) —
  independent first-pass review: what holds up, what will go wrong, and where to start.
- [schema/sidf-0.1.schema.json](schema/sidf-0.1.schema.json) — first-pass JSON Schema
  for the 19 object types, with [notes](schema/README.md) and 23 validated
  [examples](examples/15.3-object-trace).
- [Issues](../../issues) — the open design decisions from §18.2 are tracked there.

## Repository layout

| Path | Contents |
|---|---|
| `docs/` | Design drafts, review notes, ADRs, acceptance tests |
| `schema/` | Machine-readable JSON Schema (draft 2020-12) and its notes |
| `examples/` | Validated fictional object instances and the walking-skeleton demo |
| `sidf/` | Walking-skeleton Python package (store + CLI) |
| `db/` | Storage DDL (`schema.sql`, SQLite for the dev loop) |
| `tools/` | `validate.py` — schema and cross-object checks |
| `tests/` | `unittest` suite for the store and CLI |

```bash
pip install jsonschema
python3 tools/validate.py               # examples against the schema
python3 -m unittest discover -s tests   # store + edge + as-of tests
```

## Walking skeleton

Append-only object store with bitemporal reads, per [ADR 0001](docs/adr/0001-physical-storage-model.md)
and issue #13.

```bash
python3 -m sidf --db /tmp/sidf.db init-db
python3 -m sidf --db /tmp/sidf.db put examples/15.3-object-trace/CLM-001.json
python3 -m sidf --db /tmp/sidf.db get <uuid>
python3 -m sidf --db /tmp/sidf.db as-of 2026-11-06T00:00:00Z          # everything known at cutoff
python3 -m sidf --db /tmp/sidf.db edges                              # derived edge index
bash examples/walking-skeleton-demo.sh                               # revise an object, read as-of two cutoffs
```

Writing the same revision twice is refused; a correction is a new revision
(`revision: 2`, later `recorded_at`) and an `as-of` query before that time
still returns the old one. `object_revision` rejects `UPDATE` and `DELETE`
through database triggers.

## What v0.1 is

- A logical model: object types, fields, relationships, handling requirements.
- Database-agnostic and graph-oriented.
- Designed toward maturity level 6 (challenger) even though a first implementation
  would only reach levels 2–3.

## What v0.1 is not

- A physical schema or an implementation contract.
- A selection of database, language, deployment target, scoring weights or
  correlation algorithm.
- Authorization for unrestricted collection or autonomous action.

## Status

- **v0.1** (2026-12-21): working draft for review.
- **Walking skeleton** (#13): schema-validated `put`/`get`/`as-of` over an append-only
  store, with derived edges. SQLite dev backend; PostgreSQL target from ADR 0001;
  no correlation or analysis yet.
- Next: fill the AT-01 blanks and run the first replay (issue #9).
