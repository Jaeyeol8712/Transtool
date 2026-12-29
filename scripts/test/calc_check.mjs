// 2026-12-28 C10 계산기 맞춰 보기. ① 답을 따로 셈한 문제(CASES)와 견준다 ② 모든 계산기에 보통 값·0·빈칸·아주 큰 수를 넣어 이상한 글자나 멈춤이 없는지 본다
// 쓰는 법: python3 -m http.server 8765 를 켠 뒤 NODE_PATH=$(npm root -g) node scripts/test/calc_check.mjs
import { createRequire } from 'module'; import fs from 'fs'; const { chromium } = createRequire(import.meta.url)('playwright');
const f = Math.floor, r = Math.round, pmt = (P, i, n) => i ? P * i * (1 + i) ** n / ((1 + i) ** n - 1) : P / n;
// [계산기, {칸: 값}, {나올 칸 id 또는 글자: 답}] 답은 여기서 공식으로 따로 구한다(그 쪽 코드를 쓰지 않는다)
const CASES = [
  ['loan', { principal: 1e8, rate: 4.5, years: 30, method: 'equal_payment' }, { monthlyPayment: r(pmt(1e8, .045 / 12, 360)), totalInterest: r(pmt(1e8, .045 / 12, 360) * 360 - 1e8) }],
  ['loan', { principal: 1.2e8, rate: 6, years: 10, method: 'equal_principal' }, { monthlyPayment: 1e6 + 6e5, totalInterest: r(1.2e8 * .005 * 121 / 2) }],
  ['loan', { principal: 5e7, rate: 4.8, years: 2, method: 'lump_sum' }, { monthlyPayment: 2e5, totalInterest: 4.8e6 }],
  ['compound', { compPrincipal: 1e7, compRate: 5, compYears: 10 }, { compTotal: r(1e7 * 1.05 ** 10) }],
  ['savings', { monthly: 5e5, months: 12, rate: 4, type: 'simple' }, { interest: r(5e5 * 78 * .04 / 12), total: r(6e6 + 5e5 * 78 * .04 / 12 * .846) }],
  ['deposit_interest', { diP: 1e7, diR: 3, diN: 12, diT: 'simple', diX: '0.154' }, { diG: 3e5, diTax: 46200, diNet: 253800, diSum: 10253800 }],
  ['jeonse_loan_interest', { jlA: 2e8, jlR: 3.6, jlY: 2 }, { jlOut: 6e5, jlYr: 7.2e6, jlT: 1.44e7 }],
  ['car_installment', { ciP: 3e7, ciD: 6e6, ciR: 6, ciN: '36' }, { ciPr: 2.4e7, ciOut: r(pmt(2.4e7, .005, 36)) }],
  ['percent', { p1_total: 48000, p1_pct: 15 }, { res1: 7200 }], ['percent', { p2_total: 80, p2_part: 20 }, { res2: 25 }, 1],
  ['vat', { vtMode: 'supply', vtAmt: 1e6 }, { vtV: 1e5, vtT: 1.1e6 }], ['vat', { vtMode: '#1', vtAmt: 1.1e6 }, { vtS: 1e6, vtV: 1e5 }],
  ['discount', { orgPrice: 89000, discPercent: 30 }, { discAmount: 26700, finalPrice: 62300 }], ['discount_rate', { orgPrice: 50000, discPrice: 37500 }, { finalRate: 25, saveAmount: 12500 }],
  ['increase_decrease', { oldVal: 200, newVal: 250 }, { changeRate: 25 }], ['fuel_economy', { fuelDist: 400, fuelEff: 12.5, fuelPrice: 1700 }, { fuelLiter: 32, fuelCost: 54400 }],
  ['ltv', { housePrice: 5e8, priorDebt: 5e7, newLoanAmt: 2.5e8 }, { ltvValue: 60 }], ['dsr', { income: 6e7, oldLoan: 6e6, newLoan: 1.5e7 }, { dsrValue: 35 }], ['bmi', { bmiH: 170, bmiW: 65 }, { bmiRes: r(65 / 1.7 ** 2 * 10) / 10 }],
  ['dutch_pay', { dutchTotal: 100000, dutchPeople: 3 }, { dutchPer: 33400 }], ['hourly_monthly_wage', { hwW: 10700, hwH: 40 }, { hwM: 10700 * 209 }], ['brokerage_fee', { tradeType: 'sell', tradePrice: 5e8 }, { brokerFee: 2e6 }],
  ['inflation', { ifA: 1e6, ifR: 3, ifN: 10 }, { ifReal: r(1e6 / 1.03 ** 10), ifFut: r(1e6 * 1.03 ** 10) }], ['stock_average_price', { saP1: 50000, saQ1: 10, saP2: 40000, saQ2: 30 }, { saOut: 42500 }],
  ['coffee_spending', { cfP: 4500, cfC: 1, cfD: '5' }, { cfY: 4500 * 5 * 52, cfM: r(4500 * 5 * 52 / 12) }], 
  ['savings_goal_monthly', { sg1: 1.2e7, sg2: 12, sg3: 0 }, { sgM: 1e6 }],
];
const b = await chromium.launch(); let p; const er = [], mk = async () => { p = await b.newPage({ viewport: { width: 390, height: 844 }, locale: 'ko-KR' }); p.on('pageerror', e => er.push(e.message)); p.on('dialog', d => d.dismiss()); await p.route(u => !/localhost/.test(u.host), x => x.abort()); }; await mk(); const lim = f => Promise.race([f, new Promise((_, j) => setTimeout(() => j(new Error('화면이 멈춤')), 5000))]);
const run = (at = 0) => p.evaluate(at => { const box = document.querySelector('.at-tool, main .app'), B = [...box.querySelectorAll('button')].filter(x => x.getClientRects().length && /계산|확인|변환|보기|비교|구하기|더하기|뽑기|만들기|검사/.test(x.textContent) && !x.closest('.at-ask,.cp,.at-cbar,.at-prev')); if (B[at]) B[at].click(); return !!B[at]; }, at);
const read = () => p.evaluate(() => { const box = document.querySelector('.at-tool, main .app'), R = box.querySelector('.result') || box.querySelector('.col-r') || box; return R.getClientRects().length ? R.innerText : ''; });
let ok = 0, no = [];
for (const [c, V, A, at = 0] of CASES) { await p.goto(`http://localhost:8765/${c}_calculator.html`); for (const k in V) { const t = await p.$eval('#' + k, e => e.tagName); t === 'SELECT' ? await p.selectOption('#' + k, String(V[k])[0] === '#' ? { index: +V[k].slice(1) } : String(V[k])) : await p.fill('#' + k, String(V[k])); } await run(at); await p.waitForTimeout(80);
  for (const k in A) { if (A[k] == null) continue; const g = await p.$eval(k[0] === '.' ? k : '#' + k, e => e.textContent); const n = +((/[은는] (-?[\d,]+(?:\.\d+)?)%?입니다/.exec(g) || /(-?[\d,]+(?:\.\d+)?)/.exec(g) || [0, 'NaN'])[1].replace(/,/g, '')); if (Math.abs(n - A[k]) <= 1) ok++; else no.push(`${c} ${k}: ${g} ≠ ${A[k]}`); } }
