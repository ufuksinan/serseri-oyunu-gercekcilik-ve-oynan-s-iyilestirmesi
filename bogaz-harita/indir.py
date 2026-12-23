# OSM (ODbL) + AWS Terrain Tiles indirir. Ortaköy -> Sarıyer sahil şeridi.
import math,os,time,urllib.request,concurrent.futures as cf
P=[(41.0465,29.024),(41.059,29.036),(41.068,29.043),(41.077,29.044),(41.085,29.056),(41.096,29.054),(41.104,29.056),(41.113,29.057),(41.122,29.071),(41.138,29.056),(41.147,29.050),(41.160,29.045),(41.168,29.058)]
S=0.01;K=math.cos(math.radians(41.1))
def dist(a,o):
    r=9
    for (y1,x1),(y2,x2) in zip(P,P[1:]):
        dx,dy=(x2-x1)*K,y2-y1;px,py=(o-x1)*K,a-y1
        t=max(0,min(1,(px*dx+py*dy)/(dx*dx+dy*dy)));r=min(r,math.hypot(px-t*dx,py-t*dy))
    return r*111320
def get(u,f):
    if os.path.exists(f):return f,'var'
    for i in range(4):
        try:
            d=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'osm-game-map-prep/1.0'}),timeout=50).read()
            open(f,'wb').write(d);return f,len(d)
        except Exception as e:err=repr(e);time.sleep(3*(i+1))
    return f,'HATA '+err
J=[]
for i in range(4104,4118):
    for j in range(2901,2909):
        a,o=i*S,j*S
        if min(dist(a+S*u/4,o+S*v/4) for u in range(5) for v in range(5))<450:
            J.append((f'https://api.openstreetmap.org/api/0.6/map?bbox={o:.3f},{a:.3f},{o+S:.3f},{a+S:.3f}',f'ham/osm_{i}_{j}.xml'))
Z=14;n=2**Z
tx=lambda o:int((o+180)/360*n)
ty=lambda a:int((1-math.asinh(math.tan(math.radians(a)))/math.pi)/2*n)
T=[(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x}/{y}.png',f'ham/dem_{x}_{y}.png') for x in range(tx(29.01),tx(29.09)+1) for y in range(ty(41.18),ty(41.04)+1)]
print(len(J),'osm',len(T),'dem',flush=True)
with cf.ThreadPoolExecutor(2) as e,cf.ThreadPoolExecutor(6) as g:
    for f,s in list(e.map(lambda q:get(*q),J))+list(g.map(lambda q:get(*q),T)):
        if isinstance(s,str) and s!='var':print(f,s)
