# robot_dog

Exported from ProtoJoint: 13 links, 12 joints. Units: meters, radians, kilograms, kg·m².

## Files

- `robot_dog.urdf`
- `urdf/robot_dog.urdf`
- `package.xml`
- `CMakeLists.txt`
- `launch/display.launch.py`
- `rviz/display.rviz`
- `launch/gazebo.launch.py`
- `config/gz_bridge.yaml`
- `worlds/default.sdf`
- `rviz/gazebo.rviz`
- `scripts/demo_motion.py`
- `robot_dog.xml`
- `scene.xml`
- `model.sdf`
- `model.config`
- `world.sdf`
- `meshes/`: one binary STL per link (per color of its bodies), in the link's own frame, in meters

## ROS 2

On Ubuntu 24.04 with ROS 2 Jazzy, from the folder where the zip is:

```bash
sudo apt install ros-dev-tools             # colcon, once
source /opt/ros/jazzy/setup.bash
mkdir -p ~/ros2_ws/src
python3 -m zipfile -e robot_dog.zip ~/ros2_ws/src/   # python3 is there already; unzip may not be
cd ~/ros2_ws
colcon build --packages-select robot_dog
source install/setup.bash
ros2 launch robot_dog display.launch.py
```

`urdf/robot_dog.urdf` finds its meshes as `package://robot_dog/meshes/...`.

Exported again, the new zip unpacked over the old one: run `colcon build --packages-select robot_dog` before you launch, as launch reads the URDF in `install/`, which still holds the old robot until the build.

### In Gazebo

A new terminal needs the two `source` lines again:

```bash
sudo apt install ros-jazzy-ros-gz        # Gazebo Harmonic and ros_gz, once
source /opt/ros/jazzy/setup.bash
source ~/ros2_ws/install/setup.bash
ros2 launch robot_dog gazebo.launch.py demo:=true
```

`launch/gazebo.launch.py` starts Gazebo with `worlds/default.sdf` (the ground, the sun and the systems the sensors need), spawns the URDF from `robot_description` free on the ground (a floating base; `fixed:=true` welds the root link to the world where it stands in the design), bridges Gazebo's topics and ROS 2's (`config/gz_bridge.yaml`) and opens RViz with `rviz/gazebo.rviz`, which shows the robot, its frames and its sensors; everything runs on Gazebo's clock (`use_sim_time`). `demo:=true` starts `scripts/demo_motion.py`: every joint swings within its limits, all at once, each 1/N of an 8 s period after the one before, and RViz follows Gazebo. `rviz:=false` leaves RViz out, `headless:=true` Gazebo's window (the sensors still render).

Each joint is held and moved by Gazebo's position servo (JointPositionController by velocity commands: at most 4.23 rad/s or m/s, 0.9 of the velocity limit, as hard as its effort limit, 2.9, lets). Publish a position to move it:

| Joint | Command (std_msgs/msg/Float64: rad, or m for a prismatic joint) | Range |
|---|---|---|
| fl_hip_roll | `/fl_hip_roll/cmd_pos` | -0.610865238198 to 0.349065850399 |
| fr_hip_roll | `/fr_hip_roll/cmd_pos` | -0.349065850399 to 0.610865238198 |
| rl_hip_roll | `/rl_hip_roll/cmd_pos` | -0.349065850399 to 0.610865238198 |
| rr_hip_roll | `/rr_hip_roll/cmd_pos` | -0.610865238198 to 0.349065850399 |
| fl_hip_pitch | `/fl_hip_pitch/cmd_pos` | -1.74532925199 to 0.436332312999 |
| fr_hip_pitch | `/fr_hip_pitch/cmd_pos` | -0.436332312999 to 1.74532925199 |
| rl_hip_pitch | `/rl_hip_pitch/cmd_pos` | -0.436332312999 to 1.74532925199 |
| rr_hip_pitch | `/rr_hip_pitch/cmd_pos` | -1.74532925199 to 0.436332312999 |
| fl_knee | `/fl_knee/cmd_pos` | -1.4835298642 to 1.2217304764 |
| fr_knee | `/fr_knee/cmd_pos` | -1.2217304764 to 1.4835298642 |
| rl_knee | `/rl_knee/cmd_pos` | -1.2217304764 to 1.4835298642 |
| rr_knee | `/rr_knee/cmd_pos` | -1.4835298642 to 1.2217304764 |

