// 跨年片场景：黑夜 ↔ 日出天空、雪山峡谷、云海、翻页牌
import * as THREE from 'three';
import {G,mat,mesh,glow,rod,rng,vnoise,fbm,clamp,lerp,V,E,C,canvasTex} from '../../christmas/src/lib.js';
export const NOISE=`float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){return vn(p)*.5+vn(p*2.03+3.)*.27+vn(p*4.1+7.)*.14+vn(p*8.3)*.09;}`;
export const NIGHT=new THREE.Color(.020,.032,.085),DAWN=new THREE.Color(.60,.285,.235);
export const day={value:0},fogC={value:new THREE.Color()},sunD={value:V(0,.07,-1)};
export function sky(){const u={day,sunD,t:{value:0},mw:{value:1}};
  const m=new THREE.ShaderMaterial({uniforms:u,side:THREE.BackSide,depthWrite:false,vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:`varying vec3 d;uniform vec3 sunD;uniform float day,t,mw;${NOISE}
  void main(){vec3 r=normalize(d);float y=max(r.y,0.);
    vec3 n=mix(vec3(.030,.046,.120),vec3(.006,.011,.042),1.-exp(-y*3.6));n=mix(n,vec3(.0022,.0036,.016),smoothstep(.3,1.,y));
    vec3 a=abs(r);vec2 uv;float fc;if(a.z>=a.x&&a.z>=a.y){uv=r.xy/a.z;fc=r.z>0.?1.:2.;}else if(a.x>=a.y){uv=r.zy/a.x;fc=r.x>0.?3.:4.;}else{uv=r.xz/a.y;fc=5.;}
    float st=0.;for(int k=0;k<2;k++){vec2 q=uv*(k==0?44.:92.)+fc*17.;vec2 id=floor(q);float h=h21(id);vec2 o=vec2(h21(id+7.),h21(id+13.))*.7+.15;float s=length(fract(q)-o);st+=step(k==0?.74:.62,h)*smoothstep(k==0?.075:.10,0.,s)*(k==0?3.0:.9)*(.55+.45*sin(t*(2.+h*5.)+h*90.))*fract(h*77.);}
    float band=exp(-pow((r.x*.62+r.y*.78-.42+.10*(fb(r.xy*4.+r.z)-.5))*3.4,2.));float mk=band*pow(fb(vec2(r.x*5.+r.z*2.3,r.y*5.-r.z*3.1)+9.),2.2);
    n+=mw*(vec3(.75,.85,1.)*st*(1.+1.5*band)+mk*vec3(.075,.095,.17)*1.1)*smoothstep(.015,.2,r.y);
    float sd=dot(r,normalize(sunD)),ang=acos(clamp(sd,-1.,1.)),near=exp(-ang*1.35);
    vec3 dw=mix(mix(vec3(.50,.235,.25),vec3(1.35,.46,.12),near),mix(vec3(.135,.155,.36),vec3(.36,.20,.33),near),smoothstep(0.,.27,y));dw=mix(dw,vec3(.022,.058,.20),smoothstep(.12,.58,y));
    float cl=fb(vec2(r.x/(y+.18)*1.3+t*.01,1./(y+.13)*.9));cl=smoothstep(.50,.78,cl)*smoothstep(.02,.10,y)*(1.-smoothstep(.30,.62,y));dw=mix(dw,mix(vec3(.62,.25,.27),vec3(1.9,.70,.24),near),cl*.5);
    dw+=vec3(2.2,.85,.22)*exp(-ang*9.)*.65+vec3(7.,4.6,2.3)*smoothstep(.040,.034,ang);
    gl_FragColor=vec4(mix(n,dw,day),1.);}`});
  const o=new THREE.Mesh(new THREE.SphereGeometry(600,48,32),m);o.frustumCulled=false;o.renderOrder=-10;return {o,u};}
