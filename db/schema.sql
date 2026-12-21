-- SIDF walking-skeleton storage schema (SQLite).
-- Logical target: ADR 0001 (PostgreSQL). Invariants are the same; dialect differs.
-- No UPDATE or DELETE on object_revision: corrections are new revisions.

CREATE TABLE IF NOT EXISTS object_revision (
  id             TEXT    NOT NULL,
  revision       INTEGER NOT NULL CHECK (revision >= 1),
  recorded_at    TEXT    NOT NULL,          -- RFC 3339 UTC, from the document
  schema_version TEXT    NOT NULL,
  object_type    TEXT    NOT NULL,
  body           TEXT    NOT NULL CHECK (json_valid(body)),
  content_hash   TEXT    NOT NULL,          -- sha256 of canonical JSON body
  PRIMARY KEY (id, revision)
);

CREATE INDEX IF NOT EXISTS object_revision_recorded_at_idx
  ON object_revision (recorded_at);

CREATE TRIGGER IF NOT EXISTS object_revision_no_update
BEFORE UPDATE ON object_revision
BEGIN
  SELECT RAISE(ABORT, 'object_revision is append-only: record a new revision instead of updating');
END;

CREATE TRIGGER IF NOT EXISTS object_revision_no_delete
BEFORE DELETE ON object_revision
BEGIN
  SELECT RAISE(ABORT, 'object_revision is append-only: deletion requires an audited redaction path');
END;

-- Projection: latest revision per object id. Rebuildable from object_revision.
CREATE VIEW IF NOT EXISTS object_current AS
SELECT
  r.id            AS id,
  r.revision      AS revision,
  r.recorded_at   AS recorded_at,
  r.schema_version AS schema_version,
  r.object_type   AS object_type,
  json_extract(r.body, '$.title')          AS title,
  json_extract(r.body, '$.record_status')  AS record_status,
  json_extract(r.body, '$.valid_from')     AS valid_from,
  json_extract(r.body, '$.valid_until')    AS valid_until,
  json_extract(r.body, '$.tlp')            AS tlp,
  json_extract(r.body, '$.created_at')     AS created_at,
  r.body          AS body
FROM object_revision r
WHERE r.revision = (
  SELECT MAX(r2.revision) FROM object_revision r2 WHERE r2.id = r.id
);

-- Derived graph index: relationship and evidence_link objects are canonical in
-- object_revision; this table is a rebuildable projection of them.
-- edge_kind: 'relationship' (src_id=subject_id, predicate, dst_id=object_id)
--            'evidence_link' (src_id=evidence_id, predicate=evidence_role, dst_id=target_id)
CREATE TABLE IF NOT EXISTS edge (
  src_id           TEXT NOT NULL,
  predicate        TEXT NOT NULL,
  dst_id           TEXT NOT NULL,
  edge_kind        TEXT NOT NULL CHECK (edge_kind IN ('relationship', 'evidence_link')),
  source_object_id TEXT NOT NULL,           -- the relationship / evidence_link object id
  PRIMARY KEY (src_id, predicate, dst_id, edge_kind, source_object_id)
);

CREATE INDEX IF NOT EXISTS edge_dst_idx ON edge (dst_id);
CREATE INDEX IF NOT EXISTS edge_source_idx ON edge (source_object_id);
