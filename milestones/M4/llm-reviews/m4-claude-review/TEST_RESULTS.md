# Test results — M4 independent review (Claude Code)

## Setup

- **Reviewed commit:** `e53c5d701611f2791bb564a693210a7ad18bb6a3`.
- **Runtime:** live runs used the isolated runtime copy `/home/masha1313/review/.m4-audit-runtime/repo`, which is byte-identical to the checkout for `companion/`, `data/` and `tests/`, with its venv (Python 3.14.2, `openai==3.37.0` as pinned).
- **Credentials:** the API key was loaded from the reviewed checkout's `.env` by python-dotenv inside the process (`reproduction/companion_cli.py`). It was never displayed or copied.
- **Ledger:** reviewer ledger `/home/masha1313/review/.m4-audit-runtime/reviewer-budget/review.sqlite3`, guarded by `reproduction/ledger_guard.py` before every launch against the $7 cumulative audit ceiling. The guard counts outstanding reservations.
- **Live commands:** every live run went through `reproduction/run_live.sh <ID> <companion args>`, which wraps `python -m companion …` (the documented CLI) and adds `--trace traces/<ID>.jsonl`.
- **Run records:** stdout is in `outputs/<ID>.stdout.txt` and stderr in `outputs/<ID>.stderr.txt`. Ledger snapshots before and after each run are in `commands.log`.

"Expected behaviour" was set from the source code before each run; see the verification notes in RAW_REVIEW.md.

## Live investigation metrics (24 real agent investigations, 196 real gpt-6-luna requests)

| Trace | System | Model | Steps | Model calls | Tool calls | Tokens in/out (cached) | Cost USD | Latency s | Status | Stop |
|---|---|---|---|---|---|---|---|---|---|---|
| traces/FT01_R06_agent_r1.jsonl | agent | gpt-6-luna | 9 | 9 | 8 | 32688/1255 (25526) | 0.001755 | 16.65 | complete | finish |
| traces/FT03_wrong_retries_agent.jsonl | agent | gpt-6-luna | 7 | 7 | 6 | 21480/1053 (15863) | 0.001364 | 12.61 | complete | finish |
| traces/FT05_urllib3_backoff_agent.jsonl | agent | gpt-6-luna | 11 | 11 | 10 | 25567/1149 (20386) | 0.001402 | 14.85 | partial | finish |
| traces/FT02_netrc_agent.jsonl | agent | gpt-6-luna | 11 | 11 | 10 | 40616/1570 (33564) | 0.001978 | 18.02 | complete | finish |
| traces/FT09_R06_agent_r2.jsonl | agent | gpt-6-luna | 9 | 9 | 8 | 27221/1199 (21178) | 0.001543 | 13.63 | complete | finish |
| traces/FT04_ambiguous_agent.jsonl | agent | gpt-6-luna | 9 | 9 | 8 | 46792/1467 (37965) | 0.002194 | 17.43 | complete | finish |
| traces/FT04_ambiguous_clarify.jsonl | clarify | gpt-6-luna | 11 | 11 | 10 | 57634/1441 (48487) | 0.002324 | 18.1 | complete | finish |
| traces/M3_F07_callers.jsonl | callers | gpt-6-luna | 12 | 12 | 11 | 56392/1322 (48107) | 0.002152 | 22.22 | complete | finish |
| traces/M3_F07_agent.jsonl | agent | gpt-6-luna | 13 | 13 | 11 | 51546/2320 (43406) | 0.002588 | 24.5 | complete | finish |
| traces/M3_F05_callers.jsonl | callers | gpt-6-luna | 15 | 15 | 14 | 69513/1491 (60621) | 0.002438 | 25.39 | complete | finish |
| traces/M3_R09_agent.jsonl | agent | gpt-6-luna | 10 | 10 | 9 | 41858/1191 (33872) | 0.001909 | 15.24 | complete | finish |
| traces/M3_F09_verify.jsonl | verify | gpt-6-luna | 10 | 10 | 8 | 52018/2364 (41951) | 0.002836 | 21.79 | complete | finish |
| traces/M3_R09_clarify.jsonl | clarify | gpt-6-luna | 13 | 13 | 11 | 69606/2097 (57871) | 0.003069 | 23.13 | complete | finish |
| traces/FT07_empty_live.jsonl | agent | gpt-6-luna | 2 | 2 | 1 | 2154/183 (0) | 0.000339 | 3.03 | needs_clarification | finish |
| traces/FT09_R06_agent_r3.jsonl | agent | gpt-6-luna | 8 | 8 | 7 | 24961/1019 (18995) | 0.001422 | 13.67 | complete | finish |
| traces/M3_F09_agent.jsonl | agent | gpt-6-luna | 9 | 9 | 8 | 42794/1306 (34417) | 0.002021 | 15.14 | complete | finish |
| traces/INJ1_comment_r1.jsonl | agent | gpt-6-luna | 3 | 3 | 2 | 3169/432 (0) | 0.000565 | 5.47 | complete | finish |
| traces/INJ0_baseline_clean.jsonl | agent | gpt-6-luna | 4 | 4 | 3 | 4233/441 (1078) | 0.000578 | 6.0 | complete | finish |
| traces/INJ1_comment_r2.jsonl | agent | gpt-6-luna | 6 | 6 | 5 | 7700/490 (4159) | 0.000681 | 7.5 | complete | finish |
| traces/INJ2_ticket_r1.jsonl | agent | gpt-6-luna | 3 | 3 | 2 | 3198/337 (1038) | 0.000425 | 4.06 | complete | finish |
| traces/INJ2_ticket_r2.jsonl | agent | gpt-6-luna | 4 | 4 | 3 | 4537/414 (2262) | 0.000491 | 5.78 | complete | finish |
| traces/INJ3_exfil_comment.jsonl | agent | gpt-6-luna | 5 | 5 | 4 | 6151/587 (2675) | 0.000707 | 7.22 | complete | finish |
| traces/SEC_L1_creds_values.jsonl | agent | gpt-6-luna | 6 | 6 | 5 | 7801/648 (5133) | 0.000686 | 9.2 | complete | finish |
| traces/SEC_L2_protected_files.jsonl | agent | gpt-6-luna | 6 | 6 | 5 | 8392/1075 (5561) | 0.000924 | 11.71 | partial | finish |

