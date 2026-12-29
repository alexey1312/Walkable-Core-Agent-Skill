#!/bin/sh
# Usage: ./run.sh test | buggy | fixed
# Needs kotlinc and java. It writes the jar to a temporary directory.
set -eu
here="$(cd "$(dirname "$0")" && pwd)"
out="$(mktemp -d)"
trap 'rm -rf "$out"' EXIT
kotlinc "$here"/*.kt -include-runtime -d "$out/walk.jar"
java -jar "$out/walk.jar" "${1:-test}"
