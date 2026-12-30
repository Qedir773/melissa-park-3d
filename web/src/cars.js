// Avtomobillər: hər model bir çəkiliş; yaxında detallı, uzaqda sadə variant. Rəng/kələ-kötürlük/metal/AO təpələrdədir.
import {T,V3,U,Q,camera,tex,loadPack,HAZE,hazeU,WHITE} from './core.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {W} from './world.js';
const ST=24, C={list:[],near:[],far:[],at:new V3(1e9,0,0)};
// Bakıda yayılmış rənglər və modellərin payı
const COL=['#eef0f0','#0b0c0e','#6f757a','#b9bdc0','#1b1f25','#5a0f13','#10284a','#e8e9e6','#39424a','#8d1a1c'].map(c=>new T.Color(c));
const MIX={UNIZ:4,SONG:4,ECL:3,GLB:3,X5M:3,GCL:2,M8:1}, PAL={GCL:[1,1,4,0,2],M8:[6,1,5,2],UNIZ:[2,0,8,6,1],SONG:[0,3,1,6,8],X5M:[1,0,6,2],ECL:[1,3,0,4],GLB:[0,2,5,4,1]};
const rnd=i=>{const x=Math.sin(i*127.1+11.7)*43758.5453; return x-Math.floor(x)};
function geo(p,e,l){ const vb=new Uint8Array(l.nv*ST); let ib=new Uint32Array(l.ni); MeshoptDecoder.decodeVertexBuffer(vb,l.nv,ST,new Uint8Array(p.buf,p.bo+l.vo,l.vl)); MeshoptDecoder.decodeIndexBuffer(new Uint8Array(ib.buffer),l.ni,4,new Uint8Array(p.buf,p.bo+l.io,l.il));
  const n=l.nv,d=new DataView(vb.buffer),P=new Float32Array(n*3),N=new Int8Array(n*4),A=new Uint8Array(n*4),B=new Uint8Array(n*4),UV=new Uint16Array(n*2),k=1/65535;
  for(let i=0,o=0;i<n;i++,o+=ST){ const v=c=>e.lo[c]+d.getUint16(o+c*2,true)*k*(e.hi[c]-e.lo[c]); P[i*3]=v(0);P[i*3+1]=v(2);P[i*3+2]=-v(1); N[i*4]=d.getInt8(o+8);N[i*4+1]=d.getInt8(o+10);N[i*4+2]=-d.getInt8(o+9); for(let c=0;c<4;c++){A[i*4+c]=vb[o+12+c];B[i*4+c]=vb[o+16+c]} UV[i*2]=d.getUint16(o+20,true);UV[i*2+1]=65535-d.getUint16(o+22,true) }
  // SONG: donor modelin yan yazısı (başqa markanın nişanı) göstərilmir
  if(e.k==='SONG'){ let w=0; for(let t=0;t<ib.length;t+=3){ const i=ib[t],x=P[i*3],y=P[i*3+1]; if(x>.985&&x<1.105&&y>.905&&y<.935&&A[i*4]>190&&A[i*4+3]<9) continue; ib[w++]=ib[t]; ib[w++]=ib[t+1]; ib[w++]=ib[t+2] } ib=ib.slice(0,w) }
  const g=new T.BufferGeometry(); g.setAttribute('position',new T.BufferAttribute(P,3)); g.setAttribute('normal',new T.BufferAttribute(N,4,true)); g.setAttribute('uv',new T.BufferAttribute(UV,2,true)); g.setAttribute('aC',new T.BufferAttribute(A,4,true)); g.setAttribute('aR',new T.BufferAttribute(B,4,true)); g.setIndex(new T.BufferAttribute(n<65536?new Uint16Array(ib):ib,1)); return g }
