# Maps

Nav2 needs an occupancy grid (`.pgm` + `.yaml`), **not** a Gazebo `.sdf` world.

- `obstacles.sdf` is the **simulation world** (geometry for Gazebo).
- `placeholder.yaml` / `placeholder.pgm` is a **temporary Nav2 map** so AMCL can start.

## Replace the placeholder

### Option A — save a map after a quick mapping run (preferred)

Once SLAM publishes `/map` (or you briefly use slam_toolbox):

```bash
ros2 run nav2_map_server map_saver_cli -f maps/my_world
```

That writes `maps/my_world.pgm` and `maps/my_world.yaml`. Then:

```bash
ros2 launch articubot_one nav.launch.py map:=/full/path/to/maps/my_world.yaml
```

### Option B — keep using the placeholder

Fine for wiring checks (lifecycle, TF, RViz Goal). Do **not** expect good localization in `obstacles.sdf` until the map matches the world.

## Naming

Use the same basename for both files, e.g. `my_world.yaml` + `my_world.pgm`, and set `image: my_world.pgm` inside the YAML.
