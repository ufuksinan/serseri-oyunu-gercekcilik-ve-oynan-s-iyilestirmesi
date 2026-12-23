import * as THREE from 'three';
export const U={gece:{value:0},islak:{value:0},t:{value:0},gunes:{value:new THREE.Vector3(0,1,0)}};
export const NOISE=`
float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float s=0.,a=.5;for(int i=0;i<4;i++){s+=a*vn(p);p=p*2.03+17.1;a*=.5;}return s;}
float cz(float d,float w){return 1.-smoothstep(-w,w,d);}
`;
// Standart malzemeye kendi shader parçalarımızı ekler
export function yama(m,{va='',vm='',fa='',renk='',yuzey='',normal='',isik='',ad}){
  m.onBeforeCompile=s=>{
    for(const k in U)s.uniforms['u_'+k]=U[k];
    s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vW;\n'+va)
      .replace('#include <project_vertex>','#include <project_vertex>\nvec4 wpp=vec4(transformed,1.);\n#ifdef USE_INSTANCING\nwpp=instanceMatrix*wpp;\n#endif\nvW=(modelMatrix*wpp).xyz;\n'+vm);
    s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vW;uniform float u_gece,u_islak,u_t;uniform vec3 u_gunes;\n'+NOISE+fa)
      .replace('#include <color_fragment>','#include <color_fragment>\nfloat R_=-1.,M_=-1.;vec3 E_=vec3(0.);\n'+renk)
      .replace('#include <metalnessmap_fragment>','#include <metalnessmap_fragment>\nif(R_>=0.)roughnessFactor=R_;if(M_>=0.)metalnessFactor=M_;\n'+yuzey)
      .replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\n'+normal)
      .replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\ntotalEmissiveRadiance+=E_;\n'+isik);
  };
  m.customProgramCacheKey=()=>ad;return m;
}
export function rng(s){let a=s>>>0;return()=>{a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
// Üçgen biriktirici
export class Yapi{
  constructor(x={}){this.p=[];this.n=[];this.c=[];this.x={};this.s=x;for(const k in x)this.x[k]=[]}
  v(p,n,c,x){this.p.push(p[0],p[1],p[2]);this.n.push(n[0],n[1],n[2]);this.c.push(c[0],c[1],c[2]);for(const k in this.s)this.x[k].push(...x[k])}
  tri(a,b,c,col,x=[{},{},{}],n){
    if(!n){const u=[b[0]-a[0],b[1]-a[1],b[2]-a[2]],w=[c[0]-a[0],c[1]-a[1],c[2]-a[2]];n=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]];const l=Math.hypot(...n)||1;n=n.map(q=>q/l)}
    this.v(a,n,col,x[0]);this.v(b,n,col,x[1]);this.v(c,n,col,x[2])}
  quad(a,b,c,d,col,x=[{},{},{},{}],n){this.tri(a,b,c,col,[x[0],x[1],x[2]],n);this.tri(a,c,d,col,[x[0],x[2],x[3]],n)}
  // o: merkez, t: yatay eksen, boyut (en,yükseklik,derinlik)
  kutu(o,t,w,h,d,col,x){const n=[-t[1],t[0]],P=(a,b,c)=>[o[0]+t[0]*a*w/2+n[0]*c*d/2,o[1]+b*h/2,o[2]+t[1]*a*w/2+n[1]*c*d/2],X=x?[x,x,x,x]:undefined;
    const q=(...k)=>this.quad(...k.map(k=>P(...k)),col,X);
    q([-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]);q([1,-1,-1],[-1,-1,-1],[-1,1,-1],[1,1,-1]);q([1,-1,1],[1,-1,-1],[1,1,-1],[1,1,1]);q([-1,-1,-1],[-1,-1,1],[-1,1,1],[-1,1,-1]);q([-1,1,1],[1,1,1],[1,1,-1],[-1,1,-1]);q([-1,-1,-1],[1,-1,-1],[1,-1,1],[-1,-1,1])}
  get bos(){return!this.p.length}
  geo(){const g=new THREE.BufferGeometry(),f=(k,a,n)=>g.setAttribute(k,new THREE.BufferAttribute(new Float32Array(a),n));f('position',this.p,3);f('normal',this.n,3);f('color',this.c,3);for(const k in this.s)f(k,this.x[k],this.s[k]);g.computeBoundingSphere();return g}
}
export const hex=h=>{const c=new THREE.Color(h);return[c.r,c.g,c.b]};
