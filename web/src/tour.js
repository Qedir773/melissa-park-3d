// Avtomatik tur: kamera özü gedir: həyət -> foye -> lift -> dəhliz -> mənzilin hər otağı. İstifadəçi müdaxilə edəndə dayanır, sonra davam edir
import {camera,sm} from './core.js';
import {SL} from './world.js';
import {LX,LY,TYPES,toF,loadHQ} from './interior.js';
import {N,P,L,hit,freeDist,solids,enterFloor,callLift,goFloor,doorOf,headOf} from './nav.js';
const cl=(x,a,b)=>Math.min(b,Math.max(a,x)), wrap=a=>Math.atan2(Math.sin(a),Math.cos(a));
export const TR={on:false,pause:false,i:0,n:0,u:null,fl:9,cb:()=>{},end:()=>{},fade:f=>f()};
let steps=[],gen=null,skip=false,yv=0,pv=0;
// ---------- yol axtarışı: (x0,y0)-dan bütün xanalara məsafə, geniş yerlərə üstünlük
// eyni yerdən təkrar soruşulanda sonuncu nəticə qaytarılır
const C=.12; let last=null; function field(x0,y0,box){ const l=last; if(l&&l.sp===P.space&&Math.hypot(l.x-x0,l.y-y0)<.1&&l.box.every((v,i)=>v===box[i])) return l.f; const f=search(x0,y0,box); last={sp:P.space,x:x0,y:y0,box,f}; return f }
function search(x0,y0,box){ const cr=P.space==='unit'?.21:.26, [bx,by,ex,ey]=box,w=Math.ceil((ex-bx)/C)+1,h=Math.ceil((ey-by)/C)+1,D=new Float64Array(w*h).fill(1e9),F=new Int32Array(w*h).fill(-1),K=new Float32Array(w*h); // K: 0 yoxlanmayıb, -1 dolu, >0 keçid qiyməti
  const cost=i=>{ if(K[i]) return K[i]; const x=bx+(i%w)*C,y=by+(i/w|0)*C; const d=freeDist(x,y,.5); return K[i]=d<cr?-1:1+(d<.36?1.6:0)+(d<.5?.8:0) };
  const Q=[],up=(d,i)=>{ let c=Q.length; Q.push([d,i]); while(c){ const p=(c-1)>>1; if(Q[p][0]<=d) break; Q[c]=Q[p]; c=p } Q[c]=[d,i] }, pop=()=>{ const r=Q[0],e=Q.pop(); if(Q.length){ let c=0; for(;;){ let k=c*2+1; if(k>=Q.length) break; if(k+1<Q.length&&Q[k+1][0]<Q[k][0]) k++; if(Q[k][0]>=e[0]) break; Q[c]=Q[k]; c=k } Q[c]=e } return r };
  let s=-1,sd=1e9; const i0=Math.round((x0-bx)/C),j0=Math.round((y0-by)/C); for(let j=j0-5;j<=j0+5;j++) for(let i=i0-5;i<=i0+5;i++){ if(i<0||j<0||i>=w||j>=h) continue; const d=Math.hypot(i-i0,j-j0); if(d<sd&&cost(j*w+i)>0){sd=d;s=j*w+i} } if(s<0) return null; D[s]=0; up(0,s);
  while(Q.length){ const [d,i]=pop(); if(d>D[i]) continue; const x=i%w,y=i/w|0; for(let a=-1;a<=1;a++) for(let b=-1;b<=1;b++){ if(!a&&!b) continue; const X=x+a,Y=y+b; if(X<0||Y<0||X>=w||Y>=h) continue; const k=Y*w+X,c=cost(k); if(c<0||a&&b&&(cost(y*w+X)<0||cost(Y*w+x)<0)) continue; const n=d+C*(a&&b?1.414:1)*c; if(n<D[k]){ D[k]=n; F[k]=i; up(n,k) } } }
  const at=(x,y)=>{ const i=Math.round((x-bx)/C),j=Math.round((y-by)/C); return i<0||j<0||i>=w||j>=h?-1:j*w+i };
  return {w,h,D,xy:i=>[bx+(i%w)*C,by+(i/w|0)*C],near(x,y,r=.8){ let b=-1,bd=1e9; for(let a=-r;a<=r;a+=C) for(let c=-r;c<=r;c+=C){ const i=at(x+a,y+c),d=Math.hypot(a,c); if(i>=0&&D[i]<1e9&&d<bd){bd=d;b=i} } return b },
    path(i){ const p=[]; for(;i>=0;i=F[i]) p.push(this.xy(i)); p.reverse(); return smooth(p) } } }
