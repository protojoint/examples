# STL meshes off the origin in RViz

A ROS 2 package that shows the four usual reasons an STL mesh appears in the wrong place in RViz, side by side: no joint states, a mesh exported in world coordinates, a mesh centered on itself, and millimeters read as meters.

Blog post: [STL off the origin in RViz: four causes](https://protojoint.ai/blog/stl-mesh-not-at-origin-rviz/)

## Files

- `stl_origins/`: the package, with the four kinds of mesh, two URDFs (`three`: A, B and C side by side; `units`: C and D), a launch file and the RViz configurations.

## Run it

On Ubuntu 24.04 with ROS 2 Jazzy:

```
sudo apt install ros-dev-tools ros-jazzy-joint-state-publisher-gui   # once
source /opt/ros/jazzy/setup.bash
mkdir -p ~/ros2_ws/src
cp -r stl_origins/stl_origins ~/ros2_ws/src/
cd ~/ros2_ws
colcon build --packages-select stl_origins
source install/setup.bash
ros2 launch stl_origins view.launch.py                                   # A, B and C; one slider moves all three
ros2 launch stl_origins view.launch.py model:=units view:=units_far      # C and D, from far away
```

## License

MIT License, Copyright (c) 2026 ProtoJoint AI. See [LICENSE](../LICENSE) at the root of this repository.
