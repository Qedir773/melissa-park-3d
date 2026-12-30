// xam -> meshopt sıxılmış .mpk (HQ + LOD)
import fs from 'fs'; import {MeshoptEncoder as E,MeshoptSimplifier as S} from 'meshoptimizer';
await E.ready; await S.ready; const [,,RAW,OUT,...KS]=process.argv; const ST=28;
const LODK=new Set(['A','B','C','S','E']), FL=new Set(['floor_wood','marble_floor','bath_brown','bath_grey','bath_floor_b','bath_floor_g']);
const pad=b=>{const r=(4-b.length%4)%4; return r?Buffer.concat([b,Buffer.alloc(r)]):b};
function enc(v,nv,idx){ // v Uint8Array
  let i=new Uint32Array(idx); const [remap,un]=E.reorderMesh(i,true,true); const o=new Uint8Array(un*ST);
  for(let a=0;a<nv;a++){const b=remap[a]; if(b!==0xffffffff) o.set(v.subarray(a*ST,a*ST+ST),b*ST)}
  return {nv:un,ni:i.length,vb:Buffer.from(E.encodeVertexBuffer(o,un,ST)),ib:Buffer.from(E.encodeIndexBuffer(new Uint8Array(i.buffer,i.byteOffset,i.byteLength),i.length,4)),v:o,i};
}
for(const k of KS){ const f=`${RAW}/${k}.json`; if(!fs.existsSync(f)) continue; const J=JSON.parse(fs.readFileSync(f)), R=fs.readFileSync(`${RAW}/${k}.bin`); const parts=[]; let off=0; const put=b=>{b=pad(b); parts.push(b); const o=off; off+=b.length; return o};
  const g=[]; const lod=[]; let T=0;
  for(const e of J.g){ const v=new Uint8Array(R.subarray(e.vo,e.vo+e.nv*ST)), idx=new Uint32Array(R.buffer.slice(R.byteOffset+e.io,R.byteOffset+e.io+e.ni*4)); let id=idx; const sr=k==='CAR'?.42:k==='SEC'&&e.m.startsWith('ph_')&&e.ni>900?.13:0; if(sr){ const ps=new Float32Array(e.nv*3),dv=new DataView(v.buffer); for(let a=0;a<e.nv;a++) for(let c=0;c<3;c++) ps[a*3+c]=dv.getUint16(a*ST+c*2,true)/65535*J.ext[c]; const [ni]=S.simplify(idx,ps,3,Math.min(idx.length,Math.floor(idx.length*sr/3)*3),k==='CAR'?.012:.025,['ErrorAbsolute']); if(ni.length) id=ni }
    const q=enc(v,e.nv,id); T+=q.ni/3;
    g.push({m:e.m,a:e.a,c:e.c,p:e.p,r:e.r,u0:e.u0,us:e.us,nv:q.nv,ni:q.ni,vo:put(q.vb),vl:q.vb.length,io:put(q.ib),il:q.ib.length});
    if(LODK.has(k)&&!e.c&&!['glass','glass_bal','glass_sh','frost','tulle'].includes(e.m)&&!FL.has(e.m)) lod.push([e,q]);
  }
  let L=null; if(lod.length){ // birləşdirilmiş sadə model: uv0 yerinə rəng (sqrt, 8bit)
    const VV=[],II=[]; let base=0;
    for(const [e,q] of lod){ const pos=new Float32Array(q.nv*3), dv=new DataView(q.v.buffer); for(let a=0;a<q.nv;a++) for(let c=0;c<3;c++) pos[a*3+c]=dv.getUint16(a*ST+c*2,true)/65535*J.ext[c];
      const cut=e.m=='cut', tgt=Math.min(q.ni,Math.max(36,Math.floor(q.ni*(e.m.startsWith('ph_')?.1:.14)/3)*3)); const [ni]=cut?[q.i]:S.simplify(q.i,pos,3,tgt,.02,['ErrorAbsolute']); if(!ni.length) continue;
      // çox kiçik üçbucaqları at
      const map=new Map(), nn=[]; for(const a of ni){ let b=map.get(a); if(b===undefined){b=map.size; map.set(a,b)} nn.push(b+base)}
      const o=new Uint8Array(map.size*ST); for(const [a,b] of map){ o.set(q.v.subarray(a*ST,a*ST+ST),b*ST); const c=e.a.map(x=>Math.round(Math.sqrt(Math.min(1,Math.max(0,x)))*255)); o[b*ST+12]=c[0]; o[b*ST+13]=c[1]; o[b*ST+14]=c[2]; o[b*ST+15]=cut?0:255 }
      VV.push(o); II.push(nn); base+=map.size; }
    const v=new Uint8Array(base*ST); let p=0; for(const o of VV){v.set(o,p); p+=o.length} const q=enc(v,base,II.flat()); L={nv:q.nv,ni:q.ni,vo:put(q.vb),vl:q.vb.length,io:put(q.ib),il:q.ib.length}; }
  const h={k,lo:J.lo,ext:J.ext,mx:J.mx,g,lod:L,mir:J.mir,rooms:J.info.rooms,entry:J.info.entry,door:J.info.door,planar:J.info.planar,fx:J.info.fx,col:J.col,H:J.H,xwin:J.xwin,wins:J.wins}; let hj=Buffer.from(JSON.stringify(h)); hj=Buffer.concat([hj,Buffer.alloc((4-hj.length%4)%4,32)]); const l=Buffer.alloc(4); l.writeUInt32LE(hj.length);
  fs.writeFileSync(`${OUT}/${k}.mpk`,Buffer.concat([l,hj,...parts])); console.log(k,'tri',T,'lod',L?L.ni/3:0,'KB',Math.round((off+hj.length)/1024)); }

const ph={}; for(const f of fs.readdirSync(RAW)) if(f.startsWith('ph_')) Object.assign(ph,JSON.parse(fs.readFileSync(`${RAW}/${f}`))); if(Object.keys(ph).length) fs.writeFileSync(`${OUT}/../ph.json`,JSON.stringify(ph));
