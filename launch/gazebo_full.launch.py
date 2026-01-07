from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from ament_index_python.packages import get_package_share_directory
import os


def generate_launch_description():

    tb3_gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('turtlebot3_gazebo'),
                'launch',
                'turtlebot3_world.launch.py'
            )
        )
    )

    slam = Node(
        package='slam_toolbox',
        executable='sync_slam_toolbox_node',
        output='screen'
    )

    cnn = Node(
        package='symbol_maze_robot',
        executable='cnn_node',
        output='screen'
    )

    control = Node(
        package='symbol_maze_robot',
        executable='control_node',
        output='screen'
    )

    return LaunchDescription([
        tb3_gazebo,
        slam,
        cnn,
        control
    ])

