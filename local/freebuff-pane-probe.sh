#!/usr/bin/env bash
# Readiness probe for a Freebuff TUI pane.
#
# Answers one question: is the agent in that pane busy or idle?
# Uses three anchors observed on Freebuff 0.2.38 (2026-12-09):
#   busy    -> status line "<n>s" elapsed timer + "Esc"  (e.g. "working...  1m 30s  ■ Esc")
#   idle    -> the empty composer box is shown          ("Add to the current task (/ for commands)")
#   blocked -> the single-session gate                  ("Take over to stop the other session")
#              Free mode permits ONE session across CLI and Desktop, so a second instance
#              parks on this banner instead of running a turn.
#
# Anchors are read from the BOTTOM of the pane only. The TUI redraws in place and the
# pane also echoes earlier conversation, so "working..." can appear in scrollback while
# the agent is idle -- scanning the whole pane gives false BUSY.
#
# Usage:
#   freebuff-pane-probe.sh [--pane TARGET] [--json] [--debug] [--duration]
#   freebuff-pane-probe.sh [--pane TARGET] --wait idle|busy [--timeout SECONDS] [--interval SECONDS]
#
# Default pane: $FREEBUFF_PANE, else freebuff-main:0.0
#
# Exit status:
#   0 idle   1 busy   2 blocked   3 unknown
#   4 error (pane/session missing, tmux failed, wait timed out)
#
# "blocked" is not a transient: a second Freebuff instance will never become idle while
# another holds the session. Killing the other session is NOT this script's business.
set -uo pipefail

PANE="${FREEBUFF_PANE:-freebuff-main:0.0}"
JSON=0
DEBUG=0
DURATION=0
WAIT=""
TIMEOUT=180
INTERVAL=2

while [ $# -gt 0 ]; do
  case "$1" in
    --pane)     PANE="${2:?--pane needs a target}"; shift 2 ;;
    --json)     JSON=1; shift ;;
    --debug)    DEBUG=1; shift ;;
    --duration) DURATION=1; shift ;;
    --wait)     WAIT="${2:?--wait needs idle|busy}"; shift 2 ;;
    --timeout)  TIMEOUT="${2:?}"; shift 2 ;;
    --interval) INTERVAL="${2:?}"; shift 2 ;;
    -h|--help)  sed -n '2,40p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *)          echo "unknown argument: $1" >&2; exit 4 ;;
  esac
done

# How long the pane has been in ITS CURRENT state is not derivable from one capture, so the
# last observed state is persisted per pane. A harness can use it to time out a hung turn.
STATE_DIR="${XDG_RUNTIME_DIR:-${TMPDIR:-/tmp}}/freebuff-pane-probe-$(id -u)"
mkdir -p "$STATE_DIR" 2>/dev/null
STATE_FILE="$STATE_DIR/$(printf '%s' "$PANE" | tr -c 'A-Za-z0-9_.-' '_').state"

record_state() {  # shellcheck disable=2139
  local now prev_state="" prev_since=""
  now=$(date +%s)
  if [ -f "$STATE_FILE" ]; then read -r prev_state prev_since < "$STATE_FILE"; fi
  if [ "$prev_state" = "$1" ] && [ -n "$prev_since" ] && [ "$prev_since" -le "$now" ] 2>/dev/null; then
    SINCE="$prev_since"
  else
    SINCE="$now"
  fi
  DURATION_S=$(( now - SINCE ))
  printf '%s %s\n' "$1" "$SINCE" > "$STATE_FILE.tmp.$$" && mv -f "$STATE_FILE.tmp.$$" "$STATE_FILE"
}

if ! command -v tmux >/dev/null 2>&1; then
  echo "tmux not found on PATH" >&2
  exit 4
fi

# Read the pane and keep the last N non-empty, right-trimmed lines in TAIL.
# Only the tail is trustworthy: the composer and status line are the bottom of the screen.
read_pane() {
  local cap
  cap="$(tmux capture-pane -p -J -t "$PANE" 2>/dev/null)" || return 1
  # Right-trim, drop blank lines, keep the last 8.
  TAIL="$(printf '%s\n' "$cap" | sed 's/[[:space:]]*$//' | grep -v '^$' | tail -n 8)"
  [ -n "$TAIL" ] || return 1
  return 0
}

