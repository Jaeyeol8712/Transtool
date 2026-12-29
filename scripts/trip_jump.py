# -*- coding: utf-8 -*-
"""2026-12-29 대표 컨펌 R32: 여행과 맞닿은 계산기·가이드에서 그 나라(지역) 일정으로 바로 넘어가는 칸.
글에서 본 나라의 추천 코스가 담긴 채로 K링크가 열린다. 세금·생활 글에는 넣지 않는다. 제목·주소·h1·소제목은 건드리지 않는다.
지역을 더하거나 빼려면 PAGES 만 고친다. 코스가 없는 지역은 저절로 빠진다."""
import html as H, json, os, re

JP = ['osaka', 'tokyo', 'fukuoka', 'sapporo']; POP = ['osaka', 'danang', 'taipei', 'bangkok']; KR = ['gyeongju', 'gangneung', 'busan', 'jeonju']
PAGES = {
    'guide-visit-japan-web': JP, 'guide-japan-tax-free-refund-2026': JP, 'guide-japan-travel-budget': JP, 'guide-tokyo-skyliner': ['tokyo', 'yokohama', 'hakone'],
    'guide-hakone-freepass': ['hakone', 'tokyo'], 'guide-hiroshima-transport': ['hiroshima', 'fukuoka'], 'guide-kanazawa-from-tokyo': ['kanazawa', 'tokyo'], 'guide-nagoya-airport-to-city': ['nagoya', 'osaka'],
    'guide-nara-from-osaka': ['osaka', 'nara'], 'guide-yokohama-from-tokyo': ['yokohama', 'tokyo'], 'guide-yufuin-from-fukuoka': ['yufuin', 'fukuoka'], 'guide-sapporo-winter-weather': ['sapporo'], 'guide-miyakojima-rental-car': ['miyakojima', 'okinawa'],
    'guide-busan-shimonoseki-ferry': ['shimonoseki', 'fukuoka'], 'guide-taiwan-online-arrival-card': ['taipei', 'kaohsiung', 'taichung'], 'guide-thailand-digital-arrival-card': ['bangkok', 'chiangmai', 'phuket', 'pattaya'], 'guide-vietnam-evisa': ['danang', 'nhatrang', 'phuquoc', 'hanoi'],
    'guide-hanoi-airport-to-city': ['hanoi', 'sapa', 'halong'], 'guide-sapa-from-hanoi': ['sapa', 'hanoi'], 'guide-china-arrival-card': ['shanghai', 'beijing', 'qingdao', 'zhangjiajie'], 'guide-china-visa-free-30-days': ['shanghai', 'beijing', 'qingdao', 'zhangjiajie'], 'guide-zhangjiajie-weather-prep': ['zhangjiajie'],
    'guide-malaysia-mdac': ['kotakinabalu', 'kualalumpur', 'penang'], 'guide-kota-kinabalu-airport-to-city': ['kotakinabalu'], 'guide-kuala-lumpur-airport-to-city': ['kualalumpur'], 'guide-philippines-etravel': ['boracay', 'cebu', 'bohol', 'manila'], 'guide-manila-airport-to-city': ['manila', 'boracay'], 'guide-boracay-how-to-get-there': ['boracay'],
    'guide-singapore-sg-arrival-card': ['singapore'], 'guide-guam-rental-car': ['guam'], 'guide-saipan-entry': ['saipan'], 'guide-us-esta-application': ['guam', 'saipan'],
    'guide-passport-reissue': POP, 'guide-overseas-trip-departure-checklist': POP, 'guide-travel-duty-free-allowance': POP, 'guide-carry-on-liquids-rules': POP, 'guide-power-bank-airplane-rules': POP, 'guide-travel-insurance-coverage': POP, 'guide-international-driving-permit': ['okinawa', 'guam', 'sapporo'], 'guide-smart-entry-service': POP,
    'guide-incheon-airport-arrival-time': POP, 'guide-incheon-airport-arex-limousine': POP, 'guide-travel-advisory-levels': POP, 'guide-holidays-2027': ['gyeongju', 'busan', 'osaka', 'danang'], 'guide-winter-camping-checklist': ['gapyeong', 'pyeongchang', 'inje'], 'guide-winter-hiking-safety': ['muju', 'pyeongchang', 'taebaek'], 'guide-korail-ticket-refund-fee': KR,
    'exchange_rate_calculator': POP, 'currency_exchange_fee_calculator': POP, 'overseas_travel_budget_calculator': POP, 'overseas_card_fee_calculator': POP, 'overseas_atm_fee_calculator': POP, 'travel_cash_amount_calculator': POP, 'roaming_esim_compare_calculator': POP, 'passport_validity_calculator': POP, 'visa_free_last_day_calculator': POP,
    'duty_free_limit_calculator': POP, 'duty_free_shop_price_compare_calculator': POP, 'time_difference_calculator': POP, 'flight_arrival_time_calculator': POP, 'airport_departure_time_calculator': POP, 'incheon_airport_parking_calculator': POP, 'excess_baggage_fee_calculator': POP, 'mileage_value_calculator': POP,
    'japan_tax_refund_calculator': JP, 'japan_accommodation_tax_calculator': JP, 'jr_pass_value_calculator': JP, 'tokyo_subway_ticket_calculator': ['tokyo', 'yokohama', 'hakone'],
    'ktx_refund_fee_calculator': KR, 'highway_toll_calculator': KR, 'driving_break_plan_calculator': KR, 'fuel_economy_calculator': KR, 'rental_car_total_cost_calculator': ['jeju', 'okinawa', 'guam'], 'accommodation_cost_compare_calculator': ['gyeongju', 'busan', 'osaka', 'danang'], 'hotel_total_price_calculator': POP, 'room_split_calculator': ['gyeongju', 'busan', 'osaka', 'danang'], 'camping_gear_calculator': ['gapyeong', 'pyeongchang', 'inje'],
}
BLK = re.compile(r'<!-- at:trip -->.*?<!-- /at:trip -->\n?', re.S)


