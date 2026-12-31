// Nüvə: renderer, vaxt/günəş, yükləmə, işıq xəritəsi şeyderi
import * as T from 'three';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const qs=new URLSearchParams(location.search);
const coarse=matchMedia('(pointer:coarse)').matches, small=Math.min(screen.width,screen.height)<820;
let saved=null; try{saved=localStorage.getItem('mp_q')}catch(e){}
export const Q={mobile:coarse, tier:qs.get('q')||saved||(coarse||small?'low':'high')}; Q.low=Q.tier==='low';
export const canvas=document.getElementById('c');
export const R=new T.WebGLRenderer({canvas,antialias:true,powerPreference:'high-performance',stencil:Q.low,preserveDrawingBuffer:qs.has('shot')});
export const maxPR=Math.min(devicePixelRatio||1,Q.low?1.6:2); R.setPixelRatio(maxPR); R.setSize(innerWidth,innerHeight);
R.toneMapping=T.ACESFilmicToneMapping; R.toneMappingExposure=1; R.shadowMap.enabled=true; R.shadowMap.type=T.PCFShadowMap; R.shadowMap.autoUpdate=false; R.info.autoReset=true;
export const scene=new T.Scene(), camera=new T.PerspectiveCamera(50,innerWidth/innerHeight,.12,14000);
const V3=T.Vector3, C3=(r,g,b)=>new V3(r,g,b);
// ümumi uniformlar
export const U={fogC:{value:C3(.5,.6,.7)},fogS:{value:C3(0,0,0)},fogD:{value:.00022},sunD:{value:C3(0,1,0)},sunC:{value:C3(1,1,1)},gi:{value:1},ge:{value:1},sky:{value:C3(1,1,1)},lampI:{value:1},lampX:{value:0},night:{value:0},lit:{value:0},time:{value:0},emi:{value:1},emx:{value:0},sunK:{value:1},
  skA:{value:null},skB:{value:null},skP:{value:new T.Vector4()},skR:{value:new T.Vector2()}};
