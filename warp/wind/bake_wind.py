# ORIGIN 🌤️ wind bake · NVIDIA Warp (Apache-2.0) stable fluids · MIT · LutheranInstitute
# Simulates a periodic 2D incompressible wind field, then writes a small looping
# int8 field (G×G×2×F) as base64 for ORIGIN to read. CPU is enough (2 vCPU ok).
import numpy as np, warp as wp, base64, json, sys
N=96; G=24; F=32; SUB=6; DT=0.6
wp.init()
@wp.func
def idx(i:int,n:int): return (i%n+n)%n
@wp.func
def samp(f:wp.array2d(dtype=wp.vec2),x:float,y:float,n:int):
    x0=int(wp.floor(x)); y0=int(wp.floor(y)); fx=x-float(x0); fy=y-float(y0)
    a=f[idx(x0,n),idx(y0,n)]; b=f[idx(x0+1,n),idx(y0,n)]; c=f[idx(x0,n),idx(y0+1,n)]; d=f[idx(x0+1,n),idx(y0+1,n)]
    return (a*(1.0-fx)+b*fx)*(1.0-fy)+(c*(1.0-fx)+d*fx)*fy
@wp.kernel
def advect(u0:wp.array2d(dtype=wp.vec2),u1:wp.array2d(dtype=wp.vec2),dt:float,n:int,t:float):
    i,j=wp.tid(); v=u0[i,j]
    w=samp(u0,float(i)-v[0]*dt,float(j)-v[1]*dt,n)
    # forcing: three slow wandering vortices + a gentle prevailing breeze
    for k in range(3):
        cx=float(n)*(0.5+0.3*wp.sin(t*0.013*float(k+1)+float(k)*2.1))
        cy=float(n)*(0.5+0.3*wp.cos(t*0.011*float(k+2)+float(k)*1.3))
        dx=float(i)-cx; dy=float(j)-cy; r2=dx*dx+dy*dy+20.0
        s=wp.where(k%2==0,1.0,-1.0)*0.6
        w=w+wp.vec2(-dy,dx)*(s*dt/r2)*wp.exp(-r2/400.0)*8.0
    w=w+wp.vec2(0.004,0.0)*dt
    u1[i,j]=w*0.995
@wp.kernel
def div(u:wp.array2d(dtype=wp.vec2),d:wp.array2d(dtype=float),n:int):
    i,j=wp.tid()
    d[i,j]=0.5*(u[idx(i+1,n),j][0]-u[idx(i-1,n),j][0]+u[i,idx(j+1,n)][1]-u[i,idx(j-1,n)][1])
@wp.kernel
def jacobi(p0:wp.array2d(dtype=float),p1:wp.array2d(dtype=float),d:wp.array2d(dtype=float),n:int):
    i,j=wp.tid()
    p1[i,j]=(p0[idx(i+1,n),j]+p0[idx(i-1,n),j]+p0[i,idx(j+1,n)]+p0[i,idx(j-1,n)]-d[i,j])*0.25
@wp.kernel
def proj(u:wp.array2d(dtype=wp.vec2),p:wp.array2d(dtype=float),n:int):
    i,j=wp.tid()
    u[i,j]=u[i,j]-0.5*wp.vec2(p[idx(i+1,n),j]-p[idx(i-1,n),j],p[i,idx(j+1,n)]-p[i,idx(j-1,n)])
rng=np.random.default_rng(3)
u=wp.array(rng.normal(0,.3,(N,N,2)).astype(np.float32),dtype=wp.vec2,shape=(N,N))
u2=wp.zeros((N,N),dtype=wp.vec2); d=wp.zeros((N,N),dtype=float); p=wp.zeros((N,N),dtype=float); p2=wp.zeros((N,N),dtype=float)
def step(t):
    global u,u2,p,p2
    wp.launch(advect,(N,N),[u,u2,DT,N,t]); u,u2=u2,u
    wp.launch(div,(N,N),[u,d,N])
    for _ in range(30): wp.launch(jacobi,(N,N),[p,p2,d,N]); p,p2=p2,p
    wp.launch(proj,(N,N),[u,p,N])
t=0.0
for _ in range(400): step(t); t+=DT          # spin up
L=F+F//2; frames=[]
for f in range(L):
    for _ in range(SUB): step(t); t+=DT
    a=u.numpy(); frames.append(a.reshape(G,N//G,G,N//G,2).mean((1,3)))
fr=np.array(frames)
# seamless loop: crossfade the extra tail into the head
H=F//2; w=np.linspace(0,1,H)[:,None,None,None]
loop=fr[:F].copy(); loop[:H]=fr[F:F+H]*(1-w)+fr[:H]*w
loop/=np.abs(loop).max()+1e-6
q=np.clip(np.round(loop*127),-127,127).astype(np.int8)  # [F,G,G,2]
b64=base64.b64encode(q.tobytes()).decode()
json.dump({"G":G,"F":F,"b64":b64},open("wind.json","w"))
print("frames",F,"grid",G,"bytes",q.nbytes,"b64",len(b64),"rms",float(np.sqrt((loop**2).mean())))