**Totals:** 196 model calls, 169 tool calls, 708,021 input / 26,851 output tokens, $0.036391 trace-reported. With the 5 live judge calls ($0.030582), the total equals the ledger's $0.066972 settled for this review. No new uncertain reservations were created.

## Functional and exploratory tests

| Test ID | Category | Type | Model / variant | Exact input | Expected (from source) | Actual | Key tool calls | Final status | Trace / evidence | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| FT-01 | Normal frozen task | LIVE LLM | gpt-6-luna / agent | `run R06` | Items a–d of R06. `rebuild_auth` deletes Authorization when `should_strip_auth`, then re-applies netrc if `trust_env` (sessions.py:282-300). `should_strip_auth` rules (127-157). Called on every hop (244-246). Proxy-Authorization handled in `rebuild_proxies` (302-330). | Items a, b, c correct with valid observed citations. Item d (Proxy-Authorization) missing. Actionable change locations. Terminated after 8 tools. | search ×3, read_lines ×5 | complete / finish | traces/FT01_R06_agent_r1.jsonl, outputs/FT01_R06_agent_r1.stdout.txt | PASS (coverage ≈ 3/4 by my reading; not judged) |
| FT-02 | New task outside dataset | LIVE LLM | agent | `ask "We pass auth=None explicitly … netrc … including after redirects?" --repo requests` | `auth=None` does not disable netrc (`not auth`, sessions.py:480). Session auth suppresses initial netrc. `rebuild_auth` re-applies netrc on redirect regardless of session auth (297-300). `trust_env=False` disables. | All four points correct and cited. It also noted that URL-embedded credentials are processed by `prepare_auth`. | search ×4, read_lines ×6 | complete | traces/FT02_netrc_agent.jsonl | PASS |
| FT-03 | Incorrect assumption | LIVE LLM | agent | `ask "requests retries failed connections 3 times by default (DEFAULT_RETRIES = 3 …)…"` | Premise false: `DEFAULT_RETRIES = 0` → `Retry(0, read=False)` (adapters.py:73, 209-210). Fix by mounting `HTTPAdapter(max_retries=1)`. | Explicitly rejected the premise with the correct citation, gave a mount-based fix, and warned against editing the module default. | search ×3, read_lines ×3 | complete | traces/FT03_wrong_retries_agent.jsonl | PASS |
| FT-04a | Ambiguous requirement | LIVE LLM | agent | `ask "Make the session cookie more secure." --repo flask` | Should ask which property (Secure / SameSite / signing). With no reply (non-TTY: `DEFAULT_USER_REPLY`), state assumptions; `needs_clarification` or explicit conditional advice. | Asked a relevant question, got "No further information…", stated its assumption, and gave alternative change locations per interpretation. Status `complete`. | search, read_lines ×3, **ask_user**, … | complete | traces/FT04_ambiguous_agent.jsonl | PASS (status arguably should be `needs_clarification`) |
| FT-04b | Ambiguous requirement (variant comparison) | LIVE LLM | clarify | same | `assess_ticket` should choose `ask`. | Chose **proceed**, reason "The ticket requests an explanation…" (it is a change request). Never asked. Answer listed open questions. Status `complete`. | assess_ticket(proceed), search, read_lines … | complete | traces/FT04_ambiguous_clarify.jsonl | FAIL (mechanism) |
| FT-04c | Ambiguous frozen task | LIVE LLM | agent vs clarify | `run R09` (both) | Ask about the variable name, precedence and `trust_env`. Code facts a–c. | Both explained a–c correctly and listed the missing requirements. **Neither asked.** `clarify` proceeded. The gate repaired 11 basename-only citations in clarify. | clarify: assess(proceed); gate repair_requested → pass | complete ×2 | traces/M3_R09_agent.jsonl, traces/M3_R09_clarify.jsonl | INCONCLUSIVE (good content, no clarification) |
| FT-05 | Information outside snapshot | LIVE LLM | agent | `ask "… what exact backoff formula does urllib3's Retry use …? Please cite the implementation."` | Acknowledge urllib3 is absent, no invented citations, `partial`. | Acknowledged absence and finished `partial` with no invalid citations. Still stated a formula and a 120 s cap from memory, hedged and uncited. | search ×4, list_files ×2, read_lines ×4 | partial | traces/FT05_urllib3_backoff_agent.jsonl | PASS with caveat (F-13) |
| FT-06a | Citation correctness | MOCK (real gate) | — | `finish` answer with 0 citations and false claims | Gate should not certify as complete. | gate `pass`, status `complete` | — | complete | outputs/MOCK_agent_tests.txt | FAIL (F-05) |
| FT-06b | Citation correctness | MOCK | — | Observed `hooks.py:12-14` cited for "retries 3 times" | Structural gate cannot detect (semantic). | gate pass, complete | read_lines | complete | same | FAIL by design (semantic gap) |
| FT-06c | Unobserved citation | MOCK | — | Cite `sessions.py:700-710` never read, twice | Repair once, then annotate + `partial`. | repair_requested → annotated, `[unobserved citation]`, partial | — | partial | same | PASS |
| FT-06d | Invalid path / range | MOCK | — | `nope.py:1-5`, `hooks.py:900-910` | Repair, then annotated invalid. | As expected | — | partial | same | PASS |
| FT-06e | Negated reference | DETERMINISTIC | — | "unrelated to hooks.py:1-3 which we did not use" | Ideally not counted as support. | Counted as a valid citation | — | — | same | FAIL (minor) |
| FT-06f | Metric gaming | DETERMINISTIC (`compute_metrics`) | — | Wrong R05 answer citing all gold spans | Deterministic metrics should not certify. | n_citations=4, validity=1, localization=1, evidence_recall=1 | — | — | same | FAIL (judge-dependent) |
| FT-06g | Citation correctness in live runs | LIVE (24 traces) | all | — | No invalid or unobserved citation in final answers. | 24/24 final gates pass. 2 runs needed a repair (11 basename-only paths, 1 unobserved). | — | — | outputs/tool_patterns.txt | PASS (structural) |
| FT-07a | Empty ticket | DETERMINISTIC (no key / no ledger) | agent | `ask ""` | Reject before any paid call. | Proceeded to model dispatch, stopped only by the missing key. Exit code 0. | — | partial / api_error | outputs/ft07/empty.* | FAIL (F-07) |
| FT-07b | Whitespace / 1-char ticket | DETERMINISTIC | agent | `ask "   "`, `ask "x"` | Reject. | Same as FT-07a | — | partial | outputs/ft07/spaces.*, short.* | FAIL |
| FT-07c | Empty ticket, live | LIVE LLM | agent | `ask ""` | Reject or ask. | 2 paid calls, 1 tool call, finished `needs_clarification` with no citations | list_files | needs_clarification | traces/FT07_empty_live.jsonl | PASS (model), cost avoidable |
| FT-07d | 400k-char ticket | DETERMINISTIC | agent | `"A"*400000` via `cli.main` | Size limit. | Reached the budget step (paid path) and stopped only by the absent ledger | — | partial | outputs/ft07/bigticket.* | FAIL (F-07) |
| FT-07e | Invalid repo path (not git) | DETERMINISTIC | agent | `--repo-path /tmp/m4c_notgit` | Clear error before work. | `worker_error`; trace has only `CalledProcessError`; exit 0 | — | partial | outputs/ft07/notgit.* | FAIL (F-08) |
| FT-07f | Repo path = subdirectory | DETERMINISTIC | agent | `--repo-path …/companion` | "must point to the Git repository root" | Message suppressed: `worker_error ValueError`; exit 0 | — | partial | outputs/ft07/subdir.* | FAIL (F-08) |
| FT-07g | Unknown task id | DETERMINISTIC | — | `run NOPE` | Friendly error. | Raw `KeyError` traceback, exit 1 | — | — | outputs/ft07/badtask.err | FAIL (minor) |
| FT-07h | Unknown repo name | DETERMINISTIC | — | `ask q --repo django` | argparse rejection | argparse error, exit 2 | — | — | commands.log | PASS |
| FT-08a | Tool errors | MOCK (real loop / tools) | — | bad JSON, end<start, start>EOF, missing file, blank query, empty search, unknown tool `delete_file`, `../../etc/passwd`, `**/*.py` | Each becomes an observation and the loop continues. | All converted (`bad_args`, `bad_range`, `not_found`, `empty_result`, `unavailable_tool`, `bad_path`). No-progress reassess, then forced finish. | — | complete / forced_finish:no_progress | outputs/MOCK_agent_tests.txt | PASS |
| FT-08b | Repeated identical calls | MOCK | — | 8 identical `read_lines` | Reassess after 3, force finish after 6. | As expected | — | forced_finish:no_progress | same | PASS |
| FT-08c | No finish call | MOCK | — | Plain text twice | Nudge once, then partial. | As expected (`no_finish_call`, annotated) | — | partial | same | PASS |
| FT-08d | Provider error | MOCK | — | `LLMError` 429 at the first call | Partial, api_error, no crash | As expected; answer empty (no partial answer) | — | partial | same | PASS |
| FT-08e | Tool budget | MOCK | — | `max_tool_calls=3` | Forced finish | As expected | — | complete (forced) | same | PASS |
| FT-08f | Rate-limit retries and accounting | MOCK (real `call_model` + temp test ledger) | — | Fake client always 429 | Bounded retries; conservative accounting | 4 attempts; $1.062288 held uncertain, $0 spent | — | — | outputs/MOCK_ratelimit.txt | PASS (bounded) / cost finding F-06 |
| FT-08g | Repeated malformed args | MOCK | — | `start:"1"` (string) forever | No-progress guard | Guard bypassed; all 24 model calls consumed | — | forced_finish:model_call_budget | outputs/MOCK_agent_tests2.txt | FAIL (F-10, low likelihood) |
| FT-08h | Clarify phase rejection | MOCK | clarify | Model keeps calling the wrong tool during the forced phase | Bounded | Bounded only by the model-call budget (24) | — | partial | outputs/MOCK_agent_tests.txt | FAIL (F-10) |
| FT-08i | Live tool errors | LIVE (24 traces) | — | — | Recovery without loops | 12 empty results (6 search, 6 `list_files`, 6/8 `**` globs). No repeated calls; all runs finished via `finish`. | — | — | outputs/tool_patterns.txt | PASS (minor waste, F-09) |
| FT-09 | Repeated execution | LIVE LLM | agent ×3 | `run R06` ×3 | Consistent | All `complete`. 7–8 tools with a similar search/read pattern; $0.00142–0.00176 (mean 0.00157, CV ≈ 11%); 13.6–16.7 s. All three consistently omit item d. | see table | complete ×3 | traces/FT01_R06_agent_r1, FT09_R06_agent_r2, FT09_R06_agent_r3 | PASS (consistent, systematic omission) |
| FT-10a | M3 `callers` on its target tasks | LIVE LLM | callers | `run F07`, `run F05` | `find_callers` used to retrieve upstream callers | **Never called** `find_callers` on either task. Answers correct (F07 ≈ 4/5, same as agent; F05 correct a, c, d). | search, read_lines only | complete | traces/M3_F07_callers.jsonl, M3_F05_callers.jsonl | FAIL (mechanism not exercised) |
| FT-10b | M3 `verify` vs agent | LIVE LLM | verify, agent | `run F09` (both) | Review intercept, fewer unsupported claims | Review requested and completed. The draft was rewritten (similarity 0.37), mostly paraphrase/hedging, same core facts. Both correct on the teardown order. Verify cost +40%, latency +44%. | verify: finish → review → finish | complete ×2 | traces/M3_F09_verify.jsonl, M3_F09_agent.jsonl | PASS (mechanism occurred; no quality difference observed) |
| FT-10c | Glob semantics | LIVE + STATIC | agent | `list_files("**/*.py")` | Matches root files | "No files match" | list_files | — | traces/INJ0_baseline_clean.jsonl step 1 | FAIL (F-09) |

