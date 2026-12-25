import time
import json
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from std_msgs.msg import Float64
from rosgraph_msgs.msg import Clock

rclpy.init()
n = Node('gripper_local_check')
latest = {}
count = 0
clock_ticks = 0
def clock_receive(msg):
    global clock_ticks
    clock_ticks += 1
n.create_subscription(Clock, '/clock', clock_receive, 10)
def receive(msg):
    global count
    latest.update(zip(msg.name, msg.position))
    count += 1
n.create_subscription(JointState, '/joint_states', receive, 10)
pub = n.create_publisher(Float64, '/left_slide/cmd_pos', 10)
try:
    ready_until = time.monotonic() + 45
    while time.monotonic() < ready_until:
        rclpy.spin_once(n, timeout_sec=0.1)
        if clock_ticks >= 2 and all(j in latest for j in ('left_slide', 'right_slide')):
            break
    else:
        raise SystemExit('clock or joint feedback not ready')
    print(json.dumps({'ready': True, 'clock_ticks': clock_ticks, 'feedback_count': count}), flush=True)
    for target in (0.0, 0.012, 0.0):
        end = time.monotonic() + 12
        good = 0
        last_count = count
        while time.monotonic() < end:
            pub.publish(Float64(data=target))
            rclpy.spin_once(n, timeout_sec=0.1)
            if count != last_count:
                last_count = count
                if all(abs(latest.get(j, 1) - target) < 0.0005 for j in ('left_slide', 'right_slide')):
                    good += 1
                else:
                    good = 0
                if good >= 5:
                    break
        print(json.dumps({'target_m': target, 'left_m': latest.get('left_slide'), 'right_m': latest.get('right_slide'), 'feedback_count': count, 'stable_samples': good}), flush=True)
        if good < 5:
            raise SystemExit('feedback did not converge')
finally:
    n.destroy_node()
    rclpy.shutdown()
