#!/usr/bin/env bash
# End-to-end anchor test for Freebuff's busy/idle detection.
#
# Starts a fresh Freebuff in a private tmux session, waits for idle, sends one prompt,
# and records every state transition with a timestamp plus a full-pane capture.
#
# IMPORTANT: free mode allows ONE session across CLI and Desktop. If another Freebuff is
# running (including the agent that launched this script), the new instance will park on
# the take-over gate after the prompt is sent and no turn will run. Run this when no other
# Freebuff session is alive.
#
# Usage:
#   local/freebuff-anchor-test.sh [--prompt TEXT] [--timeout SEC] [--max-turn SEC]
#                                 [--session NAME] [--dir PATH] [--poll SEC]
#   local/freebuff-anchor-test.sh --attach PANE [--max-turn SEC]   # monitor only, no keys sent
#
# --max-turn uses the probe's per-pane duration: a turn that stays busy that long is
# reported as hung instead of waiting out --timeout.
#
# Exit: 0 saw busy then idle (anchors hold)   1 saw busy but no idle (completion unclear)
#       2 blocked by the one-session gate      3 never reached idle at startup
#       5 turn still busy for --max-turn (hung)
set -uo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PROBE="$ROOT/local/freebuff-pane-probe.sh"
SESSION="fb-anchor-test"
PROMPT="Reply with exactly: SMOKE_OK"
TIMEOUT=180
POLL=0.5
MAX_TURN=900
ATTACH=""
CPU_BUSY=5        # %cpu of the pane's process tree that counts as working
CPU_IDLE=1        # below this (with no pty output) counts as idle
UNKNOWN_GRACE=8   # seconds of "unknown" before the fallback classifies
FALLBACK=1
OUT="$ROOT/local/fb-anchor-test"

while [ $# -gt 0 ]; do
  case "$1" in
    --prompt)  PROMPT="$2"; shift 2 ;;
    --timeout) TIMEOUT="$2"; shift 2 ;;
    --max-turn) MAX_TURN="$2"; shift 2 ;;
    --attach)  ATTACH="$2"; shift 2 ;;
    --cpu-busy)   CPU_BUSY="$2"; shift 2 ;;
    --cpu-idle)   CPU_IDLE="$2"; shift 2 ;;
    --unknown-grace) UNKNOWN_GRACE="$2"; shift 2 ;;
    --no-fallback) FALLBACK=0; shift ;;
    --session) SESSION="$2"; shift 2 ;;
    --dir)     OUT="$2"; shift 2 ;;
    --poll)    POLL="$2"; shift 2 ;;
    *) echo "unknown argument: $1" >&2; exit 3 ;;
  esac
done

[ -x "$PROBE" ] || { echo "probe not found or not executable: $PROBE" >&2; exit 3; }
mkdir -p "$OUT"
T="${ATTACH:-$SESSION:0.0}"
LOG="$OUT/transitions.log"
: > "$LOG"

cleanup() { [ -n "$ATTACH" ] || tmux kill-session -t "$SESSION" 2>/dev/null; }
trap cleanup EXIT

if [ -z "$ATTACH" ]; then
  tmux kill-session -t "$SESSION" 2>/dev/null
  echo "starting $SESSION ..."
  mkdir -p "$OUT/work"
  if ! tmux new-session -d -s "$SESSION" -x 140 -y 45 -c "$OUT/work" 'freebuff'; then
    echo "could not create tmux session" >&2
    exit 3
  fi
else
  tmux has-session -t "$ATTACH" 2>/dev/null || { echo "no such pane: $ATTACH" >&2; exit 3; }
  echo "monitoring $ATTACH (no session created, no keys sent)"
fi

# Point the probe at this pane for the whole run.
export FREEBUFF_PANE="$T"

# --attach monitors an existing pane: never send keys into it.
if [ -n "$ATTACH" ]; then SEND=0; else SEND=1; fi

# --- activity sampling, used only when the screen anchors fail ---------------------
# GPU jiffies of the pane's whole process tree: a turn that is doing anything burns CPU,
# a parked process does not. Read from /proc so this needs no extra tooling.
CLK=$(getconf CLK_TCK 2>/dev/null || echo 100)

