// 雪原、松林、天空、粒子
import * as THREE from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {G,mat,rng,vnoise,fbm,clamp,lerp,V,E} from './lib.js';
export const FOG=new THREE.Color(.040,.088,.20);
const NOISE=`float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}`;
export const height=(x,z,flat=14)=>{const r=Math.hypot(x,z);return (fbm(x*.05+20,z*.05+11)-.42)*7*E.ios(clamp((r-flat*.6)/(flat*1.6)))+(fbm(x*.35,z*.35)-.5)*.28*clamp(.25+r/18);};
export const corridorX=z=>Math.sin(z*.11)*4.2+Math.sin(z*.047+1)*3;
export const heightC=(x,z)=>{const d=Math.abs(x-corridorX(z));return (fbm(x*.07+3,z*.07+40)-.42)*4*E.ios(clamp((d-2.5)/9))+E.ios(clamp((d-4)/22))*5+(fbm(x*.4,z*.4)-.5)*.3;};
export function snowMat(){
  const m=new THREE.MeshStandardMaterial({color:0xcfdcf2,roughness:.88});
  m.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vW;').replace('#include <project_vertex>','#include <project_vertex>\nvW=(modelMatrix*vec4(transformed,1.)).xyz;');
    s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vW;'+NOISE)
    .replace('#include <normal_fragment_maps>',`float dd=length(vViewPosition);float ka=.30*exp(-dd*.045);vec2 q=vW.xz*3.1;float n0=vn(q)+.5*vn(q*3.3);float nx=vn(q+vec2(.18,0))+.5*vn((q+vec2(.18,0))*3.3);float nz=vn(q+vec2(0,.18))+.5*vn((q+vec2(0,.18))*3.3);
      normal=normalize(normal+ka*(viewMatrix*vec4(n0-nx,0.,n0-nz,0.)).xyz*1.6);`)
    .replace('#include <opaque_fragment>',`vec2 sp=vW.xz*34.;vec2 ci=floor(sp);float hs=h21(ci);vec3 vd=normalize(cameraPosition-vW);float gl=step(.985,hs)*smoothstep(.32,.0,length(fract(sp)-.5))*pow(.5+.5*sin(hs*900.+dot(vd,vec3(41.,13.,37.))*3.),10.)*exp(-dd*.10);
      outgoingLight+=vec3(.75,.9,1.3)*gl*1.6;outgoingLight+=vec3(.012,.03,.085)*(1.-saturate(normal.y));\n#include <opaque_fragment>`);};
  return m;
}
export function ground(size,seg,hf,m){const g=new THREE.PlaneGeometry(size,size,seg,seg);g.rotateX(-Math.PI/2);const p=g.attributes.position;
  for(let i=0;i<p.count;i++)p.setY(i,hf(p.getX(i),p.getZ(i)));g.computeVertexNormals();const o=new THREE.Mesh(g,m);o.receiveShadow=true;return o;}
