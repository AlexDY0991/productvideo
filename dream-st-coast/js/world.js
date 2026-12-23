/* world.js — 天空、海洋、无限地形区块（路面/崖壁/拍岸浪/桥/植被/路灯）、地标、雨、粒子 */
(() => {
'use strict';
const { Geo, U, Road, CHUNK } = G, V3 = THREE.Vector3, C = THREE.Color, NCH = 13;
const W = G.World = {};
const SM = o => new THREE.ShaderMaterial({ ...o, uniforms: { ...U, ...(o.uniforms || {}) } });
const std = (o, p = {}) => G.patch(new THREE.MeshStandardMaterial(o), p);

// ───────── 天空 ─────────
const skyMat = () => SM({ side: THREE.BackSide, depthWrite: false, uniforms: { uEnv: { value: 0 } },
  vertexShader: `varying vec3 vD;void main(){vD=position;vec4 p=projectionMatrix*viewMatrix*vec4(position+cameraPosition,1.);gl_Position=p.xyww;}`,
  fragmentShader: `varying vec3 vD;uniform float uEnv;${G.glsl}
  float cl(vec2 p){float a=texture2D(tNoise,p).r,b=texture2D(tNoise,p*2.7+.31).g,c=texture2D(tNoise,p*7.1+.7).r;return a*.58+b*.29+c*.13;}
  float ridge(float a,float f,float o){return texture2D(tNoise,vec2(a*f+o,o*3.1)).r*.7+texture2D(tNoise,vec2(a*f*4.3+o,.37+o)).g*.3;}
  void main(){vec3 d=normalize(vD);vec3 c=skyBase(d);float sd=max(dot(d,uSun),0.);
    if(d.y>.005){vec2 p=d.xz/(d.y+.16);
      vec2 w=vec2(uTime*.0016,uTime*.0009);float n=cl(p*.052+w),n2=cl(p*.052+w+uSun.xz*.022);
      // 落日高积云：迎光边缘燃烧，背光偏紫
      float cov=smoothstep(.47,.74,n),lit=clamp((n-n2)*5.+.5,0.,1.);
      vec3 cc=mix(vec3(.34,.20,.33),vec3(1.45,.50,.27),lit*(.35+.65*pow(sd,2.)))+vec3(1.7,.62,.18)*pow(sd,16.)*(1.-cov*.6);
      float str=smoothstep(.5,.8,cl(vec2(p.x*.018+p.y*.05,p.y*.012)+w*.6));cc=mix(cc,cc*1.1,str);
      vec3 day=mix(c,cc,cov*.82*smoothstep(.0,.14,d.y));day=mix(day,vec3(1.25,.42,.38)*(.45+.7*pow(sd,3.)),str*.35*(1.-cov)*smoothstep(.03,.2,d.y));
      // 雨夜层云：城市霓虹从底部托亮，闪电从内部照亮
      float nc=smoothstep(.30,.72,n);vec3 ng=mix(vec3(.018,.020,.05),mix(vec3(.05,.045,.11),vec3(.24,.05,.20),smoothstep(-.4,.9,d.x)),nc*exp(-d.y*2.2));
      ng+=vec3(.6,.68,1.1)*uFlash*pow(nc,2.)*1.8*smoothstep(.55,.0,abs(d.x+.25));
      ng+=vec3(.20,.28,.42)*pow(sd,40.)*(1.-nc*.6)*1.2;
      c=mix(day,mix(c,ng,.85*smoothstep(0.,.12,d.y)),uNight);}
    // 太阳
    float sun=smoothstep(.99935,.9996,dot(d,uSun));c+=vec3(34.,17.,6.)*sun*(1.-uNight)*(1.-uEnv*.9);
    // 远山剪影（只在内陆一侧与正前方）+ 夜晚山脚灯火
    float a=atan(d.x,-d.z);float side=smoothstep(-.55,.25,a)*smoothstep(3.1,2.2,a);
    for(int i=0;i<3;i++){float fi=float(i);float h=side*(.018+.085*ridge(a,.11+.04*fi,.2+fi*.23)*(1.-fi*.27))-.004;
      if(side>.01&&d.y<h){vec3 m=mix(fogCol(d)*(.80-.17*fi),mix(vec3(.02,.022,.05),vec3(.05,.02,.06),.5),uNight*.75);
        float y=d.y/max(h,.001);vec2 g=vec2(a*260.,d.y*900.);float tw=step(.93,hash21(floor(g)))*step(y,.45)*smoothstep(.0,.2,side);
        vec2 q=fract(g)-.5;m+=uNight*tw*smoothstep(.4,.0,length(q))*mix(vec3(1.6,.9,.45),mix(vec3(1.5,.2,.9),vec3(.2,1.1,1.6),hash21(floor(g)+7.)),step(.6,hash21(floor(g)+3.)))*(.7+.3*sin(uTime*3.+g.x))*1.4;c=m;}}
    if(uEnv>.5&&d.y<0.)c=mix(vec3(.16,.09,.06),mix(vec3(.02,.02,.035),vec3(.12,.02,.10),smoothstep(.1,.9,abs(sin(a*3.)))),uNight);
    if(uEnv>.5&&uNight>.5){float k=smoothstep(.93,1.,sin(a*6.+1.))*smoothstep(.12,.3,d.y)*smoothstep(.6,.4,d.y);c+=lampCol(floor(a*1.9+8.))*k*3.5;}
    gl_FragColor=vec4(c,1.);}` });

// ───────── 海洋 ─────────
const WAVE = `
const float K0=6.2831853/1920.;
vec3 wave(vec2 p,float fade){vec3 o=vec3(0.);
  #define WV(kx,kz,a,sp) {float ph=K0*(kx*p.x+kz*p.y)+uTime*sp;float am=a*fade;o.y+=am*sin(ph);o.xz-=am*.8*normalize(vec2(kx,kz))*cos(ph);}
  WV(-46.,12.,.52,1.15) WV(-71.,-31.,.30,1.5) WV(-118.,64.,.15,2.1) WV(-30.,38.,.34,.9) return o;}`;
const oceanMat = () => SM({
  vertexShader: `varying vec3 vWP;varying float vH;varying float vF;${G.glsl}${WAVE}
    void main(){vec4 w=modelMatrix*vec4(position,1.);float L=length(w.xz-cameraPosition.xz);float f=smoothstep(520.,40.,L);float u=w.x-roadX(-w.z);f*=.35+.65*smoothstep(-55.,-140.,u);
    vec3 o=wave(w.xz,f);vH=o.y;vF=f;w.xyz+=o;vWP=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
  fragmentShader: `varying vec3 vWP;varying float vH;varying float vF;uniform sampler2D tWaterN;${G.glsl}
    void main(){vec3 V=cameraPosition-vWP;float L=length(V);V/=L;vec2 p=vWP.xz;float K=1./1920.;
      vec2 n1=texture2D(tWaterN,p*(64.*K)+vec2(uTime*.021,uTime*.008)).xy-.5,n2=texture2D(tWaterN,p.yx*(150.*K)+vec2(-uTime*.03,uTime*.024)).xy-.5,n3=texture2D(tWaterN,p*(17.*K)-vec2(uTime*.006,0.)).xy-.5;
      float far=smoothstep(900.,60.,L);vec2 nn=(n1*.75+n2*.55*far+n3*.8)*mix(.42,1.05,far);vec3 N=normalize(vec3(nn.x,1.,nn.y));
      float ndv=max(dot(N,V),0.);float F=.02+.98*pow(1.-ndv,5.);vec3 R=reflect(-V,N);R.y=abs(R.y);
      vec3 sky=min(skyBase(R),vec3(3.));float u=p.x-roadX(-p.y);
      float shal=smoothstep(-120.,-25.,u);
      vec3 deep=mix(vec3(.010,.055,.085),vec3(.004,.010,.024),uNight),sha=mix(vec3(.05,.24,.23),vec3(.010,.030,.050),uNight);
      vec3 body=mix(deep,sha,shal*.75);body+=mix(vec3(.10,.30,.24),vec3(.01,.03,.05),uNight)*max(vH,0.)*.55*(.4+pow(max(dot(-V,uSun),0.),3.)*2.);
      vec3 c=mix(body,sky,clamp(F,0.,1.));
      // 落日碎金：高光随法线闪烁
      vec3 H=normalize(V+uSun);float sp=pow(max(dot(N,H),0.),420.)*26.+pow(max(dot(N,H),0.),60.)*.55;
      c+=mix(vec3(3.2,1.35,.45),vec3(.16,.24,.42),uNight)*sp*smoothstep(-.02,.1,uSun.y);
      // 白浪
      float fo=texture2D(tNoise,p*(30.*K)+vec2(uTime*.01,0.)).a*texture2D(tNoise,p*(110.*K)-vec2(uTime*.016,0.)).g;float cap=smoothstep(.30,.95,vH*vF)*smoothstep(.3,.62,fo+.12);
      c=mix(c,mix(vec3(1.05,.72,.55),vec3(.10,.13,.22),uNight),cap*.8);
      c+=uNight*lampCol(floor(-p.y/60.+.5))*exp(u*.022)*.05*smoothstep(-160.,0.,u)*(.4+N.x*2.);
      c+=vec3(.4,.5,.8)*uFlash*F*.8;
      gl_FragColor=vec4(applyFog(c,vWP),1.);}` });

// ───────── 地形/路面材质 ─────────
const terrainMat = () => std({ color: '#fff', roughness: .95, metalness: 0 }, { key: 'terrain', lamp: .48,
  vPars: 'attribute float aU;varying float vU;', vBegin: 'vU=aU;',
  pars: 'varying float vU;float gWet;',
  color: `{float K=1./1920.;vec3 wp=vWP;vec4 a=texture2D(tNoise,wp.xz*(26.*K)),b=texture2D(tNoise,wp.xz*(170.*K)),e=texture2D(tNoise,wp.xz*(700.*K));
    vec3 gn=normalize(cross(dFdx(vWP),dFdy(vWP)));if(gn.y<0.)gn=-gn;float slope=1.-gn.y;
    float st=texture2D(tNoise,vec2(wp.z*(60.*K),wp.y*.045)).g,st2=texture2D(tNoise,vec2((wp.x+wp.z)*.021,wp.y*.31)).r;
    vec3 gold=mix(vec3(.46,.29,.095),vec3(.62,.43,.17),b.r),green=mix(vec3(.105,.135,.045),vec3(.20,.21,.075),b.g);
    float gm=smoothstep(.40,.66,a.r*.72+b.g*.28);vec3 grass=mix(gold,green,gm)*(.72+.5*e.r);
    vec3 rock=mix(vec3(.25,.15,.095),vec3(.47,.31,.20),st)*(.55+.75*st2);rock=mix(rock,vec3(.115,.085,.075),smoothstep(.55,.8,b.r)*.5);
    vec3 sand=mix(vec3(.60,.44,.29),vec3(.72,.55,.37),e.g);
    float rk=smoothstep(.20,.42,slope+(b.r-.5)*.16);vec3 col=mix(grass,rock,rk);
    float sd=smoothstep(3.6,1.8,wp.y+(a.g-.5)*2.);col=mix(col,mix(sand,rock*.7,smoothstep(.25,.5,slope)),sd);
    gWet=smoothstep(1.15,.25,wp.y+(b.g-.5)*.5);col*=mix(1.,.42,gWet);
    float sh=smoothstep(11.5,8.2,abs(vU)+(b.r-.5)*3.)*step(-.0,wp.y-3.);col=mix(col,vec3(.33,.25,.18)*(.6+.7*e.r),sh*.85);
    gWet=max(gWet,uNight*.45);diffuseColor.rgb=col*mix(1.,.62,uNight);}`,
  rough: 'roughnessFactor=mix(.96,.34,gWet);',
  normal: `{float K=1./1920.;vec2 g=texture2D(tNoise,vWP.xz*(210.*K)).rg-.5+texture2D(tNoise,vWP.zx*(77.*K)).rg-.5;normal=normalize(normal+(viewMatrix*vec4(g.x*.42,0.,g.y*.42,0.)).xyz);}` });

const roadMat = () => std({ color: '#fff', roughness: .85, metalness: 0, envMapIntensity: .7 }, { key: 'road', lamp: .55, uniforms: {},
  vPars: 'attribute float aU;varying float vU;', vBegin: 'vU=aU;',
  pars: `varying float vU;uniform sampler2D tMirror,tWaterN;uniform mat4 uMirM;float gLine,gPud;vec2 gGr;
    vec2 ripple(vec2 p,float t){vec2 r=vec2(0.);for(int k=0;k<2;k++){vec2 q=p*(1.6+float(k)*.9)+float(k)*7.3;vec2 id=floor(q);vec2 f=fract(q)-.5;float h=hash21(id+float(k)*31.);float tt=fract(t*(1.1+h*.6)+h*9.);
      vec2 o=vec2(hash21(id+3.),hash21(id+9.))*.4-.2;vec2 d=f-o;float l=length(d);float w=sin((l-tt*.42)*46.)*smoothstep(.07,.0,abs(l-tt*.42))*(1.-tt);r+=d/max(l,.01)*w;}return r;}`,
  color: `{float K=1./1920.;vec2 p=vec2(vU,-vWP.z);vec4 a=texture2D(tNoise,vWP.xz*(22.*K)),b=texture2D(tNoise,vWP.zx*(117.*K)),e=texture2D(tNoise,vWP.xz*(1130.*K)),e2=texture2D(tNoise,vWP.zx*(830.*K)+.37);
    float au=abs(vU);vec3 c=mix(vec3(.040,.043,.050),vec3(.092,.094,.102),e.b*.42+e2.b*.42+b.r*.16);c*=.80+.4*a.r;gGr=vec2(e.b,e2.b)-.5;
    c*=1.-.20*(smoothstep(.75,.1,abs(au-2.25))+smoothstep(.75,.1,abs(au-4.1)));                       // 轮迹
    c=mix(c,vec3(.028),smoothstep(.80,.96,texture2D(tNoise,vWP.xz*(75.*K)+.3).a)*.75);                    // 沥青补缝
    float wear=.62+.38*smoothstep(.25,.6,b.g);
    float yl=smoothstep(.02,.0,abs(au-.17)-.055);float wl=smoothstep(.02,.0,abs(au-5.85)-.06);
    float arrow=0.;{float s=mod(p.y,120.)-60.;float lu=vU-3.2;float ch=abs(s*.35-abs(lu)*1.1+1.);if(vU>0.&&abs(lu)<1.1&&abs(s)<8.){float z=mod(s+8.,4.)-2.;arrow=smoothstep(.16,.1,abs(z+abs(lu)*1.2-.6));}}
    c=mix(c,vec3(.78,.42,.03),yl*wear);c=mix(c,vec3(.72,.70,.66),max(wl,arrow*.55)*wear);gLine=max(yl,max(wl,arrow*.55));
    float gr=smoothstep(6.1,6.7,au+(b.r-.5)*.7);c=mix(c,vec3(.30,.225,.155)*(.55+.7*e.r),gr);
    gPud=smoothstep(.40,.62,a.g*.7+b.r*.3)*(1.-gr*.6);
    diffuseColor.rgb=c*mix(1.,.5,uNight);}`,
  rough: 'roughnessFactor=mix(mix(.78,.5,gLine),mix(.42,.10,gPud),uNight);',
  normal: `{vec2 g=gGr;float m=mix(.34,mix(.16,.02,gPud),uNight)*smoothstep(60.,8.,length(cameraPosition-vWP));normal=normalize(normal+(viewMatrix*vec4(g.x*m,0.,g.y*m,0.)).xyz);}`,
  emis: `if(uNight>.01){vec3 V=cameraPosition-vWP;float L=length(V);V/=L;vec4 mp=uMirM*vec4(vWP,1.);vec2 mu=mp.xy/mp.w;
      vec2 rp=ripple(vWP.xz,uTime)*smoothstep(45.,6.,L);vec2 g=texture2D(tNoise,vWP.xz*(260./1920.)).rg-.5;
      float dp=length(vWP.xz-uPlayer.xz);float dw=sin(dp*5.-uTime*26.)*smoothstep(7.,1.5,dp);rp+=normalize(vWP.xz-uPlayer.xz+1e-3)*dw*.5; // 桨流吹出的水纹
      mu+=(rp*.030+g*mix(.05,.010,gPud))*vec2(1.,1.6);
      float spread=mix(.020,.0045,gPud);vec3 r=vec3(0.);float wt=0.;for(int i=-3;i<=4;i++){float fi=float(i);float w=exp(-fi*fi*.12);r+=min(texture2D(tMirror,mu+vec2(0.,fi*spread)).rgb,vec3(9.))*w;wt+=w;}r/=wt;
      float F=mix(.24,.98,pow(1.-max(dot(wn,V),0.),3.2));totalEmissiveRadiance+=r*F*mix(.42,1.,gPud)*uNight;
      totalEmissiveRadiance+=vec3(.10,.12,.18)*length(rp)*gPud*uNight*.35;}
    totalEmissiveRadiance+=vec3(1.,.55,.08)*gLine*step(abs(vU),1.)*uNight*.05;` });

// 拍岸浪：沿海岸线的条带，aD = 离岸距离
const surfMat = () => SM({ transparent: true, depthWrite: false, side: 2, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2,
  vertexShader: `attribute float aD;varying float vD;varying vec3 vWP;${G.glsl}${WAVE}
    void main(){vD=aD;vec4 w=modelMatrix*vec4(position,1.);float L=length(w.xz-cameraPosition.xz);float u=w.x-roadX(-w.z);float f=smoothstep(520.,40.,L)*(.35+.65*smoothstep(-55.,-140.,u));
    if(aD>0.){vec3 o=wave(w.xz,f);w.y=o.y+.16+.5*smoothstep(26.,8.,aD)*max(0.,sin(aD*.30+uTime*1.25+sin(w.z*.031)*1.7));}vWP=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
  fragmentShader: `varying float vD;varying vec3 vWP;${G.glsl}
    void main(){float K=1./1920.;vec2 p=vWP.xz;float wob=(texture2D(tNoise,p*(28.*K)).r-.5)*9.;float D=vD+wob*.6;
      float t1=texture2D(tNoise,p*(150.*K)+vec2(uTime*.02,0.)).a,t2=texture2D(tNoise,p*(310.*K)-vec2(uTime*.03,.01*uTime)).g;float web=clamp(t1*.75+t2*.55,0.,1.);
      float ph=D*.30+uTime*1.25+sin(p.y*.031)*1.7;float cr=fract(ph/6.2832);           // 浪峰向岸推进
      float line=smoothstep(.0,.10,cr)*smoothstep(.62,.12,cr);float env=smoothstep(44.,24.,vD)*smoothstep(-6.5,-1.,vD+2.4*sin(uTime*.62+p.y*.02));
      float near=smoothstep(12.,0.,vD);float a=line*smoothstep(.25,.75,web+line*.45)*env;a=max(a,near*env*smoothstep(.38,.8,web)*.85);
      a+=env*web*.16*smoothstep(34.,6.,vD);a=clamp(a,0.,1.);
      vec3 c=mix(vec3(1.25,.86,.66),vec3(.17,.21,.34),uNight)*(.72+.4*t2);c+=uNight*lampLight(vWP,vec3(0.,1.,0.))*.4+vec3(.5,.6,.9)*uFlash*.5;
      vec3 tq=mix(vec3(.10,.34,.32),vec3(.01,.04,.06),uNight);float ba=env*.32*smoothstep(-1.,8.,vD);
      float A=max(a,ba);c=mix(tq,c,a/max(A,.001));gl_FragColor=vec4(applyFog(c,vWP),A*smoothstep(48.,40.,vD));}` });

// ───────── 共享道具几何/材质 ─────────
const P = {};
const SWAY = (amp, h) => `{vec3 ip=vec3(0.);
#ifdef USE_INSTANCING
ip=instanceMatrix[3].xyz;
#endif
vec3 wip=(modelMatrix*vec4(ip,1.)).xyz;float hh=max(position.y,0.)/${h.toFixed(1)};float ph=wip.x*.13+wip.z*.09;
float pl=exp(-length(wip.xz-uPlayer.xz)*.16)*uPlayerV;
transformed.x+=${amp.toFixed(2)}*hh*hh*(sin(uTime*1.7+ph)+.5*sin(uTime*4.1+ph*3.)+pl*2.5*sin(uTime*19.+ph));
transformed.z+=${amp.toFixed(2)}*.7*hh*hh*(cos(uTime*1.3+ph)+pl*2.5*cos(uTime*17.+ph));}`;
const jitter = (g, k, seed) => { const p = g.attributes.position, v = new V3(); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const q = [Math.round(v.x * 50), Math.round(v.y * 50), Math.round(v.z * 50)]; const n = G.fbm(q[0] * .031 + seed, q[1] * .031 + q[2] * .043 + 90, 3) - .5; v.multiplyScalar(1 + n * k); p.setXYZ(i, v.x, v.y, v.z); } g.computeVertexNormals(); return g; };
const initProps = () => {
  // 棕榈：弯曲树干 + 羽状叶
  const trunk = [], H = 10.5; for (let i = 0; i < 7; i++) { const t = i / 7, t2 = (i + 1) / 7, x = v => 1.1 * v * v; trunk.push(Geo.tube([x(t), t * H, 0], [x(t2), t2 * H, 0], .2 - t * .09, 7, .2 - t2 * .09)); }
  P.palmTrunk = Geo.tint(Geo.merge(trunk), '#6b5138');
  const fr = []; for (let k = 0; k < 18; k++) { const a = k * 2.4, up = 1.05 - (k / 18) * 1.5, L = 3.6 + (k % 3) * .3, secs = []; for (let i = 0; i <= 6; i++) { const t = i / 6, r = L * t * Math.cos(up * .7), y = L * (Math.sin(up) * t - .95 * t * t * (1 - up * .25)), w = .8 * Math.sin(Math.min(1, t * 1.6 + .12) * 1.57) * (1 - t * t * .5); const ca = Math.cos(a), sa = Math.sin(a); secs.push([[r * ca - w * sa, y - .32 * w, r * sa + w * ca], [r * ca, y, r * sa], [r * ca + w * sa, y - .32 * w, r * sa - w * ca]].map(q => [q[0] + 1.1, q[1] + H, q[2]])); }
    const g = Geo.loft(secs, { deg: 80 }); const n = g.attributes.position.count, u = g.attributes.uv.array; for (let i = 0; i < n; i++) { const seg = Math.floor(i / 12), q = i % 12, j = q < 6 ? 0 : 1, m = [[0, 0], [1, 0], [0, 1], [0, 1], [1, 0], [1, 1]][q % 6]; u[i * 2] = (j + m[1]) / 2; u[i * 2 + 1] = (seg + m[0]) / 6; } fr.push(g); }
  P.palmFrond = Geo.merge(fr);
  P.frondTex = G.canvasTex(128, 256, (c, w, h) => { c.clearRect(0, 0, w, h); c.lineCap = 'round'; for (let y = -10; y < h + 20; y += 9) for (const s of [-1, 1]) { const g = c.createLinearGradient(64, 0, 64 + s * 62, 0); g.addColorStop(0, '#8f9c4c'); g.addColorStop(1, '#5d7033'); c.strokeStyle = g; c.lineWidth = 3.3; c.beginPath(); c.moveTo(64, h - y); c.lineTo(64 + s * 60, h - y - 26); c.stroke(); } c.strokeStyle = '#a5a55e'; c.lineWidth = 6; c.beginPath(); c.moveTo(64, 0); c.lineTo(64, h); c.stroke(); });
  P.mTrunk = std({ vertexColors: true, roughness: .95 }, { key: 'trunk', vBegin: SWAY(.35, 10) });
  P.mFrond = std({ map: P.frondTex, alphaTest: .35, side: 2, roughness: .7 }, { key: 'frond', vBegin: SWAY(.35, 10), emis: 'totalEmissiveRadiance+=diffuseColor.rgb*vec3(1.3,.75,.25)*pow(max(dot(normalize(vWP-cameraPosition),uSun),0.),3.)*(1.-uNight)*.9;' });
  // 蒙特雷柏树 / 橡树
  P.leafTex = G.canvasTex(256, 256, (c, w, h) => { const r = G.rng(77); c.clearRect(0, 0, w, h); for (let i = 0; i < 420; i++) { const a = r() * 6.283, R = Math.pow(r(), .6) * 108, x = 128 + Math.cos(a) * R, y = 128 + Math.sin(a) * R, l = 9 + r() * 12, k = .55 + r() * .6; c.fillStyle = `rgb(${222 * k | 0},${228 * k | 0},${178 * k | 0})`; c.save(); c.translate(x, y); c.rotate(r() * 6.283); c.beginPath(); c.ellipse(0, 0, l, l * .36, 0, 0, 7); c.fill(); c.restore(); } });
  const crown = (L, r, cx, cy, cz, rx, ry, n, sz, cols) => { for (let i = 0; i < n; i++) { // 叶簇卡片，法线统一朝外，受光像体积
    const y = 1 - (i + .5) / n * 1.75, a = i * 2.39996, q = Math.sqrt(Math.max(0, 1 - y * y)), N = new V3(Math.cos(a) * q, y, Math.sin(a) * q), k = .62 + r() * .42, s = sz * (.75 + r() * .6);
    const g = new THREE.PlaneGeometry(s, s); g.rotateZ(r() * 6.3); g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new V3(0, 0, 1), new V3(N.x + (r() - .5) * 1.3, N.y * .7 + (r() - .5) * .9, N.z + (r() - .5) * 1.3).normalize())); g.translate(cx + N.x * rx * k, cy + N.y * ry * k, cz + N.z * rx * k);
    const n2 = new V3(N.x, N.y * 1.2 + .25, N.z).normalize(), na = g.attributes.normal; for (let j = 0; j < 4; j++) na.setXYZ(j, n2.x, n2.y, n2.z); const c = new C(cols[i % cols.length]).multiplyScalar(.7 + 1.0 * G.clamp(N.y * .5 + .5) * k); L.push(Geo.tint(g, c)); } };
  const wood = (pts, r0, col = '#4a3828') => { const g = Geo.tint(Geo.path(pts, r0, 6), col), u = g.attributes.uv.array; u.fill(.5); return g; };
  P.tree1 = (() => { const L = [wood([[0, -.8, 0], [.25, 1.5, .1], [.9, 3.3, 0]], .17), wood([[.25, 1.5, .1], [-1.1, 3.6, .5]], .11)], r = G.rng(3); for (const [x, y, z, rx, ry, n] of [[.9, 4.3, 0, 2.3, .8, 34], [-1.2, 4.0, .5, 1.7, .65, 22], [.3, 5.1, -.4, 1.5, .6, 18]]) crown(L, r, x, y, z, rx, ry, n, 1.35, ['#5f7440', '#4d6236', '#6f7d42']); return Geo.merge(L); })();
  P.tree2 = (() => { const L = [wood([[0, -.8, 0], [.1, 1.4, 0], [.4, 3.0, .2]], .2), wood([[.1, 1.4, 0], [-.8, 3.1, -.4]], .12)], r = G.rng(8); for (const [x, y, z, rx, ry, n] of [[.3, 4.0, 0, 1.9, 1.5, 40], [-.9, 3.5, -.5, 1.3, 1.1, 20], [1.0, 3.4, .7, 1.2, .95, 18]]) crown(L, r, x, y, z, rx, ry, n, 1.35, ['#76803f', '#8a8a48', '#5d6b38']); return Geo.merge(L); })();
  P.mTree = std({ vertexColors: true, map: P.leafTex, alphaTest: .42, side: 2, roughness: .9 }, { key: 'tree', vBegin: SWAY(.18, 6), normal: 'normal=normalize(vNormal);', emis: 'totalEmissiveRadiance+=diffuseColor.rgb*vec3(1.1,.55,.18)*pow(max(dot(normalize(vWP-cameraPosition),uSun),0.),4.)*(1.-uNight)*.8;' });
  P.shrub = (() => { const L = [], r = G.rng(21); crown(L, r, 0, .35, 0, .8, .62, 20, .85, ['#7d8446', '#8f8748', '#646f3c']); return Geo.merge(L); })();
  // 草簇
  const blades = [], gr = G.rng(5); for (let i = 0; i < 16; i++) { const a = gr() * 6.28, R = gr() * .4, h = .5 + gr() * .6, w = .035, lx = (gr() - .5) * .5, lz = (gr() - .5) * .5, x = Math.cos(a) * R, z = Math.sin(a) * R, g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([x - w, -.1, z, x + w, -.1, z, x + lx, h, z + lz]), 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array([0, 1, 0, 0, 1, 0, 0, 1, 0]), 3)); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(6), 2)); g.setAttribute('color', new THREE.BufferAttribute(new Float32Array([.26, .17, .05, .26, .17, .05, .85, .62, .26]), 3)); blades.push(g); }
  P.grass = Geo.merge(blades); P.mGrass = std({ vertexColors: true, side: 2, roughness: 1 }, { key: 'grass', vBegin: SWAY(.22, 1), emis: 'totalEmissiveRadiance+=diffuseColor.rgb*vec3(1.5,.85,.3)*pow(max(dot(normalize(vWP-cameraPosition),uSun),0.),2.)*(1.-uNight)*.8;' });
  // 礁石
  P.rock = Geo.crease(jitter(new THREE.IcosahedronGeometry(1, 2), 1.25, 4).scale(1, 1.05, 1), 40);
  P.mRock = std({ color: '#5a463a', roughness: .85 }, { key: 'rock', color: 'float rn=texture2D(tNoise,vec2(vWP.x+vWP.z,vWP.y*2.)*.05).r;diffuseColor.rgb*=.45+1.1*rn;diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.03,.028,.028),smoothstep(2.4,.3,vWP.y));', rough: 'roughnessFactor=mix(.3,.9,smoothstep(.5,3.,vWP.y))*mix(1.,.55,uNight);' });
  // 路灯：细柱 + 弧臂 + 霓虹灯带
  P.lamp = Geo.path([[0, -1, 0], [0, 6.4, 0], [-.35, 7.7, 0], [-1.4, 8.5, 0], [-4.2, 8.75, 0]], .085, 7);
  P.lampLed = Geo.merge([Geo.box(2.9, .05, .2, -2.9, 8.56, 0).rotateZ(-.03), Geo.tube([-.11, .4, 0], [-.11, 6.3, 0], .028, 6)]);
  P.mMetal = std({ color: '#3c4048', metalness: .7, roughness: .4 }, { key: 'metal' });
  P.mLed = new THREE.ShaderMaterial({ uniforms: U, vertexShader: `varying float vI;varying vec3 vWP;void main(){vec4 w=modelMatrix*instanceMatrix*vec4(position,1.);vI=floor(-(modelMatrix*instanceMatrix[3]).z/60.+.5);vWP=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`, fragmentShader: `varying float vI;varying vec3 vWP;${G.glsl}void main(){vec3 c=mix(vec3(1.5,1.05,.7),lampCol(vI)*7.5+.35,uNight);gl_FragColor=vec4(applyFog(c,vWP),1.);}` });
  // 海岸小屋
  P.house = Geo.merge([Geo.tint(Geo.box(11, 3.2, 7, 0, 1.3, 0), '#d9cbb7'), Geo.tint(Geo.box(6.5, 3, 6, 2.4, 4.4, .3), '#6c4a33'), Geo.tint(Geo.box(12.4, .3, 8.4, 0, 3.05, 0), '#e9e2d6'), Geo.tint(Geo.box(7.6, .28, 7.2, 2.4, 6, .3), '#e9e2d6'), Geo.tint(Geo.box(13, 3.4, 9, 0, -1.9, 0), '#7a6a58')]);
  P.houseWin = Geo.merge([Geo.box(8, 2, .1, -.4, 1.5, -3.53), Geo.box(.1, 2, 5, -5.53, 1.5, 0), Geo.box(5, 1.9, .1, 2.4, 4.5, -2.75), Geo.box(.1, 1.9, 4.4, -.88, 4.5, .3)]);
  P.mHouse = std({ vertexColors: true, roughness: .8 }, { key: 'vc' });
  P.mWin = new THREE.ShaderMaterial({ uniforms: U, vertexShader: `varying vec3 vWP;varying float vR;void main(){vec4 w=modelMatrix*instanceMatrix*vec4(position,1.);vR=fract(instanceMatrix[3].z*.137);vWP=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`, fragmentShader: `varying vec3 vWP;varying float vR;${G.glsl}void main(){vec3 V=normalize(vWP-cameraPosition);vec3 r=skyBase(reflect(V,vec3(-.95,0.,.3)))*.8;float f=step(.08,fract(vWP.x*.5+vWP.z*.5));vec3 n=mix(vec3(1.8,.95,.42),vec3(.5,.9,1.6),step(.72,vR))*f;gl_FragColor=vec4(applyFog(mix(min(r,vec3(2.))+vec3(.25,.14,.05),n,uNight),vWP),1.);}` });
  // 救生塔
  P.tower = Geo.merge([Geo.tint(Geo.box(3, 2, 2.6, 0, 3.4, 0), '#bfe0ea'), Geo.tint(Geo.box(3.9, .18, 3.6, 0, 4.55, 0), '#e8efe9'), Geo.tint(Geo.box(4.4, .16, 4, 0, 2.35, 0), '#dfe7e4'), ...[[-1.5, -1.3], [1.5, -1.3], [-1.5, 1.3], [1.5, 1.3]].map(([x, z]) => Geo.tint(Geo.tube([x * 1.15, -1, z * 1.15], [x, 2.4, z], .09, 6), '#cfd8d5')), Geo.tint(Geo.box(1.1, .12, 4.2).rotateX(.6).translate(0, 1.1, 3.4), '#dfe7e4'), Geo.tint(Geo.box(1.6, .8, .06, 0, 3.5, -1.33), '#e0533a')]);
  P.mStd = std({ vertexColors: true, roughness: .75 }, { key: 'vc' });
  // 弯道箭头牌
  P.arrow = Geo.merge([Geo.box(.09, 2.2, .09, 0, .6, 0)]);
  P.concrete = std({ color: '#b8a999', roughness: .85 }, { key: 'conc', color: 'diffuseColor.rgb*=.6+.6*texture2D(tNoise,vec2(vWP.x+vWP.z,vWP.y)*.04).r;diffuseColor.rgb*=.75+.25*texture2D(tNoise,vec2((vWP.x+vWP.z)*.2,vWP.y*.013)).g;' });
};

