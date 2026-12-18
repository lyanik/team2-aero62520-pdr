#!/usr/bin/env bash
# Start the D435i preview with the transport settings verified on the lab VM.
set -eo pipefail

usage() {
  cat <<'EOF'
Usage: bash scripts/run_vision.sh [--build] [--tabletop] [--no-rviz] [--raw-colours] [--ranges FILE]

  --build       Build aero_vision and its workspace dependencies before launch.
  --tabletop    Try dark-pixel rejection; may miss dark blue/green/purple blocks.
  --no-rviz     Run the camera and detector without opening RViz.
  --raw-colours Disable recent-frame colour confirmation for diagnostics.
  --ranges FILE Require this HSV calibration file instead of ~/aero-colours.json.

The default starts 640x480x15 RGB-D, Reliable transport and a 15 Hz processing
ceiling. Existing ~/aero-colours.json is validated and loaded automatically.
ROS_DISTRO selects /opt/ros/<distro>; otherwise a sole installation is selected.
AERO_ROS_SETUP can name a setup.bash for a ROS installation outside /opt/ros.
Stop any previous camera/detector launch before running this script.
EOF
}

build=false
tabletop=false
rviz=true
stable_colours=true
ranges="${HOME}/aero-colours.json"
ranges_required=false
while (($#)); do
  case "$1" in
    --build) build=true; shift ;;
    --tabletop) tabletop=true; shift ;;
    --no-rviz) rviz=false; shift ;;
    --raw-colours) stable_colours=false; shift ;;
    --ranges)
      if (($# < 2)) || [[ -z "$2" ]]; then
        echo '--ranges requires a file path.' >&2
        exit 2
      fi
      ranges="$2"
      ranges_required=true
      shift 2
      ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown option: $1" >&2; usage >&2; exit 2 ;;
  esac
done

if [[ "$ranges" != /* ]]; then
  ranges="${PWD}/$ranges"
fi
workspace="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$workspace"

ros_setup="${AERO_ROS_SETUP:-}"
if [[ -z "$ros_setup" ]]; then
  if [[ -n "${ROS_DISTRO:-}" ]]; then
    ros_setup="/opt/ros/${ROS_DISTRO}/setup.bash"
  else
    shopt -s nullglob
    setups=(/opt/ros/*/setup.bash)
    shopt -u nullglob
    if ((${#setups[@]} != 1)); then
      echo 'Select your ROS installation, for example: export ROS_DISTRO=lyrical' >&2
      exit 2
    fi
    ros_setup="${setups[0]}"
  fi
fi
if [[ ! -f "$ros_setup" ]]; then
  echo "ROS setup file does not exist: $ros_setup" >&2
  exit 2
fi
# ROS setup scripts may reference unset variables, so do not enable nounset.
source "$ros_setup"

if [[ "$ranges_required" == true && ! -f "$ranges" ]]; then
  echo "Calibration file does not exist: $ranges" >&2
  exit 2
fi
if [[ "$build" == true ]]; then
  colcon build --packages-up-to aero_vision
fi
if [[ ! -f install/setup.bash ]]; then
  echo 'Workspace is not built. Run: bash scripts/run_vision.sh --build' >&2
  exit 2
fi
source install/setup.bash

prefix="$(ros2 pkg prefix aero_vision)"
case "$prefix" in
  "$workspace"/install|"$workspace"/install/*) ;;
  *) echo "aero_vision resolved outside this workspace: $prefix. Rebuild this checkout." >&2
     exit 2 ;;
esac
share="${prefix}/share/aero_vision"
params="${share}/config/blocks.yaml"
if [[ "$tabletop" == true ]]; then
  params="${share}/config/tabletop_trial.yaml"
fi
camera_config="${share}/config/camera_reliable.example.yaml"
for file in "$params" "$camera_config"; do
  if [[ ! -f "$file" ]]; then
    echo "Missing installed configuration: $file. Rebuild this checkout." >&2
    exit 2
  fi
done

palette_args=()
if [[ -f "$ranges" ]]; then
  python3 - "$ranges" <<'PY'
import sys
from aero_vision.detector import load_ranges

try:
    palette = load_ranges(sys.argv[1])
except (ValueError, TypeError, OSError) as exc:
    raise SystemExit(f'Invalid calibration file {sys.argv[1]}: {exc}')
print(f'Using calibration: {sys.argv[1]} ({", ".join(palette)})')
PY
  palette_args=("colour_ranges_file:=$ranges")
else
  echo "Using default palette; no calibration file found at $ranges."
fi

exec ros2 launch aero_vision blocks.launch.py \
  "start_rviz:=$rviz" \
  camera_profile:=640x480x15 \
  processing_rate_hz:=15.0 \
  colour_reliability:=reliable \
  depth_reliability:=reliable \
  "stabilize_colours:=$stable_colours" \
  "camera_config_file:=$camera_config" \
  "params_file:=$params" \
  "${palette_args[@]}"
