// 모든 지역 코스·글의 K링크 링크·장소·가게를 K링크에서 실제로 열어 빠진 곳을 찾는다. 사이트를 8765 포트로 띄우고 NODE_PATH=$(npm root -g) node 도구/klink_full_check.js
const { chromium } = require('playwright');const fs=require('fs');(async()=>{const b=await chromium.launch();
const R='/home/claude/transtool/';const links={};for(const f of fs.readdirSync(R).filter(f=>f.endsWith('.html'))){const s=fs.readFileSync(R+f,'utf8');for(const m of s.matchAll(/href="\/klink\/#([^"]+)"/g))(links[m[1]]=links[m[1]]||[]).push(f)}
const c=await b.newContext({viewport:{width:390,height:844},serviceWorkers:'block',locale:'ko-KR'}),p=await c.newPage();const er=[];p.on('pageerror',e=>er.push(e.message));
await p.route(/googlesyndication|clarity|googletagmanager|jsdelivr|openfreemap/,r=>r.abort());
await p.goto('http://localhost:8765/klink/',{waitUntil:'load'});await p.waitForTimeout(6000);
const r=await p.evaluate(async hs=>{const out={bad:[],n:0,miss:[],days:[],shops:[0,0],bigleg:[],cost:{}};
 for(const h of hs){const m=/^course-(.+)-(\d+)$/.exec(h);if(m){if(!REGIONS[m[1]]||!((aroundRegion(m[1])||{}).courses||[])[+m[2]])out.bad.push(h)}else if(!REGIONS[h]&&!PBY[h]&&!['overseas','korea'].includes(h)&&!(window.EVENTS||[]).some(e=>e.id===h))out.bad.push(h)}
 const noDead=((A)=>A)(0);
 for(const r of Object.keys(REGIONS)){const cs=((aroundRegion(r)||{}).courses||[]);if(!cs.length){out.miss.push(r+' 코스없음');continue}
  const c0=cs[0];c0.days.forEach(d=>d.ids.forEach(i=>{if(!PBY[i])out.miss.push(r+' 없는장소 '+i)}));
  S.saved=[];S.plan=null;S.course=null;S.trips=[];try{v3Fresh()}catch(e){}S.trips=[];
  try{loadCourse(r+':0')}catch(e){out.miss.push(r+' 오류 '+e.message);continue}
  out.n++;const ids=c0.days.flatMap(d=>d.ids).filter(i=>PBY[i]);const inP=new Set((S.plan?S.plan.days:[]).flatMap(d=>d.stops.map(x=>x.id)));const l=ids.filter(i=>!inP.has(i));if(l.length)out.miss.push(r+' 빠짐 '+l.map(i=>PBY[i].n.ko+'('+((S.plan.unsched.find(u=>u.id===i)||{}).why)+')').join(','));
  const want=(/(\d+)박/.exec(c0.t)||[,0])[1];const nd=S.plan.days.length;if(!c0.auto&&/박/.test(c0.t)&&nd!=+want+1)out.days.push(r+' '+c0.t+' → '+nd+'일');
  if(!isOv(r)){const b=budgetCalc(S.plan);out.cost[r]=Math.round((b.used-(b.by.move||0))/ppl())}
 }
 PLACES.filter(p=>p.shop).forEach(p=>{out.shops[0]++;try{const h=placeDetail2(p.id);if(h&&h.length>200)out.shops[1]++}catch(e){out.miss.push('가게 '+p.id+e.message)}});
 let pe=0;PLACES.forEach(p=>{try{placeDetail2(p.id)}catch(e){pe++;if(pe<5)out.miss.push('장소 '+p.id+' '+e.message)}});out.pe=pe;out.np=PLACES.length;return out},Object.keys(links));
const cost=r.cost;delete r.cost;console.log('링크 종류',Object.keys(links).length,JSON.stringify(r,null,0));
const d=[];let tot=0;for(const k in cost){const f=R+'travel-'+k+'.html';if(!fs.existsSync(f))continue;const m=/data-one="(\d+)"/.exec(fs.readFileSync(f,'utf8'));if(m){tot++;if(Math.abs(cost[k]-m[1])>3000)d.push(`${k} 글${m[1]} K${cost[k]}`)}}
console.log('경비 비교',tot,'3천원 넘게 다름',d.length,d.join(' | '));console.log('오류',er.length,er.slice(0,3));await b.close()})()
