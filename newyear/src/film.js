// 《翻篇》2026 → 2027：28 s，120 BPM 4/4，1 拍 = 0.5 s = 12 帧，切点与翻牌全部落在拍上
import * as THREE from 'three';
import {clamp,lerp,E,seg,pulse,rng,V,C,G,glow,mesh,mat} from '../../christmas/src/lib.js';
import {makeCraft,drawLogo} from '../../christmas/src/craft.js';
import {makePost} from '../../christmas/src/post.js';
import {burst,ribbon} from '../../christmas/src/world.js';
import {makeUrban,makePilot} from './urban.js';
import * as S from './set.js';
const Q=new URLSearchParams(location.search),SC=+(Q.get('scale')||1),N=+(Q.get('n')||8),EN=Q.get('lang')==='en',MODE=Q.get('mode')||'full',FF=EN?'"Noto Sans"':'"Noto Sans SC"';
const W=Math.round(1920*SC),H=Math.round(1080*SC),DUR=28,FPS=24;window.__comp={width:W,height:H,fps:FPS,duration:DUR};
const cv=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c;};
const out=cv(W,H);document.body.appendChild(out);const g2=out.getContext('2d');
const CUTS=[0,4,4.5,5,5.5,6,7.5,9,10,11,12.25,13,14,16.5,18,20.5];
const shotAt=t=>{let s=0;CUTS.forEach((c,i)=>{if(t>=c-1e-6)s=i;});return s;};
const FL0=13.70,FLD=.484; // 全屏翻页：14.00 s 触底
let R,post,scene,cam,A={},flipPass;
const GR='#1D1D1F',WH='#F3F4F6',OR='#FF5A00';
async function init(){
  await Promise.all(['500','700'].flatMap(w=>[document.fonts.load(`${w} 80px "Noto Sans SC"`,'新年快乐的一想飞去哪儿最后十秒翻篇。，？ 0123456789 URBAN'),document.fonts.load(`${w} 80px "Noto Sans"`,'ABCxyz0123456789')]));
  if(MODE==='text')return;
  R=new THREE.WebGLRenderer({antialias:false,preserveDrawingBuffer:true});R.setPixelRatio(1);R.setSize(W,H,false);R.toneMapping=THREE.NoToneMapping;R.outputColorSpace=THREE.LinearSRGBColorSpace;R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFSoftShadowMap;R.shadowMap.autoUpdate=false;
  post=makePost(R,W,H);scene=new THREE.Scene();cam=new THREE.PerspectiveCamera(35,W/H,.06,1400);
  const env=d=>{const s=new THREE.Scene(),k=S.sky();S.day.value=d;S.sunD.value.set(.3,.1,-1);s.add(k.o);const p=(c,i,sz,ps)=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(...sz),glow(c,i));m.material.side=2;m.position.set(...ps);m.lookAt(0,0,0);s.add(m);};
    if(!d){p(0xb8ccff,3.0,[9,3],[-4,9,-5]);p(0xcfe0ff,2.0,[2.5,9],[10,3,3]);p(0xff8a3a,1.8,[2.5,7],[-10,2,4]);}else p(0xffffff,1.2,[10,4],[3,9,4]);
    const f=new THREE.Mesh(new THREE.CircleGeometry(60,24),glow(d?0xffb890:0x31457a,d?.55:.12));f.rotation.x=-Math.PI/2;f.position.y=-3;s.add(f);return new THREE.PMREMGenerator(R).fromScene(s,.02,.1,900).texture;};
  A.envN=env(0);A.envD=env(1);G.env=A.envN;
  scene.fog=new THREE.FogExp2(0,.008);A.sky=S.sky();scene.add(A.sky.o);
  A.sun=new THREE.DirectionalLight(0xffffff,2);A.sun.castShadow=true;A.sun.shadow.mapSize.set(2048,2048);A.sun.shadow.bias=-.0007;A.sun.shadow.normalBias=.03;A.sun.shadow.radius=3;scene.add(A.sun,A.sun.target);
  A.hemi=new THREE.HemisphereLight(0xffffff,0xffffff,1);A.fill=new THREE.DirectionalLight(0xffffff,.5);A.p1=new THREE.PointLight(0xff8030,0,0,1.7);A.p2=new THREE.PointLight(0xffc890,0,0,1.8);scene.add(A.hemi,A.fill,A.fill.target,A.p1,A.p2);
  const rk=S.rockMat();
  // 雪山峡谷 + 倒计时翻牌
  const cn=A.canyon=new THREE.Group();scene.add(cn);{const g=S.terrain(130,190,190,270,(x,z)=>S.canyonH(x,z+40),rk);g.position.z=40;cn.add(g);}
  A.cards=[];for(let k=0;k<10;k++){const n=String(10-k),front=k===6||k===7,f=S.flap(6.6,8.6,front?['',GR,WH]:[n,GR,WH],front?[n,OR,'#fff']:['',OR,'#fff'],{open:k===9});f.root.scale.setScalar(k===9?1.12:1);cn.add(f.root);A.cards.push(f);}
  // 云海之上的巨型翻页钟
  const mt=A.mount=new THREE.Group();scene.add(mt);A.terr=S.terrain(620,620,330,330,S.peakH,rk);mt.add(A.terr);A.cl=S.clouds();A.cl.o.position.y=-7;mt.add(A.cl.o);
  A.mon=new THREE.Group();mt.add(A.mon);A.big=[['2','2'],['0','0'],['2','2'],['6','7']].map(([a,b],i)=>{const f=S.flap(8.6,14,[a,GR,WH],[b,GR,i===3?OR:WH]);f.root.position.set([-16.4,-6.2,6.2,16.4][i],9,0);A.mon.add(f.root);return f;});
  mesh(new THREE.BoxGeometry(46,1.1,3.4),mat(0x17181c,{roughness:.6}),A.mon,[0,1.1,-.4]);
  {const g=new THREE.IcosahedronGeometry(1,5),p=g.attributes.position,v=V(0,0,0);for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i);const n=1+.16*Math.sin(v.x*7+v.z*3)*Math.cos(v.y*5+v.z*6)+.07*Math.sin(v.x*17+v.y*13);v.multiplyScalar(n);if(v.y>.55)v.y=.55+(v.y-.55)*.08;p.setXYZ(i,v.x,v.y,v.z);}g.computeVertexNormals();A.ledge=mesh(g,rk,mt,[0,0,0],[5.2,6,4.2]);}
  // 飞行器
  A.u=makeUrban();A.st=makeCraft();A.pro=makeCraft({pro:true});for(const c of [A.st,A.pro]){const p=makePilot({seated:true,accent:c===A.st});p.root.scale.setScalar(.92);p.root.position.set(0,.44,-.2);c.body.add(p.root);c.pilot=p;}
  scene.add(A.u.root,A.st.root,A.pro.root);
  A.b1=burst(2200,9);A.b2=burst(1600,5);A.fall=S.streaks();A.pap=S.papers();A.ribs=[ribbon(90,.05),ribbon(90,.05),ribbon(90,.05)];scene.add(A.b1.o,A.b2.o,A.fall.o,A.pap.o,...A.ribs.map(r=>r.o));
  A.mats=new Set();scene.traverse(o=>{for(const m of [].concat(o.material||[]))if(m.envMap)A.mats.add(m);});
  // 全屏翻页
  const cN=cv(W,H),cD=cv(W,H),tN=new THREE.CanvasTexture(cN),tD=new THREE.CanvasTexture(cD);const fm=new THREE.ShaderMaterial({depthTest:false,uniforms:{n:{value:tN},d:{value:tD},a0:{value:0},a1:{value:0},asp:{value:W/H}},vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}',
    fragmentShader:`varying vec2 v;uniform sampler2D n,d;uniform float a0,a1;void main(){vec3 acc=vec3(0.);for(int k=0;k<10;k++){float a=mix(a0,a1,(float(k)+.5)/10.)*3.14159265;vec2 q=v-.5;float P=.95,c=cos(a),s=sin(a);
      vec3 o=q.y>0.?texture2D(d,v).rgb:texture2D(n,v).rgb;if(q.y>0.)o*=mix(.42,1.,smoothstep(0.,1.5,a));else o*=1.-.72*smoothstep(1.2,3.05,a)*(1.-smoothstep(3.05,3.14,a));
      float S=q.y/(c+P*q.y*s);float w=1.-P*S*s;if(S>0.&&S<.5&&w>.02){float x=q.x*w;if(abs(x)<.5){bool fr=a<1.5708;vec3 f=fr?texture2D(n,vec2(x+.5,.5+S)).rgb:texture2D(d,vec2(x+.5,.5-S)).rgb;f*=fr?mix(1.,.34,s):mix(1.,.78,s);f+=smoothstep(.494,.499,S)*vec3(.5,.24,.10)*s;o=f;}}
      float hg=smoothstep(.0036,.0022,abs(q.y));o=mix(o,vec3(.02),hg*min(1.,min(a,1.)*4.)*step(a,3.1415)*(1.-smoothstep(3.0,3.14,a)*.0));acc+=o;}gl_FragColor=vec4(acc/10.,1.);}`});
  const fs=new THREE.Scene(),fq=new THREE.Mesh(new THREE.PlaneGeometry(2,2),fm);fq.frustumCulled=false;fs.add(fq);const fc=new THREE.OrthographicCamera(-1,1,1,-1,0,1);
  flipPass=(a0,a1)=>{tN.needsUpdate=tD.needsUpdate=true;fm.uniforms.a0.value=a0;fm.uniforms.a1.value=a1;R.setRenderTarget(null);R.render(fs,fc);g2.drawImage(R.domElement,0,0);};flipPass.n=cN.getContext('2d');flipPass.d=cD.getContext('2d');
}
const hand=(t,k)=>V(Math.sin(t*1.7)*.6+Math.sin(t*2.9+1)*.4,Math.sin(t*2.1+2)*.6+Math.sin(t*3.3)*.3,0).multiplyScalar(k);
const shake=(t,t0,k)=>{const a=pulse(t,t0,.16)*k;return V(Math.sin(t*71)*a,Math.sin(t*83+1)*a,0);};
const spinU=t=>{const s=Math.max(0,t-4.95);return s<1?20*s*s:20+40*(s-1);};
// 峡谷航线
const cz=(t,off)=>((t-6-off)/.5)*9, amp=sh=>sh===6?0:2.3;
const cpath=(t,sh)=>{const off=sh===7?.06:.42,z=cz(t,off),A0=amp(sh);let x=-A0*Math.cos(Math.PI*z/9),y=2.5+.25*Math.sin(t*4);if(sh===6)x=.2*Math.sin(t*3);if(sh===8){const k=clamp((z-72)/9);x*=1-E.ios(clamp((z-73)/6));y=lerp(y,6.6,E.ios(k));}return V(x,y,z);};
const LEDGE=V(-9.5,7.2,55);
const camM=t=>{const k=E.sine(clamp((t-13)/3.5));return {p:V(0,lerp(9,10.2,k),lerp(52,46,k)),q:V(0,lerp(9,9.9,k),0),fov:33,ap:0,f:50};};
const form=(t,i)=>{const s=t-18,z=-15*s;const j=seg(t,18.15,19.5,E.outC),j2=seg(t,18.9,20.3,E.outC);
  if(i===0)return V(.15*Math.sin(t*1.7),9+.18*Math.sin(t*1.3),z);
  if(i===1)return V(-3.4+.12*Math.sin(t*1.5+1),lerp(1.0,8.55,j)+.15*Math.sin(t*1.6+1),z+lerp(5.0,1.9,j));
  return V(3.6+.12*Math.sin(t*1.4+2),lerp(11.2,lerp(9.9,8.75,seg(t,20.6,22.3,E.ios)),j2)+.15*Math.sin(t*1.5+2),z+lerp(34,lerp(7.6,2.2,seg(t,20.4,22.3,E.ios)),j2));};
