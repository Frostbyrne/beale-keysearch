#!/bin/bash
cd ~/beale
wait_run() { while true; do s=$(gh run view $1 --json status -q .status 2>/dev/null); [ "$s" = "completed" ] && return; sleep 300; done; }
launch() {
  t0=$(date -u +%Y-%m-%dT%H:%M:%SZ)
  until gh workflow run scan.yml "$@" 2>/dev/null; do sleep 300; done
  id=""
  while [ -z "$id" ]; do sleep 60; id=$(gh run list --workflow scan.yml --limit 5 --json databaseId,createdAt -q "[.[]|select(.createdAt >= \"$t0\")]|.[-1].databaseId // empty" 2>/dev/null); done
  echo "$(date) launched $* -> $id"; wait_run $id; echo "$(date) finished $id"
}
wait_run 47855537978; echo "$(date) loc fp finished"
launch -f source=gutenberg -f shards="$(python3 -c 'print(list(range(52)))')" -f tag=redo -f extra="--ids data/pg_redo_ids.json"
launch -f source=bl -f shards="$(python3 -c 'print(list(range(61)))')" -f parts="[0,1,2]" -f nparts=3 -f tag=v1
launch -f source=news -f shards="$(python3 -c 'print(list(range(135)))')" -f tag=v1
echo "$(date) CHAIN DONE"
