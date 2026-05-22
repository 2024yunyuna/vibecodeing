#!/bin/zsh
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
BASE_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
PLIST_TEMPLATE="${SCRIPT_DIR}/com.zty.career-checker-reminder.plist.template"
PLIST_TARGET="${HOME}/Library/LaunchAgents/com.zty.career-checker-reminder.plist"

if [[ "${1:-install}" == "remove" ]]; then
  launchctl unload "${PLIST_TARGET}" 2>/dev/null || true
  rm -f "${PLIST_TARGET}"
  echo "Removed ${PLIST_TARGET}"
  exit 0
fi

sed "s#__BASE_DIR__#${BASE_DIR}#g" "${PLIST_TEMPLATE}" > "${PLIST_TARGET}"
launchctl unload "${PLIST_TARGET}" 2>/dev/null || true
launchctl load "${PLIST_TARGET}"
echo "Installed ${PLIST_TARGET}"
