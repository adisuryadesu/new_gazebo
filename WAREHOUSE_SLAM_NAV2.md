# SLAM and Nav2 with Warehouse World - Quick Start Guide

This guide provides step-by-step instructions for running SLAM (mapping) and Nav2 (navigation) with the Unitree Go2 robot in the warehouse world using Velodyne LiDAR.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Installation](#installation)
3. [Quick Start - SLAM (Mapping)](#quick-start---slam-mapping)
4. [Quick Start - Nav2 (Navigation)](#quick-start---nav2-navigation)
5. [Complete Workflow Example](#complete-workflow-example)
6. [Troubleshooting](#troubleshooting)

## Prerequisites

- ROS 2 Humble installed
- Unitree Go2 ROS2 workspace built
- Gazebo simulation working
- Basic understanding of ROS 2 topics

## Installation

### Install Required Packages

```bash
# Install SLAM Toolbox
sudo apt install ros-humble-slam-toolbox

# Install Nav2
sudo apt install ros-humble-navigation2
sudo apt install ros-humble-nav2-bringup

# Install point cloud to laser scan converter
sudo apt install ros-humble-pointcloud-to-laserscan
```

### Build the Workspace

```bash
cd ~/unitree-go2-ros2
colcon build --packages-select go2_config
source install/setup.bash
```

## Quick Start - SLAM (Mapping)

### Step 1: Launch Gazebo with SLAM in Warehouse World

The warehouse world is now the **default** world, so you can simply run:

```bash
# Make sure workspace is sourced
source ~/unitree-go2-ros2/install/setup.bash

# Launch SLAM with warehouse world (default)
ros2 launch go2_config gazebo_slam_velodyne.launch.py rviz:=true
```

This will:
- ✅ Start Gazebo with the Go2 robot in the warehouse world
- ✅ Launch Velodyne LiDAR
- ✅ Convert point clouds to 2D laser scans
- ✅ Start SLAM Toolbox for mapping
- ✅ Launch RViz for visualization

### Step 2: Teleoperate the Robot

In a **new terminal**, run:

```bash
source ~/unitree-go2-ros2/install/setup.bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

**Controls:**
- `i` - Move forward
- `,` - Move backward
- `j` - Turn left
- `l` - Turn right
- `u` - Move forward-left
- `o` - Move forward-right
- `q` - Increase speed
- `z` - Decrease speed
- `Space` - Stop

### Step 3: Build the Map

1. **Drive the robot** around the warehouse using the teleop keyboard
2. **Watch the map build** in RViz (the `/map` topic)
3. **Cover the entire area** you want to map
4. Make sure to **close loops** by returning to previously visited areas

### Step 4: Visualize in RViz

In RViz, add these displays:
- **Map**: Topic `/map` - Shows the building map
- **LaserScan**: Topic `/scan` - Shows 2D laser scan
- **PointCloud2**: Topic `/velodyne_points` - Shows 3D point cloud (optional)
- **TF**: Shows coordinate frames
- **RobotModel**: Shows the robot model

### Step 5: Save the Map

Once you've mapped the warehouse, save it:

```bash
# In a new terminal
source ~/unitree-go2-ros2/install/setup.bash

# Save the map
ros2 run nav2_map_server map_saver_cli -f ~/warehouse_map
```

This creates:
- `~/warehouse_map.pgm` - Map image file
- `~/warehouse_map.yaml` - Map metadata file

### Step 6: Copy Map to Package (Optional)

To use the map with Nav2 launch files:

```bash
# Copy map files to package
cp ~/warehouse_map.pgm src/unitree-go2-ros2/robots/configs/go2_config/maps/
cp ~/warehouse_map.yaml src/unitree-go2-ros2/robots/configs/go2_config/maps/

# Update the YAML file to point to the correct PGM path
# Edit: src/unitree-go2-ros2/robots/configs/go2_config/maps/warehouse_map.yaml
# Make sure the "image:" field points to: warehouse_map.pgm

# Rebuild
colcon build --packages-select go2_config
source install/setup.bash
```

## Quick Start - Nav2 (Navigation)

### Step 1: Launch Gazebo with Nav2 in Warehouse World

```bash
# Make sure workspace is sourced
source ~/unitree-go2-ros2/install/setup.bash

# Launch Nav2 with warehouse world (default) and your saved map
ros2 launch go2_config gazebo_nav2_velodyne.launch.py \
    map:=$(ros2 pkg prefix go2_config)/share/go2_config/maps/warehouse_map.yaml \
    rviz:=true
```

Or if your map is in a different location:

```bash
ros2 launch go2_config gazebo_nav2_velodyne.launch.py \
    map:=/home/your_username/warehouse_map.yaml \
    rviz:=true
```

### Step 2: Set Initial Robot Pose

In RViz:
1. Click the **"2D Pose Estimate"** button (toolbar at the top)
2. Click on the map where the robot is located
3. **Drag** to set the robot's orientation (direction it's facing)

The robot's pose will be updated in the map frame.

### Step 3: Navigate to Goal

In RViz:
1. Click the **"2D Nav Goal"** button (toolbar at the top)
2. Click on the map where you want the robot to go
3. **Drag** to set the desired orientation at the goal

The robot will:
- ✅ Plan a path to the goal
- ✅ Navigate autonomously
- ✅ Avoid obstacles using Velodyne point clouds
- ✅ Follow the planned path

### Step 4: Monitor Navigation

Watch the robot navigate:
- **Global Path** (green line) - Planned path from start to goal
- **Local Path** (red line) - Local path being followed
- **Costmaps** - Obstacle detection (red = obstacles, blue = inflation)

## Complete Workflow Example

Here's a complete example from start to finish:

### 1. Build Workspace

```bash
cd ~/unitree-go2-ros2
colcon build --packages-select go2_config
source install/setup.bash
```

### 2. Launch SLAM and Create Map

**Terminal 1:**
```bash
source ~/unitree-go2-ros2/install/setup.bash
ros2 launch go2_config gazebo_slam_velodyne.launch.py rviz:=true
```

**Terminal 2:**
```bash
source ~/unitree-go2-ros2/install/setup.bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

**Terminal 3 (after mapping):**
```bash
source ~/unitree-go2-ros2/install/setup.bash
ros2 run nav2_map_server map_saver_cli -f ~/warehouse_map
```

### 3. Prepare Map for Nav2

```bash
# Copy map to package
cp ~/warehouse_map.pgm src/unitree-go2-ros2/robots/configs/go2_config/maps/
cp ~/warehouse_map.yaml src/unitree-go2-ros2/robots/configs/go2_config/maps/

# Edit the YAML file
nano src/unitree-go2-ros2/robots/configs/go2_config/maps/warehouse_map.yaml
# Ensure: image: warehouse_map.pgm

# Rebuild
colcon build --packages-select go2_config
source install/setup.bash
```

### 4. Launch Nav2 and Navigate

**Terminal 1:**
```bash
source ~/unitree-go2-ros2/install/setup.bash
ros2 launch go2_config gazebo_nav2_velodyne.launch.py \
    map:=$(ros2 pkg prefix go2_config)/share/go2_config/maps/warehouse_map.yaml \
    rviz:=true
```

**In RViz:**
1. Set initial pose using "2D Pose Estimate"
2. Set navigation goal using "2D Nav Goal"
3. Watch the robot navigate!

## Launch File Options

### SLAM Launch File Options

```bash
ros2 launch go2_config gazebo_slam_velodyne.launch.py \
    rviz:=true \              # Launch RViz (default: false)
    world:=/path/to/world.world \  # Custom world (default: warehouse.world)
    use_sim_time:=true       # Use simulation time (default: true)
```

### Nav2 Launch File Options

```bash
ros2 launch go2_config gazebo_nav2_velodyne.launch.py \
    map:=/path/to/map.yaml \  # Map file (required)
    rviz:=true \              # Launch RViz (default: false)
    world:=/path/to/world.world \  # Custom world (default: warehouse.world)
    use_sim_time:=true        # Use simulation time (default: true)
```

## Using Different Worlds

The warehouse world is the default, but you can use other worlds:

### Use Default World
```bash
ros2 launch go2_config gazebo_slam_velodyne.launch.py
```

### Use Outdoor World
```bash
ros2 launch go2_config gazebo_slam_velodyne.launch.py \
    world:=$(ros2 pkg prefix go2_config)/share/go2_config/worlds/outdoor.world
```

### Use Playground World
```bash
ros2 launch go2_config gazebo_slam_velodyne.launch.py \
    world:=$(ros2 pkg prefix go2_config)/share/go2_config/worlds/playground.world
```

### Use Custom World
```bash
ros2 launch go2_config gazebo_slam_velodyne.launch.py \
    world:=/absolute/path/to/your/custom.world
```

## Troubleshooting

### Issue: Map not building in SLAM

**Check:**
1. Is the robot moving? Check odometry:
   ```bash
   ros2 topic echo /odom --once
   ```

2. Is the scan topic being published?
   ```bash
   ros2 topic echo /scan --once
   ```

3. Check TF tree:
   ```bash
   ros2 run tf2_tools view_frames
   evince frames.pdf
   ```

**Solution:** Ensure all transforms are present, especially `base_link` → `velodyne`

### Issue: Nav2 not starting

**Check:**
1. Is the map file correct?
   ```bash
   cat /path/to/your/map.yaml
   ```

2. Are all Nav2 nodes running?
   ```bash
   ros2 node list | grep nav
   ```

**Solution:** Verify map file path and YAML format

### Issue: Robot not following path

**Check:**
1. Is the initial pose set correctly?
2. Are there obstacles blocking the path?
3. Check controller status:
   ```bash
   ros2 topic echo /local_plan --once
   ```

**Solution:** 
- Set initial pose again
- Check costmap for obstacles
- Adjust navigation parameters if needed

### Issue: Point cloud not converting to scan

**Check:**
1. Is Velodyne publishing?
   ```bash
   ros2 topic hz /velodyne_points
   ```

2. Is pointcloud_to_laserscan running?
   ```bash
   ros2 node list | grep pointcloud
   ```

**Solution:** 
- Verify Velodyne is working
- Check pointcloud_to_laserscan node status
- Verify TF transforms

### Issue: Warehouse world not loading

**Check:**
1. Does the world file exist?
   ```bash
   ls $(ros2 pkg prefix go2_config)/share/go2_config/worlds/warehouse.world
   ```

2. Check Gazebo output for errors

**Solution:**
- Rebuild the package: `colcon build --packages-select go2_config`
- Verify world file is in the correct location

## Useful Commands

### Monitor Topics

```bash
# List all topics
ros2 topic list

# Monitor scan data
ros2 topic echo /scan

# Monitor point cloud
ros2 topic hz /velodyne_points

# Monitor map updates
ros2 topic echo /map

# Monitor odometry
ros2 topic echo /odom
```

### Check Nodes

```bash
# List all nodes
ros2 node list

# Get node info
ros2 node info /pointcloud_to_laserscan
ros2 node info /slam_toolbox
```

### Debug TF

```bash
# View TF tree
ros2 run tf2_tools view_frames

# Check specific transform
ros2 run tf2_ros tf2_echo base_link velodyne
```

### Save and Load Maps

```bash
# Save current map
ros2 run nav2_map_server map_saver_cli -f ~/my_map

# Load map (for testing)
ros2 run nav2_map_server map_server --ros-args -p yaml_filename:=/path/to/map.yaml
```

## Tips for Best Results

### SLAM Mapping Tips

1. **Drive slowly** - Better map quality with slower movement
2. **Close loops** - Return to previously visited areas for better loop closure
3. **Cover all areas** - Make sure to map all areas you want to navigate
4. **Avoid dynamic obstacles** - If possible, clear moving objects during mapping

### Navigation Tips

1. **Set accurate initial pose** - This is crucial for localization
2. **Check costmaps** - Make sure obstacles are detected correctly
3. **Adjust robot radius** - In navigation.yaml if robot size doesn't match
4. **Tune controller parameters** - Adjust max velocities for your robot's capabilities

## Next Steps

- **Customize navigation parameters** - Edit `config/autonomy/navigation.yaml`
- **Tune SLAM parameters** - Edit `config/autonomy/slam.yaml`
- **Create custom worlds** - Design your own Gazebo environments
- **Add waypoint following** - Use Nav2's waypoint follower for patrol routes

## Additional Resources

- [SLAM_NAV2_SETUP.md](SLAM_NAV2_SETUP.md) - Detailed setup and configuration guide
- [README.md](README.md) - Main repository documentation
- [SLAM Toolbox Documentation](https://github.com/SteveMacenski/slam_toolbox)
- [Nav2 Documentation](https://navigation.ros.org/)

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review the detailed [SLAM_NAV2_SETUP.md](SLAM_NAV2_SETUP.md) guide
3. Open an issue on the repository with error messages and steps to reproduce