function pineGeo(seed){
  const r=rng(seed),pos=[],colr=[],T=6,S=22;const put=(p,c)=>{pos.push(...p);colr.push(...c);};
  const green=k=>[.016+.02*k,.085+.07*k,.080+.05*k],snow=[.74,.84,1.0];
  for(let t=0;t<T;t++){const k=t/(T-1),R=lerp(1.25,.36,Math.pow(k,.85)),y0=.55+t*.72,hh=lerp(1.35,1.0,k);const off=r()*6;
    const ring=(rr,dy,jag)=>Array.from({length:S},(_,i)=>{const a=i/S*Math.PI*2+off,j=1+jag*((i%2?-.17:.10)+.1*(r()-.5));return [Math.cos(a)*R*rr*j,y0+hh*(1-rr)*.92+dy*(i%2?1:-1)*jag-(rr>.9?.05:0),Math.sin(a)*R*rr*j];});
    const top=[0,y0+hh,0],a=ring(.42,0,.2),b=ring(.78,.02,.9),c=ring(1,.05,1),u=ring(.25,0,0).map(p=>[p[0],y0+.12,p[2]]);
    for(let i=0;i<S;i++){const j=(i+1)%S,sn=r()>.42?snow:green(1.4),g1=green(r()),g0=green(0).map(x=>x*.5);
      put(top,snow);put(a[j],snow);put(a[i],snow);
      for(const [P,Q,c1,c2] of [[a,b,snow,sn],[b,c,sn===snow&&r()>.55?snow.map(x=>x*.7):g1,g1],[c,u,g0,g0]]){put(P[i],c1);put(P[j],c1);put(Q[j],c2);put(P[i],c1);put(Q[j],c2);put(Q[i],c2);}}
  }
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('color',new THREE.Float32BufferAttribute(colr,3));g.computeVertexNormals();
  const tr=new THREE.CylinderGeometry(.11,.15,.9,8).toNonIndexed();tr.translate(0,.3,0);tr.deleteAttribute('uv');tr.setAttribute('color',new THREE.Float32BufferAttribute(Array(tr.attributes.position.count).fill([.05,.03,.025]).flat(),3));
  return mergeGeometries([g,tr]);
}
let PG=null;
export function forest(list){ // list: [x,y,z,scale]
  PG??=[1,2,3].map(pineGeo);const m=mat(0xffffff,{vertexColors:true,roughness:.92,rim:.5,envMap:null});const grp=new THREE.Group();
  PG.forEach((g,k)=>{const L=list.filter((_,i)=>i%3===k);if(!L.length)return;const im=new THREE.InstancedMesh(g,m,L.length),o=new THREE.Object3D();
    L.forEach(([x,y,z,s],i)=>{const r=rng(i*31+k+7);o.position.set(x,y-.15,z);o.rotation.set((r()-.5)*.06,r()*6.3,(r()-.5)*.06);o.scale.set(s*(.9+r()*.25),s*(.92+r()*.3),s*(.9+r()*.25));o.updateMatrix();im.setMatrixAt(i,o.matrix);});
    im.castShadow=im.receiveShadow=true;im.frustumCulled=false;grp.add(im);});return grp;}
export function ridges(){ // 远山
  const g=new THREE.Group();[[150,20,.9],[215,38,.75]].forEach(([R,H,k],q)=>{const S=260,pos=[],colr=[],idx=[];
    for(let i=0;i<=S;i++){const a=i/S*Math.PI*2,x=Math.cos(a)*R,z=Math.sin(a)*R,h=6+H*Math.pow(fbm(Math.cos(a)*4+q*9+5,Math.sin(a)*4+3),1.4)*1.7+vnoise(i*.7,q)*3.2;pos.push(x,-6,z,x*1.0,h*.55,z,x*1.03,h,z*1.03);const c=FOG;for(const f of [1.05,1.25,1.9])colr.push(c.r*f*k,c.g*f*k,c.b*f*k);}
    for(let i=0;i<S;i++)for(let j=0;j<2;j++){const a=i*3+j,b=a+3;idx.push(a,b,a+1,a+1,b,b+1);}
    const G2=new THREE.BufferGeometry();G2.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));G2.setAttribute('color',new THREE.Float32BufferAttribute(colr,3));G2.setIndex(idx);
    g.add(new THREE.Mesh(G2,new THREE.MeshBasicMaterial({vertexColors:true,fog:false,side:THREE.DoubleSide})));});return g;}
