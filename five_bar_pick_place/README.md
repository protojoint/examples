# Five-bar pick and place

Open `design/FiveBarLoader-stations.protojoint.json` in ProtoJoint to inspect the station. The separate `FiveBarLoader.protojoint.json` contains the arm. The robot export is in `robot/`.

## Run the comparison

Use Python with MuJoCo 3.17.0 and NumPy 2.4.1 available. From this folder, run

```sh
python run.py
```

The script creates `runs/`. It refuses to overwrite an existing run. For another run, extract a fresh copy in a different folder. No display or rendering is required.

The empty closed loop runs first. If it passes, the script runs the 10 g closed-loop case and the same motor targets with the tip constraint off. Read the JSON files in `runs/` and compare them with `recorded/`. Check `first_anomaly`, `max_gap_m`, `attached`, `released` and `final_part_m`. A stopped run is not a completed placement.

The script adds the right motor, station boxes and a switchable ideal weld in memory. Only the two motor targets are commanded. MuJoCo integrates the joints. Robot mesh collisions are disabled, so this example does not test real gripping force, robot collisions or hardware payload capacity.

The closed-loop pin limit is 0.5 mm. The waypoint and placement limits are 3 mm. The script also checks joint angle and velocity limits and stops on numerical warnings. The pin-off run records the gap but does not enforce the pin limit.
