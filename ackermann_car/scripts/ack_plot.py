#!/usr/bin/env python3
"""The steering step test's numbers and curves, with the start of the 0.3 rad step drawn close.   python3 ack_plot.py <out folder> [variants]  -> steer.png, steer.svg, path.png, summary.txt

Script (ack.sh's default): 0-3 s straight at 0.5 m/s; 3-9 s a turn asking for a 0.3 rad steering angle (0.5948 rad/s);
9-13 s straight again; 13-19 s a turn of 3 rad/s, more than it can make (full lock); 19-22 s stopped.
The steering angle shown is the bicycle model's: atan(wheelbase x curvature), the curvature from both front wheels' joint
angles. MIT License, Copyright ProtoJoint AI."""
import csv
import math
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

OUT = sys.argv[1]
VARS = (sys.argv[2] if len(sys.argv) > 2 else 'export p1').split()
VLIM = 2.0   # the steering joints' velocity limit in the URDF, rad/s
L = 0.26
INK, INK2, MUTED, GRID, BASE, SURF = '#0b0b0b', '#52514e', '#898781', '#e1e0d9', '#c3c2b7', '#fcfcfb'
COLOR = {'export': '#8a3ffc', 'p1': '#eb6834', 'p10': '#2a78d6', 'p100': '#1f9d55'}


def load(v):
    with open(os.path.join(OUT, 'run_%s.csv' % v)) as f:
        rows = [{k: float(x) for k, x in r.items()} for r in csv.DictReader(f)]
    for r in rows:
        r['delta'] = math.atan(L * r['curvature'])
        r['aim_wz'] = r['cmd_v'] * math.tan(r['aim_center']) / L
    return [r for r in rows if r['t'] >= -1]


def cross(rows, key, t0, t1, frac, start, end):
    """the first time after t0 (and before t1) that key has gone frac of the way from start to end"""
    goal = start + frac * (end - start)
    for r in rows:
        if t0 <= r['t'] < t1 and (r[key] - goal) * (1 if end > start else -1) >= 0:
            return r['t'] - t0
    return float('nan')


def mean(rows, key, t0, t1):
    xs = [r[key] for r in rows if t0 <= r['t'] < t1]
    return sum(xs) / len(xs)


lines = []
runs = {v: load(v) for v in VARS}
for v, rows in runs.items():
    aim = mean(rows, 'aim_center', 4, 9)
    d_end = mean(rows, 'delta', 8, 9)
    w_end = mean(rows, 'true_wz', 8, 9)
    lines.append('[%s]' % v)
    lines.append('step 0.3 rad: aim %.4f rad; steering 63%% at %.2f s, 90%% at %.2f s, 95%% at %.2f s; at 6 s (t 9) %.4f rad (%.0f%%)' % (
        aim, cross(rows, 'delta', 3, 9, 0.632, 0, aim), cross(rows, 'delta', 3, 9, 0.9, 0, aim), cross(rows, 'delta', 3, 9, 0.95, 0, aim), d_end, 100 * d_end / aim))
    aw = 0.5 * math.tan(aim) / L
    lines.append('  yaw rate asked %.4f rad/s; true 63%% at %.2f s, 90%% at %.2f s; t 8-9 true %.4f, odom %.4f, bicycle v*tan(delta)/L %.4f (true v %.4f)' % (
        aw, cross(rows, 'true_wz', 3, 9, 0.632, 0, aw), cross(rows, 'true_wz', 3, 9, 0.9, 0, aw), w_end, mean(rows, 'odom_wz', 8, 9),
        mean(rows, 'true_v', 8, 9) * math.tan(d_end) / L, mean(rows, 'true_v', 8, 9)))
    d9 = mean(rows, 'delta', 8.9, 9.0)
    lines.append('  back to straight from %.4f: 90%% of the way at %.2f s; t 12-13 steering %.4f rad' % (d9, cross(rows, 'delta', 9, 13, 0.9, d9, 0), mean(rows, 'delta', 12, 13)))
    lines.append('full lock (3 rad/s asked): aim center %.4f left %.4f right %.4f rad; t 17-19 joints left %.4f right %.4f, bicycle angle %.4f rad; true v %.4f, true yaw rate %.4f, radius v/w %.3f m; odom yaw rate %.4f' % (
        mean(rows, 'aim_center', 14, 19), mean(rows, 'aim_left', 14, 19), mean(rows, 'aim_right', 14, 19), mean(rows, 'steer_left', 17, 19), mean(rows, 'steer_right', 17, 19),
        mean(rows, 'delta', 17, 19), mean(rows, 'true_v', 17, 19), mean(rows, 'true_wz', 17, 19), mean(rows, 'true_v', 17, 19) / mean(rows, 'true_wz', 17, 19), mean(rows, 'odom_wz', 17, 19)))
    lines.append('  full lock reached 90%% at %.2f s; max left joint %.4f rad' % (cross(rows, 'delta', 13, 19, 0.9, mean(rows, 'delta', 12.5, 13), mean(rows, 'delta', 17, 19)), max(r['steer_left'] for r in rows)))
    last = rows[-1]
    lines.append('end: true yaw %.1f deg, odom yaw %.1f deg; true (%.3f, %.3f) odom (%.3f, %.3f) m' % (
        math.degrees(last['true_yaw']), math.degrees(last['odom_yaw']), last['true_x'], last['true_y'], last['odom_x'], last['odom_y']))