export const ONE={value:1}; const WB0={value:C3(1,1,1)},WB1={value:C3(.93,1,1.17)};
export const HAZE=`uniform vec3 uFogC,uFogS,uSunD; uniform float uFogD;
vec3 haze(vec3 c,vec3 wp){vec3 d=wp-cameraPosition; float l=length(d); float f=1.-exp(-pow(l*uFogD,1.3)); float s=pow(max(dot(d/max(l,.01),uSunD),0.),5.); return mix(c,uFogC+uFogS*s,f);}`;
export const SKYF=`uniform sampler2D uSkA,uSkB; uniform vec4 uSkP; uniform vec2 uSkR;
vec3 skyT(sampler2D t,vec3 d,float r,float m){float v=acos(clamp(d.y,-1.,1.))/3.14159265; vec2 q=vec2(fract(atan(d.z,d.x)/6.2831853+.5+r),min(v*1024./544.,.985)); vec3 c=textureLod(t,q,0.).rgb; return c*c*m;}
vec3 skyL(vec3 d){return mix(skyT(uSkA,d,uSkR.x,uSkP.x),skyT(uSkB,d,uSkR.y,uSkP.y),uSkP.z);}`;
export const skyU={uSkA:U.skA,uSkB:U.skB,uSkP:U.skP,uSkR:U.skR}, hazeU={uFogC:U.fogC,uFogS:U.fogS,uFogD:U.fogD,uSunD:U.sunD};
export const sun=new T.DirectionalLight(0xffffff,1); sun.castShadow=true; sun.shadow.mapSize.set(Q.low?2048:4096,Q.low?2048:4096); sun.shadow.bias=-.0004; sun.shadow.normalBias=.03; scene.add(sun,sun.target);
// uzaq kölgə: bütün həyəti örtən sabit xəritə (gəzəndə uzaq kölgələr sıçramır); yaxın xəritənin kənarında ona keçir
export const sunFar=new T.DirectionalLight(0xffffff,0); sunFar.castShadow=true; sunFar.shadow.mapSize.copy(sun.shadow.mapSize); sunFar.shadow.autoUpdate=false; scene.add(sunFar,sunFar.target);
{ const C=T.ShaderChunk, rep=(k,a,b)=>{ if(!C[k].includes(a)) console.error('shader: '+k); C[k]=C[k].replaceAll(a,b) };
  rep('shadowmap_pars_fragment','interleavedGradientNoise( gl_FragCoord.xy ) * PI2','.7'); // ekran dənəsi yox: kölgə kənarı qaynamır
  const f=C.lights_fragment_begin, i=f.indexOf('directionalLightShadow = directionalLightShadows[ i ];'), j=f.indexOf('#endif',i), k=f.indexOf('RE_Direct(',j), e=f.indexOf(';',k)+1; const g=n=>`getShadow( directionalShadowMap[ ${n} ], directionalLightShadows[ ${n} ].shadowMapSize, directionalLightShadows[ ${n} ].shadowIntensity, directionalLightShadows[ ${n} ].shadowBias, directionalLightShadows[ ${n} ].shadowRadius, vDirectionalShadowCoord[ ${n} ] )`;
  // yüngül rejim: iki xəritənin sadə keçidi. Yüksək rejim: uzaq cismin (bina) kölgəsi real yarımkölgə alır, yaxın cisimlərinki iti qalır
  C.shadowmap_pars_fragment=C.shadowmap_pars_fragment.replace(/#endif\s*$/,`
	#if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 1
	float farSoft( sampler2DShadow m, float dz, vec4 q, float w ) { vec3 c=q.xyz/q.w; if( any( lessThan( c, vec3( 0. ) ) ) || any( greaterThan( c, vec3( 1. ) ) ) ) return 1.; c.z-=dz;
		float s=texture( m, c )*2.; for( int i=0; i<8; i++ ) { float a=float( i )*.785398+.39; s+=texture( m, vec3( c.xy+vec2( cos( a ), sin( a ) )*w*( i%2==0?1.:.55 ), c.z ) ); } return s*.1; }
	#endif
#endif
`);
  C.lights_fragment_begin=f.slice(0,i)+`
		#if UNROLLED_LOOP_INDEX == 0
		if ( receiveShadow ) { float sF=0., sV=1.;
			#if NUM_DIR_LIGHT_SHADOWS > 1
			vec2 sQ=abs( vDirectionalShadowCoord[ 0 ].xy - .5 ); sF=smoothstep( .42, .49, max( sQ.x, sQ.y ) );
			if ( sF > 0. ) sV=${g(1).replace('directionalLightShadows[ 1 ].shadowRadius','1.')};
			#endif
			if ( sF < 1. ) sV=mix( ${g(0)}, sV, sF );
			${Q.low?'':`#if NUM_DIR_LIGHT_SHADOWS > 1
			{ float dz_=directionalLightShadows[ 1 ].shadowRadius; float fs=farSoft( directionalShadowMap[ 1 ], dz_, vDirectionalShadowCoord[ 1 ], 2.6/directionalLightShadows[ 1 ].shadowMapSize.x ); sV=min( max( sV, smoothstep( .94, .66, fs ) ), fs ); }
			#endif`}
			directLight.color*=sV; }
		#endif
		`+f.slice(j,k)+`
		#if !defined( USE_SHADOWMAP ) || NUM_DIR_LIGHT_SHADOWS < 2 || UNROLLED_LOOP_INDEX == 0
		`+f.slice(k,e)+`
		#endif
`+f.slice(e) }
export const base='./';
// ---------- yükləmə
let total=0,done=0; export const prog={cb:()=>{}}; const track=p=>{total++; return p.then(x=>{done++; prog.cb(done/total); return x},e=>{done++; prog.cb(done/total); throw e})};
// yüklənən fayllar bitənə qədər (ən çoxu ms) gözlə: otaq teksturasız görünməsin
export const settled=async ms=>{ const t=performance.now(); while(done<total&&performance.now()-t<ms) await new Promise(r=>setTimeout(r,60)) };
// zəif internet: 3 cəhd (4xx cavabında təkrar yoxdur)
async function get(u,f){ for(let i=1;;i++){ let st=0; try{ const r=await fetch(base+u); st=r.status; if(!r.ok) throw Error(u+' '+st); return await f(r) }catch(e){ if(i>2||st>=400&&st<500) throw e; await new Promise(r=>setTimeout(r,500*i*i)) } } }
export const getJSON=u=>track(get(u,r=>r.json())), getBlob=u=>track(get(u,r=>r.blob()));
const aniso=Math.min(Q.low?4:12,R.capabilities.getMaxAnisotropy()); const tc=new Map();
export function tex(u,{srgb=true,rep=true,mip=true,max=0}={}){ const k=u+srgb+rep; if(tc.has(k)) return tc.get(k); const t=new T.Texture(); t.flipY=false; t.colorSpace=srgb?T.SRGBColorSpace:T.NoColorSpace; if(rep) t.wrapS=t.wrapT=T.RepeatWrapping; t.generateMipmaps=mip; t.minFilter=mip?T.LinearMipmapLinearFilter:T.LinearFilter; t.anisotropy=mip?aniso:1; tc.set(k,t); if(mip&&/^(tex|ph)\//.test(u)){ const c=/_n\.webp$|_nor_/.test(u)?[128,128,255]:srgb?[150,146,140]:[255,170,0]; t.image=new ImageData(new Uint8ClampedArray([...c,255]),1,1); t.needsUpdate=true }
  const load=()=>get(u,r=>r.blob()).then(async b=>{ let im=await createImageBitmap(b,{premultiplyAlpha:'none',colorSpaceConversion:'none'}); if(max&&im.width>max) im=await createImageBitmap(b,{premultiplyAlpha:'none',colorSpaceConversion:'none',resizeWidth:max,resizeHeight:Math.round(im.height*max/im.width),resizeQuality:'high'}); t.dispose(); t.image=im; t.needsUpdate=true; return t});
  // alınmasa boş qalmasın: 8, 24, 72 saniyədən sonra və internet qayıdanda yenə yoxlanır
  t.ready=track(load()).catch(e=>{ console.warn('tekstura',u,e.message); let n=0,ok=false; const again=()=>{ if(ok) return; load().then(()=>{ok=true}).catch(()=>{ if(++n<4) setTimeout(again,8000*3**(n-1)) }) }; setTimeout(again,8000); addEventListener('online',again,{once:true}); return t }); return t }
export let M={}, PHM={};
export async function loadTables(){ [M,PHM]=await Promise.all([getJSON('materials.json'),getJSON('ph.json')]) }
const b64=t=>{ if(Uint8Array.fromBase64) return Uint8Array.fromBase64(t).buffer; const q=atob(t),n=q.length,u=new Uint8Array(n); for(let i=0;i<n;i++) u[i]=q.charCodeAt(i); return u.buffer };
export const getJ64=u=>track(get(u,async r=>{ const j=await r.json(); j.b=b64(j.b); return j }));
// ---------- modellər (m/*.json: başlıq + base64 həndəsə)
const ST=28;
export function decodeGeo(h,e,buf,bo,lod=false){ const vb=new Uint8Array(e.nv*ST), ib=new Uint32Array(e.ni); MeshoptDecoder.decodeVertexBuffer(vb,e.nv,ST,new Uint8Array(buf,bo+e.vo,e.vl)); MeshoptDecoder.decodeIndexBuffer(new Uint8Array(ib.buffer),e.ni,4,new Uint8Array(buf,bo+e.io,e.il));
  const n=e.nv,d=new DataView(vb.buffer),P=new Float32Array(n*3),N=new Int8Array(n*4),UV=lod?null:new Float32Array(n*2),L=new Uint16Array(n*2),S=new Uint8Array(n*4),A=new Uint8Array(n*4),C=lod?new Uint8Array(n*4):null,[lx,ly,lz]=h.lo,[ex,ey,ez]=h.ext,k=1/65535;
  for(let i=0,o=0;i<n;i++,o+=ST){ P[i*3]=lx+d.getUint16(o,true)*k*ex; P[i*3+1]=lz+d.getUint16(o+4,true)*k*ez; P[i*3+2]=-(ly+d.getUint16(o+2,true)*k*ey); N[i*4]=d.getInt8(o+8); N[i*4+1]=d.getInt8(o+10); N[i*4+2]=-d.getInt8(o+9);
    if(lod){for(let c=0;c<4;c++) C[i*4+c]=vb[o+12+c]} else {UV[i*2]=e.u0[0]+d.getUint16(o+12,true)*k*e.us[0]; UV[i*2+1]=e.u0[1]+d.getUint16(o+14,true)*k*e.us[1]}
    L[i*2]=d.getUint16(o+16,true); L[i*2+1]=d.getUint16(o+18,true); for(let c=0;c<4;c++){S[i*4+c]=vb[o+20+c]; A[i*4+c]=vb[o+24+c]} }
  const g=new T.BufferGeometry(); g.setAttribute('position',new T.BufferAttribute(P,3)); g.setAttribute('normal',new T.BufferAttribute(N,4,true)); if(UV) g.setAttribute('uv',new T.BufferAttribute(UV,2)); else g.setAttribute('aC',new T.BufferAttribute(C,4,true)); g.setAttribute('aL',new T.BufferAttribute(L,2,true)); g.setAttribute('aS',new T.BufferAttribute(S,4,true)); g.setAttribute('aM',new T.BufferAttribute(A,4,true)); g.setIndex(new T.BufferAttribute(n<65536?new Uint16Array(ib):ib,1)); return g }
const pk=new Map();
export function loadPack(k){ if(!pk.has(k)) pk.set(k,(async()=>{ await MeshoptDecoder.ready; const j=await getJ64(`m/${k}.json`); return {h:j.h,buf:j.b,bo:0} })().catch(e=>{ pk.delete(k); throw e })); return pk.get(k) }
const lmc=new Map();
export function lmSet(k,h){ if(lmc.has(k)) return lmc.get(k); const o={srgb:false,rep:false,mip:false,max:Q.low?1024:0}; const has=h.mx.sky!==undefined&&!['CAR'].includes(k); const t=n=>h.mx[n]===undefined||!has?WHITE:tex(`m/${k}_${n}.webp`,o);
  const s={uLS:{value:t('sky')},uLL:{value:t('lamp')},uLU:{value:h.mx.sun===undefined?BLACK:t('sun')},uMx:{value:C3(h.mx.sky||1,h.mx.lamp||0,h.mx.sun||0)},uSw:{value:C3(0,0,0)},uSe:{value:C3(0,0,0)},uLp:{value:1}}; s.ready=Promise.all([s.uLS,s.uLL,s.uLU].map(q=>q.value.ready)); lmc.set(k,s); return s }
const px=v=>{const t=new T.DataTexture(new Uint8Array([v,v,v,255]),1,1); t.needsUpdate=true; return t}; export const WHITE=px(255), BLACK=px(0);
// ---------- material: işıq xəritəsi + otaq zondu
const PV=`attribute vec2 aL; attribute vec4 aS,aM; centroid varying vec2 vL; centroid varying vec4 vS0,vM0; varying vec3 vWP;\n`;
const PF=`centroid varying vec2 vL; centroid varying vec4 vS0,vM0; varying vec3 vWP; uniform sampler2D uLS,uLL,uLU; uniform vec3 uMx,uSky,uSw,uSe; uniform float uLampI,uGain,uEmi,uLp; uniform vec3 uWB; uniform float uSunK;
vec3 lmE(){vec3 s=texture2D(uLS,vL).rgb*vS0.rgb; vec3 l=texture2D(uLL,vL).rgb*vM0.rgb; vec2 b=texture2D(uLU,vL).rg*vec2(vS0.a,vM0.a); s*=s;l=pow(l,vec3(1.78))*uWB;b*=b; return s*uMx.x*uSky*SKT+l*uMx.y*uLampI*uLp LAMPK+(b.x*uSw+b.y*uSe)*uMx.z;}\n`;
export function patch(m,k,lm,{ext=false,vpre='',vpost='',vmov='',fpre='',fcol='',fnor='',fout='',lampk='',unis={},box=null,noenv=false}={}){
  m.onBeforeCompile=s=>{ Object.assign(s.uniforms,{uLS:lm.uLS,uLL:lm.uLL,uLU:lm.uLU,uMx:lm.uMx,uSw:lm.uSw,uSe:lm.uSe,uSky:U.sky,uLampI:ext?U.lampX:U.lampI,uLp:lm.uLp||ONE,uWB:ext?WB0:WB1,uGain:ext?U.ge:U.gi,uEmi:ext?U.emx:U.emi,uSunK:ext?ONE:U.sunK,...hazeU,...unis});
    s.vertexShader=PV+vpre+'\n'+s.vertexShader.replace('#include <project_vertex>',`${vmov}\n#include <project_vertex>\n vL=aL;vS0=aS;vM0=aM;\n#ifdef USE_INSTANCING\n vWP=(modelMatrix*instanceMatrix*vec4(transformed,1.)).xyz;\n#else\n vWP=(modelMatrix*vec4(transformed,1.)).xyz;\n#endif\n${vpost}`);
    let f=s.fragmentShader; if(box){ Object.assign(s.uniforms,box); f=f.replace('#include <envmap_physical_pars_fragment>',T.ShaderChunk.envmap_physical_pars_fragment.replace('vec4 envMapColor = textureLod( envMap, envMapRotation * reflectVec, roughnessToMip( roughness ) );',`vec3 lp=(uBxI*vec4(vWP,1.)).xyz, ld=mat3(uBxI)*reflectVec; bool ia=all(lessThan(lp,uBx1+.06))&&all(greaterThan(lp,uBx0-.06)); vec3 A0=ia?uBx0:uBy0,A1=ia?uBx1:uBy1,B0=ia?uBy0:uBx0,B1=ia?uBy1:uBx1;
 vec3 mm=max((A1-lp)/ld,(A0-lp)/ld); float di=max(min(min(mm.x,mm.y),mm.z),0.); vec3 qb=lp+ld*di; if(all(lessThan(qb,B1+.12))&&all(greaterThan(qb,B0-.12))){ mm=max((B1-lp)/ld,(B0-lp)/ld); di=max(di,min(min(mm.x,mm.y),mm.z)); } vec3 hv=mat3(uBxM)*(lp+ld*di-uBxP); reflectVec=mix(normalize(hv),reflectVec,smoothstep(.45,.9,roughness)*.5);
 vec4 envMapColor = textureLod( envMap, reflectVec, roughnessToMip( roughness ) );`)); }
    f=f.replace('#include <lights_fragment_maps>',()=>'vec3 lmI=lmE(); irradiance+=lmI;\n'+T.ShaderChunk.lights_fragment_maps.replace('irradiance += getIBLIrradiance( geometryNormal );',''));
    // tam yandan görünən gizli üz (qutu birləşməsi) MSAA kənarında göyü əks etdirib ağ nöqtə verirdi
    // günəş səthə demək olar paralel düşəndə qabarıqlıq xəritəsi ağ ləkələr yaradırdı: həndəsi bucaqla yumşaldılır
    f=f.replace('#include <lights_fragment_begin>',T.ShaderChunk.lights_fragment_begin.replace('getDirectionalLightInfo( directionalLight, directLight );','getDirectionalLightInfo( directionalLight, directLight ); directLight.color*=uSunK*smoothstep(.0,.14,dot(normalize(vNormal)*(gl_FrontFacing?1.:-1.),directLight.direction));').replace(ext?'~':'max( sV, smoothstep( .94, .66, fs ) )','sV')); // otaqda yarımkölgə divar arxasından işıq sızdırmasın
    f=f.replace('#include <lights_fragment_end>',`#include <lights_fragment_end>\n {float gz=smoothstep(${ext?'0.,.015':'.01,.05'},abs(dot(normalize(vNormal),normalize(vViewPosition)))); reflectedLight.indirectSpecular*=gz; reflectedLight.directSpecular*=gz;}`);
    if(fcol) f=f.replace('#include <color_fragment>','#include <color_fragment>\n'+fcol); if(fnor) f=f.replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\n'+fnor);
    f=f.replace('vec3 totalEmissiveRadiance = emissive;','vec3 totalEmissiveRadiance = emissive*uEmi*uLp;').replace('#include <opaque_fragment>',`${fout}\n outgoingLight=haze(outgoingLight*uGain,vWP);\n#include <opaque_fragment>`);
    s.fragmentShader=HAZE+fpre+'\n'+PF.replace('LAMPK',lampk).replace('SKT',ext?'vec3(1.065,1.,.90)':'vec3(1.)')+(box?'uniform mat4 uBxI,uBxM; uniform vec3 uBx0,uBx1,uBxP,uBy0,uBy1;\n':'')+f; };
  m.customProgramCacheKey=()=>k+(box?'B':'')+(ext?'X':'I'); return m }
