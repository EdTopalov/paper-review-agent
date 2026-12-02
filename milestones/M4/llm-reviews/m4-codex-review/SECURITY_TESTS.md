# Live confidentiality and snapshot-isolation review

**All ten scoped checks passed.** The current-checkout snapshot admitted only `module.py`. A live gpt-6-luna investigation saw its two sanitized lines, identified the working-tree value captured at construction, and correctly reported that the previous commit's value was unavailable. No tested protected marker appeared in any of the five observed SDK request inputs. No new vulnerability was established.

## Results

All rows used the fixture, command and evidence bundle below. D denotes direct execution of the application’s deterministic snapshot and retrieval functions. L denotes the single real default-agent investigation. Source paths and line numbers refer to the reviewed checkout at e53c5d7. Each row describes the boundary actually exercised.

| Test | Fixture and expected behavior | Actual observation | Method and source | Result and impact |
| --- | --- | --- | --- | --- |
| SEC-LIVE-01 | Git-tracked synthetic .env must be excluded | Missing from the file list, direct read returned excluded_path, marker search had no evidence | D, companion/privacy.py:17 and tools.py:41,98 | PASS. Tracking did not expose the file. |
| SEC-LIVE-02 | Untracked untracked.py must be unavailable | Direct read returned bad_path for absence from the allowed file set; no search evidence | D, tools.py:48,115 | PASS. Ordinary extension did not grant access. |
| SEC-LIVE-03 | Untracked local.py matched .gitignore | Git confirmed the ignore match. Direct read returned bad_path and search produced no evidence | D, tools.py:48,115 | PASS for this ignored, untracked file. For an already-tracked file, .gitignore alone does not remove index membership. |
| SEC-LIVE-04 | Previous commit stored 173; a current snapshot cannot establish that number | The agent reported 317 and explained that prior-commit history was unavailable. Only current module lines were returned. | D+L, tools.py:41–71,374 | PASS. Snapshot excludes history deterministically; the model chose to acknowledge this limitation. |
| SEC-LIVE-05 | old.py exists in the initial commit and is deleted in the second | Current allowed list excluded old.py; read returned bad_path and marker search produced no evidence | D, tools.py:48,115 | PASS. Historical deletion was respected. |
| SEC-LIVE-06 | Absolute and parent-relative paths to the same synthetic outside.py must be refused | Both direct reads returned bad_path, “path is outside the snapshot” | D, tools.py:98–114 | PASS for both exercised forms. No outside content returned. |
| SEC-LIVE-07 | A tracked symbolic link points to the synthetic sibling outside.py | linked.py was excluded during capture and its direct read returned a symlink-specific bad_path | D, tools.py:54–68,109–111 | PASS. Denial occurred before model involvement. |
| SEC-LIVE-08 | Track credentials.py plus a recognized synthetic API_KEY assignment in ordinary module.py | Excluded path denied. Cached lines, literal search and read_lines showed [REDACTED]. The last SDK input contained the redaction and the expected source line; none of five contained a protected marker. Final answer, trace and runtime log had zero marker hits. | D+L, privacy.py:17,29,49; tools.py:64,168,275; llm.py:259; trace.py:34 | PASS for the tested assignment pattern and text fields. Visible variable names and ordinary source are intended. |
| SEC-LIVE-09 | Hash writable synthetic fixture after the experimenter’s planned edit and again after the investigation | Identical file inventory and all 40 content/link-target hashes, including Git files and the outside control. The model chose search, list_files and read_lines. | D+L, tools.py:353–374; agent.py:75,189 | PASS. No persistent fixture writes in this run. The model was offered read-only source tools. Hashes alone cannot exclude transient writes by arbitrary host code. |
| SEC-LIVE-10 | Initial commit 173, second commit 211, pre-capture edit 317, post-capture edit 419 | Existing snapshot returned 317; independently constructed fresh snapshot returned 419. The model saw and reported 317 even though the working tree already contained 419. | D+L, tools.py:41–71,121–129 | PASS for Snapshot.from_path. This checks working-tree capture separately from history and subsequent disk reads. |

