#!/bin/bash
set -euo pipefail

# Only run in Claude Code remote (web) sessions
if [ "${CLAUDE_CODE_REMOTE:-}" != "true" ]; then
  exit 0
fi

echo "Installing Python dependencies..."
pip install -r "${CLAUDE_PROJECT_DIR}/requirements.txt" \
  --quiet \
  --ignore-installed \
  --break-system-packages 2>/dev/null || \
pip install -r "${CLAUDE_PROJECT_DIR}/requirements.txt" --quiet --ignore-installed
echo "Dependencies installed."
