# bogaz.json -> src/dunya.json + arazi (10 m ızgara). Kıyı, yol yatağı, bina stili ve boş parsel doldurma.
import json,math,base64,numpy as np,random
from PIL import Image,ImageDraw
from scipy import ndimage as nd
from scipy.spatial import cKDTree as KD
S='../bogaz-harita/';d=json.load(open(S+'bogaz.json'));random.seed(7)
y=d['yukseklik'];D=np.fromfile(S+'yukseklik.bin','<i2').reshape(y['nz'],y['nx'])/10
X0,Z0,X1,Z1=-900,-14000,4800,900
def ras(c,draw):
    I=Image.new('L',(int((X1-X0)/c)+1,int((Z1-Z0)/c)+1));draw(ImageDraw.Draw(I),lambda p:[((x-X0)/c,(z-Z0)/c) for x,z in p]);return np.asarray(I)>0
def smp(A,c,x,z,o=0):return nd.map_coordinates(A,[(np.asarray(z)-Z0)/c,(np.asarray(x)-X0)/c],order=o,mode='nearest')
def dens(p,s):
    p=np.array(p,float);L=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];k=np.r_[True,np.diff(L)>1e-6];p=p[k];L=L[k]
    if len(p)<2:return p
    t=np.linspace(0,L[-1],max(2,round(L[-1]/s)+1));return np.c_[np.interp(t,L,p[:,0]),np.interp(t,L,p[:,1])]
c=4
coast=ras(c,lambda g,f:[g.line(f(k),fill=255,width=2) for k in d['kiyi']])
RG=dens(d['rotaGidis'],5);RD=dens(d['rotaDonus'],5)
lab,_=nd.label(~coast);sea=lab==lab[int((-1500-Z0)/c),int((1700-X0)/c)]
gz,gx=np.mgrid[0:sea.shape[0],0:sea.shape[1]];DEM=nd.map_coordinates(D,[gz*c/15,gx*c/15],order=1,mode='nearest')
# Avrupa kıyısının doğusunda kalıp suyla kapanmayan karşı yaka: DEM > 2 m kara sayılır
rx=np.interp(gz[:,0]*c+Z0,*(lambda o:(RG[o,1],RG[o,0]))(np.argsort(RG[:,1])));east=(gx*c+X0)>rx[:,None]+450
sea&=~(east&(nd.gaussian_filter(DEM,3)>2.5))
sea|=ras(c,lambda g,f:[g.polygon(f(a['p']),fill=255) for a in d['alanlar'] if a['tip']=='water' and len(a['p'])>2 and min(KD(RG).query(a['p'])[0])<250])
band=ras(c,lambda g,f:[g.line(f(list(map(tuple,r))),fill=255,width=4) for r in(RG,RD)]);sea&=~band
sea=nd.binary_opening(sea,iterations=2);land=~sea;cd=nd.distance_transform_edt(land)*c
print('deniz %',round(sea.mean()*100))
# yükseklik (4 m'de hesapla, 10 m'ye örnekle)
H=np.maximum(nd.gaussian_filter(DEM,3),1.4);t=np.clip((cd-8)/45,0,1);H=1.4+(H-1.4)*t*t*(3-2*t)
def prof(R):
    h=np.maximum(smp(H,c,*R.T,1),1.9);return np.maximum(nd.gaussian_filter1d(h,14,mode='nearest'),1.9)
