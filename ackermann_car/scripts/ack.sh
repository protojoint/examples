#!/bin/bash
# The steering step test: the rc_car package in Gazebo (headless), one run per variant (see ack_prep.py), driven
# through a script of Twists by ack_log.py while it logs the steering and the true and odometry turn.
#   bash ack.sh <package folder> <out folder> [variants, "export p1"] [script]
# Each variant is built in a new folder under /tmp. LIM is the plugin's steering_limit (0.477345 in rc_car).
# MIT License, Copyright ProtoJoint AI.
SRC="$1"; OUT="$2"; VARIANTS="${3:-export p1}"; SCRIPT="${4:-3:0.5:0,6:0.5:0.5948,4:0.5:0,6:0.5:3,3:0:0}"; HERE="$(cd "$(dirname "$0")" && pwd)"
echo "args: src=$SRC out=$OUT variants=$VARIANTS script=$SCRIPT steering_limit=${LIM:-0.477345}"
[ -f "$SRC/package.xml" ] || { echo "no package: $SRC"; exit 2; }
mkdir -p "$OUT" || exit 2
source /opt/ros/jazzy/setup.bash
export ROS_DOMAIN_ID=58 GZ_PARTITION="ack$$"
if pgrep -af '[g]z sim'; then echo "a Gazebo is already running: not starting another"; exit 3; fi
{ echo "gz: $(gz sim --versions 2>&1 | tail -1)"; dpkg-query -W ros-jazzy-ros-gz-sim ros-jazzy-ros-gz-bridge ros-jazzy-rclpy 2>/dev/null; } > "$OUT/versions.txt"
cat "$OUT/versions.txt"
WS=$(mktemp -d /tmp/ackermann.XXXXXX) || exit 1
: > "$OUT/changes.txt"
for V in $VARIANTS; do
  mkdir -p "$WS/$V/src" && cp -r "$SRC" "$WS/$V/src/" || exit 1
  PD="$WS/$V/src/$(basename "$SRC")"
  python3 "$HERE/ack_prep.py" "$PD" "$V" "$OUT/changes.txt" > "$OUT/prep_$V.txt" 2>&1 || { echo "prep failed $V"; cat "$OUT/prep_$V.txt"; exit 1; }
  (cd "$WS/$V" && colcon build > "$OUT/colcon_$V.txt" 2>&1) || { echo "colcon failed $V"; tail -20 "$OUT/colcon_$V.txt"; exit 1; }
  cp "$PD"/urdf/*.urdf "$OUT/$V.urdf"
done
PKG=$(basename "$SRC")
run() {
  local V=$1
  source "$WS/$V/install/setup.bash"
  local GZ0; GZ0=$(pgrep -f '[g]z sim' | sort)
  setsid ros2 launch "$PKG" gazebo.launch.py headless:=true rviz:=false fixed:=false demo:=false > "$OUT/launch_$V.txt" 2>&1 & local LP=$!
  if ! timeout 120 ros2 topic echo --once /ground_truth nav_msgs/msg/Odometry > /dev/null 2>&1; then
    echo "[$V] no /ground_truth in 120 s"; tail -15 "$OUT/launch_$V.txt"
  else
    sleep 3
    local W0; W0=$(date +%s.%N)
    python3 "$HERE/ack_log.py" "$OUT/run_$V.csv" 0.26 0.18 "${LIM:-0.477345}" "$SCRIPT" > "$OUT/run_$V.txt" 2>&1
    local W1; W1=$(date +%s.%N)
    grep -E '^ROWS|Traceback|Error' "$OUT/run_$V.txt"
    echo "[$V] wall $(python3 -c "print(round($W1 - $W0, 1))") s"
  fi
  kill -INT -- "-$LP" 2>/dev/null; sleep 6; kill -TERM -- "-$LP" 2>/dev/null; sleep 2; kill -KILL -- "-$LP" 2>/dev/null
  local P; for P in $(pgrep -f '[g]z sim' | sort); do echo "$GZ0" | grep -qx "$P" || { echo "[$V] ending leftover gz sim $P"; kill -9 "$P" 2>/dev/null; }; done
  sleep 1
}
for V in $VARIANTS; do run "$V"; done
echo "=== done"; ls -la "$OUT"
