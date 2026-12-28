# -*- coding: utf-8 -*-
"""2026-12-29 E28: 넣은 값을 다음 계산기로 가져가기. 계산기 칸의 이름을 읽어 '같은 뜻'인 칸끼리 잇는 표(assets/calc-fields.json)를 만든다.
뜻이 같은 것이 분명한 칸만 넣는다(건강·생년월일 칸은 넣지 않는다). 값은 주소의 # 뒤에만 실린다."""
import re, os, glob, json, html as H

# (뜻, 이름 규칙, 빼는 말, 화면에 보일 이름)
KIND = [
    ('loan', r'^(대출 ?(원금|금액|금)|빌리는 돈|전세 ?대출(금| 금액)?|주택담보대출 금액)', r'다른|기존|연간|남은', '대출금'),
    ('rate', r'^((대출 )?금리|연 ?이자율|대출 이자율|대출 연 ?이자율|연 금리)', r'새|낮춘|우대|바꿀', '금리'),
    ('years', r'^대출 기간', r'남은|지난', '기간'),
    ('pay', r'^(총급여|연봉|세전 연봉)', r'배우자|상대|이전|새', '연봉'),
    ('house', r'^(주택 가격|집값|매매가|주택 매매가|거래 금액|취득가액|아파트 가격)', r'양도|월세', '집값'),
    ('gongsi', r'공시가격', r'합계', '공시가격'),
    ('deposit', r'^(전세 ?보증금|보증금)', r'월세 ?보증금 ?인상', '보증금'),
    ('rent', r'^(월세|월 임대료)(?!.*공제)', r'보증금|세액', '월세'),
    ('area', r'^(전용면적|면적)', r'', '면적'),
    ('ppl', r'^(여행 )?인원 ?\(명|^여행 인원', r'', '인원'),
    ('nights', r'^(숙박 수|숙박|여행 박수) ?\((박|박 수)', r'', '숙박 수'),
    ('km', r'^(예상 주행거리|주행 ?거리|왕복 거리|자가용 왕복 거리|총 주행거리) ?\(km', r'', '거리'),
    ('kml', r'^연비', r'새|바꿀', '연비'),
    ('oil', r'^(휘발유 가격|기름값|유가|리터당 가격) ?\(원/L', r'', '기름값'),
    ('hotel', r'^숙박 1박 요금', r'', '1박 요금'),
    ('meal', r'^(1인 하루 식비|하루 식비 \(1인)', r'', '하루 식비'),
    ('wage', r'^(시급|시간당 임금)', r'', '시급'),
    ('mpay', r'^(월급|세전 월급|월 급여|월 보수|보수월액)', r'', '월급'),
    ('kwh', r'^(한 달 사용량|월 사용량|전기 사용량) ?\(kWh', r'', '사용량'),
    ('months', r'^(적립 기간|예치 기간|기간) ?\(개월', r'', '기간'),
    ('srate', r'^$', r'', '이자율'),
    ('ann', r'^신규 대출 연간 원리금', r'', '1년에 갚는 돈'),
]
# 이름만으로 알 수 없는 칸은 직접 적는다: 쪽 → {뜻: [칸, 만 원이면 10000]}
HAND = {
    'dsr_calculator': {'pay': ['income', 1], 'ann': ['newLoan', 1]},
    'ltv_calculator': {'house': ['housePrice', 1], 'loan': ['newLoanAmt', 1]},
    'loan_refinance_calculator': {'loan': ['lrB', 1], 'rate': ['lrR2', 1]},
    'jeonwolse_conversion_calculator': {'deposit': ['jwAmt', 1]},
    'brokerage_fee_calculator': {'house': ['tradePrice', 1]},
    'property_tax_calculator': {'gongsi': ['ptPrice', 10000]},
    'comprehensive_property_tax_calculator': {'gongsi': ['cpPrice', 10000]},
    'salary_calculator': {'pay': ['amt', 10000]},
    'savings_goal_monthly_calculator': {'srate': ['sg3', 1], 'months': ['sg2', 1]},
    'compound_calculator': {'srate': ['compRate', 1]},
    'savings_calculator': {'srate': ['rate', 1]},
    'deposit_interest_calculator': {'srate': ['diR', 1]},
    'fuel_economy_calculator': {'km': ['fuelDist', 1], 'kml': ['fuelEff', 1], 'oil': ['fuelPrice', 1]},
    'heater_electricity_cost_calculator': {'kwh': ['heBase', 1]},
    'electricity_bill_calculator': {'kwh': ['kwh', 1]},
    'car_installment_calculator': {'rate': ['ciR', 1]},
    'four_insurance_calculator': {'mpay': ['fiPay', 1]},
}
# 결과에서 나오는 값: 쪽 → {뜻: [결과 칸, 곱할 수, 이때만(칸, 값)]}
OUT = {'loan_calculator': {'ann': ['monthlyPayment', 12, 'method', 'equal_payment']}}