const fly=(o,v,roll,pitch)=>o.rotation.set(pitch,Math.atan2(v.x,v.z),roll,'YXZ');
function state(t,sh){
  const {u,st,pro}=A,D=sh>=12;let c;const L={sun:V(-6,9,4),sunI:1.0,sunC:0x9db8ff,hemi:.42,hC:[0x5474c8,0x141c38],fill:.18,fC:0xa8c0ff,p1:0,p1p:V(0,0,0),p2:0,p2p:V(0,0,0),fog:.0085,ext:9,foc:V(0,0,0),sky:V(0,.075,-1),ex:1.35,bl:.085};
  if(D)Object.assign(L,{sun:V(-.5,1.5,-6),sunI:3.4,sunC:0xff9a50,hemi:.62,hC:[0x7f98f0,0xb06a58],fill:.42,fC:0xffd2bc,fog:.0036,ex:1.02,bl:.07});
  S.day.value=D?1:0;G.rim.value.setRGB(...(D?[1.0,.52,.24]:[.30,.46,.95]));G.rimK.value=D?1.15:.95;
  A.canyon.visible=sh>=5&&sh<=8;A.mount.visible=!A.canyon.visible;A.ledge.visible=sh<=4;A.mon.visible=sh<14;A.terr.position.set(0,0,0);A.cl.o.position.set(0,-7,0);
  u.root.visible=true;st.root.visible=pro.root.visible=sh>=14;A.b1.o.visible=A.b2.o.visible=false;A.pap.o.visible=sh>=12;A.ribs.forEach(r=>r.o.visible=false);A.fall.o.visible=true;A.fall.u.k.value=.8;A.fall.u.box.value=24;A.fall.u.wind.value.set(1,-.7,.2);A.fall.u.tint.value.set(...(D?[1.5,1.0,.75]:[.7,.85,1.2]));
  u.spin(spinU(t));u.root.scale.setScalar(1);u.pilot.vis.rotation.x=0;u.pilot.visM.emissiveIntensity=0;u.pilot.head.rotation.set(0,0,0);u.pilot.tor.rotation.set(0,0,0);u.scr.color.setRGB(.55,.8,1.05).multiplyScalar(t<4.6?.05:1);
  A.big.forEach((f,i)=>{f.set(i===3&&D?1:0);f.em(D?.10:.42,D?.25:1.1);});
  const lp=LEDGE.clone();
  if(sh<=4){A.ledge.position.set(LEDGE.x,LEDGE.y-3.42,LEDGE.z);u.root.position.copy(lp);u.root.rotation.set(0,Math.PI-.17,0);L.foc=lp.clone();L.ext=5;L.p1=1.1;L.p1p=lp.clone().add(V(1.6,1.6,1.2));A.fall.u.box.value=16;}
  if(sh===0){const k=E.sine(clamp(t/4.3));c={p:V(lerp(-14.1,-13.6,k),lerp(10.1,9.8,k),lerp(63.8,61.9,k)),q:V(lerp(.2,-.8,k),lerp(9.6,9.3,k),0),fov:35,ap:.02,f:8};L.fog=.0052;u.pilot.head.rotation.y=.12*Math.sin(t*.8);}
  if(sh===1){const h=lp.clone().add(V(0,1.96,0));u.pilot.vis.rotation.x=lerp(-1.05,0,seg(t,4.04,4.2,E.back));u.pilot.head.rotation.x=.05*pulse(t,4.2,.08);u.pilot.visM.emissiveIntensity=1.15*seg(t,4.12,4.24);const f=V(Math.sin(Math.PI-.17),0,Math.cos(Math.PI-.17));c={p:h.clone().addScaledVector(f,1.08).add(V(-.46,.05,0)).add(hand(t,.006)),q:h.clone().add(V(.02,.05,0)),fov:29-2*(t-4),ap:.012,f:1.2};L.p1=1.5;L.p1p=h.clone().addScaledVector(f,1.5).add(V(1.0,.1,0));L.fill=.5;}
  if(sh===2){const f=V(Math.sin(Math.PI-.17),0,Math.cos(Math.PI-.17)),h=lp.clone().add(V(0,1.55,0)).addScaledVector(f,.26).add(V(.29,0,0));u.pilot.tor.rotation.x=.07*seg(t,4.62,4.85,E.outC);c={p:lp.clone().add(V(0,1.62,0)).addScaledVector(f,1.42).add(V(-.92,.16,0)).add(hand(t,.005)),q:lp.clone().add(V(.02,1.44,0)).addScaledVector(f,.14),fov:34-3*(t-4.5)*2,ap:.012,f:1.5};L.p1=1.5;L.p1p=lp.clone().add(V(1.3,1.9,0)).addScaledVector(f,.9);L.p2=.55*seg(t,4.58,4.66);L.p2p=lp.clone().add(V(0,1.72,0)).addScaledVector(f,.27);L.fill=.9;}
  if(sh===3){const f=V(Math.sin(Math.PI-.17),0,Math.cos(Math.PI-.17)),r=V(-f.z,0,f.x),h=lp.clone().addScaledVector(f,.545).addScaledVector(r,-.545).add(V(0,.3,0));c={p:h.clone().addScaledVector(f,.95).addScaledVector(r,-.55).add(V(0,.62,0)).add(V(Math.sin(t*97),Math.cos(t*89),0).multiplyScalar(.004*seg(t,5.1,5.5))),q:h,fov:40,ap:.010,f:1.25};L.p1=.5;L.p1p=h.clone().addScaledVector(f,.9).add(V(.5,.5,0));L.fill=.9;A.b1.u.o.value.copy(lp);A.b1.u.pw.value=.5;A.b1.u.up.value=.3;A.b1.u.r0.value=1.0;A.b1.u.k.value=.6;A.b1.u.tint.value.set(.45,.58,.9);A.b1.at(t-5.15);}
  if(sh===4){const k=E.inQ(clamp((t-5.5)/.5)),f=V(Math.sin(Math.PI-.17),0,Math.cos(Math.PI-.17));u.root.position.y+=.25+2.1*k;u.root.position.addScaledVector(f,1.6*k*k);u.root.rotation.x=.24*k;u.root.rotation.order='YXZ';c={p:lp.clone().add(V(-2.6,.55,3.9)).add(shake(t,5.5,.05)),q:lp.clone().add(V(.35,1.35+1.2*k,0)),fov:40,ap:.012,f:4.6};A.b1.u.o.value.copy(lp);A.b1.u.pw.value=1.1;A.b1.u.up.value=.6;A.b1.u.r0.value=.8;A.b1.u.k.value=.8;A.b1.u.tint.value.set(.45,.58,.9);A.b1.at(t-5.38);L.p1=3;}
  if(sh>=5&&sh<=8){
    const p=cpath(t,sh),v=cpath(t+.03,sh).sub(cpath(t-.03,sh)),a0=cpath(t-.05,sh),a1=cpath(t+.05,sh),cv=(a1.x+a0.x-2*p.x)/.0025;u.root.position.copy(p);fly(u.root,v,clamp(-cv*.0062,-.62,.62),.34);u.pilot.head.rotation.set(-.2,0,clamp(cv*.002,-.2,.2));
    A.cards.forEach((f,k)=>{const s=k%2?-1:1,z=9*k,r=f.root;f.set(0);f.em(.62,1.6);r.visible=sh===5?k<=4:sh===6?k>=1&&k<=7:sh===7?(k>=5&&k<=8):k>=8||k===7;const pass=6+.5*k+.42;
      if(sh===6){r.position.set(6.4,4.9,z);r.rotation.set(0,-Math.PI/2,0);const tk=pass-.02;f.set(S.flipE((t-tk)/.34));}
      else if(sh===7){r.position.set(s*5.4,4.9,z-1.5);r.rotation.set(0,-s*.22,0);const tk=6+.5*k+.03;f.set(k<6?0:S.flipE((t-tk)/.24));f.em(.7,1.6);if(k<6||k===8)r.visible=false;}
      else{r.position.set(k===9?0:s*5.5,k===9?5.0:4.9,z);r.rotation.set(0,Math.PI+(k===9?0:s*.26),0);const tk=k===9?10.60:pass-.02;f.set(S.flipE((t-tk)/(k===9?.30:.34)));}});
    if(sh===5||sh===8){const q=cpath(t-.17,sh);c={p:V(q.x*.55,p.y+1.35,p.z-(sh===5?5.6:5.0)).add(hand(t*1.7,.05)),q:V(p.x*.35,p.y+(sh===8?lerp(1.9,1.1,seg(t,10.4,10.9)):2.0),p.z+8),fov:sh===5?56:58,roll:clamp(cv*.0011,-.09,.09),ap:.004,f:5.6};}
    if(sh===6){c={p:V(-10.8,3.3,p.z+lerp(2.2,-1.0,seg(t,7.5,9,E.lin))).add(hand(t*1.7,.05)),q:V(6.4,4.6,p.z+lerp(1.9,.6,seg(t,7.5,9,E.lin))),fov:44,ap:.008,f:11};}
    if(sh===7){c={p:V(p.x*.25+.5,p.y+.35,p.z+5.4).add(hand(t*1.7,.04)),q:V(p.x*.7,p.y+1.75,p.z-2),fov:52,roll:clamp(-cv*.0010,-.09,.09),ap:.010,f:5.4};}
    L.foc=p.clone().add(V(0,0,sh===7?-6:6));L.ext=15;L.sun=V(-5,12,-3);L.sunI=1.25;L.hemi=.5;L.p1=9;L.p1p=p.clone().add(V(0,-.6,sh===7?1.2:-1.0));L.p2=9;L.p2p=V(p.x,5,p.z+(sh===7?-3:6));L.fog=.017;if(sh===7)L.fill=.8;A.fall.u.wind.value.set(0,-.3,-2);A.fall.u.k.value=1;L.sky=V(0,.1,1);
    A.ribs[0].set(q=>{const w=cpath(Math.max(q,CUTS[sh]-.6),sh);w.y+=.12;return w;},t,.45,c.p);A.ribs[0].o.visible=true;A.ribs[0].m.uniforms.k.value=.5;}
  if(sh===9){const k=seg(t,11,12.4,E.ios),pt=q=>{const kk=seg(q,11,12.5,E.sine);return V(lerp(-3,16.4,kk),lerp(5.0,2.6,kk)+1.4*Math.sin(kk*Math.PI),lerp(47,4.6,kk));};const p=pt(t),v=pt(t+.02).sub(pt(t-.02));u.root.position.copy(p);u.root.scale.setScalar(1.35);fly(u.root,v,-.32*Math.sin(k*Math.PI),.36);const b=pt(t-.16);
    c={p:V(b.x-1.0,b.y+1.9,b.z+7.0).add(hand(t*1.5,.05)),q:V(lerp(0,14,k),lerp(8.0,8.4,k),0),fov:52,roll:.05*Math.sin(k*Math.PI),ap:0,f:12};L.foc=p.clone();L.ext=8;L.p1=8;L.p1p=p.clone().add(V(0,.4,-1.6));L.p2=60;L.p2p=V(4,4,9);L.fog=.0052;
    A.ribs[0].set(q=>pt(Math.max(11,q)),t,.5,c.p);A.ribs[0].o.visible=true;A.ribs[0].m.uniforms.k.value=.6;}
  if(sh===10){const k=clamp((t-12.25)/.75),y=lerp(2.7,16.2,E.io(k*.93+.05)),p=V(16.2,y,3.1);u.root.position.copy(p);u.root.scale.setScalar(1.35);u.root.rotation.set(-.06,Math.PI-.45,.05*Math.sin(t*9),'YXZ');u.pilot.head.rotation.x=-.3;A.big[3].fl.rotation.x=(.022+.02*Math.sin(t*46))*seg(t,12.55,12.9);
    c={p:V(12.2,y-lerp(-.5,2.4,E.ios(k)),13.8).add(hand(t*1.6,.05)).add(shake(t,12.6,.05)),q:V(16.0,y+1.4,1.2),fov:46,ap:.0,f:11};L.foc=p.clone();L.ext=8;L.p1=10;L.p1p=p.clone().add(V(-.6,.2,2.0));L.p2=20;L.p2p=V(13,y+2.4,9);L.fog=.0052;A.fall.u.wind.value.set(0,-7,0);
    A.ribs[0].set(q=>V(16.2,lerp(2.7,16.2,E.io(clamp((q-12.25)/.75)*.93+.05)),3.1),t,.35,c.p);A.ribs[0].o.visible=true;A.ribs[0].m.uniforms.k.value=.7;}
  if(sh===11||sh===12){c=camM(t);const h=V(16.4,17.6+.12*Math.sin(t*2.4),2.4),lv=seg(t,14.7,16.3,E.inQ);const pt=q=>{const l=seg(q,14.7,16.5,E.inQ);return V(lerp(16.4,3,l),17.6+.12*Math.sin(q*2.4)-3.5*l+2*Math.sin(l*Math.PI),lerp(2.4,40,l));};
    const p=sh===11?h:pt(t);u.root.position.copy(p);u.root.scale.setScalar(1.7);u.root.rotation.set(.30*lv,sh===11?.0:-.35*lv,.16*Math.sin(lv*Math.PI),'YXZ');
    if(sh===11){A.big[3].fl.rotation.x=.035*pulse(t,13.0,.10)*Math.abs(Math.sin((t-13)*34))+.055*pulse(t,13.5,.10)*Math.abs(Math.sin((t-13.5)*34));L.p2=70;L.p2p=V(0,10,15);L.p1=9;L.p1p=p.clone().add(V(0,0,2));L.fog=.0052;}
    else{L.sky=V(0,.052,-1);L.foc=V(0,8,2);L.ext=26;L.sun=V(-1.2,3.4,-6);L.fill=.95;L.hemi=.8;const s0=t-13.97;c.p.add(shake(t,14,.10));
      A.pap.set((q,i)=>{const s=s0-q[6]*.10;if(s<0)return null;const e=(1-Math.exp(-1.5*s))/1.5;return {p:V(lerp(-22,22,q[0])+(q[3]-.5)*16*e+Math.sin(s*2+i)*.5,lerp(2,16,q[1])+(3+13*q[4])*e-1.5*s*s*.55,1.5+(8+34*q[2])*e),a:s};},1.5);A.b2.u.o.value.set(0,2,3);A.b2.u.pw.value=6;A.b2.u.up.value=1.6;A.b2.u.r0.value=10;A.b2.u.k.value=.5;A.b2.u.tint.value.set(1.5,.95,.7);A.b2.at(s0);}
    L.foc=sh===11?p.clone():L.foc;L.ext=sh===11?9:26;}
  if(sh===13){const k=(t-16.5)/1.5,pt=q=>{const s=q-16.5;return V(lerp(-2.2,1.8,s/1.5),13.4+.35*Math.sin(s*2.4),30+7.5*s);};const p=pt(t),v=pt(t+.02).sub(pt(t-.02));u.root.position.copy(p);fly(u.root,v,-.16+.10*k,.20);u.pilot.head.rotation.set(-.12,-.25+.3*k,0);u.pilot.visM.emissiveIntensity=.35;
    c={p:p.clone().add(V(lerp(2.0,1.1,k),lerp(1.05,1.45,k),lerp(3.6,3.9,k))).add(hand(t*1.3,.03)),q:p.clone().add(V(lerp(-.5,-.30,k),1.12,0)),fov:46,ap:.010,f:4.0};L.sky=V(-.30,.085,-1);L.sun=V(-3,2.6,-5);L.foc=p.clone();L.ext=4;L.fill=1.3;L.p2=4.5;L.p2p=c.p.clone().add(V(-1.4,.8,0));
    A.pap.set((q,i)=>({p:V(p.x+lerp(-14,14,q[0]),p.y+lerp(-6,8,((q[1]-t*.10*(1+q[3]))%1+1)%1),p.z-lerp(2,26,((q[2]+t*.35)%1))),a:t*.8}),.9);}
  if(sh>=14){const ps=[0,1,2].map(i=>form(t,i)),vs=[0,1,2].map(i=>form(t+.02,i).sub(form(t-.02,i)));[u.root,st.root,pro.root].forEach((o,i)=>{o.position.copy(ps[i]);const rl=i===0?.05*Math.sin(t*1.3):(form(t+.05,i).y-form(t-.05,i).y)*(i===1?.22:-.0)+.04*Math.sin(t*1.5+i);o.rotation.set(i?.16:.24,Math.PI+Math.atan2(-vs[i].x,-vs[i].z)*.8,rl,'YXZ');});
    st.root.scale.setScalar(1);for(const x of [st,pro]){x.fold(0);x.spin(t*41,1);x.ledColor(1);}
    A.terr.position.set(0,-7,ps[0].z-250);A.cl.o.position.set(0,-7,Math.round((ps[0].z-120)/40)*40);
    L.fill=.9;L.hemi=.8;L.foc=ps[0].clone();L.ext=9;
    if(sh===14){const k=(t-18)/2.5;L.sky=V(.62,.075,-1);L.sun=V(4,3.0,-3.4);const an=lerp(-.62,-.98,E.sine(k)),r=lerp(6.9,8.6,k);c={p:ps[0].clone().add(V(Math.sin(an)*r,lerp(1.3,2.1,k),-Math.cos(an)*r*.9)).add(hand(t*1.3,.04)),q:ps[0].clone().add(V(lerp(-.6,0,k),lerp(.5,.35,k),lerp(1.2,1.0,k))),fov:46,ap:.008,f:8};L.p2=16;L.p2p=c.p.clone().add(V(0,2,0));}
    else{const k=E.sine(clamp((t-20.5)/3.2)),kk=E.io(clamp((t-20.7)/3.0));L.sky=V(0,lerp(.080,.060,k),-1);L.sun=V(-1,2.6,-6);c={p:ps[0].clone().add(V(lerp(-2.4,0,kk),lerp(1.9,.6,kk),lerp(7.5,25,kk))).add(hand(t,.04)),q:ps[0].clone().add(V(0,lerp(.4,8.3,kk),lerp(-10,-6,kk))),fov:lerp(50,42,kk),ap:0,f:10};L.p2=14*(1-kk)+16*kk;L.p2p=ps[0].clone().add(V(0,2.6,7));L.ext=lerp(9,12,kk);}
    A.ribs.forEach((r,i)=>{r.set(q=>{const w=form(q,i);w.y+=i?.62:.16;w.z+=i?1.3:.5;return w;},t,1.5,c.p);r.o.visible=true;r.m.uniforms.k.value=.55;});
    A.pap.set((q,i)=>{const z=((q[2]+t*.16*(1+q[4]*.4))%1);return {p:V(ps[0].x+lerp(-26,26,q[0])+Math.sin(t+i)*.6,ps[0].y+lerp(-7,15,((q[1]-t*.035)%1+1)%1),ps[0].z+lerp(-46,14,z)),a:t*.8};},.85);}
  return {c,L};
}
const halton=(i,b)=>{let f=1,r=0;while(i>0){f/=b;r+=f*(i%b);i=Math.floor(i/b);}return r;};let lastD=-1;
function apply(t,sh,j,n,shadow){
  const {c,L}=state(t,sh),D=S.day.value;if(D!==lastD){lastD=D;for(const m of A.mats)m.envMap=D?A.envD:A.envN;}
  S.fogC.value.copy(D?S.DAWN:S.NIGHT);scene.fog.color.copy(S.fogC.value);scene.fog.density=L.fog;S.sunD.value.copy(L.sky);A.sky.u.t.value=t;A.cl.u.t.value=t;
  A.sun.color.set(L.sunC);A.sun.intensity=L.sunI;A.sun.target.position.copy(L.foc);A.sun.position.copy(L.foc).add(L.sun.clone().normalize().multiplyScalar(60));const sc=A.sun.shadow.camera;if(sc.right!==L.ext){sc.left=sc.bottom=-L.ext;sc.right=sc.top=L.ext;sc.near=5;sc.far=130;sc.updateProjectionMatrix();}
  A.hemi.color.set(L.hC[0]);A.hemi.groundColor.set(L.hC[1]);A.hemi.intensity=L.hemi;A.fill.color.set(L.fC);A.fill.intensity=L.fill;A.fill.position.copy(c.p).add(V(-2,3,0));A.fill.target.position.copy(c.q);A.p1.intensity=L.p1;A.p1.position.copy(L.p1p);A.p2.intensity=L.p2;A.p2.position.copy(L.p2p);A.p2.color.set(D?0xffd0a8:0x9fb8ff);
  cam.fov=c.fov;cam.up.set(0,1,0);cam.position.copy(c.p);cam.lookAt(c.q);cam.updateMatrixWorld();const e=cam.matrixWorld.elements,rx=V(e[0],e[1],e[2]),uy=V(e[4],e[5],e[6]),fw=V(-e[8],-e[9],-e[10]),fp=c.p.clone().addScaledVector(fw,c.f);
  const a=j*2.39996,rr=Math.sqrt((j+.5)/n)*c.ap*.7;cam.position.addScaledVector(rx,Math.cos(a)*rr).addScaledVector(uy,Math.sin(a)*rr);cam.lookAt(fp);if(c.roll)cam.rotateZ(c.roll);
  cam.setViewOffset(W,H,halton(j+1,2)-.5,halton(j+1,3)-.5,W,H);cam.updateMatrixWorld();A.sky.o.position.copy(cam.position);A.sky.o.quaternion.identity();if(lockSky)A.sky.o.quaternion.copy(cam.quaternion).multiply(midQ.clone().invert());A.fall.u.cam.value.copy(cam.position);A.fall.u.t.value=t+50;
  scene.traverseVisible(o=>{const q=o.material&&o.material.uniforms;if(q&&q.pxH)q.pxH.value=H;});R.shadowMap.needsUpdate=shadow;return L;
}
// 星点只有 1–2 px，低采样数下的景深/运动模糊会把它拆成点阵：让天空抵消镜头抖动与快门内转动，只保留抗锯齿抖动
const midQ=new THREE.Quaternion(),mc=new THREE.PerspectiveCamera();let lockSky=false;
function shoot(t,sh,end){const n=sh===1&&N>=8?110:(sh>=5&&sh<=10)&&N>=8?N+3:N,shut=Math.min(.5/FPS,Math.max(0,end-t-1e-4));let L;lockSky=sh!==1&&sh<=11;
  if(lockSky){const c=state(t+shut*.5,sh).c;mc.position.copy(c.p);mc.lookAt(c.q);if(c.roll)mc.rotateZ(c.roll);midQ.copy(mc.quaternion);}post.begin();for(let j=0;j<n;j++){L=apply(t+shut*(j+.5)/n,sh,j,n,j===0||(j===(n>>1)&&sh>=5));R.setRenderTarget(post.main);R.render(scene,cam);post.accum(1/n);}
  post.finish({t,flash:sh===12?.22*pulse(t,14,.12):0,fade:1,bl:L.bl,ex:L.ex,vig:1});}
