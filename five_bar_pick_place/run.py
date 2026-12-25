"""Local diagnostic. Motor targets only; passive joints integrate in MuJoCo."""
from pathlib import Path
import json, copy
import xml.etree.ElementTree as ET
import mujoco as mj
import numpy as np

root = Path(__file__).resolve().parent
src = root / 'robot'
out = root / 'runs'
out.mkdir(exist_ok=False)
xml = ET.parse(src / 'five_bar_loader.xml').getroot()
opt = ET.SubElement(xml, 'option', timestep='.0002', integrator='implicitfast')
act = xml.find('actuator')
left = act.find('position')
for k,v in {'kp':'2','kv':'.02','forcerange':'-.05 .05'}.items(): left.set(k,v)
ET.SubElement(act,'position',name='right_control',joint='right_motor',kp='2',kv='.02',
              ctrlrange='-1.5 1.5',forcerange='-.05 .05')
world = xml.find('worldbody')
for name,x in [('feed',-.035),('fixture',.035)]:
    ET.SubElement(world,'geom',name=name,type='box',pos=f'{x} 0 .111',size='.013 .015 .006')
part = ET.SubElement(world,'body',name='part',pos='-.035 0 .121')
ET.SubElement(part,'freejoint',name='part_free')
ET.SubElement(part,'geom',name='part_geom',type='box',size='.005 .005 .004',mass='.01')
ET.SubElement(xml.find('equality'),'weld',name='ideal_grip',body1='left_coupler',body2='part',active='false')
assets = {'meshes/'+p.name:p.read_bytes() for p in (src/'meshes').glob('*.stl')}
plan = np.load(root/'motor-plan.npy',allow_pickle=False)
assert plan.shape == (801,2) and np.isfinite(plan).all() and np.max(np.abs(plan)) <= 1.5
def ident(m,t,n):
    i=mj.mj_name2id(m,t,n)
    if i<0: raise ValueError(n)
    return i
