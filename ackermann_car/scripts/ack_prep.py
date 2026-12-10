#!/usr/bin/env python3
"""Make one variant of the rc_car package (an Ackermann car exported by ProtoJoint) for the steering step test.

    python3 ack_prep.py <package folder> <variant> <record.txt>

variant: export      the AckermannSteering as exported (rc_car: steer_p_gain 80, steering_limit 0.477345)
         p<gain>     its <steer_p_gain> set to <gain> (added if it has none), e.g. p1, Gazebo's default, to see the lag
         p<gain>v<rad/s>  and the steering joints' velocity limit set to that, e.g. p100v4
         m<value>    the AckermannSteering as exported, with <min_velocity><value></min_velocity> added (gz-sim issue 2734)
For the measurement only, in every variant (not part of any export):
  - urdf: Gazebo's OdometryPublisher on the model, its true pose on /model/<name>/ground_truth;
  - config/gz_bridge.yaml: that topic bridged to /ground_truth (nav_msgs/Odometry).
Every change is written to the record file. MIT License, Copyright ProtoJoint AI.
"""
import os
import re
import sys

pkg, variant, record = sys.argv[1], sys.argv[2], sys.argv[3]
log = []


def read(p):
    with open(p, 'r', encoding='utf-8') as f:
        return f.read()


def write(p, s):
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        f.write(s)


urdfs = [f for f in os.listdir(os.path.join(pkg, 'urdf')) if f.endswith('.urdf')]
assert len(urdfs) == 1, urdfs
urdf_path = os.path.join(pkg, 'urdf', urdfs[0])
name = urdfs[0][:-5]
u = read(urdf_path)
assert u.count('gz-sim-ackermann-steering-system') == 1
m = re.match(r'^p(\d+(?:\.\d+)?)(?:v(\d+(?:\.\d+)?))?$', variant)
if m and m.group(2):
    # the steering joints' velocity limit set to v<rad/s> instead of the export's
    for j in ('steer_left', 'steer_right'):
        pat = re.compile(r'(<joint name="' + j + r'" type="revolute">.*?<limit [^>]*velocity=")([^"]+)(")', re.S)
        u, n = pat.subn(lambda mm: mm.group(1) + m.group(2) + mm.group(3), u, count=1)
        assert n == 1, j
    log.append(f"{variant}: the steering joints' <limit velocity> set to {m.group(2)} rad/s")
if m and u.count('<steer_p_gain>') == 1:
    u = re.sub(r'<steer_p_gain>[^<]*</steer_p_gain>', f'<steer_p_gain>{m.group(1)}</steer_p_gain>', u)
    log.append(f'{variant}: the AckermannSteering\'s <steer_p_gain> set to {m.group(1)}')
elif m:
    tag = '<steering_limit>'
    assert u.count(tag) == 1 and u.count('<steer_p_gain>') == 0
    u = u.replace(tag, f'<steer_p_gain>{m.group(1)}</steer_p_gain>\n      {tag}')
    log.append(f'{variant}: <steer_p_gain>{m.group(1)}</steer_p_gain> added to the AckermannSteering')
elif variant.startswith('m'):
    float(variant[1:])
    tag = '<wheel_base>'
    assert u.count(tag) == 1
    u = u.replace(tag, f'<min_velocity>{variant[1:]}</min_velocity>'+chr(10)+'      '+tag)
    log.append(f'{variant}: <min_velocity>{variant[1:]}</min_velocity> added to the AckermannSteering')
else:
    assert variant == 'export', variant
    log.append('export: the AckermannSteering as exported')

gt = '\n'.join([
    '  <!-- added for the measurement, not part of the export: the model\'s true pose in Gazebo -->',
    '  <gazebo>',
    '    <plugin filename="gz-sim-odometry-publisher-system" name="gz::sim::systems::OdometryPublisher">',
    '      <odom_frame>world</odom_frame>',
    '      <robot_base_frame>ground_truth</robot_base_frame>',
    f'      <odom_topic>/model/{name}/ground_truth</odom_topic>',
    f'      <tf_topic>/model/{name}/ground_truth_tf</tf_topic>',
    '      <odom_publish_frequency>50</odom_publish_frequency>',
    '      <dimensions>3</dimensions>',
    '    </plugin>',
    '  </gazebo>', ''])
assert u.count('</robot>') == 1
u = u.replace('</robot>', gt + '</robot>')
write(urdf_path, u)
log.append(f'urdf {urdfs[0]}: OdometryPublisher added (true pose on /model/{name}/ground_truth)')

bp = os.path.join(pkg, 'config', 'gz_bridge.yaml')
b = read(bp)
b += '\n'.join([
    '- ros_topic_name: "/ground_truth"',
    f'  gz_topic_name: "/model/{name}/ground_truth"',
    '  ros_type_name: "nav_msgs/msg/Odometry"',
    '  gz_type_name: "gz.msgs.Odometry"',
    '  direction: GZ_TO_ROS', ''])
write(bp, b)
log.append('config/gz_bridge.yaml: /ground_truth bridged')
print('NAME ' + name)
with open(record, 'a', encoding='utf-8') as f:
    f.write(f'[{variant}]\n' + ''.join('  ' + x + '\n' for x in log))
print('\n'.join(log))
