"""Read all reachable Git blobs through a pipe. Emit locations, never matched text."""
import json,re,subprocess
from collections import Counter
from pathlib import Path
def git(*args):
    return subprocess.check_output(['git',*args])
patterns={
    'OpenAI-shaped key':rb'(?<![\w-])sk-(?:proj-|svcacct-)?[A-Za-z0-9_-]{20,}',
    'GitHub token':rb'(?:gh[pousr]_[A-Za-z0-9]{24,}|github_pat_[A-Za-z0-9_]{35,})',
    'AWS key ID':rb'\b(?:AKIA|ASIA)[A-Z0-9]{16}\b',
    'private key block':rb'-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----\r?\n[A-Za-z0-9+/=\r\n]{48,}',
    'password/token literal':rb'''(?i)\b(?:api_key|access_token|auth_token|client_secret|password|passwd)\s*[:=]\s*["']([a-z0-9_+/=-]{14,})["']'''}
patterns={k:re.compile(v) for k,v in patterns.items()}
paths={}
for line in git('rev-list','--objects','--all').splitlines():
    sha,_,name=line.partition(b' ')
    if name:paths[sha]=name.decode(errors='replace')
for line in git('ls-files','-s','-z').split(b'\0'):
    if line:
        header,name=line.split(b'\t',1)
        paths[header.split()[1]]=name.decode(errors='replace')
proc=subprocess.Popen(['git','cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
matches=[];blobs=0;total=0
for sha,name in paths.items():
    proc.stdin.write(sha+b'\n');proc.stdin.flush()
    header=proc.stdout.readline().split()
    data=proc.stdout.read(int(header[2]));proc.stdout.read(1)
    if header[1]!=b'blob':continue
    blobs+=1;total+=len(data)
    for label,pat in patterns.items():
        for m in pat.finditer(data):
            value=m.group(m.lastindex or 0)
            if value.lower() in [b'password',b'client_secret']:continue
            synthetic=any(s in value.lower() for s in [b'example',b'fake',b'dummy',b'canary',b'placeholder',b'synthetic',b'redacted',b'supersecret',b'test-',b'not-a-real'])
            matches.append(dict(type=label,path=name,blob=sha.decode(),line=data.count(b'\n',0,m.start())+1,marker='explicit fixture or placeholder' if synthetic else 'pattern only'))
proc.stdin.close();proc.wait()
for sha in {m['blob'] for m in matches}:
    path=next(m['path'] for m in matches if m['blob']==sha)
    cs=next((commit for commit in git('rev-list','--all','--',path).decode().splitlines() if subprocess.run(['git','rev-parse',commit+':'+path],capture_output=True).stdout.decode().strip()==sha),'unresolved')
    for m in matches:
        if m['blob']==sha:m['example_change_commit']=cs
print(json.dumps(dict(blobs=blobs,bytes_scanned=total,paths_are_representative=True,counts=Counter(m['type'] for m in matches),hits=matches,
    env_index=git('ls-files','--','.env').decode().splitlines(),env_history=git('log','--all','--format=%H','--','.env',':(glob)**/.env').decode().splitlines(),
    ignore_rule=git('check-ignore','-v','.env').decode().strip()),indent=2))

