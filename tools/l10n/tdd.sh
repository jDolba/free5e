#!/usr/bin/env bash
# Record RED/GREEN evidence of a test-first cycle.
# Usage: tools/l10n/tdd.sh <step-id> <red|green|characterization> <unittest selector...|ALL>
#   red              : the selected tests MUST fail (exit != 0), else this script fails
#   green            : the selected tests MUST pass
#   characterization : tests written after the code (recorded as such, must pass)
# Logs: build/logs/tdd/<step-id>.<phase>.log  (+ one line appended to build/logs/tdd/INDEX.tsv)
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
STEP="$1"; PHASE="$2"; shift 2
LOGDIR="$ROOT/build/logs/tdd"; mkdir -p "$LOGDIR"
LOG="$LOGDIR/${STEP}.${PHASE}.log"
{
  echo "# step=$STEP phase=$PHASE"
  echo "# date=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "# git_head=$(git -C "$ROOT" rev-parse HEAD) dirty_files=$(git -C "$ROOT" status --porcelain | wc -l)"
  echo "# python=$(python3 --version 2>&1)"
  echo "# command: python3 -m unittest -v $*"
  echo
} > "$LOG"
if [ "${1:-}" = "ALL" ]; then
  ( cd "$ROOT/tools/l10n" && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -v -s tests -t . ) >> "$LOG" 2>&1
else
  ( cd "$ROOT/tools/l10n" && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v "$@" ) >> "$LOG" 2>&1
fi
RC=$?
case "$PHASE" in
  red) [ $RC -ne 0 ] && OK=yes || OK=no ;;
  green|characterization) [ $RC -eq 0 ] && OK=yes || OK=no ;;
  *) echo "unknown phase $PHASE"; exit 2 ;;
esac
echo "# exit_code=$RC expectation_met=$OK" >> "$LOG"
printf "%s\t%s\t%s\t%s\t%s\t%s\n" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$STEP" "$PHASE" "$RC" "$OK" "build/logs/tdd/${STEP}.${PHASE}.log" >> "$LOGDIR/INDEX.tsv"
tail -n 15 "$LOG"
echo "==> $STEP $PHASE exit=$RC expectation_met=$OK"
[ "$OK" = yes ]
