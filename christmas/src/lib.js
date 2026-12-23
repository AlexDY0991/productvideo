import * as THREE from 'three';
export const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
export const lerp=(a,b,k)=>a+(b-a)*k;
export const E={
  lin:x=>x, inQ:x=>x*x, outQ:x=>1-(1-x)*(1-x), inC:x=>x**3, outC:x=>1-(1-x)**3,
  io:x=>x<.5?4*x**3:1-((-2*x+2)**3)/2, ios:x=>x*x*(3-2*x), sine:x=>.5-.5*Math.cos(Math.PI*x),
  outX:x=>x>=1?1:1-2**(-10*x), inX:x=>x<=0?0:2**(10*x-10),
  back:x=>1+2.70158*(x-1)**3+1.70158*(x-1)**2,
  spring:x=>x<=0?0:x>=1?1:1-Math.exp(-6*x)*Math.cos(12*x)*(1-x),
  bounce:x=>{const n=7.5625,d=2.75;return x<1/d?n*x*x:x<2/d?n*(x-=1.5/d)*x+.75:x<2.5/d?n*(x-=2.25/d)*x+.9375:n*(x-=2.625/d)*x+.984375;}
};
export const seg=(t,a,b,e=E.ios)=>e(clamp((t-a)/(b-a)));
export const pulse=(t,a,d)=>t<a?0:Math.exp(-(t-a)/d);
export const rng=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};
const h2=(x,y)=>{const s=Math.sin(x*127.1+y*311.7)*43758.5453;return s-Math.floor(s);};
export const vnoise=(x,y)=>{const i=Math.floor(x),j=Math.floor(y),f=x-i,g=y-j,u=f*f*(3-2*f),v=g*g*(3-2*g);
  return lerp(lerp(h2(i,j),h2(i+1,j),u),lerp(h2(i,j+1),h2(i+1,j+1),u),v);};
export const fbm=(x,y)=>vnoise(x,y)*.55+vnoise(x*2.1+7,y*2.1+3)*.28+vnoise(x*4.3+1,y*4.3+9)*.17;
export const V=(x,y,z)=>new THREE.Vector3(x,y,z);
export const col=h=>new THREE.Color(h);
// 品牌色
export const C={orange:0xFF5A00,black:0x1D1D1F,graphite:0x232830,mist:0xE5E7EB,silver:0xB9BEC6,gold:0xFFC46B};
export const G={rim:{value:new THREE.Color(.28,.5,1.0)},rimK:{value:1},env:null};
// 统一材质：标准 PBR + 月光轮廓光
export function mat(color,o={}){
  const {rim=.55,...p}=o;
  const m=new THREE.MeshStandardMaterial({color,roughness:.75,metalness:0,envMap:G.env,envMapIntensity:.55,...p});
  m.onBeforeCompile=s=>{s.uniforms.rimC=G.rim;s.uniforms.rimK=G.rimK;
    s.fragmentShader='uniform vec3 rimC;uniform float rimK;\n'+s.fragmentShader.replace('#include <opaque_fragment>',
    `float rf=pow(1.-saturate(dot(normal,normalize(vViewPosition))),3.);outgoingLight+=rimC*rimK*${rim.toFixed(3)}*rf*(.35+.65*saturate(normal.y+.5));\n#include <opaque_fragment>`);};
  m.customProgramCacheKey=()=>'m'+rim;
  return m;
}
export const glow=(color,k=1)=>new THREE.MeshBasicMaterial({color:col(color).multiplyScalar(k),fog:false});
export function mesh(geo,m,parent,p=[0,0,0],s=null,r=null){
  const o=new THREE.Mesh(geo,m);o.position.set(...p);if(s)typeof s==='number'?o.scale.setScalar(s):o.scale.set(...s);if(r)o.rotation.set(...r);
  o.castShadow=o.receiveShadow=true;parent&&parent.add(o);return o;}
export const sph=(r=1,w=32,h=22)=>new THREE.SphereGeometry(r,w,h);
export function tubeGeo(pts,r,seg=24,rad=10,closed=false){
  return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p=>V(...p)),closed,'catmullrom',.5),seg,r,rad,closed);}
export function rod(a,b,r,rad=10){const A=V(...a),B=V(...b),d=B.clone().sub(A),g=new THREE.CylinderGeometry(r,r,d.length(),rad,1);
  g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(V(0,1,0),d.normalize()));g.translate(...A.add(B).multiplyScalar(.5).toArray());return g;}
export function canvasTex(w,h,draw){const c=document.createElement('canvas');c.width=w;c.height=h;draw(c.getContext('2d'),w,h);
  const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t;}
