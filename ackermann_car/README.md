# An Ackermann car in Gazebo, and the steering step test

A small Ackermann car, about the size of a 1/10 RC car, exported by ProtoJoint as a ROS 2 package that Gazebo's `AckermannSteering` system drives, and the scripts that measure how fast it steers: a step in `angular.z` on `/cmd_vel`, logged against Gazebo's true pose.

Blog post: [Why your Ackermann car steers slowly in Gazebo Harmonic, and the two parameters to set](https://protojoint.ai/blog/ackermann-steering-lags-gazebo/)

## Files

- `rc_car/`: the package. Its `AckermannSteering` has `steer_p_gain` 80 and `steering_limit` 0.477345, in `urdf/rc_car.urdf`, the file the Gazebo launch spawns.
- `scripts/ack.sh`: builds one copy of the package per variant, starts Gazebo headless for each, and drives the car through a script of commands.
- `scripts/ack_prep.py`: makes a variant (see below), and adds Gazebo's `OdometryPublisher` so the car's true pose is on `/ground_truth`. That plugin is for the measurement only.
- `scripts/ack_log.py`: sends a `Twist` on `/cmd_vel` every 20 ms on Gazebo's clock and logs the command, the steering joints' angles, and the true and odometry speed and yaw rate to a CSV.
- `scripts/ack_plot.py`: the numbers (time to 63%, 90% and 95% of a 0.3 rad step, full lock) and the charts, from the CSVs. It needs matplotlib.

Variants: `export` is the package as it is; `p<gain>` sets `steer_p_gain` to that, so `p1` is Gazebo's default; `p<gain>v<rad/s>` also sets the steering joints' velocity limit; `m<value>` adds `min_velocity` (Gazebo issue 2734).

## Run it

On Ubuntu 24.04 with ROS 2 Jazzy and Gazebo Harmonic 8.3.0 or later (`gz sim --versions`), from this folder:

```
sudo apt install ros-dev-tools ros-jazzy-ros-gz python3-matplotlib   # once
bash scripts/ack.sh "$PWD/rc_car" "$PWD/out" "export p1"
python3 scripts/ack_plot.py out "export p1"
```

Each run takes about half a minute. `out/summary.txt` has the numbers, and `out/steer.png` and `out/path.png` the charts.

`p1` sets the steering's P gain back to 1, Gazebo's default, and shows the lag the post is about: a 0.3 rad step takes about a second to get 63% of the way. As exported, with 80, it takes about a tenth of a second. To do the same by hand, change `<steer_p_gain>80</steer_p_gain>` to 1 in `rc_car/urdf/rc_car.urdf`, then build and launch the package as its own README says.

On Gazebo Fortress, Garden, or Harmonic before 8.3.0, the plugin steers at a gain of 1 for `/cmd_vel` whatever `steer_p_gain` says, so both variants lag.

## License

MIT License, Copyright (c) 2026 ProtoJoint AI. See [LICENSE](../LICENSE) at the root of this repository.