export function sky(){
  const u={mD:{value:V(0,.3,-1)},mR:{value:.06},aur:{value:.6},t:{value:0},mK:{value:1},hz:{value:FOG}};
  const m=new THREE.ShaderMaterial({uniforms:u,side:THREE.BackSide,depthWrite:false,fog:false,
    vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader:`varying vec3 d;uniform vec3 mD,hz;uniform float mR,aur,t,mK;${NOISE}
    float f3(vec2 p){return vn(p)*.5+vn(p*2.03+3.)*.28+vn(p*4.1+7.)*.14+vn(p*8.3)*.08;}
    void main(){vec3 r=normalize(d);float y=max(r.y,0.);
      vec3 c=mix(hz*1.25,vec3(.009,.022,.070),1.-exp(-y*4.2));c=mix(c,vec3(.0035,.007,.026),smoothstep(.35,1.,y));
      vec3 a=abs(r);vec2 uv;float fc;if(a.z>=a.x&&a.z>=a.y){uv=r.xy/a.z;fc=r.z>0.?1.:2.;}else if(a.x>=a.y){uv=r.zy/a.x;fc=r.x>0.?3.:4.;}else{uv=r.xz/a.y;fc=5.;}
      float st=0.;for(int k=0;k<2;k++){vec2 q=uv*(k==0?46.:95.)+fc*17.;vec2 id=floor(q);float h=h21(id);vec2 o=vec2(h21(id+7.),h21(id+13.))*.7+.15;float s=length(fract(q)-o);float br=step(k==0?.80:.72,h);st+=br*smoothstep(k==0?.075:.09,0.,s)*(k==0?2.4:.7)*(.55+.45*sin(t*(2.+h*5.)+h*90.))*fract(h*77.);}
      c+=vec3(.75,.87,1.)*st*smoothstep(.02,.22,r.y);
      if(aur>0.){float az=atan(r.x,-r.z);float w=az*2.2+.35*sin(az*3.+t*.25);float b1=.20+.07*sin(w*1.7+t*.2)+.05*f3(vec2(w*2.,t*.12));float k1=smoothstep(b1-.02,b1+.015,r.y)*exp(-(r.y-b1)*7.);k1*=.45+.55*pow(vn(vec2(w*13.+t*.35,1.)),1.5)+.35*vn(vec2(w*34.,t*.3));k1*=smoothstep(.15,.7,f3(vec2(w*.9+4.,t*.05)));
        c+=aur*k1*mix(vec3(.05,.55,.36),vec3(.20,.16,.62),clamp((r.y-b1)*4.2,0.,1.))*.75;}
      vec3 md=normalize(mD);float ca=acos(clamp(dot(r,md),-1.,1.));vec3 ux=normalize(cross(vec3(0,1,0),md)),uy=cross(md,ux);vec2 mp=vec2(dot(r,ux),dot(r,uy))/sin(mR);float e=smoothstep(1.015,.985,ca/mR);
      if(e>0.){float mr=f3(mp*1.7+4.);float cr=f3(mp*5.5+9.);vec3 mc=vec3(1.10,.97,.74)*(.50+.62*smoothstep(.64,.34,mr))*(.90+.2*cr);mc*=.80+.2*sqrt(max(0.,1.-dot(mp,mp)));c=mix(c,mc*.86*mK,e);}
      c+=mK*vec3(.42,.55,.85)*(.26*exp(-max(ca-mR,0.)*9.)+.32*exp(-max(ca-mR,0.)/mR*3.5))*(1.-e*.85);
      gl_FragColor=vec4(c,1.);}`});
  const o=new THREE.Mesh(new THREE.SphereGeometry(400,48,32),m);o.frustumCulled=false;o.renderOrder=-10;return {o,u};}
