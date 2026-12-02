"""Independent recomputation of M3 results from raw runs/judgments/traces (offline, no API).
Usage: python3 m3_recompute.py <repo_root>"""
import json, sys, random, statistics as st, math
from pathlib import Path
from collections import defaultdict, Counter
root = Path(sys.argv[1]); VARS = ['agent', 'clarify', 'callers', 'verify']
def rows(p): return [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()]
def load(name):
    d = root / 'results' / name
    runs = rows(d / 'runs.jsonl'); judg = rows(d / 'judgments.jsonl')
    keys = Counter((r['system'], r['task_id'], r['run']) for r in runs)
    dup = [k for k, c in keys.items() if c > 1]
    # successful judgment for the run's attempt; detect "latest row is error but earlier success" hazards
    ok = {}; latest = {}
    for j in judg:
        k = (j['system'], j['task_id'], j['run']); latest[k] = j
        if not j.get('error'): ok.setdefault(k, []).append(j)
    out = []
    for r in runs:
        k = (r['system'], r['task_id'], r['run'])
        js = [j for j in ok.get(k, []) if j.get('attempt_id') == r.get('attempt_id')]
        j = js[-1] if js else None
        hazard = j is not None and latest[k].get('error')
        p = None
        if r.get('error'): p = False
        elif j is not None:
            p = (j['coverage'] >= .75 and r['localization'] == 1 and not j['critical_error']
                 and r['n_citations'] > 0 and r['citation_validity'] == 1.0)
        out.append({**r, 'j': j, 'pass': p, 'hazard': hazard, 'multi_ok': len(js)})
    return d, out, dup
res = {}
for name in ['m3-eval', 'm3-replication']:
    d, R, dup = load(name)
    res[name] = R
    print(f"\n===== {name}: {len(R)} run rows, duplicates={dup}, run errors={sum(1 for r in R if r.get('error'))}")
    print("variant | judged | passes | pass% | crit | rec_mean | cov_mean | $/task | latency | steps | model_calls | tool_calls | in_tok | out_tok")
    for v in VARS:
        rs = [r for r in R if r['system'] == v]; J = [r for r in rs if r['j']]
        m = lambda f: st.mean(r[f] for r in rs)
        print(f"{v:8s}| {len(J)}/{len(rs)} | {sum(1 for r in rs if r['pass'])} | {100*sum(1 for r in rs if r['pass'])/len(rs):.1f} | "
              f"{sum(1 for r in J if r['j']['critical_error'])} | {st.mean(r['j']['recommendation'] for r in J):.2f} | {100*st.mean(r['j']['coverage'] for r in J):.1f} | "
              f"{m('cost_usd'):.5f} | {m('latency_s'):.1f} | {m('steps'):.1f} | {m('model_calls'):.1f} | {m('tool_calls'):.1f} | {m('input_tokens'):.0f} | {m('output_tokens'):.0f}")
    print("  latest-row-is-error-but-success-exists hazards:", sum(1 for r in R if r['hazard']), "| slots with >1 successful judgment:", sum(1 for r in R if r['multi_ok'] > 1))
    P = [r for r in R if r['pass']]
    print(f"  passes with status!=complete: {sum(1 for r in P if r['status']!='complete')} {Counter(r['status'] for r in P if r['status']!='complete')}")
    print(f"  passes with forced_finish: {sum(1 for r in P if r.get('forced_finish'))}; passes with recommendation==0: {sum(1 for r in P if r['j']['recommendation']==0)}; rec==1: {sum(1 for r in P if r['j']['recommendation']==1)}")
    amb = [r for r in R if r['category'] == 'ambiguous']
    print(f"  ambiguous-task runs: {len(amb)}; passes: {sum(1 for r in amb if r['pass'])}; passes WITHOUT clarification_ok: {sum(1 for r in amb if r['pass'] and not r.get('clarification_ok'))}")
    print(f"  all runs status: {Counter(r['status'] for r in R)}; partial runs that pass: {sum(1 for r in R if r['status']=='partial' and r['pass'])}")
    # trace cross-check + mechanism counts
    mism = Counter(); mech = defaultdict(Counter); ex = []
    for r in R:
        ev = rows(d / r['trace'])
        calls = [e for e in ev if e['event'] == 'model_call']; tcalls = [e for e in ev if e['event'] == 'tool_call']
        settled = sum(e['cost_usd'] for e in ev if e['event'] == 'controller' and e.get('action') == 'budget_settled')
        end = [e for e in ev if e['event'] == 'run_end'][-1]['totals']
        checks = {'model_calls': (len(calls), r['model_calls']), 'tool_calls': (len(tcalls), r['tool_calls']),
                  'cost': (round(settled, 6), round(r['cost_usd'], 6)), 'latency': (end['latency_s'], r['latency_s']),
                  'in_tok': (sum(e['usage']['input_tokens'] for e in calls), r['input_tokens'])}
        for k, (a, b) in checks.items():
            if (abs(a - b) > 2e-6 if k == 'cost' else a != b): mism[k] += 1; ex.append((r['system'], r['task_id'], r['run'], k, a, b))
        v = r['system']; tools = Counter(e['tool'] for e in tcalls)
        mech[v]['find_callers_calls'] += tools['find_callers']; mech[v]['runs_with_find_callers'] += bool(tools['find_callers'])
        mech[v]['assess'] += tools['assess_ticket']
        mech[v]['ask_user_runs'] += bool(tools['ask_user'])
        if r['category'] == 'ambiguous': mech[v]['ask_user_runs_on_ambiguous'] += bool(tools['ask_user'])
        mech[v]['review_requested'] += sum(1 for e in ev if e.get('action') == 'claim_review_requested')
        mech[v]['review_completed'] += sum(1 for e in ev if e.get('action') == 'claim_review_completed')
        mech[v]['gate_repairs'] += sum(1 for e in ev if e['event'] == 'gate' and e.get('action') == 'repair_requested')
        mech[v]['gate_annotated'] += sum(1 for e in ev if e['event'] == 'gate' and e.get('action') == 'annotated')
        mech[v]['zero_citation_answers'] += (r['n_citations'] == 0)
    print("  trace vs row mismatches:", dict(mism), ex[:5])
    for v in VARS: print("  mech", v, dict(mech[v]))
    # per-repetition pass rates
    for v in VARS:
        print(f"  {v:8s} per-repetition pass%:", [round(100*st.mean(bool(r['pass']) for r in R if r['system']==v and r['run']==k),1) for k in (1,2,3)])
