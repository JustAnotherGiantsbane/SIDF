"""Command-line interface for the SIDF walking skeleton.

Usage examples:
    python -m sidf --db /tmp/sidf.db init-db
    python -m sidf --db /tmp/sidf.db put examples/15.3-object-trace/*.json
    python -m sidf --db /tmp/sidf.db get <uuid>
    python -m sidf --db /tmp/sidf.db as-of 2026-11-06T00:00:00Z
    python -m sidf --db /tmp/sidf.db edges
"""

from __future__ import annotations

import argparse
import json
import os
import sys

from .store import RevisionError, Store, ValidationFailed


def _print(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="sidf", description="SIDF walking-skeleton CLI")
    p.add_argument("--db", default=os.environ.get("SIDF_DB", "sidf.db"),
                   help="SQLite database path (default: $SIDF_DB or ./sidf.db)")
    sub = p.add_subparsers(dest="command", required=True)

    sub.add_parser("init-db", help="create tables, triggers and views (idempotent)")

    put = sub.add_parser("put", help="validate and append one object revision from a JSON file")
    put.add_argument("files", nargs="+")

    get = sub.add_parser("get", help="print the current revision of an object")
    get.add_argument("id")

    hist = sub.add_parser("history", help="print all recorded revisions of an object")
    hist.add_argument("id")

    asof = sub.add_parser("as-of", help="objects as known at a knowledge cutoff (recorded_at <= cutoff)")
    asof.add_argument("cutoff", help="RFC 3339 UTC timestamp, e.g. 2026-11-06T00:00:00Z")
    asof.add_argument("id", nargs="?", help="limit to one object id")
    asof.add_argument("--first-available-by", default=None,
                      help="also exclude objects whose first_available_at is later than this")

    edges = sub.add_parser("edges", help="print the derived edge index")
    edges.add_argument("--kind", choices=["relationship", "evidence_link"], default=None)

    sub.add_parser("rebuild-edges", help="recompute the edge index from relationship/evidence_link objects")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    store = Store(args.db)

    try:
        if args.command == "init-db":
            store.init_db()
            print(f"initialised {args.db}")
            return 0

        if args.command == "put":
            for f in args.files:
                with open(f, encoding="utf-8") as fh:
                    doc = json.load(fh)
                summary = store.put(doc)
                _print(summary)
            return 0

        if args.command == "get":
            doc = store.get(args.id)
            if doc is None:
                print(f"not found: {args.id}", file=sys.stderr)
                return 1
            _print(doc)
            return 0

        if args.command == "history":
            rows = store.history(args.id)
            if not rows:
                print(f"not found: {args.id}", file=sys.stderr)
                return 1
            _print(rows)
            return 0

        if args.command == "as-of":
            docs = store.as_of(args.cutoff, object_id=args.id,
                               first_available_by=args.first_available_by)
            if args.id is not None:
                _print(docs[0] if docs else None)
            else:
                _print(docs)
            return 0

        if args.command == "edges":
            _print(store.edges(kind=args.kind))
            return 0

        if args.command == "rebuild-edges":
            print(f"edges rebuilt: {store.rebuild_edges()}")
            return 0

    except ValidationFailed as exc:
        print(f"validation failed: {exc}", file=sys.stderr)
        return 2
    except RevisionError as exc:
        print(f"revision error: {exc}", file=sys.stderr)
        return 2
    finally:
        store.close()

    return 1


if __name__ == "__main__":
    sys.exit(main())