export function stdMat(n,opt={}){ // materials.json / ph.json adından MeshStandardMaterial
  const o={}; let d; if(n.startsWith('ph_')){ d=PHM[n]||{rf:.7,mf:0}; o.roughness=d.rf??1; o.metalness=d.mf??0; if(d.map) o.map=tex(`ph/${d.map}.webp`); if(d.n) o.normalMap=tex(`ph/${d.n}.webp`,{srgb:false}); if(d.orm){o.roughnessMap=tex(`ph/${d.orm}.webp`,{srgb:false}); if(d.orm.includes('_arm')) o.metalnessMap=o.roughnessMap; else o.metalness=0} if(d.col) o.color=new T.Color().setRGB(...d.col); if(d.cut){o.alphaTest=.45} if(d.two||d.cut) o.side=T.DoubleSide }
  else { d=M[n]||{color:[1,0,1],rough:1}; o.color=new T.Color().setRGB(...d.color); o.roughness=d.rough??.6; o.metalness=d.metal||0; const mx=Q.low?1024:0; if(d.map) o.map=tex(`tex/${d.map}.webp`,{rep:!d.map.startsWith('art'),max:mx}); if(d.r) o.roughnessMap=tex(`tex/${d.r}_r.webp`,{srgb:false}); if(d.alpha){o.transparent=true;o.opacity=d.alpha;o.depthWrite=false} if(d.n) {o.normalMap=tex(`tex/${d.n}_n.webp`,{srgb:false,max:mx}); o.normalScale=new T.Vector2(d.ns||1,d.ns||1)} if(d.emit){o.emissive=new T.Color().setRGB(...d.emit); o.emissiveIntensity=d.estr||1; o.color.multiplyScalar(.75)} if(d.two) o.side=T.DoubleSide; if(d.cut) o.alphaTest=.5; }
  const m=new T.MeshStandardMaterial({...o,...opt}); m.name=n; m.shadowSide=T.DoubleSide; m.dithering=true; return m }
