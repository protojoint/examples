# DH parameters from a robot's URDF

Blog post: [DH parameters from a STEP model: axis to axis](https://protojoint.ai/blog/dh-parameters-from-step-model/)

A five-joint desk arm (`desk_arm/`, a ROS 2 package exported from ProtoJoint) and two scripts:

- `dh_from_urdf.py` reads each revolute joint's axis from the URDF at the zero pose, builds standard (distal) DH frames
  along those axes and prints the table. It needs Python 3 and NumPy, not ROS.
- `dh_markers.py` publishes what it built as RViz markers: the axes in gray, each common normal (a) in green, each offset
  along an axis (d) in yellow, and each DH frame's x in red and z in blue.

## The table

    python3 dh_from_urdf.py desk_arm/urdf/desk_arm.urdf shoulder_pan shoulder_lift elbow_flex wrist_flex wrist_roll gripper --markers markers.json

The joints are given from the base out; the last one's axis stands for the tool frame's z.

## In RViz (ROS 2 Jazzy)

Needs robot_state_publisher, joint_state_publisher and rviz2 (on Ubuntu: `sudo apt install ros-jazzy-robot-state-publisher ros-jazzy-joint-state-publisher ros-jazzy-rviz2`).

    mkdir -p ws/src && cp -r desk_arm ws/src/ && cd ws && colcon build && source install/setup.bash
    ros2 run robot_state_publisher robot_state_publisher install/desk_arm/share/desk_arm/urdf/desk_arm.urdf &
    ros2 run joint_state_publisher joint_state_publisher &
    python3 ../dh_markers.py ../markers.json base_link &
    rviz2 -d ../dh.rviz

MIT License, Copyright (c) 2026 ProtoJoint AI. See LICENSE.txt.
