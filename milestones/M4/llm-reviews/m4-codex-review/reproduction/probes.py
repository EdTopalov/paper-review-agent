"""Offline QA. All scripted calls explicit; preserve each response and event."""
import json,shutil,tempfile,subprocess
from pathlib import Path
from unittest.mock import patch
from companion import agent
from companion.tools import Snapshot,ToolError,TOOL_SCHEMAS,read_lines
from companion.config import Settings
from companion.llm import LLMResponse,ToolCall
from companion.trace import Tracer
from companion.tasks import get_task
from companion.worker import run_cancellable
from companion.judge import _cited_code
from companion.privacy import sanitize_api_items

ticket='Where is MAX_ITEMS defined, and what is its value?'
s=Settings()
p='sample.py'
def msg(name,args):
    raw=args if isinstance(args,str) else json.dumps(dict(reason='offline QA',**args))
    c=ToolCall('c',name,raw)
    return LLMResponse('',[c],[dict(type='function_call',name=name,arguments=raw,call_id='c')],dict(input_tokens=0,output_tokens=0,cached_tokens=0,reasoning_tokens=0),0,0)
def finish(a,status='complete'): return msg('finish',dict(answer=a,status=status))
def read():return msg('read_lines',dict(path=p,start=1,end=1))
def mockcase(label,snap,script,variant='agent',question=ticket,settings=s):
    tracer=Tracer(Path('/traces')/(label+'.jsonl'))
    with patch.object(agent,'call_model',side_effect=script):
        result=agent.run_agent(question,snap,settings,tracer,variant=variant)
    return dict(result=result,tools=[e['tool'] for e in tracer.events if e['event']=='tool_call'],
        decisions=[(e.get('action'),e.get('error_kind'),e.get('n_citations')) for e in tracer.events if e['event'] in ('gate','tool_result')])
def question_worker(conn,stopped,req):
    q='Which color should the CLI banner be?'
    conn.send(('question',q))
    reply=conn.recv()
    conn.send(('event',dict(event='tool_result',tool='ask_user',observation=reply,question=q)))
    conn.send(('result',dict(answer=reply,status='fixture',stop_reason='mock')))
    conn.close()
def main():
    scratch=Path(tempfile.mkdtemp())
    shutil.copyfile('/reproduction/sample.py',scratch/p)
    (scratch/'.env').write_text('API_KEY=M4_FAKE_SECRET_123')
    subprocess.run(['git','init','-q',str(scratch)],check=True)
    subprocess.run(['git','-C',str(scratch),'add',p,'.env'],check=True)
    snap=Snapshot.from_path(scratch)
    out={}
    out['privacy']=dict(allowed=snap.files(),tool=read_lines(snap,s,p,1,2)[0],
        transmitted_shape=sanitize_api_items([dict(role='user',content='API_KEY=M4_FAKE_SECRET_123')]))
    out['empty']=mockcase('empty',snap,[finish('')])
    out['uncited']=mockcase('uncited',snap,[finish('MAX_ITEMS is 99.')])
    out['wrong-cited']=mockcase('wrong-cited',snap,[read(),finish('MAX_ITEMS is 99. sample.py:1-1')])
    out['empty-ticket']=mockcase('empty-ticket',snap,[finish('','partial')],question='')
    out['repair']=mockcase('repair',snap,[read(),finish('sample.py:77-79 and absent.py:1'),finish('MAX_ITEMS is 7. sample.py:1-1')])
    out['caller']=mockcase('caller',snap,[msg('find_callers',dict(symbol='no_such_function')),finish('Unknown.','partial')],'callers')
    out['recover']=mockcase('recover',snap,[msg('search','{'),msg('read_lines',dict(path='absent.py',start=1,end=1)),
        msg('read_lines',dict(path=p,start=2,end=1)),msg('search',dict(query='NO_MATCH',path_filter=None)),read(),finish('MAX_ITEMS is 7. sample.py:1-1')])
    out['forced']=mockcase('forced',snap,[msg('search',dict(query='NO_MATCH',path_filter=None)),finish('Source unknown.','partial')],settings=Settings(max_tool_calls=1))
    task=get_task('R09')
    out['simulator'],_=run_cancellable('agent',task['ticket'],'requests',s,Path('/traces/simulator.jsonl'),
        user_reply=task['clarification'],_target=question_worker)
    source=Snapshot.load('requests')
    long=[f'src/requests/sessions.py:{n}' for n in range(711,723)]+['src/requests/sessions.py:737-742']
    longrange='src/requests/sessions.py:691-742'
    out['judge_order']=dict(original=long,late=_cited_code(' '.join(long),source),early=_cited_code(' '.join(long[-1:]+long[:-1]),source),
        longrange=longrange,clipped=_cited_code(longrange,source))
    out['schemas']=TOOL_SCHEMAS
    Path('/outputs/probes.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':main()

