# ham/ -> bogaz.json (metre), yukseklik.bin (Int16 LE, desimetre), onizleme.png
import glob,json,math,re,heapq,collections,numpy as np
import xml.etree.ElementTree as ET
from PIL import Image,ImageDraw
LAT0,LON0=41.0475,29.0265;KY=111132-560*math.cos(2*math.radians(41.1));KX=111320*math.cos(math.radians(41.1))
N={};W={};R={}
for f in glob.glob('ham/osm_*.xml'):
    for e in ET.parse(f).getroot():
        i=e.get('id');t={x.get('k'):x.get('v') for x in e.findall('tag')}
        if e.tag=='node':N[i]=(float(e.get('lat')),float(e.get('lon')),t)
        elif e.tag=='way':W[i]=([x.get('ref') for x in e.findall('nd')],t)
        elif e.tag=='relation':R[i]=([(m.get('type'),m.get('ref'),m.get('role')) for m in e.findall('member')],t)
xy=lambda n:(round((N[n][1]-LON0)*KX,1),round(-(N[n][0]-LAT0)*KY,1))  # x=doğu, z=güney
pts=lambda r:[xy(n) for n in r if n in N]
def num(s):
    m=re.match(r'\s*([\d.]+)',s or '');return float(m[1]) if m else None
def rings(mem):
    s=[list(W[r][0]) for t,r,ro in mem if t=='way' and ro in('outer','') and r in W];out=[]
    while s:
        c=s.pop();go=True
        while c[0]!=c[-1] and go:
            go=False
            for k,w in enumerate(s):
                if w[0]==c[-1]:c+=w[1:]
                elif w[-1]==c[-1]:c+=w[::-1][1:]
                else:continue
                s.pop(k);go=True;break
        if c[0]==c[-1] and len(c)>3:out.append(c)
    return out
B=[];Y=[];A=[];C=[]
def kind(t):
    if t.get('natural') in('water','wood','scrub','beach'):return t['natural']
    if t.get('leisure') in('park','garden','pitch','marina'):return t['leisure']
    if t.get('landuse') in('forest','grass','cemetery'):return t['landuse']
    if t.get('man_made')=='pier':return 'pier'
def poly(i,r,t):
    if 'building' in t:B.append(dict(id=i,tip=t['building'],kat=num(t.get('building:levels')),h=num(t.get('height')),p=pts(r)[:-1]))
    elif kind(t):A.append(dict(tip=kind(t),p=pts(r)[:-1]))
ROAD='motorway trunk primary secondary tertiary unclassified residential living_street service pedestrian footway steps path cycleway'.split()
G=collections.defaultdict(list)
for i,(r,t) in W.items():
    h=t.get('highway','')
    if h.replace('_link','') in ROAD and t.get('area')!='yes':
        ow=t.get('oneway');ow=1 if ow in('yes','1','true') or t.get('junction')=='roundabout' else -1 if ow=='-1' else 0
        Y.append(dict(id=i,tip=h,ad=t.get('name'),serit=num(t.get('lanes')),gen=num(t.get('width')),tekYon=ow,kopru=t.get('bridge','no')!='no',tunel=t.get('tunnel','no')!='no',katman=int(num(t.get('layer')) or 0)*(-1 if (t.get('layer')or'').startswith('-') else 1),p=pts(r)))
        if h.replace('_link','') in ROAD[:9]:
            w={'primary':1,'trunk':1,'secondary':1.3}.get(h.replace('_link',''),2.5)
            for a,b in zip(r,r[1:]):
                if a in N and b in N:
                    d=math.dist(xy(a),xy(b))
                    if ow>=0:G[a].append((b,d,w,i))
                    if ow<=0:G[b].append((a,d,w,i))
                    G[a];G[b]
    elif r[0]==r[-1] and len(r)>3:poly(i,r,t)
    if t.get('natural')=='coastline':C.append(pts(r))
for i,(m,t) in R.items():
    if 'building' in t or kind(t):
        for c in rings(m):poly('r'+i,c,t)
# Rota
def near(a,o,ks):return min(ks,key=lambda n:math.hypot((N[n][0]-a)*KY,(N[n][1]-o)*KX))
main={n for n in G if any(W[e[3]][1]['highway'] in('primary','secondary','trunk') for e in G[n])}
def route(s,e):
    D={s:0};Q=[(0,s)];pr={}
    while Q:
        d,u=heapq.heappop(Q)
        if u==e:break
        if d>D[u]:continue
        for v,l,w,i in G[u]:
            if d+l*w<D.get(v,1e18):D[v]=d+l*w;pr[v]=(u,i,l);heapq.heappush(Q,(d+l*w,v))
    if e not in D:return None
    p=[e];L=0;nm=[]
    while p[-1]!=s:
        u,i,l=pr[p[-1]];p.append(u);L+=l;nm.append((W[i][1].get('name') or '(adsız)',l))
    return p[::-1],L,nm[::-1]