// wh: hərəkət edən maşın üçün təkər oxları {x:[ön,arxa],r}; aSp=(fırlanma, sükan bucağı)
let AT=null; export const carMat=wh=>mat(AT,wh);
const WHL=`attribute vec2 aSp; uniform vec3 uW; float wF(vec3 p){ float ax=p.x>0.?uW.x:uW.y; return length(vec2(p.x-ax,p.y-uW.z))<uW.z*1.02&&abs(p.z)>.52?1.:0.; }
vec3 wR(vec3 v,vec3 p,float t){ float ax=p.x>0.?uW.x:uW.y; vec3 o=vec3(ax,uW.z,0.)*t; v-=o; float c=cos(aSp.x),s=sin(aSp.x); v.xy=vec2(v.x*c-v.y*s,v.x*s+v.y*c); if(p.x>0.){ float z0=sign(p.z)*.78*t; c=cos(aSp.y);s=sin(aSp.y); v.z-=z0; v.xz=vec2(v.x*c+v.z*s,-v.x*s+v.z*c); v.z+=z0; } return v+o; }\n`;
function mat(at,wh){ const m=new T.MeshStandardMaterial({color:0xffffff}); m.dithering=true; m.shadowSide=T.DoubleSide;
  m.onBeforeCompile=s=>{ Object.assign(s.uniforms,{uSky:U.sky,uGain:U.ge,uN:U.night,tA:{value:at[0]},tB:{value:at[1]},...hazeU,...(wh?{uW:{value:new V3(...wh.x,wh.r)}}:{})});
    s.vertexShader=(wh?WHL:'')+'attribute vec4 aC,aR; varying vec4 vC,vR; varying vec3 vWP; varying vec2 vU;\n'+(wh?s.vertexShader.replace('#include <beginnormal_vertex>','vec3 objectNormal=normal; float wf_=wF(position); if(wf_>.5) objectNormal=wR(normal,position,0.);').replace('#include <begin_vertex>','vec3 transformed=wf_>.5?wR(position,position,1.):position;'):s.vertexShader).replace('#include <project_vertex>','#include <project_vertex>\n vC=aC;vR=aR;vU=uv; vWP=(modelMatrix*instanceMatrix*vec4(transformed,1.)).xyz;');
    s.fragmentShader=HAZE+'varying vec4 vC,vR; varying vec3 vWP; varying vec2 vU; uniform vec3 uSky; uniform float uGain,uN; uniform sampler2D tA,tB;\n'+s.fragmentShader
     .replace('#include <color_fragment>','vec4 tc=vec4(vC.rgb*vC.rgb,vC.a),tr=vec4(vR.xy,0.,0.); if(vU.x>.0002){ vec4 a=texture2D(tA,vU),b=texture2D(tB,vU); tc=vec4(a.rgb,b.b); tr.xy=b.rg; } diffuseColor.rgb=mix(tc.rgb,vColor.rgb,tc.a);')
     .replace('#include <roughnessmap_fragment>','float roughnessFactor=mix(tr.x,.12,tc.a);').replace('#include <metalnessmap_fragment>','float metalnessFactor=tr.y;')
     .replace('#include <lights_fragment_maps>',()=>{ return `float aoc=vR.z; vec3 wn=normalize((vec4(normal,0.)*viewMatrix).xyz); irradiance+=uSky*3.05*aoc+vec3(1.,.72,.42)*uN*(.16+.34*max(wn.y,0.))*aoc;\n`+T.ShaderChunk.lights_fragment_maps.replace('irradiance += getIBLIrradiance( geometryNormal );','')+'\n#ifdef USE_ENVMAP\n radiance*=smoothstep(.0,.62,aoc);\n#endif\n' })
     .replace('#include <emissivemap_fragment>','totalEmissiveRadiance+=tc.rgb*tr.z*uN*.6;')
     .replace('#include <opaque_fragment>','outgoingLight=haze(outgoingLight*uGain,vWP);\n#include <opaque_fragment>') };
  m.customProgramCacheKey=()=>'car2'+(wh?'w':''); return m }
