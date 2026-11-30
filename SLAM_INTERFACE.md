# SLAM ↔ Nav2 interface contract

This package navigates on a **pre-built map** with AMCL by default (`slam:=False`).
SLAM is owned separately. Drop your work into `launch/slam.launch.py` and
`config/slam_params.yaml` without changing the Nav2 bringup wiring.

## Inputs (provided by sim / robot)

| Topic / TF | Notes |
|------------|--------|
| `/scan` | `sensor_msgs/LaserScan`, frame `laser_frame` |
| `odom` → `base_link` | Published by Gazebo DiffDrive (bridged) |
| `/clock` | Bridged; all nodes use `use_sim_time: true` |

## Outputs (SLAM must provide in mapping mode)

| Topic / TF | Notes |
|------------|--------|
| `/map` | `nav_msgs/OccupancyGrid`, **Transient Local** durability |
| `map` → `odom` | TF from the SLAM node |

## Critical rule: only ONE `map` → `odom` publisher

| Mode | Who publishes `map` → `odom` |
|------|------------------------------|
| Navigation (`slam:=False`) | **AMCL** (+ `map_server` loads the saved map) |
| Mapping (`slam:=True`) | **SLAM node only** (AMCL / static map_server off) |

Never run AMCL and SLAM together.

## How `nav.launch.py` switches modes

```bash
# Navigate on a saved map (default)
ros2 launch articubot_one nav.launch.py slam:=False map:=/path/to/maps/my_world.yaml

# Mapping mode — starts launch/slam.launch.py stub; AMCL disabled
ros2 launch articubot_one nav.launch.py slam:=True
```

Sim stays separate:

```bash
ros2 launch articubot_one launch_sim.launch.py
```

## Saving a finished map

With `/map` being published:

```bash
ros2 run nav2_map_server map_saver_cli -f maps/my_world
```

Produces:

- `maps/my_world.pgm`
- `maps/my_world.yaml` (`image:` must match the `.pgm` basename)

Then restart navigation:

```bash
ros2 launch articubot_one nav.launch.py slam:=False map:=$PWD/maps/my_world.yaml
```

## Open items for the SLAM owner

- [ ] Loop closure enable/tuning
- [ ] Map resolution vs world size
- [ ] Pose-graph / map serialization (save/load sessions)
- [ ] Confirm `scan_topic`, `base_frame`, `odom_frame`, `map_frame`
- [ ] QoS on `/map` (Transient Local)
- [ ] Whether to use `async_slam_toolbox_node` vs sync / another stack