const PF=`varying float a;varying vec3 vc;void main(){float r=length(gl_PointCoord-.5)*2.;float k=smoothstep(1.,.1,r);gl_FragColor=vec4(vc,a*k);if(gl_FragColor.a<.003)discard;}`;
const pmat=(u,vs,add)=>new THREE.ShaderMaterial({uniforms:{t:{value:0},pxH:{value:1080},...u},transparent:true,depthWrite:false,blending:add?THREE.AdditiveBlending:THREE.NormalBlending,vertexShader:vs,fragmentShader:PF});
const pts=(n,seed,m)=>{const r=rng(seed),a=new Float32Array(n*4);for(let i=0;i<n*4;i++)a[i]=r();const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(n*3),3));g.setAttribute('s',new THREE.BufferAttribute(a,4));const o=new THREE.Points(g,m);o.frustumCulled=false;o.renderOrder=20;return o;};
const PS=`gl_Position=projectionMatrix*mv;float z=max(-mv.z,.05);`;
// 降雪：以相机为中心循环的体积
export function snowfall(n=2600){const u={cam:{value:V(0,0,0)},wind:{value:V(.5,0,.2)},box:{value:22},k:{value:1}};
  const m=pmat(u,`attribute vec4 s;uniform float t,pxH,box,k;uniform vec3 cam,wind;varying float a;varying vec3 vc;void main(){vec3 p=s.xyz*box;p.y-=t*(1.1+s.w*.9);p.xz+=wind.xz*t+vec2(sin(t*1.3+s.w*40.),cos(t*1.1+s.x*40.))*.25;p=mod(p-cam,box)-box*.5+cam;vec4 mv=viewMatrix*vec4(p,1.);${PS}
    float r=(.012+.018*s.w);gl_PointSize=clamp(r*pxH*projectionMatrix[1][1]/z,1.3,46.);a=k*smoothstep(.25,1.4,z)*smoothstep(box*.5,box*.3,z)*.85*min(1.,1.7/gl_PointSize+.55);vc=vec3(.80,.90,1.15);}`);
  return {o:pts(n,3,m),u:m.uniforms};}
// 雪浪：t0 时刻从 o 点贴地向外炸开
export function burst(n=1800,seed=9){const u={o:{value:V(0,0,0)},pw:{value:1},up:{value:1},r0:{value:.3},k:{value:1},tint:{value:V(.75,.86,1.1)}};
  const m=pmat(u,`attribute vec4 s;uniform float t,pxH,pw,up,r0,k;uniform vec3 o,tint;varying float a;varying vec3 vc;void main(){float g=s.x*6.2832,L=.7+1.5*s.w,q=clamp(t/L,0.,1.);float e=1.-exp(-t*(2.2+2.*s.y));vec3 p=o+vec3(cos(g),0,sin(g))*(r0+pw*(1.2+4.2*s.y)*e);p.y+=up*(.2+2.2*s.z*s.z)*e*1.2-t*t*.55*s.z+.05;p.y=max(p.y,o.y+.02);vec4 mv=viewMatrix*vec4(p,1.);${PS}
    float r=(.016+.09*s.z*s.y+.06*q);gl_PointSize=clamp(r*pxH*projectionMatrix[1][1]/z,1.,150.);a=t<=0.?0.:k*(1.-q)*(1.-q)*mix(.75,.16,smoothstep(.05,.2,r));vc=tint;}`);
  const ob=pts(n,seed,m);return {o:ob,u:m.uniforms,at(t){m.uniforms.t.value=t;ob.visible=t>0&&t<2.4;}};}
// 金色光屑：从礼盒 / 光树散出
export function sparks(n=900,seed=21){const u={o:{value:V(0,0,0)},sp:{value:1},k:{value:1}};
  const m=pmat(u,`attribute vec4 s;uniform float t,pxH,sp,k;uniform vec3 o;varying float a;varying vec3 vc;void main(){float g=s.x*6.2832,L=.8+1.6*s.w,q=clamp(t/L,0.,1.);float e=1.-exp(-t*2.6);vec3 dir=normalize(vec3(cos(g)*s.y,.35+s.z*1.4,sin(g)*s.y));vec3 p=o+dir*sp*(1.+3.*s.w)*e;p.y-=t*t*.5;p.x+=sin(t*3.+s.w*30.)*.1;vec4 mv=viewMatrix*vec4(p,1.);${PS}
    gl_PointSize=clamp((.014+.02*s.y)*pxH*projectionMatrix[1][1]/z,1.5,60.);a=t<=0.?0.:k*(1.-q)*(.6+.4*sin(t*18.+s.x*60.));vc=mix(vec3(3.2,1.1,.25),vec3(3.,2.1,1.0),s.z);}`,true);
  const ob=pts(n,seed,m);return {o:ob,u:m.uniforms,at(t){m.uniforms.t.value=t;ob.visible=t>0&&t<2.4;}};}