// 岩石 + 积雪：按坡度分布
export function rockMat(){const m=new THREE.MeshStandardMaterial({color:0xffffff,roughness:.92});
  m.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vW;').replace('#include <project_vertex>','#include <project_vertex>\nvW=(modelMatrix*vec4(transformed,1.)).xyz;');
    s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vW;float sn;'+NOISE)
    .replace('#include <normal_fragment_maps>',`float dd=length(vViewPosition);vec2 q=vW.xz*.9+vW.y*vec2(.37,.61);float e=.12;float n0=fb(q),nx=fb(q+vec2(e,0)),nz=fb(q+vec2(0,e));vec3 wn=normalize((vec4(normal,0.)*viewMatrix).xyz);sn=smoothstep(.50,.72,wn.y+(n0-.5)*.55);
      normal=normalize(normal+mix(1.5,.35,sn)*exp(-dd*.018)*(viewMatrix*vec4(n0-nx,(n0-nx)*.4,n0-nz,0.)).xyz/e*.55);
      float st=vn(vec2(vW.y*1.7+n0*2.,vW.x*.12+vW.z*.12));diffuseColor.rgb=mix(mix(vec3(.050,.054,.070),vec3(.125,.120,.135),st),vec3(.80,.86,.95),sn);`)};
  return m;}
export function terrain(sx,sz,nx,nz,hf,m){const g=new THREE.PlaneGeometry(sx,sz,nx,nz);g.rotateX(-Math.PI/2);const p=g.attributes.position;for(let i=0;i<p.count;i++)p.setY(i,hf(p.getX(i),p.getZ(i)));g.computeVertexNormals();const o=new THREE.Mesh(g,m);o.receiveShadow=true;o.castShadow=true;return o;}
const ridge=(x,y)=>{let s=0,a=.5,f=1;for(let i=0;i<5;i++){s+=a*(1-Math.abs(vnoise(x*f+i*7,y*f+i*13)*2-1));a*=.5;f*=2.07;}return s;};
export const canyonH=(x,z)=>{const d=Math.abs(x),w=E.ios(clamp((d-7.5)/13));return -.2+(fbm(x*.3,z*.3)-.5)*.5+w*(10+22*Math.pow(ridge(x*.045+4,z*.038+z*.0+9),2))+clamp((d-20)/30)*10;};
export const peakH=(x,z)=>{const r=Math.hypot(x*.62,z);const far=Math.pow(ridge(x*.0125+3.3,z*.0125+8.1),3.2)*lerp(16,78,E.ios(clamp((Math.abs(x)-22-Math.max(0,-z)*.06)/70)))-22;const base=E.ios(clamp((r-20)/60));const ped=lerp(1.6,-18,E.ios(clamp((r-15)/16)))+(fbm(x*.25,z*.25)-.5)*2.2;return Math.max(ped,lerp(-18,far,base));};
// 云海
export function clouds(){const u={day,fogC,sunD,t:{value:0},lvl:{value:0}};
  const m=new THREE.ShaderMaterial({uniforms:u,vertexShader:`uniform float t;varying vec3 w;varying float hh;${NOISE}
    float H(vec2 p){float a=fb(p*.030+vec2(t*.012,0.)),b=fb(p*.095+vec2(-t*.02,t*.01));return pow(a,1.4)*13.+b*4.2-7.5;}
    varying vec3 nn;void main(){vec4 q=modelMatrix*vec4(position,1.);float e=1.6;hh=H(q.xz);nn=normalize(vec3(H(q.xz-vec2(e,0.))-H(q.xz+vec2(e,0.)),2.*e,H(q.xz-vec2(0.,e))-H(q.xz+vec2(0.,e))));q.y+=hh;w=q.xyz;gl_Position=projectionMatrix*viewMatrix*q;}`,
    fragmentShader:`uniform float day,t;uniform vec3 sunD,fogC;varying vec3 w,nn;varying float hh;${NOISE}void main(){vec3 s=normalize(sunD),v=normalize(w-cameraPosition);float dn=fb(w.xz*.42+t*.03)-.5;vec3 n=normalize(nn+vec3(dn,0.,dn)*.7);
      float dif=clamp(dot(n,normalize(s+vec3(0.,.35,0.)))*.5+.5,0.,1.);float fw=pow(clamp(dot(v,s),0.,1.),6.);float h=clamp((hh+4.)/9.,0.,1.);
      vec3 dc=mix(vec3(.12,.105,.25),vec3(1.02,.47,.31),pow(dif,1.6)*(.35+.65*h));dc+=vec3(1.5,.55,.14)*fw*(.2+.7*h);
      vec3 nc=mix(vec3(.010,.017,.045),vec3(.085,.125,.26),pow(dif,1.5)*(.25+.75*h));
      vec3 c=mix(nc,dc,day);float d=length(w-cameraPosition);c=mix(c,mix(fogC,fogC*1.5,fw*day),1.-exp(-d*d*.000022));gl_FragColor=vec4(c,1.);}`});
  const g=new THREE.PlaneGeometry(560,560,300,300);g.rotateX(-Math.PI/2);const o=new THREE.Mesh(g,m);o.frustumCulled=false;return {o,u};}
