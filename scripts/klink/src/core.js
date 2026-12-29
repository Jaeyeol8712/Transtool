'use strict';
/* =========================================================
   K-Link core: data, geography helpers, state, persistence
   ========================================================= */
const PLACES = window.__PLACES__, GEO = window.__GEO__;
for (const p of PLACES) { if (p.rsv === undefined) p.rsv = false; if (p.prem === undefined) p.prem = false; if (!p.closed) p.closed = []; if (p.cost === undefined) p.cost = null; if (p.meal === undefined) p.meal = null; if (p.st === undefined) p.st = ''; if (p.est === undefined) p.est = null; }   // 2026-12-13: 빌드가 뺀 기본값
// 해외 도시(어라운드툴 해외 여행 가이드에서 온 지역·공항·숙소 권역). tools/build_overseas.py 가 만든다.
const OVD = window.__OV__ || { countries: {}, order: [], regions: {}, airports: {}, stays: [] };
const PBY = Object.fromEntries(PLACES.map(p => [p.id, p]));
/* 12-24 지역 행사(events.js): PBY 에만 넣고 PLACES 에는 넣지 않는다 */
const EVENTS = (window.__EVENTS__ || []).filter(p => { Object.assign(p, { rsv: false, prem: false, closed: [], meal: null, cost: p.cost === undefined ? null : p.cost, est: p.est || null }); PBY[p.id] = p; return true; });
/* 2026-12-24 맛집(shop): 자동으로 권하는 자리(끼니 채우기·AI·성향 코스)에는 영업시간이 확인된 곳만, 예약해야 하는 비싼 집은 직접 고를 때만 */
const shopOk = p => !p.shop || (!p.est && !p.prem);
/* 2026-12-23 내가 넣은 장소(목록에 없는 곳). 공유 링크·계정으로도 오므로 칸마다 다시 검사해서 올린다 */
function myReg(o) {
  for (const x of Object.values(o && typeof o === 'object' ? o : {}).slice(0, 60)) {
    if (!x || !/^my_\w{4,20}$/.test(x.id || '') || !REGIONS[x.r] || !(Math.abs(x.lat) <= 90) || !(Math.abs(x.lng) <= 180)) continue;
    const nm = String(x.t || '').slice(0, 40); if (!nm) continue;
    PBY[x.id] = { id: x.id, r: x.r, c: x.c === 'food' ? 'food' : 'my', cost: null, rsv: false, closed: [], prem: false, est: 1, my: 1, noloc: x.loc ? 0 : 1, st: String(x.a || '').slice(0, 60),
      n: { ko: nm, en: nm, zh: nm, ja: nm }, d: { ko: '내가 넣은 장소', en: 'Added by you', zh: '自己添加的地点', ja: '自分で追加した場所' }, lat: +x.lat, lng: +x.lng, o: x.c === 'food' ? [10, 21] : [0, 24], best: 'any', meal: x.c === 'food' ? 'any' : null, h: 1 };
  }
}
const LANG_IDX = { ko: 0, zh: 1, en: 2, ja: 3 };
const LANGS = [['ko', '한국어', 'KO'], ['zh', '中文', '中'], ['en', 'English', 'EN'], ['ja', '日本語', '日']];
const HTML_LANG = { ko: 'ko', zh: 'zh-CN', en: 'en', ja: 'ja' };

const CATS = {
  palace: { col: '#A0522D' }, food: { col: '#EF7C1C' }, skin: { col: '#E8457A' }, shop: { col: '#0E9A63' },
  cafe: { col: '#8C6A4B' }, kpop: { col: '#8E5BD8' }, night: { col: '#3B3FB6' }, nature: { col: '#0E9F8F' }, fun: { col: '#D99A00' }, my: { col: '#1B49D6' }
};
const CAT_ORDER = ['palace', 'nature', 'food', 'cafe', 'shop', 'night', 'kpop', 'fun'];
const LINE = ['#2443E8', '#00A84D', '#EF7C1C', '#00A5DE', '#996CAC', '#CD7C2F', '#747F00', '#E6186C', '#8C7B5A', '#5E8E3E'];

