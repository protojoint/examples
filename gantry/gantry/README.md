# gantry

Exported from ProtoJoint: 4 links, 3 joints. Units: meters, radians, kilograms, kg·m².

## Files

- `gantry.urdf`
- `urdf/gantry.urdf`
- `package.xml`
- `CMakeLists.txt`
- `launch/display.launch.py`
- `rviz/display.rviz`
- `launch/gazebo.launch.py`
- `config/gz_bridge.yaml`
- `worlds/default.sdf`
- `rviz/gazebo.rviz`
- `scripts/demo_motion.py`
- `gantry.xml`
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
python3 -m zipfile -e gantry.zip ~/ros2_ws/src/   # python3 is there already; unzip may not be
cd ~/ros2_ws
colcon build --packages-select gantry
source install/setup.bash
ros2 launch gantry display.launch.py
```

`urdf/gantry.urdf` finds its meshes as `package://gantry/meshes/...`.

Exported again, the new zip unpacked over the old one: run `colcon build --packages-select gantry` before you launch, as launch reads the URDF in `install/`, which still holds the old robot until the build.

### In Gazebo

A new terminal needs the two `source` lines again:

```bash
sudo apt install ros-jazzy-ros-gz        # Gazebo Harmonic and ros_gz, once
source /opt/ros/jazzy/setup.bash
source ~/ros2_ws/install/setup.bash
ros2 launch gantry gazebo.launch.py demo:=true
```

`launch/gazebo.launch.py` starts Gazebo with `worlds/default.sdf` (the ground, the sun and the systems the sensors need), spawns the URDF from `robot_description` welded to the world where its root link stands in the design (`fixed:=false` lets it free: a mobile robot), bridges Gazebo's topics and ROS 2's (`config/gz_bridge.yaml`) and opens RViz with `rviz/gazebo.rviz`, which shows the robot, its frames and its sensors; everything runs on Gazebo's clock (`use_sim_time`). `demo:=true` starts `scripts/demo_motion.py`: every joint swings within its limits, one after another, and RViz follows Gazebo. `rviz:=false` leaves RViz out, `headless:=true` Gazebo's window (the sensors still render).

Each joint is held and moved by Gazebo's position servo (JointPositionController by velocity commands: at most 0.5 rad/s or m/s, as hard as its effort limit, 63, lets). Publish a position to move it:

| Joint | Command (std_msgs/msg/Float64: rad, or m for a prismatic joint) | Range |
|---|---|---|
| axis_y | `/axis_y/cmd_pos` | -0.11 to 0.12 |
| axis_x | `/axis_x/cmd_pos` | -0.18 to 0.18 |
| axis_z | `/axis_z/cmd_pos` | -0.09 to 0.04 |

```bash
ros2 topic pub --once /axis_y/cmd_pos std_msgs/msg/Float64 "{data: 0.0625}"
```

## URDF

`gantry.urdf` finds its meshes beside it (`meshes/...`), for tools outside ROS (PyBullet, Isaac Sim, MuJoCo's URDF import, urdf viewers).

## MuJoCo

```bash
python -m mujoco.viewer --mjcf=gantry/scene.xml
```

`gantry.xml` is the robot (fixed to the world where it stands in the design), `scene.xml` adds a floor and lights. Every hinge and slide has a position actuator limited to the effort (63): kp gives the full effort at 0.1 rad or 5 mm from the target, but at most what keeps the servo under 150 rad/s on the links it moves (stable at MuJoCo's default 2 ms step), and the joint's damping makes it critically damped. Tune them, and add armature and friction, to match your motors.

## Gazebo

```bash
gz sim gantry/world.sdf
```

`world.sdf` is the robot on a ground plane in the sun; `model.sdf` is the robot alone, to include in a world of your own (the folder is a Gazebo model, `model.config`). The robot is fixed to the world (joint `fixed_to_world`); its meshes are found beside the SDF files. A world of your own needs the systems `world.sdf` loads for the sensors (Sensors with ogre2 for cameras and lidars, Imu for IMUs; a world that names any system gets none of Gazebo's defaults, so Physics, UserCommands and SceneBroadcaster are named too).

## Sensors

Each sensor is a frame on the link its part rides in, `<name>_link`: x forward, y left, z up (REP 103). A camera also has `<name>_optical_frame`, z forward, x right, y down, the frame its images and camera_info are in. In Gazebo the sensors publish on the topics below, which `config/gz_bridge.yaml` brings into ROS 2.

| Sensor | Kind | Frames | ROS 2 topics (message types) |
|---|---|---|---|
| top_camera | camera, 640 × 368, 66°, 50 Hz | `top_camera_link`, `top_camera_optical_frame` | `/top_camera/image` (sensor_msgs/msg/Image), `/top_camera/camera_info` (sensor_msgs/msg/CameraInfo) |

- MuJoCo: each sensor is a site of its name at its frame; a camera a `<camera>` looking along the frame's x with its image's top along z (MuJoCo renders depth from any camera); an IMU an accelerometer, a gyro and a framequat (`<name>_accel`, `<name>_gyro`, `<name>_quat`). MuJoCo has no lidar: a lidar is a fan of rangefinders along its scan, at most 36 azimuths × 4 elevations (each ray costs time every step), named `<name>_<i>`, each the distance along its ray or -1.
- MuJoCo reads no acceleration on a body welded to the world, and a fixed base does not move: for a mobile robot, export with a floating base.

## Conventions

- Each link's frame is the frame of the joint that moves it; the root link's is at its part's origin, facing the way the design does (z up).
- Joint origins are given at the joints' zero; axes are unit vectors in the joint (= child link) frame.
- Inertia: from the solids' exact mass properties and their parts' materials, about each link's center of mass, in the link frame.
- Joint limits come from the joints' limits in the design; effort 63 (N·m or N) and velocity 0.5 (rad/s or m/s) for every joint.
