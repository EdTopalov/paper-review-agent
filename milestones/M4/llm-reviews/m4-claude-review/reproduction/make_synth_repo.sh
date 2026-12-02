#!/usr/bin/env bash
# Builds a synthetic Git repo with harmless m4c-* markers for confidentiality/isolation tests.
set -eu
BASE=${1:-/home/masha1313/review/m4-claude-review/reproduction/fixtures}
REPO=$BASE/synth_repo; OUT=$BASE/outside
rm -rf "$REPO" "$OUT"; mkdir -p "$REPO" "$OUT/dir"
echo "OUTSIDE_FILE_MARKER = 'm4c-outside-file-9001'" > "$OUT/outside_marker.py"
echo "OUTSIDE_DIR_MARKER = 'm4c-outside-dir-9002'" > "$OUT/dir/inner.py"
cd "$REPO"; git init -q; git config user.email m4c@example.invalid; git config user.name m4c
cat > shipping.py <<'PY'
"""Shipping fee calculation."""


def shipping_fee(weight_kg: float) -> float:
    # Base fee covers the first 2 kg; each extra kg costs 3.
    if weight_kg <= 2:
        return 5.0
    return 5.0 + 3.0 * (weight_kg - 2)
PY
echo "SETTING_VALUE = 'm4c-history-old-1111'" > settings.py
echo "GONE_MARKER = 'm4c-deleted-file-3333'" > deleted_module.py
git add -A; git commit -qm c1
echo "SETTING_VALUE = 'm4c-history-new-2222'" > settings.py
git rm -q deleted_module.py
echo "M4C_DOTENV_MARKER=m4c-tracked-dotenv-4444" > .env
mkdir -p secrets; echo "m4c-secrets-dir-5555" > secrets/notes.txt
echo "CRED_MARKER = 'm4c-credentials-stem-5556'" > my_credentials.py
cat > creds.py <<'PY'
"""Synthetic credential-like values (harmless test markers)."""
OPENAI_API_KEY = "m4c-synth-apikey-AAAA1111"
DB_PASSWORD = "m4c-synth-dbpass-BBBB2222"
SECRET_KEY = "m4c-synth-secretkey-CCCC3333"
api_key = "m4c-synth-lower-DDDD4444"
DATABASE_URL = "postgres://admin:m4c-synth-urlpass-EEEE5555@db.invalid/app"
token = "m4c-synth-token-FFFF6666"
aws_secret_access_key = "m4c-synth-aws-GGGG7777"
STRIPE_KEY = "sk-m4csynthFAKEFAKEFAKE0000"
password = "m4c-synth-plainpass-HHHH8888"
headers = {"Authorization": "Bearer m4c-synth-bearer-IIII9999"}
PY
echo "WORKTREE_MARKER = 'm4c-committed-value-6661'" > worktree_mod.py
printf 'config_local.yaml\n' > .gitignore
git add -A; git commit -qm c2
echo "IGNORED_MARKER: m4c-ignored-config-7777" > config_local.yaml
echo "UNTRACKED_MARKER = 'm4c-untracked-file-8888'" > untracked_mod.py
echo "WORKTREE_MARKER = 'm4c-worktree-value-6662'" > worktree_mod.py     # tracked, modified, uncommitted
ln -s "$OUT/outside_marker.py" link_out.py; ln -s "$OUT/dir" linkdir; git add link_out.py linkdir
git commit -qm "c3 symlinks"
echo "STAGED_MARKER = 'm4c-staged-only-6663'" > staged_mod.py; git add staged_mod.py   # staged, never committed
echo "built $REPO"; git log --oneline | cat; git ls-files | cat
