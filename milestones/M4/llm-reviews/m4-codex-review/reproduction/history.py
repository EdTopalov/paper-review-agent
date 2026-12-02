"""Independently join slots and calculate scores, counts and time differences."""
import csv, json, statistics, random, math
from collections import Counter, defaultdict
from pathlib import Path
from companion.citations import parse_citations
from companion.judge import MAX_CITED, MAX_LINES_PER_CITE

def rows(path):
    return [json.loads(x) for x in path.read_text().splitlines() if x.strip()]

fields = []
result = []
tool_counts = defaultdict(Counter)
exceptions = []
obs_asks = []
archives = {}
for group in ('m3-eval','m3-replication'):
    root = Path('results') / group
    runs, judgments = rows(root/'runs.jsonl'), rows(root/'judgments.jsonl')
    latest = {(j['system'],j['task_id'],j['run'],j['attempt_id']):(i,j) for i,j in enumerate(judgments,1)}
    retained = Counter()
    for i,r in enumerate(runs,1):
        variant,task,rep = r['system'],r['task_id'],r['run']
        ji,j = latest[variant,task,rep,r['attempt_id']]
        assert not j.get('error')
        events = rows(root/r['trace'])
        for field in ('ticket','observation','answer','system_prompt','decisions','args'):
            retained[field] += any(field in e for e in events)
        model = [e for e in events if e['event']=='model_call']
        tools = [e for e in events if e['event']=='tool_call']
        controls = [e for e in events if e['event']=='controller']
        results = [e for e in events if e['event']=='tool_result']
        tool_counts[(group,variant)].update(e['tool'] for e in tools)
        settled = sum(e['cost_usd'] for e in controls if e['action']=='budget_settled')
        score = sum(t['covered'] for t in j['items']) / len(j['items'])
        passed = score>=.75 and r['localization']==1 and r['n_citations']>0 and r['citation_validity']==1 and not j['critical_error']
        counter = dict(steps=max(e.get('step',0) for e in events), model_calls=len(model), tool_calls=len(tools),
            **{k:sum(e['usage'][k] for e in model) for k in ('input_tokens','output_tokens','cached_tokens')})
        disagreed = [k for k,n in counter.items() if r[k]!=n]
        if abs(settled-r['cost_usd'])>0.00000051: disagreed.append('settled_cost')
        if score!=j['coverage']: disagreed.append('coverage')
        if disagreed: exceptions.append([group,variant,task,rep,disagreed])
        elapsed = events[-1]['ts'] - events[0]['ts']
        delta = elapsed-r['latency_s']
        ask = [e for e in tools if e['tool']=='ask_user']
        if ask:
            obs_asks.append(dict(group=group,variant=variant,task=task,rep=rep,trace=r['trace'],
                questions=[e.get('args',{}).get('question') for e in ask],
                answers=[e.get('observation','').split('[budget:')[0].strip() for e in results if e['tool']=='ask_user']))
        cites = parse_citations(r['answer'])
        result.append(dict(group=group,variant=variant,task=task,rep=rep,run_line=i,judge_line=ji,trace=r['trace'],
            **counter,cost=r['cost_usd'],settled_cost=round(settled,9),latency=r['latency_s'],event_span=round(elapsed,3),
            delta=round(delta,3),max_ts_backstep=round(max(0,max(a['ts']-b['ts'] for a,b in zip(events,events[1:]))),3),
            score=score,passed=int(passed),rec=j['recommendation'],critical=int(j['critical_error']),precision=j['grounded_claim_precision'],
            status=r['status'],stop=r['stop_reason'],asks=len(ask),assess_ask=sum(e.get('action')=='ticket_assessed' and e.get('decision')=='ask' for e in controls),
            assess=sum(e.get('action')=='ticket_assessed' for e in controls),review=sum(e.get('action')=='claim_review_completed' for e in controls),
            caller=sum(e['tool']=='find_callers' for e in tools),repeats=sum(e['repeated'] for e in tools),errors=sum(not e['ok'] for e in results),
            reassess=r['reassess'],no_progress_finish=int(r['stop_reason']=='forced_finish:no_progress'),
            omitted=max(0,len(cites)-MAX_CITED),clipped=sum(c.end-c.start+1>MAX_LINES_PER_CITE for c in cites[:MAX_CITED]),
            citations=len(cites),grounded=r['grounded_citation_rate']))
    archives[group]=dict(runs=len(runs),judgments=len(judgments),failed_judgments=sum(bool(j.get('error')) for j in judgments),
        unknown_cost_failed_judgments=sum(bool(j.get('error')) and j.get('judge_cost_usd') is None for j in judgments),
        trace_fields_in_files=retained)
with open('/outputs/slots.csv','w') as f:
    w=csv.DictWriter(f,result[0]);w.writeheader();w.writerows(result)
variants=['agent','clarify','callers','verify']
summary={}
outcomes={}
for v in variants:
    selected=[r for r in result if r['variant']==v]
    buckets={}
    for group in (*archives,'pooled'):
        s=[r for r in selected if group=='pooled' or r['group']==group]
        buckets[group]={'n':len(s),'pass':sum(r['passed'] for r in s),'critical':sum(r['critical'] for r in s),
            'passed_rec_lt_2':sum(r['passed'] and r['rec']<2 for r in s),'passed_rec_0':sum(r['passed'] and r['rec']==0 for r in s),
            'ambig_ask_slots':sum(r['asks']>0 and r['task'] in ('R09','F10') for r in s),
            **{k:round(statistics.mean(r[k] for r in s),8) for k in ('score','steps','tool_calls','model_calls','input_tokens','output_tokens','cost','latency','precision')},
            **{k:sum(r[k] for r in s) for k in ('caller','review','assess','assess_ask','repeats','errors','reassess','no_progress_finish')},
            'n_time_delta_gt_1s':sum(abs(r['delta'])>1 for r in s),'max_abs_delta':max(abs(r['delta']) for r in s),
            'n_omitted':sum(r['omitted']>0 for r in s),'n_clipped':sum(r['clipped']>0 for r in s)}
    a,b=[{(r['task'],r['rep']):r['passed'] for r in selected if r['group']==g} for g in archives]
    buckets['flips']=sum(a[k]!=b[k] for k in a)
    tasks=sorted({k[0] for k in a})
    hits=[sum(a[t,i]+b[t,i] for i in (1,2,3)) for t in tasks]
    buckets['all_k']=[statistics.mean(math.comb(n,k)/math.comb(6,k) for n in hits) for k in (1,2,3)]
    outcomes[v]=hits
    summary[v]=buckets
for v in variants[1:]:
    rng=random.Random(2026)
    diffs=[(x-y)/6 for x,y in zip(outcomes[v],outcomes['agent'])]
    samples=sorted(sum(rng.choices(diffs,k=len(diffs)))/len(diffs) for _ in range(20000))
    summary[v]['paired_task_bootstrap']=[round(100*x,3) for x in (statistics.mean(diffs),samples[499],samples[19499])]
Path('/outputs/history.json').write_text(json.dumps(dict(archives=archives,summary=summary,exceptions=exceptions,
    tool_counts={str(k):v for k,v in tool_counts.items()},historical_questions=obs_asks),indent=2))

