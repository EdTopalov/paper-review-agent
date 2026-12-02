#!/usr/bin/env bash
# Usage: run_live.sh <test-id> <companion args...>   (guarded live run)
set -u
D=/home/masha1313/review/m4-claude-review
R=/home/masha1313/review/.m4-audit-runtime
id="$1"; shift
export COMPANION_BUDGET_DB=$R/reviewer-budget/review.sqlite3
before=$($R/venv/bin/python -I $D/reproduction/ledger_guard.py 0.30) || { echo "GUARD REFUSED: $before"; echo "$(date -Is) $id GUARD_REFUSED $before" >> $D/commands.log; exit 3; }
cd $D/work
start=$(date +%s.%N)
$R/venv/bin/python -I $D/reproduction/companion_cli.py "$@" --trace $D/traces/$id.jsonl > $D/outputs/$id.stdout.txt 2> $D/outputs/$id.stderr.txt
rc=$?
end=$(date +%s.%N)
after=$($R/venv/bin/python -I $D/reproduction/ledger_guard.py 0)
{ echo "$(date -Is) $id rc=$rc wall=$(echo "$end-$start"|bc)s cmd: companion $* --trace traces/$id.jsonl"; echo "  ledger_before=$before"; echo "  ledger_after=$after"; } >> $D/commands.log
tail -8 $D/outputs/$id.stdout.txt; echo "rc=$rc"; echo "before=$before"; echo "after=$after"
