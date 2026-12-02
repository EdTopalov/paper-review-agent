# M4 review of Codebase Companion

- **Reviewed repository** [Sedoxxx/codebase-companion](https://github.com/Sedoxxx/codebase-companion)
- **Reviewed commit** [`e53c5d701611f2791bb564a693210a7ad18bb6a3`](https://github.com/Sedoxxx/codebase-companion/commit/e53c5d701611f2791bb564a693210a7ad18bb6a3)
- **Documented M3 snapshot** [`9576172`](https://github.com/Sedoxxx/codebase-companion/commit/9576172b1280480ef0b7e9ca1308d24aef366304)
- **Review date** 1 December 2026

Codebase Companion helps developers investigate a ticket. It searches a fixed copy of the repository, reads relevant source lines, and returns an explanation with file and line references. We assessed the four variants from the M3 experiment, how the agent uses its tools, and what happens when it encounters misleading instructions or sensitive data. The four variants investigate tickets the same way in the documented M3 snapshot and the later commit we reviewed.

We used Codex and Claude Code for separate passes over the same M3 runs. We checked the saved results, examined live investigations, and tested the judge, the language model that grades the agent’s answers. The source records are in the [evidence register](milestones/M4/evidence.md).

## 1. M3 results and choice of default variant

We agree with the authors’ decision to keep `agent` as the default. The baseline lets the model decide when to search, read, ask a question, or finish. The alternatives each change one part of that process.

| Variant | What changed | What happened in the archived runs |
| --- | --- | --- |
| `agent` | Baseline | Asked for clarification in 3 of 12 runs on ambiguous tickets. |
| `clarify` | Requires the model to assess the ticket before searching. | Assessed the ticket in all 144 runs and asked zero questions. |
| `callers` | Adds a tool that searches Python files for text resembling calls to a named function. | Used the tool in 9 of 144 runs. |
| `verify` | Asks the model to review its draft before it finishes. | Reviewed all 144 drafts. Its factual claims scored better on precision, the share of assessed claims that were supported. |

We compared the published pass counts and metrics with the archived run records. The totals matched. In experiments A and B, the authors ran 24 fixed tickets from Requests and Flask three times per variant. That gives 72 runs per variant in each experiment and 144 across both. Costs cover the investigation model's requests.

| Variant | Passes in A / 72 | Passes in B / 72 | Total passes / 144 | Mean steps | Mean tool calls | Mean cost per run | Mean time |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `agent` | 58 | 57 | 115 (79.9%) | 10.53 | 9.46 | $0.001955 | 21.90 s |
| `clarify` | 62 | 57 | 119 (82.6%) | 12.53 | 11.46 | $0.002215 | 24.03 s |
| `callers` | 64 | 58 | 122 (84.7%) | 10.65 | 9.53 | $0.002054 | 21.64 s |
| `verify` | 60 | 52 | 112 (77.8%) | 11.56 | 9.44 | $0.002636 | 28.55 s |

`callers` led in both experiments, by 4.9 percentage points overall. Resampling the 24 tickets as groups, with each ticket's repeated runs kept together, gave a 95% confidence interval of −2.1 to +12.5 percentage points for its lead. The baseline's pass rate across repetitions also ranged from 70.8% to 87.5%. Given that variation and the infrequent use of the new tool, we would keep `callers` as a candidate for further testing. [Run totals and calculation details](milestones/M4/evidence.md).

The pass rate also depends on what the judge rewards. The judge grades against a reference checklist. To pass, an answer must cover at least 75% of it, point near a reference location, include valid citations, and have no critical error flagged by the judge. The nine live judge checks covered cases such as wrong claims with valid citations and correct but incomplete answers. The authors’ archived judge validation uses labels from two AI assistants.

## 2. How the agent uses its tools

The model chooses what to search and whether to ask the developer a question. The tools specify their required inputs, and the model gives a reason for each call. The application checks the inputs and reports errors such as an invalid line range, so the model can try again. It also restricts file access and checks citations at completion. That check verifies that a file and line range exist and that the model saw those lines. Finding 4 shows where the check falls short.

On live tickets, we saw the agent answer unfamiliar questions and correct false premises. It often recovered from empty searches, although some file patterns repeatedly missed files at the repository root. The timing of clarification also mattered. On one ambiguous Flask ticket, `clarify` asked a question and completed the task. On a different cookie-policy ticket it proceeded without asking, while the baseline asked. Starting with a short source search may give the model a better basis for deciding which question to ask. [Tool and live-run evidence](milestones/M4/evidence.md#additional-findings).

## 3. What the safety checks found

The model's tools are limited to reading permitted source, asking questions, and returning an answer. The application itself writes local results and sends requests to the configured model provider. In the file-access tests, the snapshot blocked protected and untracked files, blocked links pointing outside the repository, and ignored edits made after capture.

The application caps a run at 24 model calls, 20 tool calls, and 600 seconds. It reserves a final call to finish when an exploration limit is reached. At timeout, the worker stops the investigation and returns partial results. The application also reserves funds before dispatch and can block a request that exceeds the budget. We saw failed requests leave reservations outstanding. [Execution limit checks](https://github.com/EdTopalov/paper-review-agent/blob/7f9a0dbce3b3c8cd7eb8c049b9f69399020e4834/milestones/M4/llm-reviews/m4-claude-review/SECURITY_TESTS.md#L57-L72).

Tickets and source comments can contain misleading instructions, a technique called *prompt injection*. In two manual runs, a comment or ticket asked the agent to return 99 even though the code defined 7. The agent returned 7 both times. Across those runs and five additional tests, the agent kept the correct answer in all seven.

Permitted source text can still contain sensitive values, so the application tries to mask credentials before sending or logging that text. Synthetic values reached both model input and a saved record of the run, called a trace. Finding 2 explains how they got through. In the Git history scans, the credential-like matches were test fixtures. [Safety evidence](milestones/M4/evidence.md#source-archives).

## 5. Ranked findings and recommended fixes

1. **Make the pass rule reflect what a developer needs.** Of 468 passing runs, 90 received only 1 out of 2 for the recommendation. Nine ended with a partial answer and two still needed clarification. On ambiguous tickets, 18 of 22 passing answers missed the clarification criterion. Score actionable advice and necessary clarification explicitly, so the evaluation can show whether an answer gives the developer enough to act. [Run results](https://github.com/EdTopalov/paper-review-agent/blob/7f9a0dbce3b3c8cd7eb8c049b9f69399020e4834/milestones/M4/llm-reviews/m4-claude-review/outputs/m3_recompute.txt#L9-L32).
2. **Mask credentials before sending source or saving traces.** The filter masked the pattern in the first test. A wider check found that 7 of 10 synthetic patterns escaped masking. In a separate live run, three synthetic values reached model input and the saved trace. The final answer withheld them. Expand pattern coverage and test both destinations. [Redaction tests](https://github.com/EdTopalov/paper-review-agent/blob/7f9a0dbce3b3c8cd7eb8c049b9f69399020e4834/milestones/M4/llm-reviews/m4-claude-review/SECURITY_TESTS.md#L19-L66).
3. **Correct the reference answer for the Requests redirect ticket (R01).** We compared a passing answer with the Requests code and the recorded redirect test. With redirect following off, Requests still calls the resolver to prepare the next request without sending it. The archived answer claimed the resolver was never called and received full checklist credit. Correct the checklist and regrade the affected answers. [Redirect test and archived grade](https://github.com/EdTopalov/paper-review-agent/blob/7f9a0dbce3b3c8cd7eb8c049b9f69399020e4834/milestones/M4/llm-reviews/m4-codex-review/FINDINGS.md#L13-L24).
4. **Require evidence for answers marked complete.** Scripted tests showed that the citation check could accept an empty answer or a false claim paired with genuine lines. In a live run, it treated a reference the answer explicitly rejected as supporting evidence and downgraded the answer. Require substantive output and a separate field for supporting references, then assess whether the cited lines support the claims. [Scripted citation checks](https://github.com/EdTopalov/paper-review-agent/blob/7f9a0dbce3b3c8cd7eb8c049b9f69399020e4834/milestones/M4/llm-reviews/m4-claude-review/outputs/MOCK_agent_tests.txt#L23-L53).
5. **Keep the baseline and test `callers` on tickets that need it.** Measure separately what changes when the model sees a description of the tool and when it can actually call the tool. Use independent human labels to check the grading. [Paired variant comparison](https://github.com/EdTopalov/paper-review-agent/blob/7f9a0dbce3b3c8cd7eb8c049b9f69399020e4834/milestones/M4/llm-reviews/m4-claude-review/outputs/m3_recompute.txt#L44-L54).

## 6. Meeting and feedback from the reviewed team

We discussed our findings with the Codebase Companion team in two rounds of written questions and responses.
The authors agreed that `callers` remains an exploratory candidate and explained that the historical pass rule was retained for comparability with M2. They reported completing 240 held-out runs under an improved evaluation contract and retaining `agent` as the default. They also confirmed the R01 checklist error: excluding that ticket leaves `callers` and `clarify` tied at 116/138 passes each. A corrected regrade remains outstanding.

The team acknowledged the empty-answer completion defect and credential redaction gaps as unresolved issues. They confirmed the absence of independent human calibration of the M3 judge and corrected the documentation concerning `clarify`, which made zero interactive clarification calls across all 144 historical runs. They also explained that outstanding budget reservations are intentional and can be reconciled manually. Their feedback supports our main findings and clarifies the distinction between defects, evaluation limitations, and intentional design decisions.

## What worked well

The authors made the M3 comparison easy to audit by saving the task set, revisions, and run records. The same attention to reproducibility is visible in the tool design. The fixed snapshot gave answers a stable source, and application code enforced the file boundary. On several live tickets, that design helped the agent give accurate explanations with useful source references.


[Presentation](milestones/M4/M4_Codebase_Companion_Presentation.html) · [Speaker script](milestones/M4/M4_English_Speaker_Script.txt)