```bash
ros2 topic pub --once /fl_hip_roll/cmd_pos std_msgs/msg/Float64 "{data: 0.10908307825}"
```

## URDF

`robot_dog.urdf` finds its meshes beside it (`meshes/...`), for tools outside ROS (PyBullet, Isaac Sim, MuJoCo's URDF import, urdf viewers).

## MuJoCo

```bash
python -m mujoco.viewer --mjcf=robot_dog/scene.xml
```

`robot_dog.xml` is the robot (its root body on a free joint: a floating base), `scene.xml` adds a floor and lights. Every hinge and slide has a position actuator limited to the effort (2.9): kp gives the full effort at 0.1 rad or 5 mm from the target, but at most what keeps the servo under 150 rad/s on the links it moves (stable at MuJoCo's default 2 ms step), and the joint's damping makes it critically damped. Tune them, and add armature and friction, to match your motors.

## Gazebo

```bash
gz sim robot_dog/world.sdf
```

`world.sdf` is the robot on a ground plane in the sun; `model.sdf` is the robot alone, to include in a world of your own (the folder is a Gazebo model, `model.config`). The robot is free (a floating base); its meshes are found beside the SDF files. A world of your own needs the systems `world.sdf` loads for the sensors (Sensors with ogre2 for cameras and lidars, Imu for IMUs; a world that names any system gets none of Gazebo's defaults, so Physics, UserCommands and SceneBroadcaster are named too).

## Sensors

Each sensor is a frame on the link its part rides in, `<name>_link`: x forward, y left, z up (REP 103). A camera also has `<name>_optical_frame`, z forward, x right, y down, the frame its images and camera_info are in. In Gazebo the sensors publish on the topics below, which `config/gz_bridge.yaml` brings into ROS 2.

| Sensor | Kind | Frames | ROS 2 topics (message types) |
|---|---|---|---|
| imu | IMU, 400 Hz | `imu_link` | `/imu/data` (sensor_msgs/msg/Imu) |
| camera | RGB-D camera, 640 × 374, 87°, depth 0.3–3 m, 30 Hz | `camera_link`, `camera_optical_frame` | `/camera/image` (sensor_msgs/msg/Image), `/camera/depth_image` (sensor_msgs/msg/Image), `/camera/points` (sensor_msgs/msg/PointCloud2), `/camera/camera_info` (sensor_msgs/msg/CameraInfo) |

- An RGB-D camera's topics are all in its `<name>_link`: Gazebo names one frame for everything an RGB-D camera publishes and computes its point cloud x forward, so that frame keeps the cloud where it is. Its images are therefore in `<name>_link` too; a tool that needs them in the optical frame (depth_image_proc and the like) can be given `<name>_optical_frame`, which the URDF has.

- MuJoCo: each sensor is a site of its name at its frame; a camera a `<camera>` looking along the frame's x with its image's top along z (MuJoCo renders depth from any camera); an IMU an accelerometer, a gyro and a framequat (`<name>_accel`, `<name>_gyro`, `<name>_quat`). MuJoCo has no lidar: a lidar is a fan of rangefinders along its scan, at most 36 azimuths × 4 elevations (each ray costs time every step), named `<name>_<i>`, each the distance along its ray or -1.

## Conventions

- Each link's frame is the frame of the joint that moves it; the root link's is at its part's origin, facing the way the design does (z up).
- Joint origins are given at the joints' zero; axes are unit vectors in the joint (= child link) frame.
- Inertia: from the solids' exact mass properties and their parts' materials, about each link's center of mass, in the link frame.
- Joint limits come from the joints' limits in the design; effort 2.9 (N·m or N) and velocity 4.7 (rad/s or m/s) for every joint.