// —— 文字层 ——
const font=(w,s)=>`${w} ${s*SC}px ${FF}`;
function txt(s,x,y,w,size,{a=1,dy=0,ls=0,al='left',c='#fff',sh='rgba(4,8,22,.55)',bl=22}={}){if(a<=.002)return;g2.save();g2.globalAlpha=a;g2.font=font(w,size);g2.letterSpacing=ls*SC+'px';g2.textAlign=al;g2.shadowColor=sh;g2.shadowBlur=bl*SC;g2.fillStyle=c;g2.fillText(s,(x+(al==='center'?ls/2:0))*SC,(y+dy)*SC);g2.restore();}
const io=(t,a,b)=>[seg(t,a,a+.4,E.outC)*(1-seg(t,b-.25,b,E.inQ)),26*(1-seg(t,a,a+.4,E.outC))-10*seg(t,b-.25,b,E.inQ)];
function cap(t,s,a,b,size=80,y0=212){if(t<a||t>b)return;const [o,y]=io(t,a,b);g2.save();g2.globalAlpha=o;g2.fillStyle=OR;g2.fillRect(122*SC,112*SC,64*SC*seg(t,a,a+.45,E.outC),7*SC);g2.restore();txt(s,118,y0,700,size,{a:o,dy:y,ls:EN?0:3});}
// 2D 翻牌：x,y 为中心；seq 为依次翻过的页，t0 开始，每页 d 秒
const SW={fg:'#F3F4F6',bg:'#1D1D1F'};
function face(ch,w,h,top,o){const k=SC;g2.save();g2.beginPath();const r=9*k;top?g2.roundRect(-w/2,-h/2,w,h/2-1.2*k,[r,r,0,0]):g2.roundRect(-w/2,1.2*k,w,h/2-1.2*k,[0,0,r,r]);g2.clip();g2.fillStyle=o.bg;g2.fillRect(-w/2,-h/2,w,h);
  const gr=g2.createLinearGradient(0,-h/2,0,h/2);gr.addColorStop(0,'rgba(255,255,255,.10)');gr.addColorStop(.49,'rgba(255,255,255,.02)');gr.addColorStop(.5,'rgba(0,0,0,.30)');gr.addColorStop(.75,'rgba(0,0,0,0)');g2.fillStyle=gr;g2.fillRect(-w/2,-h/2,w,h);
  if(ch==='@logo'){const lw=w*.60;drawLogo(g2,-lw/2,-lw*.0885,lw);}else if(ch&&ch!==' '){g2.fillStyle=o.fg;g2.font=font(700,o.size);g2.textAlign='center';const m=g2.measureText(EN||/\d/.test(ch)?'H':'国');g2.fillText(ch,0,(m.actualBoundingBoxAscent-m.actualBoundingBoxDescent)/2);}g2.restore();}
