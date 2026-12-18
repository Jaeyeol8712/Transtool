/* 2026-12-18 대표 지시: MBTI 여행 성향 테스트(/mbti-travel-test.html)와 K링크 연결.
   테스트 결과(회원은 계정 at_story_me.travel, 비회원은 이 기기 at_mbti)를 읽어 국내 지역 장소를 성향 순서로 보여 주고, 성향 맞춤 코스를 바로 짠다.
   유형·가중치는 테스트 페이지 TYPES 와 같다(바꾸면 둘 다 고친다). */
const MBTI_T = {
  ANJ: { name: '정상 정복 떠몽이', pace: 5, w: { nature: 3, night: 1.2, fun: 1.4, palace: 1, food: 1, cafe: .6, shop: .5 } },
  ANF: { name: '바람 따라 탐험가 떠몽이', pace: 5, w: { nature: 3, fun: 1.6, night: 1, food: 1.2, cafe: .8, palace: .7, shop: .5 } },
  ACJ: { name: '도시 정복 플래너 떠몽이', pace: 5, w: { palace: 3, night: 1.8, shop: 1.4, fun: 1.4, food: 1.2, cafe: .7, nature: .6 } },
  ACF: { name: '골목 탐험가 떠몽이', pace: 4, w: { shop: 2.6, food: 1.8, night: 1.6, palace: 1.2, cafe: 1.2, fun: 1, nature: .6 } },
  RNJ: { name: '숲속 산책러 떠몽이', pace: 3, w: { nature: 3, cafe: 1.8, palace: 1.2, food: 1, night: .5, shop: .4, fun: .4 } },
  RNF: { name: '바다멍 떠몽이', pace: 3, w: { nature: 2.8, cafe: 2.4, food: 1.2, night: 1, fun: .5, palace: .5, shop: .5 } },
  RCJ: { name: '감성 카페 큐레이터 떠몽이', pace: 3, w: { cafe: 3, palace: 2, shop: 1.2, food: 1.2, night: 1, nature: .8, fun: .4 } },
  RCF: { name: '느긋한 미식가 떠몽이', pace: 3, w: { food: 3, night: 1.6, shop: 1.4, cafe: 1.4, palace: .8, nature: .7, fun: .6 } }
};
function myMbti() {
  let v = null;
  try { const m = JSON.parse(localStorage.getItem('at_story_me') || 'null'); if (m && m.travel && m.travel.mbti) v = m.travel; } catch (e) {}
  if (!v) try { v = JSON.parse(localStorage.getItem('at_mbti') || 'null'); } catch (e) {}
  if (!v || !/^[EI][SN][TF][JP]$/.test(v.mbti || '')) return null;
  const id = (v.mbti[0] === 'E' ? 'A' : 'R') + (v.mbti[1] === 'S' ? 'C' : 'N') + (v.mbti[3] === 'J' ? 'J' : 'F');
  return Object.assign({ mbti: v.mbti, id }, MBTI_T[id]);
}
const mbtiOn = r => S.lang === 'ko' && r && !isOv(r) ? myMbti() : null;   // 국내 지역·한국어 화면에서만
const mbtiW = (t, p) => (t.w[p.c] || .5) - (p.far ? .8 : 0);
/* 홈: 결과가 있으면 '내 떠몽이', 없으면 테스트 입구 */
function mbtiCard() {
  if (S.lang !== 'ko') return '';
  const t = myMbti();
  return t
    ? `<div class="mb-card"><span class="mb-k">${esc(t.mbti)}</span><span class="mb-tx"><b>${esc(t.name)}</b><small>여행지를 고르면 내 성향에 맞는 장소부터 보여 줘요</small></span><a class="mb-go" href="/mbti-travel-test.html">다시 하기</a></div>`
    : `<a class="mb-card is-new" href="/mbti-travel-test.html"><span class="mb-k">?</span><span class="mb-tx"><b>MBTI 여행 성향 테스트</b><small>12문항이면 내 성향 맞춤 코스를 짜 줘요</small></span><span class="mb-go">시작 ›</span></a>`;
}
/* 지역 화면: 성향 맞춤 코스 바로 짜기 */
function mbtiCourseBtn(r) {
  const t = mbtiOn(r); if (!t) return '';
  return `<button class="btn block mb-btn" data-act="mbtiCourse" data-v="${r}"><span class="mb-k sm">${esc(t.mbti)}</span>${esc(t.name.replace(/ 떠몽이$/, ''))} 맞춤 코스 바로 짜기</button>`;
}
ACT.mbtiCourse = r => {
  const t = mbtiOn(r); if (!t) return;
  const nd = Math.max(1, Math.min(3, tripDates().length || 2)), per = Math.max(2, t.pace - 1);
  const all = PLACES.filter(p => p.r === r), sights = all.filter(p => p.c !== 'food').sort((a, b) => mbtiW(t, b) - mbtiW(t, a));
  const foods = all.filter(p => p.c === 'food').sort((a, b) => mbtiW(t, b) - mbtiW(t, a));
  const used = new Set(), days = [], dist = (a, b) => Math.hypot(a.lat - b.lat, (a.lng - b.lng) * .8);
  for (let d = 0; d < nd; d++) {
    let pool = sights.filter(p => !used.has(p.id)), day = [], cur = pool[0];
    while (cur && day.length < per) { day.push(cur); used.add(cur.id); pool = pool.filter(p => !used.has(p.id)); const last = cur; cur = pool.sort((a, b) => dist(last, a) - dist(last, b))[0]; }
    const f = foods.find(p => !used.has(p.id)); if (f) { used.add(f.id); day.splice(Math.ceil(day.length / 2), 0, f); }
    if (day.length) days.push(day.map(p => p.id));
  }
  if (!days.length) return;
  loadMbtiPlan({ r, mbti: t.mbti, ppl: S.trip.people, days });
};
