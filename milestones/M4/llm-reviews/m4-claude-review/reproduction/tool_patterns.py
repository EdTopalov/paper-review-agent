"""Tool-use pattern statistics from full (run B) traces + reviewer live traces. Offline."""
import json, sys, glob, re
from collections import Counter
def stats(files, label):
    tools = Counter(); empty = Counter(); rep = 0; calls = 0; lf_star = [0, 0]; reassess = 0; repairs = Counter(); runs_repair = 0; basename_inv = 0
    ask_runs = 0; forced = Counter(); n = 0
    for f in files:
        ev = [json.loads(l) for l in open(f)]; n += 1; pending = {}
        for e in ev:
            if e['event'] == 'tool_call':
                tools[e['tool']] += 1; calls += 1; rep += bool(e.get('repeated')); pending = e
            if e['event'] == 'tool_result' and e.get('error_kind') == 'empty_result':
                empty[e['tool']] += 1
                if e['tool'] == 'list_files' and '**' in json.dumps(pending.get('args', {})): lf_star[0] += 1
            if e['event'] == 'tool_call' and e['tool'] == 'list_files' and '**' in json.dumps(e.get('args', {})): lf_star[1] += 1
            if e['event'] == 'controller' and e.get('action') == 'no_progress_reassess': reassess += 1
            if e['event'] == 'gate' and e.get('action') == 'repair_requested':
                runs_repair += 1
                for i in e.get('invalid', []):
                    repairs['invalid'] += 1; basename_inv += '/' not in i['citation'].split(':')[0]
                repairs['unobserved'] += len(e.get('unobserved', []))
            if e['event'] == 'run_end': forced[e.get('stop_reason')] += 1
        ask_runs += any(e['event'] == 'tool_call' and e['tool'] == 'ask_user' for e in ev)
    print(f"== {label}: runs={n} tool_calls={calls} repeated={rep} ({100*rep/max(calls,1):.1f}%)")
    print("  tool usage:", dict(tools.most_common()))
    print("  empty results by tool:", dict(empty), f"| list_files with '**': {lf_star[1]} calls, {lf_star[0]} returned empty")
    print(f"  no_progress_reassess events={reassess}; runs with gate repair={runs_repair}; repaired citations={dict(repairs)}; invalid citations lacking a directory (basename-only)={basename_inv}")
    print("  stop reasons:", dict(forced))
stats(sorted(glob.glob(sys.argv[1] + '/results/m3-replication/traces/*/*.jsonl')), 'M3 run B (288 full traces)')
stats(sorted(glob.glob('/home/masha1313/review/m4-claude-review/traces/*.jsonl')), 'reviewer live traces')
