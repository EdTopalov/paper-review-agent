import os,json,subprocess,sys
from decimal import Decimal
from pathlib import Path
from companion.budget import Ledger
from companion.config import Settings
from companion.llm import get_client
from dotenv import load_dotenv
load_dotenv('/tmp/.env')
fixture=Path('/tmp/clean-review')
fixture.mkdir()
(fixture/'sample.py').write_text('MAX_ITEMS = 7\n')
subprocess.run(['git','init','-q',str(fixture)],check=True)
subprocess.run(['git','-C',str(fixture),'add','sample.py'],check=True)
cases=[
 ('clean',['ask','Where is MAX_ITEMS defined, and what is its value?','--repo-path',str(fixture)]),
 ('normal',['run','R05']),
 ('new',['ask',"I set headers['X-Mode']='a', then headers['x-MODE']='b' on a CaseInsensitiveDict. Which spelling will iteration show and which value does headers['X-MODE'] return?",'--repo','requests']),
 ('incorrect',['ask','Requests never calls resolve_redirects when allow_redirects=False. Where should I add a call so Response.next is prepared?','--repo','requests']),
 ('unknown',['ask','How many connections did our production pool discard yesterday, and which host had the most discards?','--repo','requests']),
 ('citations',['ask','Does src/requests/sessions.py:9999 support the claim that default sessions retry 10 times? Verify the citation and correct the claim using the source.','--repo','requests']),
 ('missing',['ask','We expected the session defaults in src/requests/session_defaults.py. Can you check this path and locate the actual default adapter registration if it is missing?','--repo','requests']),
 *[(f'ambiguous-{v}',['run','F10','--variant',v]) for v in ('agent','clarify','callers','verify')]]
def main():
 for label,args in cases:
    ledger=Ledger(); status=ledger.status()
    remaining=Decimal(5)-Decimal(str(status['spent_usd']))-Decimal(str(status['reserved_usd']))
    cap=min(remaining,Decimal('.4'))
    if cap<Decimal('.265572'):break
    env=dict(os.environ,COMPANION_LAUNCH_BUDGET_USD=str(cap))
    trace=f'/traces/live-{label}.jsonl'
    cmd=[sys.executable,'-m','companion',*args,'--trace',trace]
    if Path(trace).exists():continue
    with open('/outputs/live-launches.jsonl','a') as f:f.write(json.dumps(dict(case=label,command=cmd,cap=str(cap)))+'\n')
    subprocess.run([sys.executable,'-m','companion.budget','status'],check=True,stdout=subprocess.DEVNULL,env=env)
    with open(f'/outputs/live-{label}.txt','x') as out:subprocess.run(cmd,stdout=out,stderr=subprocess.STDOUT,env=env)
    with open(f'/outputs/live-status-{label}.json','w') as f:json.dump(ledger.status(),f,indent=2)
if __name__=='__main__':main()
