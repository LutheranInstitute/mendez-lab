import json,math
d=json.load(open('nhd.json'))
segs=[]
for f in d['features']:
    g=f['geometry'];cs=g['coordinates']
    if g['type']=='LineString':segs.append(cs)
    else:segs+=cs
segs=[[(p[0],p[1]) for p in s] for s in segs]
def dd(a,b):return math.hypot((a[0]-b[0])*math.cos(math.radians(26.5)),a[1]-b[1])
LAREDO=(-99.507,27.50);MOUTH=(-97.146,25.957)
# start: segment endpoint nearest Laredo
best=min(range(len(segs)),key=lambda i:min(dd(segs[i][0],MOUTH),dd(segs[i][-1],MOUTH)))
s=segs.pop(best)
if dd(s[-1],MOUTH)<dd(s[0],MOUTH):s=s[::-1]
line=list(s)
while segs:
    e=line[-1];i=min(range(len(segs)),key=lambda i:min(dd(segs[i][0],e),dd(segs[i][-1],e)))
    gap=min(dd(segs[i][0],e),dd(segs[i][-1],e))
    if gap>0.02:break
    s=segs.pop(i)
    if dd(s[-1],e)<dd(s[0],e):s=s[::-1]
    line+=s[1:]
    if dd(line[-1],LAREDO)<0.01:break
line=line[::-1]
print(len(line),line[0],line[-1],len(segs),dd(line[-1],MOUTH))
json.dump(line,open('line.json','w'))