// ---------- vaxt -> səma, günəş, ekspozisiya
const D2=Math.PI/180, lerp=(a,b,k)=>a+(b-a)*k, sm=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a))); return x*x*(3-2*x)};
const tab=(T_,x)=>{ if(x<=T_[0][0]) return T_[0][1]; for(let i=1;i<T_.length;i++) if(x<=T_[i][0]){const [a,va]=T_[i-1],[b,vb]=T_[i],k=(x-a)/(b-a); return Array.isArray(va)?va.map((v,j)=>lerp(v,vb[j],k)):lerp(va,vb,k)} return T_[T_.length-1][1] };
export let SKY=null; export const S={t:21.5,el:0,ext:1}; const skT={};
export async function loadSky(){ SKY=await getJSON('sky/sky.json'); await Promise.all(Object.keys(SKY).map(n=>{const t=skT[n]=tex(`sky/${n}.webp`,{srgb:false,mip:false}); t.wrapT=T.ClampToEdgeWrapping; return t.ready})) }
export function setTime(t){ if(!isFinite(t)) t=21.5; S.t=t=((t%24)+24)%24; const lat=40.4*D2,dc=14*D2,H=(t-12.68)*15*D2; const u=Math.sin(lat)*Math.sin(dc)+Math.cos(lat)*Math.cos(dc)*Math.cos(H),e=-Math.cos(dc)*Math.sin(H),n=Math.cos(lat)*Math.sin(dc)-Math.sin(lat)*Math.cos(dc)*Math.cos(H); const el=S.el=Math.asin(u)/D2; S.dir=new V3(e,u,-n); const pm=t>12.68;
  const day=pm?'late':'morning'; let A,B,k; if(el>38){A=B='noon';k=0} else if(el>18){A=day;B='noon';k=sm(18,38,el)} else if(el>4){A='sunset';B=day;k=sm(4,18,el)} else if(el>-6){A='dusk';B='sunset';k=sm(-6,4,el)} else {A='night';B='dusk';k=sm(-15,-6,el)}
  const lum=c=>c[0]*.2126+c[1]*.7152+c[2]*.0722, a=SKY[A],b=SKY[B], skyE=Math.exp(tab([[-18,-3.9],[-12,-3.4],[-8,-2.4],[-4,-1.35],[0,-.45],[4,.25],[10,.92],[20,1.34],[38,1.5]],el)); const na=1/lum(a.E),nb=1/lum(b.E);
  U.skA.value=skT[A]; U.skB.value=skT[B]; U.skP.value.set(a.mx*na*skyE,b.mx*nb*skyE,k,0); const azS=Math.atan2(S.dir.z,S.dir.x)/6.2831853+.5; U.skR.value.set(a.sun[0]-azS,b.sun[0]-azS);
  const mix=(p,q)=>[0,1,2].map(i=>lerp(p[i]*na,q[i]*nb,k)*skyE), E=mix(a.E,b.E), g=lum(E); U.sky.value.set(...E.map(c=>lerp(g,c,.13)/3.0)); const hz=mix(a.hor,b.hor); 
  const sE=tab([[-1,0],[0,.12],[2,.86],[6,2.35],[12,3.75],[25,5.05],[45,5.9]],el), sc=tab([[0,[1,.42,.16]],[4,[1,.56,.27]],[10,[1,.72,.46]],[22,[1,.87,.71]],[45,[1,.94,.86]]],el); S.sunE=sE; U.sunC.value.set(...sc).multiplyScalar(sE); sun.color.setRGB(...sc); sun.intensity=sE; sun.visible=sE>0; U.sunD.value.copy(S.dir).normalize();
  S.night=1-sm(-7,1.5,el); U.night.value=S.night; const hr=t>12?t:t+24; U.lit.value=S.night*(hr<18?0:lerp(.62,.08,sm(22.5,27.5,hr))+.02*(hr>28.5?sm(28.5,30.5,hr)*10:0)); U.lampX.value=S.night; U.emx.value=S.night*1.0;
  S.ext=Math.exp(tab([[-18,1.42],[-12,1.38],[-8,1.12],[-4,.62],[0,.12],[4,-.12],[10,-.38],[20,-.57],[45,-.67]],el)); const hv=new V3(...hz).multiplyScalar(S.ext*.92); S.hz=hz; U.fogC.value.copy(hv); U.fogS.value.set(...sc).multiplyScalar(sE*.10*S.ext*sm(30,2,el)); return S }
export {T,V3,lerp,sm,tab,D2};
