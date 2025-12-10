# Unitree Go2 ROS2 - Gazebo Simulation

This repository contains the configuration and launch files for simulating the Unitree Go2 quadruped robot in Gazebo using ROS 2 (Humble) with the CHAMP controller framework.

## Overview

The Unitree Go2 is a high-performance quadruped robot, and this package provides:
- Complete Gazebo simulation setup
- CHAMP controller integration
- Multiple world environments
- Velodyne LiDAR support
- RViz visualization
- Teleoperation support

## Features

- ✅ Full Gazebo simulation environment
- ✅ CHAMP quadruped controller
- ✅ 3D Velodyne LiDAR support
- ✅ 2D Hokuyo LiDAR support (configurable)
- ✅ RViz visualization
- ✅ Multiple world environments
- ✅ Teleoperation support
- ✅ Customizable gait parameters

## Prerequisites

- **OS**: Ubuntu 22.04
- **ROS Distribution**: ROS 2 Humble
- **Gazebo**: Gazebo Classic (Gazebo 11)

## Installation

### 1. Install ROS 2 Dependencies

```bash
sudo apt update
sudo apt install -y \
    ros-humble-gazebo-ros2-control \
    ros-humble-xacro \
    ros-humble-robot-localization \
    ros-humble-ros2-controllers \
    ros-humble-ros2-control \
    ros-humble-velodyne \
    ros-humble-velodyne-gazebo-plugins \
    ros-humble-velodyne-description \
    python3-rosdep
```

### 2. Clone and Build the Repository

```bash
# Create a workspace (if you don't have one)
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src

# Clone this repository
git clone https://github.com/adisuryadesu/new_gazebo.git

# Install dependencies
rosdep update
rosdep install --from-paths src --ignore-src -r -y

# Build the workspace
cd ~/ros2_ws
colcon build

# Source the workspace
source install/setup.bash
```

## Quick Start

### Basic Gazebo Launch

Launch the robot in Gazebo with the default world:

```bash
ros2 launch go2_config gazebo.launch.py
```

### Launch with RViz

Launch Gazebo along with RViz for visualization:

```bash
ros2 launch go2_config gazebo.launch.py rviz:=true
```

### Launch with Velodyne LiDAR

Launch the robot with 3D Velodyne LiDAR:

```bash
ros2 launch go2_config gazebo_velodyne.launch.py
```

### Launch Velodyne with RViz

Launch with Velodyne LiDAR and RViz (set point cloud topic to `/velodyne_points`):

```bash
ros2 launch go2_config gazebo_velodyne.launch.py rviz:=true
```

## Using Different Worlds

The launch files support custom world files. You can specify a world using the `world` argument.

### Using the Warehouse World

The repository includes a `warehouse.world` file. To use it:

**Option 1: Copy to package worlds directory (Recommended)**

```bash
# Copy warehouse.world to the package
cp warehouse.world src/unitree-go2-ros2/robots/configs/go2_config/worlds/warehouse.world

# Rebuild the package
cd ~/ros2_ws
colcon build --packages-select go2_config
source install/setup.bash

# Launch with warehouse world
ros2 launch go2_config gazebo_velodyne.launch.py \
    world:=$(ros2 pkg prefix go2_config)/share/go2_config/worlds/warehouse.world
```

**Option 2: Use absolute path**

```bash
ros2 launch go2_config gazebo_velodyne.launch.py \
    world:=$(pwd)/warehouse.world
```

### Using TurtleBot3 House World

First, install TurtleBot3 simulations:

```bash
sudo apt install ros-humble-turtlebot3-simulations
```

Then launch with the turtle house world:

```bash
ros2 launch go2_config gazebo_velodyne.launch.py \
    world:=$(ros2 pkg prefix turtlebot3-gazebo)/share/turtlebot3_gazebo/worlds/turtlebot3_house.world
```

### Using Other Worlds

You can use any Gazebo world file by providing the absolute path:

```bash
ros2 launch go2_config gazebo_velodyne.launch.py \
    world:=/path/to/your/world.world
```

### Available Built-in Worlds

The package includes several pre-configured worlds:

- `default.world` - Default empty world
- `outdoor.world` - Outdoor environment
- `playground.world` - Playground environment

To use them:

```bash
ros2 launch go2_config gazebo_velodyne.launch.py \
    world:=$(ros2 pkg prefix go2_config)/share/go2_config/worlds/outdoor.world
```

## Robot Initial Position

You can customize the robot's initial spawn position:

```bash
ros2 launch go2_config gazebo_velodyne.launch.py \
    world_init_x:=1.0 \
    world_init_y:=2.0 \
    world_init_z:=0.275 \
    world_init_heading:=0.0
```