WP=[(41.0478,29.0265),(41.0590,29.0360),(41.0680,29.0435),(41.0770,29.0440),(41.0850,29.0560),(41.1040,29.0560),(41.1220,29.0710),(41.1380,29.0560),(41.1600,29.0450),(41.1665,29.0560)]
def tour(wp):
    ns=[near(*w,main) for w in wp];p=[];L=0;nm=collections.OrderedDict()
    for s,e in zip(ns,ns[1:]):
        r=route(s,e)
        if not r:print('KOPUK',N[s][:2],N[e][:2]);continue
        p+=r[0][bool(p):];L+=r[1]
        for a,l in r[2]:nm[a]=nm.get(a,0)+l
    return p,L,nm
RG=tour(WP[:1]+WP[-1:]);RD=tour(WP[-1:]+WP[:1])
for k,(p,L,nm) in(('gidis',RG),('donus',RD)):print(k,round(L),'m',{a:round(v) for a,v in nm.items() if v>80})
# Yükseklik
Z=14;n=2**Z;T={}
for f in glob.glob('ham/dem_*.png'):
    x,y=map(int,re.findall(r'\d+',f)[-2:]);a=np.asarray(Image.open(f).convert('RGB')).astype(float);T[x,y]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
xs=sorted({k[0] for k in T});ys=sorted({k[1] for k in T})
M=np.vstack([np.hstack([T[x,y] for x in xs]) for y in ys])
allp=np.array([q for b in B for q in b['p']]+[q for r in Y for q in r['p']])
kutu=(-900,-14000,4800,900);step=15
gx=np.arange(kutu[0],kutu[2]+1,step);gz=np.arange(kutu[1],kutu[3]+1,step)
lo=gx/KX+LON0;la=np.radians(-gz/KY+LAT0)
px=((lo+180)/360*n-xs[0])*256-.5;py=((1-np.arcsinh(np.tan(la))/math.pi)/2*n-ys[0])*256-.5
assert px.min()>=0 and py.min()>=0 and px.max()<M.shape[1]-1 and py.max()<M.shape[0]-1,(px.min(),px.max(),py.min(),py.max(),M.shape)
X,Yy=np.meshgrid(px,py);i=X.astype(int);j=Yy.astype(int);u=X-i;v=Yy-j
H=M[j,i]*(1-u)*(1-v)+M[j,i+1]*u*(1-v)+M[j+1,i]*(1-u)*v+M[j+1,i+1]*u*v
(H*10).round().astype('<i2').tofile('yukseklik.bin')
inb=lambda p:any(kutu[0]<=x<=kutu[2] and kutu[1]<=z<=kutu[3] for x,z in p)
B=[b for b in B if len(b['p'])>2 and inb(b['p'])];Y=[r for r in Y if len(r['p'])>1 and inb(r['p'])];A=[a for a in A if inb(a['p'])]
tree=[xy(k) for k,v in N.items() if v[2].get('natural')=='tree']
out=dict(kaynak='Harita: © OpenStreetMap katkıcıları (ODbL). Yükseklik: Mapzen/AWS Terrain Tiles (EU-DEM, SRTM vb.)',eksen='metre; x=doğu, z=güney',merkez=[LAT0,LON0],
 yukseklik=dict(dosya='yukseklik.bin',tip='Int16LE desimetre, satır=z',x0=int(gx[0]),z0=int(gz[0]),adim=step,nx=len(gx),nz=len(gz)),
 rotaGidis=[xy(k) for k in RG[0]],rotaDonus=[xy(k) for k in RD[0]],binalar=B,yollar=Y,alanlar=A,kiyi=C,agaclar=tree)
json.dump(out,open('bogaz.json','w'),ensure_ascii=False,separators=(',',':'))
print('bina',len(B),'katlı',sum(b['kat'] is not None for b in B),'yükseklikli',sum(b['h'] is not None for b in B),'yol',len(Y),'alan',len(A),'kıyı',len(C),'ağaç',len(tree))
rh=[H[round((z-gz[0])/step),round((x-gx[0])/step)] for x,z in out['rotaGidis']];print('yükseklik',H.min().round(),H.max().round(),'rota',min(rh).round(1),max(rh).round(1))
s=.16;I=Image.new('RGB',(int(5700*s),int(14900*s)),'#e9e4d8');d=ImageDraw.Draw(I);f=lambda p:[((x+900)*s,(z+14000)*s) for x,z in p]
for a in A:
    if len(a['p'])>2:d.polygon(f(a['p']),fill='#8fc3e0' if a['tip'] in('water','marina') else '#b4d2a0')
for r in Y:d.line(f(r['p']),fill='#aaa')
for b in B:d.polygon(f(b['p']),fill='#8a6d5a')
for c in C:d.line(f(c),fill='#1674b8',width=3)
d.line(f(out['rotaDonus']),fill='#f39a1e',width=4);d.line(f(out['rotaGidis']),fill='#e0202a',width=4);I.save('onizleme.png')
