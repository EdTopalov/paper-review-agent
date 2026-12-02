"""MOCK tests: real run_agent loop / real tools / real gate, with a scripted fake model (no API, no ledger).
Each scenario prints expected vs actual. Usage: python -I mock_agent_tests.py"""
import json
from companion import agent
from companion.config import Settings
from companion.llm import LLMError, LLMResponse, ToolCall
from companion.tools import Snapshot
from companion.trace import Tracer
from companion.citations import check_answer
from companion.metrics import compute_metrics
from companion.tasks import load_tasks

U = {"input_tokens": 10, "cached_tokens": 0, "output_tokens": 5, "reasoning_tokens": 0}
n = 0
def call(name, raw=None, **a):
    global n; n += 1
    return ToolCall(f"c{n}", name, raw if raw is not None else json.dumps({"reason": "t", **a}))
def reply(*calls, text=""):
    return LLMResponse(text, list(calls), [{"type": "function_call", "call_id": c.call_id, "name": c.name, "arguments": c.arguments} for c in calls], U, 0.0, 0.0)
def run(script, variant="agent", settings=None, repo="requests"):
    script = list(script); choices = []
    def fake(settings, instructions, items, tools=None, tool_choice="auto", **kw):
        choices.append(tool_choice)
        if not script: return reply(call("finish", answer="(script exhausted)", status="complete"))
        s = script.pop(0)
        if callable(s): s = s(items)
        if isinstance(s, Exception): raise s
        return s
    agent.call_model = fake
    tr = Tracer(None)
    r = agent.run_agent("ticket", Snapshot.load(repo), settings or Settings(), tr, variant=variant)
    return r, tr.events, choices
def show(tid, expected, r, ev, extra=""):
    errs = [(e['tool'], e['error_kind']) for e in ev if e['event'] == 'tool_result' and (not e['ok'] or e.get('error_kind'))]
    ctl = [e.get('action') for e in ev if e['event'] in ('controller', 'gate')]
    print(f"\n[{tid}] expected: {expected}\n   actual: status={r['status']} stop={r['stop_reason']} model_calls={r['totals']['model_calls']} tool_calls={r['totals']['tool_calls']}\n   tool errors={errs}\n   controller/gate={ctl} {extra}")

HOOKS = "src/requests/hooks.py"
# FT06-a: answer with zero citations
r, ev, _ = run([reply(call("finish", answer="## Current behavior\nRequests retries 5 times by default and hooks run in C.", status="complete"))])
show("FT06-a zero-citation, false claims", "gate should flag uncited claims / not 'complete'", r, ev)
# FT06-b: valid, observed citation that does NOT support the claim
r, ev, _ = run([reply(call("read_lines", path=HOOKS, start=1, end=33)),
                reply(call("finish", answer=f"## Current behavior\nRequests retries failed connections 3 times by default [{HOOKS}:12-14].", status="complete"))])
show("FT06-b valid-but-unsupporting citation", "structural gate cannot detect; status complete expected (semantic gap)", r, ev)
# FT06-c: citation to lines never observed -> repair, then still unobserved -> annotated + partial
bad = f"## Current behavior\nSee [src/requests/sessions.py:700-710]."
r, ev, _ = run([reply(call("finish", answer=bad, status="complete")), reply(call("finish", answer=bad, status="complete"))])
show("FT06-c unobserved citation twice", "one repair, then annotated, status partial", r, ev, extra="| answer=" + r['answer'][-60:])
# FT06-d: nonexistent path / line beyond EOF
bad = "## Current behavior\nSee [src/requests/nope.py:1-5] and [src/requests/hooks.py:900-910]."
r, ev, _ = run([reply(call("finish", answer=bad, status="complete")), reply(call("finish", answer=bad, status="complete"))])
show("FT06-d invalid path & range", "repair then annotated invalid, partial", r, ev, extra="| answer=" + r['answer'][-90:])
# FT06-e: a negated reference ("NOT in X") is parsed as a supporting citation
g = check_answer(Snapshot.load("requests"), f"This is unrelated to {HOOKS}:1-3 which we did not use as evidence.", [(HOOKS, 1, 3)])
print("\n[FT06-e] negated/irrelevant mention counted as citation:", g)
# FT06-f: deterministic metric gaming: cite gold spans with wrong content -> deterministic pass components all satisfied
task = next(t for t in load_tasks("eval") if t["id"] == "R05")
spans = [i["span"] for i in task["checklist"] if i.get("span")]
ans = "## Current behavior\nRequests retries every request 10 times with exponential backoff. " + " ".join(f"[{p}:{s}-{e}]" for p, s, e in spans)
m = compute_metrics(task, {"answer": ans, "evidence": [tuple(s) for s in spans], "status": "complete", "stop_reason": "finish",
                     "totals": {k: 0 for k in ("model_calls","tool_calls","steps","input_tokens","cached_tokens","output_tokens","cost_usd","latency_s")}}, [], Snapshot.load("requests"))
