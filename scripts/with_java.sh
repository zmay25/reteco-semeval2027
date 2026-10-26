#!/bin/sh
# Run a command with JAVA_HOME and JVM_PATH set (pyserini needs Java 21+). Respects values you already set.
set -eu
if [ -z "${JAVA_HOME:-}" ]; then
  if [ -x /usr/libexec/java_home ]; then JAVA_HOME=$(/usr/libexec/java_home 2>/dev/null || true); fi
  if [ -z "${JAVA_HOME:-}" ] && command -v java >/dev/null 2>&1; then
    JAVA_HOME=$(dirname "$(dirname "$(readlink -f "$(command -v java)")")")
  fi
fi
if [ -z "${JAVA_HOME:-}" ]; then echo "Java not found. See docs/HELP.md (Java 21 or newer)." >&2; exit 1; fi
if [ -z "${JVM_PATH:-}" ]; then
  for f in "$JAVA_HOME/lib/server/libjvm.dylib" "$JAVA_HOME/lib/server/libjvm.so"; do [ -f "$f" ] && JVM_PATH=$f; done
fi
export JAVA_HOME JVM_PATH
exec "$@"