W={'primary':8,'secondary':8,'tertiary':7,'primary_link':5,'secondary_link':5,'tertiary_link':5,'motorway_link':6,'residential':5.5,'unclassified':5.5,'living_street':5,'service':4,'pedestrian':5,'footway':2.2,'path':1.6,'steps':2.4,'cycleway':2.2}
roads=[];pp=[];ph=[]
rk=KD(np.r_[RG,RD]);rh=np.r_[prof(RG),prof(RD)]
for r in d['yollar']:
    if r['tunel'] or r['tip'] not in W or r['ad']=='Çayırbaşı Tüneli':continue
    p=dens(r['p'],5)
    if len(p)<2:continue
    ana=r['tip'] in('primary','secondary');w=W[r['tip']]
    if ana:w=(r['serit'] or(2 if r['tekYon'] else 2))*3.3+(.8 if r['tekYon'] else 1.6)
    if r['tekYon']==-1:p=p[::-1]
    h=np.maximum(nd.gaussian_filter1d(smp(H,c,*p.T,1),5,mode='nearest'),1.6);q,i=rk.query(p);k=np.clip((q-6)/30,0,1);h=rh[i]*(1-k)+h*k
    roads.append(dict(t=r['tip'],w=w,o=abs(r['tekYon']),p=p,ana=ana,ad=r['ad']))
    if r['tip'] not in('footway','path','steps','cycleway'):pp.append(np.c_[p,np.full(len(p),w)]);ph.append(h)
pp=np.vstack(pp);ph=np.concatenate(ph);kd=KD(pp[:,:2])
G=10;nx=int((X1-X0)/G)+1;nz=int((Z1-Z0)/G)+1;zz,xx=np.mgrid[0:nz,0:nx]*G;xx=xx+X0;zz=zz+Z0
g=smp(H,c,xx,zz,1)
def carve(g,q,h,r0,r1):
    dist,i=q.query(np.c_[xx.ravel(),zz.ravel()],k=4,distance_upper_bound=r1);ok=i<len(h);w=np.where(ok,1/(dist+.5)**2,0);hh=np.where(ok,h[np.minimum(i,len(h)-1)],0);s=w.sum(1)
    k=np.clip((r1-dist[:,0])/(r1-r0),0,1);k[~ok[:,0]]=0;return g.ravel()*(1-k)+np.divide((w*hh).sum(1),s,out=np.zeros_like(s),where=s>0)*k
g=carve(g,kd,ph,8,24).reshape(g.shape);g=carve(g,rk,rh,14,34).reshape(g.shape)
sg=smp(sea.astype('u1'),c,xx,zz)>0;dolgu_=sg.copy();sg&=(rk.query(np.c_[xx.ravel(),zz.ravel()])[0]>13).reshape(sg.shape);g[sg]=-12
ar=lambda T:ras(c,lambda q,f:[q.polygon(f(a['p']),fill=255) for a in d['alanlar'] if a['tip'] in T and len(a['p'])>2])
wood=ar(('wood','forest','scrub'));park=ar(('park','grass','garden','pitch','cemetery'))
# binalar
b2=2;occR=ras(b2,lambda q,f:[q.line(f(list(map(tuple,r['p']))),fill=255,width=max(1,round((r['w']+(5 if r['ana'] else 1.5))/b2))) for r in roads])
occB=ras(b2,lambda q,f:[q.polygon(f(b['p']),fill=255) for b in d['binalar']]);occ=occR|nd.binary_dilation(occB,iterations=1)
occ=occ.copy();out=[];area=lambda p:abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(p,p[1:]+p[:1])))/2
def add(p,tip,kat,u):
    a=area(p);x=sum(q[0] for q in p)/len(p);z=sum(q[1] for q in p)/len(p)
    if tip in('no','roof','ruins') or a<18 or not(X0<x<X1 and Z0<z<Z1):return
    if smp(sea.astype('u1'),c,[x],[z])[0]:return
    dr=rk.query([x,z])[0];k=float(smp(cd,c,[x],[z])[0]);r=random.random()
    if tip=='mosque':s,n=5,2
    elif tip=='castle':s,n=6,1
    elif k<55 and a<1100 or dr<45 and a<350 and r<.55:s,n=1,2 if a<90 or r<.4 else 3
    elif a>1600 or tip in('office','hotel','hospital'):s,n=3,random.randint(3,6)
    elif tip in('shed','garage'):s,n=0,1
    elif tip in('church','school','university','train_station') or r<.22:s,n=2,3
    else:s,n=0,2 if a<70 else random.randint(3,5) if a<400 else random.randint(4,7)
    if sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)))<0:p=p[::-1]
    out.append([s,int(kat or n),u,[round(v*10) for q in p for v in q]])