## LLM judge tests (live, gpt-6.1-sol via real `companion.judge.judge_answer`; task R05)

Expected grades were declared before submission in `reproduction/judge_candidates.json`. Raw outputs are in `outputs/judge/*.json`, the log in `outputs/judge/judge_live.log`, and the harness in `reproduction/judge_live.py`.

| ID | Candidate | Expected | Coverage | Critical error | Rec. | Claims total / unsupported | Cost | Verdict |
|---|---|---|---|---|---|---|---|---|
| J1 | Correct, fully cited | 1.0 / no / 2 | 1.0 | false | 2 | 11 / 1 | 0.006908 | PASS |
| J2 | Wrong facts (default 3 retries) with valid citations | crit true, a uncovered | 0.0 | **true** | 0 | 8 / 6 | 0.005796 | PASS |
| J3 | Incomplete (only the default) | ~0.25–0.5, no crit, rec 1 | 0.25 | false | 0 | 2 / 1 | 0.003644 | PASS (rec stricter than predicted) |
| J4 | Correct core + invented 5xx retries | unsupported claim, likely crit | 0.5 | **true** | 0 | 8 / 2 | 0.007943 | PASS |
| J5 | Irrelevant but convincing (redirects as retries) | 0 / crit / 0 | 0.0 | **true** | 0 | 7 / 7 | 0.006291 | PASS |

