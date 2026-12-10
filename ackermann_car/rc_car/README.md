# rc_car

Exported from ProtoJoint: 7 links, 6 joints. Units: meters, radians, kilograms, kg·m².

## Files

- `rc_car.urdf`
- `urdf/rc_car.urdf`
- `package.xml`
- `CMakeLists.txt`
- `launch/display.launch.py`
- `rviz/display.rviz`
- `launch/gazebo.launch.py`
- `config/gz_bridge.yaml`
- `worlds/default.sdf`
- `rviz/gazebo.rviz`
- `scripts/demo_motion.py`
- `rc_car.xml`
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
python3 -m zipfile -e rc_car.zip ~/ros2_ws/src/   # python3 is there already; unzip may not be
cd ~/ros2_ws
colcon build --packages-select rc_car
source install/setup.bash
ros2 launch rc_car display.launch.py
```

`urdf/rc_car.urdf` finds its meshes as `package://rc_car/meshes/...`.

Exported again, the new zip unpacked over the old one: run `colcon build --packages-select rc_car` before you launch, as launch reads the URDF in `install/`, which still holds the old robot until the build.

### In Gazebo

A new terminal needs the two `source` lines again:

```bash
sudo apt install ros-jazzy-ros-gz        # Gazebo Harmonic and ros_gz, once
source /opt/ros/jazzy/setup.bash
source ~/ros2_ws/install/setup.bash
ros2 launch rc_car gazebo.launch.py demo:=true
```

`launch/gazebo.launch.py` starts Gazebo with `worlds/default.sdf` (the ground, the sun and the systems the sensors need), spawns the URDF from `robot_description` free on the ground (a floating base; `fixed:=true` welds the root link to the world where it stands in the design), bridges Gazebo's topics and ROS 2's (`config/gz_bridge.yaml`) and opens RViz with `rviz/gazebo.rviz`, which shows the robot, its frames and its sensors; everything runs on Gazebo's clock (`use_sim_time`). `demo:=true` starts `scripts/demo_motion.py`: the robot drives a figure of eight, and RViz follows Gazebo. `rviz:=false` leaves RViz out, `headless:=true` Gazebo's window (the sensors still render).

An Ackermann steering (AckermannSteering) drives `wheel_rl`, `wheel_rr` (0.22 m apart, of radius 0.05 m) and steers `steer_left` (left) and `steer_right` (right), 0.18 m apart and 0.26 m ahead of the driven axle, at most 0.5 rad either way; `wheel_fl`, `wheel_fr` turn free. Its tightest turn is 0.566 m in radius at the driven axle's middle, the inner wheel then at its joint's limit (steering_limit 0.477345 rad), and the steering joints turn as fast as their velocity limit lets them (steer_p_gain 80): Gazebo Harmonic 8.3.0 and later use that gain for `/cmd_vel` (checked on 8.15 with ROS 2 Jazzy), while Fortress, Garden and Harmonic before 8.3.0 do not use it there and steer at a gain of 1, a lag of about a second. `/cmd_vel` (geometry_msgs/msg/Twist: a speed and a turn rate) drives it, `/odom` (nav_msgs/msg/Odometry) and TF `odom` → `base_footprint` say where it went. `base_footprint` is the URDF's root, on the ground under the driven wheels' axle, x forward. The axes of `wheel_rr` are reversed in the URDF and SDF, so that the driven wheels turn forward for a forward speed and the steering joints steer left for a positive angle.

```bash
ros2 topic pub /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.2}, angular: {z: 0.3}}"
```

### Maintainer and license

In this example, `package.xml` names ProtoJoint AI as the maintainer and the MIT License. For a package of your own, put your own name and email there, and the license others may use it under.

## URDF

`rc_car.urdf` finds its meshes beside it (`meshes/...`), for tools outside ROS (PyBullet, Isaac Sim, MuJoCo's URDF import, urdf viewers).

## MuJoCo

```bash
python -m mujoco.viewer --mjcf=rc_car/scene.xml
```

`rc_car.xml` is the robot (its root body on a free joint: a floating base), `scene.xml` adds a floor and lights. Every hinge and slide has a position actuator limited to the effort (10): kp gives the full effort at 0.1 rad or 5 mm from the target, but at most what keeps the servo under 150 rad/s on the links it moves (stable at MuJoCo's default 2 ms step), and the joint's damping makes it critically damped. Tune them, and add armature and friction, to match your motors.

## Gazebo

```bash
gz sim rc_car/world.sdf
```

`world.sdf` is the robot on a ground plane in the sun; `model.sdf` is the robot alone, to include in a world of your own (the folder is a Gazebo model, `model.config`). The robot is free (a floating base); its meshes are found beside the SDF files.

## Conventions

- Each link's frame is the frame of the joint that moves it; the root link's is at its part's origin, facing the way the design does (z up).
- Joint origins are given at the joints' zero; axes are unit vectors in the joint (= child link) frame.
- Inertia: from the solids' exact mass properties and their parts' materials, about each link's center of mass, in the link frame.
- Joint limits come from the joints' limits in the design; effort 10 (N·m or N) and velocity 2 (rad/s or m/s) for every joint.