const clear=(a,b)=>{ const d=Math.hypot(b[0]-a[0],b[1]-a[1]),n=Math.ceil(d/.09); for(let i=1;i<n;i++) if(hit(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n,P.space==='unit'?.27:.33)) return false; return true };
function smooth(p){ if(p.length<3) return p; const o=[p[0]]; let i=0; while(i<p.length-1){ let j=Math.min(p.length-1,i+45); while(j>i+1&&!clear(p[i],p[j])) j--; o.push(p[j]); i=j }
  // bərabər addımlı nöqtələr, künclər yumrulanır
  let q=[]; for(let i=0;i<o.length-1;i++){ const a=o[i],b=o[i+1],n=Math.max(1,Math.round(Math.hypot(b[0]-a[0],b[1]-a[1])/.15)); for(let k=0;k<n;k++) q.push([a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n]) } q.push(o[o.length-1]); for(let r=0;r<4;r++) q=q.map((c,i)=>i&&i<q.length-1?[(q[i-1][0]+2*c[0]+q[i+1][0])/4,(q[i-1][1]+2*c[1]+q[i+1][1])/4]:c); return q }
// ---------- kamera: yumşaq dönüş (sürət və təcil məhduddur)
function aim(dt,yaw,pitch,mx=1.05){ const e=wrap(yaw-P.yaw),v=cl(e*2.1,-mx,mx); yv+=cl(v-yv,-dt*2.4,dt*2.4); P.yaw+=yv*dt; const w=cl((pitch-P.pitch)*1.8,-.5,.5); pv+=cl(w-pv,-dt*1.4,dt*1.4); P.pitch+=pv*dt; return Math.abs(e) }
const dirYaw=(x,y)=>Math.atan2(-(x-P.X),y-P.Y);
function stand(){ N.auto.vx=N.auto.vy=0 }
// ---------- hərəkət addımları (hər kadr yield)
function* look(yaw,pitch,t,mx){ let k=0; while(k<t){ const dt=yield; k+=dt; stand(); aim(dt,yaw,pitch,mx) } }
function* pan(a,b,pitch,t){ let k=0; while(k<9){ const dt=yield; k+=dt; stand(); if(aim(dt,a,pitch,1.2)<.12) break } k=0; while(k<t){ const dt=yield; k+=dt; stand(); const q=sm(0,1,k/t); TR.k=q; aim(dt,a+wrap(b-a)*q,pitch,1.2) } }
// plan: hər dəfə cari yerdən yol qurur; dayanıb başqa yerə gedilibsə yenidən qurulur
function* go(plan,vmax=1.05,{pitch=-.06,face=null,stop=.12}={}){ let p=plan(),i=0,stuck=0,best=1e9,v=0; if(!p||!p.length) return false; for(;;){ const dt=yield; let bd=1e9,b=i; for(let k=Math.max(0,i-6);k<Math.min(p.length,i+30);k++){ const d=Math.hypot(p[k][0]-P.X,p[k][1]-P.Y); if(d<bd){bd=d;b=k} } if(bd>.9){ p=plan(); i=0; best=1e9; if(!p||!p.length) return false; continue } i=b;
    const rest=(p.length-1-i)*.15+bd,E=p[p.length-1],de=Math.hypot(E[0]-P.X,E[1]-P.Y); if(de<stop||i>=p.length-1&&de<.3) { stand(); return true } const t=p[Math.min(p.length-1,i+3)],q=p[Math.min(p.length-1,i+9)],dx=t[0]-P.X,dy=t[1]-P.Y,l=Math.hypot(dx,dy)||1; const near=face!==null&&rest<1.5; const e=aim(dt,near?face:rest>.35?dirYaw(q[0],q[1]):P.yaw,pitch); const w=near?1:cl(Math.cos(e)*1.1,.12,1); const tv=Math.min(vmax*w,Math.sqrt(2*.9*Math.max(.02,rest))); v+=cl(tv-v,-dt*2.2,dt*1.3); N.auto.vx=dx/l*v; N.auto.vy=dy/l*v;
    if(rest<best-.05){ best=rest; stuck=0 } else if((stuck+=dt)>7) return false } }