// 霓虹招牌
const SIGNS = [];
const initSigns = () => {
  const neon = (c, txt, x, y, font, col, w = 5) => { c.font = font; c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineJoin = 'round'; c.shadowColor = col; c.shadowBlur = 34; c.strokeStyle = col; c.lineWidth = w; c.strokeText(txt, x, y); c.strokeText(txt, x, y); c.shadowBlur = 0; c.lineWidth = w * .35; c.strokeStyle = '#fff'; c.strokeText(txt, x, y); };
  const bg = (c, w, h, a = '#0d0f16', b = '#191320') => { const g = c.createLinearGradient(0, 0, w, h); g.addColorStop(0, a); g.addColorStop(1, b); c.fillStyle = g; c.fillRect(0, 0, w, h); };
  const F = 'Michroma, "Arial Black", sans-serif';
  const L = [
    (c, w, h) => { bg(c, w, h, '#ff6a14', '#ff5a00'); G.logo(c, 90, 150, 844, { ink: '#fff', accent: '#1d1d1f' }); c.fillStyle = '#1d1d1f'; c.font = `40px ${F}`; c.textAlign = 'center'; c.fillText('PERSONAL AIRCRAFT', w / 2, 408); },
    (c, w, h) => { bg(c, w, h); neon(c, 'DREAM ST', w / 2, 210, `118px ${F}`, '#ff5a00', 7); neon(c, 'FLY YOUR COAST', w / 2, 375, `48px ${F}`, '#19d8ff', 4); },
    (c, w, h) => { bg(c, w, h, '#071526', '#1b0b2a'); const g = c.createLinearGradient(0, 80, 0, 360); g.addColorStop(0, '#ffd04a'); g.addColorStop(1, '#ff2f86'); c.fillStyle = g; c.beginPath(); c.arc(w / 2, 250, 170, 0, 7); c.fill(); c.fillStyle = '#0c1020'; for (let i = 0; i < 6; i++) c.fillRect(0, 262 + i * 26, w, 4 + i * 2.6); neon(c, 'CALIFORNIA', w / 2, 330, `96px ${F}`, '#ff3fae', 7); },
    (c, w, h) => { bg(c, w, h); neon(c, 'MOTEL', w / 2, 190, `150px ${F}`, '#ff2f86', 9); neon(c, 'OCEAN VIEW', w / 2, 370, `58px ${F}`, '#28e6ff', 5); },
    (c, w, h) => { bg(c, w, h); neon(c, 'DINER', w / 2, 200, `150px ${F}`, '#28e6ff', 9); neon(c, 'OPEN 24H', w / 2, 375, `62px ${F}`, '#ffb13b', 5); },
    (c, w, h) => { bg(c, w, h, '#1c4d34', '#1c4d34'); c.strokeStyle = '#eef3ee'; c.lineWidth = 9; c.strokeRect(20, 20, w - 40, h - 40); c.fillStyle = '#f2f6f1'; c.textAlign = 'left'; c.font = '700 92px Arial'; c.fillText('Big Sur', 80, 170); c.fillText('Monterey', 80, 290); c.fillText('San Francisco', 80, 410); c.textAlign = 'right'; c.fillText('24', w - 80, 170); c.fillText('56', w - 80, 290); c.fillText('174', w - 80, 410); }];
  for (const d of L) { const t = G.canvasTex(1024, 512, d); SIGNS.push(G.patch(new THREE.MeshStandardMaterial({ map: t, emissiveMap: t, emissive: '#fff', roughness: .5 }), { key: 'sign', emis: 'totalEmissiveRadiance*=mix(.12,2.4,uNight);' })); }
};

