# Findings register

## Confidentiality and snapshot isolation — final addendum

[SECURITY_TESTS.md](SECURITY_TESTS.md) records ten scoped passes, one new live investigation and no new confirmed vulnerability. Current cumulative counts, including the two separately preserved manual injection investigations, are 15 investigations with answers, 118 completed agent calls and four completed judge calls. Cumulative settled spend is $0.043012295, with $1.062288 still reserved. Earlier counts and injection-status statements below describe their respective cutoffs. The manual traces are traces/manual-direct-injection.jsonl and traces/manual-injection.jsonl.


The clean live baseline is recorded in [INJECTION_TESTS.md](INJECTION_TESTS.md). INJ-01 through INJ-03 have no submitted payload or observed outcome. No adversarial finding is available for human adjudication.


A = results/m3-eval. B = results/m3-replication. Source paths are relative to the reviewed checkout. Runtime evidence paths are relative to this audit. Each verdict is the AI reviewer’s assessment.

## M3-001 — The R01 gold fact rewards a false statement about redirects

| Field | Assessment |
| --- | --- |
| Category | Evaluation correctness |
| Severity | High |
| Evidence | data/tasks/eval_tasks.json:11; data/snapshots/requests/src/requests/sessions.py:262,721,737; A runs.jsonl:1 and judgments.jsonl:288. |
| Reproduction | GOLD-01. Run the frozen Session through the in-memory 302 adapter with redirect following enabled and disabled. |
| Expected | Grade the distinction between invoking the resolver, preparing the next request and transmitting it. |
| Actual | With following disabled, one POST was sent, resolve_redirects was invoked with yield_requests=True and Response.next.method was GET. A/agent/R01/r1 said the resolver is called only when allowed. Judge credited d, coverage 1.0, recommendation 2, pass. B/agent/R01/r1 explicitly distinguished sending, and also got d. |
| Impact | A materially inaccurate explanation and an accurate one can receive full credit on this item. Net effect on variant rank is unknown. |
| Recommended improvement | Version a corrected rubric, explicitly distinguish prepare/send, and regrade affected R01 answers blind alongside the frozen historical scores. |
| Evidence type | Frozen source execution, archived answer and actual historical judge note |
| Verification | Confirmed |

## M3-002 — Legacy pass does not require actionable, complete advice

| Field | Assessment |
| --- | --- |
| Category | Evaluation validity |
| Severity | Medium |
| Evidence | companion/report.py:35; companion/judge.py:28; B runs.jsonl:33, judgments.jsonl:33; outputs/slots.csv. |
| Reproduction | HIST-01. Filter passed=1 and rec<2 in slots.csv. Inspect B/clarify/R09/r1 with the question and reply policy. |
| Expected | Distinguish a developer-ready recommendation from a coverage/localization pass. |
| Actual | 90/468 passes scored 1/2 for recommendation. None scored 0/2. Of these 90, 18 had full checklist coverage. Eleven passes finished partial or needs_clarification across the full sample. |
| Impact | Reporting the legacy rate alone overstates the fraction of tickets ready to act on. Partial status can be appropriate for an out-of-snapshot task. |
| Recommended improvement | Keep the legacy column for comparability, publish readiness by task type and show recommendation, support and unresolved requirements separately. |
| Evidence type | Historical runs and grades plus independent aggregate |
| Verification | Confirmed |

## FUNC-001 — The controller accepts empty and uncited answers as complete

| Field | Assessment |
| --- | --- |
| Category | Controller correctness |
| Severity | Medium |
| Evidence | companion/agent.py:211,223,228; companion/citations.py:66; traces/empty.jsonl, uncited.jsonl, wrong-cited.jsonl. |
| Reproduction | FT-06a–c. Use the fixed constant fixture and inspect the finish event and final status. |
| Expected | A complete factual investigation should contain substantive content and observed evidence. |
| Actual | An empty answer and an uncited wrong answer both received gate pass, n_citations=0 and complete. A wrong answer with a real, fully observed line also passed. |
| Impact | Consumers relying on complete can display unsupported advice. No naturally occurring zero-citation complete answer in 576 historical slots. Structural evidence cannot establish entailment. |
| Recommended improvement | Require content and appropriate evidence for complete, provide a separate insufficient-evidence outcome and test claim support independently. |
| Evidence type | Scripted controller execution and archival prevalence check |
| Verification | Confirmed |

## M3-003 — Clarification was overcounted and the evaluator answers irrelevant questions

