"""DH parameters from a URDF: each revolute joint's axis as a line in the base frame at the zero pose, then the standard
(distal) DH frames built along those lines, and the table printed. MIT License, Copyright ProtoJoint AI.

usage: python3 dh_from_urdf.py robot.urdf joint1 joint2 ... [--markers out.json]
The joints are given in order from the base out; the last one's axis stands for the tool frame's z.
"""
import json
import math
import sys
import xml.etree.ElementTree as ET

import numpy as np


def rot_rpy(r, p, y):
    cr, sr, cp, sp, cy, sy = math.cos(r), math.sin(r), math.cos(p), math.sin(p), math.cos(y), math.sin(y)
    return np.array([[cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr],
                     [sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr],
                     [-sp, cp * sr, cp * cr]])


def frames(urdf):
    """each joint's frame in the base frame at the zero pose, and its axis there"""
    root = ET.parse(urdf).getroot()
    joints = {j.get('name'): j for j in root.findall('joint')}
    by_child = {j.find('child').get('link'): j for j in joints.values()}

    def T_link(link):
        if link not in by_child:
            return np.eye(4)
        j = by_child[link]
        return T_link(j.find('parent').get('link')) @ T_joint(j)

    def T_joint(j):
        o = j.find('origin')
        xyz = [float(v) for v in (o.get('xyz', '0 0 0') if o is not None else '0 0 0').split()]
        rpy = [float(v) for v in (o.get('rpy', '0 0 0') if o is not None else '0 0 0').split()]
        T = np.eye(4)
        T[:3, :3] = rot_rpy(*rpy)
        T[:3, 3] = xyz
        return T

    out = {}
    for name, j in joints.items():
        T = T_link(j.find('parent').get('link')) @ T_joint(j)
        a = j.find('axis')
        ax = np.array([float(v) for v in (a.get('xyz') if a is not None else '1 0 0').split()])
        out[name] = (T[:3, 3], T[:3, :3] @ (ax / np.linalg.norm(ax)), j.get('type'))
    return out


def common_normal(p1, z1, p2, z2, eps=1e-9):
    """the feet of the common normal of lines (p1, z1) and (p2, z2): the point on line 1, the point on line 2, and
    whether the lines are parallel (then the foot on line 1 is p1 itself)"""
    n = np.cross(z1, z2)
    if np.linalg.norm(n) < eps:
        f2 = p2 + np.dot(p1 - p2, z2) * z2
        return p1, f2, True
    d = p2 - p1
    A = np.array([[np.dot(z1, z1), -np.dot(z1, z2)], [np.dot(z1, z2), -np.dot(z2, z2)]])
    b = np.array([np.dot(d, z1), np.dot(d, z2)])
    t, s = np.linalg.solve(A, b)
    return p1 + t * z1, p2 + s * z2, False


def dh(lines):
    """standard DH from axis lines z0 ... zn (joint i turns about z(i-1)): rows (theta, d, a, alpha), the frames'
    origins and x axes, and the common normals drawn"""
    p0, z0 = lines[0]
    rows, normals, offsets = [], [], []
    # frame 0: on the first axis; x0 along the first common normal when there is one, else any perpendicular
    f1, f2, par = common_normal(p0, z0, *lines[1])
    x = f2 - f1
    if np.linalg.norm(x) < 1e-9:
        x = np.cross(z0, lines[1][1])
    if np.linalg.norm(x) < 1e-9:
        x = np.cross(z0, [1, 0, 0]) if abs(z0[0]) < 0.9 else np.cross(z0, [0, 1, 0])
    # frame 0's origin: where the first axis passes nearest the base frame's origin (the foot of the base), so d1 is
    # the height of the first common normal above it
    o0 = p0 + np.dot(-p0, z0) * z0
    o_prev, z_prev, x_prev = o0, z0, x / np.linalg.norm(x)
    origins = [(o_prev, x_prev, z_prev)]
    for i in range(1, len(lines)):
        p, z = lines[i]
        f1, f2, par = common_normal(o_prev, z_prev, p, z)
        v = f2 - f1
        a = float(np.linalg.norm(v))
        if a > 1e-9:
            x = v / a
        else:
            x = np.cross(z_prev, z)
            x = x / np.linalg.norm(x) if np.linalg.norm(x) > 1e-9 else x_prev
        d = float(np.dot(f1 - o_prev, z_prev))
        theta = math.atan2(np.dot(np.cross(x_prev, x), z_prev), np.dot(x_prev, x))
        alpha = math.atan2(np.dot(np.cross(z_prev, z), x), np.dot(z_prev, z))
        rows.append((theta, d, a, alpha))
        normals.append((f1, f2))
        offsets.append((o_prev, f1))
        o_prev, z_prev, x_prev = f2, z, x
        origins.append((o_prev, x_prev, z_prev))
    return rows, origins, normals, offsets


def main():
    argv = sys.argv[1:]
    if '--markers' in argv:
        i = argv.index('--markers'); argv = argv[:i] + argv[i + 2:]
    args = argv
    urdf, names = args[0], args[1:]
    F = frames(urdf)
    lines = []
    print('axis lines in the base frame at the zero pose (mm):')
    for n in names:
        p, z, typ = F[n]
        lines.append((p, z))
        print(f'  {n:14s} {typ:9s} point ({p[0]*1000:8.2f}, {p[1]*1000:8.2f}, {p[2]*1000:8.2f})  direction ({z[0]:+.3f}, {z[1]:+.3f}, {z[2]:+.3f})')
    rows, origins, normals, offsets = dh(lines)
    print('\nstandard DH, one row per joint (theta offset deg, d mm, a mm, alpha deg):')
    print('  i  joint           theta     d        a       alpha')
    for i, (th, d, a, al) in enumerate(rows, 1):
        print(f'  {i}  {names[i-1]:14s} {math.degrees(th):7.2f} {d*1000:8.2f} {a*1000:8.2f} {math.degrees(al):7.2f}')
    if '--markers' in sys.argv:
        out = sys.argv[sys.argv.index('--markers') + 1]
        json.dump({'normals': [[f1.tolist(), f2.tolist()] for f1, f2 in normals],
                   'offsets': [[a.tolist(), b.tolist()] for a, b in offsets],
                   'axes': [[p.tolist(), z.tolist()] for p, z in lines],
                   'frames': [[o.tolist(), x.tolist(), z.tolist()] for o, x, z in origins]}, open(out, 'w'), indent=1)
        print('\nmarkers written to', out)


if __name__ == '__main__':
    main()