def fields(s):
    m = re.search(r'<main[\s\S]*?</main>', s)
    if not m: return {}
    m = m.group(0); out = {}; used = set()
    if re.search(r'생년|생일|몸무게|혈압|임신', ' '.join(re.findall(r'<label[^>]*>(.*?)</label>', m, re.S))): return {}
    for i, l in re.findall(r'<label[^>]*for="([^"]+)"[^>]*>(.*?)</label>', m, re.S):
        t = H.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', l))).strip()
        x = re.search(r'<input[^>]*id="' + re.escape(i) + r'"[^>]*>', m)
        if not x or re.search(r'type="?(checkbox|radio|date|range|file)', x.group(0)): continue
        for k, a, b, _ in KIND:
            if k in used or not re.search(a, t) or (b and re.search(b, t)): continue
            mul = 10000 if re.search(r'만 ?원', t) else 1
            if k in ('loan', 'pay', 'house', 'gongsi', 'deposit', 'rent', 'hotel', 'meal', 'mpay') and not re.search(r'원', t): continue
            out[k] = [i, mul]; used.add(k); break
    return out


def run(root, write):
    F = {}; L = {}
    for f in sorted(glob.glob(os.path.join(root, '*.html'))):
        s = open(f, encoding='utf-8').read()
        if 'class="at-tool' not in s and 'class="app' not in s: continue
        x = fields(s); nm = os.path.basename(f)[:-5]
        if 'srate' in HAND.get(nm, {}) or nm == 'highway_toll_calculator': x.pop('rate', None); x.pop('km', None)   # 예금 이자율은 대출 금리와 뜻이 다르다
        x.update({k: v for k, v in HAND.get(os.path.basename(f)[:-5], {}).items() if f'id="{v[0]}"' in s})
        if x: F[os.path.basename(f)[:-5]] = x
        L[os.path.basename(f)[:-5]] = [u for nav in re.findall(r'<nav class="at-calc-next"[\s\S]*?</nav>', s) for u in re.findall(r'href="/([\w-]+)\.html"', nav)]
    # 이어지는 계산기끼리 같은 뜻의 칸이 있는 것만 남긴다
    keep = set(); n = 0
    for a, to in L.items():
        for b in to:
            if a in F and b in F and (set(F[a]) | set(OUT.get(a, {}))) & set(F[b]): keep |= {a, b}; n += 1
    write('assets/calc-fields.json', json.dumps({'n': {k: d for k, _, _, d in KIND}, 'f': {k: v for k, v in F.items() if k in keep}, 'o': OUT}, ensure_ascii=False, separators=(',', ':')))
    return len(keep), n


if __name__ == '__main__':
    R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); G = {}
    print(run(R, lambda p, t: G.update({p: t})))
    j = json.loads(G['assets/calc-fields.json']); print(len(G['assets/calc-fields.json'])); [print(k, v) for k, v in j['f'].items()]