pane_jiffies() {
  local root
  root=$(tmux display -p -t "$T" '#{pane_pid}' 2>/dev/null) || return 1
  [ -n "$root" ] || return 1
  ps -e -o pid=,ppid= 2>/dev/null | awk -v root="$root" '
    { pp[$1]=$2 }
    END {
      tree[root]=1
      do { ch=0; for (p in pp) if (!(p in tree) && (pp[p] in tree)) { tree[p]=1; ch=1 } } while (ch)
      for (p in tree) {
        f = "/proc/" p "/stat"
        if ((getline line < f) > 0) {
          close(f)
          sub(/^.*\) /, "", line)
          split(line, b, " ")
          total += b[12] + b[13]   # utime + stime
        }
      }
      printf "%.0f\n", total
    }'
}

# Sets ACT_CPU (percent over the last interval), ACT_AGE (s since last pty output),
# ACT_CHANGED (1 if the captured screen differs from the previous poll).
# Nanosecond timestamps: at a 0.2 s poll, second granularity gives a zero interval on
# consecutive polls and would report 0% CPU for a pane that is actually working.
last_j=""; last_j_ns=0; last_hash=""
sample_activity() {
  local now now_ns j hash
  now=$(date +%s); now_ns=$(date +%s%N)
  ACT_CPU=0; ACT_CHANGED=0; ACT_AGE=-1
  j=$(pane_jiffies 2>/dev/null) || j=""
  # A shrinking tree (child exits) makes the jiffy total go backwards; that is not
  # negative load, so clamp it and move the baseline to the new total.
  if [ -n "$j" ] && [ -n "$last_j" ] && [ "$now_ns" -gt "$last_j_ns" ] && [ "$j" -ge "$last_j" ]; then
    ACT_CPU=$(( (j - last_j) * 100 * 1000000000 / (CLK * (now_ns - last_j_ns)) ))
  fi
  [ -n "$j" ] && { last_j="$j"; last_j_ns="$now_ns"; }
  hash=$(tmux capture-pane -p -t "$T" 2>/dev/null | md5sum | cut -d' ' -f1)
  if [ -n "$last_hash" ] && [ "$hash" != "$last_hash" ]; then ACT_CHANGED=1; fi
  last_hash="$hash"
  local act
  act=$(tmux display -p -t "$T" '#{window_activity}' 2>/dev/null)
  case "$act" in ''|*[!0-9]*) : ;; *) ACT_AGE=$(( now - act )) ;; esac
}

# 1. Wait for the startup idle anchor (skipped when monitoring an existing pane).
start_deadline=$(( $(date +%s) + 60 ))
startup="idle"
while [ -z "$ATTACH" ] && [ "$(date +%s)" -lt "$start_deadline" ]; do
  startup="$("$PROBE" --pane "$T")" || true
  if [ "$startup" = "idle" ]; then break; fi
  if [ "$startup" = "blocked" ]; then
    echo "blocked at startup — another Freebuff session holds the lease"
    tmux capture-pane -p -t "$T" > "$OUT/000-blocked-startup.txt"
    exit 2
  fi
  sleep "$POLL"
done

if [ "$startup" != "idle" ]; then
  echo "never reached idle at startup (last: ${startup:-none})" >&2
  tmux capture-pane -p -t "$T" > "$OUT/000-startup-failed.txt"
  exit 3
fi

if [ -z "$ATTACH" ]; then
  echo "$(date +%H:%M:%S) idle      (startup)"
  echo "$(date +%H:%M:%S) idle      (startup)" >> "$LOG"
fi
tmux capture-pane -p -t "$T" > "$OUT/010-idle-at-start.txt"

# 2. Send one prompt: -l so no newline submits early, then a real Enter.
sent_at=$(date +%s)
if [ "$SEND" = 1 ]; then
  tmux send-keys -t "$T" -l "$PROMPT"
  sleep 0.3
  tmux send-keys -t "$T" Enter
  echo "$(date +%H:%M:%S) prompt    sent: $PROMPT"
else
  echo "$(date +%H:%M:%S) prompt    not sent (monitor only)"
fi
echo "$(date +%H:%M:%S) prompt    sent" >> "$LOG"

