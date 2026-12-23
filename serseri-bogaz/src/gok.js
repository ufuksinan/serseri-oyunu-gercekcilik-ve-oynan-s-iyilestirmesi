import * as THREE from 'three';import{U,NOISE}from'./ortak.js';
export const SAATLER=[
 {ad:'Sabah',az:118,el:20,gunes:'#ffd2a0',gs:4.2,tepe:'#3f78b8',ufuk:'#f0cfae',hemi:['#cfd6dc','#8f7d68'],hs:1.25,sis:'#d9cdbf',sy:.00016,gece:0,poz:.92},
 {ad:'Öğle',az:165,el:52,gunes:'#fff3df',gs:4.4,tepe:'#2f6fc0',ufuk:'#c3dbee',hemi:['#d6dee6','#94866f'],hs:.95,sis:'#c4d6e4',sy:.00012,gece:0,poz:.82},
 {ad:'Akşamüstü',az:215,el:13,gunes:'#ff9f5a',gs:4,tepe:'#41598f',ufuk:'#ffb07a',hemi:['#b7b6d6','#8a6a55'],hs:.75,sis:'#dcae93',sy:.0002,gece:.35,poz:1},
 {ad:'Gece',az:140,el:38,gunes:'#8fb0ff',gs:.55,tepe:'#0d1626',ufuk:'#35405a',hemi:['#8492b4','#4a443e'],hs:1.15,sis:'#1c2743',sy:.0002,gece:1,poz:1.4}];
export class Gok{
  constructor(sahne,r){this.r=r;this.sahne=sahne;
    this.m=new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,fog:false,uniforms:{s:{value:new THREE.Vector3()},tepe:{value:new THREE.Color()},ufuk:{value:new THREE.Color()},g:{value:new THREE.Color()},gece:U.gece,t:U.t},
      vertexShader:'varying vec3 d;void main(){d=position;vec4 p=projectionMatrix*vec4(mat3(modelViewMatrix)*position,1.);gl_Position=p.xyww;}',
      fragmentShader:`varying vec3 d;uniform vec3 s,tepe,ufuk,g;uniform float gece,t;${NOISE}
      void main(){vec3 v=normalize(d);float y=max(v.y,0.);float sd=max(dot(v,s),0.);
      vec3 c=mix(ufuk,tepe,pow(smoothstep(-.02,.75,y),.55));
      c+=g*(pow(sd,6.)*.22+pow(sd,60.)*.35)*(1.-gece*.8);
      vec2 q=v.xz/(y+.12)*1.3+t*.002;float n=fbm(q*1.1+fbm(q*2.3)*.6);float k=smoothstep(.5,.78,n)*smoothstep(.02,.2,y);
      float n2=fbm(q*1.1+s.xz*.18+.1);vec3 bc=mix(ufuk*.72+.08,g*1.05+.12,clamp((n-n2)*2.2+.62,0.,1.));bc=mix(bc,tepe*1.5+.02,gece);c=mix(c,bc,k*.8);
      if(gece>.5){vec2 w=v.xz/(v.y+.4)*140.;float h=h21(floor(w));c+=step(.994,h)*(1.-k)*smoothstep(.5,.1,length(fract(w)-.5))*.7*y;}
      c+=g*smoothstep(.99955,.9998,sd)*mix(14.,3.,gece)*(1.-k*.8);
      gl_FragColor=vec4(c,1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}`});
    this.k=new THREE.Mesh(new THREE.SphereGeometry(100,32,20),this.m);this.k.frustumCulled=false;this.k.renderOrder=-1;sahne.add(this.k);
    this.gunes=new THREE.DirectionalLight('#fff',3);this.gunes.castShadow=true;const c=this.gunes.shadow.camera;c.left=c.bottom=-110;c.right=c.top=110;c.near=10;c.far=700;this.gunes.shadow.mapSize.set(2048,2048);this.gunes.shadow.bias=-.0004;this.gunes.shadow.normalBias=.12;
    sahne.add(this.gunes,this.gunes.target);this.hemi=new THREE.HemisphereLight();sahne.add(this.hemi);sahne.fog=new THREE.FogExp2('#fff',.0002);this.pm=new THREE.PMREMGenerator(r);this.yon=new THREE.Vector3()}
  ayar(i){const S=SAATLER[i],a=S.az*Math.PI/180,e=S.el*Math.PI/180;this.S=S;this.yon.set(Math.sin(a)*Math.cos(e),Math.sin(e),-Math.cos(a)*Math.cos(e));U.gunes.value.copy(this.yon);U.gece.value=S.gece;
    const u=this.m.uniforms;u.s.value.copy(this.yon);u.tepe.value.set(S.tepe);u.ufuk.value.set(S.ufuk);u.g.value.set(S.gunes);
    this.gunes.color.set(S.gunes);this.gunes.intensity=S.gs;this.hemi.color.set(S.hemi[0]);this.hemi.groundColor.set(S.hemi[1]);this.hemi.intensity=S.hs;this.sahne.fog.color.set(S.sis);this.sahne.fog.density=S.sy;this.r.toneMappingExposure=S.poz;
    const x=new THREE.Scene(),k=new THREE.Mesh(this.k.geometry,this.m);k.frustumCulled=false;x.add(k);const e0=this.r.toneMappingExposure;const rt=this.pm.fromScene(x,.02,.1,200);this.r.toneMappingExposure=e0;this.sahne.environment=rt.texture;this.sahne.environmentIntensity=S.gece>.9?.8:.42;this.rt?.dispose();this.rt=rt}
  takip(p){const g=220/this.gunes.shadow.mapSize.x*4,x=Math.round(p.x/g)*g,z=Math.round(p.z/g)*g,y=Math.round(p.y/g)*g;this.gunes.target.position.set(x,y,z);this.gunes.position.set(x,y,z).addScaledVector(this.yon,350)}
}
