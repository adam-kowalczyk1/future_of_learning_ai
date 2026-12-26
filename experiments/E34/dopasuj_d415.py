import sys; sys.path.insert(0,'experiments/E34')
import scena,mujoco,numpy as np,cv2
S='/private/tmp/claude-501/s/105023931708/scratchpad/'; W,H=320,180
f=lambda p:(np.array(p)*.5+[640,460])
B=f([(275,520),(300,420),(350,270),(385,190),(430,165),(475,178),(505,210),(515,300),(520,400),(530,520)]); C=f([(545,205),(590,190),(700,210),(850,265),(1000,350),(1120,425),(1245,520),(690,520),(640,420),(600,390),(560,300),(540,235)])
M=np.zeros((720,1280),np.uint8); cv2.fillPoly(M,[B.astype(int)],1); cv2.fillPoly(M,[C.astype(int)],2); M=cv2.resize(M,(W,H),interpolation=cv2.INTER_NEAREST)
m=scena.model(0,True,losuj=False,d415=True); d=mujoco.MjData(m); k=m.camera('wrist_cam').id; m.cam_fovy[k]=42.5; J=m.joint('gripper').qposadr[0]; d.qpos[m.joint('rysik').qposadr[0]+2]=-3; d.mocap_pos[0]=[0,0,-3]
import re
p0=np.array([float(x) for x in re.search(r'name="wrist_cam" mode="fixed" pos="([^"]+)"',scena._xml(True,True)).group(1).split()]); q0=np.array([.958280,-.285792,-.001556,.004547]); q0/=np.linalg.norm(q0)
kl=np.zeros(m.ngeom,int)
for g in range(m.ngeom):
    b=m.body(m.geom_bodyid[g]).name; kl[g]=1 if b=='gripper' else 2 if b=='moving_jaw_so101_v1' else 0
r=mujoco.Renderer(m,H,W); r.enable_segmentation_rendering()
def ustaw(x):
    R=np.zeros(9); mujoco.mju_quat2Mat(R,q0); R=R.reshape(3,3); m.cam_pos[k]=p0+R@x[:3]; dq=np.r_[1,x[3:6]/2]; dq/=np.linalg.norm(dq); mujoco.mju_mulQuat(m.cam_quat[k],q0,dq); d.qpos[J]=x[6]; mujoco.mj_kinematics(m,d); mujoco.mj_camlight(m,d)
def maska(): r.update_scene(d,camera='wrist_cam'); s=r.render(); return np.where((s[...,1]==5)&(s[...,0]>=0),kl[np.clip(s[...,0],0,m.ngeom-1)],0)
def koszt(x):
    ustaw(x); a=maska(); return 2-sum(((a==c)&(M==c)).sum()/max(1,((a==c)|(M==c)).sum()) for c in (1,2))+.02*(((x[:3]-[-.02,.0,0])/.02)**2).sum()+.02*((x[3:6]/.2)**2).sum()
g=np.random.default_rng(0); best=None
for st in range(3):
    mu=np.array([-.02,0,0,-.35 if st else -.1,0,0,.1]); sg=np.array([.015,.015,.012,.2,.12,.12,.2])
    for it in range(22):
        X=mu+sg*g.normal(size=(70,7)); X[:,6]=np.clip(X[:,6],-.17,1.7); X[0]=mu; c=np.array([koszt(x) for x in X]); e=X[np.argsort(c)[:12]]; mu,sg=e.mean(0),e.std(0)+1e-4
    v=koszt(mu); print('start',st,'koszt',round(v,3),'przesunięcie mm (prawo,góra,tył)',(mu[:3]*1000).round(1),'obrót st (w górę,w lewo,przechył)',np.degrees(mu[3:6]).round(1),'chwytak st',np.degrees(mu[6]).round(1),flush=True)
    if best is None or v<best[0]: best=(v,mu)
np.save(S+'dop.npy',best[1]); ustaw(best[1]); a=maska(); print('zgodność obrysów (IoU)',[round(((a==c)&(M==c)).sum()/((a==c)|(M==c)).sum(),3) for c in (1,2)])
K=cv2.imread(S+'kl.png'); A=cv2.resize(a.astype(np.uint8),(1280,720),interpolation=cv2.INTER_NEAREST); O=K.copy()
for c,ko in ((1,(0,255,0)),(2,(0,0,255))): cv2.drawContours(O,cv2.findContours((A==c).astype(np.uint8),0,1)[0],-1,ko,3)
r2=mujoco.Renderer(m,360,640); r2.update_scene(d,camera='wrist_cam'); cv2.imwrite(S+'dop.png',np.hstack([cv2.resize(O,(640,360)),r2.render()[:,:,::-1]]))
