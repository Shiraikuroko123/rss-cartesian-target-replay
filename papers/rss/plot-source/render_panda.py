"""Render observation frames from the locked Panda Lift replay and verify the archived states."""
from pathlib import Path
import gzip,json,sys,os
from PIL import Image
import numpy as np
import mujoco
study=Path(sys.argv[1]).resolve(); out=Path(sys.argv[2]).resolve(); sys.path.insert(0,str(study)); import lift
seed=237100; payload=(study/'traces'/f'desired-{seed}.json.gz').read_bytes(); archived=json.loads(gzip.decompress(payload)); official=lift.scene
frames=[]
for phase,drop,read in [('descend',35,40),('raise',80,85)]:
 def observed_scene(seed):
  env,obs=official(seed); native=env.step; index=[0]; model=env.sim.model._model; data=env.sim.data._data
  model.vis.global_.offwidth=max(model.vis.global_.offwidth,720);model.vis.global_.offheight=max(model.vis.global_.offheight,480)
  renderer=mujoco.Renderer(model,height=480,width=720); camera=mujoco.MjvCamera();camera.type=mujoco.mjtCamera.mjCAMERA_FREE
  cabinet=np.array(obs['cube_pos']); camera.lookat[:]=[cabinet[0]-.015,cabinet[1],cabinet[2]+.116];camera.distance=.64; camera.azimuth=107;camera.elevation=-17
  def record(act):
   result=native(act)
   if index[0]==read:
    option=mujoco.MjvOption();option.geomgroup[:]=0;option.geomgroup[1]=1;option.sitegroup[:]=0;renderer.update_scene(data,camera=camera,scene_option=option);image=renderer.render();Image.fromarray(image).save(out/f'panda-{phase}-read.png');frames.append(str((phase,read,camera.lookat.copy())))
   index[0]+=1;return result
  env.step=record;oldclose=env.close
  def finish():renderer.close();oldclose()
  env.close=finish;return env,obs
 lift.scene=observed_scene
 replay=lift.collect('desired',seed,archived['source']['trace'],'observer_read',drop,5,read); recorded=archived[phase+'/observer_read'];
 for key in ['hand','cube','written','issued','origin']:
  err=float(np.abs(np.array(recorded['trace'][key])-np.array(replay['trace'][key])).max()); print(phase,key,err,flush=True);assert err<1e-7,(phase,key,err)
 print('read state hash exact',replay['read_state']==recorded['read_state'],flush=True)
print(frames)

