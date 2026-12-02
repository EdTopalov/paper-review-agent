"""Read-only check of the reviewer ledger against the $7 cumulative audit ceiling."""
import json, sqlite3, sys
DB = "/home/masha1313/review/.m4-audit-runtime/reviewer-budget/review.sqlite3"
CEIL = 7.0
need = float(sys.argv[1]) if len(sys.argv) > 1 else 0.27
db = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
opening = db.execute("select opening_n from budget").fetchone()[0]
spent = (opening + db.execute("select coalesce(sum(charged_n),0) from calls").fetchone()[0]) / 1e9
held = db.execute("select coalesce(sum(reserved_n),0) from calls where charged_n is null").fetchone()[0] / 1e9
n = db.execute("select count(*) from calls").fetchone()[0]
head = CEIL - spent - held
print(json.dumps({"spent_usd": round(spent, 9), "reserved_usd": round(held, 9), "calls": n,
                  "audit_headroom_usd": round(head, 9), "required_usd": need}))
sys.exit(0 if head >= need else 3)
