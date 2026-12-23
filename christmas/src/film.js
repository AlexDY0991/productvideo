// 《轮到驯鹿飞》导演脚本：28 s，180 BPM 3/4，1 小节 = 1 s，切点全部落在小节 / 拍上
import * as THREE from 'three';
import {clamp,lerp,E,seg,pulse,rng,V,C,G,glow,mesh,tubeGeo,mat} from './lib.js';
import {makeCraft,drawLogo} from './craft.js';
import {makeDeer,makeSanta,makeSleigh,makeBox,makeSnowman} from './cast.js';
import * as WD from './world.js';
import {makePost} from './post.js';
const Q=new URLSearchParams(location.search),SC=+(Q.get('scale')||1),N0=+(Q.get('n')||10),NF=sh=>N0>=10&&(sh===9||sh===10||sh===12)?N0+3:N0>=10&&sh===13?8:N0;
const EN=Q.get('lang')==='en',FF=EN?'"Noto Sans"':'"Noto Sans SC"';
const W=1920*SC,H=1080*SC,DUR=28,FPS=24,BT=1/3;
window.__comp={width:W,height:H,fps:FPS,duration:DUR};
const R=new THREE.WebGLRenderer({antialias:false,preserveDrawingBuffer:true,powerPreference:'high-performance'});R.setPixelRatio(1);R.setSize(W,H,false);
R.toneMapping=THREE.NoToneMapping;R.outputColorSpace=THREE.LinearSRGBColorSpace;R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFSoftShadowMap;R.shadowMap.autoUpdate=false;
const out=document.createElement('canvas');out.width=W;out.height=H;document.body.appendChild(out);const g2=out.getContext('2d');
const post=makePost(R,W,H),scene=new THREE.Scene(),cam=new THREE.PerspectiveCamera(35,W/H,.08,900);
let A={};
const drawn=['500','700'];
async function init(){
  const all='拉了两百年雪橇今，轮到驯鹿自己飞圣诞快乐给 ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.:,’';
  await Promise.all(drawn.flatMap(w=>[document.fonts.load(`${w} 80px "Noto Sans SC"`,all),document.fonts.load(`${w} 80px "Noto Sans"`,'Merry')]));await document.fonts.ready;
  // 环境反射
  {const s=new THREE.Scene(),sk=WD.sky();sk.u.mK.value=0;sk.u.aur.value=1;s.add(sk.o);const p=(c,k,sz,ps)=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(...sz),glow(c,k));m.material.side=2;m.position.set(...ps);m.lookAt(0,0,0);s.add(m);};
   p(0xbfd4ff,2.6,[9,3],[-4,9,-5]);p(0xcfe0ff,1.6,[3,9],[10,3,3]);p(0xffa45a,1.1,[3,7],[-10,2,4]);const f=new THREE.Mesh(new THREE.CircleGeometry(60,24),glow(0x6f8fd0,.20));f.rotation.x=-Math.PI/2;f.position.y=-3;s.add(f);
   G.env=new THREE.PMREMGenerator(R).fromScene(s,.02,.1,500).texture;}
  scene.fog=new THREE.FogExp2(0,.012);scene.fog.color.copy(WD.FOG);
  const S=A.sky=WD.sky();scene.add(S.o);
  A.sun=new THREE.DirectionalLight(0xa9c4ff,2.6);A.sun.castShadow=true;A.sun.shadow.mapSize.set(2048,2048);A.sun.shadow.bias=-.0006;A.sun.shadow.normalBias=.03;A.sun.shadow.radius=3;scene.add(A.sun,A.sun.target);
  A.hemi=new THREE.HemisphereLight(0x5f86d8,0x1b2c55,.9);A.fill=new THREE.DirectionalLight(0xbcd0ff,.55);scene.add(A.hemi,A.fill,A.fill.target);
  A.p1=new THREE.PointLight(0xff9440,0,0,1.8);A.p2=new THREE.PointLight(0xff3a18,0,0,2);scene.add(A.p1,A.p2);
  const sm=WD.snowMat(),r=rng(12);
  const ring=(n,r0,r1,ok,hf,sc=[1.0,2.1])=>{const L=[];let guard=0;while(L.length<n&&guard++<n*30){const a=r()*6.283,d=lerp(r0,r1,Math.pow(r(),.7)),x=Math.cos(a)*d,z=Math.sin(a)*d;if(!ok(x,z))continue;if(L.some(q=>(q[0]-x)**2+(q[2]-z)**2<3.2))continue;L.push([x,hf(x,z),z,lerp(sc[0],sc[1],r())]);}return L;};
  // 场景 1：林间空地
  const s1=A.s1=new THREE.Group();scene.add(s1);s1.add(WD.ground(170,230,(x,z)=>WD.height(x,z),sm),WD.forest(ring(230,11,62,(x,z)=>!(z>3&&Math.abs(x-2)<13+z*.4),(x,z)=>WD.height(x,z))));
  // 场景 2：林间追逐
  const s2=A.s2=new THREE.Group();scene.add(s2);{const L=[];for(let i=0;i<360;i++){const z=lerp(-42,62,r()),sd=r()<.5?-1:1,d=4.6+Math.pow(r(),1.5)*24;const x=WD.corridorX(z)+sd*d;if(L.some(q=>(q[0]-x)**2+(q[2]-z)**2<3))continue;L.push([x,WD.heightC(x,z),z,lerp(.95,1.9,r())]);}
    s2.add(WD.ground(150,230,WD.heightC,sm),WD.forest(L));A.snowman=makeSnowman();s2.add(A.snowman.root);}
  // 场景 3：光树雪原
  const s3=A.s3=new THREE.Group();scene.add(s3);const h3=(x,z)=>WD.height(x+90,z+40,1)*0+WD.height(x,z,18);
  s3.add(WD.ground(190,230,h3,sm),WD.forest(ring(330,13,85,(x,z)=>!(z>-2&&z<60&&x>-15-z*.25&&x<24+z*.25)&&Math.hypot(x,z)>13,h3,[.9,1.7])));A.tree=WD.lightTree();s3.add(A.tree.o);
  A.ridges=WD.ridges();scene.add(A.ridges);
  // 角色
  A.deer=makeDeer();A.pilot=makeDeer({seated:true});A.craft=makeCraft();A.sleigh=makeSleigh();A.santa=makeSanta();A.box=makeBox(1.5,EN);
  A.craft.body.add(A.pilot.root);A.pilot.root.scale.setScalar(.84);A.pilot.root.position.set(0,.44,-.2);
  A.tow=new THREE.Group();A.tow.add(A.sleigh.root,A.santa.root);
  scene.add(A.deer.root,A.craft.root,A.tow,A.box.root);
  const rm=mat(0x8e1a1f,{roughness:.6});
  A.reins=new THREE.Group();for(const s of [-1,1])mesh(tubeGeo([[.33*s,1.0,2.45],[.38*s,.80,1.6],[.42*s,.72,.6],[.44*s,.92,-.4]],.016,40,6),rm,A.reins);scene.add(A.reins); // 局部 +z 向鹿
  A.pull=new THREE.Group();for(const s of [-1,1])mesh(tubeGeo([[.12*s,1.16,2.42],[.30*s,.96,1.9],[.42*s,.75,1.0]],.022,30,6),rm,A.pull);A.tow.add(A.pull);
  A.fall=WD.snowfall();A.b1=WD.burst(1700,9);A.b2=WD.burst(2600,14);A.sp=WD.sparks(900,21);A.sp2=WD.sparks(1100,33);A.star=WD.star();A.rib=WD.ribbon(70,.07);
  A.br=WD.breath();scene.add(A.br.o,A.fall.o,A.b1.o,A.b2.o,A.sp.o,A.sp2.o,A.star.o,A.rib.o);
}
const P=V(4.5,0,1.0),y1=(x,z)=>WD.height(x,z);           // 礼盒 / 起飞点
const cz=t=>lerp(-26,18,(t-13)/2.5),chase=t=>{const z=cz(t),x=WD.corridorX(z)*.92;return V(x,WD.heightC(x,z)*.35+2.15+.35*Math.sin(t*3.1),z);};
const hk=t=>{const x=clamp((t-17.5)/5.0);return clamp(.035+.965*(x*.72+.28*x*x));};
const TOPY=WD.TREE.y0+WD.TREE.H+.35;
const spinA=t=>{const s=Math.max(0,t-10.0);return s<1.2?14*s*s:14*1.44+33.6*(s-1.2);};
const dirv=(az,el)=>V(Math.sin(az)*Math.cos(el),Math.sin(el),-Math.cos(az)*Math.cos(el));
const bump=(t,t0,d)=>{const x=Math.max(0,t-t0)/d;return x*Math.exp(1-x);};
const hand=(t,k)=>V(Math.sin(t*1.7)*.6+Math.sin(t*2.9+1)*.4,Math.sin(t*2.1+2)*.6+Math.sin(t*3.3)*.3,0).multiplyScalar(k);
const shake=(t,t0,k)=>{const a=pulse(t,t0,.16)*k;return V(Math.sin(t*71)*a,Math.sin(t*83+1)*a,0);};
function orient(o,vel,roll,pitch){const yaw=Math.atan2(vel.x,vel.z);o.rotation.set(pitch,yaw,roll,'YXZ');}
// —— 每个时刻的完整世界状态（纯函数） ——
function state(t,sh){
  const {deer,pilot,craft,santa,sleigh,box,tow}=A;let c={p:V(0,1,8),q:V(0,1,0),fov:35,roll:0,ap:.02,f:null};
  const L={sun:V(-4,9,-12),sunI:2.3,hemi:.72,fill:.5,p1:0,p1p:V(0,1,0),p2:0,p2p:V(0,1,0),fog:.012,moon:dirv(.05,.2),mR:.08,aur:.5,ext:10,foc:V(1,0,0),mK:1};
  A.s1.visible=sh<9;A.s2.visible=sh===9||sh===10;A.s3.visible=sh>=11;A.snowman.root.visible=A.s2.visible;A.ridges.visible=sh!==11;
  deer.root.visible=sh<6;craft.root.visible=t>=6.5;box.root.visible=sh>=2&&sh<5;tow.visible=sh<9||sh===13;A.reins.visible=sh<4;A.pull.visible=sh===13;pilot.root.visible=t>=9;
  A.br.o.visible=A.b1.o.visible=A.b2.o.visible=A.sp.o.visible=A.sp2.o.visible=A.star.o.visible=A.rib.o.visible=false;A.fall.o.visible=true;A.fall.u.box.value=22;A.fall.u.k.value=1;A.fall.u.wind.value.set(.5,0,.2);
  G.rimK.value=1;A.p2.color.set(0xff3a18);
  // 鹿：呼吸、眨眼、表情
  const breathe=Math.sin(t*2.2)*.012;
  let dx=1.35,dz=0,dy=0,dr=Math.PI/2,nk=[.28,0,0],hd=[.12,0,0],lid=.62,ear=-.45,eye=1,brow=[-.0,-.32],ng=.22+.14*Math.sin(t*2.1),sq=1;
  if(sh===1){const sg=seg(t,3.15,3.45)-seg(t,3.45,3.8);nk=[.28+.10*seg(t,3.3,3.55)-.42*seg(t,3.62,3.84,E.outC),0,0];hd=[.12-.38*seg(t,3.62,3.84,E.outC),0,0];lid=.62-.62*seg(t,3.6,3.72)+.0*sg;ear=lerp(-.45,.55,seg(t,3.6,3.75,E.back));brow=[.03*seg(t,3.6,3.72),lerp(-.32,.05,seg(t,3.6,3.72))];}
  if(sh===2){const j=clamp((t-4.06)/.42);dy=.42*4*j*(1-j);sq=1-.14*pulse(t,4.48,.08)*Math.sin((t-4.48)*30);dx=1.35-.25*E.outC(j);nk=[-.05,0,0];hd=[.10+.05*Math.sin(t*8)*pulse(t,4.4,.2),.62*seg(t,4.3,4.6),0];lid=0;ear=lerp(.95,.45,seg(t,4.4,4.8));eye=1.25-.1*seg(t,4.6,5);brow=[.05,.1];ng=.8;}
  if(sh===3){dx=lerp(1.75,2.16,seg(t,5.0,5.5,E.outC))+(-.14*bump(t,6,.06));dz=2.0;dr=Math.PI/2+.02;nk=[.42+.03*Math.sin(t*26)*(t<6?seg(t,5.4,5.6):0),0,0];hd=[-.18,.30,-.12*seg(t,5.3,5.7)];lid=.05;ear=.35+.12*Math.sin(t*19);eye=1.12;brow=[.03,.1];ng=.9;}
  if(sh===4||sh===5){dx=.75;dz=.2;const b=((t-6.67)/(2*BT));dy=t>6.8&&t<8.9?.26*Math.abs(Math.sin(b*Math.PI)):0;dr=Math.PI/2-.45;nk=[-.12,0,0];hd=[-.02,.25,0];lid=0;ear=.7;eye=1.18;brow=[.04,.15];ng=1.6;}
  deer.root.position.set(dx,y1(dx,dz)+dy,dz);deer.root.rotation.y=dr;deer.root.scale.set(1+(1-sq)*.5,sq,1+(1-sq)*.5);
  deer.body.position.y=breathe;deer.neck.rotation.set(nk[0]+breathe*2,nk[1],nk[2]);deer.head.rotation.set(...hd);
  let bl=0;for(const b of [1.2,2.45,5.75,7.6])bl=Math.max(bl,1-Math.min(1,Math.abs(t-b)/.09));deer.lid(Math.max(lid,bl));deer.ear(ear);deer.eyeScale(eye);deer.brow(...brow);deer.glow(ng);{const sad=sh<2?1-seg(t,3.6,3.7):0;deer.smile.rotation.z=Math.PI*(sad>.5?.1:1.1);deer.smile.position.set(0,sad>.5?-.178:-.105,sad>.5?.418:.408);deer.smile.scale.setScalar(sad>.5?.72:1);deer.smile.visible=!(sh===1&&t>3.6||sh===2);}deer.cap.visible=t<4.07;deer.cap.userData.back.visible=t<4.07;
  deer.legs.forEach((l,i)=>l.rotation.x=dy*(i<2?-1.3:1.3));
  // 雪橇 + 圣诞老人
  const sx=-2.35;tow.position.set(sx,y1(sx,0)+.02,0);tow.rotation.set(0,Math.PI/2,0);A.reins.position.copy(tow.position);A.reins.rotation.copy(tow.rotation);
  santa.root.position.set(0,.42,-.28);santa.root.rotation.set(0,0,0);santa.root.scale.setScalar(1.02);santa.tor.scale.set(1,1+.025*Math.sin(t*2.6),1+.03*Math.sin(t*2.6));
  const wake=t>=11.42&&sh>=7;santa.awake(wake);santa.head.rotation.set(wake?-.25*seg(t,11.4,11.6):.35+.05*Math.sin(t*2.6),0,wake?0:.22);santa.hat.position.set(0,.15,-.01);santa.hat.rotation.set(wake?0:.22,0,0);
  santa.legs.forEach((l,i)=>{l.rotation.set(-1.45,0,i?.12:-.12);});santa.arms.forEach((a,i)=>{const s=i?1:-1;a.rotation.set(-.55,0,s*.18);a.rotation.z=s*(-.35);});santa.tor.rotation.set(-.12,0,0);
  // 礼盒
  box.root.position.set(P.x,y1(P.x,P.z),P.z);box.root.scale.set(1,1,1);box.root.rotation.set(0,0,0);box.walls.forEach(w=>{w.rotation.x=0;});box.lid.position.set(0,box.S+.02,0);box.lid.rotation.set(0,0,0);box.lid.visible=true;box.tag.visible=true;box.ins.emissiveIntensity=0;box.bow.scale.setScalar(1);
  // 飞行器默认
  const B=y1(P.x,P.z);craft.root.position.set(P.x,B,P.z);craft.root.rotation.set(0,0,0);craft.root.scale.setScalar(1);craft.fold(0);craft.spin(spinA(t),seg(t,10.45,11.0));craft.ledColor(t>9.9?1:.25);
  // 飞行员
  pilot.root.position.y=.44;pilot.helmet.visible=t>=9.24;pilot.gog.visible=t>=9.24;pilot.cap.visible=false;pilot.lid(0);pilot.ear(.35);pilot.eyeScale(1.08);pilot.brow(.02,.12);pilot.glow(1.3);pilot.head.rotation.set(0,0,0);pilot.neck.rotation.set(0,0,0);pilot.helmet.position.y=0;pilot.gog.position.set(0,.085,.012);pilot.gog.rotation.set(0,0,0);pilot.body.scale.set(1,1,1);

  if(sh===0){const k=E.sine(clamp(t/3.2));c={p:V(lerp(-.7,.1,k),lerp(1.15,1.05,k),lerp(8.8,7.0,k)),q:V(lerp(-.75,-.25,k),lerp(1.72,1.55,k),0),fov:33,ap:.02,f:lerp(8.8,7.0,k)};L.moon=dirv(.12,.265);L.mR=.085;L.foc=V(-.5,0,0);L.ext=8;L.p2=.35*ng;L.p2p=V(2.6,1.5,.2);}
  if(sh===1){c={p:V(4.05,1.42,2.25).add(hand(t,.008)),q:V(2.12,1.50,.02),fov:29-1.2*seg(t,3,4),ap:.02,f:2.9};A.br.o.visible=true;A.br.u.t.value=t-3.32;A.br.u.o.value.set(2.5,1.36,.12);A.br.u.d.value.set(1,-.25,.45);L.moon=dirv(2,.2);L.mR=.07;L.sun=V(-9,8,-9);L.p2=.5*ng;L.p2p=V(2.75,1.45,.25);L.fill=.75;L.ext=5;L.foc=V(1.5,0,0);}
  if(sh===2){const y=lerp(5.5,0,E.inQ(clamp((t-3.86)/.22))),s=pulse(t,4.08,.10)*Math.cos((t-4.08)*34)*.20;box.root.position.y+=y;box.root.scale.set(1+s*.6,1-s,1+s*.6);if(t<4.08)box.root.scale.set(.95,1.08,.95);
    c={p:V(3.5,1.25,7.0).add(hand(t,.02)).add(shake(t,4.08,.11)),q:V(3.05,1.35,.5).add(shake(t,4.08,.05)),fov:35-1.5*seg(t,4.1,5),ap:.02,f:6.2};A.b1.u.o.value.set(P.x,B,P.z);A.b1.u.pw.value=.62;A.b1.u.up.value=.55;A.b1.u.r0.value=.8;A.b1.u.k.value=.75;A.b1.at(t-4.08);L.moon=dirv(-.25,.24);L.mR=.075;L.ext=7;L.foc=V(3,0,0);L.fill=.8;}
  if(sh===3){let a=0;for(const b of [5.67,6.0,6.17,6.33])a+=pulse(t,b,.07)*Math.sin((t-b)*62);box.root.rotation.z=a*.045;box.root.position.y+=Math.abs(a)*.04;box.tag.rotation.set(0,0,.05*Math.sin(t*3)+a*.10);box.lid.position.y+=Math.abs(a)*.05;box.ins.emissiveIntensity=1.6;
    c={p:V(4.55,1.45,5.0).add(hand(t,.008)),q:V(3.72,1.25,1.8),fov:lerp(36,32.5,seg(t,5,6.5)),ap:.02,f:3.2};L.p1=2.2*seg(t,5.9,6.4)+2*Math.abs(a);L.p1p=V(P.x,B+1.72,P.z+.3);L.moon=dirv(-.6,.2);L.ext=5;L.foc=V(3.8,0,1);L.fill=1.15;L.p2=.12;L.p2p=V(3.5,1.5,2.4);}
  if(sh===4){const o=t-6.5;box.tag.visible=o<.05;const f=E.bounce(clamp(o/.55));box.walls.forEach((w,i)=>{w.rotation.x=f*(Math.PI/2-.03);});box.lid.position.set(-2.2*o,box.S+7.5*o-5.2*o*o,-3.4*o);box.lid.rotation.set(-5*o,2*o,3*o);box.lid.visible=o<1.5;
    const sink=seg(t,7.7,8.4);box.root.scale.setScalar(1-sink*.6);box.root.position.y-=sink*.25;box.root.visible=sink<.98;box.ins.emissiveIntensity=lerp(2.4,.0,seg(t,6.6,8.0));
    const g=seg(t,6.5,7.35,E.back);craft.root.scale.setScalar(lerp(.36,1,g));const hov=seg(t,6.5,7.3,E.outC)*(1-seg(t,8.25,8.7,E.inQ));craft.root.position.y=B+.12*(1-g)+1.05*hov+.05*pulse(t,8.7,.1)*Math.abs(Math.sin((t-8.7)*18));
    craft.root.rotation.y=lerp(-1.9,.0,seg(t,6.5,8.6,E.outC));craft.fold([7.0,7.333,7.667,8.0].map(b=>1-seg(t,b-.12,b+.22,E.back)));
    const k=E.sine(clamp(o/2.5)),an=lerp(.62,-.10,k),rd=lerp(5.0,6.0,k);c={p:V(P.x+Math.sin(an)*rd,lerp(1.5,1.35,k),P.z+Math.cos(an)*rd).add(shake(t,6.5,.06)),q:V(P.x-.85*k,B+lerp(1.05,.98,k),P.z),fov:lerp(40,31,seg(t,7.2,9)),ap:.022,f:rd};
    L.p1=lerp(26,3,seg(t,6.55,8.6));L.p1p=V(P.x,B+lerp(.5,.9,hov),P.z+.9);A.sp.u.o.value.set(P.x,B+.6,P.z);A.sp.u.sp.value=1.15;A.sp.at(o);A.b1.u.o.value.set(P.x,B,P.z);A.b1.u.pw.value=.5;A.b1.u.up.value=.35;A.b1.u.r0.value=1.5;A.b1.u.k.value=.6;A.b1.at(t-7.0);
    L.moon=dirv(-.25,.23);L.mR=.075;L.foc=V(P.x-.8,0,P.z);L.ext=6.5;L.fill=1.1;L.hemi=1.05;}
  if(sh===5||sh===6){}
  if(sh===5){const d=1-E.bounce(clamp((t-9)/.36));pilot.root.position.y=.44+.55*d;const s1=pulse(t,9.16,.06)*.10;pilot.body.scale.set(1+s1,1-s1,1+s1);
    const hf=1-E.inQ(clamp((t-9.24)/.09));pilot.helmet.position.y=.7*hf;const gd=seg(t,9.56,9.667,E.inQ);pilot.gog.position.set(0,lerp(.265,.085,gd)+.7*hf,lerp(-.035,.012,gd));pilot.gog.rotation.x=lerp(-.62,0,gd);
    const nod=pulse(t,9.333,.07)*.16+pulse(t,9.667,.06)*.08;pilot.head.rotation.set(nod-.02,.18-.12*seg(t,9.67,10),0);pilot.eyeScale(1.12);pilot.glow(lerp(.3,1.9,seg(t,9.72,9.9,E.outC)));pilot.brow(.03,-.0);
    c={p:P.clone().add(V(.30,B+1.34,2.4)).add(hand(t,.008)),q:P.clone().add(V(-.02,B+1.20,-.1)),fov:lerp(31,26.5,seg(t,9,10)),ap:.022,f:2.55};L.p2=.55*seg(t,9.72,9.9,E.outC);L.p2p=V(P.x+.02,B+1.2,P.z+.42);L.moon=dirv(-.5,.2);L.foc=P.clone();L.ext=3.2;L.fill=1.5;L.hemi=1.1;L.p1=1.2;L.p1p=V(P.x-1.6,1.4,P.z+1.6);deer.root.visible=false;}
  if(sh===6){const m=P.clone().add(V(1.54,B+.6,1.0));c={p:m.clone().add(V(1.05,.42,1.55)).add(hand(t,.006)).add(V(Math.sin(t*97),Math.cos(t*89),0).multiplyScalar(.0035*seg(t,10.4,11))),q:m.clone().add(V(-.18,.06,-.1)),fov:lerp(36,33,seg(t,10,11)),ap:.022,f:1.85};pilot.glow(1.8);L.p2=.3;L.p2p=V(P.x+.02,B+1.2,P.z+.42);A.b2.u.o.value.set(m.x,B,m.z);A.b2.u.pw.value=.7;A.b2.u.up.value=.55;A.b2.u.r0.value=.3;A.b2.u.k.value=.85;A.b2.at((t-10.42)*1.2);L.moon=dirv(-.75,.17);L.mR=.075;L.foc=m;L.ext=3;L.fill=1.3;L.p1=1.6;L.p1p=m.clone().add(V(-1,.8,1.6));}
  if(sh===7||sh===8){const u=seg(t,11.33,12.35,E.ios),go=clamp((t-12.05)/.95);const G1=go*go;craft.root.position.set(lerp(P.x,P.x+.9,G1),B+1.75*u+.06*Math.sin(t*7)*u+2.0*G1,P.z+8.2*G1*go);craft.root.rotation.set(.34*seg(t,12.0,12.6),.10*seg(t,12,12.8),.05*Math.sin(t*5)*u,'YXZ');pilot.glow(2);pilot.head.rotation.x=-.1*u;
    c={p:V(5.9,.62,8.4).add(shake(t,11.33,.05)).add(hand(t,.02)),q:V(2.75,lerp(1.25,2.0,seg(t,11.5,12.4)),0).lerp(V(-2.45,1.35,0),seg(t,12.38,12.72,E.io)).add(shake(t,11.33,.03)),fov:lerp(39,14.5,seg(t,12.40,12.75,E.io)),ap:.016,f:8};
    A.b2.u.o.value.set(P.x,B,P.z);A.b2.u.pw.value=1.15;A.b2.u.up.value=.42;A.b2.u.r0.value=1.1;A.b2.u.k.value=.62;A.b2.at(t-11.33);A.b1.u.o.value.set(P.x,B,P.z);A.b1.u.pw.value=.7;A.b1.u.up.value=.2;A.b1.u.r0.value=.9;A.b1.u.k.value=.5;A.b1.at(t-11.0);
    const hb=Math.max(0,t-11.55);santa.hat.position.set(-.5*hb,.15+2.6*hb-1.6*hb*hb,-2.6*hb);santa.hat.rotation.set(-5*hb,0,3*hb);const jp=t<12?clamp((t-11.42)/.4):clamp((t-12.55)/.3)*.0;santa.root.position.y=.42+.30*4*jp*(1-jp);if(wake){const w=seg(t,11.42,11.6,E.back);santa.arms.forEach((a,i)=>a.rotation.set(-.3,0,(i?1:-1)*lerp(-.35,2.3+.18*Math.sin(t*22),w)));santa.head.rotation.y=.45*seg(t,11.7,12.0);}
    L.p2=.5;L.p2p=craft.root.position.clone().add(V(0,1.2,.4));L.p1=5*u;L.p1p=craft.root.position.clone().add(V(0,.3,1.8));L.moon=dirv(-.62,.24);L.mR=.075;L.foc=V(2,0,0);L.ext=9;L.fill=.9;}
  if(sh===9||sh===10){const p=chase(t),v=chase(t+.03).sub(chase(t-.03));craft.root.position.copy(p);const a0=chase(t-.12),a1=chase(t+.12),cv=(a1.x+a0.x-2*p.x)/(.12*.12);orient(craft.root,v,clamp(-cv*.016,-.6,.6),.20);pilot.glow(2);pilot.head.rotation.set(-.15,0,clamp(cv*.006,-.25,.25));
    const d=v.clone().setY(0).normalize();
    if(sh===9){const q=chase(t-.34),z0=lerp(4.9,4.1,seg(t,13,14.3));c={p:V(q.x,p.y+1.5,p.z).sub(d.clone().multiplyScalar(z0)).add(hand(t*1.6,.04)),q:p.clone().add(V(0,.75,0)).add(d.clone().multiplyScalar(4)),fov:50,roll:clamp(cv*.0045,-.12,.12),ap:.004,f:6};}
    else{const q=chase(t+.30);c={p:V(q.x+.7,p.y+.45,p.z+4.6).add(hand(t*1.6,.03)),q:p.clone().add(V(.1,.95,0)),fov:44,roll:clamp(-cv*.003,-.1,.1),ap:.014,f:4.6};}
    const smz=cz(14.0),smx=WD.corridorX(smz)+1.9;A.snowman.root.position.set(smx,WD.heightC(smx,smz),smz);A.snowman.root.rotation.y=-2.6;const hb=Math.max(0,t-13.95);A.snowman.hat.position.set(1.2*hb,1.92+5*hb-3*hb*hb,-2*hb);A.snowman.hat.rotation.set(4*hb,0,-6*hb);
    A.rib.set(q=>{const w=chase(Math.max(q,12.2));w.y+=.35;return w;},t,.55,c.p);A.rib.o.visible=true;A.rib.m.uniforms.k.value=.55;
    L.moon=sh===9?dirv(Math.PI+(EN?.74:.42),.25):dirv(.1,.24);L.mR=.075;L.sun=sh===9?V(5,9,12):V(-4,9,-11);L.foc=p.clone().add(d.multiplyScalar(sh===9?6:-3));L.ext=15;L.p1=3.2;L.p1p=p.clone().add(V(0,.2,2.2));L.p2=.45;L.p2p=p.clone().add(V(0,1.2,.5));L.fog=.022;L.aur=.7;A.fall.u.wind.value.set(0,0,-1.5);A.fall.u.box.value=16;L.fill=.8;}
  if(sh===11){const k=(t-15.5)/2,x=lerp(-9.6,9.6,k),D=46,md=dirv(0,.34),e=V(0,0,1).cross(md).normalize();const uy=V(0,1,0).addScaledVector(md,-md.y).normalize(),fn=q=>{const kk=(q-15.5)/2,xx=lerp(-9.6,9.6,kk);return V(0,3,0).addScaledVector(md,D).add(V(xx,0,0)).addScaledVector(uy,-.75+1.5*Math.sin((kk*.9+.05)*Math.PI)-.4);};
    craft.root.position.copy(fn(t));const v=fn(t+.02).sub(fn(t-.02));craft.root.rotation.set(.16,Math.PI/2,0,'YXZ');craft.root.rotation.x=.16-Math.atan2(v.y,Math.abs(v.x));craft.root.scale.setScalar(1.75);
    c={p:V(0,3,0),q:V(lerp(-.6,.6,k),3,0).addScaledVector(md,D),fov:lerp(16.5,15.2,k),ap:0,f:40};L.moon=md;L.mR=.112;L.aur=.0;L.fog=.0035;L.sunI=1.2;L.hemi=.25;L.fill=.05;G.rimK.value=1.2;pilot.glow(7);L.foc=craft.root.position.clone();L.sun=md.clone().multiplyScalar(14);L.ext=4;
    A.rib.set(fn,t,1.0,c.p);A.rib.o.visible=true;A.rib.m.uniforms.k.value=1.1;A.fall.u.box.value=30;A.s3.visible=false;}
  if(sh>=12){const k=hk(t),p=WD.helix(k),arr=seg(t,22.2,22.75),v=WD.helix(Math.min(1,k+.004)).sub(WD.helix(k-.004));
    const top=V(0,TOPY+.10*Math.sin((t-22)*2.1),0);p.lerp(top,arr);craft.root.position.copy(p);const yaw=Math.atan2(v.x,v.z);
    const y0=(()=>{const vv=WD.helix(hk(22.2)+.004).sub(WD.helix(hk(22.2)-.004));return Math.atan2(vv.x,vv.z);})();
    if(t<22.2)craft.root.rotation.set(-.05,yaw,.42*(1-k*.5),'YXZ');else{let d=(.25-y0)%(2*Math.PI);if(d>Math.PI)d-=2*Math.PI;if(d<-Math.PI)d+=2*Math.PI;const e=seg(t,22.2,23.1,E.outC);craft.root.rotation.set(.60*e,y0+d*e+.12*Math.sin((t-23)*.9)*e,.42*(1-hk(22.2)*.5)*(1-e),'YXZ');}
    craft.root.scale.setScalar(lerp(1,1.75,seg(t,18.2,21.5)));pilot.glow(2);A.tree.set(k>=.999?1.02:k,t);
    const z=seg(t,17.5,22.6,E.sine),zz=E.io(clamp((t-17.5)/5.1)),sh2=seg(t,22.95,24.6,E.io),dr=seg(t,24.0,28,E.lin);
    const ca=WD.helix(hk(t-.10)),an0=Math.atan2(ca.z,ca.x);const ph=lerp(.75,Math.PI/2,zz),rd=lerp(13.5,41,zz)-1.2*dr;
    c={p:V(Math.cos(ph)*rd+11.2*sh2,lerp(3.4,3.9,zz),Math.sin(ph)*rd),q:p.clone().lerp(V(0,11.35,0),seg(t,17.6,20.6,E.ios)).add(V(11.2*sh2,0,0)),fov:lerp(46,38,zz),ap:lerp(.02,.0,zz),f:lerp(8,40,zz)};
    if(t<20.6)c.p.y+=.0;
    L.sunI=1.1;L.hemi=.5;L.fill=.25;L.sun=V(-8,12,6);L.foc=t>22.9?V(6,0,12):V(0,0,0);L.ext=t>22.9?17:20;L.fog=.0085;L.moon=dirv(2.6,.4);L.mK=.0;L.aur=lerp(.55,1.05,seg(t,20,24));
    const gl=clamp(k);L.p1=lerp(30,300,gl)+160*pulse(t,23,.35);L.p1p=t<22?V(p.x*.7,Math.max(1.6,p.y*.55),p.z*.7):V(0,7,0);if(t>=22)L.p1p.lerpVectors(V(p.x*.7,p.y*.55,p.z*.7),V(0,7,0),seg(t,22,22.8));
    {const top2=seg(t,21.6,22.6);A.p2.color.set(0xffc890);L.p2=190*top2;L.p2p=craft.root.position.clone().add(V(1.5,1.2,5.5));}A.star.o.visible=true;A.star.o.position.copy(craft.root.position); {const dv=craft.root.position.clone().sub(c.p).normalize();A.star.o.position.add(V(0,1.1,0)).addScaledVector(dv,2.6);}A.star.u.k.value=t<22.98?.10+.12*seg(t,22.4,22.98):.50+1.7*pulse(t,23,.28)+.08*Math.sin(t*3.1);A.star.o.scale.setScalar(t<22.98?3.5:15+6*pulse(t,23,.3));
    A.sp2.u.o.value.set(0,TOPY+.6,0);A.sp2.u.sp.value=2.6;A.sp2.at(t-23.0);A.sp.u.o.value.set(0,TOPY+.6,0);A.sp.u.sp.value=2.2;A.sp.at(t-26.0);A.fall.u.box.value=30;
    if(sh===13){const wx=lerp(-11,5.5,clamp((t-24)/4)),wz=14.5,st2=(t-24)*9.6;tow.visible=t>=24;tow.position.set(wx,WD.height(wx,wz,18)+.02,wz);tow.rotation.set(0,Math.PI/2,0);tow.scale.setScalar(1.15);
      santa.root.position.set(0,Math.abs(Math.sin(st2))*.05-.02,2.45);santa.awake(true);santa.head.rotation.set(-.25,.0,0);santa.tor.rotation.set(.42,0,.05*Math.sin(st2));santa.hat.rotation.set(0,0,0);santa.legs.forEach((l,i)=>l.rotation.set(Math.sin(st2+(i?Math.PI:0))*.62,0,0));santa.arms.forEach((a,i)=>a.rotation.set(-1.0,0,(i?1:-1)*-.35));}
  }
  if(sh!==13)tow.scale.setScalar(1);
  return {c,L};
}
const CUTS=[0,3,4,5,6.5,9,10,11,99,13,14.333,15.5,17.5,22.9];
const shotAt=t=>{let s=0;for(let i=0;i<CUTS.length;i++)if(CUTS[i]!==99&&t>=CUTS[i]-1e-6)s=i;return s;};
const halton=(i,b)=>{let f=1,r=0;while(i>0){f/=b;r+=f*(i%b);i=Math.floor(i/b);}return r;};
function apply(t,sh,j,shadow){
  const {c,L}=state(t,sh);A.sky.u.t.value=t;A.sky.u.mD.value.copy(L.moon);A.sky.u.mR.value=L.mR;A.sky.u.aur.value=L.aur;A.sky.u.mK.value=L.mK;scene.fog.density=L.fog;
  A.sun.target.position.copy(L.foc);A.sun.position.copy(L.foc).add(L.sun.clone().normalize().multiplyScalar(40));A.sun.intensity=L.sunI;const sc=A.sun.shadow.camera;if(sc.right!==L.ext){sc.left=-L.ext;sc.right=L.ext;sc.top=L.ext;sc.bottom=-L.ext;sc.near=5;sc.far=90;sc.updateProjectionMatrix();}
  A.hemi.intensity=L.hemi;A.fill.intensity=L.fill;A.fill.position.copy(c.p).add(V(-3,3,0));A.fill.target.position.copy(c.q);A.p1.intensity=L.p1;A.p1.position.copy(L.p1p);A.p2.intensity=L.p2;A.p2.position.copy(L.p2p);
  cam.fov=c.fov;cam.up.set(0,1,0);cam.position.copy(c.p);cam.lookAt(c.q);cam.updateMatrixWorld();
  const e=cam.matrixWorld.elements,rx=V(e[0],e[1],e[2]),uy=V(e[4],e[5],e[6]),fw=V(-e[8],-e[9],-e[10]),fp=c.p.clone().addScaledVector(fw,c.f||c.p.distanceTo(c.q));
  const a=j*2.39996,rr=Math.sqrt((j+.5)/NF(sh))*c.ap*.6;cam.position.addScaledVector(rx,Math.cos(a)*rr).addScaledVector(uy,Math.sin(a)*rr);cam.lookAt(fp);if(c.roll)cam.rotateZ(c.roll);
  cam.setViewOffset(W,H,halton(j+1,2)-.5,halton(j+1,3)-.5,W,H);cam.updateMatrixWorld();
  A.sky.o.position.copy(cam.position);A.ridges.position.set(cam.position.x,0,cam.position.z);A.fall.u.cam.value.copy(cam.position);A.fall.u.t.value=t+50;
  scene.traverseVisible(o=>{const u=o.material&&o.material.uniforms;if(u&&u.pxH)u.pxH.value=H;});
  R.shadowMap.needsUpdate=shadow;
}
// —— 字幕层 ——
const font=(w,s)=>`${w} ${s*SC}px ${FF}`;
function txt(s,x,y,w,size,{a=1,dy=0,ls=0,al='left',c='#fff',sh=.55}={}){if(a<=.002)return;g2.save();g2.globalAlpha=a;g2.font=font(w,size);g2.letterSpacing=ls*SC+'px';g2.textAlign=al;g2.textBaseline='alphabetic';g2.shadowColor=`rgba(3,8,24,${sh})`;g2.shadowBlur=22*SC;g2.fillStyle=c;g2.fillText(s,(x+(al==='center'?ls/2:0))*SC,(y+dy)*SC);g2.restore();}
const io=(t,a,b,d=.4)=>[seg(t,a,a+d,E.outC)*(1-seg(t,b-.25,b,E.inQ)),26*(1-seg(t,a,a+d,E.outC))-10*seg(t,b-.25,b,E.inQ)];
// 英文版：独立排版，不是中文版去掉中文
function overlayEN(t){
  const cap=(lines,a,b)=>{if(t<a||t>b)return;const o0=io(t,a,b)[0];g2.save();g2.globalAlpha=o0;g2.fillStyle='#FF5A00';g2.fillRect(122*SC,112*SC,64*SC*seg(t,a,a+.45,E.outC),7*SC);g2.restore();
    lines.forEach((s,i)=>{const [o,y]=io(t,a+i*.14,b);txt(s,118,212+i*98,700,80,{a:o,dy:y});});};
  cap(['Two hundred years','of pulling the sleigh.'],.55,2.98);
  cap(['This year, the reindeer flies.'],13.1,15.48);
  if(t>=23.9){const cx=1352;[['Merry',24,392],['Christmas',24+2*BT,552]].forEach(([s,b,y])=>{const o=seg(t,b-.06,b+.3,E.outC);txt(s,cx,y,700,158,{al:'center',a:o,dy:34*(1-o),ls:-2});});
    const l=seg(t,25.95,26.3,E.outC);if(l>0){g2.save();g2.globalAlpha=l;const w=430*SC*lerp(.94,1,l);g2.shadowColor='rgba(3,8,24,.5)';g2.shadowBlur=18*SC;drawLogo(g2,cx*SC-w/2,(652+16*(1-l))*SC,w);g2.restore();}}
}
function overlay(t){
  if(EN)return overlayEN(t);
  const cap=(zh,en,a,b)=>{if(t<a||t>b)return;const [o,y]=io(t,a,b),[o2,y2]=io(t,a+.14,b);g2.save();g2.globalAlpha=o;g2.fillStyle='#FF5A00';g2.fillRect(122*SC,122*SC,64*SC*seg(t,a,a+.45,E.outC),7*SC);g2.restore();txt(zh,118,222,700,84,{a:o,dy:y,ls:3});txt(en,120,282,500,38,{a:o2*.96,dy:y2,ls:.6});};
  cap('拉了两百年雪橇','Two hundred years of pulling the sleigh.',.55,2.98);
  cap('今年，轮到驯鹿自己飞','This year, the reindeer flies.',13.1,15.48);
  if(t>=23.9){const cx=1352,ch='圣诞快乐';for(let i=0;i<4;i++){const b=24+i*BT,o=seg(t,b-.06,b+.26,E.outC);txt(ch[i],cx+(i-1.5)*178,452,700,164,{al:'center',a:o,dy:34*(1-o)});}
    const o=seg(t,25.28,25.7,E.outC);txt('MERRY CHRISTMAS',cx,540,500,46,{al:'center',a:o,dy:18*(1-o),ls:13});
    const l=seg(t,25.95,26.3,E.outC);if(l>0){g2.save();g2.globalAlpha=l;const w=430*SC*lerp(.94,1,l);g2.shadowColor='rgba(3,8,24,.5)';g2.shadowBlur=18*SC;drawLogo(g2,cx*SC-w/2,(640+16*(1-l))*SC,w);g2.restore();}}
}
const ready=init().then(()=>{window.__ready=true;});
window.__seek=async t=>{await ready;t=clamp(t,0,DUR-1e-4);const sh=shotAt(t);post.begin();
  const nx=CUTS.filter(c=>c!==99&&c>t+1e-6)[0]??DUR,shut=Math.min(.5/FPS,nx-t-1e-4);
  const N=NF(sh);for(let j=0;j<N;j++){apply(j<0?0:t+shut*(j+.5)/N,sh,j,j===0||j===(N>>1));R.setRenderTarget(post.main);R.render(scene,cam);post.accum(1/N);}
  const fl=sh>=12?.45*pulse(t,23,.10):sh===4?.40*pulse(t,6.5,.08):0;
  post.finish({t,flash:fl,fade:seg(t,0,.5)*(1-seg(t,27.55,28)),bl:.085,ex:1.12,vig:1});
  g2.drawImage(R.domElement,0,0);const f=seg(t,0,.5)*(1-seg(t,27.55,28));g2.globalAlpha=1;overlay(t);if(t>27.55){g2.save();g2.globalAlpha=1-f;g2.fillStyle='#000';g2.fillRect(0,0,W,H);g2.restore();}
};
window.__grab=(q=.96)=>out.toDataURL('image/jpeg',q);
if(Q.has('play')){let s=null;const f=async n=>{s??=n;await window.__seek(((n-s)/1000)%DUR);requestAnimationFrame(f);};ready.then(()=>requestAnimationFrame(f));}
