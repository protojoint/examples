"""Simulate linear_gripper in Gazebo (gz sim, Harmonic) with ROS 2: the URDF spawned into the package's world, its joint states, sensors and
commands bridged to ROS 2 (config/gz_bridge.yaml), robot_state_publisher and RViz on Gazebo's clock; demo:=true moves it.

    ros2 launch linear_gripper gazebo.launch.py demo:=true     # the robot moving: Gazebo, RViz following it, the sensors in RViz
    ros2 launch linear_gripper gazebo.launch.py                # the robot fixed to the world where it stands in the design
    ros2 launch linear_gripper gazebo.launch.py fixed:=false  # free: a mobile robot on the ground
    ros2 launch linear_gripper gazebo.launch.py rviz:=false    # without RViz
    ros2 launch linear_gripper gazebo.launch.py headless:=true # no Gazebo window (a server, CI): the sensors still render

Needs Gazebo Harmonic and ros_gz (ROS 2 Jazzy: sudo apt install ros-jazzy-ros-gz).
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import AppendEnvironmentVariable, DeclareLaunchArgument, ExecuteProcess, IncludeLaunchDescription, OpaqueFunction
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

# fixed: the root link welded to Gazebo's world where it stands in the design, as model.sdf has it
WORLD_JOINT = '<link name="world"/><joint name="world_fixed" type="fixed"><parent link="world"/><child link="Fixed_wrist"/><origin xyz="0 0 0" rpy="0 0 0"/></joint>'
# free: the robot spawned where its root link stands in the design
SPAWN = ['-x', '0', '-y', '0', '-z', '0', '-R', '0', '-P', '0', '-Y', '0']
# Gazebo's first view: its window opens from far off, where a small robot is a speck; once the window answers, the camera moves to the robot
AIM = ('for i in $(seq 90); do gz service -s /gui/move_to/pose --reqtype gz.msgs.GUICamera --reptype gz.msgs.Boolean --timeout 1000 '
       "--req 'pose: {position: {x: 0.31047571349, y: -0.2720059278, z: 0.159380560566}, orientation: {x: -0.235191967609, y: 0.0974197027449, z: 0.893441732272, w: 0.370075682697}}' | grep -q true && break; sleep 1; done")


def on(context, name):
    return LaunchConfiguration(name).perform(context).lower() in ('true', '1', 'yes')


def simulation(context):
    share = get_package_share_directory('linear_gripper')
    with open(os.path.join(share, 'urdf', 'linear_gripper.urdf'), 'r') as f:
        robot_description = f.read()
    fixed = on(context, 'fixed')
    if fixed and WORLD_JOINT:
        robot_description = robot_description.replace('</robot>', WORLD_JOINT + '\n</robot>')
    world = os.path.join(share, 'worlds', 'default.sdf')
    return [
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py')),
            launch_arguments={'gz_args': ('-r -s --headless-rendering ' if on(context, 'headless') else '-r ') + world}.items()),
        Node(package='robot_state_publisher', executable='robot_state_publisher', output='screen',
             parameters=[{'robot_description': robot_description, 'use_sim_time': True}]),
        Node(package='ros_gz_sim', executable='create', output='screen',
             arguments=['-name', 'linear_gripper', '-topic', 'robot_description'] + ([] if fixed else SPAWN)),
        *([] if on(context, 'headless') else [ExecuteProcess(cmd=['bash', '-c', AIM], output='log')]),
    ]


def generate_launch_description():
    share = get_package_share_directory('linear_gripper')
    return LaunchDescription([
        DeclareLaunchArgument('fixed', default_value='true', description='Weld the root link to the world where it stands in the design'),
        DeclareLaunchArgument('rviz', default_value='true', description='Show RViz'),
        DeclareLaunchArgument('headless', default_value='false', description='Gazebo without its window; the sensors are still rendered'),
        DeclareLaunchArgument('demo', default_value='false', description='Move the robot: scripts/demo_motion.py'),
        # Gazebo finds the meshes (package://linear_gripper/meshes/...) under the share folder's parent
        AppendEnvironmentVariable('GZ_SIM_RESOURCE_PATH', os.path.dirname(share)),
        OpaqueFunction(function=simulation),
        Node(package='ros_gz_bridge', executable='parameter_bridge', output='screen',
             parameters=[{'config_file': os.path.join(share, 'config', 'gz_bridge.yaml'), 'use_sim_time': True}]),
        Node(package='rviz2', executable='rviz2', arguments=['-d', os.path.join(share, 'rviz', 'gazebo.rviz')],
             parameters=[{'use_sim_time': True}], condition=IfCondition(LaunchConfiguration('rviz'))),
        Node(package='linear_gripper', executable='demo_motion.py', output='screen', parameters=[{'use_sim_time': True}],
             condition=IfCondition(LaunchConfiguration('demo'))),
        Node(package='linear_gripper', executable='mimic_joints.py', output='screen', parameters=[{'use_sim_time': True}]),  # the motion links' followers
    ])
