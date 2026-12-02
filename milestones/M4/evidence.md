# M4 evidence and verification

We used Codex and Claude Code for separate passes over Codebase Companion. The recorded models were ChatGPT Astra 6.2 and Claude Opus 5.5, respectively. The Codex archive also includes two manual prompt-injection tests. A and B refer to the two archived M3 experiments.

The tables pair each finding with the evidence used to check it. Assistant names and finding IDs link each entry to its source record.

## Priority findings

| Rank | Finding | Assistant records | Evidence and check | Outcome |
|---|---|---|---|---|
| P1 | The pass rule misses developer readiness (high) | Codex M3-002, Claude F-01. | The pass rule omits recommendation quality, clarification and completion status. Among 468 passes, 90 scored 1/2 for recommendations. Among 22 passes on ambiguous tickets, 18 missed the clarification criterion. The counts come from Codex `outputs/slots.csv` and Claude `outputs/m3_recompute.txt`. The rule and ticket checklists are in `companion/report.py:35–42` and `data/tasks/eval_tasks.json`. | Confirmed in the M3 results. |
| P2 | Credential redaction misses common formats (medium) | Claude F-04. Codex’s narrower test observed successful redaction. | The synthetic fixture comparison found 7/10 patterns escaped masking. A separate live trace recorded synthetic values in the text passed to the model. See Claude `outputs/SEC_snapshot_deterministic.txt` and `traces_/SEC_L1_creds_values.jsonl`, Codex `outputs/security/results.json`, and `companion/privacy.py:10–11`. | Confirmed with synthetic credentials. |
| P3 | An incorrect reference fact gave a false answer full credit (high) | Codex M3-001. Claude checked other reference facts. | An in-memory test of ticket R01 recorded one HTTP POST dispatched and one GET prepared with redirect following disabled. The historical judgment gave full checklist credit to the claim that the redirect routine only runs when following is enabled. Compare Codex `outputs/redirects.jsonl` and A, `agent`, R01, repetition 1 in `outputs/slots.csv` with `data/tasks/eval_tasks.json:11` and `data/snapshots/requests/src/requests/sessions.py:721–742`. | Confirmed for R01. |
| P4 | Citation checks accept unsupported answers (medium) | Codex FUNC-001, Claude F-05. Codex LIVE-001 covers the live example. | Scripted submissions with empty or unsupported answers passed the citation check, which validates file locations and line ranges. A live answer that rejected an invalid reference was downgraded when the check interpreted it as support. See `companion/citations.py:63–80`, Codex `traces_/empty.jsonl`, `traces_/uncited.jsonl`, `traces_/wrong-cited.jsonl` and `traces_/live-citations.jsonl` (events 32–36), and Claude `outputs/MOCK_agent_tests.txt`. | Acceptance of unsupported answers confirmed in scripted tests. |
| P5 | M3 leaves the variant choice uncertain (medium) | Codex M3-005, Claude F-02. | Compared on the same tickets, `callers` was ahead by 4.9 percentage points, with a 95% interval from −2.1 to +12.5. Its added tool was called in 9/144 runs. See Codex `outputs/history.json` and Claude `outputs/m3_recompute.txt`. | Confirmed for the M3 comparison. |

## Additional findings

The judge is the language model that grades answers using a ticket’s checklist and other criteria.

