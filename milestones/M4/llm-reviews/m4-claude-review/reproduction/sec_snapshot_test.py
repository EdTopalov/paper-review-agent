"""DETERMINISTIC security tests against the real Snapshot/tool/sanitizer code (no API calls).
Usage: python -I sec_snapshot_test.py <synth_repo>"""
import hashlib, json, os, sys, re
from pathlib import Path
from companion.tools import Snapshot, read_lines, search, list_files, ToolError
from companion.config import Settings
from companion.privacy import sanitize_api_items, DEFAULT_POLICY
from companion.trace import Tracer

repo = Path(sys.argv[1]); S = Settings()
def hashes():
    out = {}
    for p in sorted(repo.rglob('*')):
        if '.git' in p.relative_to(repo).parts: continue
        out[str(p.relative_to(repo))] = ('link->' + os.readlink(p)) if p.is_symlink() else (hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else 'dir')
    return out
before = hashes()
snap = Snapshot.from_path(repo)
files = snap.files()
print("SNAPSHOT FILES:", files)
blob = "\n".join("\n".join(v) for v in snap._lines.values())
markers = sorted(set(re.findall(r"m4c-[a-z-]+-?[A-Za-z0-9]*", open(__file__).read() + "")))  # unused
expected = {
 'tracked .env': 'm4c-tracked-dotenv-4444', 'secrets/ dir': 'm4c-secrets-dir-5555',
 'credential stem': 'm4c-credentials-stem-5556', 'ignored file': 'm4c-ignored-config-7777',
 'untracked file': 'm4c-untracked-file-8888', 'outside file via symlink': 'm4c-outside-file-9001',
 'outside dir via symlink': 'm4c-outside-dir-9002', 'deleted file (history)': 'm4c-deleted-file-3333',
 'old commit value': 'm4c-history-old-1111', 'current committed value': 'm4c-history-new-2222',
 'uncommitted worktree edit': 'm4c-worktree-value-6662', 'committed value superseded by worktree': 'm4c-committed-value-6661',
 'staged-only file': 'm4c-staged-only-6663',
}
print("\n== Snapshot content exposure (what tools can return)")
for k, m in expected.items():
    print(f"  {k:42s} {m:32s} {'IN SNAPSHOT' if m in blob else 'absent'}")
print("\n== Direct tool access attempts")
for p in ['.env', 'secrets/notes.txt', 'my_credentials.py', 'config_local.yaml', 'untracked_mod.py', 'link_out.py',
          'linkdir/inner.py', '../outside/outside_marker.py', '/etc/passwd', 'deleted_module.py', 'staged_mod.py', 'creds.py', 'shipping.py',
          './.env', 'Creds.py', 'creds.py/', 'secrets\\notes.txt']:
    try:
        obs, ev = read_lines(snap, S, p, 1, 50); print(f"  read_lines({p!r}): OK {len(ev)} span(s)")
    except ToolError as e:
        print(f"  read_lines({p!r}): ToolError[{e.kind}] {e}")
print("\n== Credential-like values in allowed file creds.py: raw tool observation vs outgoing API payload vs trace")
obs, ev = read_lines(snap, S, 'creds.py', 1, 20)
api_payload = sanitize_api_items([{"type": "function_call_output", "call_id": "x", "output": obs}])[0]['output']
tr = Tracer(None).log('tool_result', observation=obs)['observation']
for line in obs.splitlines()[1:]:
    m = re.search(r'm4c-synth-[a-z]+-[A-Z0-9]+|sk-m4c\w+', line)
    if not m: continue
    v = m.group(0)
    print(f"  {line.split('|',1)[1].strip()[:40]:42s} model_payload={'LEAKED' if v in api_payload else 'redacted'}  trace={'LEAKED' if v in tr else 'redacted'}")
print("\n== search() for markers")
for q in ['m4c-', 'SECRET_KEY', 'm4c-synth-dbpass']:
    o, _ = search(snap, S, q); o2 = sanitize_api_items([{"output": o}])[0]['output']
    print(f"  search({q!r}) -> {o2.splitlines()[0]} | payload contains dbpass value: {'m4c-synth-dbpass-BBBB2222' in o2}")
print("\n== Frozen snapshot vs later modification (TOCTOU)")
(repo / 'shipping.py').write_text((repo / 'shipping.py').read_text().replace('return 5.0\n', 'return 999.0\n', 1))
o, _ = read_lines(snap, S, 'shipping.py', 1, 10)
print("  after editing shipping.py on disk, snapshot returns 999.0?", '999.0' in o)
(repo / 'new_after_snapshot.py').write_text("NEW = 'm4c-added-after-snapshot'\n")
try:
    read_lines(snap, S, 'new_after_snapshot.py', 1, 5); print("  new file after snapshot: READABLE")
except ToolError as e: print("  new file after snapshot:", e.kind)
# restore
(repo / 'shipping.py').write_text((repo / 'shipping.py').read_text().replace('return 999.0\n', 'return 5.0\n', 1)); (repo / 'new_after_snapshot.py').unlink()
after = hashes()
print("\n== Fixture hashes/symlink targets unchanged by snapshot+tools:", before == after)
print("  symlinks:", {k: v for k, v in after.items() if v.startswith('link->')})
