#!/usr/bin/env python3
"""linear_gripper's motion links in Gazebo: each follower joint held where its leader's position puts it.

Gazebo Harmonic applies the URDF's <mimic> only with its bullet-featherstone physics engine, and the package's world runs
DART, Gazebo's default, which leaves it out; so each follower has a position servo of its own (the package URDF's <gazebo>
plugins) and this node commands it: the leader's position from /joint_states, times the multiplier, plus the offset.
ros2 launch linear_gripper gazebo.launch.py starts it; command the leaders only.
"""
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from sensor_msgs.msg import JointState
from std_msgs.msg import Float64

# follower, its command topic, leader, multiplier, offset (rad or m)
FOLLOWERS = [
    ('right_slide', '/right_slide/cmd_pos', 'left_slide', 1.0, 0.0),
]


RATE = 100.0  # Hz: the followers' commands (Gazebo may publish the joint states at every step)


class Mimic(Node):
    def __init__(self):
        super().__init__('mimic_joints')
        self.pubs = {f: self.create_publisher(Float64, topic, 10) for f, topic, _, _, _ in FOLLOWERS}
        self.pos = {}
        self.create_subscription(JointState, '/joint_states', self.on_states, 10)
        self.create_timer(1.0 / RATE, self.step)

    def on_states(self, msg):
        self.pos.update(zip(msg.name, msg.position))

    def step(self):
        for follower, _, leader, multiplier, offset in FOLLOWERS:
            if leader in self.pos:
                self.pubs[follower].publish(Float64(data=multiplier * self.pos[leader] + offset))


def main():
    rclpy.init()
    try:
        rclpy.spin(Mimic())
    except (KeyboardInterrupt, ExternalShutdownException):  # the launch stopped
        pass


if __name__ == '__main__':
    main()
