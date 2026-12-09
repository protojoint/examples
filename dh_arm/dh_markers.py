"""Publish the DH construction as RViz markers: each joint axis as a long thin line, each common normal (a) as a thick
green segment, each offset along an axis (d) as a thick yellow one, and each DH frame's x (red) and z (blue). MIT License, Copyright ProtoJoint AI.

usage: python3 dh_markers.py markers.json base_link
"""
import json
import sys

import rclpy
from geometry_msgs.msg import Point
from rclpy.node import Node
from visualization_msgs.msg import Marker, MarkerArray


def pt(v):
    return Point(x=float(v[0]), y=float(v[1]), z=float(v[2]))


class DHMarkers(Node):
    def __init__(self, path, frame):
        super().__init__('dh_markers')
        self.data, self.frame = json.load(open(path)), frame
        self.pub = self.create_publisher(MarkerArray, 'dh_markers', 1)
        self.create_timer(0.5, self.tick)

    def line(self, i, ns, a, b, width, rgb):
        m = Marker(type=Marker.LINE_LIST, action=Marker.ADD, ns=ns, id=i)
        m.header.frame_id = self.frame
        m.scale.x = width
        m.color.r, m.color.g, m.color.b, m.color.a = (*rgb, 1.0)
        m.points = [pt(a), pt(b)]
        m.pose.orientation.w = 1.0
        return m

    def tick(self):
        arr, k = MarkerArray(), 0
        for p, z in self.data['axes']:
            a = [p[j] - 0.12 * z[j] for j in range(3)]
            b = [p[j] + 0.12 * z[j] for j in range(3)]
            arr.markers.append(self.line(k, 'axes', a, b, 0.0015, (0.55, 0.6, 0.65))); k += 1
        for f1, f2 in self.data['normals']:
            arr.markers.append(self.line(k, 'normals', f1, f2, 0.005, (0.2, 0.95, 0.35))); k += 1
        for f0, f1 in self.data.get('offsets', []):
            arr.markers.append(self.line(k, 'offsets', f0, f1, 0.005, (0.98, 0.85, 0.15))); k += 1
        for o, x, z in self.data['frames']:
            arr.markers.append(self.line(k, 'dh_x', o, [o[j] + 0.03 * x[j] for j in range(3)], 0.003, (0.9, 0.2, 0.2))); k += 1
            arr.markers.append(self.line(k, 'dh_z', o, [o[j] + 0.03 * z[j] for j in range(3)], 0.003, (0.25, 0.45, 0.95))); k += 1
        self.pub.publish(arr)


def main():
    rclpy.init()
    rclpy.spin(DHMarkers(sys.argv[1], sys.argv[2]))


if __name__ == '__main__':
    main()
