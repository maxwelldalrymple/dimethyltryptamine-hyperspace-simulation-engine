import * as H from './hyper.js';import assert from 'node:assert';
const t=performance.now(),c=H.tile(6.45);console.log('rooms',c.length,'ms',Math.round(performance.now()-t));
const vol=Math.PI*(Math.sinh(2*5)-10)/4.3062,n=c.filter(x=>x.m[15]<Math.cosh(5)).length;console.log('within 5:',n,'volume predicts',Math.round(vol));
assert(Math.abs(n/vol-1)<.1);
for(const R of H.mirrors)for(let i=0;i<4;i++)for(let j=0;j<4;j++){let s=0;for(let k=0;k<4;k++)s+=(k==3?-1:1)*R[k*4+i]*R[k*4+j];assert(Math.abs(s-(i==j?(i==3?-1:1):0))<1e-9)}
// re-labelling keeps the world and its colours: mirror i maps rooms to rooms, flipping bit i
const k=m=>[m[3],m[7],m[11]].map(v=>(Math.round(v*1e3)/1e3||0).toFixed(3)).join(),map=new Map(c.map(x=>[k(x.m),x.mask]));
let z=0;for(const x of c.slice(0,1500))for(let i=0;i<12;i++){assert.equal(map.get(k(H.mul(H.mirrors[i],x.m))),x.mask^(1<<i));z++}console.log('relabel checks',z);
let v=H.I4();for(let i=0;i<20000;i++){v=H.mul(H.moveBy(.01,.004,-.02),H.mul(H.turn(1,.013),v));const p=H.viewerPos(v),q=H.normals.findIndex(n=>H.dot(p,n)>1e-7);if(q>=0)v=H.mul(v,H.mirrors[q]);if(i%30==0)v=H.tidy(v)}
assert(Math.abs(H.dot(H.viewerPos(v),H.viewerPos(v))+1)<1e-9);console.log('long flight ok');

// coasting while the camera tumbles must stay on the exact geodesic, at any frame rate
for(const dt of [1/30,1/144]){let w=H.I4(),u=[.9,.2,-1.2];const s0=Math.hypot(...u),d=u.map(x=>x/s0),n=Math.round(3/dt);
 for(let i=0;i<n;i++)({view:w,vel:u}=H.fly(w,u,[0,0,0],[.7*dt,1.3*dt,-.4*dt],dt));
 const s=s0*(1-Math.exp(-H.DRAG*n*dt))/H.DRAG,p=H.viewerPos(w),q=[...d.map(x=>x*Math.sinh(s)),Math.cosh(s)],e=Math.max(...p.map((x,i)=>Math.abs(x-q[i])));
 console.log('geodesic error',e.toExponential(1),'after distance',s.toFixed(2));assert(e<1e-9)}
// right-angle turn: cosh c = cosh a cosh b, not a^2+b^2
let y=H.mul(H.moveBy(0,0,-1.2),H.mul(H.turn(1,Math.PI/2),H.moveBy(0,0,-.9)));
assert(Math.abs(H.viewerPos(y)[3]-Math.cosh(1.2)*Math.cosh(.9))<1e-12);console.log('hyperbolic Pythagoras ok');
// square loop: four equal sides, four right angles
y=H.I4();for(let i=0;i<4;i++)y=H.mul(H.turn(1,Math.PI/2),H.mul(H.moveBy(0,0,-1),y));
console.log('square loop of side 1 misses the start by',Math.acosh(H.viewerPos(y)[3]).toFixed(2));

// bendable space
const P0=[.1,-.2,.15];let st={p:P0,R:[[0,1,0],[0,0,1],[1,0,0]]};
for(const c of [0,.3,.8,1]){const b=H.split(H.join(st,c),c);assert(Math.hypot(...b.p.map((x,i)=>x-P0[i]))<1e-12);
 const I=H.mul(H.join(st,c),H.joinInverse(st,c));assert(Math.max(...I.map((x,i)=>Math.abs(x-H.I4()[i])))<1e-12)}
const flat=H.moveBy(.3,.4,0,0);assert(Math.abs(flat[3]+.3)<1e-12&&flat[15]===1&&flat[12]===0);console.log('flat-to-curved ok');
// looped space: copies of the viewer
const self=c.filter(x=>x.mask||x.m[15]>1.01).filter(x=>H.code(x.mask)===0);
console.log('wall colours',H.wallColour.join(''),'share of rooms that are yours',(self.length/c.length).toFixed(3),'nearest copy of your room',Math.acosh(self[0].m[15]).toFixed(2));
assert(Math.abs(self.length/c.length-1/8)<.02);assert(self[0].m[15]>3);
for(const x of self.slice(0,300)){const m=x.m,d=m[0]*(m[5]*m[10]-m[6]*m[9])-m[1]*(m[4]*m[10]-m[6]*m[8])+m[2]*(m[4]*m[9]-m[5]*m[8]);assert(d>0)}console.log('loops keep left and right ok');

for(let i=0;i<12;i++)assert(Math.max(...H.mirrorAt(i,1).map((x,k)=>Math.abs(x-H.mirrors[i][k])))<1e-9);
for(const c of [0,.4,.9]){let st={p:[0,0,0],R:[[1,0,0],[0,1,0],[0,0,1]]},v=H.join(st,c),n=0,vel=[0,0,0];for(let i=0;i<4000;i++){({view:v,vel}=H.fly(v,vel,[.6,.5*Math.sin(i/90),-.8],[.003,.004,0],1/60,c));let p=H.split(v,c).p,w;while((w=H.wallPassed(p))>=0){v=H.mul(v,H.mirrorAt(w,c));p=H.split(v,c).p;n++}v=H.join(H.split(v,c),c)}assert(n>5&&v.every(Number.isFinite));console.log('free flight at bend',c,'passed',n,'walls')}