// ───────── 区块 ─────────
const US = [-300, -240, -195, -160, -132, -110, -94, -80, -69, -60, -52, -45, -39, -34, -29.5, -25.5, -22, -19, -16.5, -14.2, -12.2, -10.6, -9.2, -7.6, -3, 3, 7.6, 9.5, 11, 13, 15.5, 18.5, 22, 26, 31, 37, 44, 52, 62, 74, 88, 105, 126, 150, 180, 215, 260, 315, 390, 480];
const NC = US.length, NR = 33, DS = CHUNK / (NR - 1), RU = [-7.5, -6.6, -5.9, -4.2, -2.2, 0, 2.2, 4.2, 5.9, 6.6, 7.5], RR = 65, SC = [-10, -6, -3, 0, 4, 9, 15, 22, 31, 48];
const gridIndex = (r, c) => { const I = []; for (let i = 0; i < r - 1; i++) for (let j = 0; j < c - 1; j++) { const a = i * c + j, b = a + 1, d = a + c, e = d + 1; I.push(a, b, d, b, e, d); } return I; };
const mkGrid = (r, c, idx, extra) => { const g = new THREE.BufferGeometry(); g.setIndex(idx); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(r * c * 3), 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(r * c * 3), 3)); g.setAttribute(extra, new THREE.BufferAttribute(new Float32Array(r * c), 1)); return g; };
const TI = gridIndex(NR, NC), RI = gridIndex(RR, RU.length), SI = gridIndex(NR, SC.length);
const M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), Pv = new V3(), Sv = new V3();

