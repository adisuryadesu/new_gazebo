from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    """
    Launch file to convert Velodyne point clouds to 2D laser scans.
    This is required for SLAM Toolbox which works with LaserScan messages.
    """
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
                'target_frame': 'velodyne',  # Frame of the point cloud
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