# pooled
A, B = res['m3-eval'], res['m3-replication']
idx = lambda R: {(r['system'], r['task_id'], r['run']): bool(r['pass']) for r in R}
iA, iB = idx(A), idx(B); tasks = sorted({r['task_id'] for r in A})
print("\n===== POOLED (A+B)")
pooled = {}
for v in VARS:
    pooled[v] = {t: [iA[(v,t,k)] for k in (1,2,3)] + [iB[(v,t,k)] for k in (1,2,3)] for t in tasks}
    n = sum(sum(x) for x in pooled[v].values())
    reps = [100*st.mean(iA[(v,t,k)] for t in tasks) for k in (1,2,3)] + [100*st.mean(iB[(v,t,k)] for t in tasks) for k in (1,2,3)]
    flips = sum(iA[(v,t,k)] != iB[(v,t,k)] for t in tasks for k in (1,2,3))
    print(f"{v:8s} pooled {n}/144 = {100*n/144:.1f}% | 6 repetitions: mean {st.mean(reps):.1f} sd {st.stdev(reps):.1f} range {min(reps):.1f}-{max(reps):.1f} | A-vs-B slot flips {flips}/72 = {100*flips/72:.0f}%")
rng = random.Random(20261201)
for v in VARS[1:]:
    diffs = {t: st.mean(pooled[v][t]) - st.mean(pooled['agent'][t]) for t in tasks}
    obs = st.mean(diffs.values()); boots = []
    for _ in range(20000):
        s = [rng.choice(tasks) for _ in tasks]; boots.append(st.mean(diffs[t] for t in s))
    boots.sort(); lo, hi = boots[int(.025*len(boots))], boots[int(.975*len(boots))]
    better = sum(1 for d in diffs.values() if d > 0); worse = sum(1 for d in diffs.values() if d < 0)
    # exact sign test on tasks
    nn = better + worse; p = sum(math.comb(nn, i) for i in range(0, min(better, worse)+1)) / 2**nn * 2 if nn else 1
    print(f"{v:8s} vs agent: paired task diff {100*obs:+.1f} pp, bootstrap95 [{100*lo:+.1f}, {100*hi:+.1f}], tasks better/worse/same {better}/{worse}/{24-nn}, two-sided sign-test p={min(1,p):.3f}")
# Run-level between-run disagreement on ranking
for name, R in [('A', A), ('B', B)]:
    order = sorted(VARS, key=lambda v: -sum(1 for r in R if r['system']==v and r['pass']))
    print(f"ranking in run {name}: {order}")
# leave-one-task-out stability of callers > agent
flips = 0
for t in tasks:
    d = sum(sum(pooled['callers'][u]) - sum(pooled['agent'][u]) for u in tasks if u != t)
    flips += d <= 0
print("leave-one-task-out: callers<=agent in", flips, "of 24 omissions")
