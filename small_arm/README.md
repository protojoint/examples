# Small arm from a STEP file

A STEP file with three parts and no joints, turned into an MJCF model that runs in MuJoCo, with a ROS 2 package beside it.

Blog post: [STEP to MJCF: a small arm run in MuJoCo](https://protojoint.ai/blog/step-to-mjcf-mujoco/)

## Files

- `small_arm.step`: the STEP file the post starts from. Open https://protojoint.ai/app/ and import it with **Assemble › More › Import**.
- `small_arm/`: what was exported after the joints were added: the MJCF model (`small_arm.xml`, `scene.xml`), and a ROS 2 package with the URDF and launch files for RViz and Gazebo.

## Run it

On Ubuntu 24.04 with ROS 2 Jazzy (`ros-jazzy-desktop`), copy the package into a workspace, build it and open it in RViz:

```
sudo apt install ros-dev-tools ros-jazzy-joint-state-publisher-gui   # colcon and the sliders, once
source /opt/ros/jazzy/setup.bash
mkdir -p ~/ros2_ws/src
cp -r small_arm/small_arm ~/ros2_ws/src/
cd ~/ros2_ws
colcon build --packages-select small_arm
source install/setup.bash
ros2 launch small_arm display.launch.py
```

In Gazebo Harmonic, in a new terminal, after closing the RViz window:

```
sudo apt install ros-jazzy-ros-gz     # once
source /opt/ros/jazzy/setup.bash
source ~/ros2_ws/install/setup.bash
ros2 launch small_arm gazebo.launch.py
```

In MuJoCo (checked with 3.17.0), from this folder:

```
python3 -m venv ~/mujoco-venv
~/mujoco-venv/bin/pip install mujoco==3.17.0
~/mujoco-venv/bin/python -m mujoco.viewer --mjcf=small_arm/scene.xml
```

On Windows, `pip install mujoco==3.17.0` and `python -m mujoco.viewer --mjcf=small_arm/scene.xml` are enough.

## License

MIT License, Copyright (c) 2026 ProtoJoint AI. See [LICENSE](../LICENSE) at the root of this repository.
