"""Append-only object store with bitemporal reads (walking skeleton).

Storage: SQLite, for the dev loop (ADR 0001 targets PostgreSQL; see the
"Implementation note" in docs/adr/0001-physical-storage-model.md).
"""

from __future__ import annotations

import hashlib
import json
import pathlib
import sqlite3

from .schema import SchemaStore

ROOT = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_SCHEMA_SQL = ROOT / "db" / "schema.sql"


class ValidationFailed(ValueError):
    """The document does not satisfy the SIDF schema."""


class RevisionError(ValueError):
    """The revision number is not the next one for this object id."""


def canonical_json(document: dict) -> str:
    return json.dumps(document, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def content_hash(document: dict) -> str:
    return "sha256:" + hashlib.sha256(canonical_json(document).encode("utf-8")).hexdigest()


def edges_for(document: dict) -> list[tuple[str, str, str, str, str]]:
    """Derive edge rows from one object document (empty for non-edge types)."""
    ot = document.get("object_type")
    if ot == "relationship":
        return [(document["subject_id"], document["predicate"], document["object_id"], "relationship", document["id"])]
    if ot == "evidence_link":
        return [(document["evidence_id"], document["evidence_role"], document["target_id"], "evidence_link", document["id"])]
    return []


class Store:
    def __init__(self, path: str | pathlib.Path, schema: SchemaStore | None = None,
                 schema_sql: pathlib.Path | str = DEFAULT_SCHEMA_SQL):
        self.path = str(path)
        self.schema = schema or SchemaStore()
        self.schema_sql = pathlib.Path(schema_sql)
        self.conn = sqlite3.connect(self.path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")

    def close(self) -> None:
        self.conn.close()

    def init_db(self) -> None:
        """Create tables, triggers, views and the edge table (idempotent)."""
        self.conn.executescript(self.schema_sql.read_text())
        self.conn.commit()

    # -- writes ---------------------------------------------------------

    def put(self, document: dict) -> dict:
        """Validate and append one object revision. Returns a summary dict."""
        errors = self.schema.validate(document)
        if errors:
            raise ValidationFailed("; ".join(errors))

        oid = document["id"]
        revision = document["revision"]
        row = self.conn.execute(
            "SELECT COALESCE(MAX(revision), 0) AS max_rev FROM object_revision WHERE id = ?",
            (oid,),
        ).fetchone()
        expected = row["max_rev"] + 1
        if revision != expected:
            raise RevisionError(
                f"{oid}: document has revision {revision}, expected {expected} "
                f"(append-only: existing max revision is {row['max_rev']})"
            )

        body = canonical_json(document)
        digest = "sha256:" + hashlib.sha256(body.encode("utf-8")).hexdigest()
        with self.conn:
            self.conn.execute(
                "INSERT INTO object_revision "
                "(id, revision, recorded_at, schema_version, object_type, body, content_hash) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (oid, revision, document["recorded_at"], document["schema_version"],
                 document["object_type"], body, digest),
            )
            self._sync_edges(oid, document)
        return {"id": oid, "revision": revision, "recorded_at": document["recorded_at"],
                "content_hash": digest}

    def _sync_edges(self, object_id: str, document: dict) -> None:
        self.conn.execute("DELETE FROM edge WHERE source_object_id = ?", (object_id,))
        rows = edges_for(document)
        if rows:
            self.conn.executemany(
                "INSERT INTO edge (src_id, predicate, dst_id, edge_kind, source_object_id) "
                "VALUES (?, ?, ?, ?, ?)",
                rows,
            )

    def rebuild_edges(self) -> int:
        """Recompute the edge projection from current relationship/evidence_link objects."""
        with self.conn:
            self.conn.execute("DELETE FROM edge")
            rows = self.conn.execute(
                "SELECT body FROM object_current WHERE object_type IN ('relationship', 'evidence_link')"
            ).fetchall()
            n = 0
            for r in rows:
                e = edges_for(json.loads(r["body"]))
                if e:
                    self.conn.executemany(
                        "INSERT INTO edge (src_id, predicate, dst_id, edge_kind, source_object_id) "
                        "VALUES (?, ?, ?, ?, ?)", e)
                    n += len(e)
        return n

    # -- reads ----------------------------------------------------------

    def get(self, object_id: str) -> dict | None:
        """Current (latest) revision of an object, or None."""
        row = self.conn.execute("SELECT body FROM object_current WHERE id = ?", (object_id,)).fetchone()
        return json.loads(row["body"]) if row else None

    def history(self, object_id: str) -> list[dict]:
        """All recorded revisions of an object, oldest first."""
        rows = self.conn.execute(
            "SELECT revision, recorded_at, content_hash, body FROM object_revision "
            "WHERE id = ? ORDER BY revision", (object_id,)).fetchall()
        return [{"revision": r["revision"], "recorded_at": r["recorded_at"],
                 "content_hash": r["content_hash"], "document": json.loads(r["body"])} for r in rows]

    def as_of(self, cutoff: str, object_id: str | None = None,
              first_available_by: str | None = None) -> list[dict]:
        """Objects as the system knew them at knowledge cutoff ``cutoff``.

        Latest revision with ``recorded_at <= cutoff`` per object. When
        ``first_available_by`` is given, objects whose ``first_available_at`` is
        later than that are also excluded (the "what could have been available"
        question, §13). The two cutoffs are independent; this helper applies
        both as stated.
        """
        sql = "SELECT id, body FROM object_revision WHERE recorded_at <= ?"
        params: list[str] = [cutoff]
        if object_id is not None:
            sql += " AND id = ?"
            params.append(object_id)
        sql += " ORDER BY id, revision"
        latest: dict[str, str] = {}
        for row in self.conn.execute(sql, params):
            latest[row["id"]] = row["body"]
        docs = [json.loads(b) for b in latest.values()]
        if first_available_by is not None:
            docs = [d for d in docs
                    if not d.get("first_available_at") or d["first_available_at"] <= first_available_by]
        docs.sort(key=lambda d: d["id"])
        return docs

    def edges(self, kind: str | None = None) -> list[dict]:
        sql = "SELECT src_id, predicate, dst_id, edge_kind, source_object_id FROM edge"
        params: list[str] = []
        if kind:
            sql += " WHERE edge_kind = ?"
            params.append(kind)
        sql += " ORDER BY edge_kind, src_id, predicate, dst_id, source_object_id"
        return [dict(r) for r in self.conn.execute(sql, params)]
