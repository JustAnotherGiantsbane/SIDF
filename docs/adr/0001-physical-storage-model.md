# ADR 0001 — Physical storage model (proposed)

- **Status:** proposed
- **Date:** 2026-12-21
- **Issues:** #2 (physical storage), contributes to #7 (governance enforcement)

## Context

SIDF v0.1 is deliberately database-agnostic (§2, §18.1). Choosing a physical
shape cannot wait indefinitely, because three properties are impossible to
retrofit once data exists:

1. **Append-only revision history.** Every object has `revision` and
   `recorded_at` (§3); assessments are never silently rewritten (§8.2, §16).
2. **Bitemporal knowledge.** We must distinguish when something was true in
   the world (`valid_from`/`valid_until`) from when the system knew it
   (`recorded_at`, `first_available_at`) (§13). Historical replay depends on it.
3. **One canonical edge store.** The document warns that references which
   duplicate graph edges "should establish a canonical representation to
   prevent divergence" (§3.1). `relationship` and `evidence_link` are both
   edges and both are also first-class objects.

And one that is easier earlier than later: **effective policy sets** for
derived objects must be computed from all evidence, not from a single TLP
label (§16.1).

## Decision (proposed)

**PostgreSQL 16+ as the single operational store**, with JSON documents for
object bodies and relational columns for the fields that need indexing or
constraints. Content-addressed object storage (local filesystem or S3-
compatible) for artifact bytes.

### Tables

| Table | Key | Purpose |
|---|---|---|
| `object_revision` | (`id`, `revision`) | **Append-only** source of truth. One row per recorded revision: `id`, `revision`, `recorded_at`, `schema_version`, `object_type`, `body jsonb`, `content_hash`. No `UPDATE`/`DELETE` grants for application roles. |
| `object_current` | `id` | View or materialised projection: latest revision per `id` with envelope columns promoted (`object_type`, `title`, `record_status`, `valid_from`, `valid_until`, `tlp`, `created_at`). Rebuildable from `object_revision`. |
| `edge` | `edge_id` | Derived index for graph traversal: (`src_id`, `predicate`, `dst_id`, `relationship_id`). `relationship` and `evidence_link` objects stay canonical in `object_revision`; `edge` is rebuilt in the same transaction and can be regenerated from objects. Traversal never depends on data not derivable from revisions. |
| `artifact_blob` | `content_hash` (sha256) | Bytes for `artifact.content_ref`; `content_hash`, `size`, `storage_uri`, `received_at`, `retention_class`. Blob is immutable; redaction is a separate audited record (§16). |
| `object_policy` | `object_id` | Materialised effective policy set for the object (set of policy ids), computed at write from the union of evidence provenance (§16.1). Not a single label. |
| `redaction` | `redaction_id` | Audited exceptions to append-only: object, revision range, authority, reason, timestamp. |

### Invariants enforced by the database, not by convention

- **Append-only.** `BEFORE UPDATE OR DELETE` trigger on `object_revision` raises
  an error; the application role has no `UPDATE`/`DELETE` grant. Corrections
  create a new revision, with `supersedes` where the object identity changes.
- **Revision monotonicity.** `revision = max(revision)+1` per `id` on insert,
  unique on (`id`, `revision`).
- **References validated at write.** Every reference resolves to an existing
  `id` (base UUID for a pinned `<uuid>@<revision>` reference). Deferred
  constraints are acceptable for mutually referencing objects inserted in one
  transaction.
- **No orphan graph edges.** `edge` rows are derived from relationship and
  evidence_link revisions; a rebuild check (`edge` equals what objects imply)
  is a CI/ops job.
- **Bitemporal queries are ordinary SQL.**
  - *What the system knew at knowledge cutoff K:*
    `SELECT DISTINCT ON (id) ... FROM object_revision WHERE recorded_at <= K ORDER BY id, revision DESC`.
  - *What could theoretically have been available by cutoff T:*
    restrict by `first_available_at <= T` on artifacts/claims as well as
    `recorded_at <= K`. The two cutoffs are separate parameters; replay
    queries must state which question they answer (§13).

### Deliberately not chosen now

- **A graph database as the system of record.** The relational model with an
  edge table handles the traversal workloads SIDF can name today; a graph
  store can be added as a derived index if traversal measures demand it.
- **19 tables (one per object type).** Extensions must not require schema
  migrations on the core; JSON body plus validated JSON Schema at write time
  keeps `schema_version` meaningful.
- **A vector store** — semantic retrieval is a Phase 2/issue #5 concern; when
  it arrives it is an index over `object_current`, filtered by `object_policy`
  before ranking, never a separate unrestricted copy of the corpus.

## Consequences

- One database to back up; JSON Schema validation happens in the write path
  (schema is in `schema/sidf-0.1.schema.json`).
- Bitemporal replay, revision history and provenance survive any later change
  of interface or analytics layer.
- `object_current` and `edge` are projections. Any divergence is a bug that can
  be detected by rebuilding them from `object_revision`.
- Policy closure (issue #7) has a home (`object_policy`) but its semantics are
  not decided here.

## Open questions

1. Should `object_policy` store policy ids, a structured policy document, or
   both? Audience-specific policies (§16.1) are not totally ordered.
2. Is a per-revision or per-object policy set correct when an older revision
   had stricter evidence than the current one?
3. What is the retention/deletion contract for `artifact_blob` (content-
   addressed blobs may be shared by several artifacts)?
4. Postgres-specific features: `DISTINCT ON`, triggers, `jsonb` — acceptable
   coupling, or should the invariants live in an application layer for
   portability?
