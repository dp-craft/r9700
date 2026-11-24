#!/usr/bin/env bash
# stack/serve/vllm/start_heretic_27b.sh — start/stop the heretic vLLM server (Qwen3.8-27B heretic MXFP4,
# profile sly-official/heretic-mxfp4) that local_vllm_direct/settings-redhat.json talks to (no llama-swap).
#   start_heretic_27b.sh start|stop|status|logs|print   then: claude --settings ~/.config/claude/local_vllm_direct/settings-redhat.json
# (was vllm-heretic.sh in ~/.config/claude/local_vllm_direct/, renamed into the amd repo 2026-11-08; that path is now a symlink)
# Single source of truth = settings-redhat.json, shared with start_redhat_27b.sh (owner 2026-11-24: one settings file for
# the local vLLM servers; local_vllm_direct/settings.json is a symlink to it): MAXLEN comes from
# CLAUDE_CODE_MAX_CONTEXT_TOKENS, the port from ANTHROPIC_BASE_URL, and the served name is an alias = ANTHROPIC_MODEL
# (replaces the profile's swift-1.5), so /v1/models shows the RedHat name while heretic runs -- the `# profile=` line
# of stack/serve/var/servers/<port>.cmdline says which one it is.
# MAXSEQS comes from 27b.conf (27B convention 260000/2, user decision 2026-10-25, DC1 re-tune 2026-11-09) — the sly launchers and
# this starter agree on it. 2026-11-09: this starter previously passed the stale MAXSEQS=1.
# `start` runs gpu_exclusive.sh (unloads llama-swap, refuses below FREE_MIB_FLOOR). llama-swap reloads
# its model on its next request and would then contend for VRAM -- don't use both at once.
set -euo pipefail
HERE="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"   # readlink -f: also works via symlink (repo/dp-forge/claude root)
SERVE="$HERE/serve_vllm.sh"
# shellcheck source=../serve_lib.sh
source "$HERE/../serve_lib.sh"
# dp-sharp chat template, as in start_redhat_27b.sh (owner 2026-11-11: one template on every 27B vLLM path).
DP_SHARP="$HERE/templates/dp-sharp-chat_template.jinja"
: "${PROFILE:=sly-official/heretic-mxfp4}"   # Sly 1.8.1 official recipe (DFlash2 drafter, MXFP4), served under the settings alias
SETTINGS=${SETTINGS:-/home/dev/.config/claude/local_vllm_direct/settings-redhat.json}
# the 27B convention (env still wins); MAXLEN itself stays with the settings file (see above)
# shellcheck source=../27b.conf
source "$HERE/../27b.conf"

# status/logs need only the port: a missing or unreadable settings file falls back to ${PORT:-8000}.
# stop refuses instead, so it never stops whatever else holds that port.
FALLBACK_PORT=${PORT:-8000}
if read -r MAXLEN PORT MODEL < <(read_settings_file "$SETTINGS" 2>/dev/null); then
  [[ "$MAXLEN" =~ ^[0-9]+$ ]] || { echo "$SETTINGS: CLAUDE_CODE_MAX_CONTEXT_TOKENS is not an integer ($MAXLEN)" >&2; exit 2; }
else
  case "${1:-start}" in
    status|logs) echo "warning: $SETTINGS missing, unreadable or without a valid URL port -- $1 uses PORT=$FALLBACK_PORT" >&2; PORT=$FALLBACK_PORT;;
    start|stop|print) echo "$SETTINGS: missing, unreadable or without a valid URL port -- ${1:-start} needs it" >&2; exit 2;;
  esac
fi

# the env every resolved-argv call uses (start and print must agree)
serve_env() {
  export PROFILE PORT MAXLEN MAXSEQS SPEC_K
  export KV_DTYPE=fp8 WATCHDOG_MIB=32 GPU_UTIL=0.93 CHAT_TEMPLATE="$DP_SHARP" SERVED_NAME="$MODEL"
}

case "${1:-start}" in
  start)
    serve_env
    "$SERVE" start
    echo "served under alias $MODEL (settings-redhat.json is shared with the RedHat server, so /v1/models shows that name)"
    echo "ready: claude --settings $SETTINGS";;
  stop|status|logs) PORT=$PORT "$SERVE" "$1";;
  print) serve_env; "$SERVE" print;;
  *) echo "usage: $0 start|stop|status|logs|print" >&2; exit 2;;
esac
