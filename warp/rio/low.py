import json,math,heapq
d=json.load(open('low.json'));line=json.load(open('line.json'))
segs=[]
for f in d['features']:
    g=f['geometry'];cs=g['coordinates']
    segs+= [cs] if g['type']=='LineString' else cs
def dd(a,b):return math.hypot((a[0]-b[0])*math.cos(math.radians(26)),a[1]-b[1])
key=lambda p:(round(p[0],4),round(p[1],4))
adj={}
for i,s in enumerate(segs):
    a,b=key(s[0]),key(s[-1]);L=sum(dd(s[j],s[j+1]) for j in range(len(s)-1))
    adj.setdefault(a,[]).append((b,L,i,False));adj.setdefault(b,[]).append((a,L,i,True))
nodes=list(adj)
start=min(nodes,key=lambda n:dd(n,line[-1]));MOUTH=(-97.146,25.957);goal=min(nodes,key=lambda n:dd(n,MOUTH))
print(dd(start,line[-1]),dd(goal,MOUTH))
dist={start:0};prev={};pq=[(0,start)]
while pq:
    c,n=heapq.heappop(pq)
    if n==goal:break
    if c>dist[n]:continue
    for m,L,i,rev in adj[n]:
        if c+L<dist.get(m,1e9):dist[m]=c+L;prev[m]=(n,i,rev);heapq.heappush(pq,(c+L,m))
path=[];n=goal
while n!=start:
    p,i,rev=prev[n];s=segs[i];path=(s[::-1] if rev else s)+path;n=p
full=line+[tuple(p) for p in path]
print(len(full),full[-1])
json.dump(full,open('full.json','w'))
