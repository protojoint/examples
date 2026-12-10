#!/usr/bin/env python3
"""Drive an Ackermann car through a script of commands and log what it is told, how it steers and how it turns.

    python3 ack_log.py <out.csv> <wheelbase m> <kingpin width m> <steering_limit rad> <script>

script: segments "seconds:speed:turn" joined by commas, e.g. "3:0.5:0,6:0.5:0.595,4:0.5:0,2:0:0".
On Gazebo's clock, once /odom, /ground_truth and /joint_states answer: 2 s standing, then the segments, sending a Twist
on /cmd_vel every 20 ms. Every 20 ms a row: the time, the command, the steering angles AckermannSteering aims at for it
(its own formulas, gz-sim8), the steering joints' angles, the curvature they make (bicycle model, from each front wheel),
the true and the odometry's speed and yaw rate, and both yaws. MIT License, Copyright ProtoJoint AI.
"""
import csv
import math
import sys

import rclpy
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from rclpy.node import Node
from rclpy.parameter import Parameter
from sensor_msgs.msg import JointState

OUT, L, K, LIM = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
SEGS = [tuple(float(x) for x in s.split(':')) for s in sys.argv[5].split(',') if s]
STAND0 = 2.0


def targets(v, w):
    """AckermannSteering's aim for a Twist (gz-sim8 UpdateVelocity): turning radius v/w, at least wheel_base /
    sin(steering_limit); center angle atan(L/R); left atan(L/(R - k/2)), right atan(L/(R + k/2))"""
    rmin = L / math.sin(LIM)
    if abs(w) < 0.001:
        r = 1e9
    elif v == 0:
        r = math.copysign(rmin, w)
    else:
        r = v / w
        if abs(r) < rmin:
            r = math.copysign(rmin, r)
    return math.atan(L / r), math.atan(L / (r - K / 2)), math.atan(L / (r + K / 2))


def curvature(l, r):
    """the path's curvature (1/m) at the rear axle's middle, from each front wheel's angle (bicycle model), averaged"""
    kl = math.tan(l) / (L + K / 2 * math.tan(l))
    kr = math.tan(r) / (L - K / 2 * math.tan(r))
    return 0.5 * (kl + kr)


def yaw_of(q):
    return math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z))


class Unwrap:
    def __init__(self):
        self.prev = None
        self.turns = 0.0
        self.first = None

    def __call__(self, a):
        if self.prev is not None:
            d = a - self.prev
            if d > math.pi:
                self.turns -= 2 * math.pi
            elif d < -math.pi:
                self.turns += 2 * math.pi
        self.prev = a
        v = a + self.turns
        if self.first is None:
            self.first = v
        return v - self.first


class Drive(Node):
    def __init__(self):
        super().__init__('ack_log', parameter_overrides=[Parameter('use_sim_time', Parameter.Type.BOOL, True)])
        self.pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.odom = self.gt = self.js = None
        self.create_subscription(Odometry, '/odom', lambda m: setattr(self, 'odom', m), 50)
        self.create_subscription(Odometry, '/ground_truth', lambda m: setattr(self, 'gt', m), 50)
        self.create_subscription(JointState, '/joint_states', lambda m: setattr(self, 'js', m), 50)
        self.uo, self.ug = Unwrap(), Unwrap()
        self.t0 = None
        self.rows = []
        self.done = False
        self.end = sum(s[0] for s in SEGS)
        self.create_timer(0.02, self.tick)

    def command(self, t):
        a = 0.0
        for d, v, w in SEGS:
            if a <= t < a + d:
                return v, w
            a += d
        return 0.0, 0.0

    def tick(self):
        if self.odom is None or self.gt is None or self.js is None:
            return
        now = self.get_clock().now().nanoseconds * 1e-9
        if self.t0 is None:
            self.t0 = now + STAND0
            self.get_logger().info('odom, ground truth and joint states answer; script in %.1f s' % STAND0)
        t = now - self.t0
        v, w = self.command(t) if t >= 0 else (0.0, 0.0)
        tw = Twist()
        tw.linear.x, tw.angular.z = v, w
        self.pub.publish(tw)
        js = dict(zip(self.js.name, self.js.position))
        sl, sr = js.get('steer_left', float('nan')), js.get('steer_right', float('nan'))
        ac, al, ar = targets(v, w)
        o, g = self.odom, self.gt
        gv = math.hypot(g.twist.twist.linear.x, g.twist.twist.linear.y)
        self.rows.append([round(t, 3), v, w, ac, al, ar, sl, sr, curvature(sl, sr),
                          gv, g.twist.twist.angular.z, o.twist.twist.linear.x, o.twist.twist.angular.z,
                          self.ug(yaw_of(g.pose.pose.orientation)), self.uo(yaw_of(o.pose.pose.orientation)),
                          g.pose.pose.position.x, g.pose.pose.position.y, o.pose.pose.position.x, o.pose.pose.position.y])
        if t >= self.end:
            self.done = True


def main():
    rclpy.init()
    n = Drive()
    while rclpy.ok() and not n.done:
        rclpy.spin_once(n, timeout_sec=0.1)
    stop = Twist()
    for _ in range(5):
        n.pub.publish(stop)
    head = ['t', 'cmd_v', 'cmd_wz', 'aim_center', 'aim_left', 'aim_right', 'steer_left', 'steer_right', 'curvature',
            'true_v', 'true_wz', 'odom_v', 'odom_wz', 'true_yaw', 'odom_yaw', 'true_x', 'true_y', 'odom_x', 'odom_y']
    with open(OUT, 'w', newline='\n') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(head)
        w.writerows(n.rows)
    print('ROWS %d, t %.2f s' % (len(n.rows), n.rows[-1][0]))
    n.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
