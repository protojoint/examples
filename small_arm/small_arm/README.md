# small_arm

Exported from ProtoJoint: 3 links, 2 joints. Units: meters, radians, kilograms, kg·m².

## Files

- `small_arm.urdf`
- `urdf/small_arm.urdf`
- `package.xml`
- `CMakeLists.txt`
- `launch/display.launch.py`
- `rviz/display.rviz`
- `launch/gazebo.launch.py`
- `config/gz_bridge.yaml`
- `worlds/default.sdf`
- `rviz/gazebo.rviz`
- `scripts/demo_motion.py`
- `small_arm.xml`
- `scene.xml`
- `meshes/`: one binary STL per link (per color of its bodies), in the link's own frame, in meters

## ROS 2

On Ubuntu 24.04 with ROS 2 Jazzy, from the folder where the zip is:

```bash
sudo apt install ros-dev-tools             # colcon, once
source /opt/ros/jazzy/setup.bash
mkdir -p ~/ros2_ws/src
python3 -m zipfile -e small_arm.zip ~/ros2_ws/src/   # python3 is there already; unzip may not be
cd ~/ros2_ws
colcon build --packages-select small_arm
source install/setup.bash
ros2 launch small_arm display.launch.py
```

`urdf/small_arm.urdf` finds its meshes as `package://small_arm/meshes/...`.

Exported again, the new zip unpacked over the old one: run `colcon build --packages-select small_arm` before you launch, as launch reads the URDF in `install/`, which still holds the old robot until the build.

### In Gazebo

A new terminal needs the two `source` lines again:

```bash
sudo apt install ros-jazzy-ros-gz        # Gazebo Harmonic and ros_gz, once
source /opt/ros/jazzy/setup.bash
source ~/ros2_ws/install/setup.bash
ros2 launch small_arm gazebo.launch.py demo:=true
```

`launch/gazebo.launch.py` starts Gazebo with `worlds/default.sdf` (the ground, the sun and the systems the sensors need), spawns the URDF from `robot_description` welded to the world where its root link stands in the design (`fixed:=false` lets it free: a mobile robot), bridges Gazebo's topics and ROS 2's (`config/gz_bridge.yaml`) and opens RViz with `rviz/gazebo.rviz`, which shows the robot, its frames and its sensors; everything runs on Gazebo's clock (`use_sim_time`). `demo:=true` starts `scripts/demo_motion.py`: every joint swings within its limits, all at once, each 1/N of an 8 s period after the one before, and RViz follows Gazebo. `rviz:=false` leaves RViz out, `headless:=true` Gazebo's window (the sensors still render).

Each joint is held and moved by Gazebo's position servo (JointPositionController by velocity commands: at most 1.8 rad/s or m/s, 0.9 of the velocity limit, as hard as its effort limit, 10, lets). Publish a position to move it:

| Joint | Command (std_msgs/msg/Float64: rad, or m for a prismatic joint) | Range |
|---|---|---|
| shoulder_pan | `/shoulder_pan/cmd_pos` | -2.61799387799 to 2.61799387799 |
| shoulder_lift | `/shoulder_lift/cmd_pos` | -0.523598775598 to 2.09439510239 |

```bash
ros2 topic pub --once /shoulder_pan/cmd_pos std_msgs/msg/Float64 "{data: 1.308996939}"
```

## URDF

`small_arm.urdf` finds its meshes beside it (`meshes/...`), for tools outside ROS (PyBullet, Isaac Sim, MuJoCo's URDF import, urdf viewers).

## MuJoCo

```bash
python -m mujoco.viewer --mjcf=small_arm/scene.xml
```

`small_arm.xml` is the robot (fixed to the world where it stands in the design), `scene.xml` adds a floor and lights. Every hinge and slide has a position actuator limited to the effort (10): kp gives the full effort at 0.1 rad or 5 mm from the target, but at most what keeps the servo under 150 rad/s on the links it moves (stable at MuJoCo's default 2 ms step), and the joint's damping makes it critically damped. Tune them, and add armature and friction, to match your motors.

## Conventions

- Each link's frame is the frame of the joint that moves it; the root link's is at its part's origin, facing the way the design does (z up).
- Joint origins are given at the joints' zero; axes are unit vectors in the joint (= child link) frame.
- Inertia: from the solids' exact mass properties and their parts' materials, about each link's center of mass, in the link frame.
- Joint limits come from the joints' limits in the design; effort 10 (N·m or N) and velocity 2 (rad/s or m/s) for every joint.
