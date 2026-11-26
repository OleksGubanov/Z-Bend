// Audit17: numerical geometry research only, no Blender/GN implementation.
// Run: node docs/research/triangulation_pair_oracle.mjs
const C={};const inc=(k,n=1)=>C[k]=(C[k]||0)+n;
function check(x,m){if(!x)throw Error(m)}
let seed=20261128;function U(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
const ri=(a,b)=>a+Math.floor(U()*(b-a+1));
const dist2=(a,b)=>a.reduce((s,v,i)=>s+(v-b[i])**2,0);
const sub=(a,b)=>a.map((v,i)=>v-b[i]);
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
const refl=p=>[-p[0],p[1],p[2]];
const rot=(a,k)=>a.slice(k).concat(a.slice(0,k));
const mean=a=>a[0].map((_,i)=>a.reduce((s,v)=>s+v[i],0)/a.length);
function shuffle(a){a=[...a];for(let i=a.length-1;i>0;i--){let j=ri(0,i);[a[i],a[j]]=[a[j],a[i]]}return a}
const eps=1e-5; // research only; not R26/EPS or accepted tolerance.
function matches(a,b,e){
 const n=a.s.length;if(n!==b.s.length)return [];
 let shifts=[];
 for(let k=0;k<n;k++){
   if(a.s.every((v,i)=>dist2(refl(v),b.s[(k-i+n)%n])<=e*e &&
                    dist2(refl(a.f[i]),b.f[(k-i+n)%n])<=e*e))shifts.push(k);
 }
 return shifts;
}
function pairs(faces,e,fast){
 // Mean of source vertices is necessary coarse filter in each coordinate:
 // norm(mean error)<=e if all corner distances <=e.
 let buckets=new Map();
 faces.forEach((f,i)=>{let n=f.s.length;if(!buckets.has(n))buckets.set(n,[]);buckets.get(n).push({i,x:mean(f.s)[0]})});
 for(let rows of buckets.values())rows.sort((a,b)=>a.x-b.x);
 function lower(rows,x){let lo=0,hi=rows.length;while(lo<hi){let m=(lo+hi)>>1;if(rows[m].x<x)lo=m+1;else hi=m}return lo}
 let hits=faces.map((a,i)=>{
    let rows=buckets.get(a.s.length);
    // use conservative roundoff guard for this finite test scale; not GN constant.
    let center=-mean(a.s)[0],pad=e+1e-12*(1+Math.abs(center));
    let start=fast?lower(rows,center-pad):0,end=fast?lower(rows,center+pad+1e-12*(1+Math.abs(center))):rows.length;
    let out=[];
    for(let j=start;j<end;j++){inc(fast?'broadphase_checks':'exhaustive_checks');let b=faces[rows[j].i];for(let k of matches(a,b,e))out.push([rows[j].i,k])}
    return out;
 });
 return hits.map((h,i)=>{if(h.length!==1)return null;let [j,k]=h[0];let v=hits[j];return v.length===1&&v[0][0]===i&&v[0][1]===k?[j,k]:null});
}
function pairTrial(){
 for(let i=0;i<1000;i++){
  let faces=[],expected=new Map();
  for(let j=0;j<ri(5,13);j++){
    const x=2+j*2+U(),y=U()*10,z=U(),n=ri(3,9);
    let s=Array.from({length:n},(_,k)=>[x+.45*Math.cos(k*2*Math.PI/n),y+.45*Math.sin(k*2*Math.PI/n),z]);
    let f=s.map(v=>[v[0]*1.25,v[1]+v[0]**2/100,v[2]+Math.abs(v[0])/10]);
    let A={id:'a'+j,s,f};
    let B={id:'b'+j,s:s.map(refl).reverse(),f:f.map(refl).reverse()};
    let mode=ri(0,5);
    const jitter=p=>p.map(v=>v+(U()-.5)*eps*.25);
    if(mode===0){B.f=B.f.map(v=>[v[0],v[1]+eps*3,v[2]])}
    if(mode===1){faces.push({...B,id:'dup'+j})}
    if(mode===2){B.f=rot(B.f,1)}
    if(mode>=3){B.s=B.s.map(jitter);B.f=B.f.map(jitter);expected.set(A.id,B.id);expected.set(B.id,A.id)}
    faces.push(A,B);
  }
  // Invariant central rectangle, plus near-but-not-matched duplicate cycles.
  faces.push({id:'center',s:[[-1,0,0],[1,0,0],[1,1,0],[-1,1,0]],f:[[-1,0,2],[1,0,2],[1,1,2],[-1,1,2]]});
  expected.set('center','center');
  faces=shuffle(faces.map(a=>{let k=ri(0,a.s.length-1);return {...a,s:rot(a.s,k),f:rot(a.f,k)}}));
  const a=pairs(faces,eps,true),b=pairs(faces,eps,false);
  check(JSON.stringify(a)===JSON.stringify(b),'broadphase mismatch');
  faces.forEach((f,j)=>check((a[j]?faces[a[j][0]].id:null)===(expected.get(f.id)||null),'incorrect pairing'));
  inc('pair_fixtures');inc('faces',faces.length);inc('matched_faces',a.filter(Boolean).length);
 }
 // Multiple valid shifts on a degenerate clustered cycle must be ambiguous.
 let f={id:'tiny',s:[[0,0,0],[eps/4,0,0],[eps/4,eps/4,0],[0,eps/4,0]],f:[[0,0,0],[eps/4,0,0],[eps/4,eps/4,0],[0,eps/4,0]]};
 check(pairs([f],eps,true)[0]===null,'ambiguous shifts accepted');
}
// Numerical predicates use deliberately non-degenerate rational/radial fixtures;
// tolerances below are test values only, not decisions for target float32.
const tiny=1e-10;
const turn=(a,b,c)=>(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);
const on=(a,b,c)=>Math.abs(turn(a,b,c))<=tiny&&c[0]>=Math.min(a[0],b[0])-tiny&&c[0]<=Math.max(a[0],b[0])+tiny&&c[1]>=Math.min(a[1],b[1])-tiny&&c[1]<=Math.max(a[1],b[1])+tiny;
function intersects(a,b,c,d){
 let u=turn(a,b,c),v=turn(a,b,d),w=turn(c,d,a),x=turn(c,d,b);
 return (u*v<0&&w*x<0)||on(a,b,c)||on(a,b,d)||on(c,d,a)||on(c,d,b)
}
function contains(poly,p){
 let inside=false;
 for(let i=0,j=poly.length-1;i<poly.length;j=i++){
  let a=poly[i],b=poly[j];if(on(a,b,p))return false;
  if((a[1]>p[1])!==(b[1]>p[1])&&p[0]<(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0])inside=!inside
 }
 return inside
}
function projection(P){
 const n=P.length;let N=[0,0,0];
 for(let i=0;i<n;i++){let v=cross(P[i],P[(i+1)%n]);N=N.map((x,j)=>x+v[j])}
 let ax=[0,1,2].sort((a,b)=>Math.abs(N[b])-Math.abs(N[a]))[0];
 if(Math.abs(N[ax])<tiny)return null;
 let Q=P.map(p=>[p[(ax+1)%3],p[(ax+2)%3]]);
 // preserve orientation in the local boundary order on BOTH faces.
 if(N[ax]<0)Q=Q.map(([x,y])=>[x,-y]);
 for(let i=0;i<n;i++){
   if(dist2(Q[i],Q[(i+1)%n])<=tiny*tiny)return null;
   for(let j=i+1;j<n;j++){
    if(j===i+1||(i===0&&j===n-1))continue;
    if(intersects(Q[i],Q[(i+1)%n],Q[j],Q[(j+1)%n]))return null;
   }
 }
 return Q;
}
const edge=(i,j,n)=>Math.abs(i-j)===1||Math.abs(i-j)===n-1;
function diagonals(P){
 const n=P.length;
 return Array.from({length:n},(_,i)=>Array.from({length:n},(_,j)=>{
   if(i===j)return false;if(edge(i,j,n))return true;
   for(let k=0;k<n;k++){
    let l=(k+1)%n;
    if(k===i||k===j||l===i||l===j)continue;
    if(intersects(P[i],P[j],P[k],P[l]))return false
   }
   return contains(P,P[i].map((v,k)=>(v+P[j][k])/2))
 }))
}
function quality(P,i,j,k){
 const a=sub(P[j],P[i]),b=sub(P[k],P[i]),c=sub(P[k],P[j]),u=cross(a,b);
 const s=dot(a,a)+dot(b,b)+dot(c,c);
 return s>0?dot(u,u)/(s*s):0
}
function solve(P,Q){
 const a=projection(P),b=projection(Q);if(!a||!b)return null;
 const n=P.length,da=diagonals(a),db=diagonals(b);
 const valid=(i,j,k)=>da[i][j]&&da[j][k]&&da[i][k]&&db[i][j]&&db[j][k]&&db[i][k]&&turn(a[i],a[j],a[k])>tiny&&turn(b[i],b[j],b[k])>tiny;
 const score=(i,j,k)=>Math.min(quality(P,i,j,k),quality(Q,i,j,k));
 const D=Array.from({length:n},()=>Array(n).fill(null));
 for(let i=0;i<n-1;i++)D[i][i+1]={score:Infinity,tris:[]};
 for(let len=2;len<n;len++)for(let i=0;i+len<n;i++){
  let j=i+len;
  for(let k=i+1;k<j;k++){
   if(!valid(i,k,j)||!D[i][k]||!D[k][j])continue;
   let s=Math.min(score(i,k,j),D[i][k].score,D[k][j].score);
   if(!D[i][j]||s>D[i][j].score)D[i][j]={score:s,tris:[...D[i][k].tris,...D[k][j].tris,[i,k,j]]}
  }
 }
 // Independent exhaustive combinatorial triangulations; for validation do not reuse
 // diagonal table: orientation + projected signed area sum and simple boundary
 // for a combinatorial triangulation give orientation-preserving coverage.
 const checkT=(T,p)=>{
  const area=p.reduce((s,v,i)=>s+v[0]*p[(i+1)%n][1]-v[1]*p[(i+1)%n][0],0);
  let areas=T.map(([i,j,k])=>turn(p[i],p[j],p[k]));
  return areas.every(v=>v>tiny)&&Math.abs(areas.reduce((a,b)=>a+b,0)-area)<1e-7*Math.max(1,Math.abs(area))
 };
 let best=-1,count=0;for(let T of all(0,n-1)){
   inc('exhaustive_triangulations');
   if(!checkT(T,a)||!checkT(T,b))continue;
   count++;best=Math.max(best,Math.min(...T.map(t=>score(...t))))
 }
 const ans=D[0][n-1];check((ans!==null)===(count>0),'DP existence');
 if(ans){
  check(checkT(ans.tris,a)&&checkT(ans.tris,b),'invalid DP');
  check(Math.abs(ans.score-best)<1e-12,'DP quality');
  check(ans.tris.length===n-2,'triangle count');
  inc('common_valid');if(n===4)inc('quad_valid');
 }else inc('no_common_valid');
 return {ans,count}
}
const cache=new Map();
function all(i,j){
 const key=i+','+j;if(cache.has(key))return cache.get(key);
 if(j-i<2)return [[]];const out=[];
 for(let k=i+1;k<j;k++)for(let a of all(i,k))for(let b of all(k,j))out.push([...a,...b,[i,k,j]]);
 cache.set(key,out);return out
}
function triangulationTrial(){
 for(let i=0;i<1200;i++){
  let n=3+i%7;
  let radii=Array.from({length:n},()=>.15+U()*1.85);
  let P=radii.map((r,k)=>[r*Math.cos(2*Math.PI*k/n),r*Math.sin(2*Math.PI*k/n),i%3===0?0:(U()-.5)*.2]);
  // Mirror exactly (same aligned corner order), or independently warped cycle
  // deliberately tests validity intersection, not a claim of real symmetry.
  let Q=i%4===0?radii.map((r,k)=>{let t=2*Math.PI*k/n,rr=.15+U()*1.85;return [-rr*Math.cos(t),rr*Math.sin(t),(U()-.5)*.2]}):P.map(refl);
  const a=projection(P),b=projection(Q);if(!a||!b){inc('projection_rejected');continue}
  let r=solve(P,Q);inc('triangulation_fixtures');inc(i%3===0?'planar_source':'nonplanar_source');
  if(i%4!==0){check(r.ans,'exact mirrored valid shape lost');inc('exact_mirror_fixtures')}
  else inc('independent_warp_fixtures');
 }
 // Concave quads with complementary valid diagonals: no common admissible pair.
 const P=[[0,0,0],[2,0,0],[.5,.5,0],[0,2,0]];
 let A=solve(P,rot(P,1));check(A&&!A.ans,'opposed concave quad should be impossible');
 const bow=[[0,0,0],[1,1,0],[0,1,0],[1,0,0]];
 check(projection(bow)===null,'self crossing accepted');
}
function quadMethods(){
 for(let i=0;i<5000;i++){
  // abstract boundary corners identified by stable geometric labels. One chosen
  // diagonal on canonical half, mirrored by common cyclic reversal. Rotations
  // of actual input cycles can independently change native Fixed/Alternate.
  let A=rot([0,1,2,3],ri(0,3)),B=rot([0,3,2,1],ri(0,3));
  let target=ri(0,1),opposite=target+2;
  function method(V){let k=V.indexOf(target),l=V.indexOf(opposite);
   check(Math.abs(k-l)===2,'not a quad diagonal');return k%2;}
  let ma=method(A),mb=method(B);
  check([A[ma],A[ma+2]].includes(target)&&[A[ma],A[ma+2]].includes(opposite),'Fixed side A');
  check([B[mb],B[mb+2]].includes(target)&&[B[mb],B[mb+2]].includes(opposite),'Fixed side B');
  inc('quad_method_cases');if(ma!==mb)inc('opposite_native_methods');
 }
}
pairTrial();triangulationTrial();quadMethods();console.log(JSON.stringify(C));