function* until(f,t=20,each){ let k=0; while(!f()){ const dt=yield; stand(); each?.(dt); if((k+=dt)>t) return false } return true }
// ---------- mərhələlər
const unitBox=u=>{ let a=1e9,b=1e9,c=-1e9,d=-1e9; for(const r of headOf(u.t).rooms){ const p=toF(u,r[1],r[2]),q=toF(u,r[3],r[4]); a=Math.min(a,p[0],q[0]);b=Math.min(b,p[1],q[1]);c=Math.max(c,p[0],q[0]);d=Math.max(d,p[1],q[1]) } return [a,b,c,d] };
const rectOf=(u,r)=>{ const p=toF(u,r[1],r[2]),q=toF(u,r[3],r[4]); return [Math.min(p[0],q[0]),Math.min(p[1],q[1]),Math.max(p[0],q[0]),Math.max(p[1],q[1])] };
const to=(x,y,box,r)=>()=>{ const f=field(P.X,P.Y,box),i=f?f.near(x,y,r):-1; return i<0?null:f.path(i) };
function* yard(){ const o=TR.u.e*SL,way=to(o+11.7,-1.2,[o+6,-17,o+18,0]); way(); /* kamera tərpənməzdən əvvəl hesabla */ yield* look(.62,.30,1.6,.7); yield* pan(.62,-.45,.26,4.2); yield* look(0,.06,.9); yield* go(way,1.75,{pitch:.02,face:0}); yield* go(to(o+11.9,2.2,[o+6.9,-2.2,o+18.3,14.5]),1.4,{pitch:.02}) }
function* foyer(){ const o=TR.u.e*SL,B=[o+6.9,-1.4,o+18.3,14.5]; if(P.space==='out'){ P.X=o+11.7; P.Y=1.6; P.yaw=0 } yield* go(to(o+12.6,3.6,B),1.1,{pitch:-.02}); yield* pan(1.15,-.5,-.03,5); yield* go(to(o+LX-1.15,LY[1],B),1.25,{face:-Math.PI/2,pitch:0}) }
function* ride(){ const o=TR.u.e*SL,B=[o+6.9,-1.4,o+18.3,14.5],n=TR.fl,x=o+LX,y=LY[1]; if(P.space!=='foy'||P.floor!==1){ if(P.floor===n&&P.space!=='out') return yield* hallway(); return } yield* go(to(x-1.15,y,B),1.25,{face:-Math.PI/2,pitch:0}); yield* until(()=>L.st==='idle'&&L.open<.05,12); callLift(1); yield* until(()=>L.st==='open'&&L.open>.93&&L.j===1,14,dt=>aim(dt,-Math.PI/2,0)); yield* go(()=>line(P.X,P.Y,x+.92,y),.85,{face:-Math.PI/2,pitch:0,stop:.08}); yield* until(()=>P.inL,3); if(!P.inL) return; goFloor(n); yield* until(()=>L.st==='open'&&L.to===n&&P.floor===n&&L.open>.93,24,dt=>aim(dt,Math.PI/2,.02,1.3)); yield* go(()=>line(P.X,P.Y,x-.85,y),.9,{pitch:0}); yield* hallway() }
const line=(a,b,c,d)=>{ const n=Math.max(1,Math.round(Math.hypot(c-a,d-b)/.15)); return Array.from({length:n+1},(_,i)=>[a+(c-a)*i/n,b+(d-b)*i/n]) };
function* hallway(){ const u=TR.u,o=u.e*SL,b=unitBox(u),d=doorOf(u,headOf(u.t)).p,B=[Math.min(b[0],o+6.8)-.2,Math.min(b[1],6.5)-.2,Math.max(b[2],o+20.7)+.2,Math.max(b[3],14.6)+.2]; const en=headOf(u.t).entry,e=toF(u,en[0],en[1]); yield* go(to(...e,B),1.15,{pitch:-.02}) }
// otaqda ən geniş mənzərə açılan nöqtə və istiqamət: şüalar divara qədər, yaxın divar baxışı pisləşdirir
function shot(u,r,f,st=3){ const [a,b,c,d]=rectOf(u,r),wc=r[0]==='wc',m=st===1?.2:wc?.32:Math.min(.55,(c-a)*.2,(d-b)*.2); let best=null; const tall=solids().filter(q=>{ const X=q[2]-q[0],Y=q[3]-q[1],z=Math.min(X,Y); return q[0]<c+.1&&q[2]>a-.1&&q[1]<d+.1&&q[3]>b-.1&&(z<=.2||z>.5&&z<.7&&Math.max(X,Y)>1.2) }); // divar və şkaflar
  if(r[0]==='kitchen'&&Math.min(c-a,d-b)<2.3){ // kiçik, açıq mətbəx: içindən yox, 2-3 metr kənardan, qarşısı kəsilməyən yerdən
    const X=(a+c)/2,Y=(b+d)/2,W=solids().filter(q=>Math.min(q[2]-q[0],q[3]-q[1])<=.2); for(let i=0;i<f.D.length;i+=2){ if(f.D[i]>1e8) continue; const [x,y]=f.xy(i),l=Math.hypot(X-x,Y-y); if(l<1.7||l>3.4||hit(x,y,.3)) continue; const m=Math.ceil(l/.05); let ok=true; for(let k=1;k<m&&ok;k++){ const px=x+(X-x)*k/m,py=y+(Y-y)*k/m; ok=!W.some(q=>px>q[0]&&px<q[2]&&py>q[1]&&py<q[3]) } if(!ok) continue; const s=-Math.abs(l-2.5)-f.D[i]*.03; if(!best||s>best.s) best={s,i,x,y,yaw:Math.atan2(-(X-x),Y-y)} } if(best) return best }
  for(let i=0;i<f.D.length;i++){ if(f.D[i]>1e8||(i%f.w)%st||(i/f.w|0)%st) continue; const [x,y]=f.xy(i); if(x<a+m||x>c-m||y<b+m||y>d-m) continue; const e=[]; for(let k=0;k<40;k++){ const t=k*Math.PI/20,ix=1/(-Math.sin(t)||1e-9),iy=1/(Math.cos(t)||1e-9); let l=Math.min(6.5,((ix>0?c:a)-x)*ix,((iy>0?d:b)-y)*iy); for(const q of tall){ const t0=(q[0]-x)*ix,t1=(q[2]-x)*ix,t2=(q[1]-y)*iy,t3=(q[3]-y)*iy,n=Math.max(Math.min(t0,t1),Math.min(t2,t3)); if(n>0&&n<l&&n<=Math.min(Math.max(t0,t1),Math.max(t2,t3))) l=n } e.push(Math.sqrt(l)) }
    for(let k=0;k<40;k++){ let s=0; for(let j=-6;j<=6;j++) s+=e[(k+j+40)%40]; s=s/13-f.D[i]*.012-(hit(x,y,.36)?.12:0); if(!best||s>best.s) best={s,i,x,y,yaw:k*Math.PI/20} } } return best||st===1?best:shot(u,r,f,1) }
