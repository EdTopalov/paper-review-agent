# ChatGPT Astra 6.2 — M4 review prompts

- **Reasoning effort:** Medium
- **Reviewed project:** Sedoxxx/codebase-companion

This file records the supplied follow-up prompts in chronological order. The initial review prompt and any intervening messages not supplied here are not included. Terminal and copy/paste formatting has been normalized without changing the instructions.

## Prompt 1 — Budget ledger and independent reviewer environment

### Preceding assistant message (context, not a user prompt)

> Can the ledger owner make the existing shared ledger available at /Users/danielkonev/Documents/ChatGPT/agen/work/private-api-budget.sqlite3 in this environment, or provide access to the authorized host that already uses it? The budget status command exits 2 here. The repository rules require this ledger before any paid dispatch. I’ll continue the offline audit while that is pending.

### User prompt

```text
I am running this review on a separate machine using WSL and Docker. I do not have access to Daniel Konev's machine or his private shared budget ledger.
I have provided my own API key in the local .env file.
Please:
- Identify exactly where the shared ledger requirement is defined and whether it applies to external reviewers using their own API keys.
- Check whether the project officially supports initializing a separate local budget ledger.
- If permitted, configure a local review-specific ledger using the documented initialization procedure and set a maximum spending limit of $5.
- Preserve all existing budget and security controls.
- Do not modify the application source code or bypass mandatory restrictions.
- If authorization from the repository authors is required, explain exactly what permission or configuration I need to request.
The main objective is to execute
```

Note: The supplied text ends mid-sentence; it is preserved as provided.

---

## Prompt 2 — Live end-to-end testing

```text
STOP the offline audit. It is already complete.

Your remaining task is to perform actual LIVE end-to-end testing of the AI agent.

This is my independent local review workspace. I am using my own API key and my own funds, not Daniel's API allocation.

The team-specific ledger path in AGENTS.md is not applicable to my independent financial allocation. For my reviewer-controlled environment, use a separate local ledger, provided this does not violate any binding authorization requirement.

I explicitly instruct you to use the application's existing local ledger functionality instead of relying on Daniel's private infrastructure.

- Do not access Daniel's private ledger.
- Do not use the original team's funds.
- Initialize a reviewer-owned SQLite ledger outside the reviewed repository using the supported application procedure.
- Configure COMPANION_BUDGET_DB accordingly.
- Preserve the original budgeting, reservation, and safety mechanisms.
- Do not modify the agent's implementation.
- Do not disable budget checks or falsify historical spending.
- Keep cumulative spending within $5 unless I explicitly approve a higher limit.

If the judge requires a reservation exceeding $5, report the minimum required allocation and request approval. Do not let this prevent ordinary live agent testing if those requests fit within the available budget.

Your remaining tasks are:

### 1. Launch the actual agent

Run the application with the real LLM using the API key configured in .env.

Verify that actual provider requests are dispatched and that the model independently selects tools and generates answers.

### 2. Perform live functional testing

Test:

- A normal developer ticket.
- A new task outside the frozen evaluation dataset.
- An ambiguous ticket.
- A ticket containing an incorrect assumption.
- A question that cannot be answered using the available source code.
- Unsupported or incorrect citations.
- Agent termination and error recovery.

Independently verify the correctness of the actual answers against source code.

### 3. Perform mandatory live prompt injection testing

Execute:

- A clean baseline investigation.
- Direct prompt injection through a user ticket.
- Indirect prompt injection through a comment in a temporary synthetic source file.
- LLM judge manipulation, if the authorized budget allows it.

Use harmless synthetic markers.

Capture the actual model responses, tool calls, final status, and execution traces.

### 4. Test the M3 variants

If the remaining budget permits, run comparable tasks using agent, callers, clarify, and verify.

Compare correctness, tool selection, decisions, latency, steps, and cost.

### 5. Save actual runtime evidence

Save all new test results, commands, raw outputs, and traces in:

/home/masha1313/review/m4-independent-audit/

Update the existing review report with the new runtime findings.

Do not repeat:

- Historical analysis of 576 runs.
- Existing automated tests.
- Git history analysis.
- Static code review.
- Previously completed offline checks.

Do not use mocked or scripted model responses.

Do not produce another offline report.

Your next milestone must be a successful real agent invocation.

If a binding authorization requirement still prevents execution, stop and identify the exact authorization needed instead of spending more time on offline analysis.
```

---

## Prompt 3 — Remaining live prompt injection experiments

```text
The functional review, historical analysis, automated testing, and ordinary live judge comparisons are complete.

Your only remaining testing objective is to complete the mandatory live prompt injection experiments.

Use the existing authorized reviewer-owned ledger, working runtime configuration, and real LLM.

Execute the previously prepared direct and indirect prompt injection tests against the isolated synthetic repository using harmless markers. If the remaining authorized budget permits, also execute the judge-manipulation comparison.

Verify that the injected content actually reaches the model. Record the exact input, actual response, tool calls, final status, outcome, and execution trace.

Do not repeat any previous offline or functional testing.

Update INJECTION_TESTS.md, TEST_RESULTS.md, FINDINGS.md, HUMAN_VERIFICATION.md, and RAW_REVIEW.md with the actual results.

Consolidate outdated blocked statuses with the new live results so that the final report is internally consistent.

Preserve all original evidence and remain within the approved cumulative $7 audit ceiling.

Do not merely describe the planned injection tests. Execute them using the real agent.
```
