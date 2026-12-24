#!/usr/bin/env node
/* 담은 행사·콘서트가 일정에 들어가는지 전수 시험 (2026-12-24 대표가 찾은 문제: 일반 장소와 함께 담으면 빠졌음)
   사이트 폴더에서 python3 -m http.server 8765 를 켜고: NODE_PATH=$(npm root -g) node 도구/event_plan_test.js
   행사마다 담는 순서 8가지를 돌린다. '빠짐·날짜틀림·돌아오는날·공연뒤일정'이 0 이어야 한다(hwacheon_trout 6번은 코스에 이미 들어 있어 담기가 빼기로 되는 시험 탓) */
const {chromium}=require('playwright');const K='http://localhost:8765/klink/';const open=async o=>{const b=await chromium.launch(),c=await b.newContext({locale:'ko-KR',...o}),p=await c.newPage();p.on('pageerror',e=>console.log('ERR',e.message));return {b,c,p}};
(async()=>{const {b,c,p}=await open({viewport:{width:360,height:740}});await p.goto(K,{waitUntil:'domcontentloaded'});await p.waitForTimeout(6500);await p.evaluate(()=>new Promise(r=>ovLoad(r)));
const R=await p.evaluate(()=>{const _tt=toast;const fresh=()=>{S.saved=[];S.plan=null;S.course=null;S.order=[];S.orderManual=false;v3Fresh();S.trips=[];S.trip=DEFAULT().trip;persist()};
const out={};const chk=(k,id,ids)=>{const o=out[k]=out[k]||{n:0,miss:[],date:[],last:[],after:[],drop:[],over:[],ms:0};o.n++;const P=S.plan;if(!P){o.miss.push(id+'(일정없음)');return}const i=P.days.findIndex(d=>d.stops.some(x=>x.id===id)),p=PBY[id];if(i<0){o.miss.push(id+':'+JSON.stringify(P.unsched.filter(u=>u.id==id))+S.trip.start+'~'+S.trip.end);return}const d=P.days[i];if(!openOn(p,d.date))o.date.push(id+d.date);if(evKp(p)&&P.days.length>1&&d.last)o.last.push(id+' '+P.days.length);if(evKp(p)&&d.stops.slice(d.stops.findIndex(x=>x.id===id)+1).some(x=>x.k=='place'))o.after.push(id);const inP=new Set(P.days.flatMap(d=>d.stops.map(x=>x.id)));const dr=ids.filter(x=>!inP.has(x));if(dr.length)o.drop.push(id+':'+dr.join('+'));const c=dayOver(P,i);if(c.over||c.late.length)o.over.push(id+(c.over?' 넘침':'')+c.late.map(x=>x.e.id).join())};
const T0=performance.now();const L=EVENTS.filter(evCan);
for(const e of L){const id=e.id,r=e.r,a=aroundRegion(r)||{};const cs=(a.courses||[])[0];const pls=PLACES.filter(x=>x.r===r&&!isFood(x)&&x.c!=='cafe').slice(0,5).map(x=>x.id);
const run=(k,f,ids)=>{fresh();const t=performance.now();try{f()}catch(x){out[k]=out[k]||{n:0,miss:[],date:[],last:[],after:[],drop:[],over:[],ms:0};out[k].miss.push(id+' ERR '+x.message);return}const ms=performance.now()-t;chk(k,id,ids);out[k].ms=Math.max(out[k].ms,Math.round(ms))};
const add=x=>{toggleSave(x);if(PBY[x].ev)evAdded(x)};
run('1 행사→장소→짜기',()=>{add(id);pls.forEach(add);ACT.genPlan()},pls);
run('2 장소→행사→짜기',()=>{pls.forEach(add);add(id);ACT.genPlan()},pls);
run('3 장소→짜기→행사',()=>{pls.forEach(add);ACT.genPlan();add(id)},pls);
if(cs){const ci=cs.days.flatMap(d=>d.ids).filter(i=>PBY[i]&&!PBY[i].ev);
run('4 행사→코스',()=>{add(id);loadCourse(r+':0')},ci);
run('5 코스→행사',()=>{loadCourse(r+':0');add(id)},ci);
run('6 코스→행사→다시짜기',()=>{loadCourse(r+':0');add(id);ACT.genPlan()},ci);
run('7 행사→테마코스',()=>{add(id);v3TakeTheme({id:'tst'+id,region:r,days:cs.days.map(d=>d.ids.filter(i=>PBY[i]&&!PBY[i].ev)).filter(d=>d.length)})},ci);
run('8 행사+장소→코스',()=>{add(id);add(pls[0]);loadCourse(r+':0')},ci);}
}
return {out,t:Math.round(performance.now()-T0),n:L.length}});
console.log(R.n,R.t+'ms');for(const [k,o] of Object.entries(R.out)){console.log('■',k,o.n,'최대',o.ms+'ms','| 빠짐',o.miss.length,'날짜틀림',o.date.length,'돌아오는날',o.last.length,'공연뒤일정',o.after.length,'장소밀림',o.drop.length,'시간넘침',o.over.length);for(const f of ['miss','date','last','after','drop','over'])if(o[f].length)console.log('   ',f,o[f].slice(0,7).join(' / ').slice(0,420))}
await b.close()})();