class Chunk {
  constructor(scene) {
    this.g = new THREE.Group(); scene.add(this.g); this.ci = null;
    const mesh = (geo, mat, rs = true) => { const m = new THREE.Mesh(geo, mat); m.receiveShadow = rs; m.frustumCulled = false; this.g.add(m); return m; };
    this.ter = mkGrid(NR, NC, TI, 'aU'); this.road = mkGrid(RR, RU.length, RI, 'aU'); this.surf = mkGrid(NR, SC.length, SI, 'aD');
    this.terM = mesh(this.ter, W.mTer); this.terM.castShadow = true; mesh(this.road, W.mRoad); this.surfM = mesh(this.surf, W.mSurf, false); this.surfM.renderOrder = 2;
    this.rail = mkGrid(RR, 5, gridIndex(RR, 5), 'aU'); this.railM = mesh(this.rail, W.mRail);
    this.inst = {}; const I = (k, geo, mat, n, sh = true, l1 = false) => { const m = new THREE.InstancedMesh(geo, mat, n); m.castShadow = sh; m.receiveShadow = sh; m.frustumCulled = false; if (l1) m.layers.enable(1); m.userData.max = n; this.inst[k] = m; this.g.add(m); };
    I('palmT', P.palmTrunk, P.mTrunk, 26, true, false); I('palmF', P.palmFrond, P.mFrond, 26, true, false); I('tree1', P.tree1, P.mTree, 26); I('tree2', P.tree2, P.mTree, 26); I('shrub', P.shrub, P.mTree, 90, false); I('grass', P.grass, P.mGrass, 900, false);
    I('rock', P.rock, P.mRock, 34); I('lamp', P.lamp, P.mMetal, 4); I('led', P.lampLed, P.mLed, 4, false, true); I('post', P.post, W.mRail, 44, false); I('house', P.house, P.mHouse, 4); I('win', P.houseWin, P.mWin, 4, false, false); I('tower', P.tower, P.mStd, 2);
    this.sign = new THREE.Mesh(P.signG, SIGNS[0]); this.sign.layers.enable(1); this.signP = new THREE.Mesh(P.signPost, P.mMetal); this.g.add(this.sign, this.signP); this.sign.frustumCulled = this.signP.frustumCulled = true;
  }
  put(k, x, y, z, ry = 0, s = 1, rx = 0, rz = 0, sy = s) { const m = this.inst[k]; if (m.count >= m.userData.max) return; E.set(rx, ry, rz); Q.setFromEuler(E); M4.compose(Pv.set(x, y, z), Q, Sv.set(s, sy, s)); m.setMatrixAt(m.count++, M4); }
  build(ci) {
    this.ci = ci; const s0 = ci * CHUNK, R = G.rng(ci + 9001), s0z = s => -(s - s0);
    // 地形（多算两行求法线）
    const H = new Float32Array((NR + 2) * NC), X = new Float32Array((NR + 2) * NC);
    for (let r = -1; r <= NR; r++) { const s = s0 + r * DS, rx = Road.x(s), sec = Road.sec(s), o = (r + 1) * NC; for (let c = 0; c < NC; c++) { X[o + c] = rx + US[c] * sec; H[o + c] = G.ground(s, US[c]) - (Math.abs(US[c]) < 8 ? .15 : 0); } }
    const p = this.ter.attributes.position.array, n = this.ter.attributes.normal.array, au = this.ter.attributes.aU.array;
    for (let r = 0; r < NR; r++) for (let c = 0; c < NC; c++) {
      const i = r * NC + c, o = (r + 1) * NC + c, cl = Math.max(c - 1, 0), cr = Math.min(c + 1, NC - 1), b = (r + 1) * NC;
      p[i * 3] = X[o]; p[i * 3 + 1] = H[o]; p[i * 3 + 2] = -r * DS; au[i] = US[c];
      const ax = X[b + cr] - X[b + cl], ay = H[b + cr] - H[b + cl], bx = X[o + NC] - X[o - NC], by = H[o + NC] - H[o - NC], bz = -2 * DS;
      let nx = ay * bz, ny = -ax * bz, nz = ax * by - ay * bx; const l = Math.hypot(nx, ny, nz); n[i * 3] = nx / l; n[i * 3 + 1] = ny / l; n[i * 3 + 2] = nz / l; // cross(col,row)
    }
    // 路面
    const rp = this.road.attributes.position.array, rn = this.road.attributes.normal.array, ra = this.road.attributes.aU.array, lp = this.rail.attributes.position.array, ln = this.rail.attributes.normal.array;
    for (let r = 0; r < RR; r++) {
      const s = s0 + r * CHUNK / (RR - 1), rx = Road.x(s), sec = Road.sec(s), y = Road.y(s), dy = Road.dy(s), l = Math.hypot(1, dy);
      for (let c = 0; c < RU.length; c++) { const i = r * RU.length + c; rp[i * 3] = rx + RU[c] * sec; rp[i * 3 + 1] = y + .02 - Math.pow(Math.abs(RU[c]) / 7.5, 6) * .16; rp[i * 3 + 2] = s0z(s); rn[i * 3 + 1] = 1 / l; rn[i * 3 + 2] = dy / l; ra[i] = RU[c]; }
      for (let c = 0; c < 5; c++) { const i = r * 5 + c; lp[i * 3] = rx + (-8 + [0, .07, 0, .07, 0][c]) * sec; lp[i * 3 + 1] = y + .42 + c * .1; lp[i * 3 + 2] = s0z(s); ln[i * 3] = .8; ln[i * 3 + 1] = [-.6, .1, .6, -.1, .6][c]; }
    }
    // 海岸线与浪带
    const sp = this.surf.attributes.position.array, sd = this.surf.attributes.aD.array, shore = [];
    for (let r = 0; r < NR; r++) {
      const s = s0 + r * DS, o = (r + 1) * NC; let us = -120; const c0 = Road.bridge(s) > .5 ? US.findIndex(u => u >= 62) : US.findIndex(u => u >= -9);
      for (let c = c0; c > 0; c--) if (H[o + c] >= .2 && H[o + c - 1] < .2) { const t = (H[o + c] - .2) / (H[o + c] - H[o + c - 1]); us = G.lerp(US[c], US[c - 1], t); break; }
      shore.push(us); const rx = Road.x(s), sec = Road.sec(s);
      for (let c = 0; c < SC.length; c++) { const i = r * SC.length + c, u = us - SC[c]; let y = 0; if (SC[c] <= 0) { let k = 1; while (k < NC - 1 && US[k] < u) k++; const t = (u - US[k - 1]) / (US[k] - US[k - 1]); y = Math.max(.16, G.lerp(H[o + k - 1], H[o + k], G.clamp(t)) + .12); } sp[i * 3] = rx + u * sec; sp[i * 3 + 1] = y; sp[i * 3 + 2] = -r * DS; sd[i] = SC[c]; }
    }
    this.shore = shore;
    for (const g of [this.ter, this.road, this.rail, this.surf]) for (const a of Object.values(g.attributes)) a.needsUpdate = true;
    // ── 道具 ──
    for (const k in this.inst) this.inst[k].count = 0;
    const at = (s, u) => [Road.x(s) + u * Road.sec(s), s0z(s)], ok = (s, y) => y > 3.2 && Road.bridge(s) < .02;
    const lined = G.noise(ci * .37, 5.5) > .42;                                              // 棕榈大道路段
    if (lined) for (let s = s0 + 6; s < s0 + CHUNK; s += 22 + R() * 5) for (const side of R() < .75 ? [1, -1] : [1]) { const u = side * (10.6 + R() * 2.4), y = G.ground(s, u); if (!ok(s, y)) continue; const [x, z] = at(s, u), ry = R() * 6.3, k = .78 + R() * .42; this.put('palmT', x, y - .2, z, ry, k); this.put('palmF', x, y - .2, z, ry, k); }
    for (let i = 0; i < 4; i++) { const s = s0 + R() * CHUNK, u = 18 + R() * 40, y = G.ground(s, u); if (!ok(s, y)) continue; const [x, z] = at(s, u), ry = R() * 6.3, k = .7 + R() * .6; this.put('palmT', x, y - .3, z, ry, k); this.put('palmF', x, y - .3, z, ry, k); }
    for (let i = 0; i < 44; i++) { const s = s0 + R() * CHUNK, u = R() < .05 ? -(12 + R() * 6) : 17 + Math.pow(R(), 1.6) * 190; const y = G.ground(s, u); if (!ok(s, y) || G.noise(s / 70, u / 60 + 3) < .42) continue; const [x, z] = at(s, u); this.put(R() < .5 ? 'tree1' : 'tree2', x, y - .3, z, R() * 6.3, .7 + R() * .9 + (u > 80 ? .6 : 0)); }
    for (let i = 0; i < 90; i++) { const s = s0 + R() * CHUNK, u = R() < .3 ? -(9.6 + R() * 12) : 10 + R() * R() * 110; const y = G.ground(s, u); if (!ok(s, y)) continue; const [x, z] = at(s, u); this.put('shrub', x, y - .1, z, R() * 6.3, .6 + R() * 1.5); }
    for (let i = 0; i < 900; i++) { const s = s0 + R() * CHUNK, v = R(), u = R() < .36 ? -(7.9 + v * v * 9) : 7.9 + v * v * 30; if (Road.bridge(s) > .02) continue; const y = G.ground(s, u), [x, z] = at(s, u); if (y < 3) continue; this.put('grass', x, y - .05, z, R() * 6.3, .7 + R() * .9, 0, 0, .6 + R() * .9); }
    for (let i = 0; i < 34; i++) { const s = s0 + R() * CHUNK, us = shore[Math.min(NR - 1, ((s - s0) / DS) | 0)], big = i < 3 && G.noise(ci * .7, 2.2) > .4; const u = big ? us - 22 - R() * 75 : us + 5 - R() * 15; if (Road.bridge(s) > .3) continue; const [x, z] = at(s, u), k = big ? 5 + R() * 8 : .7 + R() * R() * 3.2; this.put('rock', x, big ? k * .15 : .2, z, R() * 6.3, k, R() * .4, R() * .4, big ? k * (1 + R() * .8) : k * .9); }
    for (let i = Math.ceil(s0 / 60); i * 60 < s0 + CHUNK; i++) { const s = i * 60, sd2 = ((i % 2) + 2) % 2 < .5 ? 1 : -1, [x, z] = at(s, sd2 * 8.6), ry = (sd2 > 0 ? 0 : Math.PI) - Math.atan(Road.dx(s)), y = Road.y(s) - .2; this.put('lamp', x, y, z, ry, 1); this.put('led', x, y, z, ry, 1); }
    for (let i = 0; i < 40; i++) { const s = s0 + i * 4, [x, z] = at(s, -8.08); this.put('post', x, Road.y(s) + .1, z, -Math.atan(Road.dx(s))); }
    if (R() < .62) for (let i = 0; i < 1 + R() * 3; i++) { const s = s0 + R() * CHUNK, u = 34 + R() * 85, y = G.ground(s, u); if (!ok(s, y)) continue; const [x, z] = at(s, u), ry = -Math.atan(Road.dx(s)) + (R() - .5) * .5 + Math.PI * .5 * 0; const k = .95 + R() * .4; this.put('house', x, y + .8, z, ry, k); this.put('win', x, y + .8, z, ry, k); }
    { const r = (R() * NR) | 0, s = s0 + r * DS, u = shore[r] + 9; const y = G.ground(s, u); if (y < 2.6 && y > .3 && G.ground(s, u + 7) < 3.4 && Road.bridge(s) < .02 && u < -12) { const [x, z] = at(s, u); this.put('tower', x, y + .3, z, -Math.PI / 2 + Math.atan(Road.dx(s))); } }
    { const has = R() < .4, s = s0 + 40 + R() * 80, u = 14.5 + R() * 3, y = Math.max(G.ground(s, u), Road.y(s) - 1); this.sign.visible = this.signP.visible = has && Road.bridge(s) < .02; if (this.sign.visible) { const [x, z] = at(s, u); this.sign.material = SIGNS[(R() * SIGNS.length) | 0]; for (const o of [this.sign, this.signP]) { o.position.set(x, y, z); o.rotation.y = -Math.atan(Road.dx(s)) - .28; } } }
    for (const k in this.inst) { this.inst[k].instanceMatrix.needsUpdate = true; this.inst[k].visible = this.inst[k].count > 0; }
  }
  place(s) { const d = this.ci * CHUNK - s; this.g.position.z = -(this.ci * CHUNK - G.origin); this.inst.grass.visible = d < 430; this.inst.post.visible = d < 520; const near = d < 130; // 只有主角附近的区块投影
    if (this.near !== near) { this.near = near; this.terM.castShadow = near; for (const k in this.inst) if (this.inst[k].receiveShadow) this.inst[k].castShadow = near; } }
}