function* room(i){ const u=TR.u,h=headOf(u.t),r=h.rooms[i],b=unitBox(u),B=[b[0]-.2,b[1]-.2,b[2]+.2,b[3]+.2],bal=r[0]==='balcony'; let s=null; const ok=yield* go(()=>{ const f=field(P.X,P.Y,B); s=f&&shot(u,r,f); return s?f.path(s.i):null },1.05,{pitch:-.08}); if(!ok||!s) return;
  if(bal){ const c=toF(u,(r[1]+r[3])/2,(r[2]+r[4])/2),q=u.sy*(r[2]<1?-1:1)>0?0:Math.PI; yield* pan(q+.5,q-.5,-.10,6) } else { const w=r[0]==='wc'?.3:camera.aspect<1?.62:.42,a=s.yaw-w,e=s.yaw+w; yield* (Math.abs(wrap(a-P.yaw))<Math.abs(wrap(e-P.yaw))?pan(a,e,-.12,5):pan(e,a,-.12,5)) } }
// otaqların ardıcıllığı: ən yaxın növbəti otaq, eyvan sonda
function* rooms(){ const u=TR.u; if(P.unit!==u||P.floor!==TR.fl) { let done=false; TR.fade(async()=>{ await enterFloor(u.e,TR.fl,u); }).finally(()=>{done=true}); yield* until(()=>done,40) } const h=headOf(u.t),b=unitBox(u),B=[b[0]-.2,b[1]-.2,b[2]+.2,b[3]+.2]; let wc=0; const left=h.rooms.map((r,i)=>i).filter(i=>h.rooms[i][0]!=='hall'&&!(h.rooms[i][0]==='wc'&&wc++)); 
  while(left.length){ const f=field(P.X,P.Y,B); let bi=0,bd=1e9; if(f) left.forEach((i,k)=>{ const s=shot(u,h.rooms[i],f),d=s?f.D[s.i]+(h.rooms[i][0]==='balcony'?1e3:0):1e6; if(d<bd){bd=d;bi=k} }); const i=left.splice(bi,1)[0]; if(bd<1e6) yield* one(room(i)); TR.i++; TR.cb() } }
