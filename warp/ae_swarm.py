# æ swarm · NVIDIA Warp (Apache-2.0) · MIT © Instituto Luterano Latinoamericano lab
# 24,000 partículas vuelan desde el caos hasta formar "æ". Corre en CPU o GPU.
import numpy as np, warp as wp
from PIL import Image, ImageDraw, ImageFont
import sys
W,H,N,FR=720,1280,24000,180
wp.init()
# objetivo: puntos dentro del glifo æ
m=Image.new("L",(W,H),0); d=ImageDraw.Draw(m)
f=ImageFont.truetype(sys.argv[1],560); d.text((W/2,H*0.46),"æ",font=f,fill=255,anchor="mm")
ys,xs=np.nonzero(np.array(m)>128)
rng=np.random.default_rng(7); idx=rng.choice(len(xs),N)
tgt=np.stack([xs[idx],ys[idx]],1).astype(np.float32)+rng.random((N,2),dtype=np.float32)
pos=wp.array(rng.random((N,2),dtype=np.float32)*[W,H],dtype=wp.vec2)
vel=wp.array(np.zeros((N,2),np.float32),dtype=wp.vec2)
T=wp.array(tgt,dtype=wp.vec2)
@wp.kernel
def step(p:wp.array(dtype=wp.vec2),v:wp.array(dtype=wp.vec2),t:wp.array(dtype=wp.vec2),k:float,seed:int):
    i=wp.tid()
    s=wp.rand_init(seed,i)
    a=(t[i]-p[i])*k + wp.vec2(wp.randf(s)-0.5,wp.randf(s)-0.5)*(1.0-k*20.0)*6.0
    v[i]=v[i]*0.90+a
    p[i]=p[i]+v[i]
for fr in range(FR):
    k=min(0.05,0.0004*max(0,fr-20)**1.15)
    wp.launch(step,dim=N,inputs=[pos,vel,T,k,fr])
    P=pos.numpy(); img=np.zeros((H,W,3),np.float32)
    x=np.clip(P[:,0].astype(int),0,W-1); y=np.clip(P[:,1].astype(int),0,H-1)
    np.add.at(img,(y,x),np.array([232,181,58])/255*0.55)
    img=np.clip(img,0,1)
    im=Image.fromarray((img*255).astype(np.uint8)); dd=ImageDraw.Draw(im)
    sf=ImageFont.truetype(sys.argv[1],34)
    dd.text((W/2,H-150),"24,000 partículas · NVIDIA Warp",font=sf,fill=(243,238,227),anchor="mm")
    dd.text((W/2,H-100),"æ = AutoElectronic",font=sf,fill=(232,181,58),anchor="mm")
    im.save(f"frames/{fr:03d}.png")
print("ok")