// ───────── 桥（毕克斯比式混凝土敞肩拱桥） ─────────
const buildBridge = b => {
  const L = [], x0 = Road.x(b.s), y0 = Road.y(b.s), at = (s, u, y) => [Road.x(s) + u * Road.sec(s) - x0, y - y0, -(s - b.s)], h = b.half + 14, N = 44;
  const extr = (prof, a, z, n, yf) => { const secs = []; for (let i = 0; i <= n; i++) { const s = G.lerp(a, z, i / n), y = yf(s); secs.push(prof.map(([u, v]) => at(s, u, y + v))); } L.push(Geo.loft(secs, { closed: true, caps: true, deg: 20 })); };
  const a = b.s - h, z = b.s + h, ry = s => Road.y(s);
  extr([[-8.6, -.12], [-8.6, -1.1], [-7.4, -1.7], [7.4, -1.7], [8.6, -1.1], [8.6, -.12]], a, z, N, ry);
  for (const u of [-8.35, 8.35]) { extr([[u - .16, .72], [u - .16, .95], [u + .16, .95], [u + .16, .72]], a, z, N, ry); for (let s = a; s <= z; s += 2.4) { const p = at(s, u, ry(s) + .35); L.push(Geo.box(.2, .95, .55, ...p)); } }
  const span = b.half * .78, yB = 4, arch = s => { const t = (s - b.s) / span; return G.lerp(Road.y(b.s) - 3.6, yB, t * t); };
  for (const u of [-4.9, 4.9]) extr([[u - .9, .9], [u - .9, -.9], [u + .9, -.9], [u + .9, .9]], b.s - span, b.s + span, 30, arch);
  for (let k = -5; k <= 5; k++) { const s = b.s + k * (span / 5.4) * 1.0; for (const u of [-4.9, 4.9]) { const yt = ry(s) - 1.6, yb = Math.abs(k) < 5.4 ? arch(s) : -4; if (yt - yb < 1) continue; const p = at(s, u, (yt + yb) / 2); L.push(Geo.box(1.1, yt - yb, .8, ...p)); } }
  for (const e of [-1, 1]) for (const u of [-4.9, 4.9]) { const s = b.s + e * (span + 5), yt = ry(s) - 1.5, p = at(s, u, (yt - 6) / 2); L.push(Geo.box(2.6, yt + 6, 3.4, ...p)); }
  return Geo.merge(L);
};