// 光轨圣诞树
export const TREE={H:19,R:6.9,N:6.5,y0:1.6};
export const helix=(k,T=TREE)=>{const r=T.R*Math.pow(1-k,.92)+.02,a=k*T.N*Math.PI*2-.6;return V(Math.cos(a)*r,T.y0+T.H*k,Math.sin(a)*r);};
export function lightTree(){
  const g=new THREE.Group();const curve=new (class extends THREE.Curve{getPoint(k,v=V()){return v.copy(helix(k));}getPointAt(k,v){return this.getPoint(k,v);}getTangentAt(k,v){return this.getTangent(k,v);}})();
  const mk=(r,add)=>{const geo=new THREE.TubeGeometry(curve,1500,r,6);const u={u:{value:0},t:{value:0},k:{value:1}};
    const m=new THREE.ShaderMaterial({uniforms:u,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,vertexShader:'varying vec2 q;void main(){q=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
      fragmentShader:`varying vec2 q;uniform float u,t,k;void main(){if(q.x>u)discard;float d=u-q.x;float hd=exp(-d*26.);float fl=.75+.25*sin(q.x*420.-t*7.);vec3 c=mix(vec3(1.9,.72,.13),vec3(3.6,2.5,1.4),hd)*fl;c*=${add?'.16':'1.'};gl_FragColor=vec4(c*k,1.);}`});
    const o=new THREE.Mesh(geo,m);o.frustumCulled=false;o.renderOrder=10;g.add(o);return u;};
  const uA=mk(.055,false),uB=mk(.19,true);
  // 树身光粒：随光轨高度逐层亮起
  const u={u:{value:0},H:{value:TREE.H},R:{value:TREE.R},y0:{value:TREE.y0},k:{value:1}};
  const m=pmat(u,`attribute vec4 s;uniform float t,pxH,u,H,R,y0,k;varying float a;varying vec3 vc;void main(){float h=1.-sqrt(s.y);float r=R*pow(1.-h,.92)*(.35+.65*sqrt(s.z));float g=s.x*6.2832+t*.10;vec3 p=vec3(cos(g)*r,y0+H*h-(1.-exp(-0.))*0.-r*.12+.25*sin(t*.8+s.w*30.),sin(g)*r);vec4 mv=modelViewMatrix*vec4(p,1.);${PS}
    float on=smoothstep(0.,.05,u-h);gl_PointSize=clamp((.022+.045*s.w*s.w)*pxH*projectionMatrix[1][1]/z,1.6,40.);float tw=.35+.65*pow(.5+.5*sin(t*(2.+4.*s.w)+s.x*80.),3.);a=on*tw*k;float c=fract(s.w*7.3);vc=c<.55?vec3(.25,1.05,.55):c<.88?vec3(2.2,1.15,.35):vec3(2.4,.55,.12);}`,true);
  const o=pts(3600,77,m);g.add(o);
  // 挂饰
  const r=rng(4),orn=[],cs=[[2.4,.55,.06],[2.2,1.35,.45],[2.1,.16,.10],[1.5,1.75,2.2]];const sg=new THREE.SphereGeometry(1,18,14);
  for(let i=0;i<46;i++){const k=Math.pow((i+.5)/46,1.25)*.93+.01,p=helix(k);const c=cs[i%4];const q=new THREE.Mesh(sg,new THREE.MeshBasicMaterial({color:new THREE.Color(...c).multiplyScalar(.8)}));q.position.set(p.x,p.y-.30,p.z);q.userData={k,s:.13+.11*(1-k)*(0.7+.6*r())};g.add(q);orn.push(q);}
  return {o:g,set(x,t,k=1){for(const q of [uA,uB]){q.u.value=x;q.t.value=t;q.k.value=k;}m.uniforms.u.value=x;m.uniforms.t.value=t;m.uniforms.k.value=k;
    for(const q of orn){const e=E.spring(clamp((x-q.userData.k)*16));q.visible=e>.01;q.scale.setScalar(Math.max(.001,q.userData.s*e));}}};}
