# SIDF — Security Intelligence and Discovery Framework

A cross-domain security intelligence discovery engine with an auditable historical
intelligence repository. The point is **discovery through correlation**, not news
aggregation or event tracking.

Working draft. Nothing here is implemented yet.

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
| `docs/` | Design drafts and review notes |
| `schema/` | Machine-readable JSON Schema (draft 2020-12) and its notes |
| `examples/` | Validated fictional object instances |
| `tools/` | `validate.py` — schema and cross-object checks |

```bash
pip install jsonschema
python3 tools/validate.py
```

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
- Next: decide the machine-readable schema and the physical storage model, and define
  the acceptance test for whether the system discovers anything at all.
