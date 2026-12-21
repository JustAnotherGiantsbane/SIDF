#!/usr/bin/env bash
# Walking-skeleton demo: put objects, record a revision, read them back as-of two cutoffs.
set -euo pipefail
cd "$(dirname "$0")/.."

DB="$(mktemp -d)/sidf-demo.db"
CLM="examples/15.3-object-trace/CLM-001.json"
ID="$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["id"])' "$CLM")"

python3 -m sidf --db "$DB" init-db

for name in ENT-ANALYST SRC-001 ART-001 CLM-001; do
  python3 -m sidf --db "$DB" put "examples/15.3-object-trace/$name.json" > /dev/null
done
echo "stored 4 objects (revision 1)"

# Record a second revision of the claim with a later knowledge time.
REV2="$(mktemp)"
python3 - "$CLM" "$REV2" <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
d["revision"] = 2
d["recorded_at"] = "2026-11-10T00:00:00Z"
d["updated_at"] = "2026-11-10T00:00:00Z"
d["verification_status"] = "corroborated"
json.dump(d, open(sys.argv[2], "w"), indent=2)
PY
python3 -m sidf --db "$DB" put "$REV2" > /dev/null
echo "stored revision 2 of the claim (verification_status=corroborated)"

for cutoff in 2026-11-06T00:00:00Z 2026-11-15T00:00:00Z; do
  python3 -m sidf --db "$DB" as-of "$cutoff" "$ID" \
    | python3 -c 'import json,sys; d=json.load(sys.stdin); print("as-of %s: revision %s, recorded %s, verification_status=%s" % (sys.argv[1], d["revision"], d["recorded_at"], d["verification_status"]))' "$cutoff"
done

echo "history revisions: $(python3 -m sidf --db "$DB" history "$ID" | python3 -c 'import json,sys; print([r["revision"] for r in json.load(sys.stdin)])')"
echo "edges: $(python3 -m sidf --db "$DB" edges | python3 -c 'import json,sys; print([e["edge_kind"] for e in json.load(sys.stdin)])')"