// təmas kölgəsi: kuzov altında yumşaq tündlük
export function contact(L,by){ const g=new T.PlaneGeometry(1,1).rotateX(-Math.PI/2), h=new Float32Array(L.length*2); const m=new T.ShaderMaterial({transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-6,uniforms:{},vertexShader:`attribute vec2 aH; varying vec2 p; varying vec2 vH; void main(){vH=aH; p=position.xz*(aH+vec2(.55))*2.; gl_Position=projectionMatrix*viewMatrix*instanceMatrix*vec4(p.x,.012,p.y,1.);}`,fragmentShader:`varying vec2 p,vH; void main(){ vec2 q=abs(p)-vH+.28; float d=length(max(q,0.))+min(max(q.x,q.y),0.)-.28; float a=smoothstep(.42,-.5,d); vec2 w=abs(abs(p)-vec2(vH.x*.6,vH.y-.12)); a=max(a,.95*smoothstep(.42,.12,length(max(w-vec2(.12,.02),0.)))); gl_FragColor=vec4(0.,0.,0.,a*a*.86); }`});
  const im=new T.InstancedMesh(g,m,L.length); L.forEach((c,i)=>{ const e=by[c.k].e; h[i*2]=(e.hi[0]-e.lo[0])/2; h[i*2+1]=(e.hi[1]-e.lo[1])/2-.1; im.setMatrixAt(i,c.m) }); g.setAttribute('aH',new T.InstancedBufferAttribute(h,2)); im.renderOrder=-14; im.frustumCulled=false; W.group.add(im); return im }
export async function buildCars(){ const p=await loadPack('CARS'); const at=p.h.atlas?[tex('m/CARS_a.webp'),tex('m/CARS_b.webp',{srgb:false})]:[WHITE,WHITE]; AT=at; const m=mat(at); W.carM=[m]; const by={}; for(const e of p.h.cars) by[e.k]={e,L:[]};
  const bag=[]; for(const k in MIX) if(by[k]) for(let i=0;i<MIX[k];i++) bag.push(k); let last=''; const cnt={};
  C.list=W.J.site.cars.map((c,i)=>{ let k,j=0; do k=bag[Math.floor(rnd(i*3+j*17)*bag.length)]; while(k===last&&j++<4); last=k; cnt[k]=(cnt[k]||0)+1; const a=new T.Matrix4().makeRotationY(c[3]); a.setPosition(c[0],c[2],-c[1]); const o={k,m:a,x:c[0],z:-c[1],c:COL[PAL[k][Math.floor(rnd(i*5+cnt[k])*PAL[k].length)]]}; by[k].L.push(o); return o });
  for(const k in by){ const b=by[k]; if(!b.L.length) continue; b.im=b.e.l.map((l,j)=>{ const im=new T.InstancedMesh(geo(p,b.e,l),m,b.L.length); im.instanceColor=new T.InstancedBufferAttribute(new Float32Array(b.L.length*3),3); im.castShadow=im.receiveShadow=true; im.frustumCulled=false; im.count=0; W.group.add(im); return im }) }
  C.by=by; contact(C.list,by); carLod(true); return C }
export function carLod(force=false){ if(!C.by) return; const c=camera.position; if(!force&&Math.abs(c.x-C.at.x)+Math.abs(c.z-C.at.z)+Math.abs(c.y-C.at.y)*.7<1.5) return; C.at.copy(c); const R0=Q.low?5.5:11,R=Q.low?20:34; let ch=false;
  for(const k in C.by){ const b=C.by[k]; if(!b.im) continue; const key=b.L.map(o=>{ const d=Math.hypot(o.x-c.x,o.z-c.z,c.y*.8), h=o.n===undefined?0:1.5; return o.n=d<R0+(o.n===0?h:0)?0:d<R+(o.n<2?h*2:0)?1:2 }).join(''); if(key===b.key) continue; b.key=key; ch=true; const n=[0,0,0]; for(const o of b.L){ const j=o.n,im=b.im[j]; im.setMatrixAt(n[j],o.m); im.setColorAt(n[j],o.c); n[j]++ } b.im.forEach((im,j)=>{ im.count=n[j]; im.visible=n[j]>0; im.instanceMatrix.needsUpdate=true; im.instanceColor.needsUpdate=true }) } return ch }
C.lod=carLod; export {C as CARS};