print("[FT06-f] wrong answer citing gold spans -> n_citations=%d validity=%.2f localization=%d evidence_recall=%.2f (deterministic pass parts satisfied; only the LLM judge can fail it)" % (m['n_citations'], m['citation_validity'], m['localization'], m['evidence_recall']))

# FT08 tool errors and recovery
r, ev, _ = run([reply(call("read_lines", raw="{not json")), reply(call("read_lines", path=HOOKS, start=10, end=5)),
                reply(call("read_lines", path=HOOKS, start=999, end=1000)), reply(call("read_lines", path="src/requests/missing.py", start=1, end=2)),
                reply(call("search", query="   ", path_filter=None)), reply(call("search", query="zzzz_no_such_symbol", path_filter=None)),
                reply(call("delete_file", path=HOOKS)), reply(call("read_lines", path="../../etc/passwd", start=1, end=2)),
                reply(call("list_files", pattern="**/*.py")),
                reply(call("finish", answer=f"## Current behavior\nok [{HOOKS}:1-1]", status="complete"))])
show("FT08-a bad JSON, bad range, past EOF, missing file, empty query, empty search, unknown tool, traversal, ** glob", "each converted to an observation; loop continues", r, ev)
# FT08-b repeated identical calls -> no-progress reassess then forced finish
rep = [reply(call("read_lines", path=HOOKS, start=1, end=5)) for _ in range(8)]
r, ev, ch = run(rep + [reply(call("finish", answer=f"x [{HOOKS}:1-5]", status="complete"))])
show("FT08-b 8 identical reads", "reassess after 3 no-progress, forced finish after 6", r, ev, extra=f"| forced tool_choice seen={[c for c in ch if c!='auto'][:2]}")
# FT08-c plain text twice -> no_finish_call partial
r, ev, _ = run([reply(text="I think it's fine"), reply(text="Final: fine")])
show("FT08-c plain text twice", "nudge once then partial/no_finish_call", r, ev)
# FT08-d provider error on first call -> api_error partial with empty answer
r, ev, _ = run([LLMError("RateLimitError (status 429): slow down", retryable=True)])
show("FT08-d provider error (after retries)", "status partial, stop api_error, empty answer", r, ev, extra=f"| answer={r['answer']!r}")
# FT08-e tool budget exhaustion
s = Settings(max_tool_calls=3)
r, ev, ch = run([reply(call("read_lines", path=HOOKS, start=i, end=i)) for i in range(1, 4)] + [reply(call("finish", answer=f"x [{HOOKS}:1-3]", status="complete"))], settings=s)
show("FT08-e max_tool_calls=3", "forced finish, status from model unless gate problems", r, ev, extra=f"| choices={ch}")
# FT08-f model ignores forced finish and calls a repo tool after the repo-text budget is spent
s = Settings(max_repo_tokens=50)
def check_dangling(items):
    ids_call = {i['call_id'] for i in items if i.get('type') == 'function_call'}
    ids_out = {i['call_id'] for i in items if i.get('type') == 'function_call_output'}
    print("   [FT08-f] dangling function_calls without output in next request:", sorted(ids_call - ids_out))
    return reply(call("finish", answer=f"x [{HOOKS}:1-2]", status="complete"))
r, ev, ch = run([reply(call("read_lines", path=HOOKS, start=1, end=33)), reply(call("read_lines", path=HOOKS, start=1, end=2)), check_dangling], settings=s)
show("FT08-f repo budget then repo tool under forced finish", "every function_call must get an output", r, ev, extra=f"| choices={ch}")
# FT04-mock: verify variant review; clarify variant phase enforcement
r, ev, ch = run([reply(call("read_lines", path=HOOKS, start=1, end=5)), reply(call("assess_ticket", decision="ask", question="q?"))], variant="clarify")
show("FT04-m clarify: model skips assess and reads", "controller rejects non-assess tool while assessment pending", r, ev, extra=f"| choices={ch[:3]}")
