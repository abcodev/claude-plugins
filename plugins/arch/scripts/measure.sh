#!/usr/bin/env bash
# Structure measurements, so "too split" or "too clumped" comes with a number.
#
#   measure.sh usages  <Name> [path]          production vs test references of a type or method
#   measure.sh cochange <fileA> <fileB> [since] how often two files change in the same commit
#   measure.sh churn   <file> [count]         recent commit subjects touching a file
#   measure.sh size    <file>...              line counts
set -euo pipefail

cmd="${1:-}"; shift || true

usages() {
  local name="$1" path="${2:-.}"
  local all main test decl
  all=$(grep -rnw --include='*.java' --include='*.kt' -e "$name" "$path" 2>/dev/null \
        | grep -v -E '/(build|target|out)/' || true)
  decl=$(printf '%s\n' "$all" | grep -E "(class|interface|object|enum|record|fun|typealias)[[:space:]]+$name\b" || true)
  main=$(printf '%s\n' "$all" | grep -v -E '/(test|testFixtures)/' | grep -v -F -x -e "$decl" | grep -c . || true)
  test=$(printf '%s\n' "$all" | grep -E '/(test|testFixtures)/' | grep -c . || true)
  echo "name: $name"
  echo "declaration: $(printf '%s\n' "$decl" | sed -n '1s/:.*//p')"
  echo "production references (excluding declaration): $main"
  echo "test references: $test"
  echo "files:"
  printf '%s\n' "$all" | grep -v -F -x -e "$decl" | cut -d: -f1 | sort | uniq -c | sort -rn | head -20
}

cochange() {
  local a="$1" b="$2" since="${3:-12.months}"
  local ca cb both
  ca=$(git log --since="$since" --format=%H -- "$a" | sort)
  cb=$(git log --since="$since" --format=%H -- "$b" | sort)
  both=$(comm -12 <(printf '%s\n' "$ca") <(printf '%s\n' "$cb") | grep -c . || true)
  echo "since: $since"
  echo "commits touching A: $(printf '%s\n' "$ca" | grep -c . || true)  ($a)"
  echo "commits touching B: $(printf '%s\n' "$cb" | grep -c . || true)  ($b)"
  echo "commits touching both: $both"
}

churn() {
  local f="$1" n="${2:-20}"
  echo "last $n commits touching $f:"
  git log -n "$n" --format='%h %ad %s' --date=short -- "$f"
}

size() {
  wc -l "$@"
}

case "$cmd" in
  usages)   [ $# -ge 1 ] || { echo "usage: measure.sh usages <Name> [path]" >&2; exit 2; }; usages "$@" ;;
  cochange) [ $# -ge 2 ] || { echo "usage: measure.sh cochange <fileA> <fileB> [since]" >&2; exit 2; }; cochange "$@" ;;
  churn)    [ $# -ge 1 ] || { echo "usage: measure.sh churn <file> [count]" >&2; exit 2; }; churn "$@" ;;
  size)     [ $# -ge 1 ] || { echo "usage: measure.sh size <file>..." >&2; exit 2; }; size "$@" ;;
  *) sed -n '2,8p' "$0" >&2; exit 2 ;;
esac
