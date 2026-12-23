/* post.js — HDR(MSAA) → 泛光 → 合成（光轴/径向动态模糊/色散/速度线/镜头雨滴/调色/颗粒/遮幅），以及湿滑路面的镜像渲染 */
(() => {
'use strict';
const { U } = G, HF = THREE.HalfFloatType;
const VS = 'varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}';
G.Post = class {
  constructor(r) {
    this.r = r; this.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); this.sc = new THREE.Scene(); this.q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); this.q.frustumCulled = false; this.sc.add(this.q);
    const M = (fs, u) => new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: fs, uniforms: u, depthTest: false, depthWrite: false });
    this.rt = new THREE.WebGLRenderTarget(4, 4, { type: HF, samples: 4 });
    this.mips = Array.from({ length: 6 }, () => new THREE.WebGLRenderTarget(4, 4, { type: HF, depthBuffer: false })); this.ups = Array.from({ length: 5 }, () => new THREE.WebGLRenderTarget(4, 4, { type: HF, depthBuffer: false }));
    this.mir = new THREE.WebGLRenderTarget(4, 4, { type: HF }); U.tMirror.value = this.mir.texture;
    this.mDown = M(`varying vec2 vUv;uniform sampler2D t;uniform vec2 px;uniform float first;vec3 s(vec2 o){vec3 c=texture2D(t,vUv+o*px).rgb;return min(c,vec3(60.));}
      void main(){vec3 a=s(vec2(-1.,-1.)),b=s(vec2(1.,-1.)),c=s(vec2(-1.,1.)),d=s(vec2(1.,1.)),e=s(vec2(0.));
      if(first>.5){ // Karis 平均抑制闪烁 + 软阈值
        vec3 r=vec3(0.);float w=0.;for(int i=0;i<5;i++){vec3 k=i==0?a:i==1?b:i==2?c:i==3?d:e;float l=max(k.r,max(k.g,k.b));k*=smoothstep(.85,2.1,l);float q=1./(1.+l);r+=k*q;w+=q;}gl_FragColor=vec4(r/w,1.);}
      else gl_FragColor=vec4((a+b+c+d)*.1875+e*.25,1.);}`, { t: { value: null }, px: { value: new THREE.Vector2() }, first: { value: 0 } });
    this.mUp = M(`varying vec2 vUv;uniform sampler2D t,b;uniform vec2 px;void main(){vec3 c=vec3(0.);for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){float w=(x==0?2.:1.)*(y==0?2.:1.)/16.;c+=texture2D(t,vUv+vec2(float(x),float(y))*px*1.25).rgb*w;}gl_FragColor=vec4(texture2D(b,vUv).rgb+c*.92,1.);}`, { t: { value: null }, b: { value: null }, px: { value: new THREE.Vector2() } });
    const u = this.u = { t: { value: null }, b: { value: null }, b2: { value: null }, uAsp: { value: 1 }, uTime: U.uTime, uNight: U.uNight, uFlash: U.uFlash, uSunS: { value: new THREE.Vector3() }, uBlur: { value: 0 }, uLines: { value: 0 }, uNos: { value: 0 }, uBars: { value: 0 }, uDrops: { value: 0 }, uHit: { value: 0 }, uFade: { value: 1 }, uVP: { value: new THREE.Vector2(.5, .5) }, uCr: { value: new THREE.Vector4(.5, .5, .2, .1) } };
    this.mOut = M(`varying vec2 vUv;uniform sampler2D t,b,b2;uniform float uAsp,uTime,uNight,uFlash,uBlur,uLines,uNos,uBars,uDrops,uHit,uFade;uniform vec3 uSunS;uniform vec2 uVP;uniform vec4 uCr;
      float h1(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
      float h2(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
      vec3 aces(vec3 x){x*=.72;return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
      vec2 drops(vec2 uv,out float sh){vec2 o=vec2(0.);sh=0.;
        for(int k=0;k<2;k++){float S=k==0?9.:17.;vec2 q=uv*vec2(uAsp,1.)*S;float col=floor(q.x);if(k==0)q.y+=uTime*(.35+h1(col)*.9)*.9+h1(col)*20.;vec2 id=floor(q),f=fract(q)-.5;float h=h2(id+float(k)*17.);if(h>(k==0?.30:.34))continue;
          float life=fract(uTime*(.10+h*.16)+h*11.);vec2 c=vec2(h2(id+3.)-.5,h2(id+5.)-.5)*.55;float r=(.07+.13*h2(id+8.))*(k==0?1.:.8);vec2 d=(f-c)*vec2(1.,k==0?.72:1.);float l=length(d);float m=smoothstep(r,r*.3,l)*smoothstep(1.,.72,life)*smoothstep(0.,.05,life);o-=d*m*.55/S*4.;sh+=m*smoothstep(r*.35,r,l)*.35;}
        return o;}
      void main(){vec2 uv=vUv;float sh=0.;if(uDrops>.01){float s;vec2 o=drops(uv,s)*uDrops;uv+=o;sh=s*uDrops;}
        vec2 d=uv-uVP,da=d*vec2(uAsp,1.);float r=length(da);float m=smoothstep(.12,.95,r);float jit=h2(gl_FragCoord.xy+fract(uTime)*61.);
        // 径向动态模糊，光谱加权自然产生边缘色散
        vec3 c=vec3(0.),w=vec3(0.);vec2 cd=(uv-uCr.xy)/uCr.zw;float keep=smoothstep(.75,1.5,length(cd)); /* 主角保持清晰 */ float A=(uBlur*m)*keep+.0022*r;for(int i=0;i<11;i++){float k=(float(i)+jit)/11.;vec3 s=vec3(1.-k,1.-abs(2.*k-1.),k)+.18;c+=min(texture2D(t,uv-d*A*k).rgb,vec3(9.))*s;w+=s;}c/=w;
        vec3 bl=texture2D(b,uv).rgb;c+=bl*mix(.038,.095,uNight);
        // 横向变形宽银幕光斑
        vec3 st=vec3(0.);for(int i=-6;i<=6;i++){float fi=float(i);st+=texture2D(b2,uv+vec2(fi*.022,0.)).rgb*exp(-abs(fi)*.38);}c+=st*mix(vec3(.010,.006,.004),vec3(.004,.008,.016),uNight);
        // 太阳光轴
        if(uSunS.z>.01){vec2 sv=(uSunS.xy-uv);vec3 g=vec3(0.);for(int i=0;i<14;i++){float k=(float(i)+jit)/14.;g+=min(texture2D(b2,uv+sv*k*.92).rgb,vec3(3.))*(1.-k*.75);}c+=g/14.*vec3(1.,.62,.32)*uSunS.z*.055*exp(-length(sv*vec2(uAsp,1.))*1.1);
          vec2 gv=.5-uSunS.xy;for(int i=1;i<5;i++){float fi=float(i);vec2 gp=uSunS.xy+gv*(fi*.52);float gd=length((uv-gp)*vec2(uAsp,1.));float gr=.018+.022*fract(fi*.37);c+=mix(vec3(1.,.45,.15),vec3(.2,.7,.6),fract(fi*.61))*smoothstep(gr,gr*.82,gd)*.022*uSunS.z;}}
        // 氮气速度线
        if(uLines>.01){float a=atan(da.y,da.x);for(int k=0;k<2;k++){float n=k==0?70.:160.;float id=floor(a/6.2832*n);float h=h1(id+float(k)*91.);float f=abs(fract(a/6.2832*n)-.5)*2.;float ph=fract(h*7.+uTime*(2.2+h*2.));float rr=.38+h*.2+ph*1.1;float ln=step(.62,h)*smoothstep(1.,.2,f)*smoothstep(rr-.02,rr+.05,r)*smoothstep(rr+.55,rr+.1,r);c+=mix(vec3(.75,.85,1.5),vec3(.9,.45,1.7),h1(id+4.))*ln*uLines*(k==0?.55:.35);}c+=vec3(.10,.05,.34)*uLines*smoothstep(.45,1.25,r)*.7;}
        c*=1.+uFlash*.12;c*=1.-sh*.35;
        // 调色：落日=青橙对比；雨夜=蓝紫压暗
        c*=mix(.94,1.22,uNight);c=aces(c);float L=dot(c,vec3(.2126,.7152,.0722));
        vec3 day=c*mix(vec3(.93,1.0,1.08),vec3(1.05,1.0,.93),smoothstep(.12,.65,L));day=mix(vec3(L),day,1.12);
        vec3 ngt=c*mix(vec3(.92,.96,1.14),vec3(1.02,.99,1.02),smoothstep(.1,.6,L));ngt=mix(vec3(L),ngt,1.16);c=mix(day,ngt,uNight);
        c*=1.-smoothstep(.55,1.45,length((vUv-.5)*vec2(uAsp*.85,1.))*1.25)*.62;c=mix(c,c*vec3(1.35,.55,.5),uHit*smoothstep(.2,.9,r));
        c=pow(max(c,0.),vec3(1./2.2));c+=(h2(gl_FragCoord.xy+fract(uTime*7.)*113.)-.5)*.028;
        float bar=uBars*max(0.,(1.-uAsp/2.39)*.5);c*=step(bar,vUv.y)*step(vUv.y,1.-bar);
        gl_FragColor=vec4(c*uFade,1.);}`, u);
    // 镜像相机
    this.vc = new THREE.PerspectiveCamera(); this.vc.layers.set(1); this.bias = new THREE.Matrix4().set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1);
    this.v = Array.from({ length: 6 }, () => new THREE.Vector3());
  }
  size(w, h) { this.w = w; this.h = h; this.rt.setSize(w, h); let a = w, b = h; this.mips.forEach((m, i) => { a = Math.max(2, a >> 1); b = Math.max(2, b >> 1); m.setSize(a, b); if (this.ups[i]) this.ups[i].setSize(a, b); }); this.mir.setSize(Math.max(2, w >> 1), Math.max(2, h >> 1)); this.u.uAsp.value = w / h; G.FX.h.value = h; }
  pass(m, target) { this.q.material = m; this.r.setRenderTarget(target); this.r.render(this.sc, this.cam); }
  mirror(scene, camera, P, N) { // 关于路面切平面镜像（只画发光体/车辆/天空，图层 1）
    const [cp, look, tgt, view, up, tmp] = this.v, vc = this.vc, rf = (v) => v.addScaledVector(N, -2 * tmp.copy(v).sub(P).dot(N));
    cp.setFromMatrixPosition(camera.matrixWorld); look.set(0, 0, -1).applyQuaternion(camera.quaternion).add(cp); rf(cp); rf(look); up.set(0, 1, 0).applyQuaternion(camera.quaternion); up.addScaledVector(N, -2 * up.dot(N));
    vc.position.copy(cp); vc.up.copy(up); vc.lookAt(look); vc.projectionMatrix.copy(camera.projectionMatrix); vc.projectionMatrixInverse.copy(camera.projectionMatrixInverse); vc.updateMatrixWorld();
    U.uMirM.value.copy(this.bias).multiply(vc.projectionMatrix).multiply(vc.matrixWorldInverse);
    U.tMirror.value = null; const sh = this.r.shadowMap.autoUpdate; this.r.shadowMap.autoUpdate = false; this.r.setRenderTarget(this.mir); this.r.clear(); this.r.render(scene, vc); this.r.shadowMap.autoUpdate = sh; U.tMirror.value = this.mir.texture;
  }
  render(scene, camera) {
    const r = this.r, d = this.mDown.uniforms, p = this.mUp.uniforms; r.setRenderTarget(this.rt); r.clear(); r.render(scene, camera);
    let src = this.rt, sw = this.w, sh = this.h; this.mips.forEach((m, i) => { d.t.value = src.texture; d.px.value.set(1 / sw, 1 / sh); d.first.value = i ? 0 : 1; this.pass(this.mDown, m); src = m; sw = m.width; sh = m.height; });
    let prev = this.mips[5]; for (let i = 4; i >= 0; i--) { p.t.value = prev.texture; p.b.value = this.mips[i].texture; p.px.value.set(1 / prev.width, 1 / prev.height); this.pass(this.mUp, this.ups[i]); prev = this.ups[i]; }
    this.u.t.value = this.rt.texture; this.u.b.value = this.ups[0].texture; this.u.b2.value = this.ups[2].texture; this.pass(this.mOut, null);
  }
};
})();