txt = '\n'.join(lines)
print(txt)
with open(os.path.join(OUT, 'summary.txt'), 'w') as f:
    f.write(txt + '\n')

plt.rcParams.update({'font.size': 11, 'axes.edgecolor': BASE, 'axes.labelcolor': INK2, 'xtick.color': MUTED, 'ytick.color': MUTED,
                     'axes.facecolor': SURF, 'figure.facecolor': SURF, 'savefig.facecolor': SURF, 'axes.titlecolor': INK})
fig = plt.figure(figsize=(10, 12.6))
gs = fig.add_gridspec(3, 1, hspace=0.38)
a = fig.add_subplot(gs[0])
b = fig.add_subplot(gs[1], sharex=a)
z = fig.add_subplot(gs[2])
ref = runs[VARS[0]]
a.plot([r['t'] for r in ref], [r['aim_center'] for r in ref], color=INK, lw=1.4, ls=(0, (4, 3)), label='angle the command asks for')
b.plot([r['t'] for r in ref], [r['aim_wz'] for r in ref], color=INK, lw=1.4, ls=(0, (4, 3)), label='yaw rate the command asks for')
NAMES = {'export': 'as exported: steer_p_gain 80, steering_limit 0.477', 'p1': "steer_p_gain 1, Gazebo's default", 'p10': 'steer_p_gain 10', 'p100': 'steer_p_gain 100'}
for v, rows in runs.items():
    a.plot([r['t'] for r in rows], [r['delta'] for r in rows], color=COLOR.get(v, MUTED), lw=2, label=NAMES.get(v, v))
    b.plot([r['t'] for r in rows], [r['true_wz'] for r in rows], color=COLOR.get(v, MUTED), lw=2, label=NAMES.get(v, v))
for ax in (a, b):
    ax.grid(color=GRID, lw=0.8)
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    for t0, t1 in ((3, 9), (13, 19)):
        ax.axvspan(t0, t1, color=GRID, alpha=0.35, lw=0)
a.set_title('Steering angle (bicycle model, from both front wheels)', loc='left', fontsize=12)
a.set_ylabel('rad')
b.set_title('Yaw rate: Gazebo\'s true one', loc='left', fontsize=12)
b.set_ylabel('rad/s')
b.set_xlabel('Time (s); shaded: turning asked for, 0.3 rad then full lock, at 0.5 m/s')

# the start of the 0.3 rad step, close: where a steering joint turns at its velocity limit (saturated) and where it closes
# the rest of the way at the gain times its error (exponential)
Z0, Z1 = 2.95, 3.7
z.plot([r['t'] for r in ref if Z0 <= r['t'] <= Z1], [r['aim_center'] for r in ref if Z0 <= r['t'] <= Z1], color=INK, lw=1.4, ls=(0, (4, 3)), label='angle the command asks for')
sat_lines = []
for v, rows in runs.items():
    zs = [r for r in rows if Z0 <= r['t'] <= Z1]
    z.plot([r['t'] for r in zs], [r['delta'] for r in zs], color=COLOR.get(v, MUTED), lw=2, marker='o', ms=2.5, label=NAMES.get(v, v))
    sat = [a0['t'] for a0, b0 in zip(rows, rows[1:]) if 3 <= a0['t'] < 4 and max(abs(b0[k] - a0[k]) for k in ('steer_left', 'steer_right')) / (b0['t'] - a0['t']) > 0.95 * VLIM]
    peak = max(max(abs(b0[k] - a0[k]) for k in ('steer_left', 'steer_right')) / (b0['t'] - a0['t']) for a0, b0 in zip(rows, rows[1:]) if 3 <= a0['t'] < 4)
    sat_lines.append('%s: peak steering joint speed in the first second of the step %.3f rad/s; at the limit (>%.2f) in the log rows from %s to %s s after the step' % (
        v, peak, 0.95 * VLIM, '%.2f' % (sat[0] - 3) if sat else '-', '%.2f' % (sat[-1] - 3 + 0.02) if sat else '-'))
    if v == 'export' and sat:
        z.axvspan(3.0, sat[-1] + 0.02, color=COLOR['export'], alpha=0.10, lw=0)
        z.annotate('steer_p_gain 80: joints at their\nvelocity limit, 2 rad/s (a ramp)', xy=(3.07, 0.135), xytext=(3.17, 0.10), fontsize=9.5, color=INK2, arrowprops={'arrowstyle': '-', 'color': MUTED, 'lw': 0.8})
        z.annotate('then exponential:\ntime constant 1/80 s', xy=(3.165, 0.296), xytext=(3.25, 0.215), fontsize=9.5, color=INK2,
                   arrowprops={'arrowstyle': '-', 'color': MUTED, 'lw': 0.8})
    if v == 'p1':
        z.annotate('steer_p_gain 1: exponential from the start,\ntime constant 1 s; joints at most %.2f rad/s' % peak, xy=(3.45, 0.118), xytext=(3.43, 0.025), fontsize=9.5, color=INK2,
                   arrowprops={'arrowstyle': '-', 'color': MUTED, 'lw': 0.8})