Parameters:
- `world_init_x`: X position (meters)
- `world_init_y`: Y position (meters)
- `world_init_z`: Z position (meters, default: 0.275)
- `world_init_heading`: Yaw angle (radians)

## Teleoperation

To control the robot using keyboard:

```bash
# In a new terminal
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

**Controls:**
- `i` - Move forward
- `,` - Move backward
- `j` - Turn left
- `l` - Turn right
- `u` - Move forward-left
- `o` - Move forward-right
- `m` - Move backward-left
- `.` - Move backward-right
- `q` - Increase linear speed
- `z` - Decrease linear speed
- `w` - Increase angular speed
- `x` - Decrease angular speed
- `Space` - Stop

## Configuration

### Gait Parameters

Edit the gait configuration file to tune the robot's walking behavior:

```bash
nano src/unitree-go2-ros2/robots/configs/go2_config/config/gait/gait.yaml
```

Key parameters:
- **Max Linear Velocity X**: Maximum forward/reverse speed (m/s)
- **Max Linear Velocity Y**: Maximum sideways speed (m/s)
- **Max Angular Velocity Z**: Maximum rotational speed (rad/s)
- **Stance Duration**: Time each leg spends on ground (seconds)
- **Leg Swing Height**: Trajectory height during swing (meters)
- **Leg Stance Height**: Trajectory depth during stance (meters)
- **Robot Walking Height**: Distance from hip to ground (meters)
- **CoM X Translation**: Center of mass X offset (meters)

After modifying, rebuild and source:

```bash
cd ~/ros2_ws
colcon build --packages-select go2_config
source install/setup.bash
```

### Switching Between 2D and 3D LiDAR

To use 2D Hokuyo LiDAR instead of 3D Velodyne:

1. Edit the robot description file:
```bash
nano src/unitree-go2-ros2/robots/descriptions/go2_description/xacro/robot_VLP.xacro
```

2. Comment out the Velodyne line:
```xml
<!-- <xacro:include filename="$(find go2_description)/xacro/velodyne.xacro"/> -->
```

3. Uncomment the Laser line:
```xml
<xacro:include filename="$(find go2_description)/xacro/laser.xacro"/>
```

4. Rebuild:
```bash
cd ~/ros2_ws
colcon build
source install/setup.bash
```

## Launch File Arguments

### Common Arguments

| Argument | Default | Description |
|----------|---------|-------------|
| `world` | `default.world` | Path to Gazebo world file |
| `rviz` | `false` | Launch RViz if true |
| `gui` | `true` | Show Gazebo GUI if true |
| `robot_name` | `go2` | Robot namespace |
| `use_sim_time` | `true` | Use simulation time |
| `world_init_x` | `0.0` | Initial X position |
| `world_init_y` | `0.0` | Initial Y position |
| `world_init_z` | `0.275` | Initial Z position |
| `world_init_heading` | `0.0` | Initial heading (yaw) |

### Example: Full Custom Launch

```bash
ros2 launch go2_config gazebo_velodyne.launch.py \
    world:=$(ros2 pkg prefix go2_config)/share/go2_config/worlds/warehouse.world \
    rviz:=true \
    gui:=true \
    world_init_x:=0.0 \
    world_init_y:=0.0 \
    world_init_z:=0.275 \
    world_init_heading:=0.0
```

## Troubleshooting

### World File Not Found

If you get an error about the world file not being found:
- Ensure you're using an absolute path
- Check that the world file exists
- Rebuild the package after adding new world files

### Gazebo Not Starting

- Check that Gazebo is installed: `gazebo --version`
- Ensure all dependencies are installed
- Check ROS 2 environment is sourced: `source /opt/ros/humble/setup.bash`

### Robot Not Spawning

- Check the initial Z position (`world_init_z`) - it should be above the ground
- Verify the world file has a ground plane
- Check terminal output for error messages

## Project Structure

```
.
├── src/
│   └── unitree-go2-ros2/
│       ├── robots/
│       │   ├── configs/go2_config/    # Robot configuration
│       │   │   ├── config/            # Controller configs
│       │   │   ├── launch/            # Launch files
│       │   │   └── worlds/            # World files
│       │   └── descriptions/          # Robot URDF/Xacro
│       └── champ/                     # CHAMP controller
├── warehouse.world                    # Warehouse world file
└── README.md                         # This file
```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'feat: Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## Acknowledgments

This project builds upon:
- [Unitree Robotics](https://github.com/unitreerobotics/unitree_ros) - Go2 robot description
- [CHAMP](https://github.com/chvmp/champ) - Quadruped controller framework
- [CHAMP Robots](https://github.com/chvmp/robots) - Robot configurations

## License

See individual package licenses for details.

## Support

For issues and questions, please open an issue on the GitHub repository.

