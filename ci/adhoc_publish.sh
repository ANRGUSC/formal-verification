#!/bin/bash
# adhoc_publish.sh ARTIFACT : commit the result of one script run to the branch cc2lean-dev-results, under adhoc/NAME/ (as publish.sh does for rows).
# Runs in the job `publish` of adhoc.yml: the only job with a token that may write, and one that never runs code from a tool's branch.
set -euo pipefail
branch=cc2lean-dev-results url=$GITHUB_SERVER_URL/$GITHUB_REPOSITORY dir=$RUNNER_TEMP/branch
auth="AUTHORIZATION: basic $(printf 'x-access-token:%s' "$GH_TOKEN" | base64 -w0)"
echo "::add-mask::${auth##* }"
git init -q "$dir"
g() { git -C "$dir" -c "http.extraheader=$auth" -c user.name='github-actions[bot]' -c user.email='41898282+github-actions[bot]@users.noreply.github.com' "$@"; }
g remote add origin "$url"
for k in 1 2 3 4 5 6 7 8 9 10; do
  if [ -n "$(g ls-remote origin "refs/heads/$branch")" ]; then
    g fetch -q --depth 1 origin "$branch" && g checkout -q -f -B "$branch" FETCH_HEAD && g clean -q -fd
  else
    g checkout -q --orphan "$branch"
    printf '# Rows from hosted runners\n\nWritten by `rows.yml` on the branch `cc2lean-dev-kit`: `results/REQUEST/RUN/`. See `HOSTED-ROWS.md` there.\n' > "$dir/README.md"
  fi
  python3 ci/adhoc.py collect "$1" "$dir"
  g add -A; g diff --cached --quiet && exit 0
  g commit -q -m "Script run $ADHOC_NAME of run $GITHUB_RUN_ID"
  if g push -q origin "HEAD:refs/heads/$branch"; then exit 0; fi
  sleep $((RANDOM % 8 + 3))      # another run pushed first
done
exit 1
