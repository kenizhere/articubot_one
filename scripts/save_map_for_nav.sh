#!/usr/bin/env bash
# Save the live /map and optionally start Nav2 in localization mode.
#
# Usage:
#   bash scripts/save_map_for_nav.sh maps/my_world
#   bash scripts/save_map_for_nav.sh maps/my_world --launch-nav
#
# Prerequisites:
#   - Something is publishing /map (real SLAM, not the current stub)
#   - If using --launch-nav: stop any mapping nav.launch.py first (Ctrl+C)
#     so AMCL and SLAM do not both publish map->odom.

set -euo pipefail

MAP_BASE="${1:-maps/my_world}"
LAUNCH_NAV=false
if [[ "${2:-}" == "--launch-nav" ]]; then
  LAUNCH_NAV=true
fi

echo "[save_map_for_nav] Saving map to ${MAP_BASE}.yaml / ${MAP_BASE}.pgm ..."
ros2 run nav2_map_server map_saver_cli -f "${MAP_BASE}"

MAP_YAML="$(pwd)/${MAP_BASE}.yaml"
if [[ ! -f "${MAP_YAML}" ]]; then
  # map_saver may write relative to cwd; also try without forcing pwd
  MAP_YAML="${MAP_BASE}.yaml"
fi

echo "[save_map_for_nav] Saved. Next:"
echo "  1. Stop mapping launch if it is still running (Ctrl+C)."
echo "  2. Start navigation:"
echo "       ros2 launch articubot_one nav.launch.py slam:=False map:=${MAP_YAML}"

if [[ "${LAUNCH_NAV}" == true ]]; then
  echo "[save_map_for_nav] Launching nav in localization mode..."
  exec ros2 launch articubot_one nav.launch.py slam:=False "map:=${MAP_YAML}"
fi