function tile(x,y,w,h,seq,t,t0,d,o){const n=seq.length-1,p=clamp((t-t0)/d,0,n),i=Math.min(n,Math.floor(p)),f=i>=n?0:p-i,cur=seq[i],nx=seq[Math.min(n,i+1)];w*=SC;h*=SC;g2.save();g2.translate(x*SC,y*SC);const op=k=>k>=n?{...o,...(o.last||{})}:{...o};
  const pop=seg(t,t0-.35,t0-.05,E.outC);if(pop<=0){g2.restore();return;}g2.globalAlpha=pop;g2.translate(0,30*SC*(1-pop));g2.save();g2.shadowColor='rgba(30,10,20,.45)';g2.shadowBlur=26*SC;g2.shadowOffsetY=10*SC;g2.fillStyle=o.bg;g2.beginPath();g2.roundRect(-w/2,-h/2,w,h,9*SC);g2.fill();g2.restore();
  face(nx,w,h,true,op(i+1));face(cur,w,h,false,op(i));if(f>0){const a=E.inQ(f)*Math.PI,c=Math.cos(a);g2.save();g2.scale(1,Math.max(.001,Math.abs(c)));if(c>0)face(cur,w,h,true,op(i));else face(nx,w,h,false,op(i+1));g2.globalAlpha=pop*.45*Math.sin(a);g2.fillStyle='#000';c>0?g2.fillRect(-w/2,-h/2,w,h/2):g2.fillRect(-w/2,0,w,h/2);g2.restore();}else{face(cur,w,h,true,op(i));}
  g2.fillStyle='rgba(0,0,0,.85)';g2.fillRect(-w/2,-1.6*SC,w,3.2*SC);g2.restore();}
