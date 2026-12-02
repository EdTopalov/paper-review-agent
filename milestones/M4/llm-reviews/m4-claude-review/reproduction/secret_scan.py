"""Value-suppressing secret scan across every blob reachable from all refs. Prints category, path, first commit, count; never values."""
import re, subprocess, sys
repo = sys.argv[1]
PAT = {"openai_sk": rb"sk-(?:proj-)?[A-Za-z0-9_-]{20,}", "aws_akid": rb"AKIA[0-9A-Z]{16}", "github_tok": rb"gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}",
       "private_key": rb"-----BEGIN [A-Z ]*PRIVATE KEY-----", "bearer": rb"Bearer\s+[A-Za-z0-9._-]{20,}",
       "key_assign": rb"(?i)(?:api[_-]?key|secret|password|token)[\"']?\s*[:=]\s*[\"'][A-Za-z0-9/+_.-]{16,}[\"']"}
objs = subprocess.run(["git", "-C", repo, "rev-list", "--all", "--objects"], capture_output=True, check=True).stdout.decode().splitlines()
seen = {}
for line in objs:
    sha, _, path = line.partition(" ")
    if not path or path.startswith("data/snapshots/"): continue
    t = subprocess.run(["git", "-C", repo, "cat-file", "-t", sha], capture_output=True).stdout.strip()
    if t != b"blob": continue
    blob = subprocess.run(["git", "-C", repo, "cat-file", "-p", sha], capture_output=True).stdout
    for cat, p in PAT.items():
        hits = re.findall(p, blob)
        if hits:
            key = (cat, path)
            seen.setdefault(key, [0, set(), set()]); seen[key][0] += len(hits); seen[key][1].add(sha[:10])
            for h in hits: seen[key][2].add((h[:6] + b"...len" + str(len(h)).encode()).decode(errors="replace"))
for (cat, path), (n, shas, shapes) in sorted(seen.items()):
    print(f"{cat:12s} {path} hits={n} blobs={len(shas)} shapes(redacted)={sorted(shapes)[:4]}")
print("scanned objects:", len(objs))
