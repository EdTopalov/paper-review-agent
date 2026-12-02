"""Summarize a companion JSONL trace: tool sequence, controller actions, gate, final status, totals."""
import json, sys
for path in sys.argv[1:]:
    ev = [json.loads(l) for l in open(path)]
    print(f"### {path.split('/')[-1]}")
    rs = next(e for e in ev if e['event'] == 'run_start')
    print(f"system={rs['system']} model={rs['model']} snapshot={rs['snapshot']} ticket={rs['ticket'][:100]!r}")
    for e in ev:
        if e['event'] == 'tool_call':
            print(f"  step {e['step']}: {e['tool']} {json.dumps(e['args'])[:140]}{' [REPEATED]' if e.get('repeated') else ''}")
        elif e['event'] == 'tool_result' and not e['ok']:
            print(f"     -> ERROR {e['error_kind']}: {e['observation'][:120]!r}")
        elif e['event'] == 'tool_result' and e.get('error_kind'):
            print(f"     -> {e['error_kind']}")
        elif e['event'] == 'controller' and e.get('action') not in ('budget_settled',):
            print(f"  [controller] {e.get('action')} {json.dumps({k:v for k,v in e.items() if k in ('why','decision','question','error','reason')})[:200]}")
        elif e['event'] == 'model_call':
            for d in e.get('decisions', []):
                if d['tool'] in ('finish', 'ask_user', 'assess_ticket'):
                    a = d['args']
                    print(f"  step {e['step']}: model -> {d['tool']} status={a.get('status')} decision={a.get('decision')} q={str(a.get('question'))[:150]!r}")
        elif e['event'] == 'gate':
            print(f"  [gate] {e['action']} n={e['n_citations']} invalid={e['invalid']} unobserved={e['unobserved']}")
        elif e['event'] == 'final':
            print(f"  FINAL status={e['status']} stop={e['stop_reason']} answer_chars={len(e['answer'])}")
        elif e['event'] == 'run_end':
            print(f"  totals={e['totals']}")