export const BOARD={t0:23.0};
function overlay(t){
  cap(t,EN?'The last ten seconds of 2026.':'2026 年，最后十秒。',.7,3.9);
  if(t>14.6&&t<17.9){cap(t,EN?'Turn the page.':'翻篇。',14.75,17.85,EN?96:104,226);}
  cap(t,EN?'Where will you fly next?':'新的一年，想飞去哪儿？',18.7,22.4);
  if(t>=22.4){const r=rng(5),ab=EN?'ABCDEFGHIJKLMNOPQRSTUVWXYZ':'飞翻山云风日月光天星雪海',row=(s,y,w,h,gap,size,t0,st,cy)=>{const ch=[...s],tot=ch.reduce((q,c)=>q+(c===' '?w*.5:w)+gap,-gap);let x=960-tot/2;let k=0;for(const c of ch){if(c===' '){x+=w*.5+gap;continue;}const seq=[' '];const n=cy+Math.floor(k*st);for(let i=0;i<n;i++)seq.push(/\d/.test(c)?String((+c+10-(n-i))%10):ab[Math.floor(r()*ab.length)]);seq.push(c);const land=t0+k*.0833*1.5;tile(x+w/2,y,w,h,seq,t,land-(seq.length-1)*.095,.095,{...SW,size});x+=w+gap;k++;}};
    if(EN){row('HAPPY NEW YEAR',286,96,136,10,104,23.85,.0,8);}else{row('新年快乐',268,184,204,18,146,23.85,0,8);}
    const y=EN?484:494;const dg=['2','0','2'];dg.forEach((c,i)=>{const seq=[' ','2','0','2','0','2','0',c];tile(960+(i-1.5)*158,y,142,196,seq,t,24.6+i*.08-.7,.1,{...SW,size:178});});
    tile(960+1.5*158,y,142,196,[' ','0','1','2','3','4','5','6'],t,24.1,.1,{...SW,size:178});if(t>=25.0)tile(960+1.5*158,y,142,196,['6','7'],t,25.78,.22,{...SW,size:178,last:{bg:OR,fg:'#fff'}});
    tile(960,EN?660:672,476,108,[' ','@logo'],t,26.0,.2,{...SW,size:60});}
  const f=seg(t,0,.4)*(1-seg(t,27.6,28));if(f<1){g2.save();g2.globalAlpha=1-f;g2.fillStyle='#000';g2.fillRect(0,0,W,H);g2.restore();}
}
const ready=init().then(()=>{window.__ready=true;}).catch(e=>console.error(e.stack));
window.__seek=async t=>{await ready;t=clamp(t,0,DUR-1e-4);const sh=shotAt(t),end=CUTS[sh+1]??DUR;
  if(t>=FL0-1e-6&&t<FL0+FLD){shoot(t,11,99);flipPass.n.drawImage(R.domElement,0,0);shoot(t,12,99);flipPass.d.drawImage(R.domElement,0,0);flipPass(S.flipE((t-FL0)/FLD),S.flipE((t+.5/FPS-FL0)/FLD));}
  else{shoot(t,sh,end);g2.drawImage(R.domElement,0,0);}
  if(MODE==='full')overlay(t);};
window.__text=async(t,u)=>{await ready;const im=new Image();im.src=u;await im.decode();g2.drawImage(im,0,0,W,H);overlay(t);};
window.__grab=(q=.965)=>out.toDataURL('image/jpeg',q);