const REGIONS = {
  seoul:     { lat: 37.5600, lng: 126.9850, sub: true,  air: 'ICN', fromSeoul: 0,   t: ['서울', '首尔', 'Seoul', 'ソウル'] },
  busan:     { lat: 35.1300, lng: 129.0800, sub: true,  air: 'PUS', fromSeoul: 160, t: ['부산', '釜山', 'Busan', '釜山'] },
  jeju:      { lat: 33.3900, lng: 126.5500, sub: false, air: 'CJU', fromSeoul: 70,  fly: true, t: ['제주', '济州', 'Jeju', '済州'] },
  gyeongju:  { lat: 35.8200, lng: 129.2600, sub: false, air: 'ICN', fromSeoul: 130, t: ['경주', '庆州', 'Gyeongju', '慶州'] },
  gangneung: { lat: 37.8000, lng: 128.8900, sub: false, air: 'ICN', fromSeoul: 115, t: ['강릉', '江陵', 'Gangneung', '江陵'] },
  jeonju:    { lat: 35.8150, lng: 127.1500, sub: false, air: 'ICN', fromSeoul: 105, t: ['전주', '全州', 'Jeonju', '全州'] },
  yeosu:     { lat: 34.7300, lng: 127.7400, sub: false, air: 'ICN', fromSeoul: 180, t: ['여수', '丽水', 'Yeosu', '麗水'] },
  gunsan:    { lat: 35.9800, lng: 126.7200, sub: false, air: 'ICN', fromSeoul: 170, t: ['군산', '群山', 'Gunsan', '群山'] },
  mokpo:     { lat: 34.7950, lng: 126.3900, sub: false, air: 'ICN', fromSeoul: 150, t: ['목포', '木浦', 'Mokpo', '木浦'] },
  danyang:   { lat: 36.9850, lng: 128.3650, sub: false, air: 'ICN', fromSeoul: 120, t: ['단양', '丹阳', 'Danyang', '丹陽'] },
  pohang:    { lat: 36.0400, lng: 129.3700, sub: false, air: 'ICN', fromSeoul: 150, t: ['포항', '浦项', 'Pohang', '浦項'] },
  sokcho:    { lat: 38.2070, lng: 128.5918, sub: false, air: 'ICN', fromSeoul: 150, t: ['속초', '束草', 'Sokcho', '束草'] },
  daegu:     { lat: 35.8714, lng: 128.6014, sub: false, air: 'ICN', fromSeoul: 110, t: ['대구', '大邱', 'Daegu', '大邱'] },
  chuncheon: { lat: 37.8813, lng: 127.7298, sub: false, air: 'ICN', fromSeoul: 70, t: ['춘천', '春川', 'Chuncheon', '春川'] },
  tongyeong: { lat: 34.8420, lng: 128.4250, sub: false, air: 'ICN', fromSeoul: 240, t: ['통영', '统营', 'Tongyeong', '統営'] },
  ulsan:     { lat: 35.5384, lng: 129.3114, sub: false, air: 'ICN', fromSeoul: 140, t: ['울산', '蔚山', 'Ulsan', '蔚山'] },
  damyang:   { lat: 35.3200, lng: 126.9900, sub: false, air: 'ICN', fromSeoul: 210, t: ['담양', '潭阳', 'Damyang', '潭陽'] },
  gapyeong:  { lat: 37.7800, lng: 127.4600, sub: false, air: 'ICN', fromSeoul: 60, t: ['가평', '加平', 'Gapyeong', '加平'] },
  incheon:   { lat: 37.4500, lng: 126.6600, sub: true, air: 'ICN', fromSeoul: 60, t: ['인천', '仁川', 'Incheon', '仁川'] },
  andong:    { lat: 36.5800, lng: 128.7000, sub: false, air: 'ICN', fromSeoul: 120, t: ['안동', '安东', 'Andong', '安東'] },
  namhae:    { lat: 34.7800, lng: 127.9600, sub: false, air: 'ICN', fromSeoul: 270, t: ['남해', '南海', 'Namhae', '南海'] },
  daejeon:   { lat: 36.3500, lng: 127.3850, sub: true, air: 'ICN', fromSeoul: 60, t: ['대전', '大田', 'Daejeon', '大田'] },
  wonju:     { lat: 37.3600, lng: 127.9200, sub: false, air: 'ICN', fromSeoul: 60, t: ['원주', '原州', 'Wonju', '原州'] },
  cheongju:  { lat: 36.6400, lng: 127.4890, sub: false, air: 'ICN', fromSeoul: 100, t: ['청주', '清州', 'Cheongju', '清州'] },
  paju:      { lat: 37.8100, lng: 126.8000, sub: false, air: 'ICN', fromSeoul: 60, t: ['파주', '坡州', 'Paju', '坡州'] },
  suncheon:  { lat: 34.9500, lng: 127.4870, sub: false, air: 'ICN', fromSeoul: 150, t: ['순천', '顺天', 'Suncheon', '順天'] },
  suwon:     { lat: 37.2636, lng: 127.0286, sub: false, air: 'ICN', fromSeoul: 60, t: ['수원', '水原', 'Suwon', '水原'] },
  jecheon:   { lat: 37.1320, lng: 128.1910, sub: false, air: 'ICN', fromSeoul: 65, t: ['제천', '堤川', 'Jecheon', '堤川'] },
  pocheon:   { lat: 37.9500, lng: 127.2400, sub: false, air: 'ICN', fromSeoul: 80, t: ['포천', '抱川', 'Pocheon', '抱川'] },
  buyeo:     { lat: 36.278, lng: 126.913, sub: false, air: 'ICN', fromSeoul: 120, t: ['부여', '扶余', 'Buyeo', '扶余'] },
  asan:      { lat: 36.781, lng: 127.003, sub: false, air: 'ICN', fromSeoul: 120, t: ['아산', '牙山', 'Asan', '牙山'] },
  namwon:    { lat: 35.41, lng: 127.382, sub: false, air: 'ICN', fromSeoul: 120, t: ['남원', '南原', 'Namwon', '南原'] },
  geoje: { lat: 34.88, lng: 128.62, sub: false, air: 'ICN', fromSeoul: 270, t: ["거제", "巨济", "Geoje", "巨済"] },
  yangyang: { lat: 38.075, lng: 128.62, sub: false, air: 'ICN', fromSeoul: 150, t: ["양양", "襄阳", "Yangyang", "襄陽"] },
  pyeongchang: { lat: 37.64, lng: 128.56, sub: false, air: 'ICN', fromSeoul: 100, t: ["평창", "平昌", "Pyeongchang", "平昌"] },
  jeongseon: { lat: 37.38, lng: 128.66, sub: false, air: 'ICN', fromSeoul: 180, t: ["정선", "旌善", "Jeongseon", "旌善"] },
  taean: { lat: 36.75, lng: 126.3, sub: false, air: 'ICN', fromSeoul: 150, t: ["태안", "泰安", "Taean", "泰安"] },
  boryeong: { lat: 36.335, lng: 126.6, sub: false, air: 'ICN', fromSeoul: 150, t: ["보령", "保宁", "Boryeong", "保寧"] },
  gongju: { lat: 36.46, lng: 127.12, sub: false, air: 'ICN', fromSeoul: 100, t: ["공주", "公州", "Gongju", "公州"] },
  ganghwa: { lat: 37.747, lng: 126.488, sub: false, air: 'ICN', fromSeoul: 90, t: ["강화", "江华", "Ganghwa", "江華"] },
  jinju: { lat: 35.18, lng: 128.09, sub: false, air: 'ICN', fromSeoul: 210, t: ["진주", "晋州", "Jinju", "晋州"] },
  samcheok: { lat: 37.44, lng: 129.16, sub: false, air: 'ICN', fromSeoul: 210, t: ["삼척", "三陟", "Samcheok", "三陟"] },
  yeongwol: { lat: 37.18, lng: 128.46, sub: false, air: 'ICN', fromSeoul: 150, t: ["영월", "宁越", "Yeongwol", "寧越"] },
  hadong: { lat: 35.07, lng: 127.75, sub: false, air: 'ICN', fromSeoul: 240, t: ["하동", "河东", "Hadong", "河東"] },
  boseong: { lat: 34.77, lng: 127.08, sub: false, air: 'ICN', fromSeoul: 270, t: ["보성", "宝城", "Boseong", "宝城"] },
  yangpyeong: { lat: 37.49, lng: 127.49, sub: false, air: 'ICN', fromSeoul: 70, t: ["양평", "杨平", "Yangpyeong", "楊平"] },
  donghae: { lat: 37.52, lng: 129.11, sub: false, air: 'ICN', fromSeoul: 150, t: ["동해", "东海", "Donghae", "東海"] },
  gurye: { lat: 35.2, lng: 127.46, sub: false, air: 'ICN', fromSeoul: 210, t: ["구례", "求礼", "Gurye", "求礼"] },
  goseong: { lat: 38.38, lng: 128.47, sub: false, air: 'ICN', fromSeoul: 210, t: ["고성", "高城", "Goseong", "高城"] },
  inje: { lat: 38.07, lng: 128.17, sub: false, air: 'ICN', fromSeoul: 120, t: ["인제", "麟蹄", "Inje", "麟蹄"] },
  hongcheon: { lat: 37.7, lng: 127.89, sub: false, air: 'ICN', fromSeoul: 90, t: ["홍천", "洪川", "Hongcheon", "洪川"] },
  gangjin: { lat: 34.64, lng: 126.77, sub: false, air: 'ICN', fromSeoul: 300, t: ["강진", "康津", "Gangjin", "康津"] },
  haenam: { lat: 34.57, lng: 126.6, sub: false, air: 'ICN', fromSeoul: 300, t: ["해남", "海南", "Haenam", "海南"] },
  wando: { lat: 34.31, lng: 126.75, sub: false, air: 'ICN', fromSeoul: 330, t: ["완도", "莞岛", "Wando", "莞島"] },
  jindo: { lat: 34.49, lng: 126.26, sub: false, air: 'ICN', fromSeoul: 330, t: ["진도", "珍岛", "Jindo", "珍島"] },
  gochang: { lat: 35.43, lng: 126.7, sub: false, air: 'ICN', fromSeoul: 210, t: ["고창", "高敞", "Gochang", "高敞"] },
  buan: { lat: 35.68, lng: 126.6, sub: false, air: 'ICN', fromSeoul: 210, t: ["부안", "扶安", "Buan", "扶安"] },
  muju: { lat: 35.97, lng: 127.7, sub: false, air: 'ICN', fromSeoul: 180, t: ["무주", "茂朱", "Muju", "茂朱"] },
  iksan: { lat: 35.96, lng: 126.98, sub: false, air: 'ICN', fromSeoul: 90, t: ["익산", "益山", "Iksan", "益山"] },
  yeongju: { lat: 36.82, lng: 128.62, sub: false, air: 'ICN', fromSeoul: 120, t: ["영주", "荣州", "Yeongju", "栄州"] },
  mungyeong: { lat: 36.66, lng: 128.15, sub: false, air: 'ICN', fromSeoul: 150, t: ["문경", "闻庆", "Mungyeong", "聞慶"] },
  yeongdeok: { lat: 36.42, lng: 129.37, sub: false, air: 'ICN', fromSeoul: 240, t: ["영덕", "盈德", "Yeongdeok", "盈徳"] },
  uljin: { lat: 36.99, lng: 129.4, sub: false, air: 'ICN', fromSeoul: 240, t: ["울진", "蔚珍", "Uljin", "蔚珍"] },
  miryang: { lat: 35.5, lng: 128.75, sub: false, air: 'ICN', fromSeoul: 150, t: ["밀양", "密阳", "Miryang", "密陽"] },
  seosan: { lat: 36.78, lng: 126.45, sub: false, air: 'ICN', fromSeoul: 120, t: ["서산", "瑞山", "Seosan", "瑞山"] },
  yeoju: { lat: 37.3, lng: 127.64, sub: false, air: 'ICN', fromSeoul: 70, t: ["여주", "骊州", "Yeoju", "驪州"] },
  icheon: { lat: 37.27, lng: 127.44, sub: false, air: 'ICN', fromSeoul: 60, t: ["이천", "利川", "Icheon", "利川"] },
  cheongsong: { lat: 36.43, lng: 129.06, sub: false, air: 'ICN', fromSeoul: 240, t: ["청송", "青松", "Cheongsong", "青松"] },
  ulleungdo: { lat: 37.5, lng: 130.87, sub: false, air: 'ICN', fromSeoul: 420, t: ["울릉도", "郁陵岛", "Ulleungdo", "鬱陵島"] },
  sancheong: { lat: 35.38, lng: 127.87, sub: false, air: 'ICN', fromSeoul: 210, t: ["산청", "山清", "Sancheong", "山清"] },
  hapcheon: { lat: 35.57, lng: 128.17, sub: false, air: 'ICN', fromSeoul: 210, t: ["합천", "陕川", "Hapcheon", "陜川"] },
  jinan: { lat: 35.79, lng: 127.42, sub: false, air: 'ICN', fromSeoul: 180, t: ["진안", "镇安", "Jinan", "鎮安"] },
  gokseong: { lat: 35.28, lng: 127.29, sub: false, air: 'ICN', fromSeoul: 240, t: ["곡성", "谷城", "Gokseong", "谷城"] },
  sinan: { lat: 34.83, lng: 126.35, sub: false, air: 'ICN', fromSeoul: 330, t: ["신안", "新安", "Sinan", "新安"] },
  gimhae: { lat: 35.23, lng: 128.89, sub: false, air: 'ICN', fromSeoul: 180, t: ["김해", "金海", "Gimhae", "金海"] },
  geochang: { lat: 35.69, lng: 127.91, sub: false, air: 'ICN', fromSeoul: 210, t: ["거창", "居昌", "Geochang", "居昌"] },
  hamyang: { lat: 35.52, lng: 127.72, sub: false, air: 'ICN', fromSeoul: 210, t: ["함양", "咸阳", "Hamyang", "咸陽"] },
  goryeong: { lat: 35.73, lng: 128.26, sub: false, air: 'ICN', fromSeoul: 180, t: ["고령", "高灵", "Goryeong", "高霊"] },
  yeongcheon: { lat: 35.97, lng: 128.94, sub: false, air: 'ICN', fromSeoul: 180, t: ["영천", "永川", "Yeongcheon", "永川"] },
  cheongdo: { lat: 35.65, lng: 128.73, sub: false, air: 'ICN', fromSeoul: 180, t: ["청도", "清道", "Cheongdo", "清道"] },
  bonghwa: { lat: 36.89, lng: 128.73, sub: false, air: 'ICN', fromSeoul: 210, t: ["봉화", "奉化", "Bonghwa", "奉化"] },
  yecheon: { lat: 36.65, lng: 128.45, sub: false, air: 'ICN', fromSeoul: 180, t: ["예천", "醴泉", "Yecheon", "醴泉"] },
  sangju: { lat: 36.41, lng: 128.16, sub: false, air: 'ICN', fromSeoul: 180, t: ["상주", "尚州", "Sangju", "尚州"] },
  gimcheon: { lat: 36.14, lng: 128.11, sub: false, air: 'ICN', fromSeoul: 120, t: ["김천", "金泉", "Gimcheon", "金泉"] },
  uiseong: { lat: 36.35, lng: 128.7, sub: false, air: 'ICN', fromSeoul: 180, t: ["의성", "义城", "Uiseong", "義城"] },
  goesan: { lat: 36.81, lng: 127.79, sub: false, air: 'ICN', fromSeoul: 120, t: ["괴산", "槐山", "Goesan", "槐山"] },
  chungju: { lat: 36.99, lng: 127.93, sub: false, air: 'ICN', fromSeoul: 90, t: ["충주", "忠州", "Chungju", "忠州"] },
  boeun: { lat: 36.49, lng: 127.73, sub: false, air: 'ICN', fromSeoul: 150, t: ["보은", "报恩", "Boeun", "報恩"] },
  yeongdong: { lat: 36.17, lng: 127.78, sub: false, air: 'ICN', fromSeoul: 150, t: ["영동", "永同", "Yeongdong", "永同"] },
  okcheon: { lat: 36.31, lng: 127.57, sub: false, air: 'ICN', fromSeoul: 120, t: ["옥천", "沃川", "Okcheon", "沃川"] },
  nonsan: { lat: 36.19, lng: 127.1, sub: false, air: 'ICN', fromSeoul: 120, t: ["논산", "论山", "Nonsan", "論山"] },
  seocheon: { lat: 36.08, lng: 126.69, sub: false, air: 'ICN', fromSeoul: 150, t: ["서천", "舒川", "Seocheon", "舒川"] },
  yesan: { lat: 36.68, lng: 126.85, sub: false, air: 'ICN', fromSeoul: 120, t: ["예산", "礼山", "Yesan", "礼山"] },
  dangjin: { lat: 36.89, lng: 126.63, sub: false, air: 'ICN', fromSeoul: 90, t: ["당진", "唐津", "Dangjin", "唐津"] },
  hongseong: { lat: 36.6, lng: 126.66, sub: false, air: 'ICN', fromSeoul: 120, t: ["홍성", "洪城", "Hongseong", "洪城"] },
  wanju: { lat: 35.9, lng: 127.16, sub: false, air: 'ICN', fromSeoul: 150, t: ["완주", "完州", "Wanju", "完州"] },
  jeongeup: { lat: 35.57, lng: 126.86, sub: false, air: 'ICN', fromSeoul: 150, t: ["정읍", "井邑", "Jeongeup", "井邑"] },
  gimje: { lat: 35.8, lng: 126.88, sub: false, air: 'ICN', fromSeoul: 150, t: ["김제", "金堤", "Gimje", "金堤"] },
  imsil: { lat: 35.61, lng: 127.28, sub: false, air: 'ICN', fromSeoul: 180, t: ["임실", "任实", "Imsil", "任実"] },
  sunchang: { lat: 35.37, lng: 127.14, sub: false, air: 'ICN', fromSeoul: 210, t: ["순창", "淳昌", "Sunchang", "淳昌"] },
  yeonggwang: { lat: 35.28, lng: 126.51, sub: false, air: 'ICN', fromSeoul: 270, t: ["영광", "灵光", "Yeonggwang", "霊光"] },
  naju: { lat: 35.02, lng: 126.72, sub: false, air: 'ICN', fromSeoul: 210, t: ["나주", "罗州", "Naju", "羅州"] },
  yeongam: { lat: 34.8, lng: 126.7, sub: false, air: 'ICN', fromSeoul: 300, t: ["영암", "灵岩", "Yeongam", "霊岩"] },
  jangheung: { lat: 34.68, lng: 126.91, sub: false, air: 'ICN', fromSeoul: 300, t: ["장흥", "长兴", "Jangheung", "長興"] },
  goheung: { lat: 34.61, lng: 127.28, sub: false, air: 'ICN', fromSeoul: 330, t: ["고흥", "高兴", "Goheung", "高興"] },
  gwangyang: { lat: 34.94, lng: 127.7, sub: false, air: 'ICN', fromSeoul: 270, t: ["광양", "光阳", "Gwangyang", "光陽"] },
  hwasun: { lat: 35.06, lng: 126.99, sub: false, air: 'ICN', fromSeoul: 240, t: ["화순", "和顺", "Hwasun", "和順"] },
  cheorwon: { lat: 38.15, lng: 127.31, sub: false, air: 'ICN', fromSeoul: 120, t: ["철원", "铁原", "Cheorwon", "鉄原"] },
  hwacheon: { lat: 38.11, lng: 127.71, sub: false, air: 'ICN', fromSeoul: 120, t: ["화천", "华川", "Hwacheon", "華川"] },
  taebaek: { lat: 37.16, lng: 128.99, sub: false, air: 'ICN', fromSeoul: 210, t: ["태백", "太白", "Taebaek", "太白"] },
  sacheon: { lat: 35.0, lng: 128.06, sub: false, air: 'ICN', fromSeoul: 240, t: ["사천", "泗川", "Sacheon", "泗川"] },
  changnyeong: { lat: 35.54, lng: 128.49, sub: false, air: 'ICN', fromSeoul: 210, t: ["창녕", "昌宁", "Changnyeong", "昌寧"] },
  gwangju: { lat: 35.1500, lng: 126.9150, sub: false, air: 'ICN', fromSeoul: 110, t: ['광주', '光州', 'Gwangju', '光州'] }
};
const KR_IDS = Object.keys(REGIONS);
for (const r of KR_IDS) REGIONS[r].cc = 'kr';
for (const [id, v] of Object.entries(OVD.regions)) REGIONS[id] = v;
const REGION_IDS = Object.keys(REGIONS);
const OV_IDS = REGION_IDS.filter(r => REGIONS[r].cc !== 'kr');
const isOv = r => !!(REGIONS[r] && REGIONS[r].cc !== 'kr');
const AIRPORTS = {
  ICN: { lat: 37.4602, lng: 126.4407, r: 'seoul', t: ['인천공항', '仁川机场', 'Incheon (ICN)', '仁川空港'] },
  GMP: { lat: 37.5583, lng: 126.7906, r: 'seoul', t: ['김포공항', '金浦机场', 'Gimpo (GMP)', '金浦空港'] },
  PUS: { lat: 35.1796, lng: 128.9382, r: 'busan', t: ['김해공항', '金海机场', 'Gimhae (PUS)', '金海空港'] },
  CJU: { lat: 33.5104, lng: 126.4914, r: 'jeju', t: ['제주공항', '济州机场', 'Jeju (CJU)', '済州空港'] }
};
// 국내 여행(한국에 사는 사람): 공항 대신 집에서 가까운 KTX역에서 출발해 돌아온다 (home)
Object.assign(AIRPORTS, {
  SEL: { lat: 37.5547, lng: 126.9707, r: 'seoul', home: true, t: ['서울', '首尔', 'Seoul', 'ソウル'] },
  BSS: { lat: 35.1151, lng: 129.0422, r: 'busan', home: true, t: ['부산', '釜山', 'Busan', '釜山'] },
  DGU: { lat: 35.8794, lng: 128.6286, r: 'daegu', home: true, t: ['대구', '大邱', 'Daegu', '大邱'] },
  DJN: { lat: 36.3323, lng: 127.4342, r: 'daejeon', home: true, t: ['대전', '大田', 'Daejeon', '大田'] },
  GJS: { lat: 35.1374, lng: 126.7930, r: 'gwangju', home: true, t: ['광주', '光州', 'Gwangju', '光州'] },
  ICH: { lat: 37.4563, lng: 126.7052, r: 'incheon', home: true, t: ['인천', '仁川', 'Incheon', '仁川'] },
  SWN: { lat: 37.2659, lng: 127.0001, r: null, home: true, t: ['수원', '水原', 'Suwon', '水原'] },
  CAN: { lat: 36.7946, lng: 127.1046, r: null, home: true, t: ['천안·아산', '天安·牙山', 'Cheonan·Asan', '天安・牙山'] },
  CJJ: { lat: 36.6203, lng: 127.3271, r: 'cheongju', home: true, t: ['청주·세종', '清州·世宗', 'Cheongju·Sejong', '清州・世宗'] },
  CCN: { lat: 37.8846, lng: 127.7168, r: 'chuncheon', home: true, t: ['춘천', '春川', 'Chuncheon', '春川'] },
  WJU: { lat: 37.3177, lng: 127.9198, r: 'wonju', home: true, t: ['원주', '原州', 'Wonju', '原州'] },
  GNH: { lat: 37.764, lng: 128.899, r: 'gangneung', home: true, t: ['강릉', '江陵', 'Gangneung', '江陵'] },
  JNH: { lat: 35.8497, lng: 127.1617, r: 'jeonju', home: true, t: ['전주', '全州', 'Jeonju', '全州'] },
  GSH: { lat: 35.9908, lng: 126.7117, r: 'gunsan', home: true, t: ['군산', '群山', 'Gunsan', '群山'] },
  MPH: { lat: 34.7915, lng: 126.3866, r: 'mokpo', home: true, t: ['목포', '木浦', 'Mokpo', '木浦'] },
  GPH: { lat: 37.8146, lng: 127.5106, r: 'gapyeong', home: true, t: ['가평', '加平', 'Gapyeong', '加平'] },
  NHH: { lat: 34.8368, lng: 127.8918, r: 'namhae', home: true, t: ['남해', '南海', 'Namhae', '南海'] },
  PJH: { lat: 37.8546, lng: 126.7878, r: 'paju', home: true, t: ['파주', '坡州', 'Paju', '坡州'] },
  ADH: { lat: 36.5630, lng: 128.6970, r: 'andong', home: true, t: ['안동', '安东', 'Andong', '安東'] },
  DMH: { lat: 35.3210, lng: 126.9860, r: 'damyang', home: true, t: ['담양', '潭阳', 'Damyang', '潭陽'] },
  TYH: { lat: 34.8810, lng: 128.4140, r: 'tongyeong', home: true, t: ['통영', '统营', 'Tongyeong', '統営'] },
  SCB: { lat: 38.1898, lng: 128.6008, r: 'sokcho', home: true, t: ['속초', '束草', 'Sokcho', '束草'] },
  DYH: { lat: 36.9670, lng: 128.3420, r: 'danyang', home: true, t: ['단양', '丹阳', 'Danyang', '丹陽'] },
  YSH: { lat: 34.753, lng: 127.747, r: 'yeosu', home: true, t: ['여수', '丽水', 'Yeosu', '麗水'] },
  PHG: { lat: 36.0718, lng: 129.3418, r: 'pohang', home: true, t: ['포항', '浦项', 'Pohang', '浦項'] },
  GJH: { lat: 35.7983, lng: 129.1386, r: 'gyeongju', home: true, t: ['경주', '庆州', 'Gyeongju', '慶州'] },
  ULS: { lat: 35.5513, lng: 129.1384, r: 'ulsan', home: true, t: ['울산', '蔚山', 'Ulsan', '蔚山'] },
  CWN: { lat: 35.2335, lng: 128.6807, r: null, home: true, t: ['창원', '昌原', 'Changwon', '昌原'] },
  JJH: { lat: 33.4996, lng: 126.5312, r: 'jeju', home: true, t: ['제주', '济州', 'Jeju', '済州'] }
});
for (const c of Object.keys(AIRPORTS)) AIRPORTS[c].cc = 'kr';
for (const [c, v] of Object.entries(OVD.airports)) AIRPORTS[c] = v;   // 해외 공항: to = { 지역: 공항→도심 분 }
// Where to stay: candidate neighbourhoods per region with station / access notes.
const STAYS = [
  ['myeongdong', 'seoul', 37.5609, 126.9863, ['명동', '明洞', 'Myeongdong', '明洞'], ['명동역 · 4호선', '明洞站 · 4号线', 'Myeong-dong Stn · Line 4', '明洞駅 · 4号線']],
  ['jongno', 'seoul', 37.5701, 126.9827, ['종로·광화문', '钟路·光化门', 'Jongno & Gwanghwamun', '鍾路・光化門'], ['종각역 · 1호선', '钟阁站 · 1号线', 'Jonggak Stn · Line 1', '鍾閣駅 · 1号線']],
  ['hongdae', 'seoul', 37.5572, 126.9245, ['홍대', '弘大', 'Hongdae', '弘大'], ['홍대입구역 · 2호선·공항철도', '弘大入口站 · 2号线·机场快线', 'Hongik Univ. Stn · Line 2 & AREX', '弘大入口駅 · 2号線・空港鉄道']],
  ['dongdaemun', 'seoul', 37.5665, 127.0092, ['동대문', '东大门', 'Dongdaemun', '東大門'], ['동대문역사문화공원역 · 2·4·5호선', '东大门历史文化公园站 · 2·4·5号线', 'DDP Stn · Lines 2, 4, 5', '東大門歴史文化公園駅 · 2・4・5号線']],
  ['seongsu', 'seoul', 37.5446, 127.0557, ['성수', '圣水', 'Seongsu', '聖水'], ['성수역 · 2호선', '圣水站 · 2号线', 'Seongsu Stn · Line 2', '聖水駅 · 2号線']],
  ['gangnam', 'seoul', 37.4979, 127.0276, ['강남', '江南', 'Gangnam', '江南'], ['강남역 · 2호선·신분당선', '江南站 · 2号线·新盆唐线', 'Gangnam Stn · Line 2 & Sinbundang', '江南駅 · 2号線・新盆唐線']],
  ['yeouido', 'seoul', 37.5216, 126.9243, ['여의도', '汝矣岛', 'Yeouido', '汝矣島'], ['여의도역 · 5·9호선', '汝矣岛站 · 5·9号线', 'Yeouido Stn · Lines 5, 9', '汝矣島駅 · 5・9号線']],
  ['jamsil', 'seoul', 37.5133, 127.1001, ['잠실', '蚕室', 'Jamsil', '蚕室'], ['잠실역 · 2·8호선', '蚕室站 · 2·8号线', 'Jamsil Stn · Lines 2, 8', '蚕室駅 · 2・8号線']],
  ['haeundae', 'busan', 35.1631, 129.1635, ['해운대', '海云台', 'Haeundae', '海雲台'], ['해운대역 · 2호선', '海云台站 · 2号线', 'Haeundae Stn · Line 2', '海雲台駅 · 2号線']],
  ['seomyeon', 'busan', 35.1577, 129.0596, ['서면', '西面', 'Seomyeon', '西面'], ['서면역 · 1·2호선', '西面站 · 1·2号线', 'Seomyeon Stn · Lines 1, 2', '西面駅 · 1・2号線']],
  ['nampo', 'busan', 35.0980, 129.0306, ['남포동', '南浦洞', 'Nampo-dong', '南浦洞'], ['남포역 · 1호선', '南浦站 · 1号线', 'Nampo Stn · Line 1', '南浦駅 · 1号線']],
  ['gwangalli', 'busan', 35.1532, 129.1186, ['광안리', '广安里', 'Gwangalli', '広安里'], ['광안역 · 2호선', '广安站 · 2号线', 'Gwangan Stn · Line 2', '広安駅 · 2号線']],
  ['jejucity', 'jeju', 33.4890, 126.4980, ['제주 시내', '济州市区', 'Jeju City', '済州市内'], ['제주공항 차로 10분', '距济州机场车程 10 分钟', '10 min drive from the airport', '済州空港から車で10分']],
  ['aewol', 'jeju', 33.4630, 126.3100, ['애월', '涯月', 'Aewol', '涯月'], ['해안도로 · 렌터카 추천', '海岸公路 · 建议租车', 'Coast road · car recommended', '海岸道路 · レンタカー推奨']],
  ['jungmun', 'jeju', 33.2490, 126.4120, ['중문', '中文', 'Jungmun', '中文'], ['리조트 단지 · 공항버스 600번', '度假区 · 机场巴士 600 路', 'Resort area · airport bus 600', 'リゾート地区 · 空港バス600番']],
  ['seogwipo', 'jeju', 33.2490, 126.5600, ['서귀포', '西归浦', 'Seogwipo', '西帰浦'], ['서귀포 시내 · 올레시장 근처', '西归浦市区 · 近每日偶来市场', 'Downtown Seogwipo · near Olle Market', '西帰浦市内 · オルレ市場の近く']],
  ['seongsan', 'jeju', 33.4580, 126.9300, ['성산', '城山', 'Seongsan', '城山'], ['성산항 · 우도 배편', '城山港 · 去牛岛的船', 'Seongsan port · Udo ferry', '城山港 · 牛島行きの船']],
  ['gj_down', 'gyeongju', 35.8380, 129.2100, ['경주 시내', '庆州市区', 'Downtown Gyeongju', '慶州市内'], ['황리단길 · 버스 터미널 근처', '皇理团路 · 近巴士客运站', 'Hwangnidan-gil · near bus terminal', '皇理団通り · バスターミナル近く']],
  ['gj_bomun', 'gyeongju', 35.8420, 129.2850, ['보문단지', '普门园区', 'Bomun Lake', '普門団地'], ['호수 리조트 · 택시 이동', '湖边度假区 · 打车', 'Lakeside resorts · taxi', '湖畔リゾート · タクシー']],
  ['gn_station', 'gangneung', 37.7640, 128.8990, ['강릉역', '江陵站', 'Gangneung Stn', '江陵駅'], ['KTX 강릉역', 'KTX 江陵站', 'KTX Gangneung Stn', 'KTX江陵駅']],
  ['gn_gyeongpo', 'gangneung', 37.7950, 128.9080, ['경포', '镜浦', 'Gyeongpo', '鏡浦'], ['해변 호텔 · 택시 10분', '海边酒店 · 打车 10 分钟', 'Beach hotels · 10 min taxi', '海辺ホテル · タクシー10分']],
  ['jn_hanok', 'jeonju', 35.8150, 127.1530, ['한옥마을', '韩屋村', 'Hanok Village', '韓屋村'], ['한옥 스테이 · 전주역 택시 15분', '韩屋民宿 · 全州站打车 15 分钟', 'Hanok stays · 15 min taxi from station', '韓屋ステイ · 全州駅からタクシー15分']],
  ['ys_expo', 'yeosu', 34.7530, 127.7470, ['여수엑스포역', '丽水世博站', 'Yeosu Expo Stn', '麗水エキスポ駅'], ['KTX 종착역 · 오동도 도보', 'KTX 终点站 · 步行到梧桐岛', 'KTX terminus · walk to Odongdo', 'KTX終点駅 · 梧桐島へ徒歩']],
  ['ys_dolsan', 'yeosu', 34.7280, 127.7430, ['돌산', '突山', 'Dolsan', '突山'], ['오션뷰 호텔 · 케이블카 근처', '海景酒店 · 近缆车', 'Sea-view hotels · near cable car', 'オーシャンビュー · ケーブルカー近く']],
  ['gs_down', 'gunsan', 35.9870, 126.7120, ['군산 원도심', '群山旧城', 'Old Town Gunsan', '群山旧市街'], ['근대역사박물관 · 원도심 걸어서', '近代历史博物馆 · 步行游旧城', 'Walk the old town', '旧市街を徒歩で']],
  ['gs_island', 'gunsan', 35.8114, 126.4130, ['선유도', '仙游岛', 'Seonyudo', '仙遊島'], ['고군산군도 펜션 · 차 이동', '古群山民宿 · 需开车', 'Island stays · car needed', '島の宿 · 車が便利']],
  ['mp_station', 'mokpo', 34.7915, 126.3866, ['목포역·원도심', '木浦站·旧城', 'Mokpo Stn & Old Town', '木浦駅・旧市街'], ['KTX 목포역 · 원도심 걸어서', 'KTX 木浦站 · 步行到旧城', 'KTX Mokpo Stn · walk to old town', 'KTX木浦駅 · 旧市街へ徒歩']],
  ['mp_hadang', 'mokpo', 34.7950, 126.4320, ['하당·평화광장', '下塘·和平广场', 'Hadang & Peace Plaza', '下塘・平和広場'], ['바다분수 야경 · 택시 약 15분', '海上喷泉夜景 · 打车约 15 分钟', 'Fountain shows · about 15 min by taxi', '噴水の夜景 · タクシー約15分']],
  ['dy_town', 'danyang', 36.9846, 128.3654, ['단양읍 시내', '丹阳邑市区', 'Danyang Town', '丹陽邑市内'], ['구경시장·잔도 걸어서 · 단양역 택시 약 10분', '步行到市场与栈道 · 丹阳站打车约 10 分钟', 'Walk to the market and trail · about 10 min taxi from Danyang Stn', '市場・桟道へ徒歩 · 丹陽駅からタクシー約10分']],
  ['dy_station', 'danyang', 36.9670, 128.3420, ['단양역', '丹阳站', 'Danyang Stn', '丹陽駅'], ['KTX-이음 단양역 · 도담삼봉 차 약 10분', 'KTX-EUM 丹阳站 · 开车约 10 分钟到岛潭三峰', 'KTX-EUM Danyang Stn · about 10 min drive to Dodamsambong', 'KTX-イウム丹陽駅 · 島潭三峰へ車約10分']],
  ['ph_yeongil', 'pohang', 36.0560, 129.3790, ['영일대', '迎日台', 'Yeongildae', '迎日台'], ['해변 호텔 · 죽도시장 택시 약 10분', '海边酒店 · 打车约 10 分钟到竹岛市场', 'Beach hotels · about 10 min taxi to Jukdo Market', '海辺ホテル · チュクト市場へタクシー約10分']],
  ['ph_station', 'pohang', 36.0718, 129.3418, ['포항역', '浦项站', 'Pohang Stn', '浦項駅'], ['KTX 포항역 · 시내·호미곶은 차 이동', 'KTX 浦项站 · 市区和虎尾串需开车', 'KTX Pohang Stn · drive to town and Homigot', 'KTX浦項駅 · 市内・虎尾串へは車']],
  ['sc_stay_beach', 'sokcho', 38.1910, 128.6010, ['속초해수욕장·고속버스터미널 주변', '束草海水浴场·高速巴士站周边', 'Sokcho Beach & Express Bus Terminal area', '束草海水浴場・高速バスターミナル周辺'], ['버스 도착 후 바로 해변, 남쪽 대포항도 가까워요', '下车即到海滩，离南边大浦港也近', 'Steps from the beach and bus terminal, close to Daepo Port', 'ビーチとバスターミナルのすぐそば、大浦港にも近い']],
  ['sc_stay_central', 'sokcho', 38.2050, 128.5915, ['속초관광수산시장·중앙동 주변', '束草观光水产市场·中央洞周边', 'Fishery Market & Jungang-dong area', '束草観光水産市場・中央洞周辺'], ['시장·갯배·영금정을 걸어서 묶기 좋아요', '步行可到市场、渡船和灵琴亭', 'Walk to the market, Gaetbae ferry and Yeonggeumjeong', '市場・渡し船・霊琴亭へ歩いて回れる']],
  ['dg_stay_dongdaegu', 'daegu', 35.8797, 128.6286, ['동대구역 주변', '东大邱站周边', 'Around Dongdaegu Station', '東大邱駅周辺'], ['KTX 도착역 바로 앞, 팔공산·수성못 이동이 편해요', 'KTX到达站前，去八公山、寿城池方便', 'Right by the KTX station, easy to Palgongsan and Suseongmot', 'KTX駅前、八公山・寿城池へ便利']],
  ['dg_stay_dongseongno', 'daegu', 35.8690, 128.5950, ['동성로·반월당', '东城路·半月堂', 'Dongseong-ro & Banwoldang', '東城路・半月堂'], ['근대골목·서문시장·찜갈비 골목까지 걸어서 다녀요', '步行可到近代胡同、西门市场、炖排骨胡同', 'Walk to the modern alleys, Seomun Market and jjimgalbi alley', '近代路地・西門市場・チムカルビ路地へ徒歩圏']],
  ['cc_stay_station', 'chuncheon', 37.8846, 127.7168, ["춘천역 주변", "春川站周边", "Chuncheon Station area", "春川駅周辺"], ["ITX·전철 도착 후 바로, 소양강 스카이워크도 가까워요", "下车即到，离昭阳江天空步道也近", "Right by ITX/subway arrivals, near Soyanggang Skywalk", "ITX・電車ですぐ、昭陽江スカイウォークにも近い"]],
  ['cc_stay_myeongdong', 'chuncheon', 37.8805, 127.729, ["명동·중앙로 주변", "明洞·中央路周边", "Myeongdong & Jungang-ro area", "明洞・中央路周辺"], ["닭갈비골목·명동 거리·중앙시장을 걸어서 묶기 좋아요", "步行可到鸡排街、明洞街和中央市场", "Walk to Dakgalbi Street, Myeongdong and Jungang Market", "タッカルビ通り・明洞・中央市場へ歩いて回れる"]],
  ['ty_stay_ganguan', 'tongyeong', 34.8445, 128.4255, ["강구안·통영중앙시장 주변", "江口岸·统营中央市场周边", "Gangguan & Jungang Market area", "江口岸・統営中央市場周辺"], ["동피랑·통제영·디피랑을 걸어서 다녀요", "步行可到东皮郎、统制营和Dpirang", "Walk to Dongpirang, Tongjeyeong and Dpirang", "東ピラン・統制営・ディピランへ徒歩圏"]],
  ['ty_stay_donam', 'tongyeong', 34.827, 128.4215, ["도남동 관광단지 (케이블카·루지) 주변", "道南洞旅游区（缆车·滑车）周边", "Donam-dong resort area (cable car & luge)", "道南洞観光団地（ケーブルカー・リュージュ）周辺"], ["아침 일찍 케이블카·루지 타기 좋아요", "适合一早坐缆车、玩滑车", "Easy early start for the cable car and luge", "朝一番のケーブルカー・リュージュに便利"]],
  ['ul_stay_samsan', 'ulsan', 35.539, 129.337, ["태화강역·삼산동 주변", "太和江站·三山洞周边", "Taehwagang Station & Samsan-dong area", "太和江駅・三山洞周辺"], ["태화강 국가정원·장생포로 가기 편한 시내 중심", "去太和江国家庭园和长生浦都方便的市中心", "Central base for Taehwagang Garden and Jangsaengpo", "太和江国家庭園・長生浦へ行きやすい市中心"]],
  ['ul_stay_ilsan', 'ulsan', 35.4975, 129.43, ["일산해수욕장 주변", "日山海水浴场周边", "Ilsan Beach area", "日山海水浴場周辺"], ["대왕암공원·방어진 활어센터를 걸어서 묶기 좋아요", "步行可到大王岩公园和方鱼津活鱼中心", "Walk to Daewangam Park and Bangeojin fish market", "大王岩公園・方魚津活魚センターへ歩いて回れる"]],
  ['dm_stay_juknokwon', 'damyang', 35.3245, 126.989, ["담양읍 죽녹원·관방제림 주변", "潭阳邑竹绿苑·官防堤林周边", "Damyang-eup (Juknokwon & Gwanbangjerim)", "潭陽邑 竹緑苑・官防堤林周辺"], ["죽녹원·관방제림·담양 국수거리를 걸어서 묶기 좋아요", "步行可到竹绿苑、官防堤林和面条街", "Walk to Juknokwon, Gwanbangjerim and Noodle Street", "竹緑苑・官防堤林・ククス通りへ歩いて回れる"]],
  ['dm_stay_metaprovence', 'damyang', 35.3218, 126.9978, ["메타프로방스·메타세쿼이아길 주변", "Meta Provence·水杉林荫路周边", "Meta Provence & Metasequoia Road area", "メタプロバンス・メタセコイア並木道周辺"], ["아침 일찍 가로수길을 걷고 저녁엔 상점가를 둘러봐요", "清晨走林荫道，傍晚逛商街", "Early walks on the tree-lined road, evenings in the shops", "朝は並木道を歩き、夜は商店街を散策"]],
  ['gp_stay_station', 'gapyeong', 37.8146, 127.5106, ['가평역·가평읍 시내 주변', '加平站·加平邑市区周边', 'Gapyeong Station & town area', '加平駅・加平邑市街周辺'], ['남이섬·자라섬·레일바이크를 걸어서·버스로 묶기 좋아요', '步行或乘公交可去南怡岛、紫鳞岛和铁路自行车', 'Walk or bus to Nami, Jarasum and the rail bike', '南怡島・チャラ島・レールバイクへ徒歩やバスで']],
  ['gp_stay_cheongpyeong', 'gapyeong', 37.7353, 127.4265, ['청평역·청평호 주변', '清平站·清平湖周边', 'Cheongpyeong Station & lake area', '清平駅・清平湖周辺'], ['쁘띠프랑스·아침고요수목원으로 가기 편한 서쪽 거점', '去小法国村和晨静树木园都方便的西侧据点', 'Western base for Petite France and Morning Calm', 'プチフランス・朝の静かな樹木園へ行きやすい西側拠点']],
  ['ic_stay_dongincheon', 'incheon', 37.474, 126.625, ['인천역·동인천역 주변', '仁川站·东仁川站周边', 'Incheon & Dongincheon Station area', '仁川駅・東仁川駅周辺'], ['차이나타운·개항장·신포시장을 걸어서 묶기 좋아요', '步行可到中华街、开港场和新浦市场', 'Walk to Chinatown, the open port area and Sinpo Market', 'チャイナタウン・開港場・新浦市場へ歩いて回れる']],
  ['ic_stay_songdo', 'incheon', 37.3935, 126.64, ['송도 센트럴파크 주변', '松岛中央公园周边', 'Songdo Central Park area', '松島セントラルパーク周辺'], ['송도 센트럴파크 산책과 소래포구로 가기 편한 신도시', '方便散步松岛中央公园、去苏莱浦口的新城', 'New town base for Songdo Central Park and Sorae Port', '松島セントラルパーク散策と蘇莱浦口へ便利な新都市']],
  ['ad_stay_station', 'andong', 36.563, 128.697, ["안동역·안동버스터미널 주변 (송현동)", "安东站·安东客运站周边（松岘洞）", "Andong Station & bus terminal area", "安東駅・安東バスターミナル周辺（松峴洞）"], ["KTX 이음 역과 터미널이 붙어 있어 하회마을·서원 버스 타기 편해요", "KTX站与客运站相邻，去河回村和书院方便", "Rail and bus side by side for Hahoe and the academies", "KTX駅とターミナルが隣接、河回村・書院へ便利"]],
  ['ad_stay_oldtown', 'andong', 36.5655, 128.729, ["구 안동역·구시장 시내 주변 (운흥동)", "旧安东站·旧市场市区周边（云兴洞）", "Old town near the former station & Old Market", "旧安東駅・旧市場の市街周辺（雲興洞）"], ["찜닭골목·간고등어 식당과 월영교 야경으로 가기 편한 시내 거점", "去炖鸡巷和月映桥夜景都方便的市区据点", "Walk to Jjimdak Alley, taxi to Woryeonggyo at night", "チムダク通りへ徒歩、月映橋の夜景へも近い市街拠点"]],
  ['nh_stay_eup', 'namhae', 34.8368, 127.8918, ["남해읍 시내·남해공용터미널 주변", "南海邑市区·南海公用客运站周边", "Namhae-eup town & bus terminal area", "南海邑市街・南海共用ターミナル周辺"], ["남해전통시장을 걸어서 가고 버스 타기 편해요", "步行可到南海传统市场，乘公交方便", "Walk to Namhae Market, easy bus connections", "南海伝統市場へ徒歩、バスも便利"]],
  ['nh_stay_sangju', 'namhae', 34.7212, 127.9885, ["상주은모래비치 주변 (상주면)", "尚州银沙海滩周边（尚州面）", "Sangju Eunmorae Beach area (Sangju-myeon)", "サンジュ銀砂ビーチ周辺（尚州面）"], ["보리암 일출·남쪽 해안 드라이브에 가까워요", "离菩提庵日出和南部海岸自驾近", "Close to Boriam sunrise and the south coast drive", "菩提庵の日の出と南海岸ドライブに近い"]],
  ["dj_stay_station", "daejeon", 36.332, 127.434, ["대전역·원도심 주변 (동구·중구)", "大田站·旧城区周边（东区·中区）", "Daejeon Station & old downtown", "大田駅・旧市街周辺（東区・中区）"], ["KTX 역 앞이라 중앙시장·칼국수·성심당까지 걸어서 다니기 편해요", "KTX站前，步行可到中央市场和圣心堂", "Walk to Jungang Market, noodle houses and Sungsimdang", "KTX駅前、中央市場や聖心堂まで徒歩圏"]],
  ["dj_stay_yuseong", "daejeon", 36.354, 127.341, ["유성온천역 주변 (유성구 봉명동)", "儒城温泉站周边（儒城区凤鸣洞）", "Yuseong Oncheon Station area (Bongmyeong-dong)", "儒城温泉駅周辺（儒城区鳳鳴洞）"], ["족욕체험장이 가깝고 엑스포 권역·장태산으로 가기 편한 온천 거점", "靠近足浴场，去世博区和长泰山方便", "Near the foot spa, handy for the Expo area and Jangtaesan", "足湯が近く、エキスポ地区・長泰山へ便利な温泉拠点"]],
  ["wj_stay_station", "wonju", 37.3185, 127.919, ["원주역 주변 (무실동 남쪽)", "原州站周边", "Wonju Station area", "原州駅周辺"], ["KTX-이음 역에서 바로 묵고 한지테마파크·서쪽 명소로 나가기 편해요", "KTX站旁住宿，去韩纸主题公园和西部景点方便", "Stay by the KTX-Eum station, easy to head west", "KTX駅すぐ、韓紙テーマパークや西部の名所へ便利"]],
  ["wj_stay_downtown", "wonju", 37.348, 127.948, ["원주 원도심 (중앙시장·강원감영 주변)", "原州老城区（中央市场·江原监营周边）", "Downtown Wonju (Jungang Market & Gamyeong)", "原州旧市街（中央市場・江原監営周辺）"], ["시장 저녁과 강원감영 밤 산책을 걸어서 이어요", "步行可连接市场晚餐和监营夜游", "Walk from market dinner to the evening Gamyeong", "市場の夕食から監営の夜散歩まで徒歩"]],
  ["cj_stay_center", "cheongju", 36.635, 127.488, ["성안길·도심 주변 (상당구)", "城内街·市中心周边（上党区）", "Seongan-gil & downtown (Sangdang-gu)", "城内通り・都心周辺（上党区）"], ["삼겹살거리·육거리시장·수암골까지 걸어서나 짧은 택시로 다니기 편해요", "步行或短程出租车可到五花肉街、六岔路市场和寿岩谷", "Walk or take a short taxi to the pork belly street, Yukgeori Market and Suamgol", "サムギョプサル通り・六叉路市場・寿岩谷へ徒歩や短いタクシーで"]],
  ["cj_stay_terminal", "cheongju", 36.626, 127.432, ["청주고속버스터미널 주변 (흥덕구 가경동)", "清州高速巴士客运站周边（兴德区佳景洞）", "Cheongju Express Bus Terminal area (Gagyeong-dong)", "清州高速バスターミナル周辺（興徳区佳景洞）"], ["서울에서 버스로 오가기 편하고 오송역 방면으로 나가기 좋은 거점", "往返首尔的巴士方便，去五松站也顺路", "Handy for buses to Seoul and heading out toward Osong Station", "ソウル行きバスに便利で五松駅方面へも出やすい拠点"]],
  ["pj_stay_munsan", "paju", 37.8546, 126.788, ["문산역 주변 (문산읍)", "汶山站周边", "Munsan Station area", "汶山駅周辺"], ["경의중앙선 역 앞이라 아침 일찍 임진각 DMZ 매표소로 가기 편해요", "京义中央线站前，早上去临津阁DMZ售票处方便", "By the Gyeongui-Jungang Line, handy for an early Imjingak DMZ ticket", "京義中央線の駅前、朝早く臨津閣DMZ売り場へ便利"]],
  ["pj_stay_unjeong", "paju", 37.715, 126.755, ["운정신도시 주변 (운정역)", "云井新城周边（云井站）", "Unjeong New Town (Unjeong Station)", "雲井新都市周辺（雲井駅）"], ["헤이리·출판도시와 가깝고 서울로 돌아가기 쉬운 남쪽 거점", "靠近Heyri和出版城，回首尔方便", "Near Heyri and Book City, easy back to Seoul", "ヘイリ・出版都市に近くソウルへ戻りやすい"]],
  ["sc_stay_station", "suncheon", 34.945, 127.504, ["순천역 주변 (조곡동)", "顺天站周边（鸟谷洞）", "Suncheon Station area", "順天駅周辺"], ["KTX로 오가기 편하고 웃장까지 짧은 택시로 다니기 좋아요", "乘KTX往返方便，到上场乘短程出租车即可", "Handy for KTX arrivals and a short taxi to Utjang Market", "KTXで行き来しやすく、ウッチャン市場へもタクシーですぐ"]],
  ["sc_stay_bay", "suncheon", 34.925, 127.508, ["순천만·국가정원 주변 (오천동)", "顺天湾·国家庭园周边（梧川洞）", "Suncheonman Bay & National Garden area", "順天湾・国家庭園周辺"], ["국가정원·순천만습지를 아침 일찍 가기 좋은 거점", "便于清早前往国家庭园和顺天湾湿地", "A good base for early starts at the garden and wetland", "国家庭園・順天湾湿地へ朝早く行きやすい拠点"]],
  ["sw_stay_haenggung", "suwon", 37.28, 127.015, ["화성행궁·팔달문 주변 (팔달구)", "华城行宫·八达门周边（八达区）", "Hwaseong Haenggung & Paldalmun area (Paldal-gu)", "華城行宮・八達門周辺（八達区）"], ["행궁·시장·통닭거리가 걸어서 닿는 중심가", "行宫、市场和炸鸡街都在步行范围内的市中心", "Palace, markets and chicken street all within walking distance", "行宮・市場・チキン通りが徒歩圏の中心街"]],
  ["sw_stay_station", "suwon", 37.266, 127.001, ["수원역 주변 (팔달구)", "水原站周边（八达区）", "Suwon Station area (Paldal-gu)", "水原駅周辺（八達区）"], ["지하철·기차로 오가기 편하고 버스로 화성행궁까지 약 15분", "地铁和火车往返方便，乘公交约15分钟到华城行宫", "Easy by subway and train; about 15 min by bus to Hwaseong Haenggung", "地下鉄・列車で便利、バスで華城行宮まで約15分"]],
  ["nw_stay_gwanghanlu", "namwon", 35.404, 127.381, ["광한루원 주변", "广寒楼苑周边", "Gwanghalluwon area", "広寒楼苑周辺"], ["추어탕거리와 저녁 광한루원을 걸어서 다니기 좋아요", "步行即可前往泥鳅汤街和夜间的广寒楼苑", "Walk to the loach soup street and the garden in the evening", "チュオタン通りと夜の広寒楼苑を歩いて回れます"]],
  ["nw_stay_station", "namwon", 35.411, 127.361, ["남원역 주변", "南原站周边", "Namwon Station area", "南原駅周辺"], ["KTX 도착이 늦거나 아침 일찍 떠날 때 편해요", "适合KTX晚到或清早出发", "Handy for late KTX arrivals or early departures", "KTXの遅い到着や早朝の出発に便利"]],
  ["as_stay_onyang", "asan", 36.781, 127.002, ["온양온천역 주변", "温阳温泉站周边", "Onyangoncheon Station area", "温陽温泉駅周辺"], ["전철로 와서 온천탕과 시장을 걸어 다니기 좋아요", "乘地铁抵达后可步行前往温泉和市场", "Walk to the baths and market after arriving by train", "電車で着いて温泉と市場を歩いて回るのに便利"]],
  ["as_stay_ktx", "asan", 36.7945, 127.1045, ["천안아산역·아산역 주변", "天安牙山站·牙山站周边", "Cheonan-Asan and Asan station area", "天安牙山駅・牙山駅周辺"], ["KTX를 타기 편하고 1호선으로 온천에 갈 수 있어요", "方便乘坐KTX，可换乘1号线去温泉", "Handy for KTX, with Line 1 to the hot springs", "KTXに便利で、1号線で温泉へ行ける"]],
  ["by_stay_town", "buyeo", 36.2785, 126.9105, ["부여읍 터미널·정림사지 주변", "扶余邑客运站·定林寺址周边", "Buyeo town, terminal and Jeongnimsa area", "扶余邑のターミナル・定林寺址周辺"], ["버스로 와서 읍내 유적을 걸어 다니기 좋아요", "适合乘巴士前来、步行游览市区遗迹", "Good for bus arrivals and walking to the town sites", "バスで来て町の遺跡を歩いて回るのに便利"]],
  ["by_stay_gyuam", "buyeo", 36.304, 126.903, ["규암면 백제문화단지 주변", "窥岩面百济文化园区周边", "Gyuam, near Baekje Cultural Land", "窺岩面の百済文化団地周辺"], ["백제문화단지를 문 여는 시간부터 보기 좋은 거점 (차가 편해요)", "便于开园即游览百济文化园区（建议自驾）", "A base for visiting the Cultural Land at opening time; a car helps", "百済文化団地を開場から見る拠点（車が便利）"]],
  ["jc_stay_station", "jecheon", 37.1285, 128.2045, ["제천역 주변", "堤川站周边", "Jecheon Station area", "堤川駅周辺"], ["KTX로 오가기 편하고 시내 시장·의림지로 움직이기 좋아요", "乘KTX往返方便，便于前往市区市场和义林池", "Handy for KTX arrivals, the downtown market and Uirimji", "KTXで行き来しやすく、市内の市場や義林池へも便利"]],
  ["jc_stay_cheongpung", "jecheon", 37.001, 128.168, ["청풍호 주변 (청풍면)", "清风湖周边（清风面）", "Cheongpung Lake area", "清風湖周辺（清風面）"], ["케이블카와 문화유산단지를 아침부터 보기 좋은 거점 (차가 편해요)", "便于清早游览缆车和文化遗产园区（建议自驾）", "A base for early visits to the cable car and heritage complex; a car helps", "ケーブルカーと文化遺産団地を朝から回る拠点（車が便利）"]],
  ["pc_stay_sanjeong", "pocheon", 38.069, 127.317, ["산정호수 주변 (영북면)", "山井湖周边（永北面）", "Sanjeong Lake area (Yeongbuk-myeon)", "山井湖周辺（永北面）"], ["호수를 아침에 걷고 하늘다리 쪽으로 이어 가기 좋은 거점", "清晨环湖散步后前往天空桥方向的合适据点", "A base for morning lake walks and the Hantan River sights", "朝の湖散歩とハヌル橋方面に便利な拠点"]],
  ["pc_stay_town", "pocheon", 37.8945, 127.2, ["포천 시내 (신읍동)", "抱川市区（新邑洞）", "Central Pocheon (Sineup-dong)", "抱川市内（新邑洞）"], ["버스로 도착해 아트밸리·허브아일랜드 쪽으로 움직이기 좋은 중심가", "乘巴士抵达后前往艺术谷、香草岛较方便的市中心", "Town centre handy for bus arrivals, Art Valley and Herb Island", "バス到着後、アートバレーやハーブアイランドへ向かいやすい中心街"]],
  ["geoje_stay_gohyeon", "geoje", 34.885, 128.622, ["고현 시내·거제터미널 주변", "古县市区·巨济客运站周边", "Gohyeon downtown & Geoje bus terminal", "古県市内・巨済ターミナル周辺"], ["버스 도착과 시장·포로수용소 유적공원에 가까워요", "靠近客运站、市场和战俘营遗址公园", "Close to the bus terminal, market and POW camp park", "バス到着や市場・捕虜収容所跡に近い"]],
  ["geoje_stay_jisepo", "geoje", 34.83, 128.705, ["지세포·장승포 해안", "知世浦·长承浦海岸", "Jisepo & Jangseungpo coast", "知世浦・長承浦の海岸"], ["외도 유람선과 남쪽 해안 드라이브에 편해요", "方便乘外岛游船和南部海岸自驾", "Handy for Oedo cruises and the southern coast drive", "外島の遊覧船や南の海岸ドライブに便利"]],
  ["yangyang_stay_naksan", "yangyang", 38.12, 128.628, ["낙산해변 주변", "洛山海边周边", "Naksan Beach area", "洛山海辺周辺"], ["낙산사 일출과 항구 회센터를 걸어서 다녀요", "步行可到洛山寺日出和港口海鲜", "Walk to Naksansa sunrise and the port fish market", "洛山寺の日の出や港の刺身センターへ歩いて行ける"]],
  ["yangyang_stay_ingu", "yangyang", 37.971, 128.76, ["죽도·인구해변 주변", "竹岛·人邱海边周边", "Jukdo & Ingu beaches", "チュクト・人邱海辺周辺"], ["서핑 강습과 양리단길 카페·식당이 가까워요", "靠近冲浪课程和襄理团街咖啡餐厅", "Close to surf schools and Yangridan-gil cafés", "サーフィン教室やヤンリダンキルのカフェに近い"]],
  ["pyeongchang_stay_jinbu", "pyeongchang", 37.639, 128.562, ["진부역(오대산역) 주변", "珍富站（五台山站）周边", "Jinbu (Odaesan) Station area", "珍富（五台山）駅周辺"], ["KTX로 도착해 월정사·상원사로 가기 편해요", "乘KTX抵达，去月精寺、上院寺方便", "Arrive by KTX and head to Woljeongsa and Sangwonsa", "KTXで着いて月精寺・上院寺へ行きやすい"]],
  ["pyeongchang_stay_daegwallyeong", "pyeongchang", 37.68, 128.715, ["대관령면 횡계 시내", "大关岭面横溪市区", "Hoenggye town, Daegwallyeong", "大関嶺面横渓の市街"], ["양떼목장·삼양목장·발왕산에 가까워요", "靠近羊群牧场、三养牧场和发旺山", "Close to the sheep farm, Samyang Ranch and Balwangsan", "羊牧場・三養牧場・発旺山に近い"]],
  ["jeongseon_stay_town", "jeongseon", 37.38, 128.66, ["정선읍 시내 (아리랑시장 주변)", "旌善邑市区（阿里郎市场周边）", "Jeongseon town (near Arirang Market)", "旌善邑市内（アリラン市場周辺）"], ["5일장과 병방치 스카이워크로 가기 편해요", "去五日集市和丙放峙天空步道方便", "Handy for the five-day market and Byeongbangchi Skywalk", "五日市や丙放峙スカイウォークに行きやすい"]],
  ["jeongseon_stay_gohan", "jeongseon", 37.205, 128.84, ["고한·하이원 주변", "古汗·High1周边", "Gohan & High1 area", "古汗・ハイワン周辺"], ["하이원리조트·삼탄아트마인·민둥산에 가까워요", "靠近High1度假村、三炭艺术矿山和民屯山", "Close to High1 Resort, Samtan Art Mine and Mindungsan", "ハイワンリゾート・三炭アートマイン・民屯山に近い"]],
  ["taean_stay_anmyeon", "taean", 36.497, 126.34, ["안면도 꽃지해변 주변", "安眠岛花地海边周边", "Kkotji Beach, Anmyeondo", "安眠島コッチ海辺周辺"], ["꽃지 노을과 백사장항·안면암에 가까워요", "靠近花地日落、白沙场港和安眠庵", "Close to Kkotji sunsets, Baeksajang Port and Anmyeonam", "コッチの夕日や白沙場港・安眠庵に近い"]],
  ["taean_stay_mallipo", "taean", 36.786, 126.143, ["만리포해변 주변", "万里浦海边周边", "Mallipo Beach area", "万里浦海辺周辺"], ["천리포수목원·신두리 사구로 가기 편해요", "去千里浦树木园和新斗里沙丘方便", "Handy for Chollipo Arboretum and the Sinduri dunes", "千里浦樹木園や新斗里砂丘へ行きやすい"]],
  ["boryeong_stay_beach", "boryeong", 36.315, 126.513, ["대천해수욕장 주변", "大川海水浴场周边", "Daecheon Beach area", "大川海水浴場周辺"], ["해변·스카이바이크·대천항을 걸어서 다녀요", "步行可到海滩、空中自行车和大川港", "Walk to the beach, sky bike and Daecheon Port", "海辺・スカイバイク・大川港へ歩いて行ける"]],
  ["boryeong_stay_station", "boryeong", 36.344, 126.597, ["대천역·보령 시내 주변", "大川站·保宁市区周边", "Daecheon Station & downtown", "大川駅・保寧市内周辺"], ["열차로 도착해 시장과 성주산 쪽으로 가기 편해요", "乘火车抵达，去市场和圣住山方向方便", "Arrive by train; handy for the market and Seongjusan side", "列車で着いて市場や聖住山方面へ行きやすい"]],
  ["gongju_stay_old", "gongju", 36.457, 127.123, ["공주 원도심 (공산성·제민천 주변)", "公州老城区（公山城·济民川周边）", "Old Gongju (Gongsanseong & Jeminchon)", "公州旧市街（公山城・済民川周辺）"], ["공산성·왕릉원·산성시장을 걸어서 다녀요", "步行可到公山城、王陵园和山城市场", "Walk to Gongsanseong, the royal tombs and Sanseong Market", "公山城・王陵園・山城市場へ歩いて行ける"]],
  ["gongju_stay_terminal", "gongju", 36.47, 127.14, ["공주종합버스터미널 주변 (신관동)", "公州综合客运站周边（新官洞）", "Gongju bus terminal area (Singwan-dong)", "公州総合バスターミナル周辺（新官洞）"], ["버스로 도착해 금강을 건너 원도심으로 가기 편해요", "乘巴士抵达，过锦江去老城区方便", "Arrive by bus and cross the Geumgang to the old town", "バスで着いて錦江を渡り旧市街へ行きやすい"]],
  ["ganghwa_stay_town", "ganghwa", 37.747, 126.488, ["강화읍 시내 (터미널·풍물시장 주변)", "江华邑市区（客运站·风物市场周边）", "Ganghwa town (terminal & Pungmul Market)", "江華邑市内（ターミナル・風物市場周辺）"], ["고인돌·조양방직·시장을 가까이 다녀요", "靠近支石墓、朝阳纺织和市场", "Close to the dolmen, Joyang Bangjik and the market", "支石墓・朝陽紡織・市場に近い"]],
  ["ganghwa_stay_south", "ganghwa", 37.62, 126.46, ["화도면 (마니산·동막해변 주변)", "华道面（摩尼山·东幕海边周边）", "Hwado-myeon (Manisan & Dongmak Beach)", "華道面（摩尼山・東幕海辺周辺）"], ["마니산 등산과 갯벌 노을에 가까워요", "靠近摩尼山登山和滩涂日落", "Close to Manisan hikes and mudflat sunsets", "摩尼山登山や干潟の夕日に近い"]],
  ["jinju_stay_old", "jinju", 35.192, 128.085, ["진주성·중앙시장 주변", "晋州城·中央市场周边", "Around Jinjuseong & Jungang Market", "晋州城・中央市場周辺"], ["진주성 야경과 시장을 걸어서 다녀요", "步行可到晋州城夜景和市场", "Walk to the fortress night view and markets", "晋州城の夜景や市場へ歩いて行ける"]],
  ["jinju_stay_station", "jinju", 35.153, 128.118, ["진주역 주변 (가좌동)", "晋州站周边", "Jinju Station area", "晋州駅周辺"], ["KTX로 도착해 바로 쉬기 좋아요", "乘KTX抵达后就近休息", "Rest right after arriving by KTX", "KTX到着後すぐ休める"]],
  ["samcheok_stay_town", "samcheok", 37.44, 129.17, ["삼척 시내 (터미널·해수욕장 사이)", "三陟市区", "Samcheok town", "三陟市内"], ["죽서루·시장·해변을 다니기 편해요", "方便去竹西楼、市场和海滩", "Handy for Jukseoru, the market and beach", "竹西楼・市場・海辺に便利"]],
  ["samcheok_stay_jangho", "samcheok", 37.288, 129.315, ["장호항·용화 주변", "庄湖港·龙化周边", "Jangho & Yonghwa area", "荘湖港・龍化周辺"], ["케이블카와 남쪽 해안에 가까워요", "靠近缆车和南部海岸", "Close to the cable car and southern coast", "ケーブルカーと南の海岸に近い"]],
  ["yeongwol_stay_town", "yeongwol", 37.184, 128.462, ["영월읍 시내 (서부시장 주변)", "宁越邑市区", "Yeongwol town", "寧越邑市内"], ["청령포·장릉·시장을 가까이 다녀요", "靠近清泠浦、庄陵和市场", "Close to Cheongnyeongpo, Jangneung and the market", "清泠浦・荘陵・市場に近い"]],
  ["yeongwol_stay_donggang", "yeongwol", 37.19, 128.49, ["동강 주변", "东江周边", "Donggang riverside", "東江周辺"], ["래프팅과 천문대에 가까워요", "靠近漂流和天文台", "Close to rafting and the observatory", "ラフティングや天文台に近い"]],
  ["hadong_stay_hwagae", "hadong", 35.19, 127.624, ["화개장터 주변", "花开集市周边", "Hwagae Market area", "花開市場周辺"], ["쌍계사·차밭·벚꽃길에 가까워요", "靠近双溪寺、茶园和樱花路", "Close to Ssanggyesa, tea fields and cherry road", "双渓寺・茶畑・桜並木に近い"]],
  ["hadong_stay_town", "hadong", 35.066, 127.755, ["하동읍 시내", "河东邑市区", "Hadong town", "河東邑市内"], ["버스로 도착해 송림공원·시장을 걸어요", "乘巴士抵达，步行去松林公园和市场", "Arrive by bus; walk to the pine park and market", "バスで着いて松林公園や市場へ歩ける"]],
  ["boseong_stay_town", "boseong", 34.771, 127.08, ["보성읍 시내", "宝城邑市区", "Boseong town", "宝城邑市内"], ["차밭과 시장으로 가기 편해요", "去茶园和市场方便", "Handy for the tea fields and market", "茶畑や市場に行きやすい"]],
  ["boseong_stay_yulpo", "boseong", 34.678, 127.092, ["율포해변 주변", "栗浦海边周边", "Yulpo Beach area", "栗浦海辺周辺"], ["해변과 해수녹차탕에 가까워요", "靠近海滩和海水绿茶浴", "Close to the beach and tea spa", "海辺と海水緑茶湯に近い"]],
  ["yangpyeong_stay_town", "yangpyeong", 37.492, 127.49, ["양평역 주변", "杨平站周边", "Yangpyeong Station area", "楊平駅周辺"], ["전철로 도착해 시장·수목원에 가까워요", "乘地铁抵达，靠近市场和树木园", "Arrive by subway; close to the market and garden", "電車で着いて市場・植物園に近い"]],
  ["yangpyeong_stay_yangsu", "yangpyeong", 37.545, 127.32, ["양수역·두물머리 주변", "两水站·两水头周边", "Yangsu Station & Dumulmeori", "両水駅・両水頭周辺"], ["물안개 아침 산책에 좋아요", "适合晨雾散步", "Good for misty morning walks", "朝霧の散歩に向く"]],
  ["donghae_stay_mukho", "donghae", 37.548, 129.112, ["묵호항 주변", "墨湖港周边", "Mukho Port area", "墨湖港周辺"], ["논골담길·스카이밸리·어시장을 걸어요", "步行可到论谷墙路、天空谷和鱼市", "Walk to Nongol-damgil, Sky Valley and the fish market", "ノンゴルダムキル・スカイバレー・魚市場へ歩ける"]],
  ["donghae_stay_station", "donghae", 37.495, 129.12, ["동해역·천곡동 주변", "东海站·天谷洞周边", "Donghae Station & Cheongok-dong", "東海駅・天谷洞周辺"], ["KTX로 도착해 추암·시내에 가까워요", "乘KTX抵达，靠近湫岩和市区", "Arrive by KTX; close to Chuam and downtown", "KTXで着いて湫岩・市内に近い"]],
  ["gurye_stay_town", "gurye", 35.206, 127.463, ["구례읍 시내", "求礼邑市区", "Gurye town", "求礼邑市内"], ["5일장과 사성암·화엄사로 가기 편해요", "去五日集市、四圣庵和华严寺方便", "Handy for the market, Saseongam and Hwaeomsa", "五日市や四聖庵・華厳寺に行きやすい"]],
  ["gurye_stay_hwaeom", "gurye", 35.252, 127.493, ["화엄사 입구", "华严寺入口", "Hwaeomsa entrance", "華厳寺入口"], ["아침 절 산책과 지리산 등산에 좋아요", "适合清晨游寺和登智异山", "Good for early temple walks and Jirisan hikes", "朝の寺散歩や智異山登山に向く"]],
  ["goseong_stay_ganseong", "goseong", 38.378, 128.468, ["간성·거진 주변", "杆城·巨津周边", "Ganseong & Geojin", "杆城・巨津周辺"], ["통일전망대와 화진포에 가까워요", "Close to the observatory and Hwajinpo", "Close to the observatory and Hwajinpo", "Close to the observatory and Hwajinpo"]],
  ["goseong_stay_south", "goseong", 38.29, 128.548, ["아야진·토성면 해변", "鹅也津海边", "Ayajin & Toseong coast", "アヤジン海辺"], ["속초와 가깝고 해변 산책이 편해요", "Near Sokcho with easy beach walks", "Near Sokcho with easy beach walks", "Near Sokcho with easy beach walks"]],
  ["inje_stay_town", "inje", 38.068, 128.17, ["인제읍 시내", "麟蹄邑市区", "Inje town", "麟蹄邑市内"], ["자작나무숲과 래프팅에 가까워요", "Close to the birch forest and rafting", "Close to the birch forest and rafting", "Close to the birch forest and rafting"]],
  ["inje_stay_yongdae", "inje", 38.2, 128.35, ["용대리·백담 입구", "龙垈里", "Yongdae-ri & Baekdam entrance", "龍垈里"], ["백담사와 설악산에 가까워요", "Close to Baekdamsa and Seoraksan", "Close to Baekdamsa and Seoraksan", "Close to Baekdamsa and Seoraksan"]],
  ["hongcheon_stay_town", "hongcheon", 37.696, 127.887, ["홍천읍 시내", "洪川邑市区", "Hongcheon town", "洪川邑市内"], ["수타사·시장에 가까워요", "Close to Sutasa and the market", "Close to Sutasa and the market", "Close to Sutasa and the market"]],
  ["hongcheon_stay_vivaldi", "hongcheon", 37.646, 127.683, ["비발디파크 주변", "维瓦尔第公园周边", "Vivaldi Park area", "ヴィヴァルディパーク周辺"], ["리조트와 알파카월드에 가까워요", "Close to the resort and Alpaca World", "Close to the resort and Alpaca World", "Close to the resort and Alpaca World"]],
  ["gangjin_stay_town", "gangjin", 34.642, 126.768, ["강진읍 시내", "康津邑市区", "Gangjin town", "康津邑市内"], ["영랑생가·시장을 걸어서 다녀요", "Walk to the poet's house and market", "Walk to the poet's house and market", "Walk to the poet's house and market"]],
  ["gangjin_stay_doam", "gangjin", 34.585, 126.765, ["도암면 (다산초당 주변)", "道岩面", "Doam (near Dasan Chodang)", "道岩面"], ["다산초당·백련사·가우도에 가까워요", "Close to Dasan Chodang, Baengnyeonsa and Gaudo", "Close to Dasan Chodang, Baengnyeonsa and Gaudo", "Close to Dasan Chodang, Baengnyeonsa and Gaudo"]],
  ["haenam_stay_town", "haenam", 34.573, 126.598, ["해남읍 시내", "海南邑市区", "Haenam town", "海南邑市内"], ["대흥사·녹우당으로 가기 편해요", "Handy for Daeheungsa and Nogudang", "Handy for Daeheungsa and Nogudang", "Handy for Daeheungsa and Nogudang"]],
  ["haenam_stay_ttangkkeut", "haenam", 34.3, 126.527, ["땅끝마을", "土末村", "Ttangkkeut Village", "地の果て村"], ["땅끝 해돋이와 미황사에 가까워요", "Close to Land's End sunrise and Mihwangsa", "Close to Land's End sunrise and Mihwangsa", "Close to Land's End sunrise and Mihwangsa"]],
  ["wando_stay_port", "wando", 34.313, 126.757, ["완도항 주변", "莞岛港周边", "Wando Port area", "莞島港周辺"], ["청산도 배 타기와 완도타워에 가까워요", "Close to ferries and Wando Tower", "Close to ferries and Wando Tower", "Close to ferries and Wando Tower"]],
  ["wando_stay_sinji", "wando", 34.322, 126.835, ["신지 명사십리", "新智明沙十里", "Sinji Myeongsasimni", "新智明沙十里"], ["해변 숙박에 좋아요", "Good for a beach stay", "Good for a beach stay", "Good for a beach stay"]],
  ["jindo_stay_town", "jindo", 34.487, 126.263, ["진도읍 시내", "珍岛邑市区", "Jindo town", "珍島邑市内"], ["운림산방·진돗개테마파크에 가까워요", "Close to Unrim Sanbang and the dog park", "Close to Unrim Sanbang and the dog park", "Close to Unrim Sanbang and the dog park"]],
  ["jindo_stay_bridge", "jindo", 34.565, 126.31, ["진도대교·녹진 주변", "珍岛大桥周边", "Jindo Bridge area", "珍島大橋周辺"], ["울돌목과 해남 오가기에 편해요", "Handy for Uldolmok and Haenam", "Handy for Uldolmok and Haenam", "Handy for Uldolmok and Haenam"]],
  ["gochang_stay_town", "gochang", 35.434, 126.702, ["고창읍 시내", "高敞邑市区", "Gochang town", "高敞邑市内"], ["읍성·고인돌에 가까워요", "Close to the fortress and dolmens", "Close to the fortress and dolmens", "Close to the fortress and dolmens"]],
  ["gochang_stay_seonun", "gochang", 35.505, 126.597, ["선운사 입구", "禅云寺入口", "Seonunsa entrance", "禅雲寺入口"], ["아침 절 산책과 장어 거리에 가까워요", "Close to the temple and eel street", "Close to the temple and eel street", "Close to the temple and eel street"]],
  ["buan_stay_gyeokpo", "buan", 35.624, 126.472, ["격포항 주변", "格浦港周边", "Gyeokpo Port area", "格浦港周辺"], ["채석강 노을을 걸어서 봐요", "Walk to the Chaeseokgang sunset", "Walk to the Chaeseokgang sunset", "Walk to the Chaeseokgang sunset"]],
  ["buan_stay_town", "buan", 35.73, 126.733, ["부안읍 시내", "扶安邑市区", "Buan town", "扶安邑市内"], ["버스로 도착해 쉬기 좋아요", "Easy rest after arriving by bus", "Easy rest after arriving by bus", "Easy rest after arriving by bus"]],
  ["muju_stay_resort", "muju", 35.89, 127.739, ["덕유산리조트 주변", "德裕山度假村周边", "Deogyusan Resort area", "徳裕山リゾート周辺"], ["곤돌라와 구천동 계곡에 가까워요", "Close to the gondola and valley", "Close to the gondola and valley", "Close to the gondola and valley"]],
  ["muju_stay_town", "muju", 36.007, 127.661, ["무주읍 시내", "茂朱邑市区", "Muju town", "茂朱邑市内"], ["반디랜드·시장·와인동굴에 가까워요", "Close to Bandi Land, the market and wine cave", "Close to Bandi Land, the market and wine cave", "Close to Bandi Land, the market and wine cave"]],
  ["iksan_stay_station", "iksan", 35.941, 126.948, ["익산역 주변", "益山站周边", "Iksan Station area", "益山駅周辺"], ["KTX로 도착해 바로 쉬기 좋아요", "Rest right after arriving by KTX", "Rest right after arriving by KTX", "Rest right after arriving by KTX"]],
  ["iksan_stay_geumma", "iksan", 36.005, 127.055, ["금마면 (서동공원 주변)", "金马面", "Geumma (near Seodong Park)", "金馬面"], ["미륵사지·왕궁리에 가까워요", "Close to Mireuksa and Wanggung-ri", "Close to Mireuksa and Wanggung-ri", "Close to Mireuksa and Wanggung-ri"]],
  ["yeongju_stay_station", "yeongju", 36.811, 128.624, ["영주역·시내", "荣州站·市区", "Yeongju Station & downtown", "栄州駅・市内"], ["기차로 도착해 시내 골목을 걸어요", "Arrive by train and walk downtown", "Arrive by train and walk downtown", "Arrive by train and walk downtown"]],
  ["yeongju_stay_sunheung", "yeongju", 36.93, 128.58, ["순흥면 (소수서원·선비촌)", "顺兴面", "Sunheung (Sosu Seowon)", "順興面"], ["선비촌 한옥 숙박 · 부석사에 가까워요", "Hanok stays near Buseoksa", "Hanok stays near Buseoksa", "Hanok stays near Buseoksa"]],
  ["mungyeong_stay_saejae", "mungyeong", 36.755, 128.085, ["문경새재 입구", "闻庆鸟岭入口", "Saejae entrance", "聞慶セジェ入口"], ["아침 새재길 산책에 좋아요", "Good for an early Saejae walk", "Good for an early Saejae walk", "Good for an early Saejae walk"]],
  ["mungyeong_stay_jeomchon", "mungyeong", 36.588, 128.193, ["점촌 시내", "店村市区", "Jeomchon downtown", "店村市内"], ["버스로 도착해 시장에 가까워요", "Close to the market after arriving by bus", "Close to the market after arriving by bus", "Close to the market after arriving by bus"]],
  ["yeongdeok_stay_ganggu", "yeongdeok", 36.36, 129.387, ["강구항 주변", "江口港周边", "Ganggu Port area", "江口港周辺"], ["대게거리를 걸어서 다녀요", "Walk to snow-crab street", "Walk to snow-crab street", "Walk to snow-crab street"]],
  ["yeongdeok_stay_coast", "yeongdeok", 36.43, 129.41, ["창포·해맞이공원 해안", "菖蒲海岸", "Changpo coast", "菖蒲海岸"], ["해돋이와 풍차 전망에 가까워요", "Close to sunrise and wind-farm views", "Close to sunrise and wind-farm views", "Close to sunrise and wind-farm views"]],
  ["uljin_stay_town", "uljin", 36.993, 129.4, ["울진읍 시내", "蔚珍邑市区", "Uljin town", "蔚珍邑市内"], ["성류굴·망양정·죽변에 가까워요", "Close to the cave, pavilion and Jukbyeon", "Close to the cave, pavilion and Jukbyeon", "Close to the cave, pavilion and Jukbyeon"]],
  ["uljin_stay_hupo", "uljin", 36.679, 129.452, ["후포항 주변", "厚浦港周边", "Hupo Port area", "厚浦港周辺"], ["스카이워크와 대게 식당에 가까워요", "Close to the skywalk and crab restaurants", "Close to the skywalk and crab restaurants", "Close to the skywalk and crab restaurants"]],
  ["miryang_stay_town", "miryang", 35.49, 128.75, ["밀양 시내 (영남루 주변)", "密阳市区", "Downtown (near Yeongnamnu)", "密陽市内"], ["영남루 야경과 시장을 걸어요", "Walk to the pavilion night view and market", "Walk to the pavilion night view and market", "Walk to the pavilion night view and market"]],
  ["miryang_stay_sannae", "miryang", 35.57, 128.975, ["산내면 (얼음골 주변)", "山内面", "Sannae (near Ice Valley)", "山内面"], ["케이블카·표충사에 가까워요", "Close to the cable car and Pyochungsa", "Close to the cable car and Pyochungsa", "Close to the cable car and Pyochungsa"]],
  ["seosan_stay", "seosan", 36.781, 126.452, ["서산 시내 (터미널 주변)", "瑞山市区（客运站周边）", "Seosan downtown", "瑞山市内（ターミナル周辺）"], ["해미읍성·마애불로 가기 편해요", "去海美和磨崖佛方便", "Handy for Haemi and the Buddha triad", "海美・磨崖仏へ行きやすい"]],
  ["seosan_stay2", "seosan", 36.713, 126.549, ["해미읍성 주변", "海美邑城周边", "Around Haemieupseong", "海美邑城周辺"], ["읍성 야경과 개심사에 가까워요", "靠近邑城夜景和开心寺", "Close to the fortress and Gaesimsa", "邑城の夜景や開心寺に近い"]],
  ["yeoju_stay", "yeoju", 37.296, 127.64, ["여주 시내", "骊州市区", "Yeoju downtown", "驪州市内"], ["신륵사·시장을 다니기 편해요", "去神勒寺和市场方便", "Handy for Silleuksa and the market", "神勒寺・市場に行きやすい"]],
  ["yeoju_stay2", "yeoju", 37.282, 127.65, ["여주역 주변", "骊州站周边", "Yeoju Station area", "驪州駅周辺"], ["전철로 도착해 바로 쉬어요", "乘地铁抵达后就近休息", "Rest right after arriving by train", "電車で着いてすぐ休める"]],
  ["icheon_stay", "icheon", 37.279, 127.442, ["이천 시내", "利川市区", "Icheon downtown", "利川市内"], ["시장·쌀밥 거리에 가까워요", "靠近市场和米饭街", "Close to the market and rice street", "市場・ご飯通りに近い"]],
  ["icheon_stay2", "icheon", 37.255, 127.49, ["온천 주변", "温泉周边", "Hot spring area", "温泉周辺"], ["온천 숙박에 좋아요", "适合温泉住宿", "Good for a spa stay", "温泉泊に向く"]],
  ["cheongsong_stay", "cheongsong", 36.436, 129.057, ["청송읍", "青松邑", "Cheongsong town", "青松邑"], ["시장과 약수터에 가까워요", "靠近市场和药泉", "Close to the market and springs", "市場と薬水に近い"]],
  ["cheongsong_stay2", "cheongsong", 36.4, 129.14, ["주왕산 입구", "周王山入口", "Juwangsan entrance", "周王山入口"], ["아침 주산지·등산에 좋아요", "适合清晨注山池和登山", "Good for dawn at Jusanji and hiking", "朝の注山池や登山に向く"]],
  ["ulleungdo_stay", "ulleungdo", 37.484, 130.906, ["도동항 주변", "道洞港周边", "Dodong Port", "道洞港周辺"], ["배 타고 내리기 편해요", "乘船上下方便", "Easy for ferries", "船の乗り降りに便利"]],
  ["ulleungdo_stay2", "ulleungdo", 37.497, 130.912, ["저동항 주변", "苎洞港周边", "Jeodong Port", "苧洞港周辺"], ["북쪽 해안 드라이브 출발에 좋아요", "适合从北部海岸出发", "Good base for the north coast", "北の海岸ドライブの出発に向く"]],
  ["sancheong_stay", "sancheong", 35.415, 127.873, ["산청읍", "山清邑", "Sancheong town", "山清邑"], ["동의보감촌에 가까워요", "靠近东医宝鉴村", "Close to Donguibogam Village", "東医宝鑑村に近い"]],
  ["sancheong_stay2", "sancheong", 35.275, 127.88, ["단성·시천면", "丹城·矢川面", "Danseong & Sicheon", "丹城・矢川面"], ["남사예담촌·지리산에 가까워요", "靠近南沙艺潭村和智异山", "Close to Namsa and Jirisan", "南沙芸潭村・智異山に近い"]],
  ["hapcheon_stay", "hapcheon", 35.566, 128.166, ["합천읍", "陕川邑", "Hapcheon town", "陜川邑"], ["영상테마파크·합천호에 가까워요", "靠近影视公园和陕川湖", "Close to the film park and lake", "映像テーマパーク・陜川湖に近い"]],
  ["hapcheon_stay2", "hapcheon", 35.79, 128.11, ["해인사 입구", "海印寺入口", "Haeinsa entrance", "海印寺入口"], ["아침 해인사 산책에 좋아요", "适合清晨游海印寺", "Good for an early Haeinsa visit", "朝の海印寺散歩に向く"]],
  ["jinan_stay", "jinan", 35.791, 127.425, ["진안읍", "镇安邑", "Jinan town", "鎮安邑"], ["시장·마이산에 가까워요", "靠近市场和马耳山", "Close to the market and Maisan", "市場・馬耳山に近い"]],
  ["jinan_stay2", "jinan", 35.757, 127.415, ["마이산 남부", "马耳山南部", "South Maisan", "馬耳山南部"], ["탑사 아침 산책에 좋아요", "适合清晨游塔寺", "Good for an early Tapsa visit", "朝の塔寺散歩に向く"]],
  ["gokseong_stay", "gokseong", 35.282, 127.293, ["곡성역 주변", "谷城站周边", "Gokseong Station", "谷城駅周辺"], ["기차마을을 걸어서 가요", "步行可到火车村", "Walk to the train village", "汽車村へ歩いて行ける"]],
  ["gokseong_stay2", "gokseong", 35.255, 127.32, ["섬진강 강변", "蟾津江边", "Seomjingang riverside", "蟾津江の川辺"], ["레일바이크와 강변 숙박", "铁路自行车与江边住宿", "Riverside stays near the rail bike", "レールバイクと川辺の宿"]],
  ["sinan_stay", "sinan", 34.995, 126.15, ["증도", "曾岛", "Jeungdo", "曽島"], ["염전·해변·갯벌다리에 가까워요", "靠近盐田、海滩和滩涂桥", "Close to salt farms and the beach", "塩田・浜・干潟の橋に近い"]],
  ["sinan_stay2", "sinan", 34.79, 126.13, ["암태·자은도", "岩泰·慈恩岛", "Amtae & Jaeundo", "岩泰・慈恩島"], ["퍼플섬·천사대교 오가기 편해요", "往返紫色岛和千四大桥方便", "Handy for Purple Island and the bridge", "パープル島・天使大橋に便利"]],
  ["gimhae_stay", "gimhae", 35.233, 128.88, ["김해 구도심", "金海旧城区", "Old downtown", "金海旧市街"], ["수로왕릉·박물관을 걸어서 다녀요", "步行可到首露王陵和博物馆", "Walk to the royal tomb and museum", "首露王陵・博物館へ歩ける"]],
  ["gimhae_stay2", "gimhae", 35.173, 128.947, ["김해공항 주변", "金海机场周边", "Gimhae Airport area", "金海空港周辺"], ["이른 비행기에 좋아요", "适合早班飞机", "Good for early flights", "早朝便に便利"]],
  ["geochang_stay", "geochang", 35.687, 127.909, ["거창읍", "居昌邑", "Geochang town", "居昌邑"], ["시장과 버스 터미널에 가까워요", "靠近市场和客运站", "Close to the market and terminal", "市場・ターミナルに近い"]],
  ["geochang_stay2", "geochang", 35.735, 127.8, ["위천면 (수승대)", "渭川面（搜胜台）", "Wicheon (Suseungdae)", "渭川面（捜勝台）"], ["계곡 숙박에 좋아요", "适合溪谷住宿", "Good for a valley stay", "渓谷泊に向く"]],
  ["hamyang_stay", "hamyang", 35.52, 127.725, ["함양읍", "咸阳邑", "Hamyang town", "咸陽邑"], ["상림·시장을 걸어요", "步行可到上林和市场", "Walk to Sangnim and the market", "上林・市場へ歩ける"]],
  ["hamyang_stay2", "hamyang", 35.38, 127.65, ["마천면 (지리산)", "马川面（智异山）", "Macheon (Jirisan)", "馬川面（智異山）"], ["지리산 등산·서암정사에 가까워요", "靠近智异山登山和瑞岩精舍", "Close to Jirisan trails", "智異山登山・瑞岩精舎に近い"]],
  ["goryeong_stay", "goryeong", 35.726, 128.268, ["대가야읍", "大伽倻邑", "Daegaya-eup", "大伽耶邑"], ["고분·박물관을 걸어서 다녀요", "步行可到古坟和博物馆", "Walk to the tombs and museum", "古墳・博物館へ歩ける"]],
  ["goryeong_stay2", "goryeong", 35.721, 128.258, ["대가야생활촌", "大伽倻生活村", "Daegaya Living Village", "大伽耶生活村"], ["한옥 체험 숙박", "韩屋体验住宿", "Hanok-style stays", "韓屋体験の宿"]],
  ["yeongcheon_stay", "yeongcheon", 35.972, 128.94, ["영천 시내", "永川市区", "Yeongcheon downtown", "永川市内"], ["시장과 기차역에 가까워요", "靠近市场和火车站", "Close to the market and station", "市場・駅に近い"]],
  ["yeongcheon_stay2", "yeongcheon", 36.16, 128.97, ["보현산 별빛마을", "普贤山星光村", "Bohyeonsan star village", "普賢山星の村"], ["별 보기 숙박", "观星住宿", "Stargazing stays", "星空観察の宿"]],
  ["cheongdo_stay", "cheongdo", 35.648, 128.734, ["청도역 주변", "清道站周边", "Cheongdo Station", "清道駅周辺"], ["기차로 도착해 시장·터널에 가까워요", "乘火车抵达，靠近市场和隧道", "Close to the market and tunnel", "電車で着いて市場・トンネルに近い"]],
  ["cheongdo_stay2", "cheongdo", 35.64, 128.94, ["운문면", "云门面", "Unmun-myeon", "雲門面"], ["운문사 아침 산책에 좋아요", "适合清晨游云门寺", "Good for an early Unmunsa visit", "朝の雲門寺散歩に向く"]],
  ["bonghwa_stay", "bonghwa", 36.892, 128.732, ["봉화읍", "奉化邑", "Bonghwa town", "奉化邑"], ["시장과 닭실마을에 가까워요", "靠近市场和酉谷村", "Close to the market and Dalsil", "市場・酉谷村に近い"]],
  ["bonghwa_stay2", "bonghwa", 36.84, 128.96, ["춘양면", "春阳面", "Chunyang", "春陽面"], ["수목원·분천 오가기 편해요", "往返树木园和汾川方便", "Handy for the arboretum and Buncheon", "樹木園・汾川に便利"]],
  ["yecheon_stay", "yecheon", 36.657, 128.452, ["예천읍", "醴泉邑", "Yecheon town", "醴泉邑"], ["시장·천문센터에 가까워요", "靠近市场和天文中心", "Close to the market and space center", "市場・天文センターに近い"]],
  ["yecheon_stay2", "yecheon", 36.551, 128.479, ["회룡포 마을", "回龙浦村", "Hoeryongpo village", "回龍浦の村"], ["물돌이 마을 숙박", "住在河湾村里", "Stay inside the river bend", "川に囲まれた村の宿"]],
  ["sangju_stay", "sangju", 36.414, 128.159, ["상주 시내", "尚州市区", "Sangju downtown", "尚州市内"], ["시장·터미널에 가까워요", "靠近市场和客运站", "Close to the market and terminal", "市場・ターミナルに近い"]],
  ["sangju_stay2", "sangju", 36.43, 128.255, ["경천섬 주변", "擎天岛周边", "Gyeongcheonseom area", "擎天島周辺"], ["낙동강 자전거길 숙박", "洛东江自行车道住宿", "Stays by the river bike path", "洛東江自転車道の宿"]],
  ["gimcheon_stay", "gimcheon", 36.121, 128.113, ["김천 시내", "金泉市区", "Gimcheon downtown", "金泉市内"], ["시장·연화지에 가까워요", "靠近市场和莲花池", "Close to the market and pond", "市場・蓮花池に近い"]],
  ["gimcheon_stay2", "gimcheon", 36.118, 128.01, ["직지사 입구", "直指寺入口", "Jikjisa entrance", "直指寺入口"], ["템플스테이·아침 산책에 좋아요", "适合寺院住宿和清晨散步", "Good for temple stays", "テンプルステイ・朝の散歩に向く"]],
  ["uiseong_stay", "uiseong", 36.353, 128.697, ["의성읍", "义城邑", "Uiseong town", "義城邑"], ["시장·터미널에 가까워요", "靠近市场和客运站", "Close to the market", "市場・ターミナルに近い"]],
  ["uiseong_stay2", "uiseong", 36.38, 128.75, ["고운사 입구", "孤云寺入口", "Gounsa entrance", "孤雲寺入口"], ["템플스테이·숲 산책", "寺院住宿与森林散步", "Temple stays and forest walks", "テンプルステイと森の散歩"]],
  ["goesan_stay", "goesan", 36.81, 127.787, ["괴산읍", "槐山邑", "Goesan town", "槐山邑"], ["시장·산막이옛길에 가까워요", "靠近市场和山幕里古道", "Close to the market and trail", "市場・山幕里旧道に近い"]],
  ["goesan_stay2", "goesan", 36.66, 127.81, ["청천면 (화양계곡)", "青川面（溪谷）", "Cheongcheon (valleys)", "青川面（渓谷）"], ["계곡 숙박에 좋아요", "适合溪谷住宿", "Good for valley stays", "渓谷泊に向く"]],
  ["chungju_stay", "chungju", 36.972, 127.93, ["충주 시내", "忠州市区", "Chungju downtown", "忠州市内"], ["시장·탄금대에 가까워요", "靠近市场和弹琴台", "Close to the market and Tangeumdae", "市場・弾琴台に近い"]],
  ["chungju_stay2", "chungju", 36.846, 127.993, ["수안보온천", "水安堡温泉", "Suanbo", "水安堡温泉"], ["온천 숙박에 좋아요", "适合温泉住宿", "Good for a spa stay", "温泉泊に向く"]],
  ["boeun_stay", "boeun", 36.54, 127.83, ["속리산 입구", "俗离山入口", "Songnisan entrance", "俗離山入口"], ["법주사·세조길에 가까워요", "靠近法住寺和世祖路", "Close to Beopjusa", "法住寺・世祖道に近い"]],
  ["boeun_stay2", "boeun", 36.488, 127.73, ["보은읍", "报恩邑", "Boeun town", "報恩邑"], ["시장·터미널에 가까워요", "靠近市场和客运站", "Close to the market", "市場・ターミナルに近い"]],
  ["yeongdong_stay", "yeongdong", 36.172, 127.78, ["영동역 주변", "永同站周边", "Yeongdong Station", "永同駅周辺"], ["기차로 도착해 시장에 가까워요", "乘火车抵达，靠近市场", "Close to the market by train", "電車で着いて市場に近い"]],
  ["yeongdong_stay2", "yeongdong", 36.224, 127.82, ["황간면", "黄涧面", "Hwanggan", "黄澗面"], ["월류봉 아침 풍경", "欣赏月留峰晨景", "Morning views of Wollyubong", "月留峰の朝景色"]],
  ["okcheon_stay", "okcheon", 36.304, 127.572, ["옥천역 주변", "沃川站周边", "Okcheon Station", "沃川駅周辺"], ["구읍·시장을 걸어요", "步行可到旧邑和市场", "Walk to the old town and market", "旧邑・市場へ歩ける"]],
  ["okcheon_stay2", "okcheon", 36.35, 127.61, ["대청호 주변", "大清湖周边", "Daecheong Lake", "大清湖周辺"], ["호숫가 숙박", "湖畔住宿", "Lakeside stays", "湖畔の宿"]],
  ["nonsan_stay", "nonsan", 36.204, 127.087, ["논산역 주변", "论山站周边", "Nonsan Station", "論山駅周辺"], ["시장과 관촉사에 가까워요", "靠近市场和灌烛寺", "Close to the market and Gwanchoksa", "市場・灌燭寺に近い"]],
  ["nonsan_stay2", "nonsan", 36.16, 127.16, ["탑정호 주변", "塔亭湖周边", "Tapjeong Lake", "塔亭湖周辺"], ["호숫가 숙박", "湖畔住宿", "Lakeside stays", "湖畔の宿"]],
  ["seocheon_stay", "seocheon", 36.08, 126.69, ["서천읍", "舒川邑", "Seocheon town", "舒川邑"], ["시장·기차역에 가까워요", "靠近市场和火车站", "Close to the market and station", "市場・駅に近い"]],
  ["seocheon_stay2", "seocheon", 36.015, 126.7, ["장항", "长项", "Janghang", "長項"], ["생태원·스카이워크에 가까워요", "靠近生态院和天空步道", "Close to the ecology center", "生態院・スカイウォークに近い"]],
  ["yesan_stay", "yesan", 36.681, 126.847, ["예산읍", "礼山邑", "Yesan town", "礼山邑"], ["시장·예당호에 가까워요", "靠近市场和礼唐湖", "Close to the market and lake", "市場・礼唐湖に近い"]],
  ["yesan_stay2", "yesan", 36.695, 126.66, ["덕산온천", "德山温泉", "Deoksan", "徳山温泉"], ["온천·수덕사에 가까워요", "靠近温泉和修德寺", "Close to the spa and Sudeoksa", "温泉・修徳寺に近い"]],
  ["dangjin_stay", "dangjin", 36.892, 126.629, ["당진 시내", "唐津市区", "Dangjin downtown", "唐津市内"], ["시장·아미미술관에 가까워요", "靠近市场和阿美美术馆", "Close to the market and museum", "市場・アミ美術館に近い"]],
  ["dangjin_stay2", "dangjin", 37.025, 126.525, ["왜목마을", "倭木村", "Waemok Village", "倭木村"], ["해돋이 보기 좋아요", "适合看日出", "Good for sunrise", "日の出を見るのに向く"]],
  ["hongseong_stay", "hongseong", 36.6, 126.664, ["홍성역 주변", "洪城站周边", "Hongseong Station", "洪城駅周辺"], ["읍성·시장을 걸어요", "步行可到邑城和市场", "Walk to the fortress and market", "邑城・市場へ歩ける"]],
  ["hongseong_stay2", "hongseong", 36.54, 126.47, ["남당항", "南塘港", "Namdang Port", "南塘港"], ["해산물·노을 숙박", "海鲜与晚霞住宿", "Seafood and sunset stays", "海鮮と夕日の宿"]],
  ["wanju_stay", "wanju", 36.07, 127.24, ["소양면 (오성한옥마을)", "所阳面（五星韩屋村）", "Soyang (Oseong)", "所陽面（五星韓屋村）"], ["한옥 숙박", "韩屋住宿", "Hanok stays", "韓屋の宿"]],
  ["wanju_stay2", "wanju", 36.12, 127.315, ["대둔산 입구", "大芚山入口", "Daedunsan entrance", "大芚山入口"], ["등산·케이블카에 가까워요", "靠近登山和缆车", "Close to the cable car", "登山・ケーブルカーに近い"]],
  ["jeongeup_stay", "jeongeup", 35.57, 126.856, ["정읍역 주변", "井邑站周边", "Jeongeup Station", "井邑駅周辺"], ["KTX로 도착해 바로 쉬어요", "乘KTX抵达后就近休息", "Rest after arriving by KTX", "KTXで着いてすぐ休める"]],
  ["jeongeup_stay2", "jeongeup", 35.49, 126.89, ["내장산 입구", "内藏山入口", "Naejangsan entrance", "内蔵山入口"], ["단풍철 이른 아침에 좋아요", "红叶季清晨出发方便", "Good for early autumn mornings", "紅葉の時期の早朝に便利"]],
  ["gimje_stay", "gimje", 35.8, 126.88, ["김제 시내", "金堤市区", "Gimje downtown", "金堤市内"], ["기차역·시장에 가까워요", "靠近火车站和市场", "Close to the station and market", "駅・市場に近い"]],
  ["gimje_stay2", "gimje", 35.725, 127.05, ["금산사 입구", "金山寺入口", "Geumsansa entrance", "金山寺入口"], ["템플스테이·모악산에 좋아요", "适合寺院住宿和母岳山", "Temple stays and hiking", "テンプルステイ・母岳山に向く"]],
  ["imsil_stay", "imsil", 35.615, 127.285, ["임실읍", "任实邑", "Imsil town", "任実邑"], ["기차역·치즈마을에 가까워요", "靠近火车站和奶酪村", "Close to the station and cheese village", "駅・チーズ村に近い"]],
  ["imsil_stay2", "imsil", 35.588, 127.249, ["치즈테마파크", "奶酪主题公园", "Cheese Theme Park", "チーズテーマパーク"], ["테마파크 숙박", "主题公园住宿", "Theme park stays", "テーマパークの宿"]],
  ["sunchang_stay", "sunchang", 35.374, 127.138, ["순창읍", "淳昌邑", "Sunchang town", "淳昌邑"], ["고추장마을·시장에 가까워요", "靠近辣椒酱村和市场", "Close to the paste village and market", "コチュジャン村・市場に近い"]],
  ["sunchang_stay2", "sunchang", 35.4, 127.045, ["강천산 입구", "刚泉山入口", "Gangcheonsan entrance", "剛泉山入口"], ["숲 산책 숙박", "森林散步住宿", "Forest stays", "森の散歩の宿"]],
  ["yeonggwang_stay", "yeonggwang", 35.277, 126.512, ["영광읍", "灵光邑", "Yeonggwang town", "霊光邑"], ["터미널·불갑사에 가까워요", "靠近客运站和佛甲寺", "Close to the terminal and Bulgapsa", "ターミナル・仏甲寺に近い"]],
  ["yeonggwang_stay2", "yeonggwang", 35.36, 126.44, ["법성포", "法圣浦", "Beopseongpo", "法聖浦"], ["굴비거리 숙박", "黄鱼干街住宿", "Stays by Gulbi Street", "クルビ通りの宿"]],
  ["naju_stay", "naju", 35.031, 126.717, ["나주 원도심", "罗州旧城区", "Old downtown", "羅州旧市街"], ["곰탕 거리·관아를 걸어요", "步行可到牛骨汤街和官衙", "Walk to soup street and the office", "コムタン通り・官衙へ歩ける"]],
  ["naju_stay2", "naju", 35.015, 126.79, ["빛가람 혁신도시", "光佳蓝革新城", "Bitgaram Innovation City", "光佳藍革新都市"], ["깔끔한 숙소가 많아요", "新酒店较多", "Many newer hotels", "新しいホテルが多い"]],
  ["yeongam_stay", "yeongam", 34.8, 126.699, ["영암읍", "灵岩邑", "Yeongam town", "霊岩邑"], ["월출산 등산에 가까워요", "靠近月出山登山", "Close to Wolchulsan trails", "月出山登山に近い"]],
  ["yeongam_stay2", "yeongam", 34.78, 126.62, ["군서면 (구림마을)", "郡西面（鸠林村）", "Gunseo (Gurim)", "郡西面（鳩林村）"], ["한옥 민박과 왕인 유적", "韩屋民宿与王仁遗址", "Hanok stays near Wangin site", "韓屋民宿と王仁遺跡"]],
  ["jangheung_stay", "jangheung", 34.682, 126.907, ["장흥읍", "长兴邑", "Jangheung town", "長興邑"], ["토요시장·강변에 가까워요", "靠近周六市场和江边", "Close to the market and river", "土曜市場・川辺に近い"]],
  ["jangheung_stay2", "jangheung", 34.69, 126.93, ["우드랜드", "扁柏林", "Woodland", "ヒノキの森"], ["편백숲 숙박", "森林住宿", "Cypress forest stays", "森の宿"]],
  ["goheung_stay", "goheung", 34.61, 127.28, ["고흥읍", "高兴邑", "Goheung town", "高興邑"], ["터미널·시장에 가까워요", "靠近客运站和市场", "Close to the terminal", "ターミナル・市場に近い"]],
  ["goheung_stay2", "goheung", 34.54, 127.23, ["녹동항", "鹿洞港", "Nokdong Port", "鹿洞港"], ["소록도·섬 배편에 가까워요", "靠近小鹿岛和渡船", "Close to Sorokdo and ferries", "小鹿島・フェリーに近い"]],
  ["gwangyang_stay", "gwangyang", 34.94, 127.696, ["중마동", "中马洞", "Jungma-dong", "中馬洞"], ["시내 숙소가 많아요", "市区酒店较多", "Many downtown hotels", "市内のホテルが多い"]],
  ["gwangyang_stay2", "gwangyang", 34.97, 127.58, ["광양읍", "光阳邑", "Gwangyang-eup", "光陽邑"], ["불고기 거리에 가까워요", "靠近烤肉街", "Close to bulgogi street", "プルコギ通りに近い"]],
  ["hwasun_stay", "hwasun", 35.064, 126.986, ["화순읍", "和顺邑", "Hwasun town", "和順邑"], ["시장·광주 오가기 편해요", "往返市场和光州方便", "Handy for the market and Gwangju", "市場・光州に便利"]],
  ["hwasun_stay2", "hwasun", 35.02, 126.95, ["도곡온천", "道谷温泉", "Dogok", "道谷温泉"], ["온천 숙박", "温泉住宿", "Spa stays", "温泉の宿"]],
  ["cheorwon_stay", "cheorwon", 38.2, 127.22, ["동송읍", "东松邑", "Dongsong", "東松邑"], ["고석정·DMZ에 가까워요", "靠近孤石亭和DMZ", "Close to Goseokjeong and the DMZ", "孤石亭・DMZに近い"]],
  ["cheorwon_stay2", "cheorwon", 38.15, 127.31, ["갈말읍", "葛末邑", "Galmal", "葛末邑"], ["주상절리길에 가까워요", "靠近柱状节理步道", "Close to the cliff trail", "柱状節理の道に近い"]],
  ["hwacheon_stay", "hwacheon", 38.106, 127.708, ["화천읍", "华川邑", "Hwacheon town", "華川邑"], ["축제장·시장에 가까워요", "靠近节庆场地和市场", "Close to the festival grounds", "祭り会場・市場に近い"]],
  ["hwacheon_stay2", "hwacheon", 38.1, 127.76, ["북한강 강변", "北汉江边", "Bukhangang riverside", "北漢江の川辺"], ["자전거길 숙박", "自行车道住宿", "Bike-path stays", "自転車道の宿"]],
  ["taebaek_stay", "taebaek", 37.164, 128.986, ["태백 시내", "太白市区", "Taebaek downtown", "太白市内"], ["황지연못·식당가를 걸어요", "步行可到黄池和餐馆", "Walk to Hwangji and restaurants", "黄池・食堂街へ歩ける"]],
  ["taebaek_stay2", "taebaek", 37.1, 128.92, ["태백산 입구", "太白山入口", "Taebaeksan entrance", "太白山入口"], ["새벽 등산에 좋아요", "适合清晨登山", "Good for early hikes", "早朝登山に向く"]],
  ["sacheon_stay", "sacheon", 34.935, 128.07, ["삼천포항", "三千浦港", "Samcheonpo Port", "三千浦港"], ["수산시장·케이블카에 가까워요", "靠近水产市场和缆车", "Close to the fish market and cable car", "水産市場・ケーブルカーに近い"]],
  ["sacheon_stay2", "sacheon", 35.08, 128.08, ["사천공항 주변", "泗川机场周边", "Sacheon Airport area", "泗川空港周辺"], ["비행기 이용에 편해요", "乘飞机方便", "Handy for flights", "飛行機利用に便利"]],
  ["changnyeong_stay", "changnyeong", 35.543, 128.492, ["창녕읍", "昌宁邑", "Changnyeong town", "昌寧邑"], ["우포늪·고분에 가까워요", "靠近牛浦湿地和古坟", "Close to Upo and the tombs", "牛浦湿地・古墳に近い"]],
  ["changnyeong_stay2", "changnyeong", 35.44, 128.61, ["부곡온천", "釜谷温泉", "Bugok", "釜谷温泉"], ["온천 숙박", "温泉住宿", "Spa stays", "温泉の宿"]],
  ["gwangju_stay", "gwangju", 35.1478, 126.9185, ["문화전당·충장로 (동구)", "文化殿堂·忠壮路（东区）", "ACC & Chungjang-ro (Dong-gu)", "文化殿堂・忠壮路（東区）"], ["원도심 명소와 동명동 카페를 걸어서 다녀요", "步行游览老城景点与东明洞咖啡街", "Walk to old-town sights and Dongmyeong-dong cafés", "旧市街の名所と東明洞カフェを歩いて回れる"]],
  ["gwangju_stay2", "gwangju", 35.1377, 126.7906, ["광주송정역 주변 (광산구)", "光州松汀站周边（光山区）", "Gwangju Songjeong Station (Gwangsan-gu)", "光州松汀駅周辺（光山区）"], ["KTX를 타기 편하고 떡갈비 거리가 가까워요", "乘坐KTX方便，靠近牛肉饼街", "Handy for KTX and close to Tteokgalbi Street", "KTXに便利でトッカルビ通りも近い"]],
].concat(OVD.stays).map(([id, r, lat, lng, t, st]) => ({ id, r, lat, lng, t, st }));
/* 2026-12-28 K79 내 숙소: 'mys~지역~위도~경도~이름' 꼴 id 하나에 위치를 담아, 저장·되돌리기·함께 고치기가 그대로 되게 한다 */
const isMyStay = id => typeof id === 'string' && id.startsWith('mys~');
const myStayId = (r, p) => `mys~${r}~${(+p.lat).toFixed(5)}~${(+p.lng).toFixed(5)}~${String(p.n || '').replace(/[~<>"`]/g, ' ').trim().slice(0, 40)}`;
const MYSTAY = {};
const STAY_BY = new Proxy(Object.fromEntries(STAYS.map(s => [s.id, s])), { get(o, k) { if (!isMyStay(k)) return o[k]; if (MYSTAY[k]) return MYSTAY[k]; const [, r, a, b, n] = k.split('~'), lat = +a, lng = +b; if (!REGIONS[r] || !(Math.abs(lat) <= 90) || !(Math.abs(lng) <= 180) || !n) return undefined; return MYSTAY[k] = { id: k, r, lat, lng, my: 1, t: [n, n, n, n], st: ['', '', '', ''] }; } });
const REGION_TAG = {
  gwangju: ["국립아시아문화전당과 양림동, 무등산이 있는 예술과 역사의 도시", "拥有国立亚洲文化殿堂、杨林洞与无等山的艺术历史之城", "City of art and history with the ACC, Yangnim-dong and Mudeungsan", "国立アジア文化殿堂と楊林洞、無等山がある芸術と歴史の街"],
  seosan: ["해미읍성과 마애삼존불, 간월암의 서해 고을", "海美邑城、磨崖三尊佛和看月庵的西海岸小城", "West-coast town of Haemieupseong, a cliff Buddha triad and Ganworam", "海美邑城と磨崖三尊仏、看月庵の西海岸の町"],
  yeoju: ["세종대왕릉과 신륵사, 아울렛의 강변 도시", "世宗大王陵、神勒寺和奥特莱斯的江边城市", "Riverside city of King Sejong's tomb, Silleuksa and an outlet mall", "世宗大王陵と神勒寺、アウトレットの川辺の街"],
  icheon: ["도자기와 쌀밥, 온천의 고을", "陶瓷、米饭和温泉之乡", "Town of pottery, rice meals and hot springs", "陶磁器とご飯、温泉の町"],
  cheongsong: ["주왕산과 주산지, 사과의 산골", "周王山、注山池和苹果的山乡", "Mountain county of Juwangsan, Jusanji pond and apples", "周王山と注山池、リンゴの山里"],
  ulleungdo: ["배로 가는 동해의 화산섬", "乘船前往的东海火山岛", "Volcanic island in the East Sea reached by ferry", "船で行く東海の火山島"],
  sancheong: ["지리산 동쪽, 한방과 고택의 고을", "智异山东麓，韩方与古宅之乡", "East Jirisan county of herbal medicine and old houses", "智異山の東、韓方と古宅の町"],
  hapcheon: ["해인사와 영상테마파크의 가야산 고을", "海印寺与影视主题公园的伽倻山小城", "Gayasan county of Haeinsa and a film theme park", "海印寺と映像テーマパークの伽耶山の町"],
  jinan: ["마이산 돌탑과 용담호의 고원", "马耳山石塔与龙潭湖的高原", "Highland county of Maisan's stone towers and Yongdam Lake", "馬耳山の石塔と龍潭湖の高原"],
  gokseong: ["증기기관차와 섬진강 기차마을", "蒸汽火车与蟾津江火车村", "Seomjingang train village with a steam locomotive", "蒸気機関車と蟾津江汽車村"],
  sinan: ["퍼플섬과 증도 염전, 천사섬", "紫色岛、曾岛盐田和千四岛", "1004 islands with Purple Island and Jeungdo salt farms", "パープル島と曽島の塩田、1004の島"],
  gimhae: ["가야 왕릉과 공항 가까운 도시", "伽倻王陵与靠近机场的城市", "City of Gaya royal tombs near the airport", "伽耶の王陵と空港に近い街"],
  geochang: ["수승대와 덕유산 자락의 계곡 고을", "搜胜台与德裕山麓的溪谷小城", "Valley county of Suseungdae below Deogyusan", "捜勝台と徳裕山麓の渓谷の町"],
  hamyang: ["상림 숲과 지리산 둘레의 고을", "上林森林与智异山步道之乡", "County of the Sangnim forest on the Jirisan trail", "上林の森と智異山の町"],
  goryeong: ["대가야 고분과 박물관의 고을", "大伽倻古坟与博物馆之乡", "County of Daegaya tombs and museums", "大伽耶の古墳と博物館の町"],
  yeongcheon: ["별빛 천문대와 은해사, 와인의 고을", "星光天文台、银海寺和葡萄酒之乡", "Town of a stargazing observatory, Eunhaesa and wine", "星の天文台と銀海寺、ワインの町"],
  cheongdo: ["소싸움과 와인터널, 운문사의 고을", "斗牛、葡萄酒隧道和云门寺之乡", "County of bullfighting, a wine tunnel and Unmunsa", "闘牛とワイントンネル、雲門寺の町"],
  bonghwa: ["협곡열차와 분천 산타마을, 청량산의 산골", "峡谷列车、汾川圣诞村和清凉山的山乡", "Mountain county of canyon trains, Buncheon Santa Village and Cheongnyangsan", "峡谷列車と汾川サンタ村、清涼山の山里"],
  yecheon: ["회룡포 물돌이와 삼강주막의 고을", "回龙浦河湾与三江酒幕之乡", "County of the Hoeryongpo river bend and Samgang tavern", "回龍浦の川の曲がりと三江酒幕の町"],
  sangju: ["자전거와 곶감, 경천섬의 고을", "自行车、柿饼和擎天岛之乡", "City of bicycles, dried persimmons and Gyeongcheonseom", "自転車と干し柿、擎天島の町"],
  gimcheon: ["직지사와 부항댐, 사통팔달 KTX 도시", "直指寺、釜项坝与KTX交通要地", "KTX city of Jikjisa temple and Buhang Dam", "直指寺と釜項ダム、KTXの街"],
  uiseong: ["고운사와 산수유, 마늘의 고을", "孤云寺、山茱萸与大蒜之乡", "County of Gounsa, spring blossoms and garlic", "孤雲寺とサンシュユ、ニンニクの町"],
  goesan: ["산막이옛길과 화양계곡의 산골", "山幕里古道与华阳溪谷的山乡", "Mountain county of the Sanmagi Trail and Hwayang Valley", "山幕里旧道と華陽渓谷の山里"],
  chungju: ["충주호와 활옥동굴, 탄금대의 호반 도시", "忠州湖、活玉洞窟和弹琴台的湖畔城市", "Lake city of Chungju Lake, Hwalok Cave and Tangeumdae", "忠州湖と活玉洞窟、弾琴台の湖畔の街"],
  boeun: ["속리산 법주사와 정이품송의 고을", "俗离山法住寺与正二品松之乡", "County of Beopjusa in Songnisan and a royal pine", "俗離山法住寺と正二品松の町"],
  yeongdong: ["와인과 국악, 월류봉의 고을", "葡萄酒、国乐和月留峰之乡", "County of wine, traditional music and Wollyubong", "ワインと国楽、月留峰の町"],
  okcheon: ["정지용 생가와 부소담악의 고을", "郑芝溶故居与芙沼潭岳之乡", "County of poet Jeong Ji-yong and Busodamak cliffs", "鄭芝溶の生家と芙沼潭岳の町"],
  nonsan: ["관촉사 미륵불과 탑정호, 딸기의 고을", "灌烛寺弥勒佛、塔亭湖与草莓之乡", "City of Gwanchoksa's giant Buddha, Tapjeong Lake and strawberries", "灌燭寺の弥勒仏と塔亭湖、イチゴの町"],
  seocheon: ["국립생태원과 갯벌, 동백정의 서해 고을", "国立生态院、滩涂和山茶林的西海岸小城", "West-coast county of the National Ecology Center and mudflats", "国立生態院と干潟、椿林の西海岸の町"],
  yesan: ["수덕사와 예당호, 백종원 시장의 고을", "修德寺、礼唐湖与复兴市场之乡", "County of Sudeoksa, Yedang Lake and a revived market", "修徳寺と礼唐湖、市場の町"],
  dangjin: ["왜목마을 일출과 삽교호, 솔뫼성지의 서해", "倭木村日出、插桥湖和松山圣地的西海岸", "West-coast city of Waemok sunrise and Sapgyoho", "倭木村の日の出と挿橋湖、ソルメ聖地の西海岸"],
  hongseong: ["남당항 새조개와 홍주읍성의 고을", "南塘港鸟蛤与洪州邑城之乡", "County of Namdang Port shellfish and Hongju fortress", "南塘港の鳥貝と洪州邑城の町"],
  wanju: ["전주 옆 산과 계곡, 오성한옥마을", "全州旁的山谷与五星韩屋村", "Mountains, valleys and Oseong hanok village beside Jeonju", "全州の隣の山と渓谷、五星韓屋村"],
  jeongeup: ["내장산 단풍과 무성서원의 고을", "内藏山红叶与武城书院之乡", "City of Naejangsan's autumn colors and Museong Seowon", "内蔵山の紅葉と武城書院の町"],
  gimje: ["지평선 들녘과 벽골제, 금산사의 고을", "地平线平原、碧骨堤与金山寺之乡", "City of horizon plains, Byeokgolje and Geumsansa", "地平線の平野と碧骨堤、金山寺の町"],
  imsil: ["치즈테마파크와 옥정호의 고을", "奶酪主题公园与玉井湖之乡", "County of the Cheese Theme Park and Okjeong Lake", "チーズテーマパークと玉井湖の町"],
  sunchang: ["고추장마을과 강천산, 채계산 출렁다리", "辣椒酱村、刚泉山与钗笄山吊桥", "County of gochujang village, Gangcheonsan and a long bridge", "コチュジャン村と剛泉山、釵笄山の吊り橋"],
  yeonggwang: ["굴비와 백수해안도로, 불갑사의 서해 고을", "黄鱼干、白岫海岸路与佛甲寺的西海岸小城", "West-coast county of dried croaker, a coastal road and Bulgapsa", "クルビと白岫海岸道路、仏甲寺の西海岸の町"],
  naju: ["곰탕과 영산강, 천년 목사 고을", "牛骨汤、荣山江与千年牧使之城", "Thousand-year town of gomtang beef soup and the Yeongsangang", "コムタンと栄山江、千年の牧使の町"],
  yeongam: ["월출산과 왕인박사 유적의 고을", "月出山与王仁博士遗址之乡", "County of Wolchulsan and Dr. Wangin's site", "月出山と王仁博士遺跡の町"],
  jangheung: ["편백숲과 정남진, 한우삼합의 고을", "扁柏林、正南津与韩牛三合之乡", "County of cypress forests, Jeongnamjin and beef trios", "ヒノキの森と正南津、韓牛三合の町"],
  goheung: ["나로우주센터와 소록도, 다도해 반도", "罗老宇宙中心、小鹿岛与多岛海半岛", "Peninsula of the Naro Space Center, Sorokdo and islands", "羅老宇宙センターと小鹿島、多島海の半島"],
  gwangyang: ["매화마을과 숯불고기, 섬진강 하구 도시", "梅花村、炭火烤肉与蟾津江口城市", "City of plum-blossom villages and charcoal-grilled beef", "梅花村と炭火焼肉、蟾津江河口の街"],
  hwasun: ["운주사 천불천탑과 고인돌, 적벽의 고을", "云住寺千佛千塔、支石墓与赤壁之乡", "County of Unjusa's thousand Buddhas, dolmens and cliffs", "雲住寺の千仏千塔と支石墓、赤壁の町"],
  cheorwon: ["한탄강 주상절리와 DMZ, 고석정의 고을", "汉滩江柱状节理、DMZ与孤石亭之乡", "County of Hantangang basalt cliffs, the DMZ and Goseokjeong", "漢灘江の柱状節理とDMZ、孤石亭の町"],
  hwacheon: ["산천어축제와 파로호, 강변 자전거길", "山鳟鱼节、破虏湖与江边自行车道", "County of the trout festival, Paroho Lake and river bike paths", "ヤマメ祭りと破虜湖、川辺の自転車道"],
  taebaek: ["태백산과 검룡소, 고원 도시", "太白山与俭龙沼的高原城市", "Highland city of Taebaeksan and the Geomnyongso spring", "太白山と倹龍沼の高原の街"],
  sacheon: ["바다 케이블카와 실안 노을의 남해안 도시", "海上缆车与实安晚霞的南海岸城市", "South-coast city of a sea cable car and Sillan sunsets", "海上ケーブルカーと実安の夕日の南海岸の街"],
  changnyeong: ["우포늪과 부곡온천, 화왕산의 고을", "牛浦湿地、釜谷温泉与火旺山之乡", "County of Upo Wetland, Bugok Hot Springs and Hwawangsan", "牛浦湿地と釜谷温泉、火旺山の町"],
  goseong: ["통일전망대와 화진포, 최북단 동해안", "统一瞭望台与花津浦，最北端东海岸", "Northernmost east coast of the Unification Observatory and Hwajinpo", "統一展望台と花津浦、最北端の東海岸"],
  inje: ["자작나무숲과 백담사, 내린천 래프팅의 산골", "白桦林、百潭寺和内麟川漂流的山乡", "Mountain county of birch forests, Baekdamsa and river rafting", "シラカバ林と百潭寺、内麟川ラフティングの山里"],
  hongcheon: ["비발디파크와 은행나무숲, 숲 휴양림의 고을", "维瓦尔第公园、银杏林和森林休养林之乡", "County of Vivaldi Park, a ginkgo forest and recreation forests", "ヴィヴァルディパークとイチョウ林、森の休養林の町"],
  gangjin: ["다산초당과 고려청자, 남도 답사 1번지", "茶山草堂与高丽青瓷，南道探访第一站", "Dasan Chodang and Goryeo celadon in the south", "茶山草堂と高麗青磁、南道探訪の一番地"],
  haenam: ["땅끝마을과 대흥사, 울돌목의 남쪽 끝", "土末村、大兴寺和鸣梁海峡的最南端", "Southern tip with Land's End, Daeheungsa and Uldolmok", "地の果て村と大興寺、鳴梁海峡の南の果て"],
  wando: ["청산도와 장보고 청해진, 전복의 섬", "青山岛、张保皋清海镇与鲍鱼之岛", "Island of Cheongsando, Jang Bogo's base and abalone", "青山島と張保皐の清海鎮、アワビの島"],
  jindo: ["신비의 바닷길과 운림산방, 울돌목의 섬", "神秘海路、云林山房和鸣梁海峡之岛", "Island of the sea-parting road, Unrim Sanbang and Uldolmok", "神秘の海道と雲林山房、鳴梁海峡の島"],
  gochang: ["선운사와 고인돌, 청보리밭의 서해안 고을", "禅云寺、支石墓和青麦田的西海岸小城", "West-coast county of Seonunsa, dolmens and barley fields", "禅雲寺と支石墓、青麦畑の西海岸の町"],
  buan: ["채석강과 내소사, 변산반도의 바다", "采石江、来苏寺和边山半岛之海", "Byeonsan Peninsula of Chaeseokgang cliffs and Naesosa", "采石江と来蘇寺、辺山半島の海"],
  muju: ["덕유산과 구천동, 반딧불이의 산골", "德裕山、九千洞和萤火虫的山乡", "Mountain county of Deogyusan, Gucheondong and fireflies", "徳裕山と九千洞、ホタルの山里"],
  iksan: ["미륵사지와 왕궁리, 백제 세계유산의 도시", "弥勒寺址与王宫里，百济世界遗产之城", "City of Baekje World Heritage at Mireuksa and Wanggung-ri", "弥勒寺址と王宮里、百済の世界遺産の街"],
  yeongju: ["부석사와 소수서원, 선비의 고을", "浮石寺与绍修书院，士人之乡", "Town of scholars with Buseoksa and Sosu Seowon", "浮石寺と紹修書院、ソンビの町"],
  mungyeong: ["문경새재와 철로자전거, 옛길의 고을", "闻庆鸟岭与铁路自行车，古道之乡", "Town of old roads with Mungyeong Saejae and rail bikes", "聞慶セジェとレールバイク、古道の町"],
  yeongdeok: ["대게와 해맞이공원, 블루로드의 동해안", "大蟹、迎日公园和蓝路的东海岸", "East coast of snow crab, sunrise park and the Blue Road", "ズワイガニと日の出公園、ブルーロードの東海岸"],
  uljin: ["온천과 동굴, 대게 항구의 동해안", "温泉、洞窟和大蟹港口的东海岸", "East coast of hot springs, caves and crab ports", "温泉と洞窟、ズワイガニの港の東海岸"],
  miryang: ["영남루와 얼음골, 케이블카의 영남 고을", "岭南楼、冰谷和缆车之乡", "Town of Yeongnamnu, Ice Valley and a mountain cable car", "嶺南楼と氷谷、ケーブルカーの町"],
  jinju: ["남강 위 진주성과 촉석루, 육회비빔밥의 도시", "南江畔的晋州城与矗石楼，生拌牛肉拌饭之城", "City of Jinjuseong and Chokseongnu on the Namgang", "南江の晋州城と矗石楼、ユッケビビンバの街"],
  samcheok: ["동굴과 해상케이블카, 장호항의 동해안", "洞窟、海上缆车和庄湖港的东海岸", "East coast of caves, a sea cable car and Jangho Port", "洞窟と海上ケーブルカー、荘湖港の東海岸"],
  yeongwol: ["단종 유적과 동강, 별 보는 천문대의 강원 고을", "端宗遗迹、东江与观星天文台的江原小城", "Gangwon town of King Danjong sites, the Donggang and a stargazing observatory", "端宗の遺跡と東江、星の天文台がある江原の町"],
  hadong: ["섬진강과 화개장터, 녹차와 벚꽃길의 고을", "蟾津江、花开集市、绿茶与樱花路之乡", "Town of the Seomjingang, Hwagae Market, green tea and cherry blossoms", "蟾津江と花開市場、緑茶と桜並木の町"],
  boseong: ["녹차밭과 율포 해변, 벌교 꼬막의 고을", "绿茶园、栗浦海滩和筏桥血蚶之乡", "Town of green-tea fields, Yulpo Beach and Beolgyo cockles", "緑茶畑と栗浦の浜、筏橋のハイガイの町"],
  yangpyeong: ["두물머리와 용문사, 서울 가까운 강변 고을", "两水头与龙门寺，离首尔近的江边小城", "Riverside town near Seoul with Dumulmeori and Yongmunsa", "両水頭と龍門寺、ソウル近郊の川辺の町"],
  donghae: ["추암 해돋이와 묵호 언덕, 무릉계곡의 동해안 도시", "湫岩日出、墨湖山坡和武陵溪谷的东海岸城市", "East-coast city of Chuam sunrise, Mukho hills and Mureung Valley", "湫岩の日の出と墨湖の丘、武陵渓谷の東海岸の街"],
  gurye: ["화엄사와 노고단, 산수유꽃의 지리산 고을", "华严寺、老姑坛和山茱萸花的智异山小城", "Jirisan town of Hwaeomsa, Nogodan and cornelian cherry blossoms", "華厳寺と老姑壇、サンシュユの花の智異山の町"],
  geoje: ["바람의 언덕과 외도, 몽돌해변이 있는 남해안 섬", "有风之丘、外岛和卵石海滩的南海岸岛屿", "A south-coast island of Windy Hill, Oedo and pebble beaches", "風の丘と外島、玉石の浜がある南海岸の島"],
  yangyang: ["낙산사와 서핑 해변의 동해안", "有洛山寺和冲浪海滩的东海岸", "East coast of Naksansa and surf beaches", "洛山寺とサーフビーチの東海岸"],
  pyeongchang: ["오대산 절과 대관령 목장, 봉평 메밀의 고원", "五台山古寺、大关岭牧场和蓬坪荞麦的高原", "Highlands of Odaesan temples, Daegwallyeong ranches and Bongpyeong buckwheat", "五台山の寺と大関嶺の牧場、蓬坪のそばの高原"],
  jeongseon: ["아리랑시장과 레일바이크, 스카이워크의 강원 산골", "有阿里郎市场、铁路自行车和天空步道的江原山乡", "Gangwon mountains with Arirang Market, rail bikes and a skywalk", "アリラン市場とレールバイク、スカイウォークの江原の山里"],
  taean: ["꽃지 노을과 해안사구, 항구 해산물의 서해안", "花地日落、海岸沙丘与港口海鲜的西海岸", "West coast of Kkotji sunsets, sand dunes and port seafood", "コッチの夕日と海岸砂丘、港の海鮮の西海岸"],
  boryeong: ["대천해수욕장과 대천항, 열차로 가는 서해안", "大川海水浴场和大川港，可乘火车抵达的西海岸", "West coast of Daecheon Beach and port, reachable by train", "大川海水浴場と大川港、列車で行ける西海岸"],
  gongju: ["공산성과 무령왕릉, 백제 유적의 도시", "公山城与武宁王陵，百济遗迹之城", "City of Gongsanseong, King Muryeong and Baekje heritage", "公山城と武寧王陵、百済遺跡の街"],
  ganghwa: ["고인돌과 전등사, 갯벌 노을이 있는 서울 가까운 섬", "有支石墓、传灯寺和滩涂日落、离首尔近的岛", "Island near Seoul with dolmens, Jeondeungsa and mudflat sunsets", "支石墓と伝灯寺、干潟の夕日があるソウル近郊の島"],
  seoul: ['궁궐과 쇼핑, K-뷰티의 중심', '宫殿、购物与韩式美容中心', 'Palaces, shopping and K-beauty', '宮殿とショッピング、Kビューティーの中心'],
  busan: ['바다와 시장, 야경의 도시', '大海、市场与夜景之城', 'Beaches, markets and night views', '海と市場、夜景の街'],
  jeju: ['화산섬 자연과 바다 카페', '火山岛自然与海边咖啡馆', 'Volcanic nature and seaside cafés', '火山島の自然と海辺カフェ'],
  gyeongju: ['천년 신라의 유적', '千年新罗古迹', 'A thousand years of Silla heritage', '千年の新羅の遺跡'],
  gangneung: ['커피 거리와 동해 바다', '咖啡街与东海', 'Coffee street and the East Sea', 'コーヒー通りと東海'],
  jeonju: ['한옥마을과 비빔밥', '韩屋村与拌饭', 'Hanok village and bibimbap', '韓屋村とビビンバ'],
  yeosu: ['밤바다와 섬 풍경', '夜海与海岛风光', 'Night sea and island views', '夜の海と島の風景'],
  gunsan: ['근대 거리와 고군산군도 바다', '近代街道与古群山群岛', 'Modern-era streets and the Gogunsan islands', '近代の街並みと古群山の海'],
  mokpo: ['해상케이블카와 유달산, 바다 분수', '海上缆车、儒达山与海上喷泉', 'Sea cable car, Yudalsan and fountain shows', '海上ケーブルカーと儒達山'],
  danyang: ['남한강 절벽과 동굴, 스카이워크', '南汉江悬崖、洞窟与天空步道', 'River cliffs, caves and a skywalk', '南漢江の断崖と洞窟、スカイウォーク'],
  pohang: ['동해 일출과 바다 위 걷는 조형물', '东海日出与海边步行雕塑', 'East Sea sunrise and a walkable sculpture', '東海の日の出と歩ける造形物'],
  sokcho: ['설악산과 동해 바다, 시장 먹거리를 함께 즐기는 강원 바닷가 도시', '雪岳山、东海与市场美食兼备的江原海滨城市', 'Gangwon seaside city of Seoraksan, the East Sea and market food', '雪岳山と東海、市場グルメがそろう江原の港町'],
  daegu: ['근대골목·시장·야경과 대구 10미를 함께 즐기는 도시', '近代胡同、市场、夜景与大邱十味', 'Modern alleys, markets, night views and Daegu\'s 10 signature dishes', '近代路地・市場・夜景と大邱十味の街'],
  chuncheon: ['호수와 강 위 스카이워크, 막국수·닭갈비의 도시', '湖泊与江上天空步道，荞麦冷面与铁板鸡之城', 'Lakes, a river skywalk, makguksu and dakgalbi', '湖と川のスカイウォーク、マックッス・タッカルビの街'],
  tongyeong: ['한려수도 바다와 케이블카, 벽화마을과 충무김밥', '闲丽水道海景、缆车、壁画村与忠武紫菜包饭', 'Hallyeo waterway views, a cable car, mural village and Chungmu gimbap', '閑麗水道の海とケーブルカー、壁画村と忠武キンパ'],
  ulsan: ["국가정원과 바다, 고래·언양불고기로 이름난 동해 산업 도시", "以国家庭园、大海、鲸鱼和彦阳烤牛肉闻名的东海岸工业城市", "East Sea industrial city of a national garden, whales and Eonyang bulgogi", "国家庭園と海、クジラと彦陽プルコギで知られる東海岸の産業都市"],
  damyang: ["대숲과 메타세쿼이아 가로수길, 떡갈비·대통밥의 남도 대나무 고장", "竹林与水杉林荫路、牛肉饼和竹筒饭的南道竹乡", "Southern bamboo town of forests, metasequoia roads, tteokgalbi and bamboo rice", "竹林とメタセコイア並木、トッカルビと竹筒ご飯の南道の竹の里"],
  gapyeong: ['북한강 섬과 정원, 닭갈비·잣으로 이름난 서울 근교 여행지', '以北汉江小岛、庭园、辣炒鸡排和松子闻名的首尔近郊', 'Riverside escape near Seoul of islands, gardens, dakgalbi and pine nuts', '北漢江の島と庭園、タッカルビと松の実で知られるソウル近郊'],
  incheon: ['개항장과 차이나타운, 짜장면과 월미도 바다로 이름난 서해 항구 도시', '以开港场、中华街、炸酱面和月尾岛海景闻名的西海港口城市', 'West Sea port city of the old open port, Chinatown, jajangmyeon and Wolmido', '開港場とチャイナタウン、ジャジャン麺と月尾島の海で知られる西海の港町'],
  andong: ["하회마을과 서원, 찜닭·간고등어로 이름난 경북 유교 문화 여행지", "以河回村、书院和安东炖鸡闻名的庆北儒家文化之城", "Gyeongbuk's Confucian heartland of Hahoe, academies and jjimdak", "河回村と書院、チムダクで知られる慶北の儒教文化の町"],
  namhae: ["독일마을·보리암·다랭이마을을 해안 도로로 잇는 멸치쌈밥의 섬", "以海岸公路串联德国村、菩提庵和梯田村的鳀鱼包饭之岛", "Island of coastal drives linking German Village, Boriam and terraced paddies, home of anchovy ssambap", "ドイツ村・菩提庵・棚田を海岸道路で結ぶカタクチイワシ包みご飯の島"],
  daejeon: ["한빛탑·한밭수목원과 칼국수·성심당 빵으로 이름난 KTX 1시간 과학 도시", "以韩光塔、树木园、刀切面和圣心堂面包闻名的科学之城", "Science city of Hanbit Tower, kalguksu and Sungsimdang bread, an hour by KTX", "ハンビッ塔と樹木園、カルグクスと聖心堂のパンで知られる科学の町"],
  wonju: ["뮤지엄 산과 소금산 출렁다리, 치악산을 KTX-이음으로 잇는 강원 관문 도시", "以山博物馆、小金山吊桥和雉岳山闻名的江原门户城市", "Gangwon's gateway city of Museum SAN, Sogeumsan bridges and Chiaksan", "ミュージアムSAN・小金山の吊り橋・雉岳山の江原の玄関都市"],
  cheongju: ["대통령 별장 청남대와 상당산성, 간장 삼겹살로 이름난 충북 도청 도시", "以青南台、上党山城和酱油五花肉闻名的忠北首府", "Chungbuk's capital of Cheongnamdae villa, Sangdang fortress and soy-dipped pork belly", "青南台と上党山城、醤油サムギョプサルで知られる忠北の道庁所在地"],
  paju: ["임진각·DMZ와 마장호수·감악산 출렁다리, 헤이리 예술마을을 묶는 서울 북쪽 근교 도시", "临津阁·DMZ、马场湖与绀岳山吊桥、Heyri艺术村所在的首尔北郊城市", "Seoul's northern neighbor of Imjingak, the DMZ, lake bridges and Heyri", "臨津閣・DMZ、二つの吊り橋、ヘイリ芸術村のソウル北の近郊都市"],
  suncheon: ["순천만 갈대와 국가정원, 낙안읍성이 있는 전남 동부 도시", "有顺天湾芦苇、国家庭园和乐安邑城的全南东部城市", "Jeonnam city of Suncheonman reeds, national garden and Naganeupseong", "順天湾の葦原と国家庭園、楽安邑城がある全南東部の都市"],
  suwon: ["세계유산 수원화성과 화성행궁, 왕갈비·통닭·순대로 이름난 경기도 도청 도시", "以世界遗产水原华城、华城行宫和排骨、炸鸡、血肠闻名的京畿道首府", "Gyeonggi's capital of Hwaseong Fortress, the palace, galbi, fried chicken and sundae", "世界遺産の水原華城と華城行宮、カルビ・チキン・スンデで知られる京畿道の道庁所在地"],
  jecheon: ["의림지와 청풍호, 약초 음식으로 알려진 충북 북부 호수 도시", "以义林池、清风湖和药膳闻名的忠北北部湖城", "Northern Chungbuk city of Uirimji, Cheongpung Lake and herbal cuisine", "義林池と清風湖、薬膳で知られる忠北北部の湖の町"],
  namwon: ["광한루원과 추어탕, 지리산 자락의 전북 남원", "以广寒楼苑、泥鳅汤和智异山闻名的全北南原", "Namwon: Gwanghalluwon, loach soup and the foot of Jirisan", "広寒楼苑とチュオタン、智異山麓の全北南原"],
  asan: ["온천과 충무공 유적, 외암마을이 있는 전철로 가는 충남 도시", "有温泉、李舜臣史迹和外岩村、可乘地铁抵达的忠南城市", "A Chungnam city reachable by subway, with hot springs, Admiral Yi sites and Oeam Village", "温泉と李舜臣ゆかりの史跡、外岩村がある電車で行ける忠南の町"],
  buyeo: ["백제의 마지막 도읍 사비, 세계유산 유적과 백마강이 있는 충남의 역사 도시", "百济最后都城泗沘，拥有世界遗产与白马江的忠南历史城市", "Sabi, the last Baekje capital, with World Heritage sites on the Baengmagang River", "百済最後の都・泗沘、世界遺産と白馬江の忠南の歴史の町"],
  pocheon: ["산정호수와 한탄강 협곡, 이동갈비로 이름난 경기 북부 근교 여행지", "以山井湖、汉滩江峡谷和二东排骨闻名的京畿北部近郊旅游地", "Northern Gyeonggi getaway of Sanjeong Lake, the Hantan gorge and Idong galbi", "山井湖と漢灘江の峡谷、二東カルビで知られる京畿北部の近郊旅行地"]
};

for (const r of OV_IDS) REGION_TAG[r] = REGIONS[r].tag;
const countryName = cc => OVD.countries[cc] ? tr4(OVD.countries[cc]) : T.korea;

/* district lookup from geometry */
const DISTRICTS = {};
{ const _di = {}; for (const reg of Object.values(GEO.regions)) for (const d of reg.districts) { d.ids = []; _di[d.id] = d; } for (const p of PLACES) { const d = _di[GEO.pd[p.id]]; if (d) d.ids.push(p.id); } }   // 2026-12-13: 구역 장소 목록은 pd 로 페이지에서 만든다(가볍게)
for (const [r, reg] of Object.entries(GEO.regions)) for (const d of reg.districts) DISTRICTS[d.id] = Object.assign({ r }, d);
for (const p of PLACES) p.dist = GEO.pd[p.id]; for (const p of EVENTS) p.dist = GEO.pd[p.id];
/* 2026-12-14 가볍게: 해외 장소는 klink/places-ov.json 에서 따로 받아 PLACES·PBY·구역에 붙인다.
   저장된 여행·주소에 해외가 있으면 받은 뒤 시작하고(main.js), 아니면 시작 후 바로 받아 둔다. 받기 전 해외 동작은 받은 뒤 이어서 한다. */
let OV_READY = !window.__PLOV__, OV_WAIT = [];
function ovMerge(list) {
  const di = {}; for (const reg of Object.values(GEO.regions)) for (const d of reg.districts) di[d.id] = d;
  for (const p of list) {
    if (PBY[p.id]) continue;
    if (p.rsv === undefined) p.rsv = false; if (p.prem === undefined) p.prem = false; if (!p.closed) p.closed = []; if (p.cost === undefined) p.cost = null; if (p.meal === undefined) p.meal = null; if (p.st === undefined) p.st = ''; if (p.est === undefined) p.est = null;
    PLACES.push(p); PBY[p.id] = p; p.dist = GEO.pd[p.id]; const d = di[p.dist]; if (d && d.ids && !d.ids.includes(p.id)) d.ids.push(p.id);
  }
  for (const l in PL_DONE) if (l !== 'ko') { try { plMerge(l); } catch (e) {} }
  OV_READY = true; if (typeof S !== 'undefined' && S.saved) S.saved = S.saved.filter(id => PBY[id]); const w = OV_WAIT; OV_WAIT = []; w.forEach(f => { try { f(); } catch (e) { console.error(e); } });
}
function ovLoad(cb) {
  if (OV_READY) { if (cb) cb(); return true; }
  if (cb) OV_WAIT.push(cb);
  if (ovLoad.busy) return false; ovLoad.busy = 1;
  const go = n => fetch('/klink/places-ov.json?v=' + window.__PLOV__).then(r => { if (!r.ok) throw new Error(r.status); return r.json(); }).then(ovMerge)
    .catch(e => { if (n < 2) setTimeout(() => go(n + 1), 1500); else { console.error('places-ov', e); ovLoad.busy = 0; } });
  go(0); return false;
}

/* ---------- 어라운드툴 연결 데이터 ---------- */
// build.py가 만드는 /klink/around-lite.json(2026-12-13: 페이지에 넣지 않고 따로 받아 첫 화면을 가볍게).
let AROUND = window.__AROUND__ || null;
const JEJU_SI = { jj_city: '제주시', jj_aewol: '제주시', jj_hallim: '제주시', jj_halla: '제주시', jj_andeok: '서귀포시', jj_jungmun: '서귀포시', jj_seogwipo: '서귀포시', jj_seongsan: '서귀포시' };
const aroundRegion = r => { const a = (AROUND && AROUND.regions && AROUND.regions[r]) || null;
  if (a && !a._ev) { a._ev = 1; for (const c of a.courses || []) for (const d of c.days) d.ids = d.ids.filter(id => !(PBY[id] && PBY[id].ev && !evLive(PBY[id]))); }   // 끝난 행사는 추천 코스에서도 뺀다
  return a; };
function aroundGu(did) {
  const d = DISTRICTS[did], ar = d && aroundRegion(d.r); if (!ar || !ar.gus.length) return null;
  const name = JEJU_SI[did] || d.n[0];
  return ar.gus.find(g => g.gu === name) || (d.kind === 'zone' && ar.gus.length === 1 ? ar.gus[0] : null);
}
function loadAround(done) {
  if (!/^https?:$/.test(location.protocol) || !/aroundtool\.com$|^localhost$/.test(location.hostname)) return;
  fetch('around-lite.json').then(r => r.ok ? r.json() : null).then(j => { if (j && j.regions) { AROUND = j; done && done(); } }).catch(() => {});
}

/* ---------- small helpers ---------- */
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const tr4 = arr => arr[LANG_IDX[S.lang]] ?? arr[0];
const pn = id => { const p = PBY[id]; return p ? (p.n[S.lang] || p.n.ko) : ''; };
const pd = id => { const p = PBY[id]; return p ? (p.d[S.lang] || (S.lang !== 'ko' && p.d.en) || p.d.ko) : ''; };
/* 2026-12-13 언어 나눠 받기: 영어·중국어·일본어 이름/설명은 klink/i18n/<언어>.js 에서 받아 붙인다 */
const PL_DONE = { ko: true };
function plMerge(l) { const pk = (window.__PL_I18N__ || {})[l]; if (!pk) return false; for (const id in pk) { const p = PBY[id]; if (!p) continue; const [n, d] = pk[id]; if (n) p.n[l] = n; if (d) p.d[l] = d; } PL_DONE[l] = true; return true; }
function plLoad(l, cb) { if (!l || PL_DONE[l]) return true; if (plMerge(l)) return true; if (plLoad[l]) return false; plLoad[l] = 1;
  const s = document.createElement('script'); s.src = '/klink/i18n/' + l + '.js?v=' + ((window.__PL_IV__ || {})[l] || ''); s.onload = () => { if (plMerge(l) && cb) cb(); }; document.head.appendChild(s); return false; }
const rn = r => REGIONS[r] ? tr4(REGIONS[r].t) : r;
const dn = id => DISTRICTS[id] ? tr4(DISTRICTS[id].n) : '';
const sn = id => STAY_BY[id] ? tr4(STAY_BY[id].t) : '';
const an = code => AIRPORTS[code] ? tr4(AIRPORTS[code].t) : code;
function hav(a, b) { const R = 6371, t = Math.PI / 180; const dLa = (b.lat - a.lat) * t, dLo = (b.lng - a.lng) * t;
  const x = Math.sin(dLa / 2) ** 2 + Math.cos(a.lat * t) * Math.cos(b.lat * t) * Math.sin(dLo / 2) ** 2; return 2 * R * Math.asin(Math.sqrt(x)); }
const hm = v => { v = ((v % 24) + 24) % 24; const h = Math.floor(v + 1e-6), m = Math.round((v - h) * 60); return `${String(h + (m === 60 ? 1 : 0)).padStart(2, '0')}:${String(m % 60).padStart(2, '0')}`; };
const toDate = s => new Date(s + 'T00:00:00');
const fmtD = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
const addDays = (s, n) => { const d = toDate(s); d.setDate(d.getDate() + n); return fmtD(d); };
function tripDates() { const out = []; let d = S.trip.start; for (let i = 0; i < 14 && d <= S.trip.end; i++) { out.push(d); d = addDays(d, 1); } return out.length ? out : [S.trip.start]; }
function catIcon(c) { return ICONS['c_' + c] || ICONS.c_palace; }

/* ---------- travel model ---------- */
// mode: walk | subway | taxi | car | rail | flight | airport
function legBetween(a, b, r) {
  const L = legRaw(a, b, r);
  if (isOv(r)) { L.cost = 0; L.ov = true; }   // 해외 교통비는 계산하지 않는다 (현지 요금 확인)
  return L;
}
function legRaw(a, b, r) {
  const km = hav(a, b);
  if (km < 0.05) return { mode: 'walk', min: 0, km: 0, cost: 0 };
  if (km > 40 && inCar(r) && a && b && a.r && b.r && a.r !== b.r) { const m = carMin(a, b); return { mode: 'own', min: m, km, cost: 0 }; }   /* 12-29 K119: 가는 길에 들른 곳에서 여행지까지는 고속도로로 */
  if (km > 0.9 && inCar(r)) return { mode: 'own', min: km < 22 ? Math.round(6 + km * 1.3 * 1.9) : Math.round(10 + km * 1.3 * 1.25), km, cost: 0 };   /* 12-27 K75: 차로 간 여행은 여행지 안에서도 차로. 기름값·주차비는 직접 넣는다 */
  if (km > 0.35 && km <= 0.9 && S.trip.easy) return { mode: 'taxi', min: Math.round(5 + km * 1.3 * 1.9), km, cost: 4800, group: true };   /* 12-28 K85 덜 걷기 */
  if (km <= 0.9) return { mode: 'walk', min: Math.max(4, Math.round(km * 1.25 / 4.5 * 60)), km, cost: 0 };
  if (REGIONS[r] && REGIONS[r].sub && km < 30 && !(S.trip.mv === 'taxi' && km < 22)) return { mode: 'subway', min: Math.round(10 + km * 1.25 * 2.1), km, cost: 1500 };
  if (km < 22) return { mode: 'taxi', min: Math.round(6 + km * 1.3 * 1.9), km, cost: Math.round((4800 + Math.max(0, km * 1.3 - 1.6) * 760) / 100) * 100, group: true };
  return { mode: 'car', min: Math.round(10 + km * 1.3 * 1.25), km, cost: Math.round((4800 + km * 1.3 * 760) / 1000) * 1000, group: true };
}
function interRegion(a, b) {
  if (a === b) return null;
  const A = REGIONS[a], B = REGIONS[b];
  if (isOv(a) || isOv(b)) {   // 해외: 같은 나라 가까운 도시는 기차·버스, 멀거나 나라가 다르면 항공편 (시간만 어림, 요금은 계산 안 함)
    const km = hav(A, B);
    if (A.cc === B.cc && km < 320) { const ride = Math.round((km * 0.75 + 20) / 5) * 5; return { mode: 'rail', min: ride + 40, ride, cost: 0, ov: true }; }
    const ride = Math.round((km / 780 * 60 + 35) / 5) * 5;
    return { mode: 'flight', min: ride + (A.cc === B.cc ? 110 : 190), ride, cost: 0, ov: true };
  }
  if (ownCar(a) && ownCar(b)) { const ride = carMin(A, B); return { mode: 'own', min: ride, ride, cost: 0 }; }
  if (A.fly || B.fly) return { mode: 'flight', min: 70 + 100, ride: 70, cost: 70000 };
  let ride;
  if (a === 'seoul') ride = B.fromSeoul; else if (b === 'seoul') ride = A.fromSeoul;
  else ride = Math.round((hav(A, B) * 0.6 + 25) / 5) * 5;
  return { mode: 'rail', min: ride + 40, ride, cost: Math.round(ride * 360 / 100) * 100 };
}
/* 2026-12-27 K70 대표 컨펌: 국내 여행에서 내 자동차로 오가기(S.trip.car). 시간은 직선거리로만 어림(도로 1.25배, 평균 85km/h, 여유 15분). 제주·울릉도는 차로 바로 갈 수 없어 그대로 둔다 */
const ownCar = r => !!(S.trip.car && tripAir().home && r && REGIONS[r] && !REGIONS[r].fly && r !== 'ulleungdo');
const inCar = r => !!(S.trip.car && r && REGIONS[r] && !isOv(r) && r !== 'ulleungdo' && tripAir().home);
const carMin = (a, b) => (typeof wayInter === 'function' && wayInter(a, b)) || Math.round((hav(a, b) * 0.88 + 15) / 5) * 5;
// airport <-> a point inside region r
function airportLeg(code, pt, r) {
  const ap = AIRPORTS[code];
  if (ap.home) {   // 집 근처 역 ↔ 여행지: 같은 도시면 시내 이동, 제주는 항공, 나머지는 KTX·기차 (시간만 어림)
    if (ap.r === r) { const L = legBetween(ap, pt, r); return Object.assign({}, L, { home: true }); }
    const last = legBetween(REGIONS[r], pt, r);
    if (ownCar(r) && !(ap.r && REGIONS[ap.r].fly)) return { mode: 'own', min: carMin(ap, pt), km: 0, cost: 0, via: true, home: true };
    if (REGIONS[r].fly || (ap.r && REGIONS[ap.r].fly)) return { mode: 'flight', min: 170 + last.min, km: 0, cost: 0, via: true, home: true };
    const ride = code === 'SEL' && REGIONS[r].fromSeoul ? REGIONS[r].fromSeoul : ap.r && REGIONS[ap.r] && r === 'seoul' && REGIONS[ap.r].fromSeoul ? REGIONS[ap.r].fromSeoul : Math.round((hav(ap, REGIONS[r]) * 0.6 + 25) / 5) * 5;
    return { mode: 'rail', min: ride + last.min, km: 0, cost: 0, via: true, home: true };
  }
  if (ap.to) {   // 해외 공항: 여행 가이드의 '공항 → 시내' 시간에 도심에서 떨어진 만큼 더한다
    if (ap.to[r] != null) return { mode: 'airport', min: Math.round(ap.to[r] + hav(REGIONS[r], pt) * 2.2), km: 0, cost: 0, ov: true };
    const mid = interRegion(ap.r, r), last = legBetween(REGIONS[r], pt, r);
    return { mode: mid.mode, min: ap.to[ap.r] + mid.min + last.min, km: 0, cost: 0, via: true, ov: true };
  }
  if (isOv(r)) { const mid = interRegion(ap.r, r), last = legBetween(REGIONS[r], pt, r); return { mode: 'flight', min: 60 + mid.min + last.min, km: 0, cost: 0, via: true, ov: true }; }
  if (ap.r === r) {
    const km = hav(ap, pt);
    if (code === 'ICN') return { mode: 'airport', min: Math.round(18 + km * 1.05), km, cost: 12000 };
    if (code === 'GMP' && r === 'seoul') return { mode: 'subway', min: Math.round(12 + km * 2.1), km, cost: 1800 };
    if (code === 'PUS') return { mode: 'airport', min: Math.round(15 + km * 2), km, cost: 3000 };
    return { mode: 'taxi', min: Math.round(6 + km * 1.3 * 1.9), km, cost: Math.round((4800 + km * 1.3 * 760) / 100) * 100, group: true };
  }
  const hub = REGIONS[ap.r], first = airportLeg(code, hub, ap.r), mid = interRegion(ap.r, r), last = legBetween(REGIONS[r], pt, r);
  return { mode: mid.mode, min: first.min + mid.min + last.min, km: 0, cost: first.cost + mid.cost, via: true };
}
/* ---------- 여행 나라와 공항 ---------- */
// 담은 곳이 가장 많은 나라가 이번 여행 나라. 공항은 그 나라 공항 중에서 고른 것, 없으면 저장이 가장 많은 도시의 공항.
let _taKey = null, _ta = null;
function tripAir() {
  const key = S.saved.join(',') + '|' + S.trip.arr + '|' + S.trip.dep + '|' + (S.ui.r || '') + '|' + (S.ui.scope || '') + '|' + tripKind();
  if (key === _taKey) return _ta;
  const cnt = {}, rc = {};
  for (const id of S.saved) { const r = PBY[id].r, cc = REGIONS[r].cc; cnt[cc] = (cnt[cc] || 0) + 1; rc[r] = (rc[r] || 0) + 1; }
  const pick = AIRPORTS[S.trip.arr];   // 해외 여행인데 아직 도시를 안 골랐으면 고른 공항의 나라
  const cc = Object.keys(cnt).sort((a, b) => cnt[b] - cnt[a])[0] || (S.ui.r && REGIONS[S.ui.r] ? REGIONS[S.ui.r].cc : null)
    || (tripKind() === 'ov' && pick && pick.cc !== 'kr' ? pick.cc : 'kr');
  const home = cc === 'kr' && tripKind() === 'kr';   // 국내 여행: 역에서 출발
  const ok = c => AIRPORTS[c] && AIRPORTS[c].cc === cc && !!AIRPORTS[c].home === home;
  let def = home ? 'SEL' : 'ICN';
  if (cc !== 'kr') {
    const top = Object.keys(rc).filter(r => REGIONS[r].cc === cc).sort((a, b) => rc[b] - rc[a])[0] || (S.ui.r && REGIONS[S.ui.r] && REGIONS[S.ui.r].cc === cc ? S.ui.r : OV_IDS.find(r => REGIONS[r].cc === cc));
    def = REGIONS[top].air;
  }
  _taKey = key; _ta = { cc, ov: cc !== 'kr', home, arr: ok(S.trip.arr) ? S.trip.arr : def, dep: ok(S.trip.dep) ? S.trip.dep : def };
  return _ta;
}
// 여행 유형: kr 국내 여행(한국에 사는 사람) · ov 해외 여행 · visit 한국 방문(외국에서 오는 사람). 고르지 않았으면 언어로 정한다.
// 여행 유형을 바꿀 때 기본 시각: 국내 여행은 아침 8시 출발·밤 9시 도착, 비행기는 오전 도착·저녁 출국
function setKindTimes(t, k) { const H = k === 'kr'; if ((t.arrT === 9 || t.arrT === 8 || t.arrT === 10) && (t.depT === 19 || t.depT === 21)) { t.arrT = H ? 8 : 10; t.depT = H ? 21 : 19; } }
function tripKind() { return S.trip.kind || (S.lang === 'ko' ? 'kr' : 'visit'); }
// 공항·역에서 쓰는 여유 시간(시간): 입국 심사·출국 수속은 공항만
const arrBuf = () => tripAir().home ? 0 : 1, depBuf = () => tripAir().home ? 0.4 : 2.5;
function regionOfPoint(pt) { let best = 'seoul', bd = 1e9; for (const r of REGION_IDS) { const d = hav(REGIONS[r], pt); if (d < bd) { bd = d; best = r; } } return best; }

/* ---------- state & persistence ---------- */
const KEY = 'klink-v2', KEY3 = 'klink-v3';
/* 기본 여행 날짜 (2026-12-05): 오늘 기준 다음 금요일부터 2박 3일 */
const ymd = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
function nextWeekend() { const d = new Date(); let add = (5 - d.getDay() + 7) % 7; if (add === 0) add = 7; d.setDate(d.getDate() + add); const e = new Date(d); e.setDate(e.getDate() + 2); return [ymd(d), ymd(e)]; }
const DEFAULT = () => ({
  v: 2, lang: null, seenIntro: false,
  trip: { start: nextWeekend()[0], end: nextWeekend()[1], people: 2, party: 1, budget: 1, pace: 1, interests: ['palace', 'food', 'night'], kind: null, nd: 1,   /* nd: 날짜를 아직 안 정함(자동으로 채운 다음 주말). 이용자가 고르면 pick=1 */
          arr: 'ICN', arrT: 9, dep: 'ICN', depT: 19 },
  saved: [], order: [], plan: null, stayOv: {},
  ui: { tab: 'map', lvl: 'korea', scope: 'kr', r: null, d: null, sel: null, filter: 'all', day: 0, mode3d: false }
});
let S = DEFAULT();
/* 이 기기에 자동 저장 (2026-12-05 대표 승인): 새로고침·뒤로 가기에도 담은 곳·일정이 남는다. 서버로 보내지 않는다.
   공유 링크(?trip=)로 열었을 때는 그 일정을 먼저 보여 준다. 여행 날짜가 이미 지났으면 같은 길이로 다음 주말로 옮긴다. */
let RESTORED = false;
/* 2026-12-14 대표 지시: 회원은 여행기록을 계정(서버)에 저장해 나가도 남고, 비회원은 이 탭에서만(sessionStorage) — 탭을 닫으면 사라진다.
   회원 = 어라운드툴 로그인 정보(at_story_auth)가 있는 기기. 비회원 기기에 예전에 저장된 기록도 바로 이 규칙을 따른다(이번 탭으로 옮기고 기기 저장은 지움). */
const K_API = 'https://aroundtool-api.aroundtool.workers.dev';
const MEMBER = (() => { try { return !!JSON.parse(localStorage.getItem('at_story_auth') || 'null'); } catch (e) { return false; } })();
const STORE = (() => { try { return MEMBER ? localStorage : sessionStorage; } catch (e) { return null; } })();
try {
  if (!MEMBER) { const old = localStorage.getItem(KEY3); if (old && !sessionStorage.getItem(KEY3)) sessionStorage.setItem(KEY3, old); localStorage.removeItem(KEY3); }
  else if (!localStorage.getItem(KEY3) && sessionStorage.getItem(KEY3)) { localStorage.setItem(KEY3, sessionStorage.getItem(KEY3)); sessionStorage.removeItem(KEY3); }   // 비회원으로 쓰다가 로그인한 탭: 그 기록을 계정으로
} catch (e) {}
/* 2026-12-23 같은 곳이 두 번 있던 장소를 합쳤다: 예전 이름으로 저장한 기록을 새 이름으로 잇는다 */
const ID_MOVED = { jeonju_nambu: 'jn_night', zj_glass: 'zj_canyon' };
function idNow(d) {
  try { const t = JSON.stringify(d); if (!d || !Object.keys(ID_MOVED).some(k => t.includes('"' + k + '"'))) return d;
    const o = JSON.parse(t.replace(/"(jeonju_nambu|zj_glass)"/g, (m, k) => '"' + ID_MOVED[k] + '"'));
    if (o.saved) o.saved = [...new Set(o.saved)]; return o; } catch (e) { return d; }
}
try {
  localStorage.removeItem(KEY);
  const raw = STORE && STORE.getItem(KEY3);
  if (raw && !/[?&]trip=/.test(location.search)) {
    const d = idNow(JSON.parse(raw)), base = DEFAULT();
    if (d && d.v === 3) {
      S = Object.assign(base, d, { trip: Object.assign(base.trip, d.trip || {}), ui: Object.assign(base.ui, d.ui || {}, { sel: null }) });
      RESTORED = true;
      if (S.trip.end < ymd(new Date()) && !S.plan && !(S.saved || []).length) {   /* 2026-12-14: 일정·저장이 있는 지난 여행은 '다녀온 여행'으로 남겨 후기를 쓰게 한다 */ const n = Math.max(0, Math.round((new Date(S.trip.end) - new Date(S.trip.start)) / 864e5)), [a] = nextWeekend(), e = new Date(a); e.setDate(e.getDate() + n); S.trip.start = a; S.trip.end = ymd(e); S.plan = null; S._replan = true; }
    }
  }
} catch (e) { S = DEFAULT(); }
const LOAD_AT = S._at || 0;   // 2026-12-14 이 기기에서 불러온 기록의 시각(계정 기록과 비교)
S.ui.dayOpen = false;   // 2026-12-14 일정 날짜 카드는 열 때마다 접힌 상태로 시작
S.ui.mode3d = false;   // 2026-12-12 3D 버튼 뺌 — 켜 둔 기기도 2D로
myReg(S.my);
S.saved = S.saved.filter(id => PBY[id] || !OV_READY); S.order = (S.order || []).filter(r => REGIONS[r]);
let saveT = null;
function stateJSON() { const o = Object.assign({}, S, { v: 3 }); delete o._replan; return JSON.stringify(o); }
function persist() {
  clearTimeout(saveT); S._at = Date.now();
  saveT = setTimeout(() => { saveT = null; try { STORE.setItem(KEY3, stateJSON()); } catch (e) {} cloudPush(); guestNote(); }, 300);
}
window.addEventListener('pagehide', () => { if (saveT) { clearTimeout(saveT); saveT = null; try { STORE.setItem(KEY3, stateJSON()); } catch (e) {} cloudPush(true); } });

/* ── 회원: 계정 저장 (GET/PUT /klink/state). 로그인 토큰은 여행 이야기와 같은 at_story_auth 를 쓰고, 만료가 가까우면 새로 받는다. ── */
let cloudT = null, cloudBusy = null;
function kToken() {
  let a = null; try { a = JSON.parse(localStorage.getItem('at_story_auth') || 'null'); } catch (e) {}
  if (!a) return Promise.resolve(null);
  if (a.expires_at - Date.now() / 1e3 > 90) return Promise.resolve(a.access_token);
  if (!a.refresh_token) return Promise.resolve(null);
  return fetch(K_API + '/auth/refresh', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ refresh_token: a.refresh_token }) })
    .then(r => r.ok ? r.json() : null).then(j => { if (!j || !j.access_token) return null; try { localStorage.setItem('at_story_auth', JSON.stringify(j)); } catch (e) {} return j.access_token; }).catch(() => null);
}
/* 12-28 U21: 같은 저장 자리에 사이트(site.js)가 둔 담은 글(art·artx)을 지운 채 올리지 않는다. 받은 적이 없으면 이 기기의 목록으로 */
let ART = null;
function cloudJSON() { const o = JSON.parse(stateJSON()); delete o.art; delete o.artx; let a = ART; if (!a && Date.now() >= Date.UTC(2027, 0, 4, 15)) try { const L = JSON.parse(localStorage.getItem('at_saved') || '[]'), X = JSON.parse(localStorage.getItem('at_saved_x') || '{}'); if ((L || []).length || Object.keys(X || {}).length) a = [L, X]; } catch (e) {} if (a) { if (a[0]) o.art = a[0]; if (a[1]) o.artx = a[1]; } return JSON.stringify(o); }
function cloudPush(now) {
  if (!MEMBER) return; clearTimeout(cloudT);
  const go = () => kToken().then(t => { if (!t) return; const body = cloudJSON(); if (body.length > 190000) return; try { localStorage.setItem('klink-put', String(Date.now())); } catch (e) {}
    return fetch(K_API + '/klink/state', { method: 'PUT', keepalive: body.length < 60000, headers: { 'Content-Type': 'application/json', Authorization: 'Bearer ' + t }, body }); }).catch(() => {});
  if (now) go(); else cloudT = setTimeout(go, 2000);
}
function cloudPull() {   // 열 때 계정 기록이 이 기기보다 새로우면 그것으로 바꾼다. 계정이 비어 있으면 이 기기 기록을 올린다.
  if (!MEMBER || /[?&]trip=/.test(location.search)) return;
  return kToken().then(t => t && fetch(K_API + '/klink/state', { headers: { Authorization: 'Bearer ' + t } })).then(r => r && r.ok ? r.json() : null).then(j => {
    if (!j) return; if (j.data && (j.data.art || j.data.artx)) { ART = [j.data.art, j.data.artx]; delete j.data.art; delete j.data.artx; }
    const d = idNow(j.data);
    if (!d || d.v !== 3) { if (S.saved.length || S.plan || (S.trips || []).length) cloudPush(true); return; }
    if ((d._at || 0) <= LOAD_AT) { if (LOAD_AT > (d._at || 0)) cloudPush(true); return; }
    const base = DEFAULT(), ui = S.ui;
    S = Object.assign(base, d, { trip: Object.assign(base.trip, d.trip || {}), ui: Object.assign(base.ui, ui, { sel: null }) });
    myReg(S.my);
    S.saved = S.saved.filter(id => PBY[id] || !OV_READY); coReset();
    try { STORE.setItem(KEY3, stateJSON()); } catch (e) {}
    try { renderAll(); } catch (e) {}
  }).catch(() => {});
}
let PULLED = null; const pullOnce = () => PULLED || (PULLED = Promise.resolve(cloudPull()));   // 같이 고치기 링크(co.js)는 계정 기록을 먼저 받고 연다
setTimeout(pullOnce, 600);

/* ── 비회원: 탭을 닫으면 기록이 사라진다는 안내 (처음 저장할 때 한 번) + 나갈 때 브라우저 확인창 ── */
const GUEST_T = {
  ko: ['비회원은 이 창을 닫으면 여행기록이 사라져요. 계속 저장하려면 회원가입(로그인)해 주세요.', '로그인하고 저장'],
  en: ['As a guest, your trip is lost when you close this tab. Sign in to keep it.', 'Sign in to save'],
  zh: ['未登录时，关闭此页面后行程记录会消失。登录即可保存。', '登录并保存'],
  ja: ['ゲストはこのタブを閉じると旅行の記録が消えます。保存するにはログインしてください。', 'ログインして保存']
};
let LEAVING_OK = false;
function guestLine() { if (MEMBER) return ''; try { if (!sessionStorage.getItem('klink-guest-line')) { sessionStorage.setItem('klink-guest-line', '1'); setTimeout(() => track('klink_guest_note', { where: 'plan' }), 0); } } catch (e) {}
  const t = { ko: ['창을 닫아도 남기려면 로그인해 주세요', '로그인'], en: ['Sign in to keep this trip after closing', 'Sign in'], zh: ['登录后关闭窗口也能保留', '登录'], ja: ['閉じても残すにはログインしてください', 'ログイン'] }[S.lang] || ['창을 닫아도 남기려면 로그인해 주세요', '로그인'];
  return `<div class="k-gline"><span>${t[0]}</span><a href="/story/?login=1" data-guest-login>${t[1]}</a></div>`; }
function guestNote() {
  return;   /* 2026-12-19 대표(사용성 4번): 떠 있는 안내 상자는 알림과 겹쳐서 끔 → 일정 화면 안 한 줄(guestLine)로 */
  if (MEMBER || !(S.saved.length || S.plan)) return;
  try { if (sessionStorage.getItem('klink-guest-note')) return; sessionStorage.setItem('klink-guest-note', '1'); } catch (e) { return; }
  const t = GUEST_T[S.lang] || GUEST_T.ko, el = document.createElement('div');
  el.className = 'k-guest'; el.setAttribute('role', 'status');
  el.innerHTML = `<p></p><a href="/story/?login=1" data-guest-login></a><button type="button" aria-label="닫기">×</button>`;
  el.querySelector('p').textContent = t[0]; el.querySelector('a').textContent = t[1];
  el.querySelector('button').onclick = () => el.remove();
  document.body.appendChild(el); setTimeout(() => el.remove(), 9000);
  track('klink_guest_note', {});
}
document.addEventListener('click', e => { const a = e.target.closest && e.target.closest('[data-guest-login]'); if (!a) return;
  LEAVING_OK = true; try { sessionStorage.setItem('story_next', '/klink/'); } catch (x) {} track('klink_guest_login', {}); }, true);
window.addEventListener('beforeunload', e => {
  if (MEMBER || LEAVING_OK || !(S.saved.length || S.plan) || (S.co && S.co.u && !CO.off && !tripList().length)) return;
  e.preventDefault(); e.returnValue = '';   // 브라우저 기본 '페이지를 나가시겠어요?' 창 (문구는 브라우저가 정한다)
});

function savedRegions() {
  const rs = [...new Set(S.saved.map(id => PBY[id].r))];
  S.order = S.order.filter(r => rs.includes(r));
  for (const r of rs) if (!S.order.includes(r)) S.order.push(r);
  return S.order.slice();
}
function track(name, p) { try { if (typeof gtag === 'function') gtag('event', name, p || {}); } catch (e) {} try { if (typeof clarity === 'function') { clarity('event', name); clarity('set', 'klink_' + name.replace(/^klink_/, ''), 'yes'); } } catch (e) {} }   // 2026-11-25 클래리티: 행동별 녹화 필터
function toggleSave(id) {
  const i = S.saved.indexOf(id);
  if (i >= 0) S.saved.splice(i, 1); else S.saved.push(id);
  savedRegions(); persist();
  if (i < 0 && PBY[id]) track('klink_save', { region: PBY[id].r });
  return i < 0;
}
const isSaved = id => S.saved.includes(id);
/* 12-24 K18: 고르지 않은 날짜를 정한 것처럼 보이지 않게. 자동으로 채운 날짜(12-05 결정)는 계산에만 쓰고 화면에는 '날짜 정하기' */
const noDate = t => !!(t && t.nd && !t.pick);
const ND_T = () => ({ ko: ['날짜 정하기', '날짜 안 정함'], en: ['Set dates', 'No dates yet'], zh: ['选择日期', '未定日期'], ja: ['日付を決める', '日付未定'] }[S.lang] || ['Set dates', 'No dates yet']);
function planSig() { const a = tripAir(); return JSON.stringify([S.saved.slice().sort(), S.order, S.trip.start, S.trip.end, S.trip.pace, a.arr + (S.trip.car && a.home ? '~car' : ''), S.trip.arrT, a.dep, S.trip.depT, S.stayOv]); }
