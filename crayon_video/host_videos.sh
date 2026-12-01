#!/usr/bin/env bash
# Put today's finished videos on a dated branch of the PUBLIC repo ryuya-dot/crayon-videos so that
# Buffer can download them, then print their raw URLs. Branches older than KEEP_DAYS are deleted
# (their posts have already been published by then).
#
# usage: ./host_videos.sh 20261202 out/ep17_xxx_short.mp4 out/ep17_xxx_long.mp4 ...
set -euo pipefail
DAY="$1"; shift
REPO_DIR=/home/user/crayon-videos
KEEP_DAYS=${KEEP_DAYS:-2}
BRANCH="v$DAY"

if ! git -C "$REPO_DIR" rev-parse HEAD >/dev/null 2>&1; then
  git clone --depth 1 https://github.com/ryuya-dot/crayon-videos "$REPO_DIR"
fi
cd "$REPO_DIR"
git fetch -q --depth 1 origin "+refs/heads/*:refs/remotes/origin/*" || true
git checkout -q --orphan "$BRANCH-tmp"
git rm -rq --cached . 2>/dev/null || true
find . -maxdepth 1 -type f ! -name '.*' -delete
for f in "$@"; do
  cp "$f" .
  thumb="${f%.mp4}_thumb.png"; [ -f "$thumb" ] && cp "$thumb" .
done
git add -A
git commit -qm "Videos for $DAY (temporary public hosting for scheduled posting)"
git branch -M "$BRANCH"
git push -q -f origin "$BRANCH"

# remove dated branches older than KEEP_DAYS
cutoff=$(date -d "$(echo "$DAY" | sed -E 's/(....)(..)(..)/\1-\2-\3/') - $KEEP_DAYS days" +%Y%m%d)
for b in $(git ls-remote --heads origin 'v2*' | sed 's#.*refs/heads/##'); do
  d=${b#v}
  if [[ "$d" =~ ^[0-9]{8}$ ]] && [ "$d" -lt "$cutoff" ]; then
    git push -q origin --delete "$b" && echo "deleted old branch $b"
  fi
done

for f in "$@"; do
  name=$(basename "$f")
  url="https://raw.githubusercontent.com/ryuya-dot/crayon-videos/$BRANCH/$name"
  code=$(curl -s -o /dev/null -w '%{http_code}' -I "$url")
  echo "$code $url"
done
