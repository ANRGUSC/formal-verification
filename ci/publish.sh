#!/bin/bash
# publish.sh ARTIFACTS : commit the rows of this run to the branch cc2lean-dev-results. Only the last job has a token that may write.
set -euo pipefail
branch=cc2lean-dev-results url=$GITHUB_SERVER_URL/$GITHUB_REPOSITORY dir=$RUNNER_TEMP/branch
auth="AUTHORIZATION: basic $(printf 'x-access-token:%s' "$GH_TOKEN" | base64 -w0)"
echo "::add-mask::${auth##* }"
git init -q "$dir"
g() { git -C "$dir" -c "http.extraheader=$auth" -c user.name='github-actions[bot]' -c user.email='41898282+github-actions[bot]@users.noreply.github.com' "$@"; }
g remote add origin "$url"
for k in 1 2 3 4 5 6; do
  if [ -n "$(g ls-remote origin "refs/heads/$branch")" ]; then
    g fetch -q --depth 1 origin "$branch" && g checkout -q -f -B "$branch" FETCH_HEAD
  else
    g checkout -q --orphan "$branch"
    printf '# Rows from hosted runners\n\nWritten by `rows.yml` on the branch `cc2lean-dev-kit`: `results/REQUEST/RUN/`. See `HOSTED-ROWS.md` there.\n' > "$dir/README.md"
  fi
  python3 ci/collect.py "$1" "$dir" "$GITHUB_RUN_ID"
  g add -A; g diff --cached --quiet && exit 0
  g commit -q -m "Rows of run $GITHUB_RUN_ID"
  if g push -q origin "HEAD:refs/heads/$branch"; then
    ! grep -rl '| no row |' "$dir"/results/*/"$GITHUB_RUN_ID"/summary.md || { echo "::error::rows are missing"; exit 1; }
    exit 0
  fi
  sleep $((RANDOM % 8 + 3))      # another run pushed first
done
exit 1