# probe_once -> sets STATE and WHY
probe_once() {
  STATE="unknown"; WHY=""
  if ! read_pane; then
    STATE="error"; WHY="pane '$PANE' not readable"
    return
  fi

  # busy: an elapsed timer next to an Esc hint, on one of the last 8 non-empty lines.
  if printf '%s\n' "$TAIL" | grep -Eq '([0-9]+m *)?[0-9]+s.*(Esc|■)|working\.\.\..*(Esc|■)'; then
    STATE="busy"
    WHY="$(printf '%s\n' "$TAIL" | grep -Em1 '([0-9]+m *)?[0-9]+s.*(Esc|■)|working\.\.\..*(Esc|■)')"
    return
  fi

  # blocked: the single-session / take-over gate. Checked before idle, because the gate
  # draws its own box and can sit next to composer-looking chrome.
  if printf '%s\n' "$TAIL" | grep -Eqi 'take over|allows one session across'; then
    STATE="blocked"
    WHY="$(printf '%s\n' "$TAIL" | grep -Eim1 'take over|allows one session across')"
    return
  fi

  # idle: composer box closed (bottom border) with its prompt text inside.
  if printf '%s\n' "$TAIL" | grep -q '╰' && printf '%s\n' "$TAIL" | grep -q 'for commands'; then
    STATE="idle"
    WHY="$(printf '%s\n' "$TAIL" | grep -m1 'for commands')"
    return
  fi

  WHY="no busy timer and no composer box in the last 8 non-empty lines"
}

emit() {
  local state="$1" why="$2"
  record_state "$state"
  if [ "$JSON" -eq 1 ]; then
    # Minimal JSON string escaping: quotes and backslashes are enough for pane text.
    local esc
    esc="$(printf '%s' "$why" | sed -e 's/\\/\\\\/g' -e 's/"/\\"/g' | tr -d '\000-\037')"
    printf '{"pane":"%s","state":"%s","since":%s,"duration_s":%s,"evidence":"%s"}\n' \
      "$PANE" "$state" "$SINCE" "$DURATION_S" "$esc"
  elif [ "$DURATION" -eq 1 ]; then
    # Opt-in: "<state> <seconds>". Default stdout stays state-only so harnesses that
    # compare the whole line keep working.
    printf '%s %ss\n' "$state" "$DURATION_S"
    [ "$DEBUG" -eq 1 ] && printf '  anchor: %s\n  pane:   %s\n' "$why" "$PANE" >&2
  else
    printf '%s\n' "$state"
    [ "$DEBUG" -eq 1 ] && printf '  anchor: %s\n  in this state for: %ss\n  pane:   %s\n' "$why" "$DURATION_S" "$PANE" >&2
  fi
}

if [ -z "$WAIT" ]; then
  probe_once
  emit "$STATE" "$WHY"
  case "$STATE" in
    idle)    exit 0 ;;
    busy)    exit 1 ;;
    blocked) exit 2 ;;
    unknown) exit 3 ;;
    *)       exit 4 ;;
  esac
fi

# Poll until the wanted state, so a harness never types into a running turn.
case "$WAIT" in idle|busy) : ;; *) echo "--wait takes idle or busy" >&2; exit 4 ;; esac
deadline=$(( $(date +%s) + TIMEOUT ))
while :; do
  probe_once
  if [ "$STATE" = "$WAIT" ]; then
    emit "$STATE" "$WHY"
    exit 0
  fi
  if [ "$STATE" = "error" ] || [ "$STATE" = "blocked" ]; then
    emit "$STATE" "$WHY"
    exit 4
  fi
  if [ "$(date +%s)" -ge "$deadline" ]; then
    emit "$STATE" "timed out after ${TIMEOUT}s waiting for '$WAIT' (last: $WHY)"
    exit 4
  fi
  sleep "$INTERVAL"
done