// 树顶星芒
export function star(){const u={k:{value:1},t:{value:0},rot:{value:0}};const m=new THREE.ShaderMaterial({uniforms:u,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,
  vertexShader:'varying vec2 q;void main(){q=uv*2.-1.;vec4 c=modelViewMatrix*vec4(0,0,0,1);float s=length(modelMatrix[0].xyz);gl_Position=projectionMatrix*(c+vec4(position.xy*s,0,0));}',
  fragmentShader:`varying vec2 q;uniform float k,t;void main(){float r=length(q);vec2 a=abs(q);vec2 d=abs(mat2(.707,-.707,.707,.707)*q);float f=1.5*(exp(-a.x*(55.+a.y*260.))*exp(-a.y*3.6)+exp(-a.y*(55.+a.x*260.))*exp(-a.x*3.6))+.6*(exp(-d.x*(80.+d.y*400.))*exp(-d.y*8.)+exp(-d.y*(80.+d.x*400.))*exp(-d.x*8.));float g=.05/(r*r*9.+.05);vec3 c=vec3(1.5,1.05,.55)*f*.9+vec3(1.3,.5,.12)*g*.34;c*=smoothstep(1.,.55,r);gl_FragColor=vec4(c*k,1.);}`});
  const o=new THREE.Mesh(new THREE.PlaneGeometry(2,2),m);o.frustumCulled=false;o.renderOrder=30;return {o,u};}
// 自由轨迹光带（追逐 / 月亮镜头）
export function ribbon(n=60,w=.05){const g=new THREE.BufferGeometry(),pos=new Float32Array(n*2*3),al=new Float32Array(n*2),idx=[];for(let i=0;i<n-1;i++){const a=i*2;idx.push(a,a+1,a+2,a+1,a+3,a+2);}
  g.setAttribute('position',new THREE.BufferAttribute(pos,3));g.setAttribute('al',new THREE.BufferAttribute(al,1));g.setIndex(idx);
  const m=new THREE.ShaderMaterial({transparent:true,depthWrite:false,side:THREE.DoubleSide,blending:THREE.AdditiveBlending,uniforms:{k:{value:1}},vertexShader:'attribute float al;varying float a;void main(){a=al;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying float a;uniform float k;void main(){gl_FragColor=vec4(vec3(2.6,1.05,.22)*a*a*k,1.);}'});
  const o=new THREE.Mesh(g,m);o.frustumCulled=false;o.renderOrder=9;const S=V(),D=V(),C2=V();
  return {o,m,set(fn,t,dt,cam){for(let i=0;i<n;i++){const k=i/(n-1),p=fn(t-k*dt),p2=fn(t-k*dt-.02);D.copy(p).sub(p2);C2.copy(cam).sub(p);S.crossVectors(D,C2).normalize().multiplyScalar(w*(1-k*.7));pos.set([p.x+S.x,p.y+S.y,p.z+S.z,p.x-S.x,p.y-S.y,p.z-S.z],i*6);al[i*2]=al[i*2+1]=(1-k);}g.attributes.position.needsUpdate=g.attributes.al.needsUpdate=true;}};}

// 鹿的叹气白雾
export function breath(){const m=pmat({o:{value:V(0,0,0)},d:{value:V(1,0,0)}},`attribute vec4 s;uniform float t,pxH;uniform vec3 o,d;varying float a;varying vec3 vc;void main(){float q=clamp((t-s.w*.28)/1.0,0.,1.);float e=1.-exp(-q*3.);vec3 p=o+d*e*(.35+.35*s.x)+(s.xyz-.5)*(.05+.42*e)+vec3(0,.16*q*q,0);vec4 mv=viewMatrix*vec4(p,1.);${PS}
  gl_PointSize=clamp((.03+.13*e)*pxH*projectionMatrix[1][1]/z,1.,220.);a=q<=0.?0.:.13*(1.-q)*smoothstep(0.,.08,q);vc=vec3(.75,.88,1.15);}`);
  const o=pts(70,55,m);return {o,u:m.uniforms};}
