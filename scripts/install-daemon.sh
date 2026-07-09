#!/bin/bash
# OpenClaude v2.0 — Install daemon as launchd service (macOS)
#
# Usage: ./scripts/install-daemon.sh
# To uninstall: launchctl unload ~/Library/LaunchAgents/com.openclaude.daemon.plist

set -euo pipefail

REPO_DIR="$(cd "$(dirname "$0")/.." && pwd)"
TEMPLATE="$REPO_DIR/templates/com.openclaude.daemon.plist.template"
PLIST_NAME="com.openclaude.daemon.plist"
PLIST_DIR="$HOME/Library/LaunchAgents"
PLIST_PATH="$PLIST_DIR/$PLIST_NAME"

echo "=== OpenClaude Daemon Installer ==="
echo "Repo: $REPO_DIR"
echo ""

# Check template exists
if [ ! -f "$TEMPLATE" ]; then
    echo "ERROR: Template not found at $TEMPLATE"
    exit 1
fi

# Create LaunchAgents dir if needed
mkdir -p "$PLIST_DIR"

# Unload existing if present
if launchctl list | grep -q "com.openclaude.daemon" 2>/dev/null; then
    echo "Unloading existing daemon..."
    launchctl unload "$PLIST_PATH" 2>/dev/null || true
fi

# Generate plist from template
echo "Generating plist..."
sed -e "s|__REPO_PATH__|$REPO_DIR|g" -e "s|__HOME_PATH__|$HOME|g" "$TEMPLATE" > "$PLIST_PATH"

echo "Installing to $PLIST_PATH"
launchctl load "$PLIST_PATH"

echo ""
echo "Daemon installed and started."
echo "Check status: launchctl list | grep openclaude"
echo "View logs:    tail -f $REPO_DIR/logs/daemon.jsonl"
echo "Uninstall:    launchctl unload $PLIST_PATH && rm $PLIST_PATH"
