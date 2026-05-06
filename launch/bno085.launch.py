from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(
            package='bno085_uart',
            executable='bno085_node',
            name='bno085_node',
            parameters=[{
                'port': '/dev/ttyUSB0',
                'frame_id': 'imu_link',
            }],
            output='screen',
        )
    ])
