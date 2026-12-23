// Dream ST：按 VI 手册产品图程序化建模。z+ = 机头，单位米。
import * as THREE from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {mat,glow,mesh,sph,rod,canvasTex,C,V,rng} from './lib.js';
import {LOGO} from './logo.js';
export function drawLogo(g,x,y,w,{dark='#fff',word=false}={}){
  const x0=word?728:336,x1=1568,s=w/(x1-x0);g.save();g.translate(x,y);g.scale(s,s);g.translate(-x0,-430);
  for(const [c,d] of LOGO){const n=parseFloat(d.slice(1));if(word&&/^M\s*[3-6]\d\d[. ]/.test(d))continue;g.fillStyle=c==='o'?'#FF5A00':dark;g.fill(new Path2D(d));}
  g.restore();return s;}
// 放样外壳：每段 [z, 半宽, 顶y, 腰y, 底y]
function shell(secs,part){
  const pos=[],uv=[],idx=[];const N=part==='top'?9:7;
  for(const [z,w,yt,ym,yb] of secs){
    const P=part==='top'
      ?[[-1,ym],[-.93,ym+(yt-ym)*.45],[-.74,yt-(yt-ym)*.12],[-.5,yt],[0,yt+.008],[.5,yt],[.74,yt-(yt-ym)*.12],[.93,ym+(yt-ym)*.45],[1,ym]]
      :[[1,ym],[.93,ym-.02],[.72,yb+.02],[0,yb],[-.72,yb+.02],[-.93,ym-.02],[-1,ym]];
    for(const [a,y] of P){pos.push(a*w,y,z);uv.push(.5+a*w/1.0,(z+1.6)/3.2);}
  }
  for(let i=0;i<secs.length-1;i++)for(let j=0;j<N-1;j++){const a=i*N+j,b=a+1,c=a+N,d=c+1;idx.push(a,b,c,b,d,c);}
  for(const e of [0,secs.length-1]){const o=e*N;for(let j=1;j<N-1;j++)e?idx.push(o,o+j,o+j+1):idx.push(o,o+j+1,o+j);}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));g.setIndex(idx);
  const f=g.toNonIndexed();f.computeVertexNormals();return f;
}
export function makeCraft({pro=false}={}){
  const root=new THREE.Group(),body=new THREE.Group();root.add(body);
  const mTube=mat(0x15161a,{roughness:.38,metalness:.35,rim:.9}),mCarbon=mat(0x101114,{roughness:.42,metalness:.3,rim:.7});
  const mGrey=mat(0x5d6168,{roughness:.5,side:THREE.DoubleSide}),mSil=mat(0xc3c7cd,{roughness:.45}),mBlk=mat(0x0c0d10,{roughness:.6});
  // 桁架
  const T=[],J=[],add=(a,b,r=.019)=>{T.push(rod(a,b,r));for(const p of [a,b]){const s=sph(r*1.02,10,8);s.translate(...p);J.push(s);}};
  for(const s of [-1,1]){const p=(x,y,z)=>[x*s,y,z];
    const up=[[.27,.6,1.18],[.40,.6,.5],[.41,.6,-.45],[.28,.6,-1.2]],lo=[[.24,.05,.62],[.27,.05,0],[.24,.05,-.62]];
    for(let i=0;i<3;i++)add(p(...up[i]),p(...up[i+1]));add(p(...lo[0]),p(...lo[1]));add(p(...lo[1]),p(...lo[2]));
    add(p(...lo[0]),p(.27,.52,1.12));add(p(...lo[2]),p(.27,.52,-1.14));
    const mid=[[.42,.33,.38],[.43,.33,-.36]];add(p(...mid[0]),p(...mid[1]));
    add(p(...mid[0]),p(...up[1]));add(p(...mid[1]),p(...up[2]));add(p(...mid[0]),p(...lo[0]));add(p(...mid[1]),p(...lo[2]));
    add(p(...lo[1]),p(...mid[0]),.013);add(p(...lo[1]),p(...mid[1]),.013);add(p(...mid[0]),p(.27,.52,1.12),.015);add(p(...mid[1]),p(.27,.52,-1.14),.015);
    add(p(.24,.05,.62),p(.33,.6,.85),.013);add(p(.24,.05,-.62),p(.33,.6,-.85),.013);
    // 防滚架
    const A=[.27,.74,-.98],B=[.26,1.44,-.56],D=[.25,1.33,.32],F=[.28,.76,.92];
    add(p(...A),p(...B),.022);add(p(...B),p(...D),.022);add(p(...D),p(...F),.022);add(p(...B),p(.39,.6,-.5),.022);add(p(...D),p(.36,.62,.62),.016);
    add(p(...A),p(.26,1.1,-.54),.014);
  }
  for(const [a,b] of [[[.26,1.44,-.56],0],[[.25,1.33,.32],0],[[.24,.05,.62],0],[[.24,.05,-.62],0],[[.27,.05,0],0],[[.28,.98,.7],0],[[.27,.52,1.12],0],[[.27,.52,-1.14],0]])add(a,[-a[0],a[1],a[2]]);
  add([.26,1.44,-.56],[-.36,.66,-.52],.014);add([-.26,1.44,-.56],[.36,.66,-.52],.014);
  mesh(mergeGeometries(T),mTube,body);mesh(mergeGeometries(J),mTube,body);
  // 前后整流罩
  const deco=canvasTex(1024,2048,(g,w,h)=>{g.fillStyle=pro?'#eef0f2':'#FF5A00';g.fillRect(0,0,w,h);if(pro){g.fillStyle='#FF5A00';g.fillRect(0,h*.02,w,h*.012);return;}
    g.fillStyle='#f4f4f4';for(const x of [-.052,.022])g.fillRect(w*(.5+x),0,w*.03,h);
    const cy=h*(1-(1.17+1.6)/3.2);g.fillStyle='#17181b';g.beginPath();g.ellipse(w*.5,cy,w*.082,h*.0256,0,0,7);g.fill();
    g.save();g.translate(w*.5,cy);g.scale(1.25*.8,-.8);g.fillStyle='#fff';g.font='italic 700 92px "Noto Sans SC",sans-serif';g.textAlign='center';g.textBaseline='middle';g.fillText('25',-4,6);g.restore();
    g.strokeStyle='rgba(60,20,0,.75)';g.lineWidth=5;for(const s of [-1,1]){g.beginPath();g.moveTo(w*(.5+s*.25),h*.36);g.lineTo(w*(.5+s*.25),h*.24);g.lineTo(w*(.5+s*.17),h*.2);g.stroke();}
  });
  const mOr=mat(0xffffff,{map:deco,roughness:.32,envMapIntensity:.9,side:THREE.DoubleSide,rim:.35});
  const nose=[[.38,.40,.74,.68,.60],[.6,.39,.80,.68,.54],[.95,.37,.85,.67,.47],[1.25,.33,.80,.64,.46],[1.45,.28,.71,.61,.49],[1.52,.24,.65,.60,.53]];
  mesh(shell(nose,'top'),mOr,body);mesh(shell(nose.slice(1),'bot'),mGrey,body);
  const tail=[[-1.5,.22,.72,.64,.56],[-1.42,.28,.80,.64,.52],[-1.05,.33,.85,.66,.5],[-.72,.36,.80,.67,.54]];
  mesh(shell(tail,'top'),mOr,body);mesh(shell(tail,'bot'),mGrey,body);
  const led=mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V(-.33,.645,1.25),V(-.28,.615,1.455),V(-.1,.603,1.535),V(.1,.603,1.535),V(.28,.615,1.455),V(.33,.645,1.25)]),30,.011,6),glow(0xffffff,2),body);led.castShadow=false;
  // 侧板 + 字标
  const sideTex=canvasTex(1024,360,(g,w,h)=>{g.fillStyle='#74787f';g.fillRect(0,0,w,h);g.fillStyle='#3a3d43';for(let i=0;i<9;i++)for(let j=0;j<3;j++){g.beginPath();g.moveTo(90+i*105+(j%2)*50,235+j*42);g.lineTo(130+i*105+(j%2)*50,265+j*42);g.lineTo(55+i*105+(j%2)*50,265+j*42);g.fill();}
    drawLogo(g,190,56,640,{word:true});});
  for(const s of [-1,1]){const g=new THREE.BufferGeometry(),x=.425*s;
    const q=[[.52,.70],[-.55,.70],[-.40,.36],[.30,.36]];g.setAttribute('position',new THREE.Float32BufferAttribute(q.flatMap(([z,y])=>[x,y,z]),3));
    g.setAttribute('uv',new THREE.Float32BufferAttribute(q.flatMap(([z,y])=>[s>0?(.52-z)/1.07:1-(.52-z)/1.07,(y-.36)/.34]),2));g.setIndex([0,1,2,0,2,3]);g.computeVertexNormals();
    mesh(g,mat(0xffffff,{map:sideTex,side:THREE.DoubleSide,roughness:.5}),body);}
  // 地板 / 座椅
  mesh(new THREE.BoxGeometry(.5,.02,1.2),mBlk,body,[0,.09,0]);
  mesh(new THREE.BoxGeometry(.5,.08,.5),mGrey,body,[0,.42,-.15]);
  mesh(new THREE.BoxGeometry(.5,.62,.05),mGrey,body,[0,.74,-.43],null,[-.16,0,0]);
  const hr=canvasTex(512,512,(g,w,h)=>{g.fillStyle='#d3d6da';g.fillRect(0,0,w,h);drawLogo(g,96,216,320,{dark:'#1D1D1F',word:true});});
  const hrG=new THREE.CylinderGeometry(.2,.2,.05,8);hrG.rotateY(Math.PI/8);hrG.rotateX(Math.PI/2);
  mesh(hrG,mSil,body,[0,1.17,-.5]);const hp=mesh(new THREE.CircleGeometry(.19,8,Math.PI/8),mat(0xffffff,{map:hr}),body,[0,1.17,-.473]);hp.castShadow=false;
  for(const s of [-1,1])mesh(rod([.33*s,.5,.28],[.33*s,.78,.30],.014),mBlk,body);
  if(pro){mesh(new THREE.BoxGeometry(.42,.13,.34),mBlk,body,[0,1.53,-.42],null,[-.06,0,0]);for(const s of [-1,1]){mesh(rod([.2*s,-.06,.62],[.2*s,-.06,-.62],.022),mTube,body);mesh(rod([.2*s,-.06,.62],[.22*s,.05,.86],.022),mTube,body);mesh(rod([.2*s,-.06,-.62],[.22*s,.05,-.86],.022),mTube,body);}mesh(new THREE.CylinderGeometry(.03,.03,.14,12),mTube,body,[.25,1.42,.30]);}
  // 机臂（可折叠）+ 共轴双桨
  const blade=(()=>{const sh=[],n=10;for(let i=0;i<=n;i++){const k=i/n;sh.push([.05+k*.58,.02+.05*Math.sin(Math.min(1,k*1.9+.12)*Math.PI*.62)*(1-k*.45)]);}
    const pos=[],idx=[];sh.forEach(([r,c],i)=>{const tw=.34*(1-i/n)+.08;for(const u of [-.4,.6]){pos.push(r,-u*c*Math.sin(tw)*1.2+.0,u*c*1.7);}});
    for(let i=0;i<n;i++){const a=i*2;idx.push(a,a+1,a+2,a+1,a+3,a+2);}
    const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setIndex(idx);g.computeVertexNormals();
    const h=g.clone().rotateY(Math.PI);return mergeGeometries([g,h]);})();
  const mBlade=mat(0x1b1d22,{roughness:.4,side:THREE.DoubleSide,rim:1.1});
  const discT=canvasTex(512,512,(g,w)=>{const r=rng(5),im=g.createImageData(w,w);for(let y=0;y<w;y++)for(let x=0;x<w;x++){const dx=x/w*2-1,dy=y/w*2-1,R=Math.hypot(dx,dy),a=Math.atan2(dy,dx);
      let k=R<1?(.10+.32*Math.pow(.5+.5*Math.cos(2*a),3)):0;k*=Math.min(1,(1-R)*18)*Math.min(1,R*7);if(R>.93&&R<.985)k+=.18;const i=(y*w+x)*4;im.data[i]=im.data[i+1]=im.data[i+2]=255;im.data[i+3]=k*255;}g.putImageData(im,0,0);});
  const mDisc=new THREE.MeshBasicMaterial({map:discT,color:col3(.34,.42,.56),transparent:true,depthWrite:false,side:THREE.DoubleSide});
  function col3(r,g,b){return new THREE.Color(r,g,b);}
  const arms=[],props=[];
  const ledG=glow(0x35ff5a,2.2);
  for(const sz of [1,-1])for(const sx of [1,-1]){
    const h=new THREE.Group();h.position.set(.52*sx,.6,1.0*sz);body.add(h);
    mesh(rod([.2*sx,.6,1.0*sz],[.52*sx,.6,1.0*sz],.036),mCarbon,body);
    mesh(new THREE.BoxGeometry(.15,.095,.1),mBlk,h);mesh(rod([0,-.07,0],[0,.07,0],.032),mTube,h);
    mesh(rod([0,0,0],[.98*sx,0,0],.034,14),mCarbon,h);
    for(const x of [.12,.2])mesh(rod([x*sx,0,0],[(x+.025)*sx,0,0],.044,14),mTube,h);
    const m=new THREE.Group();m.position.set(1.02*sx,0,0);h.add(m);
    mesh(new THREE.BoxGeometry(.17,.13,.15),mBlk,m);
    for(const y of [.115,-.115]){mesh(new THREE.CylinderGeometry(.082,.082,.095,24),mCarbon,m,[0,y,0]);mesh(new THREE.CylinderGeometry(.088,.088,.012,24),mTube,m,[0,y*1.5,0]);}
    for(const s of [-1,1]){const l=mesh(new THREE.BoxGeometry(.022,.065,.02),ledG,m,[.04*sx,0,.078*s]);l.castShadow=false;}
    const l=mesh(new THREE.BoxGeometry(.02,.065,.03),ledG,m,[.088*sx,0,0]);l.castShadow=false;
    for(const y of [.2,-.2]){const P=new THREE.Group();P.position.y=y;m.add(P);
      const b=mesh(blade,mBlade,P);mesh(new THREE.CylinderGeometry(.03,.035,.035,14),mTube,P);
      const d=new THREE.Mesh(new THREE.CircleGeometry(.63,48),mDisc);d.rotation.x=-Math.PI/2;P.add(d);
      props.push({P,b,d,dir:(y>0?1:-1)*sx*sz,ph:props.length*1.3});}
    arms.push({h,sx,sz,m});
  }
  const noseLight=V(0,.62,1.6);
  return {root,body,arms,props,led,
    fold(ks){arms.forEach((a,i)=>{const k=Array.isArray(ks)?ks[i]:ks;a.h.rotation.y=a.sx*a.sz*k*1.72;});},
    // turns = 桨累计转角（弧度），blur 0..1 = 桨盘虚化
    spin(turns,blur){for(const p of props){p.P.rotation.y=p.ph+turns*p.dir;p.b.visible=blur<.75;p.d.visible=blur>.02;}mDisc.opacity=Math.min(1,blur);},
    ledColor(k){led.material.color.setRGB(2*k+.2,2*k+.2,2.1*k+.2);},noseLight};
}
