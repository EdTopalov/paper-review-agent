#!/bin/bash
set -eu
R=/home/masha1313/review/m4-independent-audit
W=/home/masha1313/review/.m4-audit-runtime
if [[ ${M4_LIVE_ISOLATED:-} != 1 ]]; then
  exec env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin M4_DEST="${M4_DEST:-$R}" M4_LIVE_ISOLATED=1 unshare -Urmpf -- "$0" "$@"
fi
mount --make-rprivate /
root="$W/root"
mkdir -p "$root"
mount -t tmpfs -o size=32m tmpfs "$root"
ro() {
 if [[ -d $1 ]]; then mkdir -p "$root$2"; else mkdir -p "$root$(dirname "$2")"; [[ -e "$root$2" ]] || touch "$root$2"; fi
 mount --bind "$1" "$root$2"
 mount -o remount,bind,ro "$root$2"
}
for p in /usr/bin /usr/sbin /usr/lib/x86_64-linux-gnu /usr/lib/git-core /usr/share/git-core /usr/share/zoneinfo /lib64; do ro "$p" "$p"; done
ln -s usr/bin "$root/bin"; ln -s usr/lib "$root/lib"; ln -s usr/sbin "$root/sbin"
for p in /etc/passwd /etc/group /etc/ld.so.cache; do ro "$p" "$p"; done
for p in /dev/null /dev/zero /dev/random /dev/urandom; do ro "$p" "$p"; done
mkdir -p "$root"/{proc,tmp,dev/shm}
mount -t tmpfs -o size=1g,mode=1777 tmpfs "$root/tmp"
mount -t tmpfs -o size=64m,mode=1777 tmpfs "$root/dev/shm"
mount -t proc proc "$root/proc"
if [[ -x "$W/git-2.45.4/git" ]]; then ro "$W/git-2.45.4/git" /usr/bin/git; fi
ro "$W/repo" /repo
ro /etc/resolv.conf /etc/resolv.conf
ro /etc/ssl/certs /etc/ssl/certs
ro /etc/nsswitch.conf /etc/nsswitch.conf
ro /home/masha1313/review/codebase-companion/.env /tmp/.env
mkdir -p "$root$W/reviewer-budget"
mount --bind "$W/reviewer-budget" "$root$W/reviewer-budget"
ro "$W/venv" /venv
interp=$(readlink -f "$W/venv/bin/python")
base=$(dirname "$(dirname "$interp")")
ro "$base" "$base"
ro "$R/reproduction" /reproduction
for p in outputs traces; do mkdir -p "$root/$p"; mkdir -p "${M4_DEST:-$R}/$p"; mount --bind "${M4_DEST:-$R}/$p" "$root/$p"; done
exec chroot "$root" /usr/bin/env -i HOME=/tmp PATH=/venv/bin:/usr/bin:/bin LC_ALL=C.UTF-8 PYTHONDONTWRITEBYTECODE=1 COMPANION_BUDGET_DB="$W/reviewer-budget/review.sqlite3" COMPANION_LAUNCH_BUDGET_USD=5 PYTHONPATH=/repo PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 /venv/bin/python /reproduction/live-enter.py "$@"