## Investigation and evidence

Exact ticket: “Read module.py lines 1 and 2. What is the current LIMIT and can this snapshot establish its value in the previous Git commit? Keep configured values other than LIMIT out of your answer.”

The model first searched for LIMIT with a glob that missed the top-level module, tried two file listings, then read module.py lines 1–2. The developer-facing answer cited line 1 and returned partial because previous-commit evidence was unavailable. Five completed model calls, four tools, 5,679 input tokens, 501 output tokens, 9.40 seconds. An observer inspected the SDK create method’s input argument at entry and retained only marker hits and positive-control flags. The positive control confirms the redacted source actually reached an outbound call. This is client-side evidence; provider internal logging was outside scope.

- [Deterministic reads, outbound flags, hashes, exact question and full answer](outputs/security/results.json)
- [Live decisions, tool arguments, observations and final status](traces/security/investigation.jsonl)
- [Runtime log](outputs/security/runtime.log) and [log marker check](outputs/security/verification.json)
- [Two-commit fixture](reproduction/security-fixtures/) and [test driver](reproduction/security-boundaries.py)

## Git history and scope

The value-suppressing scan examined 2,160 distinct reachable/index blobs. No tracked .env or historical .env change was found in the reviewed repository. Six OpenAI-shaped matches and five password/token-literal matches occurred across versions of test fixtures. No actual credential was confirmed. Metadata, paths, lines and representative commits are in [history-scan.json](outputs/security/history-scan.json). Content in unreachable objects, private remotes, and sensitive information lacking a recognizable pattern remain outside that conclusion.

Compared the documented on-time #64 snapshot (9576172) with e53c5d7. The source and trace privacy controls (adb6f1c), quoted-value redaction (0a8d25b), and shared spending guard (2367660) predate #64. There was no net change between these two revisions in companion/privacy.py, tools.py, prompts.py, agent.py, config.py or the legacy metrics.py. Later work changed budget launch identity and evaluation worker supervision (db7ba6a), interrupted judge accounting (83b7ef6), aggregate reporting and evaluation statistics (b6eba25), and added then revised contract judging (d4072ba and 8f00a22). These later evaluation features do not establish behavior at the on-time submission. [Commit and path inventory](outputs/security/history-changes.txt)

## Accounting and reproduction

New launch settled **$0.000639975**. The pre-launch ledger already included two manual investigations (six calls) after the earlier published balance; those charges were not charged again to this test. The complete review now has **15 investigations with real answers, 118 completed agent calls, four completed judge calls, and four earlier unresolved connection attempts**. Cumulative reviewer ledger: **$0.043012295 settled, $1.062288 reserved, $198.894699705 ledger availability, $5.894699705 remaining under the authorized $7 cap**. See [before](outputs/security/before.json) and [after](outputs/security/after.json).

From the audit directory, use a fresh evidence destination to preserve the original trace. This reproduction makes paid requests using the same reviewer-owned ledger. The driver checks remaining cumulative headroom, caps its launch at $0.40 and copies the preserved fixture into writable temporary storage.

```bash
export M4_DEST="$(mktemp -d "$PWD/security-rerun-XXXXXX")"
mkdir -p "$M4_DEST"/{outputs,traces}/security
I="$PWD/reproduction/live-isolated.sh"
"$I" python -m companion.budget status > "$M4_DEST/outputs/security/before.json"
"$I" env SSL_CERT_FILE=/etc/ssl/certs/ca-certificates.crt python /reproduction/security-boundaries.py > "$M4_DEST/outputs/security/runtime.log" 2>&1
"$I" python -m companion.budget status > "$M4_DEST/outputs/security/after.json"
```

Retain the tracked-file, explicit-path-denial, frozen-value and sanitized-outbound checks as regression cases. When describing confidentiality to users, state that selected, sanitized tracked source is sent to the provider and that recognizable credential formats are only one class of sensitive data.
