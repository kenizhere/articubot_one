# articubot_one

Diff-drive robot in **Gazebo Sim** (`ros_gz`) with **Nav2** for localization + navigation on a saved map. SLAM is stubbed for a teammate to fill in.

ROS 2 distro target: **Lyrical**. Simulator entrypoint: `launch/launch_sim.launch.py` (keep that name unless you rename the file and the `ros2 launch` command only).

---

## Workflow (big picture)

```
Terminal 1                          Terminal 2                         Terminal 3
─────────                          ─────────                         ─────────
launch_sim.launch.py               nav.launch.py                     go_to_goal.py
  robot_state_publisher              Nav2 bringup                      (optional)
  Gazebo + obstacles.sdf             AMCL + map_server  OR             RViz Goal tool
  spawn my_bot                       SLAM stub (if slam:=True)
  bridges: clock, cmd_vel,           RViz2 (nav.rviz)
           odom, tf, scan,
           joint_states
```

1. **Sim** publishes robot state, `/scan`, `/odom`, `odom→base_link`, `/clock`.
2. **Nav** either:
   - **`slam:=False` (default):** loads a `.yaml`/`.pgm` map, runs **AMCL** (`map→odom`), plans, drives via `/cmd_vel` (TwistStamped).
   - **`slam:=True`:** starts our **SLAM stub** and **turns AMCL off** so only SLAM may publish `map→odom` (once implemented).
3. Goals come from **RViz** or **`go_to_goal.py`**.

**Important:** a Gazebo `.sdf` world is **not** a Nav2 map. Nav2 needs `maps/*.yaml` + `maps/*.pgm`.

---

## What was added / changed

### New files

| Path | Purpose |
|------|---------|
| `description/lidar.xacro` | 2D `gpu_lidar` on `laser_frame` → Gazebo topic `/scan` |
| `config/gz_bridge.yaml` | Documented bridge map (clock, TwistStamped cmd_vel, odom, tf, scan, joint_states) |
| `config/nav2_params.yaml` | Stock Nav2 params, tuned for this robot (frames, radius, MPPI limits) |
| `config/slam_params.yaml` | SLAM placeholder params (frames + scan topic + TODOs) |
| `launch/nav.launch.py` | Nav2 + RViz; `slam` / `map` / `params_file` args |
| `launch/slam.launch.py` | **Stub only** — logs a TODO; safe no-op |
| `rviz/nav.rviz` | Fixed frame `map`; Map (Transient Local), costmaps, scan, robot, TF, plan |
| `maps/placeholder.yaml` + `.pgm` | Temporary map so AMCL can start before a real map exists |
| `maps/README.md` | How to replace the placeholder |
| `scripts/go_to_goal.py` | `BasicNavigator`: single goal or `--waypoints` |
| `scripts/save_map_for_nav.sh` | Save `/map` then print/relaunch nav in localization mode |
| `SLAM_INTERFACE.md` | Contract for the SLAM owner |

### Modified files

| Path | Change |
|------|--------|
| `description/robot.urdf.xacro` | Includes `lidar.xacro` |
| `worlds/obstacles.sdf` | Adds `gz-sim-sensors-system` (required for lidar) |
| `launch/launch_sim.launch.py` | Bridges (incl. dedicated `gz_scan_bridge`), delayed 5s after spawn; TwistStamped `cmd_vel` |
| `package.xml` | Nav2 / RViz / tf / simple_commander / slam_toolbox deps |
| `CMakeLists.txt` | Installs `config/`, `launch/`, `worlds/`, `maps/`, `rviz/`, and `go_to_goal.py` |

### Robot / Nav2 assumptions already set

- Frames: `map` → `odom` → `base_link` → `laser_frame`
- `/cmd_vel`: **TwistStamped** (Lyrical Nav2 default)
- AMCL: `base_link`, differential motion model, `scan` topic
- Footprint: `robot_radius: 0.25`
- Controller: MPPI diff-drive (stock plugin in your params)

---

## Build

```bash
cd /path/to/articubot_one   # your workspace package root / ws
colcon build --packages-select articubot_one --symlink-install
source install/setup.bash
```

---

## Run — navigation mode (what works today)

This is the **supported** path with the current code.

```bash
# Terminal 1 — simulator
ros2 launch articubot_one launch_sim.launch.py

# Terminal 2 — Nav2 + RViz (AMCL + placeholder map)
ros2 launch articubot_one nav.launch.py
# equivalent: slam:=False map:=<pkg>/maps/placeholder.yaml
```

In RViz:

1. Fixed frame: `map`
2. **2D Pose Estimate** on the robot’s true pose
3. **Nav2 Goal** (or Goal tool)

Or from a third terminal:

```bash
ros2 run articubot_one go_to_goal.py
ros2 run articubot_one go_to_goal.py --waypoints
```

### Expectation with `placeholder` map

Lifecycle, costmaps, TF wiring, and goal APIs should work. **Localization will be wrong** until the map matches `obstacles.sdf`. Use the placeholder to validate the stack; replace it after mapping.

---

## SLAM — what we have, what’s missing, what `slam:=` does

### What we have now

