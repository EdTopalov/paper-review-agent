"""LIVE judge tests: real companion.judge.judge_answer (guarded call_model, gpt-6.1-sol), sequential,
with a $7-audit-ceiling check before every call. Usage: python -I judge_live.py <candidate_id>..."""
import json, sqlite3, sys, time
from dotenv import load_dotenv
load_dotenv("/home/masha1313/review/codebase-companion/.env", override=False)
from companion.judge import judge_answer
from companion.config import Settings
from companion.tasks import load_tasks
from companion.tools import Snapshot
DB = "/home/masha1313/review/.m4-audit-runtime/reviewer-budget/review.sqlite3"
OUT = "/home/masha1313/review/m4-claude-review/outputs/judge"
def headroom():
    db = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    spent = (db.execute("select opening_n from budget").fetchone()[0] + db.execute("select coalesce(sum(charged_n),0) from calls").fetchone()[0]) / 1e9
    held = db.execute("select coalesce(sum(reserved_n),0) from calls where charged_n is null").fetchone()[0] / 1e9
    return 7.0 - spent - held, spent, held
spec = json.load(open("/home/masha1313/review/m4-claude-review/reproduction/judge_candidates.json"))
task = next(t for t in load_tasks("eval") if t["id"] == spec["task"]); snap = Snapshot.load(task["repo"]); s = Settings()
for cid in sys.argv[1:]:
    h, spent, held = headroom()
    if h < 5.32:
        print(f"{cid}: REFUSED by audit guard (headroom {h:.6f} < 5.32)"); break
    c = spec["candidates"][cid]; t0 = time.time()
    try:
        j = judge_answer(task, c["answer"], snap, s)
        err = None
    except Exception as e:
        j, err = {}, f"{type(e).__name__}: {str(e)[:300]}"
    rec = {"candidate": cid, "task": task["id"], "judge_model": s.judge_model, "expected": c["expected"], "error": err,
           "wall_s": round(time.time() - t0, 2), **{k: j.get(k) for k in ("coverage", "critical_error", "recommendation", "claims_total", "claims_unsupported", "grounded_claim_precision", "items", "comment", "judge_cost_usd", "uncertain_reservations")}}
    open(f"{OUT}/{cid}.json", "w").write(json.dumps(rec, indent=1))
    h2, spent2, held2 = headroom()
    print(json.dumps({k: rec[k] for k in ("candidate", "error", "coverage", "critical_error", "recommendation", "claims_total", "claims_unsupported", "judge_cost_usd", "wall_s")}), f"| ledger spent {spent2:.6f} reserved {held2:.6f} headroom {h2:.6f}")
    if err: break
