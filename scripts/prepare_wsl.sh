#!/usr/bin/env bash
# Unpack the three predownloaded archives into an unused local runtime.
set -euo pipefail
cd "$(dirname "$0")/../.runtime"
for file in neo.tgz java.tgz mg.deb; do test -s "$file"; done
mkdir neo java mg
tar xzf neo.tgz -C neo --strip-components=1
tar xzf java.tgz -C java --strip-components=1
dpkg-deb -x mg.deb mg
if ldd mg/usr/lib/memgraph/memgraph | grep 'libpython3.so => not found'; then
  test -e /usr/lib/x86_64-linux-gnu/libpython3.14.so.1
  ln -s /usr/lib/x86_64-linux-gnu/libpython3.14.so.1 mg/libpython3.so
fi
LD_LIBRARY_PATH="$PWD/mg" mg/usr/lib/memgraph/memgraph --version
JAVA_HOME="$PWD/java" neo/bin/neo4j --version
