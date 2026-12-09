# desk_arm

Exported from ProtoJoint: 8 links, 7 joints. Units: meters, radians, kilograms, kg·m².

## Files

- `urdf/desk_arm.urdf`
- `package.xml`
- `CMakeLists.txt`
- `scripts/mimic_joints.py`
- `launch/display.launch.py`
- `rviz/display.rviz`
- `launch/gazebo.launch.py`
- `config/gz_bridge.yaml`
- `worlds/default.sdf`
- `rviz/gazebo.rviz`
- `scripts/demo_motion.py`
- `meshes/`: one binary STL per link (per color of its bodies), in the link's own frame, in meters

## ROS 2

On Ubuntu 24.04 with ROS 2 Jazzy, from the folder where the zip is:

```bash
sudo apt install ros-dev-tools             # colcon, once
source /opt/ros/jazzy/setup.bash
mkdir -p ~/ros2_ws/src
python3 -m zipfile -e desk_arm.zip ~/ros2_ws/src/   # python3 is there already; unzip may not be
cd ~/ros2_ws
colcon build --packages-select desk_arm
source install/setup.bash
ros2 launch desk_arm display.launch.py
```

`urdf/desk_arm.urdf` finds its meshes as `package://desk_arm/meshes/...`.

Exported again, the new zip unpacked over the old one: run `colcon build --packages-select desk_arm` before you launch, as launch reads the URDF in `install/`, which still holds the old robot until the build.

### In Gazebo

A new terminal needs the two `source` lines again:

```bash
sudo apt install ros-jazzy-ros-gz        # Gazebo Harmonic and ros_gz, once
source /opt/ros/jazzy/setup.bash
source ~/ros2_ws/install/setup.bash
ros2 launch desk_arm gazebo.launch.py demo:=true
```

`launch/gazebo.launch.py` starts Gazebo with `worlds/default.sdf` (the ground, the sun and the systems the sensors need), spawns the URDF from `robot_description` welded to the world where its root link stands in the design (`fixed:=false` lets it free: a mobile robot), bridges Gazebo's topics and ROS 2's (`config/gz_bridge.yaml`) and opens RViz with `rviz/gazebo.rviz`, which shows the robot, its frames and its sensors; everything runs on Gazebo's clock (`use_sim_time`). `demo:=true` starts `scripts/demo_motion.py`: every joint swings within its limits, all at once, each 1/N of an 8 s period after the one before, no link coming within 10 mm of the ground (to keep that: shoulder_lift swings 47 % as far as it would, elbow_flex 47 %, wrist_flex 47 %, gripper 51 %), and RViz follows Gazebo. `rviz:=false` leaves RViz out, `headless:=true` Gazebo's window (the sensors still render).

Each joint is held and moved by Gazebo's position servo (JointPositionController by velocity commands: at most 4.23 rad/s or m/s, 0.9 of the velocity limit, as hard as its effort limit, 2.9, lets). Publish a position to move it:

| Joint | Command (std_msgs/msg/Float64: rad, or m for a prismatic joint) | Range |
|---|---|---|
| shoulder_pan | `/shoulder_pan/cmd_pos` | -2.61799387799 to 2.61799387799 |
| shoulder_lift | `/shoulder_lift/cmd_pos` | -1.74532925199 to 1.74532925199 |
| elbow_flex | `/elbow_flex/cmd_pos` | -1.1344640138 to 1.91986217719 |
| wrist_flex | `/wrist_flex/cmd_pos` | -1.65806278939 to 1.57079632679 |
| wrist_roll | `/wrist_roll/cmd_pos` | -2.79252680319 to 2.79252680319 |
| gripper | `/gripper/cmd_pos` | 0 to 0.785398163397 |

```bash
ros2 topic pub --once /shoulder_pan/cmd_pos std_msgs/msg/Float64 "{data: 1.308996939}"
```

Motion links: `gripper_mimic` follows `gripper` (× -1). Gazebo Harmonic applies the URDF's `<mimic>` only with its bullet-featherstone physics engine, and the package's world runs DART, Gazebo's default, which leaves it out; so each follower has a position servo of its own that `scripts/mimic_joints.py` (started by `gazebo.launch.py`) drives from its leader's position in `/joint_states`: command the leader only.

## Sensors

Each sensor is a frame on the link its part rides in, `<name>_link`: x forward, y left, z up (REP 103). A camera also has `<name>_optical_frame`, z forward, x right, y down, the frame its images and camera_info are in. In Gazebo the sensors publish on the topics below, which `config/gz_bridge.yaml` brings into ROS 2.

| Sensor | Kind | Frames | ROS 2 topics (message types) |
|---|---|---|---|
| wrist_camera | camera, 640 × 368, 66°, 50 Hz | `wrist_camera_link`, `wrist_camera_optical_frame` | `/wrist_camera/image` (sensor_msgs/msg/Image), `/wrist_camera/camera_info` (sensor_msgs/msg/CameraInfo) |

## Conventions

- Each link's frame is the frame of the joint that moves it; the root link's is at its part's origin, facing the way the design does (z up).
- Joint origins are given at the joints' zero; axes are unit vectors in the joint (= child link) frame.
- Inertia: from the solids' exact mass properties and their parts' materials, about each link's center of mass, in the link frame.
- Joint limits come from the joints' limits in the design; effort 2.9 (N·m or N) and velocity 4.7 (rad/s or m/s) for every joint.
