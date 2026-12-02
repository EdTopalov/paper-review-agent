"""Exercise the frozen Requests Session using an in-memory adapter, with no network."""
from pathlib import Path
from unittest.mock import patch
import json
import requests
assert str(Path(requests.__file__).resolve()).startswith('/repo/data/snapshots/requests/')
class Transport(requests.adapters.BaseAdapter):
    def __init__(self):self.sent=[]
    def close(self): pass
    def send(self,request,**kwargs):
        self.sent.append([request.method,request.url,request.body])
        response=requests.Response()
        response.request=request
        response.url=request.url
        response.status_code=302 if len(self.sent)==1 else 200
        if response.status_code==302:response.headers['location']='/next'
        response._content=b''
        return response
for follow in (False,True):
    with requests.Session() as session:
        transport=Transport()
        session.mount('https://',transport)
        with patch.object(session,'resolve_redirects',wraps=session.resolve_redirects) as resolver:
            response=session.post('https://example.invalid/start',data={'x':'y'},allow_redirects=follow)
            print(json.dumps(dict(allow_redirects=follow,transport_calls=transport.sent,
                resolver_modes=[c.kwargs.get('yield_requests',False) for c in resolver.call_args_list],
                next_method=response.next.method if response.next else None)))