def run(label, loaded, closed):
    model_xml=copy.deepcopy(xml)
    if not loaded:
        wb=model_xml.find('worldbody')
        wb.remove(wb.find("./body[@name='part']"))
        eqs=model_xml.find('equality')
        eqs.remove(eqs.find("./weld[@name='ideal_grip']"))
    m=mj.MjModel.from_xml_string(ET.tostring(model_xml,encoding='unicode'),assets)
    eq=lambda n:ident(m,mj.mjtObj.mjOBJ_EQUALITY,n)
    body=lambda n:ident(m,mj.mjtObj.mjOBJ_BODY,n)
    pin,tool=eq('tip_pin'),body('left_coupler')
    grip,obj=(eq('ideal_grip'),body('part')) if loaded else (-1,-1)
    m.eq_active0[pin]=int(closed)
    for j in range(m.njnt):
        if m.jnt_type[j]==mj.mjtJoint.mjJNT_HINGE:
            m.dof_damping[int(m.jnt_dofadr[j])]=.005
    for g in range(m.ngeom):
        if m.geom_type[g]==mj.mjtGeom.mjGEOM_MESH:
            m.geom_contype[g]=m.geom_conaffinity[g]=0
    d=mj.MjData(m)
    mj.mj_forward(m,d)
    qids=[int(m.jnt_qposadr[ident(m,mj.mjtObj.mjOBJ_JOINT,n)]) for n in
          ('left_motor','right_motor','left_elbow','right_elbow')]
    def pins():
        a,b=int(m.eq_obj1id[pin]),int(m.eq_obj2id[pin])
        return (d.xpos[a]+d.xmat[a].reshape(3,3) @ m.eq_data[pin,:3],
                d.xpos[b]+d.xmat[b].reshape(3,3) @ m.eq_data[pin,3:6])
    record={'stage':label,'closed':closed,'loaded':loaded,'max_gap_m':0.,'first_anomaly':None,
            'attached':False,'released':False,'samples':[]}
    ranges=np.zeros((4,2))
    a0,b0=pins()
    home=(a0+b0)/2
    goals=[home,[-.035,0,.125],[-.035,0,.125],[-.035,0,.155],
           [.035,0,.155],[.035,0,.125],[.035,0,.125],[.035,0,.155],home]
    for k in range(int(32/m.opt.timestep)):
        phase=min(d.time/4,7.999999)
        seg=int(phase); u=min(1.,(phase-seg)*4/3)
        u=u*u*(3-2*u)
        ix=seg*100+u*100; lo=min(int(ix),len(plan)-2); f=ix-lo
        d.ctrl[:]=(1-f)*plan[lo]+f*plan[lo+1]
        mj.mj_step(m,d)
        a,b=pins()
        gap=float(np.linalg.norm(a-b))
        record['max_gap_m']=max(record['max_gap_m'],gap)
        vals=d.qpos[qids]
        ranges[:,0]=np.minimum(ranges[:,0],vals); ranges[:,1]=np.maximum(ranges[:,1],vals)
        bad=None
        if not np.isfinite(d.qpos).all() or not np.isfinite(d.qvel).all(): bad='nonfinite'
        elif d.warning[int(mj.mjtWarning.mjWARN_BADQACC)].number: bad='BADQACC'
        elif np.max(np.abs(d.qvel))>20: bad='velocity exceeds 20'
        elif np.max(np.abs(vals))>1.5: bad='joint limit'
        elif closed and gap>.0005: bad='pin gap exceeds 0.5 mm'
        elif closed and (k+1)%20000==0 and np.linalg.norm((a+b)/2-goals[min((k+1)//20000,8)])>.003:
            bad='waypoint tracking exceeds 3 mm'
        if bad:
            record['first_anomaly']={'reason':bad,'time_s':float(d.time),'gap_m':gap}
            rows=[]
            for j in range(m.njnt):
                typ=int(m.jnt_type[j]); adr=int(m.jnt_dofadr[j])
                name=mj.mj_id2name(m,mj.mjtObj.mjOBJ_JOINT,j)
                n=6 if typ==int(mj.mjtJoint.mjJNT_FREE) else 3 if typ==int(mj.mjtJoint.mjJNT_BALL) else 1
                units=(['m/s']*3+['rad/s']*3 if n==6 else ['rad/s']*n if typ!=int(mj.mjtJoint.mjJNT_SLIDE) else ['m/s'])
                rows.append({'joint':name,'velocity':d.qvel[adr:adr+n].tolist(),'units':units})
            record['velocity_at_stop']=rows
            record['tool_at_stop_m']=((a+b)/2).tolist()
            record['waypoint_goal_m']=np.asarray(goals[min((k+1)//20000,8)]).tolist()
            record['qpos_at_stop']=d.qpos.tolist()
            record['motor_target_rad']=d.ctrl.tolist()

            record['control_at_stop']=d.ctrl.tolist()
            np.savez(out/(label+'-stop.npz'),qpos=d.qpos,qvel=d.qvel,qacc=d.qacc,ctrl=d.ctrl,time=d.time)

            break
        if loaded and seg==1 and not record['attached'] and np.linalg.norm((a+b)/2-d.xpos[obj])<.009:
            rot=d.xmat[tool].reshape(3,3)
            m.eq_data[grip,3:6]=rot.T @ (d.xpos[obj]-d.xpos[tool])
            quat=np.empty(4); mj.mju_mat2Quat(quat,(rot.T @ d.xmat[obj].reshape(3,3)).flatten())
            m.eq_data[grip,6:10]=quat; d.eq_active[grip]=1; record['attached']=True
        if loaded and seg==5 and d.eq_active[grip] and np.linalg.norm(d.xpos[obj]-[.035,0,.121])<.003:
            d.eq_active[grip]=0; record['released']=True
        if k%int(1/m.opt.timestep)==0:
            record['samples'].append({'time_s':float(d.time),'gap_m':gap,'tool':((a+b)/2).tolist(),
                                      'part':d.xpos[obj].tolist() if loaded else None})
    record['joint_ranges_rad']=ranges.tolist()
    record['final_part_m']=d.xpos[obj].tolist() if loaded else None
    record['passed']=bool(record['first_anomaly'] is None and (not loaded or
        (record['attached'] and record['released'] and np.linalg.norm(d.xpos[obj]-[.035,0,.121])<=.003)))
    (out/(label+'.json')).write_text(json.dumps(record,indent=2),encoding='utf8')
    print(label, 'passed',record['passed'],'anomaly',record['first_anomaly'],flush=True)
    return record['passed']
if run('empty',False,True):
    run('loaded',True,True)
    run('open_loop',True,False)
