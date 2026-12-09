#!/usr/bin/env python3
"""desk_arm moving in Gazebo: ros2 launch desk_arm gazebo.launch.py demo:=true

Every joint swings within its limits, each a little after the one before, eased in from the zero pose, no link coming within 10 mm of the ground.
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
    ('shoulder_lift', '/shoulder_lift/cmd_pos', 0.0, 0.653901921414),
    ('elbow_flex', '/elbow_flex/cmd_pos', 0.183909915398, 0.572164181237),
    ('wrist_flex', '/wrist_flex/cmd_pos', -0.0204344350442, 0.604859277308),
    ('wrist_roll', '/wrist_roll/cmd_pos', 0.0, 2.23402144255),
    ('gripper', '/gripper/cmd_pos', 0.200425464685, 0.160340371748),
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