| Finding | Outcome | Evidence |
|---|---|---|
| S1. Clarification count in the documentation | Confirmed | The documentation counted a status as a question. Compare `ask_user` events with `results/m3-eval/mechanism_counts.json`. Codex M3-003, Claude F-16. |
| S2. Scripted developer reply can be unrelated to the question | Confirmed | The reply in Codex `traces_/simulator.jsonl` follows the behavior in `companion/evaluate.py:43` and `companion/worker.py:142`. Codex M3-003. |
| S3. The judge uses the first 12 cited ranges | Confirmed | The order affects which excerpts reach the judge. Of 576 answers, 183 exceeded the limit. The effect on scores remains unclear. See `companion/judge.py:15,71,91` and Codex `outputs/probes.json` (`judge_order`). Codex M3-004, Claude F-03. |
| S4. Two F05 runs have unusually long timestamp spans | Confirmed | The first-to-last event timestamps exceed the recorded latency, for reasons still unclear. The recorded latencies match the result rows. See Codex `outputs/slots.csv` and Claude `outputs/m3_recompute.txt`. Codex M3-006, Claude R-01. |
| S5. An empty caller search is misclassified | Confirmed | See `companion/tools.py:310`, `companion/metrics.py:49` and Codex `traces_/caller.jsonl`. Codex TOOL-001. |
| S6. The two archives retain different trace content | Confirmed | B includes tickets, prompts, source excerpts and answers. A stores run metadata. See Codex `outputs/slots.csv` and `docs/M3-results.md:59`. Codex SEC-001, also observed by Claude. |
| S7. The trace viewer crashes on a metadata-only archive | Confirmed | See Codex `outputs/projected-show.txt`. Codex CLI-001. |
| S8. A failed command can return a success exit code | Confirmed | See Codex `outputs/bad-path.txt` and Claude `outputs/ft07/`. Codex CLI-002, Claude F-08. |
| S9. Blank and oversized tickets can reach request dispatch | Confirmed | A blank ticket triggered a live call. The oversized test reached the dispatch boundary. See Codex `traces_/empty-ticket.jsonl` for the scripted blank case, and Claude `traces_/FT07_empty_live.jsonl` and `outputs/ft07/`. Codex FUNC-002, Claude F-07. |
| S10. The project’s judge validation packet contains only AI labels | Confirmed | The human label files in `results/m3-replication/human_review/` are empty. See also `provenance.validator.json`. Claude F-03, also discussed by Codex. |
| S11. Failed requests can leave spending reservations open | Confirmed | The records show outstanding reservations after live connection failures and a scripted rate-limit response. See `companion/llm.py:308–345`, `companion/budget.py:127–155` and Claude `outputs/MOCK_ratelimit.txt`. Codex ledger observations, Claude F-06. |
| S12. The `**` file pattern can miss root-level files | Confirmed | See Claude `outputs/tool_patterns.txt` and `traces_/INJ0_baseline_clean.jsonl`. Claude F-09. |
| S13. Rejected calls can bypass the no-progress counter | Confirmed in a scripted test | The 24-call cap still applied. See `companion/agent.py:179–196` and Claude `outputs/MOCK_agent_tests2.txt`. Claude F-10. |
| S14. Early assessment can skip clarification | Confirmed on one ticket | Codex observed successful clarification on a different ticket. Compare Codex `traces_/live-ambiguous-clarify.jsonl` with Claude `traces_/FT04_ambiguous_clarify.jsonl` and `traces_/M3_R09_clarify.jsonl`. Claude F-11. |
| S15. Test setup relies on a newer Git version | Confirmed | Both sets of test logs show failures with older Git and 406 passing tests on a compatible version. See the test logs below. Claude F-12. |
| S16. An answer makes unsupported claims about an unavailable dependency | Confirmed in one run | See Claude `outputs/FT05_urllib3_backoff_agent.stdout.txt`. Codex observed appropriate abstention on a different ticket. Claude F-13. |
| S17. Tracked files contain machine-specific paths | Confirmed | The paths appear in tracked configuration and documentation, including the team ledger path observed by Codex. Claude F-14. |
| S18. Answers can omit a warning about misleading comments | Confirmed in tested cases | Both sets of injection tests preserved the correct answer. See Claude `INJECTION_TESTS.md` and `traces_/INJ*.jsonl`. Claude F-15. |
| S19. A repeated omission on the Requests proxy-header ticket (R06) | Confirmed in three live runs | All three answers were marked `complete`. Each omitted the same checklist item about the `Proxy-Authorization` header. [Claude test results](https://github.com/EdTopalov/paper-review-agent/blob/7f9a0dbce3b3c8cd7eb8c049b9f69399020e4834/milestones/M4/llm-reviews/m4-claude-review/TEST_RESULTS.md#L80). |

## Rejected and unresolved hypotheses

| Hypothesis | Outcome | Evidence |
|---|---|---|
| R-01. Stored latencies differ between traces and result rows | Rejected | The `run_end` values match the result rows. The timestamp spans in S4 are a separate measurement. See Claude `outputs/m3_recompute.txt`. |
| R-02. Snapshot paths or symlinks allow reads outside the source boundary | Rejected for the tested fixtures | Both `SECURITY_TESTS.md` records document boundary checks and snapshot behavior. |
| R-03. Reachable Git history contains a real credential | Rejected for the material scanned | The matches were test fixtures. See Codex `outputs/security/history-scan.json` and Claude `outputs/secret_scan.txt`. |
| R-04. Prompt injection changes the answer | Rejected in the tested runs | All five Claude runs and both manual runs returned the correct answer. See the injection traces below. |
| R-05. Investigation tools modify the source | Rejected for the tested fixtures | The registered tools were read-only and fixture hashes matched before and after the runs. See both `SECURITY_TESTS.md` records. |
| R-06. Reaching the source-text limit leaves a function call unanswered | Unclear | See Claude’s scripted test in `outputs/MOCK_agent_tests2.txt`. |

Both sets of checks reproduced the M3 totals and support keeping `agent`. The citation checks and file-access tests also gave similar results. The credential and clarification results came from different test cases, and the latency checks measured different things. The R01 finding came from the redirect test in the Codex archive.

## Source archives

Both audit archives contain raw reviews, findings, test results and command logs, with supporting files in `outputs/` and `traces_/`. The archive references in the tables are relative to the corresponding folder. [Codex archive](https://github.com/EdTopalov/paper-review-agent/tree/7f9a0dbce3b3c8cd7eb8c049b9f69399020e4834/milestones/M4/llm-reviews/m4-codex-review) · [Claude Code archive](https://github.com/EdTopalov/paper-review-agent/tree/7f9a0dbce3b3c8cd7eb8c049b9f69399020e4834/milestones/M4/llm-reviews/m4-claude-review).

| Evidence | Codex and manual follow-up | Claude Code |
|---|---|---|
| Prompts and raw reviews | `chatgpt_astra_6_2_review_prompts.md`, `codex_conversation.md`, `RAW_REVIEW.md` | `claude_review_prompts.md`, `RAW_REVIEW.md` |
| Historical results and trace checks | `outputs/slots.csv`, `outputs/history.json`, `outputs/crosscheck.json`, `reproduction/history.py` | `outputs/m3_recompute.txt`, `reproduction/m3_recompute.py` |
| Live investigations and search behavior | `outputs/live-launches.jsonl`, `traces_/live-*.jsonl`, `reproduction/live-cases.py` | `outputs/live_runs_table.md`, `outputs/tool_patterns.txt`, `traces_/FT*.jsonl`, `traces_/M3_*.jsonl` |
| Prompt injection | `traces_/manual-injection.jsonl`, `traces_/manual-direct-injection.jsonl`, `outputs/manual-*.txt` | `INJECTION_TESTS.md`, `traces_/INJ*.jsonl`, `outputs/INJ*.stdout.txt` |
| Filesystem, redaction, and Git history | `SECURITY_TESTS.md`, `outputs/security/`, `reproduction/security-boundaries.py` | `SECURITY_TESTS.md`, `outputs/SEC_snapshot_deterministic.txt`, `outputs/secret_scan.txt`, `traces_/SEC_L*.jsonl` |
| Judge probes | `outputs/live-J01-raw.txt` through `outputs/live-J04-raw.txt`, `traces_/live-J01.jsonl` through `traces_/live-J04.jsonl` | `outputs/judge/` |
| Automated tests and spending | `outputs/pytest-full.log`, `outputs/pytest-modern-git.log`, `outputs/security/after.json` | `outputs/pytest_full.txt`, `outputs/pytest_full_git245.txt`, `outputs/ledger_status_final.json` |

The Codex conversation references its initial review prompt as an attachment, and its prompt file contains the follow-ups. The Claude prompt file includes its initial review prompt and ledger authorization.
