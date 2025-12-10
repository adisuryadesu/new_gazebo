import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    """
    Launch file for Gazebo simulation with Velodyne LiDAR and Nav2.
    This combines:
    - Gazebo with Go2 robot and Velodyne
    - Point cloud to laser scan conversion (for AMCL)
    - Nav2 for autonomous navigation
    """
    # Package paths
    go2_config_pkg = FindPackageShare('go2_config')
    champ_navigation_pkg = FindPackageShare('champ_navigation')
    
    # Get package share directories
    config_pkg_share = go2_config_pkg.find('go2_config')
    
    # Default warehouse world path (using os.path.join for consistency)
    default_warehouse_world = os.path.join(config_pkg_share, 'worlds', 'warehouse.world')
    
    # Default map path
    default_map_path = PathJoinSubstitution(
        [go2_config_pkg, 'maps', 'map.yaml']
    )
    
    # Launch arguments
    use_sim_time = LaunchConfiguration('use_sim_time', default='true')
    rviz = LaunchConfiguration('rviz', default='false')
    world = LaunchConfiguration('world')
    map_file = LaunchConfiguration('map', default_value=default_map_path)
    
    # Navigation parameters file
    nav_params_file = PathJoinSubstitution(
        [go2_config_pkg, 'config/autonomy', 'navigation.yaml']
    )
    
    return LaunchDescription([
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='true',
            description='Use simulation time'
        ),
        DeclareLaunchArgument(
            'rviz',
            default_value='false',
            description='Launch RViz'
        ),
        DeclareLaunchArgument(
            'world',
            default_value=default_warehouse_world,
            description='Gazebo world file path (default: warehouse.world)'
        ),
        DeclareLaunchArgument(
            'map',
            default_value=default_map_path,
            description='Path to map YAML file'
        ),
        
        # Launch Gazebo with Velodyne
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(config_pkg_share, 'launch', 'gazebo_velodyne.launch.py')
            ),
            launch_arguments={
                'use_sim_time': use_sim_time,
                'rviz': 'false',
                'world': world
            }.items()
        ),
        
        # Point cloud to laser scan converter (for AMCL localization)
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