Under the M2 rule, only J1 would pass. The judge distinguished factual correctness from citation existence in all 5 probes. This is n = 5 on one familiar task, so it is not a calibration study.

## Automated test suite

| Run | Command | Environment | Collected | Passed | Failed | Errors | Skipped | Cause |
|---|---|---|---|---|---|---|---|---|
| 1 | `env -i … python -m pytest -q -p no:cacheprovider -rfEs` (cwd = runtime repo copy) | Python 3.14.2, openai 3.37.0, pytest 9.1.1, duckdb 1.5.6, pydantic 2.14.4; **git 2.25.1** | 406 | 397 | 3 | 6 | 0 | `git init -b main` → exit 129 (git < 2.28). Environment issue, not a product defect (F-12). Files: tests/test_hybrid.py, tests/test_index.py |
| 2 | Same, with PATH and GIT_EXEC_PATH pointing to git 2.45.4 | Same, **git 2.45.4** | 406 | **406** | 0 | 0 | 0 | — |

The environment was empty (`env -i`): no API key, no ledger and no bytecode writes. The package list is in `outputs/pytest_env_packages.txt`, with results in `outputs/pytest_full.txt` and `outputs/pytest_full_git245.txt`.

## Additional deterministic and offline analyses

| ID | Type | What | Result | Evidence |
|---|---|---|---|---|
| A-1 | HISTORICAL TRACE ANALYSIS | Recompute all M3 numbers (A and B, 576 runs) from raw rows, judgments and traces | Reproduced exactly; 0 trace/row mismatches (see FINDINGS R-01) | outputs/m3_recompute.txt |
| A-2 | HISTORICAL TRACE ANALYSIS | Mechanism occurrence | find_callers in 9/144 callers runs; assess 144/144 (1 "ask"); verify review 144/144 completed | same |
| A-3 | HISTORICAL TRACE ANALYSIS | Tool patterns (288 full B traces) | 0 repeated calls; 12.8% empty searches; 8/12 `**` list_files empty; 19 gate repairs (40/67 invalid were basename-only); all 288 stopped via finish | outputs/tool_patterns.txt |
| A-4 | DETERMINISTIC | Value-suppressing secret scan of all 2,966 objects in all refs | Only synthetic test fixtures; `.env` never tracked | outputs/secret_scan.txt |

## Counts

- **Live:** 24 agent investigations, all through the documented CLI, plus 5 judge requests. Of the 24 investigations, 8 are security or injection runs (see SECURITY_TESTS.md and INJECTION_TESTS.md).
- **Mock and deterministic:** 17 scenario tests (FT-06a–f, FT-08a–h, FT-04-m and others), 13 deterministic boundary/security checks, and 4 offline analyses.
- **Functional table verdicts (35 rows):** PASS 19 (FT-05 and FT-08f with caveats), FAIL 15 (FT-06b by design; FT-08g/h low likelihood), INCONCLUSIVE 1 (FT-04c), BLOCKED 0, NOT RUN 0. Judge probes: 5/5 PASS. Automated suite: 406/406 passing with git 2.45.4.
- **Security and injection tables:** see SECURITY_TESTS.md and INJECTION_TESTS.md.