# 3. Record every transition until idle-after-busy, blocked, or timeout.
prev=""
seen_busy=0
seq=20
unknown_since=0
quiet_since=0
busy_since=0
deadline=$(( sent_at + TIMEOUT ))
result=1
while [ "$(date +%s)" -lt "$deadline" ]; do
  line="$("$PROBE" --pane "$T" --duration)" || true
  st="${line% *}"; held="${line##* }"; held="${held%s}"
  [ -n "$st" ] || st="unknown"
  [ -n "$held" ] || held=0

  now=$(date +%s)
  sample_activity
  # Fallback: the anchors say nothing, so decide from CPU and pty output instead.
  # idle~ needs the pane quiet AND cheap for the whole grace window (measured in seconds,
  # not polls), so a slow tool call is never mistaken for the end of the turn.
  if [ "$st" = unknown ]; then
    [ "$unknown_since" -eq 0 ] && unknown_since=$now
    if [ "$FALLBACK" = 1 ]; then
      if [ "$ACT_CPU" -ge "$CPU_BUSY" ] || [ "$ACT_CHANGED" = 1 ]; then
        st=busy~
      elif [ "$ACT_CPU" -le "$CPU_IDLE" ]; then
        [ "$quiet_since" -eq 0 ] && quiet_since=$now
        [ $(( now - quiet_since )) -ge "$UNKNOWN_GRACE" ] && st=idle~
      else
        quiet_since=0
      fi
    fi
  else
    unknown_since=0
    quiet_since=0
  fi

  # The probe's held-duration only covers its own anchors; time busy~ from first sighting.
  if [ "$st" = busy~ ]; then
    [ "$busy_since" -eq 0 ] && busy_since=$now
    held=$(( now - busy_since ))
  else
    busy_since=0
  fi

  # busy~ / idle~ came from the fallback, not from a screen anchor. (Do not use ${st%~}
  # here: bash tilde-expands that pattern and strips nothing.)
  case "$st" in
    busy~) base=busy ;;
    idle~) base=idle ;;
    *)     base="$st" ;;
  esac
  [ "$base" = busy ] && seen_busy=1
  # Hung-turn guard: the probe persists how long this pane has held its state.
  if [ "$base" = busy ] && [ "$held" -ge "$MAX_TURN" ] 2>/dev/null; then
    echo
    echo "HUNG: still busy after ${held}s (limit ${MAX_TURN}s)"
    tmux capture-pane -p -t "$T" > "$OUT/900-hung.txt"
    result=5
    break
  fi
  if [ "$st" != "$prev" ]; then
    seq=$((seq + 10))
    elapsed=$(( $(date +%s) - sent_at ))
    # cpu / pty age / screen-change make a fallback verdict auditable after the fact.
    printf '%s %-9s +%ss (held %ss, cpu %s%%, pty %ss%s)\n' \
      "$(date +%H:%M:%S)" "$st" "$elapsed" "$held" "$ACT_CPU" "$ACT_AGE" \
      "$([ "$ACT_CHANGED" = 1 ] && echo ', screen changed')"
    printf '%s %s +%ss cpu=%s%% pty=%ss chg=%s\n' \
      "$(date +%H:%M:%S)" "$st" "$elapsed" "$ACT_CPU" "$ACT_AGE" "$ACT_CHANGED" >> "$LOG"
    tmux capture-pane -p -t "$T" > "$(printf '%s/%03d-%s.txt' "$OUT" "$seq" "$st")"
    prev="$st"
    [ "$base" = "blocked" ] && { :; }
    if [ "$base" = "blocked" ]; then
      echo
      echo "BLOCKED: the one-session gate pre-empted the turn. No busy/idle transition can be observed."
      result=2
      break
    fi
    if [ "$seen_busy" = 1 ] && [ "$base" = "idle" ]; then
      echo
      if [ "$st" = idle~ ]; then
        echo "RESULT: busy -> idle observed, but the idle verdict came from the fallback (cpu/pty), not an anchor."
      else
        echo "RESULT: busy -> idle observed; both anchors hold."
      fi
      result=0
      break
    fi
  fi
  sleep "$POLL"
done

if [ "$result" = 1 ] && [ "$seen_busy" = 1 ]; then
  echo "RESULT: saw busy but never returned to idle within ${TIMEOUT}s — completion anchor is unreliable."
elif [ "$result" = 1 ] && [ "$seen_busy" = 0 ]; then
  echo "RESULT: never saw busy — the turn did not start (check $OUT for captures)."
fi

echo "evidence: $OUT"
exit "$result"
