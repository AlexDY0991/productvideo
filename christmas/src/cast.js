// 角色与道具：驯鹿、圣诞老人、雪橇、礼盒、雪人
import * as THREE from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {mat,glow,mesh,sph,rod,tubeGeo,canvasTex,C,V,rng,lerp,E} from './lib.js';
import {drawLogo} from './craft.js';
const B=(w,h,d)=>new THREE.BoxGeometry(w,h,d), CAP=(r,l)=>new THREE.CapsuleGeometry(r,l,8,18);
export function makeDeer({seated=false}={}){
  const root=new THREE.Group(),fur=mat(0x8d5632,{roughness:.95,rim:.8}),dark=mat(0x54301d,{roughness:.95}),cream=mat(0xe9cfae,{roughness:.95,rim:.7}),hoof=mat(0x241914,{roughness:.6}),ant=mat(0xcfa877,{roughness:.8});
  const body=new THREE.Group();root.add(body);
  const head=new THREE.Group(),neck=new THREE.Group();
  const legs=[];
  if(!seated){
    const b=mesh(CAP(.31,.5),fur,body,[0,.98,0],[1,1,.98],[Math.PI/2,0,0]);
    mesh(CAP(.27,.42),cream,body,[0,.91,.02],[.95,1,.95],[Math.PI/2,0,0]);
    mesh(sph(.1),cream,body,[0,1.12,-.58],[.8,1.1,.8]);
    for(const [x,z] of [[.17,.32],[-.17,.32],[.17,-.32],[-.17,-.32]]){const l=new THREE.Group();l.position.set(x,.82,z);body.add(l);legs.push(l);
      mesh(new THREE.CylinderGeometry(.095,.055,.62,16),fur,l,[0,-.3,0]);mesh(new THREE.CylinderGeometry(.062,.078,.17,16),hoof,l,[0,-.72,0]);mesh(sph(.062),fur,l,[0,-.62,0]);}
    neck.position.set(0,1.14,.42);body.add(neck);
    mesh(new THREE.CylinderGeometry(.155,.23,.5,20),fur,neck,[0,.17,.09],null,[.42,0,0]);mesh(sph(.19),cream,neck,[0,.05,.16],[.85,1.1,.75]);
    head.position.set(0,.52,.24);neck.add(head);
    // 挽具
    const red=mat(0xa3161c,{roughness:.6}),gold=mat(0xe0a94a,{roughness:.3,metalness:.8,envMapIntensity:1.3});
    const col=mesh(new THREE.TorusGeometry(.225,.035,10,32),red,neck,[0,.06,.03],null,[1.35,0,0]);mesh(sph(.052),gold,neck,[0,-.08,.27]);
    mesh(new THREE.TorusGeometry(.325,.026,10,40),red,body,[0,.98,.12]);root.userData.harness=[col];
  }else{
    mesh(CAP(.215,.24),fur,body,[0,.3,0],[1,1,.85]);mesh(sph(.2),cream,body,[0,.27,.06],[.85,1.2,.75]);
    for(const s of [-1,1]){mesh(rod([.13*s,.1,.08],[.17*s,.13,.46],.075,14),fur,body);mesh(sph(.075),fur,body,[.17*s,.13,.46]);mesh(rod([.17*s,.13,.46],[.17*s,-.1,.6],.06,14),fur,body);mesh(new THREE.CylinderGeometry(.06,.075,.13,14),hoof,body,[.17*s,-.14,.62]);
      mesh(rod([.19*s,.45,.04],[.3*s,.27,.26],.058,14),fur,body);mesh(sph(.058),fur,body,[.3*s,.27,.26]);mesh(rod([.3*s,.27,.26],[.32*s,.31,.4],.05,14),fur,body);mesh(sph(.066),hoof,body,[.32*s,.32,.42]);
      mesh(tubeGeo([[.1*s,.56,.07],[.1*s,.42,.2],[.09*s,.2,.19],[.1*s,.06,.1]],.018,20,6),mat(0x111215,{roughness:.8}),body);}
    neck.position.set(0,.5,.02);body.add(neck);mesh(new THREE.CylinderGeometry(.13,.17,.2,18),fur,neck,[0,.06,.01]);
    // 橙色围巾
    const sc=mat(C.orange,{roughness:.95,rim:.3});mesh(new THREE.TorusGeometry(.155,.055,12,30),sc,neck,[0,.05,.02],null,[1.5,0,0]);
    head.position.set(0,.3,.05);neck.add(head);
  }
  mesh(sph(.265,40,28),fur,head,[0,.02,0],[.96,1,1]);
  mesh(sph(.19,36,24),cream,head,[0,-.09,.215],[1.05,.84,1.08]);
  const nose=mesh(sph(.088,28,20),new THREE.MeshStandardMaterial({color:0xd01712,roughness:.25,emissive:0xff1a08,emissiveIntensity:.5,envMap:mat(0).envMap}),head,[0,-.01,.415]);
  const smile=mesh(new THREE.TorusGeometry(.075,.009,8,24,Math.PI*.8),dark,head,[0,-.105,.408],null,[-.25,0,Math.PI*1.1]);smile.castShadow=false;
  const eyes=[],lids=[],brows=[],ears=[];
  const eb=new THREE.MeshStandardMaterial({color:0x0a0605,roughness:.08,envMap:mat(0).envMap,envMapIntensity:1.2}),hi=glow(0xffffff,1.6);
  for(const s of [-1,1]){
    const e=new THREE.Group();e.position.set(.118*s,.075,.205);e.rotation.y=.28*s;head.add(e);eyes.push(e);
    mesh(sph(.066,24,18),eb,e,[0,0,0],[.9,1.15,.75]);const h=mesh(sph(.019,10,8),hi,e,[.018,.032,.045]);h.castShadow=false;const h3=mesh(sph(.009,8,6),hi,e,[-.02,-.022,.049]);h3.castShadow=false;
    const lp=new THREE.Group();e.add(lp);mesh(new THREE.SphereGeometry(.079,24,14,0,Math.PI*2,0,Math.PI/2),fur,lp,[0,0,0],[.95,1.12,.82]);lids.push(lp);
    brows.push(mesh(CAP(.013,.06),dark,head,[.125*s,.185,.215],null,[0,0,Math.PI/2+.15*s]));
    mesh(sph(.045,16,12),mat(0xd98a6a,{roughness:1}),head,[.165*s,-.045,.2],[.9,.7,.35],[0,.7*s,0]);
    const er=new THREE.Group();er.position.set(.235*s,.09,-.03);head.add(er);ears.push({er,s});
    mesh(sph(.1,20,14),fur,er,[.1*s,.03,0],[1.35,.62,.35],[0,0,.35*s]);mesh(sph(.075,16,12),mat(0xd9a184,{roughness:1}),er,[.105*s,.03,.02],[1.2,.5,.3],[0,0,.35*s]);
    const a=[];a.push(tubeGeo([[.1*s,.22,-.04],[.17*s,.38,-.08],[.27*s,.5,-.08],[.30*s,.68,-.02],[.24*s,.8,.02]],.024,28,9));
    a.push(tubeGeo([[.17*s,.38,-.08],[.12*s,.47,.02],[.13*s,.55,.05]],.019,14,8));a.push(tubeGeo([[.26*s,.49,-.08],[.36*s,.56,-.05],[.40*s,.66,-.03]],.019,14,8));a.push(tubeGeo([[.30*s,.64,-.03],[.20*s,.67,.0],[.16*s,.73,.02]],.017,14,8));
    for(const [x,y,z,r] of [[.24,.8,.02,.024],[.13,.55,.05,.019],[.40,.66,-.03,.019],[.16,.73,.02,.017]]){const g=sph(r,10,8);g.translate(x*s,y,z);a.push(g);}
    mesh(mergeGeometries(a),ant,head);
  }
  // 头顶积雪
  const cap=new THREE.Group();head.add(cap);const sn=mat(0xe8f0ff,{roughness:.9});mesh(sph(.13),sn,cap,[0,.255,-.01],[1.15,.42,1.0]);
  if(!seated){const s2=mesh(CAP(.2,.42),sn,body,[0,1.21,-.03],[1,1,.45],[Math.PI/2,0,0]);cap.userData.back=s2;}
  // 头盔 + 护目镜
  const helmet=new THREE.Group();head.add(helmet);
  const ht=canvasTex(1024,512,(g,w,h)=>{g.fillStyle='#FF5A00';g.fillRect(0,0,w,h);});
  const hm=mat(0xffffff,{map:ht,roughness:.25,envMapIntensity:1,side:THREE.DoubleSide,rim:.3});
  mesh(new THREE.SphereGeometry(.292,44,24,0,Math.PI*2,0,Math.PI*.53),hm,helmet,[0,.03,-.015],null,[-.34,0,0]);
  const wh=mat(0xf5f5f5,{roughness:.35,rim:.3});for(const x of [-.045,.045])mesh(new THREE.TorusGeometry(Math.sqrt(.296**2-x*x),.0135,8,48,Math.PI*1.02),wh,helmet,[x,.03,-.015],[1,1,1],[0,Math.PI/2,0]).rotation.set(-.34,Math.PI/2,0,'YXZ');
  mesh(new THREE.TorusGeometry(.288,.016,8,50),mat(0x17181b,{roughness:.5}),helmet,[0,.012,-.03],null,[Math.PI/2-.25,0,0]);
  const gog=new THREE.Group();head.add(gog);
  const fr=mat(0x1b1c20,{roughness:.45}),lens=new THREE.MeshStandardMaterial({color:0xff8a2a,roughness:.06,metalness:.55,envMap:mat(0).envMap,envMapIntensity:2.2,emissive:0x5a1c00,emissiveIntensity:.5});
  for(const s of [-1,1]){const g=new THREE.Group();g.position.set(.116*s,0,.235);g.rotation.y=.32*s;gog.add(g);const t=mesh(new THREE.TorusGeometry(.082,.02,12,32),fr,g,[0,0,0],[1.12,.95,1]);mesh(sph(.083,28,18),lens,g,[0,0,-.005],[1.1,.92,.33]);}
  mesh(rod([-.04,0,.265],[.04,0,.265],.015),fr,gog);mesh(new THREE.TorusGeometry(.298,.02,8,50,Math.PI*1.2),fr,gog,[0,0,-.01],[1,1,.2],[Math.PI/2,0,Math.PI*.9+.0]);
  gog.visible=helmet.visible=false;
  return {root,body,neck,head,nose,legs,eyes,ears,cap,helmet,gog,smile,
    lid(k){lids.forEach(l=>l.rotation.x=lerp(-1.75,.75,k));},          // 0 睁眼 1 闭眼
    brow(y,rot){brows.forEach((b,i)=>{b.position.y=.185+y;b.rotation.z=Math.PI/2+(i?1:-1)*rot;});},
    eyeScale(k){eyes.forEach(e=>e.scale.setScalar(k));},
    ear(r){ears.forEach(({er,s})=>er.rotation.z=r*s);},
    glow(k){nose.material.emissiveIntensity=k;}};
}
export function makeSanta(){
  const root=new THREE.Group(),red=mat(0xb0151b,{roughness:.92,rim:.6}),wht=mat(0xf0f3f8,{roughness:1}),skin=mat(0xe9ad87,{roughness:.8}),blk=mat(0x17130f,{roughness:.5}),gold=mat(0xe0a94a,{roughness:.3,metalness:.8,envMapIntensity:1.3});
  const legs=[];for(const s of [-1,1]){const l=new THREE.Group();l.position.set(.14*s,.52,0);root.add(l);legs.push(l);mesh(CAP(.11,.24),red,l,[0,-.14,0]);mesh(CAP(.105,.12),blk,l,[0,-.36,0]);mesh(CAP(.09,.12),blk,l,[0,-.44,.07],null,[Math.PI/2,0,0]);}
  const tor=new THREE.Group();tor.position.y=.5;root.add(tor);
  const belly=mesh(sph(.37,36,26),red,tor,[0,.28,0],[1,1.06,.94]);mesh(new THREE.TorusGeometry(.352,.05,10,40),wht,tor,[0,.04,0],[.93,.88,1],[Math.PI/2,0,0]);mesh(new THREE.TorusGeometry(.366,.036,10,40),blk,tor,[0,.24,0],[1,.94,1],[Math.PI/2,0,0]);mesh(B(.11,.09,.03),gold,tor,[0,.24,.37]);
  const arms=[];for(const s of [-1,1]){const a=new THREE.Group();a.position.set(.3*s,.47,0);tor.add(a);arms.push(a);mesh(CAP(.095,.26),red,a,[0,-.17,0]);mesh(new THREE.TorusGeometry(.085,.035,8,22),wht,a,[0,-.33,0],null,[Math.PI/2,0,0]);mesh(sph(.085),blk,a,[0,-.41,0]);}
  const head=new THREE.Group();head.position.set(0,.74,.02);tor.add(head);
  mesh(sph(.205,32,22),skin,head,[0,.05,0]);mesh(sph(.047),mat(0xe07a63,{roughness:.7}),head,[0,.04,.215]);
  for(const [x,y,z,r] of [[0,-.13,.12,.16],[.1,-.07,.12,.12],[-.1,-.07,.12,.12],[.17,0,.04,.09],[-.17,0,.04,.09],[0,-.23,.13,.11]])mesh(sph(r,20,14),wht,head,[x,y,z]);
  for(const s of [-1,1])mesh(sph(.06),wht,head,[.055*s,-.01,.205],[1.4,.62,.7],[0,0,-.3*s]);
  const eyes=[],shut=[];for(const s of [-1,1]){eyes.push(mesh(sph(.024,12,10),new THREE.MeshStandardMaterial({color:0x080505,roughness:.1}),head,[.075*s,.095,.188]));shut.push(mesh(new THREE.TorusGeometry(.028,.006,6,14,Math.PI),blk,head,[.075*s,.095,.195],null,[-.2,0,Math.PI]));mesh(CAP(.014,.035),wht,head,[.078*s,.145,.185],null,[0,0,Math.PI/2+.2*s]);}
  const hat=new THREE.Group();hat.position.set(0,.15,-.01);head.add(hat);
  mesh(new THREE.TorusGeometry(.185,.052,12,36),wht,hat,[0,0,0],null,[Math.PI/2-.15,0,0]);
  {const pts=[[0,0,0],[0,.13,-.02],[.04,.25,-.05],[.13,.32,-.08],[.23,.28,-.1]],cur=new THREE.CatmullRomCurve3(pts.map(p=>V(...p)));const g=new THREE.TubeGeometry(cur,24,1,22,false),p=g.attributes.position,c=V(0,0,0);
    for(let i=0;i<=24;i++){cur.getPointAt(i/24,c);const r=.185*Math.pow(1-i/24,.75)+.018;for(let j=0;j<=22;j++){const k=i*23+j;p.setXYZ(k,c.x+(p.getX(k)-c.x)*r,c.y+(p.getY(k)-c.y)*r,c.z+(p.getZ(k)-c.z)*r);}}g.computeVertexNormals();mesh(g,red,hat);mesh(sph(.06),wht,hat,[.25,.25,-.1]);}
  return {root,legs,tor,arms,head,hat,belly,awake(k){eyes.forEach(e=>{e.visible=k;});shut.forEach(e=>{e.visible=!k;});}};
}
function gift(w,h,d,c1,c2){const g=new THREE.Group(),m=mat(c1,{roughness:.7}),r=mat(c2,{roughness:.45});mesh(B(w,h,d),m,g,[0,h/2,0]);mesh(B(w*1.015,h*1.01,d*.16),r,g,[0,h/2,0]);mesh(B(w*.16,h*1.01,d*1.015),r,g,[0,h/2,0]);
  for(const s of [-1,1])mesh(new THREE.TorusGeometry(w*.13,w*.04,8,20),r,g,[w*.13*s,h+w*.08,0],[1,.75,1],[0,.3*s,.35*s]);return g;}
