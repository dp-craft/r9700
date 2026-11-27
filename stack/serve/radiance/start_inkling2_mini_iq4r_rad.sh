#!/usr/bin/env bash
# stack/serve/radiance/start_inkling2_mini_iq4r_rad.sh — start/stop native Radiance ("rad") serving
# StillDeadcode/inkling-2-mini-iq4r-v4 @ inkling-2-mini-iq4r-v4.rad (thinkingmachines/Inkling-2-Mini, looped MoE
# 26B / 3.5B active, experts in IQR-V4 + incoai's DFlash2 drafter; card KL 0.0066 vs the release) on one card.
#   start_inkling2_mini_iq4r_rad.sh start|serve|stop|status|logs|print   (start also opens claude --settings ~/.config/claude/local_vllm_direct/settings-redhat.json; serve = headless)
# Thin over serve_radiance.sh `start` (which owns: gpu_exclusive, VRAM floor, health poll, cmdline
# record, graceful stop + TIME_WAIT wait). This file pins only what is model-specific.
# IMAGE = RADIANCE_IMAGE (stack/serve/images.conf): the card says "Needs radiance >= 2.3.0".
# Why Radiance and not Sly for Inkling: at the same capped clocks it beat Sly 1.14.1 on every measure (8k decode
# 128.4 vs 124.3, prefill 5408 vs 3319 tok/s, TTFT 1.73 vs 2.76 s, peak 22180 vs 27979 MiB — MEASURED, campaign
# campaigns/perf/2026-11-27-1417-sly-radiance-upgrade-27b-inkling, inkrad vs inksly, n=1).
# Flags = the card's serve config (i8 KV, k 7, draft-window adaptive, max-model-len 200000) with tp 1 and 2 seqs
# (one card; the card's 8 seqs are its tp-2 figure) — exactly the campaign's inkrad arm. Plus:
#   --gpu-headroom-mib 596 instead of the default 96 (the headroom issue is live, docs/guides/vllm/known-issues.md);
#   EXTRA_ARGS appended last (a later flag wins).
# Port and served name come from SETTINGS (default the 27b's settings-redhat.json, owner 2026-11-27: no separate
# Claude config), so the same config works unchanged. A readable file's port always wins, even over an exported PORT
# (as in the other starters); PORT is the fallback only when the file is unreadable (status/logs). The name is an
# alias: Claude and /v1/models show the 27b's name while Inkling answers (same pattern as the Ornith/IQ4R starters).
# MAXLEN is the model's own 200000 (the .rad was converted with --max-ctx 200000), NOT the settings' 260000:
# Claude's window there is larger than the server's, so a session past ~200k tokens gets a context error before
# Claude's auto-compact (205000) runs. Port 8000 is shared with the 27B starters: one server at a time.
# Fetch (15.5 GB, one file):
#   /mnt/Lin1/work/vllm/sly-radiance/tools/hf-venv/bin/hf download StillDeadcode/inkling-2-mini-iq4r-v4 \
#     --revision e1eca628 --include "inkling-2-mini-iq4r-v4.rad" \
#     --local-dir /mnt/Lin1/work/radiance/models/StillDeadcode__inkling-2-mini-iq4r-v4@e1eca628
set -euo pipefail
HERE="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"   # readlink -f: also works via symlink (repo/dp-forge root)
# shellcheck source=../serve_lib.sh
source "$HERE/../serve_lib.sh"
SERVE="$HERE/serve_radiance.sh"
SETTINGS=${SETTINGS:-$HOME/.config/claude/local_vllm_direct/settings-redhat.json}
# status/logs need only the port: a missing or unreadable settings file falls back to ${PORT:-8000}.
# stop refuses instead, so it never stops whatever else holds that port.
if ! read -r _ SET_PORT MODEL < <(read_settings_file "$SETTINGS" 2>/dev/null); then
  case "${1:-start}" in
    status|logs) echo "warning: $SETTINGS missing, unreadable or without a valid URL port -- $1 uses PORT=${PORT:-8000}" >&2; SET_PORT=${PORT:-8000};;
    start|serve|stop|print) echo "$SETTINGS: missing, unreadable or without a valid URL port -- ${1:-start} needs it" >&2; exit 2;;
  esac
fi
MODEL_DIR=${MODEL_DIR:-/mnt/Lin1/work/radiance/models/StillDeadcode__inkling-2-mini-iq4r-v4@e1eca628}
RAD_FILE=${RAD_FILE:-$MODEL_DIR/inkling-2-mini-iq4r-v4.rad}
IMAGE=${IMAGE:-$RADIANCE_IMAGE}   # stack/serve/images.conf (via serve_lib.sh): one Radiance version
PORT=${SET_PORT:-${PORT:-8000}}   # the settings file's port wins; an exported PORT only when the file is unreadable
MAXLEN=200000; MAXSEQS=2   # the .rad's --max-ctx; 2 seqs on one card (the campaign's inkrad arm)
FREE_MIB_FLOOR=${FREE_MIB_FLOOR:-30000}
EXTRA_ARGS="--gpu-headroom-mib 596 --num-speculative-tokens 7 --draft-window adaptive ${EXTRA_ARGS:-}"

case "${1:-start}" in
  start|serve)   # serve = server only (headless: scripts, agents); start also opens the Claude session
    RAD_FILE=$RAD_FILE IMAGE=$IMAGE PORT=$PORT MAXLEN=$MAXLEN MAXSEQS=$MAXSEQS SERVED_NAME=$MODEL \
      FREE_MIB_FLOOR=$FREE_MIB_FLOOR EXTRA_ARGS=$EXTRA_ARGS "$SERVE" start
    echo "served under alias $MODEL (settings-redhat.json is shared with the 27B server, so /v1/models shows that name)"
    echo "ready: claude --settings $SETTINGS"
    [ "${1:-start}" = serve ] || claude --settings "$SETTINGS" --verbose;;
  stop|status|logs|print)
    RAD_FILE=$RAD_FILE IMAGE=$IMAGE PORT=$PORT MAXLEN=$MAXLEN MAXSEQS=$MAXSEQS SERVED_NAME=$MODEL \
      FREE_MIB_FLOOR=$FREE_MIB_FLOOR EXTRA_ARGS=$EXTRA_ARGS "$SERVE" "$1";;
  *) echo "usage: $0 start|serve|stop|status|logs|print" >&2; exit 2;;
esac
