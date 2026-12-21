"""Tests for the SIDF walking skeleton (schema validation, store, edges)."""

from __future__ import annotations

import copy
import json
import pathlib
import sqlite3
import tempfile
import unittest

from sidf.schema import SchemaStore
from sidf.store import RevisionError, Store, ValidationFailed

ROOT = pathlib.Path(__file__).resolve().parent.parent
EXAMPLES = ROOT / "examples" / "15.3-object-trace"


def load_examples() -> list[dict]:
    return [json.loads(p.read_text()) for p in sorted(EXAMPLES.glob("*.json"))]


class StoreTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = pathlib.Path(self.tmp.name) / "sidf-test.db"
        self.store = Store(self.db_path)
        self.store.init_db()
        self.examples = load_examples()
        self.docs = {d["title"].split(" ")[0]: d for d in self.examples}
        for d in self.examples:
            self.store.put(d)

    def tearDown(self) -> None:
        self.store.close()
        self.tmp.cleanup()

    def doc(self, alias: str) -> dict:
        return self.docs[alias]


class TestPut(StoreTestCase):
    def test_all_examples_are_stored(self) -> None:
        rows = self.store.conn.execute("SELECT COUNT(*) AS n FROM object_revision").fetchone()["n"]
        self.assertEqual(rows, len(self.examples))
        self.assertEqual(self.store.get(self.doc("CLM-001")["id"]), self.doc("CLM-001"))

    def test_unknown_id_returns_none(self) -> None:
        self.assertIsNone(self.store.get("00000000-0000-0000-0000-000000000000"))

    def test_invalid_enum_is_rejected(self) -> None:
        bad = copy.deepcopy(self.doc("CLM-001"))
        bad["id"] = "11111111-1111-5111-8111-111111111111"
        bad["verification_status"] = "probably_true"
        with self.assertRaises(ValidationFailed):
            self.store.put(bad)

    def test_unknown_field_is_rejected(self) -> None:
        bad = copy.deepcopy(self.doc("CLM-001"))
        bad["id"] = "22222222-2222-5222-8222-222222222222"
        bad["bogus_field"] = 1
        with self.assertRaises(ValidationFailed) as ctx:
            self.store.put(bad)
        self.assertIn("bogus_field", str(ctx.exception))

    def test_missing_object_type_is_rejected(self) -> None:
        bad = copy.deepcopy(self.doc("CLM-001"))
        del bad["object_type"]
        with self.assertRaises(ValidationFailed):
            self.store.put(bad)


class TestRevisions(StoreTestCase):
    def test_same_revision_is_rejected(self) -> None:
        doc = copy.deepcopy(self.doc("CLM-001"))
        with self.assertRaises(RevisionError):
            self.store.put(doc)

    def test_next_revision_requires_changed_history(self) -> None:
        first = self.doc("CLM-001")
        second = copy.deepcopy(first)
        second["revision"] = 2
        second["recorded_at"] = "2026-11-10T00:00:00Z"
        second["updated_at"] = "2026-11-10T00:00:00Z"
        second["verification_status"] = "corroborated"
        self.store.put(second)

        self.assertEqual(self.store.get(first["id"])["verification_status"], "corroborated")
        self.assertEqual(len(self.store.history(first["id"])), 2)
        # as-of before revision 2 sees the original state
        got = self.store.as_of("2026-11-06T00:00:00Z", object_id=first["id"])[0]
        self.assertEqual(got["revision"], 1)
        self.assertEqual(got["verification_status"], "unverified")

    def test_skipping_a_revision_is_rejected(self) -> None:
        third = copy.deepcopy(self.doc("CLM-001"))
        third["revision"] = 3
        with self.assertRaises(RevisionError):
            self.store.put(third)

    def test_object_revision_is_append_only(self) -> None:
        oid = self.doc("CLM-001")["id"]
        with self.assertRaises(sqlite3.DatabaseError):
            with self.store.conn:
                self.store.conn.execute("UPDATE object_revision SET body = '{}' WHERE id = ?", (oid,))
        with self.assertRaises(sqlite3.DatabaseError):
            with self.store.conn:
                self.store.conn.execute("DELETE FROM object_revision WHERE id = ?", (oid,))


class TestAsOf(StoreTestCase):
    def test_cutoff_matches_recorded_at(self) -> None:
        for cutoff in ("2026-11-01T00:00:00Z", "2026-11-06T00:00:00Z", "2026-12-01T00:00:00Z"):
            got = {d["id"] for d in self.store.as_of(cutoff)}
            want = {d["id"] for d in self.examples if d["recorded_at"] <= cutoff}
            self.assertEqual(got, want, f"cutoff {cutoff}")

    def test_cutoff_before_everything_is_empty(self) -> None:
        self.assertEqual(self.store.as_of("2020-01-01T00:00:00Z"), [])

    def test_first_available_bound_excludes_future_artifacts(self) -> None:
        art = self.doc("ART-001")
        # artifact first became available 2026-11-01T22:40:00Z
        early = self.store.as_of("2026-11-10T00:00:00Z", object_id=art["id"],
                                 first_available_by="2026-11-01T00:00:00Z")
        self.assertEqual(early, [])
        late = self.store.as_of("2026-11-10T00:00:00Z", object_id=art["id"],
                                first_available_by="2026-11-02T00:00:00Z")
        self.assertEqual(len(late), 1)


class TestEdges(StoreTestCase):
    def test_relationship_and_evidence_links_become_edges(self) -> None:
        rel = self.doc("REL-001")
        el = self.doc("EL-001")
        edges = self.store.edges()
        self.assertIn({"src_id": rel["subject_id"], "predicate": rel["predicate"],
                       "dst_id": rel["object_id"], "edge_kind": "relationship",
                       "source_object_id": rel["id"]}, edges)
        self.assertIn({"src_id": el["evidence_id"], "predicate": el["evidence_role"],
                       "dst_id": el["target_id"], "edge_kind": "evidence_link",
                       "source_object_id": el["id"]}, edges)

    def test_rebuild_matches_incremental_state(self) -> None:
        before = self.store.edges()
        self.store.rebuild_edges()
        self.assertEqual(self.store.edges(), before)

    def test_new_revision_replaces_edges(self) -> None:
        rel = copy.deepcopy(self.doc("REL-001"))
        rel["revision"] = 2
        rel["recorded_at"] = "2026-12-01T00:00:00Z"
        rel["predicate"] = "uses"
        self.store.put(rel)
        mine = [e for e in self.store.edges() if e["source_object_id"] == rel["id"]]
        self.assertEqual(len(mine), 1)
        self.assertEqual(mine[0]["predicate"], "uses")

    def test_edges_kind_filter(self) -> None:
        self.assertTrue(all(e["edge_kind"] == "evidence_link"
                            for e in self.store.edges(kind="evidence_link")))


class TestSchemaStore(unittest.TestCase):
    def test_examples_validate_and_unknown_type_is_reported(self) -> None:
        s = SchemaStore()
        for d in load_examples():
            self.assertEqual(s.validate(d), [], d["title"])
        self.assertEqual(s.validate({"object_type": "widget"})[0].split(":")[0], "object_type")
        self.assertEqual(s.validate({"id": "x"}), ["object_type: required"])


if __name__ == "__main__":
    unittest.main()