// 翻页牌：A 为当前页，B 为翻过后的页
const tx=new Map();
function page(txt,bg,fg,w,h){const k=[txt,bg,fg,w,h].join();if(tx.has(k))return tx.get(k);const W=1024,H=Math.round(1024*h/w);
  const t=canvasTex(W,H,(g)=>{g.fillStyle=bg;g.fillRect(0,0,W,H);const gr=g.createLinearGradient(0,0,0,H);gr.addColorStop(0,'rgba(255,255,255,.07)');gr.addColorStop(.5,'rgba(255,255,255,0)');gr.addColorStop(.502,'rgba(0,0,0,.16)');gr.addColorStop(1,'rgba(0,0,0,0)');g.fillStyle=gr;g.fillRect(0,0,W,H);
    if(txt){const n=txt.length;let s=H*(n>1?.72:.98);g.fillStyle=fg;g.textAlign='center';g.textBaseline='alphabetic';const f=()=>g.font=`700 ${s}px "Noto Sans"`;f();const mw=g.measureText(txt).width;if(mw>W*.86){s*=W*.86/mw;f();}const m=g.measureText('0');g.fillText(txt,W/2,H/2+m.actualBoundingBoxAscent/2);}});
  tx.set(k,t);return t;}
const half=(w,h,top)=>{const g=new THREE.PlaneGeometry(w,h/2);const uv=g.attributes.uv;for(let i=0;i<uv.count;i++)uv.setY(i,uv.getY(i)*.5+(top?.5:0));g.translate(0,top?h/4:-h/4,0);return g;};
export function flap(w,h,A,B,{open=false}={}){ // A/B: [文字, 底色, 字色]
  const root=new THREE.Group(),ems=[];const pm=(p)=>{const t=page(p[0],p[1],p[2],w,h);const m=mat(0xffffff,{map:t,roughness:.5,rim:.25,emissive:0xffffff,emissiveMap:t,emissiveIntensity:.3});ems.push(m);return m;};
  const mA=pm(A),mB=pm(B),bk=mat(0x0d0e11,{roughness:.6}),T=w*.016;
  const slab=(top,m)=>{const g=new THREE.Group();const b=mesh(new THREE.BoxGeometry(w,h/2-T*.35,T),bk,g,[0,(top?1:-1)*h/4,-T/2-.004*w]);mesh(half(w,h-T*.7,top),m,g);return g;};
  if(!open)root.add(slab(true,mB));root.add(slab(false,mA));
  const fl=new THREE.Group();root.add(fl);const fA=mesh(half(w,h-T*.7,true),mA,fl,[0,0,T*1.1]);const fB=mesh(half(w,h-T*.7,false),mB,fl,[0,0,0],null,[Math.PI,0,0]);fB.position.z=.0;mesh(new THREE.BoxGeometry(w,h/2-T*.35,T*.9),bk,fl,[0,h/4,T*.55]);
  const org=mat(C.orange,{roughness:.4,rim:.2,emissive:0xff5a00,emissiveIntensity:.5});ems.org=org;
  for(const s of [-1,1]){mesh(new THREE.CylinderGeometry(T*2.1,T*2.1,w*.055,20),org,root,[s*(w/2+w*.035),0,T*.4],null,[0,0,Math.PI/2]);mesh(new THREE.BoxGeometry(w*.035,h*1.03,T*3),bk,root,[s*(w/2+w*.043),0,-T*1.2]);}
  mesh(new THREE.BoxGeometry(w*1.12,w*.035,T*3),bk,root,[0,h/2+w*.02,-T*1.2]);mesh(new THREE.BoxGeometry(w*1.12,w*.035,T*3),bk,root,[0,-h/2-w*.02,-T*1.2]);
  mesh(new THREE.CylinderGeometry(T*.55,T*.55,w,10),bk,root,[0,0,T*1.0],null,[0,0,Math.PI/2]);
  return {root,fl,mA,mB,set(a){fl.rotation.x=a*Math.PI;},em(k,o=k){mA.emissiveIntensity=mB.emissiveIntensity=k;org.emissiveIntensity=o;}};}
