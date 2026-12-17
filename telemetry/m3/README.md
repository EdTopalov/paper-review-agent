# Telemetry for paper-review-agent

I reran your code at commit `db434e4` unchanged: your final launcher (`runs/m3-final-agent-20261118-luna6/launcher.py --repeats 3 --execute`) with `gpt-6-luna`, for `agent`, `pyagent_react`, `deliberative_review` and `baseline`, 3 rounds each, on the benchmark core (64 tasks), selection (12 tasks) and your frozen M2 sample (20 papers). Before the run, a separate script replaced some of your functions in memory (`benchmark_runner.run_one` and `evaluation.run_review` for the run itself, `ModelCalls.call` for model calls, plus your tool calls and decisions) with versions that call your original code and also record what happened; cost was read from your own `estimated_cost_usd` counter before and after each call. Every model call, tool call and decision became one line in the file below, and all lines of one run share a `trace_id`.

## File

- `traces_instructor_reruns.jsonl.gz`: 1,152 reruns. The field `m3.stage` says which part of the launcher a run belongs to.

## Viewing the traces in Phoenix

The traces are meant to be viewed in Phoenix, an open-source UI for OpenTelemetry traces of LLM apps. Install it with `pip install arize-phoenix`, start it with `phoenix serve` and open http://localhost:6006 in the browser. Phoenix receives spans over OTLP at http://localhost:6006/v1/traces: read the file line by line, turn each line into an OTLP span with the same ids, times and attributes, and post them there into one Phoenix project. Every run then appears as one trace: the `run` span carries the task, variant, stage and result (`content_correct`, or verified citations for the M2 sample), and under it you can step through each model call with its prompt, token counts and cost, each tool call and each decision in the order they happened.

## Example: recording your own model calls

Run this in the same Python process before your launcher; every model call is then written to `llm_calls.jsonl`.

```python
import json
from paper_review import runner

original_call = runner.ModelCalls.call

def call_logged(self, *, retries=None, **request):
    response = original_call(self, retries=retries, **request)
    with open("llm_calls.jsonl", "a") as f:
        f.write(json.dumps({
            "model": request.get("model"),
            "input_tokens": response.usage.input_tokens,
            "output_tokens": response.usage.output_tokens,
        }) + "\n")
    return response

runner.ModelCalls.call = call_logged
# now start your launcher (runs/m3-final-agent-20261118-luna6/launcher.py)
```