// bir otağı keçmək üçün "Növbəti"
function* one(g){ let r=g.next(); while(!r.done){ if(skip){ skip=false; return } const dt=yield; r=g.next(dt) } }
export function tourStart(u,fl){ TR.on=true; TR.pause=false; TR.u=u; TR.fl=fl; TR.i=0; last=null; skip=false; yv=pv=0; const h=headOf(u.t); let wc=0; TR.n=3+h.rooms.filter(r=>r[0]!=='hall'&&!(r[0]==='wc'&&wc++)).length; loadHQ('E').catch(()=>{}); loadHQ('X').catch(()=>{}); loadHQ(u.t).catch(()=>{}); const inside=P.space==='unit'&&P.unit===u&&P.floor===fl; if(inside) TR.i=3; steps=inside?[rooms]:[yard,foyer,ride,rooms]; gen=(function*(){ for(const s of steps){ if(s===rooms) yield* rooms(); else { yield* one(s()); TR.i++; TR.cb() } } })(); N.auto={vx:0,vy:0,u}; gen.next(); TR.cb() }
export function tourStop(){ if(!TR.on) return; TR.on=false; gen=null; N.auto=null; TR.cb() }
export function tourPause(v=!TR.pause){ if(!TR.on||TR.pause===v) return; TR.pause=v; yv=pv=0; N.auto=v?null:{vx:0,vy:0,u:TR.u}; TR.cb() }
export function tourNext(){ if(!TR.on) return; if(TR.pause) tourPause(false); skip=true }
export function tourStep(dt){ if(!TR.on||TR.pause||N.mode!=='walk') return; const r=gen.next(dt); if(r.done){ tourStop(); TR.end() } }