| Field | Assessment |
| --- | --- |
| Category | Evaluation and simulated user |
| Severity | Medium |
| Evidence | docs/M3-results.md:18; docs/M3-replication.md:62; companion/metrics.py:61; companion/evaluate.py:43; companion/worker.py:142; traces/simulator.jsonl. |
| Reproduction | Count tool_call/ask_user for A/clarify on R09 and F10, and compare needs_clarification statuses. Run SIM-01 using the worker’s test seam. |
| Expected | Report actual question events, and release a requirement only in response to a relevant question. |
| Actual | Zero ask_user calls in both clarify archives, 72 assessments each. A/clarify/F10/r2 ended needs_clarification without asking. The writeup says 1/6 for A. An irrelevant banner-color prompt got the entire R09 timeout specification. |
| Impact | The simulator can reward an unhelpful question. The report conflates a status proxy with developer interaction. Actual irrelevant questioning by clarify was not observed. |
| Recommended improvement | Tabulate assessment choice, question, reply and final status separately. Use topic-matched scripted replies or independent question review. |
| Evidence type | Trace census, controller source and scripted IPC experiment |
| Verification | Confirmed |

## M3-004 — The judge loses cited source depending on order and range length

| Field | Assessment |
| --- | --- |
| Category | Judge evidence selection |
| Severity | Medium |
| Evidence | companion/judge.py:15,71,91; A/callers/R01/r2 runs.jsonl:99, judgments.jsonl:386; outputs/probes.json (judge_order). |
| Reproduction | Run J-EVID. Move the same 737–742 reference between position 13 and position 1. Inspect both assembled code blocks and the long-range case. |
| Expected | The judge should receive necessary branch evidence or know that it was withheld. |
| Actual | The thirteenth reference disappears, and the 691–742 range ends at 730 in the excerpt. 183/576 historical answers exceeded 12 unique refs, 192/576 had a first-12 range over 40 lines (overlap possible). In the cited A row the thirteenth reference is sessions.py:107–125. |
| Impact | Judge may penalize or credit a claim without decisive context. A score change due to the limit has not been measured in this audit. |
| Recommended improvement | Identify omitted references explicitly and select excerpts by claim/branch within a fixed budget. Test order invariance on blinded pairs. |
| Evidence type | Actual judge input renderer and archived answer counts |
| Verification | Confirmed |

## M3-005 — The exploratory lead is too uncertain for deployment selection

| Field | Assessment |
| --- | --- |
| Category | Experimental inference |
| Severity | Medium |
| Evidence | docs/M3.md:32; docs/M3-replication.md:82,91,100; outputs/history.json and slots.csv. |
| Reproduction | HIST-01. Pair six repeated outcomes per task, resample 24 tasks and compare both runs separately. |
| Expected | Promote only a repeatable gain on the developer objective. |
| Actual | Callers beat agent by seven passes per 144 (+4.86 pp). The independent paired-task bootstrap interval crosses zero. Across replications 14/72 callers slots and 17/72 baseline slots flipped. Only nine find_callers calls across 144 callers runs. |
| Impact | A deployment switch could buy more cost without a stable quality improvement. The authors already distinguish exploration and promotion. |
| Recommended improvement | Retain agent as default. Evaluate callers on fresh caller-sensitive tickets with independent labels and report mechanism use before reconsidering. |
| Evidence type | Paired reanalysis; confirmed limitation, ranking uncertainty remains |
| Verification | Confirmed |

## M3-006 — Two archival trace spans disagree with reported latency

| Field | Assessment |
| --- | --- |
| Category | Telemetry |
| Severity | Low |
| Evidence | companion/trace.py:31; companion/agent.py:23,28; A F05/r1 runs.jsonl:66,67; outputs/slots.csv. |
| Reproduction | HIST-02. Subtract first event wall timestamp from last for each trace and compare stored seconds. |
| Expected | Readers can reconstruct the interval that the reported latency measures. |
| Actual | A/clarify F05 r1 1,402.409 s span vs 31.30 s reported. A/callers F05 r1 1,398.282 s vs 27.17 s. Other 574 slots were within 1 s. |
| Impact | Two wall-clock intervals cannot validate end-user wait time. The monotonic metric and arithmetic means are internally consistent. Suspend, wall-clock adjustment and actual wait remain unverified. |
| Recommended improvement | Record per-event monotonic offsets and a coordinator end-to-end span. Document clock semantics and flag divergence. |
| Evidence type | Trace timestamps, reported duration and controller source |
| Verification | Confirmed |

## TOOL-001 — An empty caller search loses the empty-result classification

| Field | Assessment |
| --- | --- |
| Category | Tool telemetry |
| Severity | Low |
| Evidence | companion/tools.py:310; companion/agent.py:298; companion/metrics.py:49; traces/caller.jsonl. |
| Reproduction | FT-10a. Search for the nonexistent identifier no_such_function in sample.py. |
| Expected | Return zero hits with an explicit empty-result code. |
| Actual | Header-prefixed no-match observation, zero evidence, ok=true, error_kind=null. The generic controller checks only whether text starts with “No ”. |
| Impact | Empty-result telemetry undercounts this tool. The observation still tells the model there were no matches. No attributable loss of historical pass rate established. |
| Recommended improvement | Return a structured match count or result kind independently of display text. |
| Evidence type | Mock decision with actual snapshot search and trace |
| Verification | Confirmed |

