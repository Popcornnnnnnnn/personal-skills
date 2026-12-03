#!/bin/sh
set -eu

skill_dir=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
skill_file="$skill_dir/SKILL.md"
social_file="$skill_dir/references/social.md"
search_file="$skill_dir/references/search.md"
web_file="$skill_dir/references/web.md"

require_text() {
  pattern=$1
  file=$2
  label=$3
  if ! rg -q -- "$pattern" "$file"; then
    printf 'FAIL: %s\n' "$label" >&2
    exit 1
  fi
}

forbid_text() {
  pattern=$1
  file=$2
  label=$3
  if rg -q -- "$pattern" "$file"; then
    printf 'FAIL: %s\n' "$label" >&2
    exit 1
  fi
}

# Pressure scenario 1: a broad web query must start immediately, not wait for a
# global Agent Reach health check or a fragile third-party aggregator.
require_text 'agent-reach doctor` for explicit diagnostics' "$skill_file" \
  'broad research skips the global doctor'
require_text '原生搜索|native.*search|web search' "$search_file" \
  'general search prefers the environment-native search tool'

# Pressure scenario 2: X + Reddit + Zhihu + Bilibili research uses
# BrowserOS neo, fans out, and stops after new sources stop adding signal.
require_text 'requires? interaction|needs interaction' "$skill_file" 'interactive sites use the browsing workflow'
require_text 'browseros-neo' "$skill_file" 'browser route loads BrowserOS neo'
require_text 'independent public lookups in parallel' "$skill_file" 'independent reads fan out in parallel'
require_text 'stop when the evidence answers' "$skill_file" 'multi-site research has a saturation stop rule'
require_text '只关闭本次任务新建' "$social_file" \
  'BrowserOS neo preserves pre-existing tabs'
require_text '顺序操作同一标签页' "$social_file" \
  'BrowserOS neo navigation does not race one reused tab'

# Pressure scenario 3: Xiaohongshu gets one cheap CLI attempt, then falls back
# to an authenticated BrowserOS neo route without using the in-app browser as
# the default login surface.
require_text 'xhs.*BrowserOS neo' "$social_file" \
  'Xiaohongshu routes from xhs-cli to BrowserOS neo'
require_text '使用 Neo 及其中现有会话' "$social_file" \
  'login-dependent social research can reuse connected Chrome'
require_text 'browseros-neo' "$social_file" \
  'in-app browser is not the default authenticated social surface'

# Pressure scenario 4: a failing backend cannot stall the whole task or be
# repeatedly re-probed during the same research window.
require_text 'eight seconds' "$skill_file" 'each backend has a short deadline'
require_text '30 minutes' "$skill_file" 'failed backend health is cached for 30 minutes'
require_text 'Jina.*最后|最后.*Jina' "$web_file" 'Jina Reader is a last-resort fallback'

forbid_text 'agent-browser' "$skill_file" 'retired routing skill is no longer referenced'
forbid_text '动手前先体检' "$skill_file" 'legacy global preflight rule is removed'
forbid_text '先跑 `agent-reach doctor --json`' "$social_file" \
  'platform routes do not require the global doctor'

printf 'PASS: fast cross-site routing contract\n'