print('\n'.join(sat_lines))
with open(os.path.join(OUT, 'summary.txt'), 'a') as f:
    f.write('\n'.join(sat_lines) + '\n')
z.grid(color=GRID, lw=0.8)
for s_ in ('top', 'right'):
    z.spines[s_].set_visible(False)
z.set_xlim(Z0, Z1)
h_, l_ = a.get_legend_handles_labels()
fig.legend(h_, l_, frameon=False, loc='upper center', ncol=3, fontsize=10, bbox_to_anchor=(0.5, 0.955))
fig.subplots_adjust(top=0.875)
z.set_title('The first 0.7 s of the 0.3 rad step, close', loc='left', fontsize=12)
z.set_ylabel('rad')
z.set_xlabel('Time (s); dots: the 20 ms log')
fig.savefig(os.path.join(OUT, 'steer.png'), dpi=130, bbox_inches='tight')
fig.savefig(os.path.join(OUT, 'steer.svg'), bbox_inches='tight')

# the paths from above, 0 to 13 s (straight, the 0.3 rad turn, straight again): each run's true path, moved so it starts at
# the origin heading +x, and the path the commands would make if the wheels steered at once (the bicycle model at the
# commanded speed and the angle aimed at)
T_END = 13.0
fig2, c = plt.subplots(figsize=(8, 7.2))


def placed(rows, kx, ky, kyaw):
    r0 = next(r for r in rows if r['t'] >= 0)
    x0, y0 = r0[kx], r0[ky]
    a0 = next(r for r in rows if r['t'] >= 0)
    # the heading at the start: from the first meter or so of straight driving
    r1 = next(r for r in rows if r['t'] >= 2.0)
    h = math.atan2(r1[ky] - y0, r1[kx] - x0)
    ch, sh = math.cos(-h), math.sin(-h)
    pts = [((r[kx] - x0) * ch - (r[ky] - y0) * sh, (r[kx] - x0) * sh + (r[ky] - y0) * ch) for r in rows if 0 <= r['t'] <= T_END]
    return pts


x = y = yaw = 0.0
ideal = [(0.0, 0.0)]
prev = None
for r in ref:
    if r['t'] < 0 or r['t'] > T_END:
        continue
    if prev is not None:
        dt = r['t'] - prev['t']
        yaw += prev['cmd_v'] * math.tan(prev['aim_center']) / L * dt
        x += prev['cmd_v'] * math.cos(yaw) * dt
        y += prev['cmd_v'] * math.sin(yaw) * dt
        ideal.append((x, y))
    prev = r
c.plot([p[0] for p in ideal], [p[1] for p in ideal], color=INK, lw=1.4, ls=(0, (4, 3)), label='steering at once (the commands, bicycle model)')
ends = []
for v, rows in runs.items():
    pts = placed(rows, 'true_x', 'true_y', 'true_yaw')
    c.plot([p[0] for p in pts], [p[1] for p in pts], color=COLOR.get(v, MUTED), lw=2, label=NAMES.get(v, v))
    ends.append('%s: end of 13 s at (%.3f, %.3f) m' % (v, pts[-1][0], pts[-1][1]))
ends.append('steering at once: end of 13 s at (%.3f, %.3f) m' % ideal[-1])
print('\n'.join(ends))
with open(os.path.join(OUT, 'summary.txt'), 'a') as f:
    f.write('\n'.join(ends) + '\n')
c.set_aspect('equal')
c.set_ylim(-0.1, 2.45)
c.grid(color=GRID, lw=0.8)
for s in ('top', 'right'):
    c.spines[s].set_visible(False)
c.legend(frameon=False, loc='upper left', fontsize=10)
c.set_title('Paths from above, 0 to 13 s: straight, a 0.3 rad turn for 6 s, straight', loc='left', fontsize=12)
c.set_xlabel('m, from the start, along the first heading')
c.set_ylabel('m, to the left')
fig2.savefig(os.path.join(OUT, 'path.png'), dpi=130, bbox_inches='tight')
fig2.savefig(os.path.join(OUT, 'path.svg'), bbox_inches='tight')
