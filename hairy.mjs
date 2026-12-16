import * as L from './look.mjs'; import './cast-look.mjs'; import * as A from './acting.mjs';
export async function zv(list,c=2,sz=800){ await L.sheet(list.map(([y,h,d,f])=>['yaw '+y+' '+(f??''),()=>{hyper.stage.hold('Zeus'); A.show(0,f??'calm',null,.5,d); hyper.stand(d,y,h);},9,.0001]),c,sz); return JSON.stringify(L.bad()).slice(0,1800); }
