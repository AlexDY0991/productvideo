import * as THREE from 'three';
export function makePost(R,W,H){
  const HF=THREE.HalfFloatType,rt=(w,h,o={})=>new THREE.WebGLRenderTarget(w,h,{type:HF,depthBuffer:false,...o});
  const main=rt(W,H,{depthBuffer:true}),acc=new THREE.WebGLRenderTarget(W,H,{type:THREE.FloatType,depthBuffer:false,minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter});
  const L=6,dn=[],up=[];for(let i=0;i<L;i++){const w=Math.max(2,W>>(i+1)),h=Math.max(2,H>>(i+1));dn.push(rt(w,h));up.push(rt(w,h));}
  const cam=new THREE.OrthographicCamera(-1,1,1,-1,0,1),quad=new THREE.Mesh(new THREE.PlaneGeometry(2,2)),sc=new THREE.Scene();quad.frustumCulled=false;sc.add(quad);
  const vs='varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';
  const M=(fs,u,o={})=>new THREE.ShaderMaterial({vertexShader:vs,fragmentShader:'varying vec2 v;'+fs,uniforms:u,depthTest:false,depthWrite:false,...o});
  const add=M('uniform sampler2D a;uniform float w;void main(){gl_FragColor=min(texture2D(a,v),vec4(40.))*w;}',{a:{value:null},w:{value:1}},{blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.OneFactor,transparent:true});
  const down=M(`uniform sampler2D a;uniform vec2 px;uniform float th;vec3 s(vec2 o){return texture2D(a,v+o*px).rgb;}void main(){vec3 c=s(vec2(0))*.25+(s(vec2(1,1))+s(vec2(-1,1))+s(vec2(1,-1))+s(vec2(-1,-1)))*.125+(s(vec2(2,0))+s(vec2(-2,0))+s(vec2(0,2))+s(vec2(0,-2)))*.0625;
    if(th>0.){float l=max(c.r,max(c.g,c.b));c*=smoothstep(th*.55,th*1.6,l);}gl_FragColor=vec4(c,1.);}`,{a:{value:null},px:{value:new THREE.Vector2()},th:{value:0}});
  const ups=M(`uniform sampler2D a,b;uniform vec2 px;uniform float k;vec3 s(vec2 o){return texture2D(a,v+o*px).rgb;}void main(){vec3 c=(s(vec2(1,1))+s(vec2(-1,1))+s(vec2(1,-1))+s(vec2(-1,-1)))*.0625+(s(vec2(1,0))+s(vec2(-1,0))+s(vec2(0,1))+s(vec2(0,-1)))*.125+s(vec2(0))*.25;gl_FragColor=vec4(texture2D(b,v).rgb+c*k,1.);}`,{a:{value:null},b:{value:null},px:{value:new THREE.Vector2()},k:{value:1}});
  const fin=M(`uniform sampler2D a,b;uniform float bl,ex,t,fade,flash,vig;float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
    vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
    void main(){vec2 q=v-.5;vec3 c=texture2D(a,v).rgb+texture2D(b,v).rgb*bl;c*=ex*(1.-vig*dot(q,q)*1.5);c*=1.+flash*vec3(4.2,3.4,2.4);
      c=aces(c);float l=dot(c,vec3(.2126,.7152,.0722));c=mix(vec3(l),c,1.10);c=mix(c*12.92,1.055*pow(max(c,0.),vec3(1./2.4))-.055,step(.0031308,c));
      c+=(h(v*vec2(1920.,1080.)+fract(t*7.13)*91.)-.5)*.022;gl_FragColor=vec4(c*fade,1.);}`,{a:{value:null},b:{value:null},bl:{value:.10},ex:{value:1.15},t:{value:0},fade:{value:1},flash:{value:0},vig:{value:1}});
  const pass=(m,t)=>{quad.material=m;R.setRenderTarget(t);R.render(sc,cam);};
  return {main,begin(){R.setRenderTarget(acc);R.setClearColor(0,0);R.clear();},
    accum(w){add.uniforms.a.value=main.texture;add.uniforms.w.value=w;const ac=R.autoClear;R.autoClear=false;pass(add,acc);R.autoClear=ac;},
    finish(o){let src=acc;for(let i=0;i<L;i++){down.uniforms.a.value=src.texture;down.uniforms.px.value.set(1/src.width,1/src.height);down.uniforms.th.value=i?0:.95;pass(down,dn[i]);src=dn[i];}
      let c=dn[L-1];for(let i=L-2;i>=0;i--){ups.uniforms.a.value=c.texture;ups.uniforms.b.value=dn[i].texture;ups.uniforms.px.value.set(1/c.width,1/c.height);pass(ups,up[i]);c=up[i];}
      fin.uniforms.a.value=acc.texture;fin.uniforms.b.value=c.texture;for(const k in o)fin.uniforms[k].value=o[k];pass(fin,null);}};
}
