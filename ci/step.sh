#!/bin/bash
# step.sh CMD... : run a setup step, and on failure put the end of its output into an annotation, which the GitHub API serves without the log.
out=$(mktemp); "$@" 2>&1 | tee "$out"; code=${PIPESTATUS[0]}
if [ "$code" != 0 ]; then
  text=$(tail -c 3500 "$out"); text=${text//'%'/%25}; text=${text//$'\r'/}; text=${text//$'\n'/%0A}
  echo "::error title=setup::$text"
fi
exit "$code"
