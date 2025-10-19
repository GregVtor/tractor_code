from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(
            package='custom',
            executable='flask_server',
            name='flask_server',
            output='screen'),
    ])
