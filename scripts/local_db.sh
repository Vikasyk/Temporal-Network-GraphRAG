#!/usr/bin/env bash
# Project-private WSL2 binaries. Run only after preparing .runtime and .env.
set -euo pipefail
cd "$(dirname "$0")/.."
export JAVA_HOME="$PWD/.runtime/java"
set -a
source .env
set +a
cd .runtime
trial=${2:-1}
[[ "$trial" =~ ^[123]$ ]]
if [[ "$trial" != 1 ]]; then
  if [[ "$1" == neo4j ]]; then
    export NEO4J_CONF="$PWD/conf-$trial"
    mkdir -p "$NEO4J_CONF"
    cp neo/conf/*xml "$NEO4J_CONF/"
    cp neo/conf/neo4j.conf "$NEO4J_CONF/"
    echo "server.directories.data=$PWD/neo-trial-$trial" >> "$NEO4J_CONF/neo4j.conf"
    if [[ ! -d "neo-trial-$trial/databases/system" ]]; then
      neo/bin/neo4j-admin dbms set-initial-password "$NEO4J_PASSWORD"
    fi
  fi
fi
case "$1" in
neo4j)
  if ! grep -q '^# M1' neo/conf/neo4j.conf; then
    cat >>neo/conf/neo4j.conf <<EOF

# M1
server.default_listen_address=127.0.0.1
server.memory.heap.initial_size=256m
server.memory.heap.max_size=512m
server.memory.pagecache.size=128m
server.bolt.thread_pool_max_size=16
dbms.usage_report.enabled=false
server.jvm.additional=-XX:ActiveProcessorCount=4
server.jvm.additional=-Djava.net.preferIPv4Stack=true
EOF
  fi
  if [[ ! -d neo/data/databases/system && ! -e neo/data/dbms/auth.ini ]]; then
    neo/bin/neo4j-admin dbms set-initial-password "$NEO4J_PASSWORD"
  fi
  echo $$ > neo.pid
  exec neo/bin/neo4j console
  ;;
memgraph)
  folder=mg-main
  if [[ "$trial" != 1 ]]; then folder="mg-trial-$trial"; fi
  mkdir -p "$folder"
  export LD_LIBRARY_PATH="$PWD/mg"
  echo $$ > mg.pid
  exec mg/usr/lib/memgraph/memgraph --data-directory="$PWD/$folder" --log-file="$PWD/mg.log" \
    --bolt-address=127.0.0.1 --bolt-port=7688 --monitoring-address=127.0.0.1 \
    --telemetry-enabled=false --memory-limit=1400 --bolt-num-workers=4 \
    --storage-properties-on-edges=true --storage-snapshot-on-exit=true --storage-wal-enabled=true
  ;;
*) exit 2 ;;
esac
