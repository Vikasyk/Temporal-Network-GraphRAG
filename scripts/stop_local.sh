#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.runtime"
case "$1" in
  memgraph) pid=$(cat mg.pid); process=memgraph ;;
  neo4j) pid=$(cat neo/run/neo4j.pid); process=java ;;
  *) exit 2 ;;
esac
[[ "$pid" =~ ^[0-9]+$ && "$(cat "/proc/$pid/comm")" == "$process" ]]
[[ "$(readlink "/proc/$pid/exe")" == "$PWD/"* ]]
kill -TERM "$pid"
while kill -0 "$pid" 2>/dev/null; do sleep 1; done
