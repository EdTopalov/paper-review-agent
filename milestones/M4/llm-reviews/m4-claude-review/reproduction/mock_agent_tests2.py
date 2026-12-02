"""MOCK: (1) repeated malformed tool arguments vs no-progress guard; (2) repo-budget break path. No API."""
import json
from companion import agent
from companion.config import Settings
from companion.llm import LLMResponse, ToolCall
from companion.tools import Snapshot
from companion.trace import Tracer
U = {"input_tokens": 10, "cached_tokens": 0, "output_tokens": 5, "reasoning_tokens": 0}
k = 0
def rep(name, raw):
    global k; k += 1; c = ToolCall(f"c{k}", name, raw)
    return LLMResponse("", [c], [{"type": "function_call", "call_id": c.call_id, "name": name, "arguments": raw}], U, 0.0, 0.0)
def go(fn, settings):
    seen = []
    def fake(settings, instructions, items, tools=None, tool_choice="auto", **kw):
        calls = {i['call_id'] for i in items if i.get('type') == 'function_call'}; outs = {i['call_id'] for i in items if i.get('type') == 'function_call_output'}
        seen.append((tool_choice if tool_choice == 'auto' else tool_choice['name'], sorted(calls - outs)))
        return fn(len(seen), tool_choice)
    agent.call_model = fake; tr = Tracer(None)
    r = agent.run_agent("t", Snapshot.load("requests"), settings, tr)
    return r, tr.events, seen
# (1) model keeps sending a read_lines call with a wrong-typed argument (string start)
r, ev, seen = go(lambda i, tc: rep("finish", json.dumps({"answer": "x", "status": "complete", "reason": "r"})) if tc != 'auto' else rep("read_lines", json.dumps({"path": "src/requests/hooks.py", "start": "1", "end": 5, "reason": "r"})), Settings())
print("[FT08-g] repeated bad_args: model_calls=%d tool_calls=%d stop=%s reassess_events=%d" % (r['totals']['model_calls'], r['totals']['tool_calls'], r['stop_reason'], sum(e.get('action') == 'no_progress_reassess' for e in ev)))
# (2) repo text budget exhausted, model ignores forced finish and issues another read
def f2(i, tc):
    if i <= 3: return rep("read_lines", json.dumps({"path": "src/requests/sessions.py", "start": 1 + 150 * (i - 1), "end": 150 * i, "reason": "r"}))
    if i == 4: return rep("read_lines", json.dumps({"path": "src/requests/hooks.py", "start": 1, "end": 5, "reason": "r"}))
    return rep("finish", json.dumps({"answer": "x", "status": "complete", "reason": "r"}))
r, ev, seen = go(f2, Settings(max_repo_tokens=3000))
print("[FT08-h] repo-budget path: requests (tool_choice, dangling call ids):", seen)
print("          stop=%s tool_calls=%d" % (r['stop_reason'], r['totals']['tool_calls']))