| Piece | Status |
|-------|--------|
| Sim inputs for SLAM (`/scan`, `odom→base_link`, `/clock`) | Done |
| `launch/slam.launch.py` | Stub: prints TODO, starts **no** SLAM node |
| `config/slam_params.yaml` | Interface fields only (`odom_frame`, `map_frame`, `base_frame`, `scan_topic`, …) |
| `nav.launch.py` `slam` argument | Wired: stub on/off + AMCL on/off |
| Real slam_toolbox (or other) node | **Not implemented** (teammate) |
| Real map of `obstacles.sdf` | **Not yet** — only `maps/placeholder.*` |

### Can you run with the current setup?

| Command | Can run? | What happens |
|---------|----------|--------------|
| `nav.launch.py` (default `slam:=False`) | **Yes** | AMCL + placeholder map + full Nav2 + RViz |
| `nav.launch.py slam:=True` | **Yes, but incomplete** | Stub logs TODO; **AMCL off**; **no** `/map` and **no** `map→odom` from SLAM yet → costmaps/planning will complain until SLAM is implemented |

So: **develop and demo navigation with `slam:=False`**. Use `slam:=True` only after the SLAM owner enables a real node in `slam.launch.py`.

### What `slam:=False` vs `slam:=True` does

| | `slam:=False` (default) | `slam:=True` |
|--|-------------------------|--------------|
| `launch/slam.launch.py` | Not started | Started (stub today) |
| `map_server` + **AMCL** | On — load `map:=...`, publish `map→odom` | **Off** |
| Who must publish `map→odom` | AMCL | SLAM node only |
| Who publishes `/map` | map_server (saved `.yaml`/`.pgm`) | SLAM node (live) |
| Nav2 controllers/planners | On | On |

**Rule:** never let AMCL and SLAM both publish `map→odom`. The launch file enforces that by disabling localization when `slam:=True`.

### What the SLAM owner still must add

1. Uncomment / implement the node in `launch/slam.launch.py` (e.g. `async_slam_toolbox_node`).
2. Finish `config/slam_params.yaml` (resolution, range, mode, loop closure, etc.).
3. Publish `/map` (Transient Local) and `map→odom`.
4. Produce a real map file for navigation (see below).
5. See open checklist in `SLAM_INTERFACE.md`.

---

## Mapping → save map → navigate (handoff)

ROS launch args are fixed for that process lifetime. **You cannot flip `slam:=True` to `False` inside the same running launch** and have AMCL take over cleanly. The correct handoff is:

```
[Mapping]  nav.launch.py slam:=True     →  drive around, build /map
     ↓
[Save]     map_saver_cli  →  maps/my_world.yaml + .pgm
     ↓
[Stop]     Ctrl+C the mapping nav launch  (stops SLAM’s map→odom)
     ↓
[Navigate] nav.launch.py slam:=False map:=.../maps/my_world.yaml
```

### Manual commands (once SLAM actually publishes `/map`)

```bash
# Terminal 1: sim (leave running)
ros2 launch articubot_one launch_sim.launch.py

# Terminal 2: mapping
ros2 launch articubot_one nav.launch.py slam:=True

# When the map looks good — Terminal 3:
ros2 run nav2_map_server map_saver_cli -f maps/my_world

# Stop Terminal 2 (Ctrl+C), then:
ros2 launch articubot_one nav.launch.py slam:=False map:=$PWD/maps/my_world.yaml
```

### Semi-automation (helper script)

`scripts/save_map_for_nav.sh` saves the current `/map` and can optionally start navigation mode. It does **not** magically switch a live `slam:=True` process; you still stop the mapping launch first (or let the script remind you).

```bash
# Save only (from package / workspace cwd where you want maps/)
bash scripts/save_map_for_nav.sh maps/my_world

# Save, then launch nav in localization mode (after you stopped mapping nav)
bash scripts/save_map_for_nav.sh maps/my_world --launch-nav
```

Fully unattended “detect loop-closure done → auto switch” needs extra logic (SLAM status topics, a state machine, or killing/restarting launch from a supervisor). That is **not** in this repo yet; the helper covers the usual save + relaunch step.

---

## Quick verification

```bash
# Sim
ros2 topic hz /scan
ros2 topic info /cmd_vel -v          # TwistStamped
ros2 run tf2_ros tf2_echo odom base_link
ros2 run tf2_ros tf2_echo base_link laser_frame

# Nav (slam:=False)
ros2 run tf2_ros tf2_echo map odom
# RViz: Map display durability Transient Local; 2D Pose Estimate; Nav2 Goal
```

---

## Troubleshooting (short)

| Symptom | Likely cause |
|---------|----------------|
| No motion | Bridge / Twist vs TwistStamped; lifecycle not active |
| Costmap empty / no map | Wrong map path; Map display not Transient Local; AMCL never got initial pose |
| `map→odom` missing | `slam:=True` without real SLAM; or AMCL needs 2D Pose Estimate |
| Failed to create plan | Bad initial pose; placeholder map mismatch; robot in lethal cost |
| `/scan` missing | Sensors plugin; rebuild; wait for delayed `gz_scan_bridge` |

---

## Renaming `launch_sim.launch.py`

Nothing else in the package includes that file by name. Rename the file, then call:

`ros2 launch articubot_one <new_name>.launch.py`

`CMakeLists.txt` already installs the whole `launch/` directory.