// ───────── 初始化世界 ─────────
W.init = (scene) => {
  W.scene = scene; initProps(); initSigns();
  W.mTer = terrainMat(); W.mRoad = roadMat(); W.mRoad.userData = {}; W.mSurf = surfMat(); W.mRail = std({ color: '#a7adb4', metalness: .85, roughness: .38, side: 2 }, { key: 'rail' });
  P.post = Geo.box(.12, 1.1, .16, 0, .2, 0); P.signG = new THREE.PlaneGeometry(9, 4.5).translate(0, 6.6, .16);
  P.signPost = Geo.merge([Geo.box(9.4, 4.9, .25, 0, 6.6, 0), Geo.box(.3, 8, .3, -3, 2.2, -.1), Geo.box(.3, 8, .3, 3, 2.2, -.1)]);
  W.skyMat = skyMat(); W.sky = new THREE.Mesh(new THREE.SphereGeometry(100, 48, 32), W.skyMat); W.sky.frustumCulled = false; W.sky.renderOrder = -10; W.sky.layers.enable(1); scene.add(W.sky);
  // 海面网格：近密远疏
  { const nx = 150, nz = 170, pos = [], xs = [], zs = []; for (let i = 0; i < nx; i++) { const t = i / (nx - 1); xs.push(170 - 2700 * Math.pow(t, 2.1) - 300 * t); } for (let j = 0; j < nz; j++) { const t = j / (nz - 1); zs.push(330 - 3000 * Math.pow(t, 2) - 520 * t); } for (const z of zs) for (const x of xs) pos.push(x, 0, z);
    const g = new THREE.BufferGeometry(), I = []; for (let j = 0; j < nz - 1; j++) for (let i = 0; i < nx - 1; i++) { const a = j * nx + i, b = a + 1, d = a + nx, e = d + 1; I.push(a, d, b, b, d, e); } g.setIndex(I); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); W.ocean = new THREE.Mesh(g, oceanMat()); W.ocean.material.side = 2; W.ocean.frustumCulled = false; scene.add(W.ocean); }
  W.chunks = Array.from({ length: NCH }, () => new Chunk(scene));
  // 灯光
  W.hemi = new THREE.HemisphereLight('#fff', '#fff', 1); W.sunL = new THREE.DirectionalLight('#fff', 1); W.sunL.castShadow = true; const sc = W.sunL.shadow; sc.mapSize.set(2048, 2048); Object.assign(sc.camera, { left: -75, right: 75, top: 75, bottom: -75, near: 1, far: 420 }); sc.bias = -.0009; sc.normalBias = .4; for (const l of [W.hemi, W.sunL]) { l.layers.enable(1); } scene.add(W.hemi, W.sunL, W.sunL.target);
  // 桥、航门、地标
  W.bridges = [0, 1].map(() => { const m = new THREE.Mesh(new THREE.BufferGeometry(), P.concrete); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; m.visible = false; m.userData.cell = null; scene.add(m); return m; });
  W.gates = [0, 1, 2, 3].map(() => mkGate(scene)); initLandmarks(scene); initLife(scene); initRain(scene); initFX(scene);
};

// 航路光门：每 480m 一座，穿过可充能
const mkGate = scene => {
  const g = new THREE.Group(), pts = []; for (let i = 0; i <= 28; i++) { const a = Math.PI * i / 28; const c = Math.cos(a), s = Math.sin(a); pts.push([Math.sign(c) * Math.pow(Math.abs(c), .45) * 8.5, Math.pow(s, .55) * 10.4 - .4, 0]); }
  const fr = new THREE.Mesh(Geo.path(pts, .26, 8), P.mMetal); fr.castShadow = true;
  const led = new THREE.Mesh(Geo.path(pts.map(p => [p[0] * .966, p[1] * .968, 0]), .085, 6), SM({ uniforms: { uHit: { value: 0 }, uC: { value: new C(1, .3, .05) } }, vertexShader: `varying vec3 vP,vWP;void main(){vP=position;vWP=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(vWP,1.);}`, fragmentShader: `varying vec3 vP,vWP;uniform float uHit;uniform vec3 uC;${G.glsl}void main(){float w=.6+.4*sin(abs(vP.x)*1.4+vP.y*1.2-uTime*7.);vec3 c=mix(vec3(1.,.42,.1),uC,uNight)*(mix(2.2,6.,uNight)*w+uHit*22.);gl_FragColor=vec4(applyFog(c,vWP),1.);}` }));
  led.layers.enable(1); g.add(fr, led); g.visible = false; scene.add(g); return { g, led, i: null, hit: 0 };
};

