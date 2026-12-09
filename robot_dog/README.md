# 12-servo robot dog

A four-legged robot with three servos a leg, modeled in ProtoJoint and exported as a ROS 2 package that runs in RViz, Gazebo and MuJoCo.

Blog post: [12-servo robot dog: CAD to MuJoCo and Gazebo](https://protojoint.ai/blog/robot-dog-cad-to-simulation/)

## Files

- `robot_dog.protojoint.json`: the design. Open https://protojoint.ai/app/, click **Open ▾ › Open file…** and pick this file. It holds the sketches, features, parts and joints, so you can change it and export again.
- `robot_dog/`: the ROS 2 package exported from the design: the URDF, the meshes, launch files for RViz and Gazebo, an SDF model, and an MJCF model (`robot_dog.xml`, `scene.xml`) for MuJoCo.

## Run it

On Ubuntu 24.04 with ROS 2 Jazzy (`ros-jazzy-desktop`), copy the package into a workspace, build it and open it in RViz:

```
sudo apt install ros-dev-tools ros-jazzy-joint-state-publisher-gui   # colcon and the sliders, once
source /opt/ros/jazzy/setup.bash
mkdir -p ~/ros2_ws/src
cp -r robot_dog/robot_dog ~/ros2_ws/src/
cd ~/ros2_ws
colcon build --packages-select robot_dog
source install/setup.bash
ros2 launch robot_dog display.launch.py
```

In Gazebo Harmonic, in a new terminal, after closing the RViz window:

```
sudo apt install ros-jazzy-ros-gz     # once
source /opt/ros/jazzy/setup.bash
source ~/ros2_ws/install/setup.bash
ros2 launch robot_dog gazebo.launch.py
```

In MuJoCo (checked with 3.17.0), from this folder:

```
python3 -m venv ~/mujoco-venv
~/mujoco-venv/bin/pip install mujoco==3.17.0
~/mujoco-venv/bin/python -m mujoco.viewer --mjcf=robot_dog/scene.xml
```

On Windows, `pip install mujoco==3.17.0` and `python -m mujoco.viewer --mjcf=robot_dog/scene.xml` are enough.

## License

MIT License, Copyright (c) 2026 ProtoJoint AI. See [LICENSE](../LICENSE) at the root of this repository.
