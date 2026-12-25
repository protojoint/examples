# Linear gripper

Run from this extracted `linear_gripper/` directory. The article contains the editor walkthrough. Do not use the generic demo command in the original package README. The demo must remain off for this check. See NOTICE.md and LICENSE-SCOPE.md for attribution and license scope.

## Terminal 1

```bash
source /opt/ros/jazzy/setup.bash
colcon build --packages-select linear_gripper
source install/setup.bash
export ROS_LOCALHOST_ONLY=1
export ROS_DOMAIN_ID=123
export GZ_IP=127.0.0.1
export GZ_PARTITION=gripper_reader_local
ros2 launch linear_gripper gazebo.launch.py \
  fixed:=true demo:=false rviz:=false headless:=true
```

## Terminal 2

Open another shell in the same directory.

```bash
source /opt/ros/jazzy/setup.bash
source install/setup.bash
export ROS_LOCALHOST_ONLY=1
export ROS_DOMAIN_ID=123
export GZ_IP=127.0.0.1
export GZ_PARTITION=gripper_reader_local
python3 checks/check_feedback.py
```

The check sends only left-jaw targets, 0, 0.012 and 0 meters. The follower commands the right jaw. A 12 mm move per jaw increases the opening by 24 mm. Press Ctrl+C in terminal 1 to stop. See NOTICE.md and LICENSE-SCOPE.md for rights and limits.