# ana yola taşan bina köşelerini kaldırım dışına it
aq=np.vstack([np.c_[dens(r['p'],1.5),np.full(len(dens(r['p'],1.5)),r['w']/2+1.3)] for r in roads if r['ana']]);ak=KD(aq[:,:2]);itilen=silinen=0
def it(p):
    global itilen,silinen
    q=dens(np.array(p+p[:1]),4)[:-1];e,i=ak.query(q);L=aq[i,2];k=e<L
    if not k.any():return p
    c=np.mean(p,axis=0)
    if k.mean()>.6 or ak.query(c)[0]<2.5:silinen+=1;return None
    for _ in range(3):
        e,i=ak.query(q);L=aq[i,2];k=e<L;v=np.where((e<.3)[:,None],c-q,q-aq[i,:2]);sg_=np.sign(((q-aq[i,:2])*(c-aq[i,:2])).sum(1))[:,None];v=np.where(sg_<0,-v,v);v/=np.maximum(np.hypot(*v.T),1e-6)[:,None];q=np.where(k[:,None],aq[i,:2]+v*(L+.05)[:,None],q)
    itilen+=1
    # doğrusal ara noktaları at
    n=len(q);tut=[j for j in range(n) if abs((lambda a,b:a[0]*b[1]-a[1]*b[0])(q[j]-q[j-1],q[(j+1)%n]-q[j]))>.12];
    if len(tut)<3:return None
    o=[tuple(q[j]) for j in tut];w=dens(np.array(o+o[:1]),1);e,i=ak.query(w)
    if (e<aq[i,2]-.7).any():silinen+=1;return None  # hâlâ yolu kesiyor
    return o
for b in d['binalar']:
    p=it([tuple(q) for q in b['p']]) if len(b['p'])>2 else None
    if p:add(p,b['tip'],b['kat'],0)
print('itilen',itilen,'silinen',silinen)
n0=len(out);nh=occ.shape
for r in sorted(roads,key=lambda r:not r['ana']):
    if r['t'] not in('primary','secondary','tertiary','residential','living_street','unclassified'):continue
    p=r['p'];s=0
    for i in range(1,len(p)-1):
        s+=5
        if s<16:continue
        t=p[i+1]-p[i-1];L=np.hypot(*t)
        if L<1:continue
        t/=L;put=False
        for sd in(1,-1):
            n=np.array([-t[1],t[0]])*sd;fw=random.uniform(9,14);dp=random.uniform(9,13);m=p[i]+n*(r['w']/2+(3.6 if r['ana'] else 1.8)+dp/2+random.random()*2)
            if rk.query(m)[0]>520:continue
            v,u=np.mgrid[-dp/2-1:dp/2+1:7j,-fw/2-1:fw/2+1:7j];qx=m[0]+t[0]*u+n[0]*v;qz=m[1]+t[1]*u+n[1]*v
            ix=((qx-X0)/b2).round().astype(int);iz=((qz-Z0)/b2).round().astype(int)
            if ix.min()<1 or iz.min()<1 or ix.max()>=nh[1]-1 or iz.max()>=nh[0]-1 or occ[iz,ix].any():continue
            if smp(cd,c,qx,qz).min()<5 or smp((wood|park).astype('u1'),c,qx,qz).any():continue
            e=smp(g,G,qx,qz,1)
            if e.max()-e.min()>7:continue
            occ[iz,ix]=True;q=[tuple(m+t*a*fw/2+n*b*dp/2) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))];add(q,'yes',None,1);put=True
        if put:s=0
print('bina',n0,'+ dolgu',len(out)-n0)
# kaldırım: bina/yol kesişiminde boşluk
rid=[];
for k,r in enumerate(roads):
    if r['t'] not in('footway','path','steps','cycleway'):rid.append(np.c_[r['p'],np.full(len(r['p']),k),np.full(len(r['p']),r['w'])])
