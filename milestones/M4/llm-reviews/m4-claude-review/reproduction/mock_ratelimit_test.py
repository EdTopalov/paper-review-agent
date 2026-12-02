"""MOCK: real call_model + real Ledger on a THROWAWAY temp test ledger (not a real budget) and a fake client
that always returns HTTP 429. Shows retries and what happens to reservations. No network."""
import os, tempfile
import httpx2 as httpx
from pathlib import Path
tmp = Path(tempfile.mkdtemp(prefix="m4c_mockledger_")); os.environ["COMPANION_BUDGET_DB"] = str(tmp / "test-only.sqlite3")
from companion import llm
from companion.budget import Ledger
from companion.config import Settings
from openai import RateLimitError
Ledger().initialize(0)
class FakeResponses:
    calls = 0
    def create(self, **kw):
        FakeResponses.calls += 1
        req = httpx.Request("POST", "https://api.openai.com/v1/responses")
        raise RateLimitError("rate limited", response=httpx.Response(429, request=req, headers={"retry-after": "0"}), body={"error": {"message": "Rate limit reached"}})
class FakeClient:
    responses = FakeResponses()
    def close(self): pass
llm.get_client = lambda s: FakeClient()
try:
    llm.call_model(Settings(), "sys", [{"role": "user", "content": "hi"}])
except llm.LLMError as e:
    print("LLMError:", str(e)[:120], "| retryable:", e.retryable)
s = Ledger().status()
print("provider attempts:", FakeResponses.calls, "| spent:", s['spent_usd'], "| retained reservations:", s['reserved_usd'], "| unsettled rows:", len(s['unsettled']))
print("=> per 429-failed call the ledger holds", round(s['reserved_usd'], 6), "USD until manual reconcile; launch cap $10 => ~", int(10 // s['reserved_usd']), "such failures exhaust a launch")