console.log(`정답 맞춰 보기: 맞음 ${ok}, 틀림 ${no.length}`, no);
if (process.argv[2] === 'fast') { await b.close(); process.exit(no.length ? 1 : 0); }
const L = fs.readdirSync('.').filter(x => /_(calculator|converter)\.html$/.test(x) && !/http-equiv="refresh"/.test(fs.readFileSync(x, 'utf8')) && (!process.argv[2] || x >= process.argv[2])), W = []; let n = 0; const odd = t => /NaN|undefined|Infinity|∞|\[object|null/.exec(t);
for (const x of L) { for (const mode of ['보통', '0', '빈칸', '큰 수', '음수']) { er.length = 0; try { await p.goto('http://localhost:8765/' + x, { waitUntil: 'domcontentloaded' }); await p.waitForTimeout(60);
  await lim(p.evaluate(mode => { const box = document.querySelector('.at-tool, main .app'); box && box.querySelectorAll('input').forEach(i => { if (/^(date|time|month)$/.test(i.type) && mode !== '빈칸' && !i.value) { i.value = i.type === 'time' ? '09:00' : i.type === 'month' ? '2027-02' : '2027-02-10'; i.dispatchEvent(new Event('change', { bubbles: true })); return; } if (!i.getClientRects().length || !/^(number|text|tel)$/.test(i.type) || i.closest('.cp')) return; const ex = parseFloat(((i.placeholder || '').match(/[\d,.]+/) || [''])[0].replace(/,/g, '')); const v = mode === '0' ? '0' : mode === '빈칸' ? '' : mode === '큰 수' ? '999999999999' : mode === '음수' ? '-5' : i.value || (isFinite(ex) ? String(ex) : i.type === 'number' ? '10' : ''); i.value = v; i.dispatchEvent(new Event('input', { bubbles: true })); i.dispatchEvent(new Event('change', { bubbles: true })); }); }, mode)); await lim(run()); await p.waitForTimeout(140); const t = await lim(read()), m = odd(t); n++; if (m) W.push(`${x} [${mode}] ${m[0]}: ${t.slice(Math.max(0, m.index - 40), m.index + 20).replace(/\s+/g, ' ')}`); if (er.length) W.push(`${x} [${mode}] 멈춤 ${er[0].slice(0, 90)}`); if (mode === '보통' && !/\d/.test(t)) W.push(`${x} [보통] 결과 없음`); } catch (e) { W.push(`${x} [${mode}] ${e.message.slice(0, 80)}`); if (/멈춤/.test(e.message)) await mk(); } } }
console.log(`모든 계산기 ${L.length}개 × 5가지 = ${n}번, 이상 ${W.length}`); W.forEach(x => console.log('  ' + x)); await b.close(); process.exit(no.length ? 1 : 0);
