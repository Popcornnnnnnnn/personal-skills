#!/usr/bin/env bash
# Required parameters:
# @raycast.schemaVersion 1
# @raycast.title Favorites Micro-Probe
# @raycast.mode compact
# @raycast.packageName Favorites Engine
# @raycast.icon ⚡
# @raycast.description Fast awake-time probe for Bilibili favorites, ledger backlog, and Notion cache.

set -euo pipefail
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"

OUT="$(favorites-engine micro-probe --notify)"
BILI_COUNT="$(python3 -c 'import json,sys; d=json.loads(sys.stdin.read()); print(d["bilibili_live"]["accessible_count"])' <<< "$OUT")"
PENDING="$(python3 -c 'import json,sys; d=json.loads(sys.stdin.read()); print(d["pending_ledger_items"])' <<< "$OUT")"
echo "Bilibili: ${BILI_COUNT} | Pending: ${PENDING}"
