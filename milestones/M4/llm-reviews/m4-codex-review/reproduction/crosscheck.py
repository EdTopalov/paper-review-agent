"""Cross-check primary localization, source existence, prices and published task means."""
from collections import defaultdict
from decimal import Decimal as D, ROUND_CEILING
from pathlib import Path
import csv,json,statistics
from companion.citations import parse_citations
from companion.tasks import load_tasks
from companion.tools import Snapshot
tasks={t['id']:t for t in load_tasks()}
snaps={k:Snapshot.load(k) for k in ('flask','requests')}
rows=list(csv.DictReader(open('/outputs/slots.csv')))
mismatches=[]; count=0; cells=0
for group in ('m3-eval','m3-replication'):
    root=Path('results',group)
    runs=[json.loads(i) for i in open(root/'runs.jsonl')]
    for r in runs:
        t=tasks[r['task_id']];snap=snaps[r['repo']]
        citations=parse_citations(r['answer'])
        valid=[c for c in citations if snap.check_ref(c.path,c.start,c.end)[0]]
        primary=[item['span'] for item in t['checklist'] if item.get('primary') and item['span']]
        local=any(c.path==p and c.start<=b+3 and c.end>=a-3 for c in valid for p,a,b in primary)
        events=[json.loads(i) for i in open(root/r['trace'])]
        seen=defaultdict(set)
        for e in events:
            for p,a,b in e.get('evidence',[]):seen[p].update(range(a,b+1))
        observed=sum(all(i in seen[c.path] for i in range(c.start,c.end+1)) for c in valid)
        total_n=0
        for e in events:
            if e['event']!='model_call':continue
            u=e['usage'];i=u['input_tokens'];c=u['cached_tokens'];w=u['cache_write_tokens'];o=u['output_tokens']
            x=D('2') if i>272000 else D('1')
            subtotal=((i-c-w)*D('.1')+c*D('.01')+w*D('.125'))*x+o*D('.5')*(D('1.5') if x==2 else 1)
            total_n+=int((subtotal*1000).to_integral_value(rounding=ROUND_CEILING))
        for k,value in dict(n_citations=len(citations),citation_validity=len(valid)/len(citations) if citations else 0,
            grounded_citation_rate=observed/len(valid) if valid else 0,localization=int(local),cost_usd=total_n/1e9).items():
            if abs(r[k]-value)>0.00000051:mismatches.append([group,r['trace'],k,value,r[k]])
        count+=1
    for t in csv.DictReader(open(root/'per_task.csv')):
        for v in ('agent','clarify','callers','verify'):
            s=[r for r in rows if r['group']==group and r['task']==t['task_id'] and r['variant']==v]
            for a,b in [('passes','passed'),('coverage','score'),('pass_rate','passed'),('cost_usd','cost'),('steps','steps'),
                ('model_calls','model_calls'),('tool_calls','tool_calls'),('input_tokens','input_tokens'),
                ('cached_tokens','cached_tokens'),('output_tokens','output_tokens'),('latency_s','latency')]:
                values=[float(r[b]) for r in s]
                actual=sum(values) if a=='passes' else statistics.mean(values)
                reported=float(t[v+'_'+a])
                if abs(actual-reported)>(0.000501 if a=='coverage' else .0000051):
                    mismatches.append([group,t['task_id'],v,a,actual,reported])
                cells+=1
print(json.dumps(dict(runs_checked=count,per_task_cells_checked=cells,mismatches=mismatches),indent=2))

