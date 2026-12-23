// Urban 站姿个人飞行器 + 飞行员：按 VI 手册产品图程序化建模。z+ = 前方，单位米。
import * as THREE from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {mat,glow,mesh,sph,rod,tubeGeo,canvasTex,C,V,rng,lerp,clamp,E} from '../../christmas/src/lib.js';
import {drawLogo} from '../../christmas/src/craft.js';
const CAP=(r,l)=>new THREE.CapsuleGeometry(r,l,8,18),BX=(a,b,c)=>new THREE.BoxGeometry(a,b,c);
export function makePilot({seated=false,accent=true}={}){
  const root=new THREE.Group(),suit=mat(0x1b1d22,{roughness:.62,rim:1.1}),dk=mat(0x0e0f12,{roughness:.5,rim:1}),org=mat(C.orange,{roughness:.5,rim:.3}),gry=mat(0x4a4e56,{roughness:.6});
  const hip=new THREE.Group();root.add(hip);const limb=(a,b,r,m=suit)=>{mesh(rod(a,b,r,16),m,hip);for(const p of [a,b])mesh(sph(r,16,12),m,hip,p);};
  const hy=seated?.16:.92,H=(x,y,z)=>[x,y+hy,z];
  for(const s of [-1,1]){
    if(seated){limb(H(.10*s,0,0),H(.15*s,.06,.42),.085);limb(H(.15*s,.06,.42),H(.15*s,-.28,.66),.066);mesh(CAP(.055,.16),dk,hip,H(.15*s,-.32,.74),null,[Math.PI/2,0,0]);}
    else{limb([.095*s,.92,-.02],[.13*s,.50,.02],.088);limb([.13*s,.50,.02],[.14*s,.12,-.02],.068);mesh(CAP(.062,.17),dk,hip,[.145*s,.065,.05],null,[Math.PI/2,0,0]);mesh(CAP(.066,.1),dk,hip,[.14*s,.17,-.02]);mesh(sph(.075,14,10),dk,hip,[.13*s,.50,.045],[1,1.2,.7]);}
  }
  mesh(CAP(.155,.10),suit,hip,H(0,.05,0),[1.05,.8,.8]);
  const tor=new THREE.Group();tor.position.set(0,hy+.06,0);root.add(tor);
  mesh(CAP(.168,.26),suit,tor,[0,.25,0],[1.12,1,.78]);mesh(CAP(.1,.24),suit,tor,[0,.45,0],[1,1,.95],[0,0,Math.PI/2]);
  for(const s of [-1,1])mesh(tubeGeo([[.1*s,.52,.06],[.11*s,.34,.145],[.10*s,.12,.135]],.017,18,6),accent?org:gry,tor);
  mesh(BX(.2,.03,.02),accent?org:gry,tor,[0,.30,.145]);
  const el=seated?[.31,.20,.10]:[.32,.20,-.06],ha=seated?[.29,.10,.36]:[.285,.245,.245];
  for(const s of [-1,1]){const p=a=>[a[0]*s,a[1],a[2]];const sh=[.215*s,.45,0];mesh(sph(.078,16,12),suit,tor,sh);
    mesh(rod(sh,p(el),.063,14),suit,tor);mesh(sph(.063,14,10),dk,tor,p(el));mesh(rod(p(el),p(ha),.052,14),suit,tor);mesh(sph(.06,16,12),dk,tor,p(ha),[1,1.1,1.1]);}
  const head=new THREE.Group();head.position.set(0,.66,.01);tor.add(head);mesh(new THREE.CylinderGeometry(.06,.075,.12,14),dk,tor,[0,.56,0]);
  const hel=mat(0x26292f,{roughness:.28,envMapIntensity:1.1,rim:1});
  mesh(sph(.152,36,26),hel,head,[0,.075,-.01],[.95,1.02,1.1]);
  mesh(CAP(.044,.075),hel,head,[0,-.040,.135],[1.05,1,1.2],[0,0,Math.PI/2]);for(const x of [-.03,0,.03])mesh(BX(.016,.030,.01),dk,head,[x,-.038,.185]);for(const s of [-1,1])mesh(rod([.115*s,-.03,.10],[.13*s,.0,-.02],.042,12),hel,head);
  mesh(new THREE.CylinderGeometry(.128,.140,.014,30,1,false,-1.0,2.0),hel,head,[0,.168,.055],[1,1,1.22],[.10,0,0]);for(const s of [-1,1])mesh(sph(.026,14,10),dk,head,[.143*s,.105,.02]);
  const vis=new THREE.Group();head.add(vis);
  const visM=new THREE.MeshStandardMaterial({color:0x15100c,roughness:.04,metalness:.7,envMap:mat(0).envMap,envMapIntensity:2.4,emissive:0xffffff,emissiveIntensity:.0,emissiveMap:canvasTex(1024,512,(g,w,h)=>{const q=g.createLinearGradient(0,0,0,h);q.addColorStop(0,'#05070f');q.addColorStop(.42,'#141a38');q.addColorStop(.56,'#ff7a22');q.addColorStop(.61,'#ffd9a0');q.addColorStop(.63,'#5a1e08');q.addColorStop(1,'#080506');g.fillStyle=q;g.fillRect(0,0,w,h);g.fillStyle='rgba(255,255,255,.75)';g.beginPath();g.ellipse(w*.30,h*.24,w*.09,h*.035,-.25,0,7);g.fill();})});
  mesh(new THREE.SphereGeometry(.1575,48,20,Math.PI*.17,Math.PI*.66,Math.PI*.355,Math.PI*.215),visM,vis,[0,.068,-.004],[.95,1.0,1.1]);{const fr=[];for(let i=0;i<=40;i++){const a=i/40*Math.PI*2,ph=lerp(-.33,.33,(Math.cos(a)*1.0+1)/2)*Math.PI*1.0,th=Math.PI*(.4625+.1075*Math.sign(Math.sin(a))*Math.pow(Math.abs(Math.sin(a)),.35));fr.push([Math.sin(ph)*Math.sin(th)*.1585*.95,Math.cos(th)*.1585,Math.cos(ph)*Math.sin(th)*.1585*1.1]);}mesh(tubeGeo(fr,.0065,90,8,true),dk,vis,[0,.068,-.004]);}
  mesh(new THREE.TorusGeometry(.150,.012,8,44),accent?org:gry,head,[0,.09,-.01],[.97,1.1,1],[0,Math.PI/2,0]);
  return {root,tor,head,vis,visM};
}
export function makeUrban(){
  const root=new THREE.Group(),wht=mat(0xe9ecf0,{roughness:.32,envMapIntensity:.8,rim:.5,side:THREE.DoubleSide}),blk=mat(0x111216,{roughness:.55,rim:.6,side:THREE.DoubleSide}),lou=mat(0x202329,{roughness:.42,metalness:.25,rim:.9}),pit=mat(0x050506,{roughness:.9});
  const oct=(r,k=1)=>{const s=new THREE.Shape();for(let i=0;i<8;i++){const a=(i+.5)*Math.PI/4,x=Math.cos(a)*r,y=Math.sin(a)*r*k;i?s.lineTo(x,y):s.moveTo(x,y);}s.closePath();return s;};
  const pods=[],R=.50,fans=[];
  const rimTex=canvasTex(512,128,(g,w,h)=>{g.fillStyle='#e9ecf0';g.fillRect(0,0,w,h);drawLogo(g,w*.18,h*.25,w*.64,{dark:'#1D1D1F',word:true});});
  for(const [sx,sz] of [[1,1],[-1,1],[1,-1],[-1,-1]]){
    const p=new THREE.Group();p.position.set(.545*sx,.16,.545*sz);root.add(p);pods.push(p);
    const o=oct(R),h=new THREE.Path();oct(R-.035).getPoints().reverse().forEach((q,i)=>i?h.lineTo(q.x,q.y):h.moveTo(q.x,q.y));o.holes.push(h);
    const g=new THREE.ExtrudeGeometry(o,{depth:.135,bevelEnabled:true,bevelSize:.012,bevelThickness:.012,bevelSegments:2});g.rotateX(-Math.PI/2);mesh(g,wht,p);
    const f=new THREE.CylinderGeometry(R-.04,R-.04,.012,8);f.rotateY(Math.PI/8);mesh(f,pit,p,[0,.02,0]);
    // 斜脊格栅
    const L=[],n=22;for(let i=0;i<n;i++){const u=(i+.5)/n*2-1,x=u*(R-.05),half=Math.min(R*.924-.05,(R*1.307-.06)-Math.abs(x)),yy=.150+.085*(1-Math.abs(u));for(const s of [-1,1]){const len=half,q=new THREE.BoxGeometry(.030,.010,len);q.rotateZ((u<0?1:-1)*.55);q.translate(0,0,0);
        const m=new THREE.Matrix4().makeRotationX(s*.10);q.translate(0,0,s*len/2);q.applyMatrix4(m);q.translate(x,yy+.02,0);L.push(q);}}
    const lg=mergeGeometries(L);lg.rotateY(sx*sz>0?-Math.PI/4:Math.PI/4);mesh(lg,lou,p);
    // 格栅下的风扇
    const F=new THREE.Group();F.position.y=.09;p.add(F);for(let i=0;i<7;i++){const b=mesh(BX(.07,.008,.40),mat(0x3a3e46,{roughness:.4}),F,[0,0,0],null,[0,i/7*Math.PI*2,0]);b.geometry=b.geometry.clone().translate(0,0,.22);}fans.push({F,d:sx*sz});
    const a=Math.atan2(sx,sz),fr=mesh(new THREE.PlaneGeometry(.355,.105),mat(0xffffff,{map:rimTex,roughness:.35,rim:.3}),p,[Math.sin(a)*(R*.924+.0145),.068,Math.cos(a)*(R*.924+.0145)],null,[0,a,0]);fr.castShadow=false;
    const led=mesh(BX(.12,.012,.012),glow(sz>0?0xffffff:0xff5a00,2.4),p,[Math.sin(a)*(R*.924+.016),.004,Math.cos(a)*(R*.924+.016)],null,[0,a,0]);led.castShadow=false;
  }
  mesh(BX(.52,.10,.52),wht,root,[0,.24,0],null,[0,Math.PI/4,0]);mesh(BX(.50,.02,.44),blk,root,[0,.30,.02]);
  for(const s of [-1,1])mesh(tubeGeo([[.3*s,.17,.45],[.36*s,.04,.40],[.36*s,.015,0],[.36*s,.04,-.40],[.3*s,.17,-.45]],.020,30,8),blk,root);
  // 立柱：C 形截面放样，外白内黑，顶部展开成环抱扶手
  const lv=[];for(let i=0;i<=30;i++){const y=lerp(.29,1.42,i/30),k=E.ios(clamp((y-1.02)/.26)),k2=E.ios(clamp((y-.29)/.4));lv.push({y,w:lerp(lerp(.235,.185,k2),.375,k),d:lerp(.13,.60,k*k),zb:lerp(lerp(-.30,-.27,k2),-.30,k)});}
  const surf=(off,m)=>{const S=36,pos=[],idx=[];for(const q of lv)for(let j=0;j<=S;j++){const s=(j/S*2-1),a=s*Math.PI/2,x=(q.w-off)*Math.sign(a)*Math.pow(Math.abs(Math.sin(a)),.72),z=q.zb+off+(q.d-off)*(1-Math.pow(Math.cos(a),.62));let y=q.y;if(y>1.2)y-=.035*E.ios(clamp((z-(-.1))/.4));pos.push(x,y,z);}
    for(let i=0;i<lv.length-1;i++){for(let j=0;j<S;j++){const q=lv[i];if(q.y<1.17){}const a=i*(S+1)+j,b=a+1,c=a+S+1,d=c+1;idx.push(a,c,b,b,c,d);}}
    const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setIndex(idx);g.computeVertexNormals();mesh(g,m,root);return pos.slice(-(S+1)*3);};
  const t1=surf(0,wht),t2=surf(.032,blk);{const pos=[],idx=[],n=t1.length/3;for(let j=0;j<n;j++){pos.push(...t1.slice(j*3,j*3+3),...t2.slice(j*3,j*3+3));}for(let j=0;j<n-1;j++){const a=j*2;idx.push(a,a+2,a+1,a+1,a+2,a+3);}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setIndex(idx);g.computeVertexNormals();mesh(g,wht,root);}
  const back=canvasTex(256,768,(g,w,h)=>{g.fillStyle='#e9ecf0';g.fillRect(0,0,w,h);drawLogo(g,50,60,156,{dark:'#1D1D1F',word:true});g.fillStyle='#1D1D1F';g.font='700 40px "Noto Sans SC"';g.textAlign='center';g.fillText('URBAN',w/2,142);g.fillRect(w/2-2,200,4,330);});
  const bp=mesh(new THREE.PlaneGeometry(.21,.62),mat(0xffffff,{map:back,roughness:.35,rim:.3}),root,[0,.86,-.2735],null,[0,Math.PI,0]);bp.castShadow=false;
  // 双手柄 + 屏幕
  const scr=glow(0x9fd0ff,.9);for(const s of [-1,1]){mesh(rod([.30*s,1.36,.24],[.29*s,1.50,.27],.022),blk,root);const p=new THREE.Group();p.position.set(.285*s,1.60,.30);p.rotation.set(-.5,.10*s,0);root.add(p);mesh(BX(.17,.09,.016),blk,p);const q=mesh(new THREE.PlaneGeometry(.155,.076),scr,p,[0,0,-.0095],null,[0,Math.PI,0]);q.castShadow=false;}
  const pilot=makePilot();pilot.root.position.set(0,.31,-.02);root.add(pilot.root);
  return {root,pods,fans,pilot,scr,spin(a){fans.forEach(({F,d})=>F.rotation.y=a*d);}};
}
