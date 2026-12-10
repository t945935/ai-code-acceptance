#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
output_dir=${1:-evidence}
mkdir -p "$output_dir"
# Capture output without letting tee conceal the test exit code.
status=0
python3 -m unittest -v > "$output_dir/tests.log" 2>&1 || status=$?
cat "$output_dir/tests.log"
{
  printf 'commit='
  git rev-parse HEAD
  printf 'working_tree_changes:\n'
  git status --porcelain
  python3 --version
  printf 'test_exit=%s\n' "$status"
} > "$output_dir/run.txt"
cat "$output_dir/run.txt"
exit "$status"
