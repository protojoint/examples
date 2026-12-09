"""The arm in RViz with its meshes three ways (model:=three) or in the wrong unit (model:=units):

    ros2 launch stl_origins view.launch.py                          # A, B and C side by side; drag a slider: all three move
    ros2 launch stl_origins view.launch.py model:=units view:=units_far
    ros2 launch stl_origins view.launch.py gui:=false               # without the sliders (publish /joint_states yourself)
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def nodes(context):
    share = get_package_share_directory('stl_origins')
    model = LaunchConfiguration('model').perform(context)
    view = LaunchConfiguration('view').perform(context) or model
    with open(os.path.join(share, 'urdf', model + '.urdf')) as f:
        description = f.read()
    out = [Node(package='robot_state_publisher', executable='robot_state_publisher', parameters=[{'robot_description': description}]),
           Node(package='rviz2', executable='rviz2', arguments=['-d', os.path.join(share, 'rviz', view + '.rviz')])]
    if LaunchConfiguration('gui').perform(context).lower() in ('true', '1', 'yes'):
        out.append(Node(package='joint_state_publisher_gui', executable='joint_state_publisher_gui'))
    return out


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('model', default_value='three', description='three: A, B and C side by side; units: C and D'),
        DeclareLaunchArgument('view', default_value='', description='the RViz configuration, rviz/<view>.rviz (the model one by default)'),
        DeclareLaunchArgument('gui', default_value='true', description='joint_state_publisher_gui: a slider per joint'),
        OpaqueFunction(function=nodes),
    ])