// ───────── 地标：码头摩天轮 / 灯塔 / 风电场 / 山坡巨字 ─────────
const LM = []; const LMGAP = 1500;
const initLandmarks = scene => {
  const add = (g, place, upd) => { g.visible = false; scene.add(g); LM.push({ g, place, upd, k: null }); };
  const glow = (o = {}) => SM({ blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, side: 2, ...o });
  { // 圣莫尼卡式码头
    const g = new THREE.Group(), L = [Geo.box(16, .8, 150, 0, 6, 0)]; for (let i = -7; i <= 7; i++) for (const x of [-7, 0, 7]) L.push(Geo.tube([x, -6, i * 10], [x, 6, i * 10], .35, 6)); L.push(Geo.box(10, 5, 16, 1, 9, 34), Geo.box(9, 4, 12, -1, 8.5, 10), Geo.box(11, 1, 18, 1, 12, 34));
    const deck = new THREE.Mesh(Geo.merge(L), std({ color: '#7d6550', roughness: .9 }, { key: 'conc2' })); g.add(deck);
    const wh = new THREE.Group(), wl = [], R = 19; for (const x of [-1.4, 1.4]) { const c = []; for (let i = 0; i <= 40; i++) c.push([x, Math.cos(i / 40 * 6.2832) * R, Math.sin(i / 40 * 6.2832) * R]); wl.push(Geo.path(c, .18, 5)); for (let i = 0; i < 16; i++) { const a = i / 16 * 6.2832; wl.push(Geo.tube([x * .5, 0, 0], [x, Math.cos(a) * R, Math.sin(a) * R], .09, 5)); } }
    const wheel = new THREE.Mesh(Geo.merge(wl), SM({ vertexShader: `varying vec3 vP,vWP;void main(){vP=position;vWP=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(vWP,1.);}`, fragmentShader: `varying vec3 vP,vWP;${G.glsl}void main(){float r=length(vP.yz);float a=atan(vP.y,vP.z);float k=.5+.5*sin(r*1.1-uTime*5.+a*3.);vec3 n=mix(vec3(3.6,.25,1.6),vec3(.2,1.8,3.8),k)*(1.+step(18.,r));vec3 d=vec3(.55,.42,.40)+vec3(.9,.45,.2)*k*.35;gl_FragColor=vec4(applyFog(mix(d,n,uNight),vWP),1.);}` })); wh.add(wheel);
    const cab = []; for (let i = 0; i < 16; i++) { const m = new THREE.Mesh(Geo.box(2.2, 1.8, 1.8, 0, -1.2, 0), new THREE.MeshStandardMaterial({ color: ['#e4572e', '#f3c13a', '#2f9ec4', '#e8e3da'][i % 4], roughness: .6 })); G.patch(m.material, { key: 'cab', emis: 'totalEmissiveRadiance+=diffuseColor.rgb*uNight*.8;' }); wh.add(m); cab.push(m); }
    wh.position.set(0, 28, -30); g.add(wh); g.add(new THREE.Mesh(Geo.merge([-2.6, 2.6].flatMap(x => [Geo.tube([x, 28, -30], [x * 1.4, 6, -41], .4, 6), Geo.tube([x, 28, -30], [x * 1.4, 6, -19], .4, 6)])), P.mMetal));
    add(g, (s) => { const u = -150; g.position.set(Road.x(s) + u * Road.sec(s), 0, G.toZ(s)); g.rotation.y = Math.PI / 2 + .12; }, t => { wh.rotation.x = t * .12; cab.forEach((m, i) => { const a = i / 16 * 6.2832; m.position.set(0, Math.cos(a) * 19, Math.sin(a) * 19); m.rotation.x = -t * .12; }); });
  }
  { // 灯塔
    const g = new THREE.Group(); const pf = [[4.2, 0], [3.6, 3], [2.9, 22], [3.5, 22.6], [3.5, 23.4], [1.9, 23.5], [1.9, 27], [2.2, 27.1], [.2, 29.6]].map(p => new THREE.Vector2(...p));
    g.add(new THREE.Mesh(new THREE.LatheGeometry(pf, 26), std({ color: '#efe8dc', roughness: .7 }, { key: 'lh', color: 'diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.62,.10,.07),step(.5,fract((vWP.y)*.09)));' })));
    const lampM = new THREE.Mesh(new THREE.CylinderGeometry(1.95, 1.95, 2.8, 20, 1, true).translate(0, 25.2, 0), new THREE.MeshBasicMaterial({ color: new C(6, 4.4, 2.2) })); g.add(lampM);
    const beam = new THREE.Mesh(new THREE.CylinderGeometry(11, 1, 210, 24, 1, true).rotateX(Math.PI / 2).translate(0, 0, 105), glow({ vertexShader: `varying float vZ;varying vec3 vN,vV;void main(){vZ=position.z/210.;vec4 mv=modelViewMatrix*vec4(position,1.);vN=normalMatrix*normal;vV=-mv.xyz;gl_Position=projectionMatrix*mv;}`, fragmentShader: `varying float vZ;varying vec3 vN,vV;uniform float uNight;void main(){float e=pow(abs(dot(normalize(vN),normalize(vV))),2.);gl_FragColor=vec4(vec3(1.,.82,.55)*e*pow(1.-vZ,1.6)*mix(.10,.75,uNight),1.);}` })); beam.position.y = 25.2; beam.renderOrder = 8; g.add(beam);
    add(g, s => { let u = -13; const y = G.ground(s, u); g.position.set(Road.x(s) + u * Road.sec(s) - 3, y - 2, G.toZ(s)); }, t => { beam.rotation.y = t * .7; });
  }
  { // 风电场
    const g = new THREE.Group(), rot = [], mat = std({ color: '#e9e6e2', roughness: .5 }, { key: 'wt' });
    const bl = Geo.merge([0, 1, 2].map(i => { const secs = []; for (let k = 0; k <= 8; k++) { const t = k / 8, w = .9 * (1 - t * .8) * (k ? 1 : .5); secs.push([[-w * .4, 1 + t * 21, 0], [0, 1 + t * 21, .16 * (1 - t)], [w, 1 + t * 21, 0], [0, 1 + t * 21, -.1 * (1 - t)]]); } return Geo.loft(secs, { closed: true, deg: 60 }).rotateZ(i * 2.0944); }));
    for (let i = 0; i < 5; i++) { const t = new THREE.Group(); t.add(new THREE.Mesh(new THREE.CylinderGeometry(.7, 1.3, 46, 12).translate(0, 23, 0), mat), new THREE.Mesh(Geo.box(1.8, 1.8, 5, 0, 46.6, .6), mat)); const r = new THREE.Mesh(bl, mat); r.position.set(0, 46.6, 3.6); t.add(r); rot.push(r); const l = new THREE.Mesh(new THREE.SphereGeometry(.5, 8, 6), new THREE.MeshBasicMaterial({ color: new C(9, .3, .2) })); l.position.set(0, 48.4, 0); t.add(l); rot[i].userData.l = l; g.add(t); }
    add(g, s => { g.position.set(0, 0, 0); g.children.forEach((t, i) => { const q = s + (i - 2) * 85, u = 150 + (i % 2) * 70; t.position.set(Road.x(q) + u * Road.sec(q), G.ground(q, u) - 2, G.toZ(q)); t.rotation.y = -.35; }); }, t => rot.forEach((r, i) => { r.rotation.z = t * (.8 + i * .06) + i; r.userData.l.visible = (t * 1.0 + i * .13) % 1.4 < .7; }));
  }
  { // 山坡白色巨字：逐字贴合山势
    const T = 'CALIFORNIA', n = T.length, tex = G.canvasTex(256 * n, 300, (c, w, h) => { c.clearRect(0, 0, w, h); c.fillStyle = '#fff'; c.font = '900 270px "Arial Black", Arial, sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; [...T].forEach((ch, i) => { c.save(); c.translate(i * 256 + 128, h / 2 + 12); c.scale(Math.min(1.25, 236 / c.measureText(ch).width), 1); c.fillText(ch, 0, 0); c.restore(); }); });
    const mat = std({ map: tex, alphaTest: .5, side: 2, roughness: .8 }, { key: 'big', emis: 'totalEmissiveRadiance+=vec3(1.0,.62,.34)*uNight*.8+vec3(.16,.09,.06)*(1.-uNight);' }), g = new THREE.Group();
    for (let i = 0; i < n; i++) { const L = []; for (let k = 0; k < 3; k++) { const p = new THREE.PlaneGeometry(19, 24).translate(0, 12, -k * .6), u = p.attributes.uv.array; for (let j = 0; j < u.length; j += 2) u[j] = (u[j] + i) / n; L.push(p); } const m = new THREE.Mesh(Geo.merge(L), mat); m.castShadow = true; g.add(m); }
    add(g, s => { g.position.set(0, 0, 0); g.children.forEach((m, i) => { const q = s - (i - n / 2) * 9.5, u = 48 + i * 15; m.position.set(Road.x(q) + u * Road.sec(q), G.ground(q, u) - 1.2, G.toZ(q)); m.rotation.y = -.5; }); }, () => {});
  }
};
const updLandmarks = (s, t) => {
  LM.forEach((L, i) => { // 第 i 类地标出现在 cell ≡ i (mod 4)
    let k = Math.floor((s - 200) / LMGAP); while (((k % 4) + 4) % 4 !== i) k++; let c = k * LMGAP + 620; if (i < 2 && Road.bridge(c)) c += 170;
    if (L.k !== k) { L.k = k; L.o = null; } if (L.o !== G.origin) { L.o = G.origin; L.place(c); } L.g.visible = c - s < 2050 && c - s > -260; if (L.g.visible) L.upd(t);
  });
};

// ───────── 生灵与帆船 ─────────
const LIFE = {};
const initLife = scene => {
  const N = 26, g = new THREE.BufferGeometry(), v = [], w = []; const tri = (a, b, c) => { v.push(...a, ...b, ...c); for (const q of [a, b, c]) w.push(Math.abs(q[0])); };
  tri([0, 0, -.55], [.09, 0, .1], [-.09, 0, .1]); tri([.09, 0, .1], [0, 0, .5], [-.09, 0, .1]); for (const s of [1, -1]) { tri([0, .02, -.2], [s * .75, .1, -.12], [s * .05, .02, .16]); tri([s * .75, .1, -.12], [s * 1.35, .02, .22], [s * .7, .06, .1]); }
  g.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); g.setAttribute('aW', new THREE.Float32BufferAttribute(w, 1));
  LIFE.gull = new THREE.InstancedMesh(g, SM({ side: 2, vertexShader: `attribute float aW;varying vec3 vWP;varying float vW;${G.glsl}void main(){vW=aW;float ph=instanceMatrix[3].x*.7+instanceMatrix[3].y;vec3 p=position;float f=sin(uTime*7.+ph)*smoothstep(-.3,.5,sin(uTime*.6+ph));p.y+=aW*aW*.42*f+aW*.1;vec4 w=modelMatrix*instanceMatrix*vec4(p,1.);vWP=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`, fragmentShader: `varying vec3 vWP;varying float vW;${G.glsl}void main(){vec3 c=mix(vec3(.62,.46,.42),vec3(.10,.09,.12),smoothstep(1.,1.2,vW));c=mix(c,c*.16,uNight);gl_FragColor=vec4(applyFog(c,vWP),1.);}` }), N); LIFE.gull.frustumCulled = false; scene.add(LIFE.gull);
  LIFE.gd = Array.from({ length: N }, (_, i) => ({ s: 60 + (i % 3) * 210 + Math.random() * 46, u: -18 - Math.random() * 46, h: 7 + Math.random() * 15, p: Math.random() * 6 }));
  const sail = Geo.merge([Geo.tint(Geo.loft([[[-.05, .9, -4.6], [0, .2, -4.4], [.05, .9, -4.6]], [[-1.1, .9, -1], [0, -.7, -1], [1.1, .9, -1]], [[-1, .85, 3.6], [0, -.3, 3.6], [1, .85, 3.6]]], { closed: true, caps: true }), '#f3efe8'), Geo.tint(Geo.tube([0, .5, -.6], [0, 13, -.6], .08, 6), '#cfc6ba')]);
  const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.Float32BufferAttribute([0, 1.8, -.4, .9, 1.9, 4, 0, 12.6, -.5, 0, 1.2, -4.4, .7, 1.7, -.9, 0, 11.4, -.7], 3)); sg.computeVertexNormals(); sg.setAttribute('uv', new THREE.Float32BufferAttribute(new Array(12).fill(0), 2));
  const cloth = std({ color: '#fff3e2', side: 2, roughness: .8 }, { key: 'sail', emis: 'totalEmissiveRadiance+=vec3(.9,.42,.16)*(1.-uNight)*.5+vec3(.05,.05,.1)*uNight;' }); LIFE.boats = Array.from({ length: 6 }, (_, i) => { const g = new THREE.Group(); g.add(new THREE.Mesh(sail, P.mStd), new THREE.Mesh(sg, cloth)); const l = new THREE.Mesh(new THREE.SphereGeometry(.22, 8, 6).translate(0, 13.2, -.6), new THREE.MeshBasicMaterial({ color: new C(7, 5, 3) })); g.add(l); g.scale.setScalar(1.25); scene.add(g); return { g, s: i * 330 + 150, u: -130 - Math.random() * 260, r: Math.random() * 6 }; });
  // 海豚
  const secs = []; for (let i = 0; i <= 12; i++) { const t = i / 12, r = .34 * Math.pow(Math.sin(Math.min(1, t * 1.25 + .04) * Math.PI * .8), .8) * (1 - t * .55) + .015; secs.push(Array.from({ length: 10 }, (_, k) => [Math.cos(k * .628) * r * .85, Math.sin(k * .628) * r - .25 * t * t, -1.2 + t * 2.6])); }
  const dg = Geo.merge([Geo.loft(secs, { closed: true, deg: 80 }), new THREE.ConeGeometry(.2, .5, 4).scale(.25, 1, 1).rotateX(-.5).translate(0, .42, .05), Geo.box(.95, .04, .32, 0, -.25, 1.4)]); LIFE.dol = Array.from({ length: 5 }, (_, i) => { const m = new THREE.Mesh(dg, std({ color: '#4d5a68', roughness: .25, metalness: .2, side: 2 }, { key: 'dol' })); m.scale.setScalar(1.5); scene.add(m); return { m, i }; }); LIFE.ds = 200;
};
const updLife = (s, t, dt) => {
  LIFE.gd.forEach((b, i) => { b.s += dt * 9; if (b.s < s - 30) b.s = s + 520 + Math.random() * 160; const q = b.s, u = b.u + Math.sin(t * .4 + b.p) * 7, y = Math.max(2, Road.y(q) - 8 + b.h) + Math.sin(t * .7 + b.p) * 1.6; E.set(0, -Math.atan(Road.dx(q)), Math.sin(t * .4 + b.p) * .35); Q.setFromEuler(E); M4.compose(Pv.set(Road.x(q) + u, y, G.toZ(q)), Q, Sv.setScalar(1.05)); LIFE.gull.setMatrixAt(i, M4); }); LIFE.gull.instanceMatrix.needsUpdate = true;
  for (const b of LIFE.boats) { if (b.s < s - 160) { b.s += 1980; b.u = -130 - Math.random() * 280; } b.g.position.set(Road.x(b.s) + b.u, .2 + .4 * Math.sin(t + b.r), G.toZ(b.s)); b.g.rotation.set(.04 * Math.sin(t * .9 + b.r), b.r, .10 + .05 * Math.sin(t * .8 + b.r)); }
  if (LIFE.ds < s - 40) LIFE.ds = s + 260 + Math.random() * 500; for (const d of LIFE.dol) { const c = (t * .42 + d.i * .21) % 1, a = (c - .5) * 5; LIFE.v = 0; const q = LIFE.ds + d.i * 5 + c * 9; d.m.position.set(Road.x(q) - 74 - d.i * 4, 2.3 * Math.cos(a * .62) - 1.1, G.toZ(q)); d.m.rotation.set(-a * .42, 0, 0); d.m.visible = Math.abs(a) < 2.4; }
};