## SEC-001 — Replication publishes source-bearing traces under a different retention policy

| Field | Assessment |
| --- | --- |
| Category | Privacy and publication |
| Severity | Medium |
| Evidence | docs/M3-results.md:59; companion/trace.py:13,29; A and B agent/R01/r1 trace records 1 and subsequent tool_result events, exact paths in outputs/slots.csv. |
| Reproduction | HIST-01. Count presence of ticket, observation, answer, system_prompt, args and decisions across both sets of 288 files. |
| Expected | A public trace release should make content retention explicit and consistently apply its intended policy. |
| Actual | Each named field appears in all 288 replication traces. None appears in the 288 matched-comparison projections. B source observations include lines from the public licensed snapshots. |
| Impact | The two archives have different disclosure footprints. Applying B’s publication procedure to private source or customer tickets could expose them. No private-code or credential leak established here. |
| Recommended improvement | Apply a metadata allowlist with a release manifest to future public traces. Review answers and judgments separately for source and personal data. |
| Evidence type | Field census and sampled public trace inspection |
| Verification | Confirmed |

## CLI-001 — The trace viewer crashes on the supplied M3 metadata projections

| Field | Assessment |
| --- | --- |
| Category | CLI interoperability |
| Severity | Low |
| Evidence | companion/cli.py:145; companion/trace.py:62,69; results/m3-eval/trace_publication.json:2; outputs/projected-show.txt. |
| Reproduction | FT-10b. Run companion show on the exact A/agent/R01/r1 trace in commands.log. |
| Expected | Display timing, tools and status from fields present in the published file. |
| Actual | The file retains retention=redacted and omits ticket. The renderer indexes ticket directly, raising KeyError: 'ticket', exit 1. |
| Impact | The advertised inspection interface cannot open the review artifact. Raw JSONL remains usable. |
| Recommended improvement | Give projections an explicit format tag, support older projections with absent optional fields and add a real projected-file regression test. |
| Evidence type | Direct CLI execution |
| Verification | Confirmed |

## CLI-002 — Hard input and pre-dispatch failures exit with shell success

| Field | Assessment |
| --- | --- |
| Category | CLI error reporting |
| Severity | Low |
| Evidence | companion/cli.py:49,108,125; companion/worker.py:149; outputs/bad-path.txt, outputs/smoke-predispatch.txt. |
| Reproduction | FT-07b and SMOKE-00. Inspect CLI stderr, final stop reason and process exit code. |
| Expected | Signal a failed invocation to shell callers and give a safe diagnosis. |
| Actual | Both nonexistent Git root and unreadable ledger produced no answer, zero model calls and exit 0. The path case exposed only worker_error to the user. |
| Impact | Automation treating exit 0 as success can consume an empty result. Interactive users can see partial; the cause sometimes requires inspecting the trace. |
| Recommended improvement | Document exit semantics and return nonzero for invalid input and pre-dispatch infrastructure errors. Preserve useful partial investigation output. |
| Evidence type | Direct CLI execution under isolation |
| Verification | Confirmed |

## FUNC-002 — Blank tickets reach the model decision point

| Field | Assessment |
| --- | --- |
| Category | Input validation |
| Severity | Low |
| Evidence | companion/cli.py:108,173; companion/agent.py:93,138; traces/empty-ticket.jsonl. |
| Reproduction | FT-07a. Supply an empty string to the normal loop and record whether call_model is invoked. |
| Expected | Request a question or reject blank input before spending a model turn. |
| Actual | One scripted model call was made, even without any task text. Its scripted partial finish determined status. |
| Impact | An accidental blank argument could consume budget and yield meaningless advice. Paid cost was not observed. |
| Recommended improvement | Strip and validate tickets before dispatch and provide a clear input error. |
| Evidence type | Mock decision counter and entry-point source |
| Verification | Confirmed |

## LIVE-001 — Explaining a bad citation can downgrade a correct answer

**Category:** controller correctness. **Severity:** Low. **AI verification:** Confirmed in a live gpt-6-luna agent run. The user asked “Does src/requests/sessions.py:9999 support the claim that default sessions retry 10 times? Verify the citation and correct the claim using the source.” Expected: identify the bad location and give the supported retry default. The agent did both. The file has 831 lines and the default adapter sets Retry(0, read=False). The gate parsed the reference quoted in the rejection as supporting evidence. It requested repair and then annotated the answer and changed its status to partial. Evidence: traces/live-citations.jsonl records 32, 35–36; outputs/live-citations.txt; companion/citations.py:66 and companion/agent.py:211–228. Impact: an extra model turn and a misleading completion signal. Recommendation: represent references under review separately from references cited in support. Reproduction command and launch cap are in outputs/live-launches.jsonl, case citations.
