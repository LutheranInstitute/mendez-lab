import json,math,os,io,urllib.request
import numpy as np
from PIL import Image
P=np.array(json.load(open('full.json')))
lat0=26.5;kx=111.32*math.cos(math.radians(lat0));ky=110.57
X=(P[:,0]-P[0,0])*kx;Y=(P[:,1]-P[0,1])*ky
ds=np.hypot(np.diff(X),np.diff(Y));s=np.concatenate([[0],np.cumsum(ds)]);TOT=s[-1]
N=512;ss=np.linspace(0,TOT,N)
xs=np.interp(ss,s,X);ys=np.interp(ss,s,Y);lon=np.interp(ss,s,P[:,0]);lat=np.interp(ss,s,P[:,1])
hd=np.unwrap(np.arctan2(np.gradient(ys),np.gradient(xs)))
def smooth(a,w):
    k=np.ones(w)/w;pad=np.pad(a,(w//2,w-1-w//2),mode='edge');return np.convolve(pad,k,'valid')
hs=smooth(hd,61)
phi=hd-hs
lat_=np.cumsum(np.sin(phi))*(TOT/N)
lat_=lat_-smooth(lat_,81)
rxv=lat_/np.abs(lat_).max()*3.6
# towns
TOWNS=[("Laredo","Nuevo Laredo",27.506,-99.507),("San Ygnacio","Guerrero",27.044,-99.443),("Zapata","Presa Falcón",26.907,-99.271),("Roma","Miguel Alemán",26.405,-99.016),("Río Grande City","Camargo",26.380,-98.820),("Mission","Díaz Ordaz",26.215,-98.325),("Hidalgo · McAllen","Reynosa",26.100,-98.263),("Donna","Río Bravo",26.170,-98.052),("Progreso","Nuevo Progreso",26.060,-97.955),("Brownsville","Matamoros",25.902,-97.497),("Boca Chica","Playa Bagdad",25.990,-97.153)]
tw=[]
for a,b,la,lo in TOWNS:
    i=np.argmin(((lon-lo)*kx)**2+((lat-la)*ky)**2);tw.append([round(float(ss[i]/TOT),4),a,b])
# elevation (Terrarium tiles, z10)
Z=10;os.makedirs('tiles',exist_ok=True);cache={}
def tile(x,y):
    if (x,y) in cache:return cache[(x,y)]
    fn=f'tiles/{Z}_{x}_{y}.png'
    if not os.path.exists(fn):
        urllib.request.urlretrieve(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x}/{y}.png',fn)
    a=np.asarray(Image.open(fn).convert('RGB')).astype(float);e=a[:,:,0]*256+a[:,:,1]+a[:,:,2]/256-32768;cache[(x,y)]=e;return e
def elev(lo,la):
    n=2**Z;fx=(lo+180)/360*n;fy=(1-math.log(math.tan(math.radians(la))+1/math.cos(math.radians(la)))/math.pi)/2*n
    x,y=int(fx),int(fy);e=tile(x,y);return float(e[min(255,int((fy-y)*256)),min(255,int((fx-x)*256))])
M=256;OFF=[1.5,3,5,8,12,17]  # km from the river, each bank
idx=np.linspace(0,N-1,M).astype(int);river=[];L=[];R=[]
for i in idx:
    h=hd[i];nx,ny=-math.sin(h),math.cos(h)  # left normal (north when heading east)
    e0=elev(lon[i],lat[i]);river.append(e0);row=[]
    for sd,arr in ((1,L),(-1,R)):
        r=[]
        for o in OFF:
            r.append(elev(lon[i]+sd*nx*o/kx,lat[i]+sd*ny*o/ky)-e0)
        arr.append(r)
L=np.array(L);R=np.array(R);river=np.array(river)
def q(a):return [int(v) for v in np.clip(np.round(a/2),-127,127).ravel()]
out={"src":"River: USGS NHD (public domain). Elevation: Mapzen/AWS Terrain Tiles (SRTM, USGS 3DEP and others; see github.com/tilezen/joerd attribution).",
 "km":round(TOT,1),"n":N,"rx":[round(float(v),2) for v in rxv],"towns":tw,"m":M,"off_km":OFF,"riverElev":[int(v) for v in river],"L":q(L),"R":q(R)}
json.dump(out,open('rio.json','w'),separators=(',',':'),ensure_ascii=False)
print(TOT,len(json.dumps(out)),tw,river[0],river[-1],L.max(),R.max(),L.min())