def run(root, write):
    rd = lambda p: open(os.path.join(root, p), encoding='utf-8').read()
    A = json.loads(rd('klink/around.json')); R = A['regions']; SP = A.get('spots', {}); names = {r['id']: r['name'] for r in json.loads(rd('scripts/klink/build/regions.json'))}
    P = {p['id']: p for f in ('places.json', 'shops.json') for p in json.loads(rd('scripts/klink/build/' + f))}
    def card(r, slug):
        cs = list(enumerate(c for c in (R.get(r) or {}).get('courses') or [] if any(x in P for d in c['days'] for x in d['ids'])))   # K링크 loadCourse 와 같은 차례(장소가 없는 코스는 빼고 센다)
        if not cs or r not in names: return ''
        want = 2 if any(len(c['days']) == 2 for _, c in cs) and P[next(x for d in cs[0][1]['days'] for x in d['ids'] if x in P)].get('r') in KRSET else 0
        i, c = next(((i, c) for i, c in cs if len(c['days']) == want), cs[0]) if want else cs[0]
        ids = [x for d in c['days'] for x in d['ids'] if x in P and P[x].get('c') not in ('food', 'cafe', 'shop')]
        q = next((((SP[x].get('s') or {})['photo'], P[x]['n']['ko']) for x in ids if ((SP.get(x) or {}).get('s') or {}).get('photo')), None)
        if not q: return ''
        ph, pn = q[0]['src'], q[1]
        sm = '/assets/photos/s/' + ph.rsplit('/', 1)[-1]
        if not ph or not os.path.exists(os.path.join(root, sm[1:])): return ''
        t = re.sub(r'\s*—.*$', '', c['t']); t = t if re.match(r'^(\d+박 \d+일|당일|반나절|하루)$', t) else {1: '당일'}.get(len(c['days']), f'{len(c["days"]) - 1}박 {len(c["days"])}일')
        two = ' · '.join(P[x]['n']['ko'] for x in ids[:2])
        z = q[0]; cr = f'<a href="{H.escape(z.get("link") or "/editorial.html", True)}" rel="nofollow noopener" target="_blank">{H.escape(pn)}</a> {H.escape(z.get("by") or "")} · {H.escape(z.get("lic") or "")}'
        return cr, (f'<a href="/klink/#course-{r}-{i}" data-klink-from="{slug}" data-klink-kind="trip"><img src="{sm}" alt="{H.escape(pn, True)}" width="72" height="72" loading="lazy" decoding="async">'
                f'<span><b>{H.escape(names[r])} {t}</b><small>{H.escape(two)}</small></span></a>')
    KRSET = {r['id'] for r in json.loads(rd('scripts/klink/build/regions.json')) if not r['ov']}
    n = m = 0
    for slug, L in PAGES.items():
        f = slug + '.html'
        if not os.path.exists(os.path.join(root, f)): continue
        s = rd(f); t = BLK.sub('', s); C = [x for x in (card(r, slug) for r in L[:4]) if x]
        if C:
            b = f'<!-- at:trip --><section class="tj" aria-label="바로 여는 여행 일정"><p class="tj-h">누르면 일정이 바로 열려요</p><div class="tj-g">{"".join(x[1] for x in C)}</div><details class="tj-c"><summary>사진 출처</summary><p>{"<br>".join(x[0] for x in C)}</p></details></section><!-- /at:trip -->\n'
            if slug.startswith('guide-'):
                k = [x.start() for x in re.finditer(r'<section class="b-card[^"]*"[^>]*>', t)]; hs = [x for x in k if '<h2' in t[x:x + 400]]
                at = hs[1] if len(hs) > 1 else -1
            else:
                q = t.find('class="at-calc-next"'); e = t.find('<!-- /at:auto -->', q); at = e + len('<!-- /at:auto -->') if q > 0 and e > 0 else t.find('<div class="at-prose"')
            if at > 0: t = t[:at] + b + t[at:]; n += 1; m += len(C)
            else: print('  자리 없음', f)
        if t != s: write(f, t)
    return n, m
