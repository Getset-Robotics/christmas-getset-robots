#!/usr/bin/env bash
# Christmas living room with robots walking around the tree (Isaac Sim 5.1).
#   ./run.sh                                   GUI on the workstation desktop (:0), animates until you close it
#   ./run.sh --record output/x.mp4             also record a video first (tour camera, 50 s), then keep the GUI
#   ./run.sh --headless --record output/x.mp4  video only
#   ./run.sh --preview output/stills           stills from several cameras, then exit
#   ./run.sh --headless --record output/ad/christmas_ad_raw.mp4 --cam ad   the Christmas advert (see README)
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
export DISPLAY="${DISPLAY:-:0}"
if [ -z "${XAUTHORITY:-}" ] && [ -f "/run/user/$(id -u)/gdm/Xauthority" ]; then
  export XAUTHORITY="/run/user/$(id -u)/gdm/Xauthority"
fi
# PYTHONPATH carries ROS 2 and a custom OpenUSD build on this machine; Isaac must not see them.
exec env -u PYTHONPATH "${ISAACSIM_ROOT:-$HOME/isaacsim}/python.sh" scripts/christmas_scene.py "$@"
