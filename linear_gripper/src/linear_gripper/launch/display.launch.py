"""Show linear_gripper in RViz: robot_state_publisher publishes the URDF, joint_state_publisher_gui moves its joints.

    ros2 launch linear_gripper display.launch.py            # sliders for the joints
    ros2 launch linear_gripper display.launch.py gui:=false  # no sliders (joint_state_publisher)
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition, UnlessCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    share = get_package_share_directory('linear_gripper')
    with open(os.path.join(share, 'urdf', 'linear_gripper.urdf'), 'r') as f:
        robot_description = f.read()
    gui = LaunchConfiguration('gui')
    return LaunchDescription([
        DeclareLaunchArgument('gui', default_value='true', description='Show joint_state_publisher_gui'),
        Node(package='robot_state_publisher', executable='robot_state_publisher', parameters=[{'robot_description': robot_description}]),
        Node(package='joint_state_publisher_gui', executable='joint_state_publisher_gui', condition=IfCondition(gui)),
        Node(package='joint_state_publisher', executable='joint_state_publisher', condition=UnlessCondition(gui)),
        Node(package='rviz2', executable='rviz2', arguments=['-d', os.path.join(share, 'rviz', 'display.rviz')]),
    ])
