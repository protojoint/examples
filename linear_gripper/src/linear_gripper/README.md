# linear_gripper

Exported from ProtoJoint: 3 links, 2 joints. Units: meters, radians, kilograms, kg·m².

## Files

- `urdf/linear_gripper.urdf`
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
python3 -m zipfile -e linear_gripper.zip ~/ros2_ws/src/   # python3 is there already; unzip may not be
cd ~/ros2_ws
colcon build --packages-select linear_gripper
source install/setup.bash
ros2 launch linear_gripper display.launch.py
```

`urdf/linear_gripper.urdf` finds its meshes as `package://linear_gripper/meshes/...`.

Exported again, the new zip unpacked over the old one: run `colcon build --packages-select linear_gripper` before you launch, as launch reads the URDF in `install/`, which still holds the old robot until the build.

### In Gazebo

A new terminal needs the two `source` lines again:

```bash
sudo apt install ros-jazzy-ros-gz        # Gazebo Harmonic and ros_gz, once
source /opt/ros/jazzy/setup.bash
source ~/ros2_ws/install/setup.bash
ros2 launch linear_gripper gazebo.launch.py demo:=true
```

`launch/gazebo.launch.py` starts Gazebo with `worlds/default.sdf` (the ground, the sun and the systems the sensors need), spawns the URDF from `robot_description` welded to the world where its root link stands in the design (`fixed:=false` lets it free: a mobile robot), bridges Gazebo's topics and ROS 2's (`config/gz_bridge.yaml`) and opens RViz with `rviz/gazebo.rviz`, which shows the robot, its frames and its sensors; everything runs on Gazebo's clock (`use_sim_time`). `demo:=true` starts `scripts/demo_motion.py`: every joint swings within its limits, all at once, each 1/N of an 8 s period after the one before, and RViz follows Gazebo. `rviz:=false` leaves RViz out, `headless:=true` Gazebo's window (the sensors still render).

Each joint is held and moved by Gazebo's position servo (JointPositionController by velocity commands: at most 1.8 rad/s or m/s, 0.9 of the velocity limit, as hard as its effort limit, 10, lets). Publish a position to move it:

| Joint | Command (std_msgs/msg/Float64: rad, or m for a prismatic joint) | Range |
|---|---|---|
| left_slide | `/left_slide/cmd_pos` | 0 to 0.0524125 |

```bash
ros2 topic pub --once /left_slide/cmd_pos std_msgs/msg/Float64 "{data: 0.039309375}"
```

Motion links: `right_slide` follows `left_slide` (× 1). Gazebo Harmonic applies the URDF's `<mimic>` only with its bullet-featherstone physics engine, and the package's world runs DART, Gazebo's default, which leaves it out; so each follower has a position servo of its own that `scripts/mimic_joints.py` (started by `gazebo.launch.py`) drives from its leader's position in `/joint_states`: command the leader only.

### Maintainer and license

`package.xml` names the package's maintainer with a placeholder name, Maintainer, and a placeholder address, maintainer@example.com. example.com is a domain kept for examples: mail sent there reaches no one. Fill in Maintainer and Email in the export panel and export again, or write your own into `package.xml`: colcon and rosdep refuse a package whose maintainer has no address like name@example.org.

Its license is Proprietary, which lets no one else use the package, and there is no `LICENSE`. To let others use it, choose MIT, BSD-3-Clause or Apache-2.0 under License in the export panel and export again: `package.xml` and `LICENSE` then name the same one.

## Conventions

- Each link's frame is the frame of the joint that moves it; the root link's is at its part's origin, facing the way the design does (z up).
- Joint origins are given at the joints' zero; axes are unit vectors in the joint (= child link) frame.
- Inertia: from the solids' exact mass properties and their parts' materials, about each link's center of mass, in the link frame.
- Joint limits come from the joints' limits in the design; effort 10 (N·m or N) and velocity 2 (rad/s or m/s) for every joint.
