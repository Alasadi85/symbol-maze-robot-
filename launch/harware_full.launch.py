from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='symbol_maze_robot',
            executable='cnn_node',
            output='screen'
        ),
        Node(
            package='symbol_maze_robot',
            executable='control_node',
            output='screen'
        )
    ])