rid=np.vstack(rid);rkd=KD(rid[:,:2]);Y=[]
def ints(p):return [int(v) for v in (np.asarray(p)*10).round().ravel()]
for k,r in enumerate(roads):
    e=dict(t=list(W).index(r['t']),w=round(r['w'],1),o=r['o'],p=ints(r['p']))
    if r['ana']:
        p=r['p'];T=np.gradient(p,axis=0);T/=np.maximum(np.hypot(*T.T),1e-6)[:,None];N=np.c_[-T[:,1],T[:,0]]
        for nm,sd in(('sr',1),('sl',-1)):
            q=p+N*sd*(r['w']/2+1.1);fl=[]
            for v in q:
                f=1
                for j in rkd.query_ball_point(v,9):
                    if rid[j,2]!=k and math.hypot(*(rid[j,:2]-v))<rid[j,3]/2+1.4:f=0;break
                fl.append(f)
            e[nm]=''.join(map(str,fl))
    Y.append(e)
own={}
for r in roads:
    if r['ana']:
        for q in r['p'][::1]:own[(round(q[0]),round(q[1]))]=r['o']
def flag(R):
    m=[(q,r['o'],r['w'],r['ad']) for r in roads for q in r['p']];K=KD([a[0] for a in m]);i=K.query(R)[1];return [m[j][1] for j in i],[m[j][2] for j in i]
def rota(R):
    o,w=flag(R);return dict(p=ints(R),o=''.join(map(str,o)),w=[round(v*10) for v in w])
clipped=[]
for k in d['kiyi']:
    cur=[]
    for q in dens(k,8) if len(k)>1 else []:
        if X0<q[0]<X1 and Z0<q[1]<Z1:cur.append(q)
        elif len(cur)>1:clipped.append(ints(cur));cur=[]
        else:cur=[]
    if len(cur)>1:clipped.append(ints(cur))
typ=np.where(sg,0,1).astype('u1');typ[(smp(park.astype('u1'),c,xx,zz)>0)&~sg]=2;typ[(smp(wood.astype('u1'),c,xx,zz)>0)&~sg]=3
bd=nd.distance_transform_edt(~occ)[::5,::5][:nz,:nx]*b2;typ[(typ==1)&(bd>45)]=4;typ[dolgu_&~sg]=5
A=(g*10).round().astype('<i2');A=np.diff(A,axis=1,prepend=np.zeros((nz,1),'<i2')).astype('<i2')
b64=lambda a:base64.b64encode(a.tobytes()).decode()
kop=[dict(ad=r['ad'],p=ints(r['p'])) for r in d['yollar'] if r['kopru'] and r['tip']=='motorway']
oa=smp(occ.astype('u1'),b2,xx,zz)
W_=dict(x0=X0,z0=Z0,g=G,nx=nx,nz=nz,h=b64(A),t=b64(typ),tipler=list(W),yollar=Y,binalar=out,gidis=rota(RG),donus=rota(RD),kiyi=clipped,kopru=kop)
json.dump(W_,open('src/dunya.json','w'),separators=(',',':'),ensure_ascii=False)
import os,zlib;s=open('src/dunya.json','rb').read();print('boyut',len(s)//1024,'KB, sıkışık',len(zlib.compress(s,9))//1024,'KB','rota yük.',rh.min().round(1),rh.max().round(1))
im=np.zeros((nz,nx,3),'u1');im[...]=[[60,120,170],[205,195,180],[150,190,120],[70,120,70]][0];
for k,cl in enumerate([[60,120,170],[205,195,180],[150,190,120],[70,120,70],[170,175,130],[150,150,150]]):im[typ==k]=cl
I=Image.fromarray(im);q=ImageDraw.Draw(I)
for b in out:q.polygon([((b[3][i]/10-X0)/10,(b[3][i+1]/10-Z0)/10) for i in range(0,len(b[3]),2)],fill=(200,60,40) if b[2] else (90,60,50))
I.save('/tmp/typ.png')
