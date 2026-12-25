# ProtoJoint examples

Designs and robot packages from the [ProtoJoint blog](https://protojoint.ai/blog/), made in [ProtoJoint](https://protojoint.ai), a CAD editor that runs in the browser. Each folder holds one project, with a README that says what it is, which post it goes with and how to open it.

| Folder | What it is | Blog post |
|---|---|---|
| [`ackermann_car/`](ackermann_car/) | A small Ackermann car: ROS 2 package and the steering step test in Gazebo | [ackermann-steering-lags-gazebo](https://protojoint.ai/blog/ackermann-steering-lags-gazebo/) |
| [`arm6/`](arm6/) | A six-servo desk arm: design, ROS 2 package, MuJoCo model | [desktop-robot-arm-cad-to-gazebo](https://protojoint.ai/blog/desktop-robot-arm-cad-to-gazebo/) |
| [`dh_arm/`](dh_arm/) | A five-joint desk arm and two scripts that work out its DH parameters | [dh-parameters-from-step-model](https://protojoint.ai/blog/dh-parameters-from-step-model/) |
| [`double_geneva_spherical/`](double_geneva_spherical/) | A double spherical Geneva drive: design and seven STL parts | [double-spherical-geneva-printed](https://protojoint.ai/blog/double-spherical-geneva-printed/) |
| [`gantry/`](gantry/) | A T-slot pick-and-place gantry: design, ROS 2 package, MuJoCo model | [gantry-t-slot-to-gazebo](https://protojoint.ai/blog/gantry-t-slot-to-gazebo/) |
| [`robot_dog/`](robot_dog/) | A 12-servo robot dog: design, ROS 2 package, MuJoCo model | [robot-dog-cad-to-simulation](https://protojoint.ai/blog/robot-dog-cad-to-simulation/) |
| [`small_arm/`](small_arm/) | A small arm from a STEP file: the STEP file, MJCF model, ROS 2 package | [step-to-mjcf-mujoco](https://protojoint.ai/blog/step-to-mjcf-mujoco/) |
| [`linear_gripper/`](linear_gripper/) | Linear gripper: ROS 2 jaw following | [Project guide](linear_gripper/README.md) |
| [`five_bar_pick_place/`](five_bar_pick_place/) | Five-bar arm: closed-loop pick and place | [Project guide](five_bar_pick_place/README.md) |
| [`stl_origins/`](stl_origins/) | Four ways an STL mesh lands off the origin in RViz: a ROS 2 package | [stl-mesh-not-at-origin-rviz](https://protojoint.ai/blog/stl-mesh-not-at-origin-rviz/) |

The ROS 2 packages were checked on Ubuntu 24.04 with ROS 2 Jazzy and Gazebo Harmonic, and the MJCF models with MuJoCo 3.17.0. `tools/check-public.mjs` checks that no file names the computer it was made on.

The linear gripper includes MakerMods geometry. See [NOTICE](linear_gripper/NOTICE.md) and [license scope](linear_gripper/LICENSE-SCOPE.md) for upstream terms and the limited MIT grant for the listed scripts. The original ROS package metadata remains Proprietary. See the [five-bar guide](five_bar_pick_place/README.md) for its simulation assumptions and limits.

## License

MIT License, Copyright (c) 2026 ProtoJoint AI. See [LICENSE](LICENSE).