export function makeSleigh(){ // 朝 +z
  const g=new THREE.Group(),red=mat(0x7d1218,{roughness:.42,envMapIntensity:.9}),gold=mat(0xd99f42,{roughness:.32,metalness:.8,envMapIntensity:1.4}),inn=mat(0x2a1512,{roughness:.9});
  const s=new THREE.Shape();s.moveTo(-.95,.42);s.lineTo(.62,.42);s.bezierCurveTo(1.0,.45,1.12,.8,1.02,1.08);s.bezierCurveTo(.92,.92,.7,.86,.45,.86);s.bezierCurveTo(.1,.86,-.05,.84,-.3,1.0);s.bezierCurveTo(-.6,1.2,-.85,1.35,-1.12,1.45);s.bezierCurveTo(-1.2,1.1,-1.12,.7,-.95,.42);
  for(const x of [-.5,.44]){const e=new THREE.ExtrudeGeometry(s,{depth:.06,bevelEnabled:true,bevelSize:.02,bevelThickness:.015,bevelSegments:3,curveSegments:20});e.rotateY(-Math.PI/2);e.translate(x+.06,0,0);mesh(e,red,g);
    const pts=s.getPoints(30).map(p=>[x+.03,p.y,p.x]);mesh(tubeGeo(pts,.028,120,8,true),gold,g);}
  mesh(B(.92,.06,1.7),inn,g,[0,.46,-.12]);mesh(B(.9,.75,.07),red,g,[0,.95,-1.02],null,[-.18,0,0]);mesh(B(.9,.42,.07),red,g,[0,.68,.86],null,[.35,0,0]);mesh(B(.9,.12,.45),inn,g,[0,.68,-.05]);
  for(const x of [-.46,.46]){mesh(tubeGeo([[x,.1,-1.25],[x,.07,-.6],[x,.07,.5],[x,.1,1.1],[x,.32,1.42],[x,.6,1.38],[x,.66,1.2]],.03,60,8),gold,g);for(const z of [-.7,0,.6])mesh(rod([x,.08,z],[x*.98,.44,z*.92],.02),gold,g);}
  const pile=new THREE.Group();g.add(pile);
  for(const [w,h,d,a,b,x,y,z,r] of [[.42,.42,.42,0x1f4d3a,0xe5b35a,-.2,.5,-.72,.1],[.36,.5,.36,0xc9ced6,0xa3161c,.22,.5,-.7,-.2],[.34,.26,.34,0x243b66,0xe9edf3,-.05,.95,-.74,.4],[.24,.24,.24,0xa3161c,0xf0f3f8,.2,1.02,-.7,.2],[.2,.18,.2,0xd99f42,0x7d1218,-.08,1.22,-.74,-.3]]){const q=gift(w,h,d,a,b);q.position.set(x,y,z);q.rotation.y=r;pile.add(q);}
  mesh(sph(.3),mat(0xe8f0ff,{roughness:.9}),g,[0,1.38,-1.06],[1.5,.18,.3]);
  return {root:g,pile};
}
export function makeBox(S=1.5,en=false){ // 品牌色礼盒：石墨黑 + 橙丝带
  const root=new THREE.Group(),m=mat(0x24272d,{roughness:.55,rim:.7}),ins=mat(0xfff1df,{roughness:.8,emissive:0xff9a3c,emissiveIntensity:0}),r=mat(C.orange,{roughness:.4,rim:.3}),walls=[];
  const lg=canvasTex(512,512,(g,w,h)=>{g.fillStyle='#24272d';g.fillRect(0,0,w,h);drawLogo(g,28,392,170);});
  for(let i=0;i<4;i++){const h=new THREE.Group();h.rotation.y=i*Math.PI/2;const p=new THREE.Group();p.position.set(0,.02,S/2);h.add(p);
    mesh(B(S,S,.035),i===0?[m,m,m,m,mat(0xffffff,{map:lg,roughness:.55}),ins]:[m,m,m,m,m,ins],p,[0,S/2,0]);mesh(B(S*.13,S*1.002,.045),r,p,[0,S/2,.002]);root.add(h);walls.push(p);}
  const lid=new THREE.Group();lid.position.y=S+.02;root.add(lid);mesh(B(S*1.07,.2,S*1.07),m,lid,[0,.03,0]);mesh(B(S*.14,.206,S*1.078),r,lid,[0,.03,0]);mesh(B(S*1.078,.206,S*.14),r,lid,[0,.03,0]);
  const bow=new THREE.Group();bow.position.y=.14;lid.add(bow);
  for(const [a,k] of [[.5,1],[Math.PI-.5,1],[2.2,.85],[Math.PI+1.0,.85]]){const L=mesh(tubeGeo([[0,0,0],[.2,.2,.0],[.42,.22,0],[.46,.08,0],[.25,.02,0],[0,0,0]],.05,40,8),r,bow,[0,0,0],[k,k,1.9],[0,a,0]);}
  mesh(sph(.085),r,bow,[0,.05,0],[1.1,.8,1.1]);
  const tag=new THREE.Group();tag.position.set(.0,S*.80,S/2+.05);root.add(tag);
  const tt=canvasTex(1024,640,(g,w,h)=>{g.fillStyle='#f7f3ea';g.fillRect(0,0,w,h);g.strokeStyle='#FF5A00';g.lineWidth=14;g.strokeRect(34,34,w-68,h-68);g.fillStyle='#24272d';g.beginPath();g.arc(w/2,92,24,0,7);g.fill();
    g.fillStyle='#1D1D1F';g.textAlign='center';if(en){g.font='700 168px "Noto Sans"';g.fillText('REINDEER',w/2,452);g.font='500 104px "Noto Sans"';g.fillStyle='#FF5A00';g.fillText('TO',w/2,246);return;}g.font='700 210px "Noto Sans SC"';g.fillText('给 驯鹿',w/2,350);g.font='500 92px "Noto Sans SC"';g.fillStyle='#FF5A00';g.fillText('TO: REINDEER',w/2,510);});
  const tm=mat(0xffffff,{map:tt,roughness:.9,rim:.1});mesh(B(.62,.39,.012),[tm,tm,tm,tm,tm,tm],tag,[0,-.2,.02]);
  return {root,walls,lid,bow,tag,ins,S};
}
export function makeSnowman(){const g=new THREE.Group(),w=mat(0xe6eefc,{roughness:.95}),k=mat(0x15161a,{roughness:.6});mesh(sph(.55),w,g,[0,.45,0],[1,.92,1]);mesh(sph(.4),w,g,[0,1.15,0]);mesh(sph(.29),w,g,[0,1.68,0]);
  for(const s of [-1,1]){mesh(sph(.035),k,g,[.1*s,1.76,.25]);mesh(tubeGeo([[.35*s,1.2,0],[.65*s,1.4,.05],[.9*s,1.38,.1]],.022,12,6),mat(0x3d271a),g);}
  const c=new THREE.ConeGeometry(.04,.3,12);c.rotateX(Math.PI/2);mesh(c,mat(C.orange),g,[0,1.67,.4]);mesh(new THREE.TorusGeometry(.27,.06,10,28),mat(0xa3161c),g,[0,1.45,0],null,[Math.PI/2,0,0]);
  const hat=new THREE.Group();hat.position.set(0,1.92,0);g.add(hat);mesh(new THREE.CylinderGeometry(.36,.36,.03,28),k,hat);mesh(new THREE.CylinderGeometry(.21,.23,.32,28),k,hat,[0,.17,0]);return {root:g,hat};}