// ───────── 雨 ─────────
const initRain = scene => {
  const N = 5200, p = new Float32Array(N * 6), e = new Float32Array(N * 2); for (let i = 0; i < N; i++) { const x = Math.random(), y = Math.random(), z = Math.random(); p.set([x, y, z, x, y, z], i * 6); e[i * 2 + 1] = 1; }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('aE', new THREE.BufferAttribute(e, 1));
  W.rain = new THREE.LineSegments(g, SM({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uCamS: { value: new V3() }, uVel: { value: new V3() } },
    vertexShader: `attribute float aE;varying float vA;varying vec3 vWP;uniform vec3 uCamS,uVel;uniform float uTime,uNight;void main(){vec3 B=vec3(46.,26.,60.);vec3 q=position*B+vec3(0.,-uTime*27.,0.)+vec3(uTime*2.,0.,0.);
      vec3 r=mod(q-uCamS,B)-B*.5;r.z-=14.;vec3 v=vec3(2.,-27.,0.)-uVel;r-=v*aE*.017;vWP=cameraPosition+r;vA=(1.-aE*.8)*smoothstep(30.,8.,length(r))*smoothstep(.8,3.,length(r));gl_Position=projectionMatrix*viewMatrix*vec4(vWP,1.);}`,
    fragmentShader: `varying float vA;varying vec3 vWP;${G.glsl}void main(){vec3 c=vec3(.20,.25,.36)+lampLight(vWP,normalize(cameraPosition-vWP))*1.1+vec3(.6,.7,1.)*uFlash;gl_FragColor=vec4(c*vA*uNight*.85,1.);}` })); W.rain.frustumCulled = false; W.rain.renderOrder = 9; scene.add(W.rain);
};

// ───────── 速度线（3D）+ 粒子池 ─────────
const FX = G.FX = { n: 700, i: 0 };
const initFX = scene => {
  { const N = 260, p = new Float32Array(N * 6), e = new Float32Array(N * 2); for (let i = 0; i < N; i++) { const a = Math.random() * 6.283, r = 5 + Math.random() * 13, z = Math.random(); p.set([Math.cos(a) * r * 1.3, Math.sin(a) * r, z, Math.cos(a) * r * 1.3, Math.sin(a) * r, z], i * 6); e[i * 2 + 1] = 1; } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('aE', new THREE.BufferAttribute(e, 1));
    W.lines = new THREE.LineSegments(g, SM({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uK: { value: 0 }, uDist: { value: 0 } }, vertexShader: `attribute float aE;varying float vA;uniform float uK,uDist,uTime;void main(){float L=110.;float z=mod(position.z*L+uDist*1.6,L)-L+8.;vec3 p=vec3(position.xy,z-aE*(4.+14.*uK));vA=(1.-aE)*smoothstep(-L,-60.,z)*smoothstep(6.,-12.,z);gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);}`, fragmentShader: `varying float vA;uniform float uK,uNight;void main(){vec3 c=mix(vec3(1.6,.95,.6),vec3(.6,.75,1.8),clamp(uNight+uK*.7,0.,1.));gl_FragColor=vec4(c*vA*uK*.8,1.);}` })); W.lines.frustumCulled = false; W.lines.renderOrder = 9; scene.add(W.lines); }
  const N = FX.n, g = new THREE.BufferGeometry(); FX.p = new Float32Array(N * 3).fill(-999); FX.c = new Float32Array(N * 4); FX.z = new Float32Array(N * 2); FX.d = Array.from({ length: N }, () => ({ l: 0 }));
  g.setAttribute('position', new THREE.BufferAttribute(FX.p, 3)); g.setAttribute('aC', new THREE.BufferAttribute(FX.c, 4)); g.setAttribute('aS', new THREE.BufferAttribute(FX.z, 2)); FX.g = g; FX.h = { value: 720 };
  const pt = new THREE.Points(g, SM({ transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: { uH: FX.h }, vertexShader: `attribute vec4 aC;attribute vec2 aS;varying vec4 vC;varying float vT;uniform float uH;void main(){vC=aC;vT=aS.y;vec4 mv=viewMatrix*vec4(position,1.);gl_PointSize=min(aS.x*uH*projectionMatrix[1][1]*.5/max(-mv.z,.3),260.);gl_Position=projectionMatrix*mv;}`, fragmentShader: `varying vec4 vC;varying float vT;void main(){vec2 p=gl_PointCoord-.5;float r=length(p)*2.;float a=vT>.5?pow(max(1.-r,0.),2.5):smoothstep(1.,.1,r);a*=vC.a;if(a<.003)discard;gl_FragColor=vec4(vC.rgb*a,vT>.5?0.:a);}` })); pt.frustumCulled = false; pt.renderOrder = 8; scene.add(pt);
};
/* o: x,y,z(渲染坐标) vx,vy,vz r,g,b,a size grow life grav add(1=加色) */
FX.emit = o => { const d = FX.d[FX.i]; FX.i = (FX.i + 1) % FX.n; Object.assign(d, { grow: 0, grav: 0, add: 1, drag: 0, a: 1 }, o); d.z -= G.origin; d.t = 0; d.l = o.life; };
FX.update = dt => { for (let i = 0; i < FX.n; i++) { const d = FX.d[i]; if (d.l <= 0) { FX.z[i * 2] = 0; continue; } d.l -= dt; d.t += dt; const k = Math.exp(-d.drag * dt); d.vx *= k; d.vy = d.vy * k - d.grav * dt; d.vz *= k; d.x += d.vx * dt; d.y += d.vy * dt; d.z += d.vz * dt; const f = Math.max(0, d.l / d.life); FX.p[i * 3] = d.x; FX.p[i * 3 + 1] = d.y; FX.p[i * 3 + 2] = d.z + G.origin; FX.c[i * 4] = d.r; FX.c[i * 4 + 1] = d.g; FX.c[i * 4 + 2] = d.b; FX.c[i * 4 + 3] = d.a * f * Math.min(1, d.t * 14); FX.z[i * 2] = d.size + d.grow * d.t; FX.z[i * 2 + 1] = d.add; } for (const a of Object.values(FX.g.attributes)) a.needsUpdate = true; };

// ───────── 每帧更新 ─────────
const SUNSET = { hs: new C('#c9b6dc'), hg: new C('#6b4a3c'), hi: 1.0, s: new C('#ffb273'), si: 5.0 }, NIGHT = { hs: new C('#4a4f96'), hg: new C('#1d1024'), hi: .75, s: new C('#7f9be0'), si: .55 };
let flashT = 6; W.onThunder = () => {};
W.update = (s, t, dt, camPos, night) => {
  U.uTime.value = t; U.uNight.value = night;
  // 区块循环
  const c0 = Math.floor((s - 90) / CHUNK); let built = 0; const need = new Set(); for (let i = 0; i < NCH; i++) need.add(c0 + i);
  const free = []; for (const c of W.chunks) if (c.ci !== null && need.has(c.ci)) need.delete(c.ci); else free.push(c);
  for (const ci of need) { if (built >= (W.warm ? 1 : 99)) break; const c = free.pop(); c.build(ci); built++; } W.warm = true; for (const c of W.chunks) c.place(s);
  for (const m of [0, 1]) { const k = Math.floor((s - 120) / 800) + m, br = W.bridges[((k % 2) + 2) % 2], b = Road.bridgeOf(k); if (br.userData.cell !== k) { br.userData.cell = k; br.visible = b.ok; if (b.ok) { br.geometry.dispose(); br.geometry = buildBridge(b); } } if (b.ok) br.position.set(Road.x(b.s), Road.y(b.s), G.toZ(b.s)); }
  const g0 = Math.floor((s + 220) / 480); for (let i = 0; i < 4; i++) { const k = g0 + i, g = W.gates[((k % 4) + 4) % 4], q = k * 480 + 240; if (g.i !== k) { g.i = k; g.hit = 0; g.done = false; const pal = [[1, .1, .6], [.08, .8, 1], [.6, .2, 1], [1, .45, .1]][((k % 4) + 4) % 4]; g.led.material.uniforms.uC.value.setRGB(...pal); } g.s = q; g.hit = Math.max(0, g.hit - dt * 2.2); g.led.material.uniforms.uHit.value = g.hit; g.g.visible = true; g.g.position.set(Road.x(q), Road.y(q), G.toZ(q)); g.g.rotation.y = -Math.atan(Road.dx(q)); }
  updLandmarks(s, t); updLife(s, t, dt);
  W.ocean.position.set(Math.round(Road.x(s) / 8) * 8, 0, Math.round(G.toZ(s) / 7.5) * 7.5);
  // 灯光混合
  const mix = (a, b) => G.lerp(a, b, night); W.hemi.color.copy(SUNSET.hs).lerp(NIGHT.hs, night); W.hemi.groundColor.copy(SUNSET.hg).lerp(NIGHT.hg, night); W.hemi.intensity = mix(SUNSET.hi, NIGHT.hi) + U.uFlash.value * 2.2;
  W.sunL.color.copy(SUNSET.s).lerp(NIGHT.s, night); W.sunL.intensity = mix(SUNSET.si, NIGHT.si) * (1 + U.uFlash.value * 5); W.sunL.castShadow = night < .5;
  const q = s + 34, tx = Math.round(Road.x(q) / 2) * 2, ty = Road.y(q), tz = Math.round(G.toZ(q) / 2) * 2; W.sunL.target.position.set(tx, ty, tz); W.sunL.position.copy(G.sun).multiplyScalar(200).add(W.sunL.target.position);
  // 闪电
  if (night > .6) { flashT -= dt; if (flashT < 0) { flashT = 6 + Math.random() * 13; W.fl = .55; W.onThunder(); } } if (W.fl > 0) { W.fl -= dt; U.uFlash.value = Math.max(0, W.fl) * (Math.random() < .55 ? 2 : .5); } else U.uFlash.value = 0;
  W.rain.visible = night > .02; const cu = W.rain.material.uniforms; cu.uCamS.value.set(camPos.x, camPos.y, camPos.z);
};
W.envScene = () => { const s = new THREE.Scene(), m = W.skyMat.clone(); for (const k in U) m.uniforms[k] = U[k]; m.uniforms.uEnv = { value: 1 }; m.vertexShader = `varying vec3 vD;void main(){vD=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`; const o = new THREE.Mesh(new THREE.SphereGeometry(50, 32, 24), m); s.add(o); return s; };
W.P = P;
})();
