#!/usr/bin/env python3
"""small_arm moving in Gazebo: ros2 launch small_arm gazebo.launch.py demo:=true

Every joint swings within its limits, each a little after the one before, eased in from the zero pose.
The commands reach Gazebo's position servos through ros_gz_bridge (config/gz_bridge.yaml); the clock is Gazebo's.
"""
import math

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_msgs.msg import Float64

# joint, command topic, center and swing (half its width), in radians or meters
JOINTS = [
    ('shoulder_pan', '/shoulder_pan/cmd_pos', 0.0, 2.09439510239),
    ('shoulder_lift', '/shoulder_lift/cmd_pos', 0.785398163397, 1.0471975512),
]
PERIOD = 8.0  # s: a swing out and back
EASE = 3.0  # s: from the zero pose to the swing


class Demo(Node):
    def __init__(self):
        super().__init__('demo_motion')
        self.joints = [(self.create_publisher(Float64, topic, 10), center, swing) for _, topic, center, swing in JOINTS]
        self.start = None
        self.create_timer(0.02, self.step)

    def step(self):
        now = self.get_clock().now().nanoseconds * 1e-9
        if now <= 0.0:  # no clock from Gazebo yet
            return
        if self.start is None:
            self.start = now
        t = now - self.start
        e = min(1.0, t / EASE)
        e = e * e * (3 - 2 * e)
        n = max(1, len(self.joints))
        for i, (pub, center, swing) in enumerate(self.joints):
            pub.publish(Float64(data=e * (center + swing * math.sin(2 * math.pi * (t / PERIOD + i / n)))))


def main():
    rclpy.init()
    try:
        rclpy.spin(Demo())
    except (KeyboardInterrupt, ExternalShutdownException):  # the launch stopped
        pass


if __name__ == '__main__':
    main()
