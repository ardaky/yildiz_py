from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('kenar', default_value='4.0'),
        Node(package='turtlesim',
             executable='turtlesim_node'),
        Node(package='yildiz_py',
             executable='yildiz',
             output='screen',
             parameters=[{'kenar': LaunchConfiguration('kenar')}]),
    ])
