// Həyətdəki əşyaların (skamya, dirək, köşk, ağac, dayanan maşın) toqquşma xəritəsi: 1 piksel = 0,125 m -> public/tex/solid_mask.png
import fs from 'fs'; import {MeshoptDecoder as D} from 'meshoptimizer'; import sharp from 'sharp'; await D.ready;
const J=JSON.parse(fs.readFileSync('../data/site.json')), B=J.bounds, K=8, W=Math.floor((B[2]-B[0])*K)+1, H=Math.floor((B[3]-B[1])*K)+1, m=new Uint8Array(W*H), ST=28, Z0=.34, Z1=1.75;
const dst=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1],a[2]-b[2]);
const put=(x,y)=>{ const u=Math.floor((x-B[0])*K+.5), v=Math.floor((B[3]-y)*K+.5); if(u>=0&&v>=0&&u<W&&v<H) m[v*W+u]=255 };
const FLAT=new Set(['mulch','tactile','asphalt','pavers','paving','bike','grass','pitch_g','pitch_r','rub_t','rub_b','mark_w','mark_y','drain']);
const f=fs.readFileSync('data/m/SITE.mpk'), l=f.readUInt32LE(0), h=JSON.parse(f.subarray(4,4+l)), b=f.subarray(4+l);
for(const e of h.g){ if(FLAT.has(e.m)) continue; const vb=new Uint8Array(e.nv*ST), ib=new Uint32Array(e.ni); D.decodeVertexBuffer(vb,e.nv,ST,b.subarray(e.vo,e.vo+e.vl)); D.decodeIndexBuffer(new Uint8Array(ib.buffer),e.ni,4,b.subarray(e.io,e.io+e.il)); const d=new DataView(vb.buffer), P=i=>[0,1,2].map(c=>h.lo[c]+d.getUint16(i*ST+c*2,true)/65535*h.ext[c]);
  for(let t=0;t<e.ni;t+=3){ const a=P(ib[t]),q=P(ib[t+1]),r=P(ib[t+2]); if(Math.max(a[2],q[2],r[2])<Z0||Math.min(a[2],q[2],r[2])>Z1) continue; const n=Math.max(1,Math.ceil(Math.max(dst(a,q),dst(a,r),dst(q,r))/.05)); for(let i=0;i<=n;i++) for(let j=0;j<=n-i;j++){ const u=i/n,v=j/n,z=a[2]+(q[2]-a[2])*u+(r[2]-a[2])*v; if(z>=Z0&&z<=Z1) put(a[0]+(q[0]-a[0])*u+(r[0]-a[0])*v,a[1]+(q[1]-a[1])*u+(r[1]-a[1])*v) } } }
const area=(x,y,R,ok)=>{ for(let a=-R;a<=R;a+=.05) for(let c=-R;c<=R;c+=.05) if(ok(a,c)) put(x+a,y+c) };
for(const [x,y,k,s] of J.trees){ const r=k===3?.55*s+.05:k===1?.30*s+.05:.20*s+.05; area(x,y,r,(a,c)=>a*a+c*c<=r*r) }
for(const [x,y,,a] of J.cars){ const c=Math.cos(a),s=Math.sin(a); area(x,y,2.6,(p,q)=>Math.abs(p*c+q*s)<2.3&&Math.abs(-p*s+q*c)<.93) }
await sharp(m,{raw:{width:W,height:H,channels:1}}).png({palette:true,colours:2,compressionLevel:9}).toFile('public/tex/solid_mask.png'); console.log('solid',W,H,'dolu',m.reduce((a,x)=>a+(x>0),0),'KB',fs.statSync('public/tex/solid_mask.png').size/1024|0);