export const flipE=x=>{x=clamp(x);if(x<.62){const q=x/.62;return q*q*q*.999;}const q=(x-.62)/.38;return 1-.075*Math.sin(q*Math.PI)*(1-q*.4);}; // 重力下落 + 一次小回弹
// 纸片：旧日历页随风飞起
export function papers(n=260){const r=rng(88),g=new THREE.PlaneGeometry(.34,.46),m=mat(0xffffff,{side:THREE.DoubleSide,roughness:.7,rim:.4,emissive:0xffffff,emissiveIntensity:.0}),o=new THREE.InstancedMesh(g,m,n),P=[];
  for(let i=0;i<n;i++){P.push([r(),r(),r(),r(),r(),r(),r()]);o.setColorAt(i,new THREE.Color([0xff5a00,0xf2f2f2,0xf2f2f2,0x1d1d1f,0xffa45a][i%5]));}o.frustumCulled=false;o.castShadow=true;const X=new THREE.Object3D();
  return {o,set(fn,s=1){for(let i=0;i<n;i++){const p=P[i],q=fn(p,i);if(!q){X.position.set(0,-999,0);}else{X.position.copy(q.p);X.rotation.set(q.a*(2+p[3]*5)+p[0]*6,q.a*(1+p[4]*4)+p[1]*6,p[2]*6);}X.scale.setScalar(s*(.6+p[5]*.8));X.updateMatrix();o.setMatrixAt(i,X.matrix);}o.instanceMatrix.needsUpdate=true;}};}
export function streaks(n=420){ // 飞雪 / 速度线：相机周围循环
  const r=rng(3),a=new Float32Array(n*4);for(let i=0;i<n*4;i++)a[i]=r();const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(n*3),3));g.setAttribute('s',new THREE.BufferAttribute(a,4));
  const u={t:{value:0},pxH:{value:1080},cam:{value:V(0,0,0)},wind:{value:V(1,-.6,0)},box:{value:24},k:{value:1},tint:{value:V(.7,.85,1.2)}};
  const m=new THREE.ShaderMaterial({uniforms:u,transparent:true,depthWrite:false,vertexShader:`attribute vec4 s;uniform float t,pxH,box,k;uniform vec3 cam,wind;varying float a;void main(){vec3 p=s.xyz*box+wind*t*(.7+.6*s.w)+vec3(sin(t+s.w*40.),0.,cos(t*1.2+s.x*40.))*.3;p=mod(p-cam,box)-box*.5+cam;vec4 mv=viewMatrix*vec4(p,1.);gl_Position=projectionMatrix*mv;float z=max(-mv.z,.05);gl_PointSize=clamp((.012+.02*s.w)*pxH*projectionMatrix[1][1]/z,1.3,40.);a=k*smoothstep(.3,1.5,z)*smoothstep(box*.5,box*.3,z)*.8;}`,
    fragmentShader:'varying float a;uniform vec3 tint;void main(){float r=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(tint,a*smoothstep(1.,.1,r));if(gl_FragColor.a<.004)discard;}'});
  const o=new THREE.Points(g,m);o.frustumCulled=false;o.renderOrder=20;return {o,u};}
