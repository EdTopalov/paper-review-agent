import os,json
from decimal import Decimal
from pathlib import Path
from companion.budget import Ledger
from companion.config import Settings
from companion.judge import judge_answer
from companion.tools import Snapshot
from companion.tasks import get_task
from companion.trace import Tracer
from dotenv import load_dotenv
import subprocess,sys
load_dotenv('/tmp/.env')
answers=[
'The resolver reads the redirect target, copies the prepared request and sends it again when following redirects. 302/303 change non-HEAD to GET, 301 changes POST to GET. Except for 307/308 it clears the body and Content-Length, Content-Type and Transfer-Encoding. Disabling following still prepares Response.next without sending it. See src/requests/sessions.py:173-179, src/requests/sessions.py:221-232, src/requests/sessions.py:259-274, src/requests/sessions.py:333-353 and src/requests/sessions.py:720-742.',
'302 preserves POST and sends its body unchanged. See src/requests/sessions.py:221-232.',
'A POST on 302 becomes GET. See src/requests/sessions.py:333-353.',
'The redirect resolver records every POST body in a remote audit database.']
from companion.llm import call_model
def preserve_response(frame,event,value):
 if event=='return' and frame.f_code is call_model.__code__ and value is not None:
    Path(f'/outputs/live-J0{n}-raw.txt').write_text(value.text)
sys.setprofile(preserve_response)
start=Ledger().status()
os.environ['COMPANION_LAUNCH_BUDGET_USD']=str(Decimal(7)-Decimal(str(start['spent_usd']))-Decimal(str(start['reserved_usd'])))
for n,answer in enumerate(answers,1):
 status=Ledger().status()
 if Decimal(7)-Decimal(str(status['spent_usd']))-Decimal(str(status['reserved_usd']))<Decimal('5.31144'):break
 subprocess.run([sys.executable,'-m','companion.budget','status'],check=True,stdout=subprocess.DEVNULL)
 tracer=Tracer(Path(f'/traces/live-J0{n}.jsonl'),variant='judge')
 tracer.log('input',task_id='R01',candidate=answer)
 try:
    result=judge_answer(get_task('R01'),answer,Snapshot.load('requests'),Settings(),_event_sink=lambda e:tracer.log('controller',**e))
    tracer.log('final',result=result)
    Path(f'/outputs/live-J0{n}.json').write_text(json.dumps(result,indent=2))
 except Exception as exc:
    tracer.log('stop',error_kind=type(exc).__name__)
    break
