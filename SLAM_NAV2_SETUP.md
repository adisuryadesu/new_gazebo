# SLAM Toolbox and Nav2 Setup Guide for Unitree Go2 with Velodyne

This guide will walk you through implementing SLAM (Simultaneous Localization and Mapping) and Nav2 (Navigation2) for the Unitree Go2 robot using the Velodyne VLP-16 LiDAR in Gazebo simulation.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Installation](#installation)
3. [Understanding the Setup](#understanding-the-setup)
4. [SLAM Configuration](#slam-configuration)
5. [Nav2 Configuration](#nav2-configuration)
6. [Launch Files](#launch-files)
7. [Running SLAM](#running-slam)
8. [Running Navigation](#running-navigation)
9. [Troubleshooting](#troubleshooting)

## Prerequisites

- ROS 2 Humble installed
- Unitree Go2 ROS2 workspace built and sourced
- Gazebo simulation working with Velodyne LiDAR
- Basic understanding of ROS 2 topics and launch files

## Installation

### 1. Install SLAM Toolbox

```bash
sudo apt update
sudo apt install ros-humble-slam-toolbox
```

### 2. Install Nav2

```bash
sudo apt install ros-humble-navigation2
sudo apt install ros-humble-nav2-bringup
```

### 3. Install Point Cloud to Laser Scan Converter

This is essential for converting Velodyne 3D point clouds to 2D laser scans for SLAM Toolbox:

```bash
sudo apt install ros-humble-pointcloud-to-laserscan
```

### 4. Verify Installation

```bash
# Check SLAM Toolbox
ros2 pkg list | grep slam_toolbox

# Check Nav2
ros2 pkg list | grep nav2

# Check pointcloud_to_laserscan
ros2 pkg list | grep pointcloud_to_laserscan
```

## Understanding the Setup

### Velodyne LiDAR Topics

The Go2 robot with Velodyne publishes:
- **Point Cloud**: `/velodyne_points` (sensor_msgs/PointCloud2)
- **Frame**: `velodyne`

### SLAM Toolbox Requirements

SLAM Toolbox works with 2D laser scans (`sensor_msgs/LaserScan`), so we need to:
1. Convert `/velodyne_points` (PointCloud2) → `/scan` (LaserScan) using `pointcloud_to_laserscan`
2. Configure SLAM Toolbox to subscribe to `/scan`

### Nav2 Configuration

Nav2 can work with both:
- **2D Laser Scans** (`/scan`) - for 2D costmaps
- **3D Point Clouds** (`/velodyne_points`) - for 3D voxel layers (better obstacle detection)

We'll configure Nav2 to use both for optimal performance.

## SLAM Configuration

### 1. Update SLAM Parameters

The SLAM configuration file is located at:
```
src/unitree-go2-ros2/robots/configs/go2_config/config/autonomy/slam.yaml
```

Key parameters for Velodyne setup:

```yaml
slam_toolbox:
  ros__parameters:
    # Frame configuration
    odom_frame: odom
    map_frame: map
    base_frame: base_footprint  # or base_link depending on your TF tree
    
    # Topic configuration - SLAM Toolbox expects LaserScan
    scan_topic: /scan  # This will come from pointcloud_to_laserscan
    
    # Mode: mapping for creating new maps, localization for using existing maps
    mode: mapping  # Change to "localization" when using a saved map
    
    # Map resolution (meters per pixel)
    resolution: 0.05  # 5cm resolution
    
    # Maximum laser range (meters)
    max_laser_range: 20.0  # Adjust based on your Velodyne range
    
    # Update settings
    map_update_interval: 5.0
    minimum_time_interval: 0.5
    minimum_travel_distance: 0.5
    minimum_travel_heading: 0.5
    
    # Loop closure
    do_loop_closing: true
    loop_search_maximum_distance: 3.0
```

### 2. Create Point Cloud to Laser Scan Launch File

Create a new file: `src/unitree-go2-ros2/robots/configs/go2_config/launch/include/velodyne_to_scan.launch.py`

```python
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='pointcloud_to_laserscan',
            executable='pointcloud_to_laserscan_node',
            name='pointcloud_to_laserscan',
            remappings=[
                ('cloud_in', '/velodyne_points'),
                ('scan', '/scan')
            ],
            parameters=[{
                'target_frame': 'velodyne',  # or 'base_link' depending on your setup
                'transform_tolerance': 0.01,
                'min_height': -0.5,  # Minimum height to consider (meters)
                'max_height': 2.0,   # Maximum height to consider (meters)
                
                # Laser scan parameters
                'angle_min': -3.14159,  # -π (full rotation)
                'angle_max': 3.14159,   # +π (full rotation)
                'angle_increment': 0.0087,  # Angular resolution (radians)
                'scan_time': 0.1,  # Time between scans (seconds)
                'range_min': 0.3,  # Minimum range (meters)
                'range_max': 20.0,  # Maximum range (meters) - adjust for Velodyne
                'use_inf': True,
                'inf_epsilon': 1.0,
                
                # Concurrency
                'concurrency_level': 1
            }]
        )
    ])
```

## Nav2 Configuration

### 1. Update Navigation Parameters

Edit: `src/unitree-go2-ros2/robots/configs/go2_config/config/autonomy/navigation.yaml`

#### Update Local Costmap for Velodyne

Modify the `voxel3d_layer` section to use Velodyne point clouds:

```yaml
local_costmap:
  local_costmap:
    ros__parameters:
      # ... existing parameters ...
      
      voxel3d_layer:
        plugin: "nav2_costmap_2d::VoxelLayer"
        enabled: True
        publish_voxel_map: False
        origin_z: 0.0
        z_resolution: 0.05
        z_voxels: 16
        mark_threshold: 1
        observation_sources: velodyne  # Add Velodyne as observation source
        min_obstacle_height: 0.0
        max_obstacle_height: 2.0
        velodyne:  # Velodyne point cloud configuration
          topic: /velodyne_points
          raytrace_min_range: 0.5
          min_obstacle_height: 0.0
          max_obstacle_height: 2.0
          clearing: True
          marking: True
          data_type: "PointCloud2"
```

#### Update Global Costmap for Velodyne

Similarly, update the `global_costmap` section:

```yaml
global_costmap:
  global_costmap:
    ros__parameters:
      # ... existing parameters ...
      
      voxel3d_layer:
        plugin: "nav2_costmap_2d::VoxelLayer"
        enabled: True
        publish_voxel_map: False
        origin_z: 0.0
        z_resolution: 0.05
        z_voxels: 16
        mark_threshold: 1
        observation_sources: velodyne  # Add Velodyne
        min_obstacle_height: 0.0
        max_obstacle_height: 2.0
        velodyne:
          topic: /velodyne_points
          raytrace_min_range: 0.5
          min_obstacle_height: 0.0
          max_obstacle_height: 2.0
          clearing: True
          marking: True
          data_type: "PointCloud2"
```

#### Update AMCL for 2D Laser Scan

The AMCL (localization) node should use the converted laser scan:

```yaml
amcl:
  ros__parameters:
    # ... existing parameters ...
    scan_topic: scan  # Use the converted scan topic
    base_frame_id: "base_footprint"  # or "base_link"
    odom_frame_id: "odom"
    global_frame_id: "map"
```

## Launch Files

### 1. Create Combined Gazebo + SLAM Launch File

Create: `src/unitree-go2-ros2/robots/configs/go2_config/launch/gazebo_slam_velodyne.launch.py`

```python
import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare

def generate_launch_description():
    # Package paths
    go2_config_pkg = FindPackageShare('go2_config')
    champ_navigation_pkg = FindPackageShare('champ_navigation')
    
    # Launch arguments
    use_sim_time = LaunchConfiguration('use_sim_time', default='true')
    rviz = LaunchConfiguration('rviz', default='false')
    world = LaunchConfiguration('world', default='')
    
    # SLAM parameters file
    slam_params_file = PathJoinSubstitution(
        [go2_config_pkg, 'config/autonomy', 'slam.yaml']
    )
    
    return LaunchDescription([
        # Launch Gazebo with Velodyne
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(
                    go2_config_pkg.find('go2_config'),
                    'launch',
                    'gazebo_velodyne.launch.py'
                )
            ),
            launch_arguments={
                'use_sim_time': use_sim_time,
                'rviz': 'false',  # We'll launch RViz separately if needed
                'world': world
            }.items()
        ),
        
        # Point cloud to laser scan converter
        Node(
            package='pointcloud_to_laserscan',
            executable='pointcloud_to_laserscan_node',
            name='pointcloud_to_laserscan',
            remappings=[
                ('cloud_in', '/velodyne_points'),
                ('scan', '/scan')
            ],
            parameters=[{
                'target_frame': 'velodyne',
                'transform_tolerance': 0.01,
                'min_height': -0.5,
                'max_height': 2.0,
                'angle_min': -3.14159,
                'angle_max': 3.14159,
                'angle_increment': 0.0087,
                'scan_time': 0.1,
                'range_min': 0.3,
                'range_max': 20.0,
                'use_inf': True,
                'inf_epsilon': 1.0,
                'concurrency_level': 1
            }]
        ),
        
        # SLAM Toolbox
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(
                    champ_navigation_pkg.find('champ_navigation'),
                    'launch',
                    'slam.launch.py'
                )
            ),
            launch_arguments={
                'slam_params_file': slam_params_file,
                'sim': use_sim_time,
                'rviz': rviz
            }.items()
        )
    ])
```

### 2. Create Combined Gazebo + Nav2 Launch File

Create: `src/unitree-go2-ros2/robots/configs/go2_config/launch/gazebo_nav2_velodyne.launch.py`

```python
import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare

def generate_launch_description():
    # Package paths
    go2_config_pkg = FindPackageShare('go2_config')
    champ_navigation_pkg = FindPackageShare('champ_navigation')
    
    # Launch arguments
    use_sim_time = LaunchConfiguration('use_sim_time', default='true')
    rviz = LaunchConfiguration('rviz', default='false')
    world = LaunchConfiguration('world', default='')
    map_file = LaunchConfiguration('map', default='')
    
    # Navigation parameters file
    nav_params_file = PathJoinSubstitution(
        [go2_config_pkg, 'config/autonomy', 'navigation.yaml']
    )
    
    return LaunchDescription([
        # Launch Gazebo with Velodyne
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(
                    go2_config_pkg.find('go2_config'),
                    'launch',
                    'gazebo_velodyne.launch.py'
                )
            ),
            launch_arguments={
                'use_sim_time': use_sim_time,
                'rviz': 'false',
                'world': world
            }.items()
        ),
        
        # Point cloud to laser scan converter (for AMCL)
        Node(
            package='pointcloud_to_laserscan',
            executable='pointcloud_to_laserscan_node',
            name='pointcloud_to_laserscan',
            remappings=[
                ('cloud_in', '/velodyne_points'),
                ('scan', '/scan')
            ],
            parameters=[{
                'target_frame': 'velodyne',
                'transform_tolerance': 0.01,
                'min_height': -0.5,
                'max_height': 2.0,
                'angle_min': -3.14159,
                'angle_max': 3.14159,
                'angle_increment': 0.0087,
                'scan_time': 0.1,
                'range_min': 0.3,
                'range_max': 20.0,
                'use_inf': True,
                'inf_epsilon': 1.0,
                'concurrency_level': 1
            }]
        ),
        
        # Nav2
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(
                    champ_navigation_pkg.find('champ_navigation'),
                    'launch',
                    'navigate.launch.py'
                )
            ),
            launch_arguments={
                'map': map_file,
                'params_file': nav_params_file,
                'sim': use_sim_time,
                'rviz': rviz
            }.items()
        )
    ])
```

## Running SLAM

### Step 1: Launch Gazebo with SLAM

```bash
# Source your workspace
source ~/unitree-go2-ros2/install/setup.bash

# Launch Gazebo with Velodyne and SLAM
ros2 launch go2_config gazebo_slam_velodyne.launch.py rviz:=true
```

This will:
1. Start Gazebo with the Go2 robot and Velodyne LiDAR
2. Convert Velodyne point clouds to 2D laser scans
3. Start SLAM Toolbox for mapping
4. Launch RViz for visualization

### Step 2: Teleoperate the Robot

In a new terminal:

```bash
source ~/unitree-go2-ros2/install/setup.bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

Drive the robot around to build the map.

### Step 3: Visualize in RViz

In RViz, add these displays:
- **Map**: Topic `/map`
- **LaserScan**: Topic `/scan`
- **PointCloud2**: Topic `/velodyne_points` (optional, for 3D visualization)
- **TF**: To see coordinate frames
- **RobotModel**: To see the robot

### Step 4: Save the Map

Once you've mapped the environment:

```bash
# Save the map
ros2 run nav2_map_server map_saver_cli -f ~/my_map

# This creates:
# ~/my_map.pgm (map image)
# ~/my_map.yaml (map metadata)
```

### Step 5: Update SLAM Configuration for Localization

Edit `slam.yaml`:

```yaml
slam_toolbox:
  ros__parameters:
    mode: localization  # Change from "mapping" to "localization"
    map_file_name: /home/your_username/my_map  # Path to your saved map
    map_start_pose: [0.0, 0.0, 0.0]  # Starting pose in the map
```

## Running Navigation

### Step 1: Prepare Your Map

Copy your saved map to the package:

```bash
cp ~/my_map.pgm src/unitree-go2-ros2/robots/configs/go2_config/maps/
cp ~/my_map.yaml src/unitree-go2-ros2/robots/configs/go2_config/maps/
```

Update `my_map.yaml` to point to the correct PGM file path.

### Step 2: Launch Gazebo with Nav2

```bash
source ~/unitree-go2-ros2/install/setup.bash

ros2 launch go2_config gazebo_nav2_velodyne.launch.py \
    map:=$(ros2 pkg prefix go2_config)/share/go2_config/maps/my_map.yaml \
    rviz:=true
```

### Step 3: Set Initial Pose

In RViz:
1. Click the "2D Pose Estimate" button
2. Click and drag on the map to set the robot's initial position and orientation

### Step 4: Navigate to Goal

In RViz:
1. Click the "2D Nav Goal" button
2. Click on the map where you want the robot to go
3. Drag to set the orientation

The robot will plan a path and navigate autonomously!

## Troubleshooting

### Issue: No `/scan` topic published

**Solution**: Check that `pointcloud_to_laserscan` is running:
```bash
ros2 topic list | grep scan
ros2 node list | grep pointcloud
```

### Issue: SLAM not building map

**Possible causes**:
1. **TF tree incomplete**: Check TF frames
   ```bash
   ros2 run tf2_tools view_frames
   ```
   Ensure `base_link` → `velodyne` transform exists

2. **Scan topic mismatch**: Verify SLAM is subscribed to `/scan`
   ```bash
   ros2 topic echo /scan --once
   ```

3. **Robot not moving**: Ensure odometry is being published
   ```bash
   ros2 topic echo /odom --once
   ```

### Issue: Nav2 not detecting obstacles

**Solution**: 
1. Check that Velodyne point cloud is being received:
   ```bash
   ros2 topic echo /velodyne_points --once
   ```

2. Verify costmap configuration includes Velodyne in `observation_sources`

3. Check costmap visualization in RViz:
   - Add "Map" display with topic `/local_costmap/costmap`
   - Add "Map" display with topic `/global_costmap/costmap`

### Issue: Robot not following path

**Possible causes**:
1. **Controller parameters too conservative**: Adjust `max_vel_x`, `max_vel_theta` in navigation.yaml
2. **Goal tolerance too strict**: Adjust `xy_goal_tolerance` and `yaw_goal_tolerance`
3. **Path planner failing**: Check `/plan` topic in RViz

### Issue: Point cloud to laser scan conversion issues

**Solution**: Adjust conversion parameters:
- **Too few points**: Increase `angle_increment` or check `range_max`
- **Wrong height**: Adjust `min_height` and `max_height`
- **Frame issues**: Verify `target_frame` matches your TF tree

### Debugging Commands

```bash
# Check all topics
ros2 topic list

# Monitor scan data
ros2 topic echo /scan --once

# Monitor point cloud
ros2 topic hz /velodyne_points

# Check TF tree
ros2 run tf2_tools view_frames
evince frames.pdf

# Check node status
ros2 node list
ros2 node info /pointcloud_to_laserscan

# Monitor SLAM
ros2 topic echo /map --once
```

## Advanced Configuration

### Tuning SLAM Parameters

For better mapping performance:

```yaml
# Increase resolution for detailed maps (slower)
resolution: 0.02

# Adjust loop closure sensitivity
loop_match_minimum_response_fine: 0.5
loop_search_maximum_distance: 5.0

# For large environments
map_update_interval: 10.0
minimum_travel_distance: 1.0
```

### Tuning Nav2 for Quadruped

Quadrupeds have different dynamics than wheeled robots:

```yaml
controller_server:
  ros__parameters:
    FollowPath:
      # Adjust for quadruped capabilities
      max_vel_x: 0.6  # Maximum forward velocity
      max_vel_theta: 1.0  # Maximum rotation speed
      acc_lim_x: 2.0  # Acceleration limits
      decel_lim_x: -2.0
      
      # Goal tolerance for quadrupeds
      xy_goal_tolerance: 0.3
      yaw_goal_tolerance: 0.3
```

## Next Steps

1. **Create custom worlds**: Design environments in Gazebo for testing
2. **Optimize parameters**: Tune SLAM and Nav2 for your specific use case
3. **Add waypoint following**: Use Nav2's waypoint follower for patrol routes
4. **Integrate with higher-level planning**: Connect to mission planners

## Resources

- [SLAM Toolbox Documentation](https://github.com/SteveMacenski/slam_toolbox)
- [Nav2 Documentation](https://navigation.ros.org/)
- [Point Cloud to Laser Scan](https://github.com/ros-perception/pointcloud_to_laserscan)
- [CHAMP Navigation](https://github.com/chvmp/champ_navigation)

## Support

For issues specific to this setup, please open an issue on the repository with:
- Error messages
- Terminal output
- Configuration files (if modified)
- Steps to reproduce

