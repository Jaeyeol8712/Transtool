#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
어라운드툴 사이트 빌드 스크립트
=================================

    python3 scripts/build.py

하는 일
  1. 모든 페이지에 공통 헤더·GNB·브레드크럼·게시판 탭·사이드바·푸터를 넣습니다.
  2. <head> 를 정리합니다: title / description / canonical / robots / OG / Twitter /
     검증 메타 / 아이콘 / 구조화 데이터(BreadcrumbList, WebPage, FAQPage …)
  3. 계산기(scripts/calc_content.py + src/tools/*.html)와 허브·홈·검색·404·사이트맵을 새로 만듭니다.
  4. sitemap.xml, feed.xml, llms.txt, assets/search-index.json 을 다시 씁니다.

여러 번 실행해도 결과가 같습니다(멱등). 기존 페이지 본문은 건드리지 않고
<!-- at:... --> 주석으로 표시된 공통 영역만 교체합니다.
"""
import html
import json
import math
import os
import re
import sys
from datetime import datetime, timezone, timedelta
from email.utils import format_datetime

from bs4 import BeautifulSoup, Comment

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from calc_content import CALCS  # noqa: E402
import calc_ui
from gu_extra import GU_EXTRA  # noqa: E402
from calc_extra import LEGACY_STEPS, LEGACY_NOTE  # noqa: E402
import b_layout  # noqa: E402
from shop_extra import SHOP_EXTRA, TRUST_NOTE, TRUST_NOTE_TRAVEL, SHOP_UPDATED  # noqa: E402
from connect_posts import POSTS, DISCLOSURE  # noqa: E402
from shop_sources import SHOP_SOURCES  # noqa: E402  (컨펌 i08)
from guides import GUIDES  # noqa: E402
from spots_data import SPOTS, ALIASES as SPOT_ALIASES, GENERIC as SPOT_GENERIC  # noqa: E402  (2026-11-12 명소 안내)

SITE = "https://www.aroundtool.com"
NAME = "어라운드툴"
import hashlib as _hl
CSS_V = _hl.md5(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "site.css"), "rb").read()).hexdigest()[:8]

# ---------- 이미지 (크기·캡션·저작자 표기·구조화 데이터) ----------
_ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
try:
    PHOTOS = json.load(open(os.path.join(_ROOT, "scripts", "photos.json"), encoding="utf-8"))
except FileNotFoundError:
    PHOTOS = {}
LIC_NAME = {"cc0": "CC0", "pdm": "퍼블릭 도메인", "by": "CC BY", "by-sa": "CC BY-SA", "kogl1": "공공누리 제1유형"}
_SIZE = {}


def img_size(src):
    """로컬 이미지의 (가로, 세로). width/height 를 넣어 화면 밀림(CLS)을 막습니다."""
    if src in _SIZE:
        return _SIZE[src]
    wh = None
    path = os.path.join(_ROOT, src.lstrip("/"))
    if src.startswith("/") and os.path.exists(path):
        try:
            from PIL import Image as _Im
            with _Im.open(path) as im:
                wh = im.size
        except Exception:
            wh = None
    _SIZE[src] = wh
    return wh


def photo_ok(name):
    return name in PHOTOS and os.path.exists(os.path.join(_ROOT, "assets", "photos", f"{name}.jpg"))


def photo_credit(m):
    lic = LIC_NAME.get(m.get("license"), (m.get("license") or "").upper())
    ver = f" {m['license_version']}" if m.get("license_version") and m.get("license") not in ("pdm",) else ""
    who = esc(m.get("creator") or "작가 미상")
    if m.get("creator_url"):
        who = f'<a href="{esc(m["creator_url"])}" rel="nofollow noopener" target="_blank">{who}</a>'
    lic_html = esc(lic + ver)
    if m.get("license_url"):
        lic_html = f'<a href="{esc(m["license_url"])}" rel="license nofollow noopener" target="_blank">{lic_html}</a>'
    src = f' · <a href="{esc(m["foreign_landing_url"])}" rel="nofollow noopener" target="_blank">원본</a>' if m.get("foreign_landing_url") else ""
    title = f"“{esc(m['title'])}” · " if m.get("title") else ""
    ver_num = m.get("license_version") or ""
    resized = " · 크기 조정" if ver_num.startswith("4") and m.get("license") not in ("pdm", "cc0") else ""
    return f"사진 {who} · {lic_html}{' · ' + title[:-3] if title else ''}{src}{resized}"   # 2026-12-23 T2: 찍은 사람이 먼저(한 줄로 보이고, 누르면 나머지가 나온다)


def figure_html(src, alt, caption=None, credit=None, eager=False):
    wh = img_size(src)
    size = f' width="{wh[0]}" height="{wh[1]}"' if wh else ""
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    cap = ""
    if caption or credit:
        cap = "<figcaption>" + (f"<span>{esc(caption)}</span>" if caption else "") + \
              (f'<small class="at-credit" tabindex="0">{credit}</small>' if credit else "") + "</figcaption>"
    return f'<figure class="at-fig"><img src="{esc(src)}" alt="{esc(alt)}"{size} {load} decoding="async">{cap}</figure>'


def photo_html(name, eager=False):
    if not photo_ok(name):
        return ""
    m = PHOTOS[name]
    return figure_html(f"/assets/photos/{name}.jpg", m["alt"], m.get("caption"), photo_credit(m), eager)


def image_ld(src, alt, photo=None, seller=None):
    """ImageObject — 구글 이미지 검색의 캡션·라이선스(이미지 메타데이터) 정보.
    photo: 무료 사진 메타(위키미디어·플리커), seller: 판매 페이지 이미지의 권리자 이름(브랜드)."""
    url = SITE + src if src.startswith("/") else src
    o = {"@type": "ImageObject", "contentUrl": url, "url": url, "caption": alt, "name": alt}
    wh = img_size(src) if src.startswith("/") else None
    if wh:
        o["width"], o["height"] = wh
    if photo:
        who = photo.get("creator") or "작가 미상"
        o["creditText"] = who
        o["creator"] = {"@type": "Person", "name": who}
        o["copyrightNotice"] = f"© {who} ({LIC_NAME.get(photo.get('license'), photo.get('license', ''))})"
        if photo.get("license_url"):
            o["license"] = photo["license_url"]
        o["acquireLicensePage"] = photo.get("foreign_landing_url") or photo.get("license_url") or SITE + "/terms.html#copyright"
    elif seller:
        o["creditText"] = f"{seller} 판매 페이지 이미지"
        o["creator"] = {"@type": "Organization", "name": seller}
        o["copyrightNotice"] = f"© {seller}"
        o["acquireLicensePage"] = SITE + "/contact.html"
    else:
        o["creditText"] = "어라운드툴"
        o["creator"] = {"@type": "Organization", "name": "어라운드툴", "url": SITE + "/"}
        o["copyrightNotice"] = "© 어라운드툴 (aroundtool.com)"
        o["license"] = SITE + "/terms.html#copyright"
        o["acquireLicensePage"] = SITE + "/contact.html"
    return o

JS_V = _hl.md5(open(__import__("os").path.join(__import__("os").path.dirname(__file__), "..", "assets", "site.js"), "rb").read()).hexdigest()[:8]
TODAY = "2026-10-24"
CALC_DATE = "2026-10-23"
BASE_DATE = "2026-08-29"
KST = timezone(timedelta(hours=9))
GA_ID = "G-2LK65NYW74"
ADSENSE = "ca-pub-7089972708901760"
NAVER_VERIFY = "819ae10e3fae28782afbbbbc248f8423b816872b"

# ════════════════════════════════════════════════════════════════
# 1. 사이트 구조 데이터
# ════════════════════════════════════════════════════════════════

CAT = {
    "bapjip": "밥집", "gogi": "고기", "gukmul-myeon": "국물과 면", "iguk": "이국",
    "sul-anju": "술과 안주", "cafe": "카페·디저트",
}
CAT_ORDER = list(CAT)

# (지역 id, 지역명, 짧은 이름, [(파일 접두사, 구 이름)])
FOOD_AREAS = [
    ("incheon", "인천광역시", "인천", [("yeonsu", "연수구")]),
    ("seoul", "서울특별시", "서울", [("gangnam", "강남구"), ("yongsan", "용산구"), ("jongno", "종로구"), ("seoul-junggu", "중구"),
                                    ("mapo", "마포구"), ("seocho", "서초구"), ("seongdong", "성동구"), ("yeongdeungpo", "영등포구"), ("seoul-winter", "겨울 메뉴")]),
    ("busan", "부산광역시", "부산", [("haeundae", "해운대구")]),
    ("gangwon", "강원특별자치도", "강원", [("sokcho", "속초시")]),
    ("daejeon", "대전광역시", "대전", [("daejeon-donggu", "동구"), ("daejeon-junggu", "중구"),
                                      ("daejeon-seogu", "서구"), ("daejeon-yuseong", "유성구"),
                                      ("daejeon-daedeok", "대덕구")]),
    ("gwangju", "광주광역시", "광주", [("gwangju-donggu", "동구"), ("gwangju-seogu", "서구"),
                                      ("gwangju-namgu", "남구"), ("gwangju-bukgu", "북구"),
                                      ("gwangju-gwangsan", "광산구")]),
    ("jeju", "제주특별자치도", "제주", [("jeju-jejusi", "제주시"), ("jeju-seogwipo", "서귀포시")]),
    ("jeonnam", "전라남도", "전남", [("jeonnam-dongbu", "동부권"), ("jeonnam-jungbu", "중부권"),
                                    ("jeonnam-seobu", "서부권"), ("jeonnam-nambu", "남부권")]),
    ("season", "전국 제철 음식", "제철", [("season", "제철 음식·시장")]),  # 2026-11-06 i261106-04 제철·시장 안내(가게 이름 없음)
]
REGION_TRAVEL = {"jeju": "travel-jeju.html", "gangwon": "travel-sokcho.html", "busan": "travel-busan.html",
                 "seoul": "travel-seoul.html", "incheon": "travel-incheon.html"}  # 11-17 서울·인천 추가

TOOL_GROUPS = [
    ("money", "재테크·부동산", ["inflation_calculator", "loan_refinance_calculator", "dividend_tax_calculator", "stock_average_price_calculator", "jeonse_loan_interest_calculator", "car_installment_calculator", "gift_tax_calculator", "retirement_income_tax_calculator", "bonus_net_pay_calculator", "donation_tax_credit_calculator", "housing_subscription_score_calculator", "credit_card_deduction_calculator", "pension_savings_tax_credit_calculator", "monthly_rent_tax_credit_calculator", "medical_expense_tax_credit_calculator", "salary_calculator", "loan_calculator", "savings_calculator", "compound_calculator",
                              "freelancer_tax_calculator", "dsr_calculator", "ltv_calculator",
                              "acquisition_tax_calculator", "capital_gains_tax_calculator", "property_tax_calculator",
                              "comprehensive_property_tax_calculator", "brokerage_fee_calculator",
                              "increase_decrease_calculator", "pension_age_calculator",
                              "prepayment_penalty_calculator", "interior_calculator",
                              "vat_calculator", "deposit_interest_calculator", "jeonwolse_conversion_calculator",
                              "card_installment_calculator", "pension_db_dc_compare_calculator", "savings_goal_monthly_calculator", "used_car_value_calculator", "kpass_refund_calculator"]),
    ("labor", "노동·구직", ["holiday_leave_planner", "severance_calculator", "unemployment_benefit_calculator", "pto_calculator",
                           "holiday_pay_calculator", "parental_leave_calculator", "service_years_calculator",
                           "hourly_monthly_wage_calculator", "four_insurance_calculator", "work_time_calculator"]),
    ("life", "생활·건강", ["humidifier_electricity_cost_calculator", "dew_point_calculator", "cat_food_amount_calculator", "window_bubble_wrap_calculator", "ev_vs_gasoline_cost_calculator", "apartment_fee_per_area_calculator", "moving_cost_calculator", "dog_food_amount_calculator", "body_fat_navy_calculator", "unit_price_compare_calculator", "exercise_met_calorie_calculator", "caffeine_intake_calculator", "heating_temp_saving_calculator", "rice_water_calculator", "wallpaper_roll_calculator", "paint_amount_calculator", "kimjang_brine_salt_calculator", "water_bill_calculator", "step_distance_calorie_calculator", "coffee_spending_calculator", "subscription_total_calculator", "taxi_vs_car_cost_calculator", "christmas_gift_budget_calculator", "tojeong_bigyeol_2027", "sinnyeon_unse", "party_drink_calculator", "heart_rate_zone_calculator", "exam_study_time_calculator", "ev_charging_cost_calculator", "pet_age_calculator", "period_ovulation_calculator", "speed_distance_time_calculator", "kerosene_heating_cost_calculator", "heater_electricity_cost_calculator", "kimjang_cost_calculator", "alcohol_calorie_calculator", "wind_chill_calculator", "discount_calculator", "discount_rate_calculator", "percent_calculator",
                          "dutch_pay_calculator", "electricity_bill_calculator", "gas_bill_calculator",
                          "car_tax_calculator", "pyeong_calculator", "age_calculator", "date_calculator", "due_date_calculator",
                          "bmi_calculator", "bmr_calculator", "calorie_calculator", "tire_date_calculator",
                          "grave_weeding_calculator", "qr_generator", "lotto_generator", "job_fortune_teller",
                          "sleep_calculator", "unit_converter", "gpa_calculator", "week_number_calculator"]),
    ("trip", "여행", ["overseas_travel_budget_calculator", "time_difference_calculator", "fuel_economy_calculator", "exchange_rate_calculator", "japan_travel_calculator",
                     "camping_gear_calculator", "tip_calculator", "volumetric_weight_calculator",
                     "excess_baggage_fee_calculator", "duty_free_limit_calculator", "overseas_card_fee_calculator",
                     "incheon_airport_parking_calculator", "roaming_esim_compare_calculator", "rental_car_total_cost_calculator",  # 11-12 i261112-04
                     "airport_departure_time_calculator", "currency_exchange_fee_calculator", "domestic_trip_cost_calculator",
                     "tokyo_subway_ticket_calculator", "japan_tax_refund_calculator",  # 11-17 대표 지시
                     "flight_delay_compensation_calculator", "ktx_refund_fee_calculator", "accommodation_cost_compare_calculator", "travel_cash_amount_calculator",
                     "mileage_value_calculator", "overseas_atm_fee_calculator", "flight_arrival_time_calculator", "airport_transport_compare_calculator",
                     "japan_accommodation_tax_calculator", "driving_break_plan_calculator",  # 11-18 대표 지시
                     "passport_validity_calculator", "schengen_90_180_calculator", "visa_free_last_day_calculator", "highway_toll_calculator",
                     "hotel_total_price_calculator", "layover_connection_time_calculator", "daily_budget_left_calculator", "room_split_calculator",
                     "jr_pass_value_calculator", "duty_free_shop_price_compare_calculator",  # 11-19 대표 지시
                     "jeonju_ktx_vs_car_cost_calculator", "danyang_trip_budget_calculator", "vietnam_dong_phuquoc_budget_calculator",  # 11-21(2차) 매일 콘텐츠
                     "yeosu_trip_budget_calculator", "gunsan_trip_budget_calculator", "guam_price_tip_calculator",  # 11-25 매일 콘텐츠
                     "jeju_rentcar_cost_calculator", "lotteworld_ticket_family_calculator", "taiwan_dollar_taipei_budget_calculator",  # 11-26 매일 콘텐츠
                     "daegu_trip_budget_calculator", "ulsan_trip_budget_calculator", "thai_baht_pattaya_budget_calculator",  # 11-27 매일 콘텐츠
                     "eworld_ticket_family_calculator", "mokpo_trip_budget_calculator", "okinawa_rentcar_cost_calculator",  # 11-28 매일 콘텐츠
                     "nami_island_ticket_family_calculator", "namhae_trip_budget_calculator", "hkd_hongkong_budget_calculator",  # 11-29 매일 콘텐츠
                     "andong_trip_budget_calculator", "sogeumsan_ticket_family_calculator", "myr_kualalumpur_budget_calculator",  # 11-30 매일 콘텐츠
                     "gapyeong_ticket_combo_calculator", "chuncheon_skywalk_cable_ticket_calculator", "sgd_singapore_budget_calculator",  # 12-02 매일 콘텐츠
                     "damyang_ticket_family_calculator", "paju_gondola_ticket_calculator", "php_manila_budget_calculator",  # 12-03 매일 콘텐츠
                     "cny_beijing_budget_calculator",  # 12-04 매일 콘텐츠
                     "macau_pataca_budget_calculator",  # 12-05 매일 콘텐츠
                     "beppu_jigoku_fee_calculator"]),  # 12-07 매일 콘텐츠
    ("text", "텍스트", ["character_counter", "spell_checker", "spacing_checker"]),
]
TOOL_NAMES = {  # 새 템플릿이 아닌 계산기의 짧은 이름
    "salary_calculator": "연봉 실수령액", "acquisition_tax_calculator": "부동산 취득세",
    "interior_calculator": "인테리어 가견적", "severance_calculator": "퇴직금",
    "unemployment_benefit_calculator": "실업급여", "pto_calculator": "연차",
    "holiday_pay_calculator": "주휴수당", "parental_leave_calculator": "육아휴직급여",
    "japan_travel_calculator": "일본 여행 경비", "camping_gear_calculator": "캠핑 장비 견적",
}
KEY_TOOLS = ["salary_calculator", "severance_calculator", "unemployment_benefit_calculator", "pto_calculator",
             "holiday_pay_calculator", "loan_calculator", "acquisition_tax_calculator", "brokerage_fee_calculator",
             "electricity_bill_calculator", "car_tax_calculator"]

TRIP_PAGES = [("travel-jeju", "제주도 여행", "국내"), ("travel-busan", "부산 해운대 여행", "국내"),
              ("travel-sokcho", "속초 여행", "국내"), ("travel-osaka", "오사카 여행", "해외")]
from trips_1103 import TRIP_PAGES_1103  # noqa: E402  (2026-11-03 여행 코스 10개)
TRIP_PAGES += TRIP_PAGES_1103
from trips_1105 import TRIP_PAGES_1105, make as _make_trips_1105  # noqa: E402  (2026-11-03 겨울 여행지 10곳)
TRIP_PAGES += TRIP_PAGES_1105
from trips_1106 import TRIP_PAGES_1106  # noqa: E402  (2026-11-05 컨펌 i261105-03 여행 10곳)
TRIP_PAGES += TRIP_PAGES_1106
from trips_1107 import TRIP_PAGES_1107  # noqa: E402  (2026-11-06 컨펌 i261106-03 여행 10곳)
TRIP_PAGES += TRIP_PAGES_1107
from trips_1108 import TRIP_PAGES_1108  # noqa: E402  (2026-11-07 컨펌 i261107-03 여행 10곳)
TRIP_PAGES += TRIP_PAGES_1108
from trips_1111 import TRIP_PAGES_1111  # noqa: E402  (2026-11-08·09 컨펌 i261108-03·i261109-03 여행 20곳, 11.11 중간 크기)
TRIP_PAGES += TRIP_PAGES_1111
PAGE_DATES = {s + ".html": "2026-11-03" for s, _, _ in TRIP_PAGES_1103 + TRIP_PAGES_1105}  # 처음 올린 날
PAGE_DATES.update({s + ".html": "2026-11-05" for s, _, _ in TRIP_PAGES_1106})
PAGE_DATES.update({s + ".html": "2026-11-06" for s, _, _ in TRIP_PAGES_1107})
PAGE_DATES.update({s + ".html": "2026-11-07" for s, _, _ in TRIP_PAGES_1108})
PAGE_DATES.update({s + ".html": "2026-11-11" for s, _, _ in TRIP_PAGES_1111})
from trips_1117 import TRIP_PAGES_1117  # noqa: E402  (2026-11-17 대표 지시 여행 5곳: 서울·대구·인천·하코네·고베)
TRIP_PAGES += TRIP_PAGES_1117
PAGE_DATES.update({s + ".html": "2026-11-17" for s, _, _ in TRIP_PAGES_1117})
from trips_1118 import TRIP_PAGES_1118  # noqa: E402  (2026-11-18 대표 지시 여행 10곳)
TRIP_PAGES += TRIP_PAGES_1118
PAGE_DATES.update({s + ".html": "2026-11-18" for s, _, _ in TRIP_PAGES_1118})
from trips_1119 import TRIP_PAGES_1119  # noqa: E402  (2026-11-19 대표 지시 여행 10곳)
TRIP_PAGES += TRIP_PAGES_1119
PAGE_DATES.update({s + ".html": "2026-11-19" for s, _, _ in TRIP_PAGES_1119})
from daily_1120 import TRIP_PAGES_1120, FILES_1120  # noqa: E402  (2026-11-20 매일 콘텐츠: K링크 새 지역 4곳 글 10 + 기존 지역 글 20)
TRIP_PAGES += TRIP_PAGES_1120
PAGE_DATES.update({f: "2026-11-20" for f in FILES_1120})
from daily_1121 import TRIP_PAGES_1121, FILES_1121  # noqa: E402  (2026-11-21 매일 콘텐츠: K링크 새 지역 4곳 글 10 + 기존 지역 글 20)
TRIP_PAGES += TRIP_PAGES_1121
PAGE_DATES.update({f: "2026-11-21" for f in FILES_1121})
from daily_1121b import TRIP_PAGES_1121B, FILES_1121B, KLINK_EXTRA_1121B  # noqa: E402  (2026-11-21 21:16 지시 매일 콘텐츠 15개: 새 지역 속초·대구·히로시마·고베)
TRIP_PAGES += TRIP_PAGES_1121B
PAGE_DATES.update({f: "2026-11-21" for f in FILES_1121B})
from daily_1125 import TRIP_PAGES_1125, FILES_1125, KLINK_EXTRA_1125  # noqa: E402  (2026-11-25 매일 콘텐츠 15개: 새 지역 춘천·통영·보라카이·파타야)
TRIP_PAGES += TRIP_PAGES_1125
PAGE_DATES.update({f: "2026-11-25" for f in FILES_1125})
from daily_1126 import TRIP_PAGES_1126, FILES_1126, KLINK_EXTRA_1126  # noqa: E402  (2026-11-26 매일 콘텐츠 15개: 새 지역 울산·담양·달랏·하코네)
TRIP_PAGES += TRIP_PAGES_1126
PAGE_DATES.update({f: "2026-11-26" for f in FILES_1126})
from daily_1127 import TRIP_PAGES_1127, FILES_1127, KLINK_EXTRA_1127  # noqa: E402  (2026-11-27 매일 콘텐츠 15개: 새 지역 가평·인천·나라·가나자와)
TRIP_PAGES += TRIP_PAGES_1127
PAGE_DATES.update({f: "2026-11-27" for f in FILES_1127})
from daily_1128 import TRIP_PAGES_1128, FILES_1128, KLINK_EXTRA_1128  # noqa: E402  (2026-11-28 매일 콘텐츠 15개: 새 지역 안동·남해·구마모토·요코하마)
TRIP_PAGES += TRIP_PAGES_1128
PAGE_DATES.update({f: "2026-11-28" for f in FILES_1128})
from daily_1129 import TRIP_PAGES_1129, FILES_1129, KLINK_EXTRA_1129  # noqa: E402  (2026-11-29 매일 콘텐츠 15개: 새 지역 대전·원주·미야코지마·장가계)
TRIP_PAGES += TRIP_PAGES_1129
PAGE_DATES.update({f: "2026-11-29" for f in FILES_1129})
from daily_1130 import TRIP_PAGES_1130, FILES_1130, KLINK_EXTRA_1130  # noqa: E402  (2026-11-30 매일 콘텐츠 15개: 새 지역 청주·파주·센다이·마닐라)
TRIP_PAGES += TRIP_PAGES_1130
PAGE_DATES.update({f: "2026-11-30" for f in FILES_1130})
from daily_1202 import TRIP_PAGES_1202, FILES_1202, KLINK_EXTRA_1202  # noqa: E402  (2026-12-02 매일 콘텐츠 15개: 새 지역 순천·수원·유후인·코사무이)
TRIP_PAGES += TRIP_PAGES_1202
PAGE_DATES.update({f: "2026-12-02" for f in FILES_1202})
from daily_1203 import TRIP_PAGES_1203, FILES_1203, KLINK_EXTRA_1203  # noqa: E402  (2026-12-03 매일 콘텐츠 15개: 새 지역 제천·포천·베이징·사파)
TRIP_PAGES += TRIP_PAGES_1203
PAGE_DATES.update({f: "2026-12-03" for f in FILES_1203})
from daily_1204 import TRIP_PAGES_1204, FILES_1204, KLINK_EXTRA_1204  # noqa: E402  (2026-12-04 매일 콘텐츠 5개: 새 지역 부여·다카야마)
TRIP_PAGES += TRIP_PAGES_1204
PAGE_DATES.update({f: "2026-12-04" for f in FILES_1204})
from daily_1205 import TRIP_PAGES_1205, FILES_1205, KLINK_EXTRA_1205  # noqa: E402  (2026-12-05 매일 콘텐츠 3개: 새 지역 아산)
TRIP_PAGES += TRIP_PAGES_1205
PAGE_DATES.update({f: "2026-12-05" for f in FILES_1205})
from daily_1206 import TRIP_PAGES_1206, FILES_1206, KLINK_EXTRA_1206  # noqa: E402  (2026-12-06 매일 콘텐츠 3개: 새 지역 미야자키)
TRIP_PAGES += TRIP_PAGES_1206
PAGE_DATES.update({f: "2026-12-06" for f in FILES_1206})
from daily_1207 import TRIP_PAGES_1207, FILES_1207, KLINK_EXTRA_1207  # noqa: E402  (2026-12-07 매일 콘텐츠 3개: 새 지역 남원)
TRIP_PAGES += TRIP_PAGES_1207
PAGE_DATES.update({f: "2026-12-07" for f in FILES_1207})
from daily_1208 import TRIP_PAGES_1208, FILES_1208, KLINK_EXTRA_1208  # noqa: E402  (2026-12-08 매일 콘텐츠 3개: 새 지역 시모노세키)
TRIP_PAGES += TRIP_PAGES_1208
PAGE_DATES.update({f: "2026-12-08" for f in FILES_1208})
from food_1103 import PAGES_1103 as _FOOD_1103  # noqa: E402
PAGE_DATES.update({x["file"]: "2026-11-03" for x in _FOOD_1103})
from food_1105 import PAGES_1105 as _FOOD_1105  # noqa: E402  (2026-11-03 겨울 메뉴별 빕 구르망 10곳)
PAGE_DATES.update({x["file"]: "2026-11-03" for x in _FOOD_1105})
from food_1107 import PAGES_1107 as _FOOD_1107  # noqa: E402  (2026-11-06 컨펌 i261106-04 제철·시장 안내 10곳)
PAGE_DATES.update({x["file"]: "2026-11-06" for x in _FOOD_1107})
from food_1108 import PAGES_1108 as _FOOD_1108  # noqa: E402  (2026-11-07 컨펌 i261105-04 제철 안내 2곳: 통영 굴·포항 과메기)
PAGE_DATES.update({x["file"]: "2026-11-07" for x in _FOOD_1108})
from food_1108b import PAGES_1108B as _FOOD_1108B  # noqa: E402  (2026-11-07 컨펌 i261107-04 제철·시장 안내 9곳, 구룡포 과메기는 포항 과메기와 겹쳐 뺌)
PAGE_DATES.update({x["file"]: "2026-11-07" for x in _FOOD_1108B})
from food_1111 import PAGES_1111 as _FOOD_1111  # noqa: E402  (2026-11-08·09 컨펌 i261108-04·i261109-04 제철·시장 20곳, 11.11 중간 크기)
PAGE_DATES.update({x["file"]: "2026-11-11" for x in _FOOD_1111})
from food_1112 import PAGES_1112 as _FOOD_1112  # noqa: E402  (2026-11-11 컨펌 i261111-02 지역 제철 먹거리 3곳: 제주 겨울 생선 시장·부산 겨울 국물·인천 물텀벙)
PAGE_DATES.update({x["file"]: "2026-11-12" for x in _FOOD_1112})
from food_1117 import PAGES_1117 as _FOOD_1117  # noqa: E402  (2026-11-17 대표 지시 시장 먹거리 5곳: 광장시장·자갈치·동문 야시장·남부 야시장·초당 순두부)
PAGE_DATES.update({x["file"]: "2026-11-17" for x in _FOOD_1117})
from food_1118 import PAGES_1118 as _FOOD_1118  # noqa: E402  (2026-11-18 대표 지시 시장 먹거리 10곳)
PAGE_DATES.update({x["file"]: "2026-11-18" for x in _FOOD_1118})
from food_1119 import PAGES_1119 as _FOOD_1119  # noqa: E402  (2026-11-19 대표 지시 시장 먹거리 10곳)
PAGE_DATES.update({x["file"]: "2026-11-19" for x in _FOOD_1119})
from food_1209 import PAGES_1209 as _FOOD_1209  # noqa: E402  (2026-12-09 얇은 글 정리 3차: 겨울 제철 모음 1편)
PAGE_DATES.update({x["file"]: "2026-12-09" for x in _FOOD_1209})
GUIDE_PAGES = [("guide_2026_wage", "2026 최저임금·노동법 변경"), ("guide_2026_tax", "2026 연말정산·종소세 가이드")]
Q_GUIDES = [("guide-" + g["slug"], g["name"]) for g in GUIDES]
INFO_PAGES = [("about", "사이트 소개"), ("editorial", "편집 방침"), ("contact", "문의하기"),
              ("privacy", "개인정보처리방침"), ("terms", "이용약관")]

LEGACY_REDIRECTS = {
    "bapjip.html": "yeonsu-bapjip.html", "gogi.html": "yeonsu-gogi.html",
    "gukmul-myeon.html": "yeonsu-gukmul-myeon.html", "iguk.html": "yeonsu-iguk.html",
    "sul-anju.html": "yeonsu-sul-anju.html", "cafe.html": "yeonsu-cafe.html",
    "hambak.html": "yeonsu-hambak.html", "daily_calorie_calculator.html": "calorie_calculator.html",
}
MBTI_FILE = "mbti-travel-test.html"
UNTOUCHED = {"portfolio.html", "po.html", "Portfolio.dc.html", "stats.html", "categories-section.html"}

UPDATES = [  # (날짜, 말머리, 제목, 링크)
    ("2026-10-24", "맛집", "지역별 맛집 모아보기 21곳 공개 — 구·시 단위로 전체 가게 한눈에", "/haeundae.html"),
    ("2026-10-24", "생활툴", "계산기 퍼가기 기능 — 블로그·홈페이지에 계산기를 그대로 넣기", "/salary_calculator.html"),
    ("2026-10-23", "공지", "사이트 개편 — 게시판형 화면, 통합 검색, 계산기 33종 설명·FAQ 보강", "/about.html"),
    ("2026-10-23", "생활툴", "환율 계산기 개편 — 8개 통화, 최신 기준 환율 자동 반영", "/exchange_rate_calculator.html"),
    ("2026-10-23", "생활툴", "맞춤법·띄어쓰기 검사기 개편 — 자주 틀리는 표현 약 70개, 의존명사 띄어쓰기", "/spell_checker.html"),
    ("2026-10-23", "생활툴", "종합소득세 계산기 — 과세표준 8단계 전 구간 반영", "/freelancer_tax_calculator.html"),
    ("2026-08-29", "생활툴", "노동 계산기 5종 개편 — 연차·주휴수당·육아휴직급여 2026년 기준", "/parental_leave_calculator.html"),
    ("2026-08-29", "생활툴", "실업급여·퇴직금 계산기 개편 — 2026년 상한액 반영", "/unemployment_benefit_calculator.html"),
    ("2026-08-29", "생활툴", "연봉 실수령액 계산기 개편 — 2026년 4대보험 요율 반영", "/salary_calculator.html"),
    ("2026-08-29", "여행", "일본 여행 경비 계산기 공개 — 항공비·일자별 코스·맛집 예산", "/japan_travel_calculator.html"),
    ("2026-08-29", "생활툴", "캠핑 장비 견적 계산기 공개 — 텐트캠핑·차박 32개 품목", "/camping_gear_calculator.html"),
]

FAQ_HOME = [
    ("어라운드툴은 어떤 사이트인가요?",
     "여행을 가볍게 준비하도록 돕는 사이트입니다. 가고 싶은 곳을 저장하면 날짜별 동선과 숙소 위치를 짜 주는 여행 플래너 K링크를 중심으로, 국내외 여행 코스 가이드, 광고·협찬을 배제하고 선정 근거를 밝힌 지역 맛집 기록, 환율·여행 경비 같은 계산기를 무료로 제공합니다. 회원가입 없이 모든 페이지를 이용할 수 있습니다."),
    ("K링크는 무엇인가요?",
     "지도에서 가고 싶은 관광지·맛집을 저장하면 거리와 운영 시간을 따져 날짜별 동선과 숙소 위치를 추천하는 여행 일정 플래너입니다. 국내·해외 모두 실제 지도에서 고릅니다. 여행 가이드·맛집 기록과 서로 연결돼 있습니다."),
    ("계산 결과를 그대로 믿어도 되나요?",
     "계산기는 최신 법령과 요율을 반영하지만 결과는 참고용 추정치이며 법적 효력이 없습니다. 각 계산기 페이지에 계산 기준과 공식을 적어 두었으니, 급여명세서·고지서·금융기관 안내와 함께 확인하세요."),
    ("맛집은 어떤 기준으로 고르나요?",
     "리뷰 개수가 아니라 재방문 언급을 보고, 미쉐린 가이드·백년가게·지자체 지정처럼 광고비로 살 수 없는 근거와 교차 확인합니다. 협찬·체험단 표기가 있는 글은 근거에서 제외하고, 단점과 확인하지 못한 항목도 함께 적습니다."),
    ("입력한 값이 저장되거나 전송되나요?",
     "계산은 모두 사용하는 브라우저 안에서 이뤄지며 입력값을 서버로 보내지 않습니다."),
    ("잘못된 정보는 어디에 알리나요?",
     "문의하기 페이지의 이메일로 알려 주시면 확인 후 수정하고, 수정 사항은 최근 업데이트에 기록합니다."),
]

# ════════════════════════════════════════════════════════════════
# 2. 유틸
# ════════════════════════════════════════════════════════════════

def esc(s):
    return html.escape(str(s), quote=True)


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


B_SECTIONS = {"food", "tools", "guide", "connect", "trip"}


def share_photo(s):
    """2026-12-23 R2: 본문에 사진이 있으면 공유할 때 로고 대신 그 사진이 뜬다."""
    if "/assets/og/og-default.png" not in s:
        return s
    a, b = s.find("<!-- /at:top -->"), s.find("<!-- at:bottom -->")
    for tag in re.findall(r"<img\b[^>]*>", s[a:b] if 0 <= a < b else ""):
        m = re.search(r'src="(/assets/photos/[^"?]+\.(?:jpe?g|png|webp))', tag)
        wh = img_size(m.group(1)) if m else None
        if not wh or wh[0] < 600:
            continue
        alt = (re.search(r'alt="([^"]*)"', tag) or [0, ""])[1]
        url = SITE + m.group(1)
        s = re.sub(r'(<meta (?:property="og:image"|name="twitter:image") content=")[^"]*/og-default\.png"', lambda x: x.group(1) + url + '"', s)
        s = re.sub(r'(<meta property="og:image:width" content=")\d+', lambda x: x.group(1) + str(wh[0]), s)
        s = re.sub(r'(<meta property="og:image:height" content=")\d+', lambda x: x.group(1) + str(wh[1]), s)
        s = re.sub(r'(<meta property="og:image:alt" content=")[^"]*', lambda x: x.group(1) + alt, s)
        break
    return s


def number_heads(s):
    """2026-12-23 대표 컨펌 F9: 제목 번호는 화면에 보이는 순서대로 1, 2, 3. 접어 둔 칸 안의 제목에는 번호를 붙이지 않는다."""
    if 'class="b-num"' not in s and "b-num" not in s:
        return s
    n = depth = 0

    def one(m):
        nonlocal n, depth
        t = m.group(0)
        if t.startswith("<details"):
            depth += 1
            return t
        if t == "</details>":
            depth = max(0, depth - 1)
            return t
        if depth:
            return ""
        n += 1
        return re.sub(r">\d+<", f">{n}<", t)
    return re.sub(r'<details\b[^>]*>|</details>|<span\b[^>]*class="b-num"[^>]*>\d+</span>', one, s)


def faq_match(s):
    """2026-12-23 R5: 검색용 질문(FAQPage)은 화면에 보이는 질문만 남긴다(구글 안내: 화면에 없는 내용은 넣지 않는다)."""
    if '"FAQPage"' not in s:
        return s
    norm = lambda x: re.sub(r"[^가-힣a-zA-Z0-9]", "", html.unescape(x))
    seen = norm(re.sub(r"<!--.*?-->|<[^>]+>", " ", re.sub(r"<(script|style)\b.*?</\1>", " ", s, flags=re.S), flags=re.S))

    def one(m):
        try:
            d = json.loads(m.group(2))
        except Exception:
            return m.group(0)
        g = d.get("@graph") if isinstance(d, dict) else None
        xs, hit = (g if isinstance(g, list) else [d]), False
        for x in list(xs):
            if isinstance(x, dict) and x.get("@type") == "FAQPage":
                q = [e for e in x.get("mainEntity", []) if norm(e.get("name", "")) in seen]
                if len(q) != len(x.get("mainEntity", [])):
                    hit = True
                    x["mainEntity"] = q
                    if not q and g is not None:
                        g.remove(x)
        return m.group(1) + json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + m.group(3) if hit else m.group(0)
    return re.sub(r'(<script type="application/ld\+json"[^>]*>)(.*?)(</script>)', one, s, flags=re.S)


def write(p, s):
    d = os.path.dirname(p)
    if d:
        os.makedirs(d, exist_ok=True)
    if p.endswith(".html"):
        s = focusable_tables(s)
        s = drop_unused_fonts(s)
        _blog = is_blog(p)
        if PAGES.get(p, {}).get("section") in B_SECTIONS:
            _pp, _post = PAGES[p], None
            if _pp["section"] == "tools":
                import next_links
                s = next_links.drop_calc(s)
            if _pp["section"] in ("food", "gu", "trip", "guide", "tools"):      # 2026-12-23 U5 전화·지도 버튼
                import place_btns
                _r = nx().reg.get(p)
                _city = nx().R[_r]["name"] if _r else ""
                _post = lambda soup: place_btns.run(soup, _city, (lambda n: (shop_of(n, p) or {}).get("id")) if _pp["section"] in ("food", "gu") else None)
            s = b_layout.apply(s, blog=_blog, post=_post, chips=_pp["section"] in ("food", "gu", "trip", "guide", "tools"))
        if PAGES.get(p, {}).get("section") == "tools" and p != "tools.html":
            import next_links
            _g = next((x[2] for x in TOOL_GROUPS if x[0] == PAGES[p].get("group")), [])
            s = next_links.put_calc(s, nx().calc_html(p, _g))
        if p in ("yeonsu.html", "jeonnam-jungbu.html"):
            s = b_layout.tables_only(s)
        if _blog:
            s = s.replace('<body class="b"', '<body class="b blog"', 1)
        if p == "etc.html":
            s = guide_hub_list(s)
        if p == "travel.html":
            s = trip_hub_list(s)
        s = b_layout.tidy_spacing(s)
        # 2026-12-07 추천 글 잡지형: "mag": True 인 글만 body.mag + 명조 글꼴
        _mag_trip = p in MAG_TRIP   # 2026-12-14 여행 가이드 잡지형 시범 5개(모양만, 제목·주소·본문 그대로)
        if ((PAGES.get(p, {}).get("post") or {}).get("mag") or _mag_trip) and not _blog:
            s = s.replace('<body class="b"', '<body class="b mag trip"' if _mag_trip else '<body class="b mag"', 1)
            if "family=Noto+Serif+KR" not in s:
                s = s.replace("</head>", '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Serif+KR:wght@600;800;900&display=swap">\n</head>', 1)
        s = faq_match(share_photo(s))
    with open(p, "w", encoding="utf-8") as f:
        f.write(s)


# 2026-12-14 여행 가이드 잡지형 시범(결정기록 2026-12-11 순차 확대). 되돌리기: 여기서 빼고 빌드
# 2026-12-14 대표 지시: 블로그형 화면(네이버 블로그·티스토리처럼 휴대폰에서 읽기 쉽게)은
# 지금까지 고친 글은 그대로 두고, 앞으로 수정일(updated)이 BLOG_FROM 이후인 글에만 적용합니다.
# 잡지형 고도화도 앞으로 고치는 글은 블로그형(대표 지시 같은 날). 제목·주소·본문 내용은 바꾸지 않고 모양만.
BLOG_FROM = "2026-12-15"


def is_blog(p):
    """블로그형 대상: 수정일이 BLOG_FROM 이후인 글(간판 글 보강·잡지형 고도화 포함),
    BLOG_FROM 이후 새로 쓰는 추천 글, 그리고 "blog": True 를 단 새 글."""
    pg = PAGES.get(p) or {}
    post = pg.get("post") or {}
    if p in os.environ.get("BLOG_SAMPLE", "").split(","):
        return True
    if pg.get("blog") or post.get("blog"):
        return True
    if str(pg.get("updated") or post.get("updated") or "") >= BLOG_FROM:
        return True
    return pg.get("section") == "connect" and str(post.get("date") or "") >= BLOG_FROM


MAG_TRIP = {"travel-kaohsiung.html", "travel-taichung.html", "travel-shanghai.html", "travel-macau.html", "travel-nhatrang.html"}

_PLEX_LINK = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&display=swap">\n'
_GF_PRECONNECT = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
                  '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n')


def drop_unused_fonts(s):
    """IBM Plex Mono 는 실제로 글꼴을 쓰는 페이지(주로 계산기·맛집 상세)에만 불러옵니다.
    안 쓰는 페이지에서는 글꼴 CSS와 구글 글꼴 preconnect 를 빼서 첫 화면 표시를 앞당깁니다."""
    if _PLEX_LINK not in s:
        return s
    rest = s.replace(_PLEX_LINK, "")
    if re.search(r"Plex Mono[\"']", rest):
        return s
    if "fonts.googleapis.com/css" not in rest and "fonts.gstatic.com/s/" not in rest:
        rest = rest.replace(_GF_PRECONNECT, "")
    return rest


_TBL_RE = re.compile(r'<div class="(at-table|tablewrap)"(?![^>]*tabindex)([^>]*)>')


def focusable_tables(s):
    """가로로 밀리는 표 상자를 키보드로도 스크롤할 수 있게 (접근성: scrollable-region-focusable)."""
    return _TBL_RE.sub(lambda m: '<div class="%s"%s tabindex="0" role="region" aria-label="표 (좌우로 밀어서 보기)">'
                       % (m.group(1), m.group(2)), s)


def whole_desc(d, n=90):
    """목록 설명: '…'로 자르지 않고 온전한 문장만 (2026-12-29). 길면 괄호 속을 빼고, 그래도 길면 첫 문장만."""
    S = re.split(r"(?<=[다요]\.)\s+", d.strip())
    if len(S[0]) > n:
        S[0] = re.sub(r"\s*\((?:[^()]|\([^()]*\))*\)", "", S[0])
    out = S[0]
    for x in S[1:]:
        if len(out) + 1 + len(x) > n:
            break
        out += " " + x
    return out


def strip_tags(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s)).strip()


def short_date(d):
    return d[5:].replace("-", ".")


def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "</script>"


def url_of(f):
    return SITE + "/" if f == "index.html" else f"{SITE}/{f}"


def clean_title(t):
    t = html.unescape(t).strip()
    t = re.split(r"\s+\|\s+", t)[0].strip()
    t = re.sub(r"\s+-\s+", " — ", t)
    t = re.sub(r"\s+—\s+(어라운드툴|생활 계산기 모음)$", "", t)
    return t


# ════════════════════════════════════════════════════════════════
# 3. 페이지 목록 만들기
# ════════════════════════════════════════════════════════════════

PAGES = {}   # 파일명 → 정보 dict


def head_info(f):
    s = read(f)
    t = re.search(r"<title>(.*?)</title>", s, re.S)
    d = re.search(r'<meta\s+name="description"\s+content="([^"]*)"', s)
    return (html.unescape(t.group(1)).strip() if t else ""), (html.unescape(d.group(1)).strip() if d else "")


def count_places(f, title):
    if f.startswith("season-"):  # 제철·시장 안내는 가게 목록이 아니므로 0곳
        return 0
    s = read(f)
    m = re.search(r"(\d+)곳", title)
    if m:
        return int(m.group(1))
    n = len(re.findall(r'"@type"\s*:\s*"Restaurant"', s))
    if n:
        return n
    return len(re.findall(r'<article class="entry[ "]', s))


def register_food():
    for rid, rname, rshort, gus in FOOD_AREAS:
        for prefix, gu in gus:
            files = sorted(f for f in os.listdir(".") if f.startswith(prefix + "-") and f.endswith(".html"))
            # 대전·광주는 접두사가 겹치지 않도록 정확히 다음 토막만 허용
            for f in files:
                slug = f[len(prefix) + 1:-5]
                if any(f.startswith(p2 + "-") and len(p2) > len(prefix) for _, _, _, g2 in FOOD_AREAS for p2, _ in g2):
                    continue
                title, desc = head_info(f)
                main = clean_title(title)
                detail = main.split(" — ", 1)[1].strip() if " — " in main else ""
                research = bool(re.search(r"조사 중", main))
                if slug in CAT:
                    cat, special = CAT[slug], False
                else:
                    special = True
                    cat = main.split(" — ")[0]
                    for pre in (f"{rshort} {gu} ", f"{rname} {gu} ", f"{gu} ", "해운대 ", "속초 ", "용산 ", "강남 "):
                        if cat.startswith(pre) and len(cat) > len(pre) + 1:
                            cat = cat[len(pre):]
                    cat = cat.replace("남도음식거리 ", "남도음식거리 ").strip()
                    if cat.startswith("남도음식거리"):
                        cat = "남도음식거리"
                n = 0 if research else count_places(f, main)
                if re.fullmatch(r"(\d+곳|자료 조사 중|조사 중)", detail):
                    detail = ""
                detail = re.sub(r"\s*\d+곳$", "", detail).strip()
                area = f"{rshort} {gu}"
                PAGES[f] = dict(
                    file=f, section="food", region=rid, region_name=rname, region_short=rshort, gu=gu,
                    prefix=prefix, slug=slug, cat=cat, special=special, count=n, research=research,
                    detail=detail, desc=desc, old_title=title, date=PAGE_DATES.get(f, BASE_DATE),
                    name=f"{area} {cat}", short=cat,
                )


def register_tools():
    for gid, gname, slugs in TOOL_GROUPS:
        for slug in slugs:
            f = slug + ".html"
            if slug in CALCS:
                c = CALCS[slug]
                PAGES[f] = dict(file=f, section="tools", group=gid, group_name=gname, name=c["name"],
                                short=c["name"], desc=c["desc"], date=c.get("date", CALC_DATE), calc=True,
                                title=c["title"])
            else:
                title, desc = head_info(f)
                PAGES[f] = dict(file=f, section="tools", group=gid, group_name=gname,
                                name=TOOL_NAMES.get(slug, clean_title(title)), short=TOOL_NAMES.get(slug, ""),
                                desc=desc, date=BASE_DATE, calc=False, old_title=title)


def register_misc():
    for slug, name, kind in TRIP_PAGES:
        f = slug + ".html"
        title, desc = head_info(f)
        PAGES[f] = dict(file=f, section="trip", name=name, short=name.replace(" 여행", ""), kind=kind,
                        desc=desc, date=PAGE_DATES.get(f, BASE_DATE), old_title=title)
    for g in GUIDES:
        f = f"guide-{g['slug']}.html"
        PAGES[f] = dict(file=f, section="guide", name=g["name"], short=g["name"], title=g["title"], desc=g["desc"],
                        date=g["date"], guide=g)
    for slug, name in GUIDE_PAGES:
        f = slug + ".html"
        title, desc = head_info(f)
        PAGES[f] = dict(file=f, section="guide", name=name, short=name, desc=desc, date=BASE_DATE, old_title=title)
    for slug, name in INFO_PAGES:
        f = slug + ".html"
        title, desc = head_info(f)
        PAGES[f] = dict(file=f, section="info", name=name, short=name, desc=desc, date=BASE_DATE, old_title=title)
    hubs = [("index.html", "home", "홈"), ("food.html", "hub-food", "전국 맛집"), ("tools.html", "hub-tools", "생활툴"),
            ("travel.html", "hub-trip", "여행"), ("etc.html", "hub-guide", "가이드·텍스트"),
            ("connect.html", "hub-connect", "추천 모음"), ("sitemap.html", "info", "사이트맵"), ("search.html", "util", "검색"), ("404.html", "util", "페이지를 찾을 수 없음")]
    for f, sec, name in hubs:
        title, desc = head_info(f) if os.path.exists(f) else ("", "")
        PAGES[f] = dict(file=f, section=sec, name=name, short=name, desc=desc, date=TODAY, old_title=title)
    PAGES["sitemap.html"]["date"] = TODAY
    # 2026-12-18 대표 지시: MBTI 여행 성향 테스트 (독립 페이지, scripts/mbti_test/src.html)
    PAGES[MBTI_FILE] = dict(file=MBTI_FILE, section="test", name="MBTI 여행 성향 테스트", short="MBTI 여행 테스트",
                            title="MBTI 여행 성향 테스트 — 나에게 맞는 여행 스타일과 맞춤 일정",
                            desc="12문항으로 알아보는 MBTI 여행 성향 테스트. 16가지 MBTI를 8가지 여행 떠몽이 유형으로 나눠 나에게 맞는 여행 스타일을 알려 주고, 저장한 성향으로 K링크에서 여행 계획을 세울 수 있어요. 무료예요.",
                            date="2026-12-18", og="/assets/og/mbti-travel-test.png",
                            og_alt="MBTI 여행 성향 테스트 — 털모자를 쓴 하늘색 구름 캐릭터 떠몽이와 E·N·F·P 글자 블록")
    for post in POSTS:
        f = f"shop-{post['slug']}.html"
        PAGES[f] = dict(file=f, section="connect", name=post["product"], short=post.get("short") or post["product"],
                        title=post["title"], desc=post["desc"], date=post.get("date", TODAY),
                        draft=post.get("draft", False), post=post,
                        # 2026-12-16: 보강한 추천 글의 수정일을 article:modified_time 에도 반영(예전엔 작성일로 남음)
                        **({"updated": post["updated"]} if post.get("updated") else {}))


register_food()
register_tools()
register_misc()
# 2026-12-05 간판 글 보강: 목록 순서(date)는 두고 수정일(updated)만 갱신합니다.
for _f in ("japan_travel_calculator.html", "fuel_economy_calculator.html"):
    PAGES[_f]["updated"] = "2026-12-05"
# 2026-12-05 밤: 퍼센트 계산기 (대표 지시 "오늘 하나만")
PAGES["percent_calculator.html"]["updated"] = "2026-12-05"
# 2026-12-08 간판 글 보강: 증감률·대출
for _f in ("increase_decrease_calculator.html", "loan_calculator.html"):
    PAGES[_f]["updated"] = "2026-12-08"
# 2026-12-06: 간판 글 보강 2일차 평수 계산기 (대표 지시)
PAGES["pyeong_calculator.html"]["updated"] = "2026-12-06"
PAGES["guide-holidays-2027.html"]["updated"] = "2026-12-27"   # F29 2027년 달력
# 2026-12-07: 간판 글 보강 3일차
for _f in ("character_counter.html", "yeonsu-hambak.html"):
    PAGES[_f]["updated"] = "2026-12-07"
# 2026-12-09 간판 글 보강: 기초대사량·띄어쓰기·영덕 대게
for _f in ("bmr_calculator.html", "spacing_checker.html", "season-yeongdeok-daege.html"):
    PAGES[_f]["updated"] = "2026-12-09"


def register_gu_hubs():
    for rid, rname, rshort, gus in FOOD_AREAS:
        for prefix, gu in gus:
            f = prefix + ".html"
            PAGES[f] = dict(file=f, section="gu", region=rid, region_name=rname, region_short=rshort, gu=gu,
                            prefix=prefix, name=f"{rshort} {gu} 맛집", short=f"{gu} 전체", date=TODAY, research=False)


register_gu_hubs()
# 2026-12-10 간판 글 보강: 연수구 허브·싱가포르 여행·학점 계산기
for _f in ("yeonsu.html", "travel-singapore.html", "gpa_calculator.html"):
    PAGES[_f]["updated"] = "2026-12-10"
# 2026-12-11 간판 글 보강: 근속연수·통영 굴·칼로리
for _f in ("service_years_calculator.html", "season-tongyeong-gul.html", "calorie_calculator.html"):
    PAGES[_f]["updated"] = "2026-12-11"
# 2026-12-12 간판 글 보강: 등유 난방비·도시가스·여수 여행
for _f in ("kerosene_heating_cost_calculator.html", "gas_bill_calculator.html", "travel-yeosu.html"):
    PAGES[_f]["updated"] = "2026-12-12"
# 2026-12-13 간판 글 보강: 도쿄 여행·평수별 인테리어 비용·체감온도
for _f in ("travel-tokyo.html", "guide-interior-cost-by-pyeong.html", "wind_chill_calculator.html"):
    PAGES[_f]["updated"] = "2026-12-13"
# 2026-12-14 간판 글 보강: 오키나와·강릉·나트랑 여행
for _f in ("travel-okinawa.html", "travel-gangneung.html", "travel-nhatrang.html"):
    PAGES[_f]["updated"] = "2026-12-14"
# 2026-12-15 간판 글 보강: 세부·무주·태백 여행 (블로그형)
for _f in ("travel-cebu.html", "travel-muju.html", "travel-taebaek.html"):
    PAGES[_f]["updated"] = "2026-12-15"
# 2026-12-16 간판 글 보강: 치앙마이 여행·몇 주차 계산기·경주 여행 (블로그형)
for _f in ("travel-chiangmai.html", "week_number_calculator.html", "travel-gyeongju.html"):
    PAGES[_f]["updated"] = "2026-12-16"
# 2026-12-17 간판 글 보강: 최저임금·춘천·단양·파주 가볼만한곳 (블로그형)
for _f in ("guide_2026_wage.html", "travel-chuncheon.html", "travel-danyang.html", "travel-paju-attractions.html"):
    PAGES[_f]["updated"] = "2026-12-17"
# 2026-12-18 간판 글 보강: 중도상환수수료·상하이·타이중·가오슝 (블로그형)
for _f in ("prepayment_penalty_calculator.html", "travel-shanghai.html", "travel-taichung.html", "travel-kaohsiung.html"):
    PAGES[_f]["updated"] = "2026-12-18"
# 2026-12-20 간판 글 보강: 부동산 취득세·단위 변환기·만 나이 계산기·아산 여행 (블로그형)
for _f in ("acquisition_tax_calculator.html", "unit_converter.html", "age_calculator.html", "travel-asan.html"):
    PAGES[_f]["updated"] = "2026-12-20"
# 2026-12-23 간판 글 보강: 맞춤법 검사기·술 칼로리·자동차세·후쿠오카 여행 (블로그형)
for _f in ("spell_checker.html", "alcohol_calorie_calculator.html", "car_tax_calculator.html", "travel-fukuoka.html"):
    PAGES[_f]["updated"] = "2026-12-23"

# 2026-12-23 업무판 C1·C3: 중국 무비자 2028년 말 연장 반영(제목 날짜 변경 대표 컨펌), 포천아트밸리 모노레일 개인 요금 (공식 확인 12-23)
for _f in ("guide-china-visa-free-30-days.html", "guide-zhangjiajie-weather-prep.html", "travel-qingdao.html", "travel-pocheon.html", "visa_free_last_day_calculator.html"):
    PAGES[_f]["updated"] = "2026-12-23"
# 2026-12-23 업무판 C2: 2027년 4대보험 요율·실수령액 표 (국민연금 10%, 장기요양 13.90% 12-22 국무회의 확정)
for _f in ("guide-four-insurance-rates-2026.html", "guide-monthly-net-salary-table.html"):
    PAGES[_f]["updated"] = "2026-12-23"
# 2026-12-23 업무판 C4: 평창(대관령 양떼목장 월 50,700회 검색) 보강
for _f in ("travel-pyeongchang.html",):
    PAGES[_f]["updated"] = "2026-12-23"
# 2026-12-23 청남대 글 두 개를 공식 누리집 내용으로 맞춤 (대표 승인 12-23 18:43: 예약 폐지·주차 무료·7세 미만 무료·모노레일 시간)
for _f in ("travel-cheongju-cheongnamdae.html", "travel-cheongju-attractions.html"):
    PAGES[_f]["updated"] = "2026-12-23"
# 2026-12-23 달랏 크레이지 하우스 시간·담양 메타세쿼이아길 요금과 상품권 환급을 공식 내용으로 (대표 승인 12-23 23:40)
for _f in ("travel-dalat-attractions.html", "travel-damyang-attractions.html", "damyang_ticket_family_calculator.html"):
    PAGES[_f]["updated"] = "2026-12-23"
# 2026-12-28 간판 글 보강(대표 순서 12/28): 무주·평창·정선·춘천·퍼센트·학점 계산기 (블로그형)
for _f in ("travel-muju.html", "travel-pyeongchang.html", "travel-jeongseon.html", "travel-chuncheon.html", "percent_calculator.html", "gpa_calculator.html"):
    PAGES[_f]["updated"] = "2026-12-28"
# 2026-12-29 간판 글 보강(대표 순서 12/29): 오사카·속초·부산 여행·평수 계산기·띄어쓰기 검사기 (블로그형)
for _f in ("travel-osaka.html", "travel-sokcho.html", "travel-busan.html", "travel-jeju.html", "pyeong_calculator.html", "spacing_checker.html"):
    PAGES[_f]["updated"] = "2026-12-29"
# 2026-12-30 간판 글 보강(대표 순서 12/30): 대구·포항·군산·울산 여행·단위 변환기·몇 주차 계산기 (블로그형)
for _f in ("travel-daegu.html", "travel-pohang.html", "travel-gunsan.html", "travel-ulsan.html", "unit_converter.html", "week_number_calculator.html"):
    PAGES[_f]["updated"] = "2026-12-30"
# 2026-12-31 간판 글 보강(대표 순서 12/31): 푸꾸옥·마쓰야마·미야코지마 여행, 환율·가스요금·체감온도 계산기 (블로그형)
for _f in ("travel-phuquoc.html", "travel-matsuyama.html", "travel-miyakojima-attractions.html", "exchange_rate_calculator.html", "gas_bill_calculator.html", "wind_chill_calculator.html"):
    PAGES[_f]["updated"] = "2026-12-31"
# 2027-01-01 보강(대표 12/31): 금액 표 추가. 하루 한 쪽씩
for _f, _d in {"moving_cost_calculator.html": "2027-01-01", "ev_charging_cost_calculator.html": "2027-01-02"}.items():
    PAGES[_f]["updated"] = _d
# 2027-01-01 간판 글 보강(대표 순서 1/1): 글자수·날짜·부가세·BMI·일본 여행 경비 계산기 (블로그형)
for _f in ("character_counter.html", "date_calculator.html", "vat_calculator.html", "bmi_calculator.html", "japan_travel_calculator.html"):
    PAGES[_f]["updated"] = "2027-01-01"
# 2027-01-02 간판 글 보강(대표 순서 1/2): 경주·강릉·여수·나트랑 여행 (블로그형). 추천 글 동유럽은 shop_blogstyle.py 의 updated
for _f in ("travel-gyeongju.html", "travel-gangneung.html", "travel-yeosu.html", "travel-nhatrang.html"):
    PAGES[_f]["updated"] = "2027-01-02"
# 2026-12-24 토정비결: 애니메이션 화면·계산 바로잡음(태세수 19)·풀이와 표 보강 (대표 지시)
PAGES["tojeong_bigyeol_2027.html"].update(updated="2026-12-24", og="/assets/og/tojeong-2027.jpg", og_alt="붉은 양과 다섯 봉우리 그림의 2027 토정비결")
PAGES["sinnyeon_unse.html"].update(updated="2026-12-24", og="/assets/og/sinnyeon-2027.jpg", og_alt="열두 띠가 해를 둘러싼 2027 신년운세 그림")
# 2026-12-24 간판 글 보강(대표 지시: 다낭·홍콩·통영·안동 먼저): 요금·시간 표, 계산 예시, 근거 (블로그형)
for _f in ("travel-danang.html", "travel-hongkong.html", "travel-tongyeong.html", "travel-andong.html"):
    PAGES[_f]["updated"] = "2026-12-24"
# 2026-12-26 간판 글 보강(여행 글 먼저): 요금·시간 표, 계산 예시, 근거, 검색어형 Q&A (블로그형)
for _f in ("travel-hanoi.html", "travel-bangkok.html", "travel-sapporo.html", "travel-jeonju.html", "travel-suncheon.html"):
    PAGES[_f]["updated"] = "2026-12-26"
# 2026-12-27 간판 글 보강(여행 글 먼저): 입국·요금 표, 계산 예시, 근거, 검색어형 Q&A (블로그형)
for _f in ("travel-taipei.html", "travel-kyoto.html"):
    PAGES[_f]["updated"] = "2026-12-27"
# 2026-12-25 간판 글 보강: 타이어 제조일자·근무시간·시차 계산기, 실업급여 신청 방법 (블로그형)
for _f in ("tire_date_calculator.html", "work_time_calculator.html", "time_difference_calculator.html", "guide-unemployment-benefit-application-steps.html"):
    PAGES[_f]["updated"] = "2026-12-25"
# 2026-12-27 업무판 R15·R16(대표 컨펌): 연말정산 글 3개, 급여 계산기 4개 (블로그형, 제목·주소 그대로)
for _f in ("guide-year-end-tax-schedule.html", "guide-year-end-tax-preview.html", "guide-year-end-tax-2026-changes.html",
           "salary_calculator.html", "severance_calculator.html", "unemployment_benefit_calculator.html", "holiday_pay_calculator.html"):
    PAGES[_f]["updated"] = "2026-12-27"

FOOD = [p for p in PAGES.values() if p["section"] == "food"]
FOOD_OK = [p for p in FOOD if not p["research"]]
TOOLS = [p for p in PAGES.values() if p["section"] == "tools"]
_POST_ORDER = {post["slug"]: i for i, post in enumerate(POSTS)}
# 최신 올린 순서: 작성일이 같으면 나중에 추가한 글이 먼저
SHOP = sorted([p for p in PAGES.values() if p["section"] == "connect"],
              key=lambda p: (p["date"], _POST_ORDER.get(p["post"]["slug"], 0)), reverse=True)
SHOP_LIVE = [p for p in SHOP if not p.get("draft")]
KINDS = {"product": "제품 추천", "travel": "여행 추천"}


def kind_of(p):
    k = (p.get("post") or {}).get("kind", "product")
    return k if k in KINDS else "product"
N_TOOLS = len(TOOLS) - 1  # 2026-12-24: 신년운세는 개수에 넣지 않는다(숫자 하나로 푸터 800쪽과 계산기 목록 제목이 바뀌지 않게)
N_PLACES = sum(p["count"] for p in FOOD_OK if p.get("prefix") != "seoul-winter")  # 겨울 메뉴 묶음은 다른 페이지 가게를 다시 모은 것이라 제외
N_GU = sum(len(g) for r, _, _, g in FOOD_AREAS if r != "season")  # 제철 안내 묶음은 지역이 아님


def food_pages(prefix):
    ps = [p for p in FOOD if p["prefix"] == prefix]
    order = {c: i for i, c in enumerate(CAT_ORDER)}
    return sorted(ps, key=lambda p: (order.get(p["slug"], 50), p["file"]))


def gu_first(prefix):
    ps = [p for p in food_pages(prefix) if not p["research"]] or food_pages(prefix)
    return ps[0]["file"]


def gu_count(prefix):
    return sum(p["count"] for p in food_pages(prefix) if not p["research"])


def region_count(rid):
    # 2026-12-24 U10: '겨울 메뉴'는 다른 구 가게를 다시 모은 것이라 빼야 맛집 화면·전체 수와 맞는다(서울 124 → 78)
    return sum(gu_count(pre) for r, _, _, gus in FOOD_AREAS if r == rid for pre, _ in gus if pre != "seoul-winter")


# 각 페이지의 최종 SEO 제목·설명
for p in PAGES.values():
    sec = p["section"]
    if sec == "food":
        area = f"{p['region_short']} {p['gu']}"
        if p["research"]:
            p["title"] = f"{area} {p['cat']} — 자료 조사 중"
        elif p["special"]:
            base = clean_title(p["old_title"])
            base = re.sub(r"^(제철 제철 음식·시장 )+", "", base)  # 2026-11-21: 이전 빌드가 붙인 접두어 걷어냄
            if p["region"] != "season" and not base.startswith(p["region_short"]) and p["gu"] not in base and p["region_short"] not in base:  # 2026-11-21: 제철·시장 글 제목 앞에 '제철 제철 음식·시장'이 붙던 것 수정
                base = f"{area} {base}"
            p["title"] = base
        else:
            p["title"] = f"{area} {p['cat']} 맛집 {p['count']}곳" + (f" — {p['detail']}" if p["detail"] else "")
        if not p["desc"]:
            p["desc"] = f"{p['region_name']} {p['gu']} {p['cat']} 맛집 기록. 광고·협찬을 배제하고 선정 근거와 단점, 가격·영업시간 확인 여부를 함께 적었습니다."
    elif sec == "tools" and not p.get("calc"):
        p["title"] = clean_title(p["old_title"])
    elif "title" not in p:
        p["title"] = clean_title(p.get("old_title") or p["name"])

# 2026-12-14 대표 결정(B안): 네이버 권장 길이(제목 40자·설명 80자)에 맞춰 메인 제목·설명 축약. 이후 메인 제목은 바꾸지 않음
PAGES["index.html"]["title"] = "어라운드툴 - 여행 일정 플래너 K링크·여행 코스·맛집·계산기"
PAGES["index.html"]["desc"] = "가고 싶은 곳만 고르면 여행 일정이 나와요. 국내·해외 여행 코스와 지역 맛집, 환율·여행 경비 계산기까지 무료로 쓰세요."
PAGES["food.html"]["title"] = f"전국 맛집 기록 — {len(FOOD_AREAS)}개 시도 {N_GU}개 지역 {N_PLACES}곳"
PAGES["food.html"]["desc"] = (f"인천 연수구, 서울 강남·용산, 부산 해운대, 속초, 대전, 광주, 제주, 전남까지 {N_GU}개 지역의 맛집 {N_PLACES}곳. "
                              "광고·협찬을 빼고 재방문 언급과 공식 지정 근거로 고르고, 단점까지 적은 지역별 맛집 게시판입니다.")
PAGES["tools.html"]["title"] = f"생활툴 — 무료 생활 계산기 {N_TOOLS}종 모음"
PAGES["tools.html"]["desc"] = (f"연봉 실수령액, 퇴직금, 실업급여, 주휴수당, 대출 이자, 취득세, 중개보수, 전기요금, BMI까지 생활 계산기 {N_TOOLS}종. "
                               "로그인 없이 무료이며 2026년 요율과 법령을 반영했습니다.")
# ── 서치콘솔 기회 검색어(평균 8~20위)에 맞춘 제목·설명 보강 (2026-10-25 보고서 기준)
#    2026-10-29 i31: 노출 상위 5개(일본여행·띄어쓰기·환율·함박마을·대출) 검색어 반영 재조정 ──
HUB_SEASON_LINKS = {  # 맛집 구 허브 '함께 보기'에 붙이는 제철·시장 안내 (2026-11-12 i261111-02)
    "jeju-seogwipo": [("season-jeju-winter-fish-market.html", "제주 겨울 생선 시장"), ("season-moseulpo-bangeo.html", "모슬포 방어"), ("season-seogwipo-olle-market-food.html", "서귀포 매일올레시장")],
    "jeju-jejusi": [("season-jeju-winter-fish-market.html", "제주 겨울 생선 시장"), ("season-jeju-dongmun-night-market.html", "제주 동문시장 야시장")],
    "jongno": [("season-gwangjang-market-food.html", "광장시장 먹거리"), ("season-tongin-market-dosirak.html", "통인시장 엽전 도시락")],  # 11-17·18
    "mapo": [("season-mangwon-market-food.html", "망원시장 먹거리")], "seoul-junggu": [("season-namdaemun-galchi-alley.html", "남대문시장 갈치조림 골목")],
    "haeundae": [("season-busan-winter-gukmul.html", "부산 겨울 국물 음식"), ("season-haeundae-market-food.html", "해운대시장 먹거리"), ("season-gijang-market-food.html", "기장시장")],  # 11-19
    "gwangju-seogu": [("season-gwangju-yangdong-market-food.html", "양동시장 통닭·홍어")],  # 11-19
    "yeonsu": [("season-incheon-multeombeong.html", "인천 물텀벙 (아귀)"), ("season-sorae-jeotgal.html", "소래포구 젓갈")],
}
SEO_FIX = {
    "japan_travel_calculator.html": ("일본여행 경비 계산기 — 일본여행 비용, 도시별 항공·숙박·식비",
        "일본 3박 4일 1인 경비는 후쿠오카 약 45만~112만 원, 도쿄 약 59만~144만 원이고 1~2월 비수기엔 항공권이 0.8배로 내려갑니다. 도시·기간·스타일로 항공권·숙박·식비·교통비와 일자별 코스를 계산합니다."),
    "loan_calculator.html": ("대출 계산기 — 대출 이자 계산기, 원리금균등·원금균등 상환표",
        None),
    "exchange_rate_calculator.html": ("환율 계산기 — 엔화 환율·달러 환율 원화 환산, 환전 금액",
        "환율 계산·환전 금액을 바로 확인합니다. 미국 달러, 일본 엔(100엔), 유로, 중국 위안, 영국 파운드, 대만 달러, 태국 바트, 베트남 동을 원화로, 원화를 외화로 환산합니다. 공개 환율 API의 최신 기준 환율을 불러오고 직접 수정할 수도 있습니다."),
    "character_counter.html": ("글자수 세기 — 글자수 계산기, 공백 포함·제외·바이트",
        "자기소개서·블로그 원고를 붙여 넣으면 공백 포함·제외 글자 수, 단어 수, 문장 수, 줄 수, 바이트를 실시간으로 세는 글자수 세기 계산기입니다. 입력 내용은 서버로 전송되지 않습니다."),
    "spell_checker.html": ("맞춤법 검사기 — 오탈자 검사, 자주 틀리는 표현 약 70개 자동 표시", None),
    "spacing_checker.html": ("띄어쓰기 검사기 — 자기소개서·블로그 한글 띄어쓰기 교정 (의존명사 ‘수·것·때·줄’)",
        "자기소개서·블로그 글에서 ‘할수있다’, ‘하는것’, ‘갈때’처럼 의존명사를 붙여 쓴 부분을 찾아 한글 띄어쓰기를 교정합니다. 입력 내용은 서버로 전송되지 않으며, 맞춤법은 맞춤법 검사기에서 따로 확인할 수 있습니다."),
    "severance_calculator.html": ("퇴직금 계산기 — 근속연수·평균임금으로 퇴직금 얼마인지 계산 (상여금 반영)", None),
    "yeonsu-hambak.html": ("함박마을 맛집 — 인천 연수구 함박마을(고려인 마을) 중앙아시아 식당 기록",
        "인천 연수구 함박마을(고려인 마을)의 중앙아시아 식당 기록. 플롭·샤슬릭·삼사 같은 메뉴와 가게별 선정 근거, 단점까지 함께 정리했습니다."),
    "jeju-seogwipo-galchi.html": ("서귀포 갈치조림 맛집 2곳 — 갈치구이·갈치국 (호림식당·네거리식당)",
        "제주 서귀포 갈치조림·갈치구이를 하는 호림식당과 갈치국을 하는 네거리식당. 다이닝코드 현지인 목록 근거, 은갈치·먹갈치 차이, 확인하지 못한 주소·가격과 단점까지 밝혔습니다."),
    "yongsan-bapjip.html": ("용산 생선구이 맛집 — 용산동 노포 대원식당 생선구이 백반·후암동 순대국",
        "서울 용산구 생선구이 백반 노포 대원식당(다이닝코드 용산동 노포 부문 ★4.5)과 후암로 순대국가마솥족발(순대국 ★4.7). 선정 근거와 확인하지 못한 항목, 단점을 함께 밝혔습니다."),
    # 2026-11-01 i261101-08: 서치 콘솔(10.02~10.30) 노출 상위 다음 10개 페이지 검색어 반영
    "percent_calculator.html": ("퍼센트 계산기 — 백분율 계산기, 몇 %인지·N% 값 바로 계산",
        "5,000원 20% 할인은 4,000원, 1억의 1%는 100만 원, 6,600원 영수증의 부가세는 600원입니다. 전체의 N%와 일부가 전체의 몇 %인지 빈칸에 숫자만 넣어 바로 계산하고, 5000*0.8 같은 곱셈 값도 표로 정리했습니다."),
    "yongsan-usadan.html": ("우사단로 이슬람 거리 — 이태원 서울중앙성원 앞 할랄 음식 거리 안내", None),
    "acquisition_tax_calculator.html": ("부동산 취득세 계산기 — 주택 취득세·지방교육세·농특세 계산 (생애최초·신생아 감면)", None),
    "increase_decrease_calculator.html": ("증감률 계산기 — 증가율 계산·감소율 계산 공식 (%·%p)",
        "이전 값과 현재 값을 넣으면 증감률(%)과 증가·감소 여부를 바로 계산합니다. (현재 값 − 이전 값) ÷ 이전 값 × 100 공식, 전년 대비 매출액 증가율 예시, 증감액과 퍼센트포인트(%p) 차이를 설명합니다."),
    "yeonsu-gogi.html": ("인천 연수구 고기 맛집 3곳 — 청학동 막창·동춘동 한우 등심·연수동 키조개 삼합",
        "인천 연수구 고깃집 3곳. 청학동 남도막창구이, 동춘동 우판등심 인천점, 연수동 부원집(키조개 관자 삼합)을 주차·룸 여부와 선정 근거, 단점으로 비교했습니다."),
    "interior_calculator.html": ("인테리어 견적 — 아파트 리모델링 비용, 평수별 가견적 계산",
        "평수·마감 등급·공사 항목을 고르면 아파트 인테리어·리모델링 가견적을 항목별 범위로 계산합니다. 철거·바닥·도배·주방·욕실·창호·발코니 확장 시세와 공사 유형별 비용·기간, 견적서 비교 요령을 정리했습니다."),
    "prepayment_penalty_calculator.html": ("중도상환수수료 계산기 — 대출 중도상환 수수료 계산 (잔존일수·3년 슬라이딩)", None),
}
for _f, (_t, _d) in SEO_FIX.items():
    if _f in PAGES:
        PAGES[_f]["title"] = _t
        if _d:
            PAGES[_f]["desc"] = _d
PAGES["search.html"].update(title="사이트 검색", desc="어라운드툴의 계산기, 맛집, 여행, 가이드 페이지를 검색합니다.")
PAGES["404.html"].update(title="페이지를 찾을 수 없습니다", desc="요청한 주소의 페이지가 없거나 이동했습니다.")
PAGES["sitemap.html"].update(title="사이트맵 — 어라운드툴 전체 페이지 목록",
                             desc=f"어라운드툴의 생활 계산기 {N_TOOLS}종, 지역별 맛집, 여행·가이드, 사이트 안내 페이지 전체 목록입니다.")


GU_MIN_INDEX = 3  # 구 허브 검색 노출 최소 맛집 수. 3곳 이상이 되면 자동으로 다시 색인·사이트맵 포함


# 2026-11-25 안전한 삭제 1단계: scripts/retire.json에 올린 글은 noindex로 바꾸고 사이트맵·내부 추천에서 뺀다.
#   2단계: 서치콘솔·네이버에서 색인 제외를 확인(보통 2~4주) → 3단계: 그다음에만 파일 삭제(필요하면 비슷한 글로 연결).
try:
    RETIRE = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "retire.json"), encoding="utf-8"))
except Exception:
    RETIRE = {}


def indexable(p):
    if p.get("file") in RETIRE:
        return False
    if p["section"] in ("util",):
        return False
    if p.get("research") or p.get("draft"):
        return False
    if p["section"] == "gu" and gu_count(p["prefix"]) < GU_MIN_INDEX:   # 맛집이 3곳 미만인 구 허브는 얇은 페이지 → 검색 제외(페이지는 유지)
        return False
    if p["section"] == "hub-connect" and not [q for q in PAGES.values() if q["section"] == "connect" and not q.get("draft")]:
        return False
    return True


# ════════════════════════════════════════════════════════════════
# 4. 공통 영역 HTML
# ════════════════════════════════════════════════════════════════

# 2026-11-12 대표 지시: 여행 중심 개편 — K링크가 맨 앞, 여행·맛집이 앞쪽, 계산기·추천·가이드는 여행을 돕는 서브
GNB = [("klink/", "K링크", "g-klink", "klink"), ("travel.html", "여행", "g-trip", "trip"),
       ("food.html", "맛집", "g-food", "food"), ("tools.html", "계산기", "g-tool", "tools"),
       ("connect.html", "추천", "g-shop", "connect"), ("etc.html", "가이드", "g-etc", "guide"),
       ("story/", "이야기", "g-story", "story"),
       ("https://moim.aroundtool.com/", "모임", "g-moim", "moim")]  # 2026-12-30 대표: 모임은 별도 사이트. 메뉴에 주소만 건다
#  # 2026-12-07 대표: 가이드 옆 회원 여행 이야기
LOGO_SVG = ('<span class="at-logo-mark" aria-hidden="true"><svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="#fff" '
            'stroke-width="2.4" stroke-linecap="round"><rect x="4" y="3" width="16" height="18" rx="3"/><path d="M8 8h8M8 13h2M14 13h2M8 17h2M14 17h2"/></svg></span>')


# 2026-12-18 대표: 새 로고(aroundtool 붓글씨, 주황→파랑)로 교체. 메뉴는 그대로(시안 1번). 한글 이름은 alt·aria-label·구조화 데이터에 남긴다
LOGO_IMG = ('<picture><source srcset="/assets/brand/aroundtool-logo.webp" type="image/webp"><img class="at-logo-img" src="/assets/brand/aroundtool-logo.png" alt="어라운드툴 aroundtool" width="124" height="39"></picture>'
            '<span class="at-logo-tag" aria-hidden="true">TRAVEL PLANNER · EVERYDAY TOOLS</span>')   # 2026-12-19 대표: 아래 문구까지 있는 로고로. 문구는 작아져도 또렷하게 글자로


def gnb_key(p):
    s = p["section"]
    return {"home": "home", "food": "food", "hub-food": "food", "gu": "food", "tools": "tools", "hub-tools": "tools",
            "trip": "trip", "hub-trip": "trip", "guide": "guide", "hub-guide": "guide",
            "connect": "connect", "hub-connect": "connect"}.get(s, "")


def header_html(p):
    key = gnb_key(p)
    items = []
    for f, label, cls, k in GNB:
        on = k == key
        cur = ' aria-current="page"' if p["file"] == f else ""
        # i261112-17: 바탕 없는 글자 탭. K링크는 맨 앞 글자 'K'만 행동색으로 표시
        tx = '<b class="at-gnb-k">K</b>링크' if k == "klink" else label
        items.append(f'<li><a class="{cls}{" is-on" if on else ""}" href="{f if f.startswith("https:") else "/" + f}"{cur}>{tx}</a></li>')
    return f"""<a class="at-skip" href="#at-main">본문 바로가기</a>
<header class="at-header{" is-search" if p["section"] == "home" else ""}"><div class="at-in">
  <a class="at-logo" href="/" aria-label="{NAME} 홈">{LOGO_IMG}</a>
  <nav class="at-gnb" aria-label="주 메뉴"><ul>{"".join(items)}</ul></nav>
  <a class="at-search-open" href="/search.html" aria-label="검색 열기"><svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg></a>
  <form class="at-search" action="/search.html" method="get" role="search">
    <label class="at-sr" for="at-q">사이트 검색</label>
    <input id="at-q" type="search" name="q" placeholder="오사카 여행, 해운대 맛집, 환율…" autocomplete="off">
    <button type="submit" aria-label="검색"><svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg></button>
  </form>
  <div class="at-auth" id="at-auth"><a class="at-login" href="/story/?login=1">로그인</a></div>
</div></header>"""


def crumbs_for(p):
    f, s = p["file"], p["section"]
    c = [("홈", "/")]
    if s == "food":
        c += [("맛집", "/food.html"), (p["region_short"], f"/food.html#r-{p['region']}"),
              (p["gu"], f"/{p['prefix']}.html"), (p["cat"], None)]
    elif s == "gu":
        c += [("맛집", "/food.html"), (p["region_short"], f"/food.html#r-{p['region']}"), (p["gu"], None)]
    elif s == "tools":
        c += [("계산기", "/tools.html"), (p["group_name"], f"/tools.html#g-{p['group']}"), (p["name"], None)]
    elif s == "trip":
        c += [("여행", "/travel.html"), (p["name"], None)]
    elif s == "guide":
        c += [("가이드", "/etc.html"), (p["name"], None)]
    elif s == "connect":
        k = kind_of(p)
        c += [("추천", "/connect.html"), (KINDS[k], f"/connect.html#{k}"), (p["name"], None)]
    elif s == "test":
        c += [("여행", "/travel.html"), (p["name"], None)]
    elif s in ("info",):
        c += [(p["name"], None)]
    elif s.startswith("hub-") or s == "util":   # 2026-12-24 U14: 길 표시는 메뉴 이름과 같게(제목·주소는 그대로)
        c += [({"hub-food": "맛집", "hub-tools": "계산기", "hub-guide": "가이드", "hub-connect": "추천"}.get(s, p["name"]), None)]
    return c


def crumb_html(p):
    c = crumbs_for(p)
    if len(c) <= 1:
        return ""
    li = []
    for i, (label, href) in enumerate(c):
        if href is None or i == len(c) - 1:
            li.append(f'<li><span aria-current="page">{esc(label)}</span></li>')
        else:
            li.append(f'<li><a href="{href}">{esc(label)}</a></li>')
    return f'<nav class="at-crumb" aria-label="현재 위치"><ol>{"".join(li)}</ol></nav>'


def crumb_ld(p):
    c = crumbs_for(p)
    if len(c) <= 1:
        return None
    items = []
    for i, (label, href) in enumerate(c):
        u = url_of(p["file"]) if (href is None or i == len(c) - 1) else (SITE + href if href != "/" else SITE + "/")
        items.append({"@type": "ListItem", "position": i + 1, "name": label, "item": u})
    return {"@type": "BreadcrumbList", "itemListElement": items}


BOARD_MAX = 8   # 2026-11-12 인터랙션 규칙(i261112-16): 게시판 칩은 8개까지, 나머지는 '전체 ›' 글자 링크


def cap_tabs(tabs, more_href, more_label):
    """현재 페이지 칩은 꼭 넣고, 앞에서부터 8개까지. 넘치면 끝에 글자 링크 하나."""
    if len(tabs) <= BOARD_MAX:
        return tabs
    cur = next((i for i, t in enumerate(tabs) if 'aria-current' in t), None)
    keep = tabs[:BOARD_MAX - 1]
    if cur is not None and cur >= BOARD_MAX - 1:
        keep = tabs[:BOARD_MAX - 2] + [tabs[cur]]
    return keep + [f'<li class="more"><a href="{more_href}">{esc(more_label)} <span aria-hidden="true">›</span></a></li>']


def near_trips(f, n=6):
    """이 여행 글과 같은 지역 글 2개까지, 그다음 가까운 지역의 대표 글."""
    x = nx()
    r = x.reg.get(f)
    if not r:
        return []
    trip = lambda q: q in PAGES and PAGES[q]["section"] == "trip" and q != f
    out = [q for q in [f"travel-{r}.html"] + sorted(x.by[r]) if trip(q)]
    out = list(dict.fromkeys(out))[:3]
    for q in x.near(r, 10):
        g = f"travel-{q}.html"
        if trip(g) and g not in out:
            out.append(g)
        if len(out) >= n:
            break
    return out[:n]


def board_html(p):
    s = p["section"]
    if s in ("food", "gu"):
        area = next(a for a in FOOD_AREAS if a[0] == p["region"])
        cur0 = ' aria-current="page"' if s == "gu" else ""
        tabs = [f'<li><a href="/{p["prefix"]}.html"{cur0}>전체<span class="c">{gu_count(p["prefix"])}</span></a></li>']
        for q in food_pages(p["prefix"]):
            cur = ' aria-current="page"' if q["file"] == p["file"] else ""
            cnt = f'<span class="c">{q["count"]}</span>' if q["count"] else ('<span class="c">조사 중</span>' if q["research"] else "")
            tabs.append(f'<li><a href="/{q["file"]}"{cur}>{esc(q["short"])}{cnt}</a></li>')
        sub = ""
        if len(area[3]) > 1:
            links = []
            for pre, gu in area[3]:
                cur = ' aria-current="page"' if pre == p["prefix"] else ""
                links.append(f'<a href="/{pre}.html"{cur}>{esc(gu)}</a>')
            sub = f'<div class="at-board-sub"><span>{esc(area[2])} 다른 지역</span>{"".join(links)}</div>'
        return f"""<div class="at-board is-food">
  <div class="at-board-head"><p class="at-board-name"><a href="/{p['prefix']}.html">{"제철 음식·시장" if p['prefix'] == "season" else esc(p['region_short']) + " " + esc(p['gu']) + " 맛집"}</a></p><span class="at-board-meta">{"제철·장소 안내" if p['prefix'] == "season" else str(gu_count(p['prefix'])) + "곳 수록"} · 광고·협찬 제외</span></div>
  <ul class="at-board-tabs">{"".join(cap_tabs(tabs, f"/{p['prefix']}.html", "전체 보기"))}</ul>{sub}
</div>"""
    if s == "tools":
        g = next(x for x in TOOL_GROUPS if x[0] == p["group"])
        tabs = []
        for slug in g[2]:
            q = PAGES[slug + ".html"]
            cur = ' aria-current="page"' if q["file"] == p["file"] else ""
            tabs.append(f'<li><a href="/{q["file"]}"{cur}>{esc(q["name"])}</a></li>')
        return f"""<div class="at-board is-tool">
  <div class="at-board-head"><p class="at-board-name"><a href="/tools.html#g-{g[0]}">생활툴 · {esc(g[1])}</a></p><span class="at-board-meta">{len(g[2])}종</span></div>
  <ul class="at-board-tabs">{"".join(cap_tabs(tabs, f"/tools.html#g-{g[0]}", f"{len(g[2])}종 전체"))}</ul>
</div>"""
    if s == "trip":
        tabs = []
        for slug, name, kind in TRIP_PAGES:
            cur = ' aria-current="page"' if slug + ".html" == p["file"] else ""
            tabs.append(f'<li><a href="/{slug}.html"{cur}>{esc(name.replace(" 여행", ""))}</a></li>')
        tabs = tabs[::-1]   # 최신 여행 글부터
        near = near_trips(p["file"])     # 2026-12-23 F8: 같은 지역 글과 가까운 여행지 먼저
        if near:
            by = {re.search(r'href="/([^"]+)"', t).group(1): t for t in tabs}
            tabs = [by[x] for x in [p["file"]] + near if x in by] + [t for t in tabs if re.search(r'href="/([^"]+)"', t).group(1) not in [p["file"]] + near]
        return f"""<div class="at-board is-trip">
  <div class="at-board-head"><p class="at-board-name"><a href="/travel.html">여행 가이드</a></p><span class="at-board-meta">코스 · 일정 · 예산 · 교통 · 맛집</span></div>
  <ul class="at-board-tabs">{"".join(cap_tabs(tabs, "/travel.html", f"여행 {len(TRIP_PAGES)}곳 전체"))}</ul>
</div>"""
    if s == "connect":
        k = kind_of(p)
        tabs = []
        for q in [x for x in SHOP if kind_of(x) == k and (not x.get("draft") or x["file"] == p["file"])][:12]:
            cur = ' aria-current="page"' if q["file"] == p["file"] else ""
            tabs.append(f'<li><a href="/{q["file"]}"{cur}>{esc(q["short"])}</a></li>')
        sub = "".join(f'<a href="/connect.html#{kk}"{" aria-current=\"page\"" if kk == k else ""}>{esc(v)}</a>' for kk, v in KINDS.items())
        return f"""<div class="at-board is-shop">
  <div class="at-board-head"><p class="at-board-name"><a href="/connect.html#{k}">추천 모음 · {esc(KINDS[k])}</a></p><span class="at-board-meta">제휴 링크가 포함된 광고 게시판</span></div>
  <ul class="at-board-tabs">{"".join(cap_tabs(tabs, f"/connect.html#{k}", "전체 보기"))}</ul>
  <div class="at-board-sub"><span>분류</span>{sub}</div>
</div>"""
    if s == "guide":
        tabs = []
        for slug, name in Q_GUIDES + GUIDE_PAGES:
            cur = ' aria-current="page"' if slug + ".html" == p["file"] else ""
            tabs.append(f'<li><a href="/{slug}.html"{cur}>{esc(name)}</a></li>')
        return f"""<div class="at-board">
  <div class="at-board-head"><p class="at-board-name"><a href="/etc.html">생활 가이드</a></p><span class="at-board-meta">질문에 바로 답하는 가이드</span></div>
  <ul class="at-board-tabs">{"".join(cap_tabs(tabs, "/etc.html", "가이드 전체"))}</ul>
</div>"""
    return ""


def row(href, title, tag=None, tagcls="", cnt=None, cntcls="", date=None, new=False, extra=None):
    t = f'<span class="tag {tagcls}">{esc(tag)}</span>' if tag else ""
    c = f'<span class="cnt {cntcls}">[{cnt}]</span>' if cnt else ""
    n = '<span class="n" aria-label="새 글">N</span>' if new else ""
    d = f'<time class="d" datetime="{date}">{short_date(date)}</time>' if date else ""
    x = f'<span class="x">{esc(extra)}</span>' if extra else ""
    inner = f'{n}{esc(title)}{c}{x}' if tagcls.startswith("shop") else f'{esc(title)}{c}{n}{x}'   # 2026-12-19 추천 새 글: N 표시를 제목 앞에(줄 끝에 혼자 남지 않게)
    return f'<li><a href="{href}">{t}<span class="t">{inner}</span>{d}</a></li>'


def is_new(date):
    # 2026-12-24 U11: 쓴 지 14일 안의 글만 새 글
    return str(date) >= (datetime.now(timezone(timedelta(hours=9))) - timedelta(days=14)).strftime("%Y-%m-%d")


GUIDE_LINKS = {  # 가이드 ↔ 계산기
    "guide_2026_wage.html": ["salary_calculator", "holiday_pay_calculator", "pto_calculator", "severance_calculator",
                             "unemployment_benefit_calculator", "parental_leave_calculator"],
    "guide_2026_tax.html": ["freelancer_tax_calculator", "salary_calculator", "acquisition_tax_calculator", "car_tax_calculator"],
}
TRIP_TOOLS = {"travel-osaka.html": ["japan_travel_calculator", "exchange_rate_calculator"],
              "travel-tokyo.html": ["tokyo_subway_ticket_calculator", "japan_tax_refund_calculator", "japan_accommodation_tax_calculator"],
              "travel-kyoto.html": ["japan_accommodation_tax_calculator", "japan_travel_calculator"],
              "travel-hiroshima.html": ["japan_accommodation_tax_calculator", "japan_tax_refund_calculator"], "travel-bali.html": ["travel_cash_amount_calculator", "exchange_rate_calculator"],
              "travel-ulleungdo.html": ["domestic_trip_cost_calculator", "driving_break_plan_calculator"],  # 11-17
              "travel-yangyang.html": ["highway_toll_calculator", "domestic_trip_cost_calculator"], "travel-jinju.html": ["ktx_refund_fee_calculator", "domestic_trip_cost_calculator"],
              "travel-wonju.html": ["ktx_refund_fee_calculator", "highway_toll_calculator"], "travel-paju.html": ["highway_toll_calculator", "driving_break_plan_calculator"],
              "travel-phuket.html": ["hotel_total_price_calculator", "exchange_rate_calculator"], "travel-pattaya.html": ["hotel_total_price_calculator", "room_split_calculator"],
              "travel-dalat.html": ["visa_free_last_day_calculator", "exchange_rate_calculator"], "travel-boracay.html": ["layover_connection_time_calculator", "exchange_rate_calculator"],
              "travel-nara.html": ["jr_pass_value_calculator", "japan_tax_refund_calculator"],  # 11-19
              "travel-jeju.html": ["fuel_economy_calculator", "camping_gear_calculator"],
              "travel-busan.html": ["fuel_economy_calculator"], "travel-sokcho.html": ["fuel_economy_calculator", "camping_gear_calculator"]}


def cross_links(p):
    """다른 섹션으로 이어지는 관련 페이지 (중복 없이 최대 6개)."""
    f, s = p["file"], p["section"]
    out = []
    add = lambda x: out.append(x) if x in PAGES and x != f and x not in out and indexable(PAGES[x]) else None
    travel_of = {v: k for k, v in REGION_TRAVEL.items()}
    if s in ("food", "gu"):
        if s == "food":
            add(p["prefix"] + ".html")
        if p["region"] in REGION_TRAVEL:
            add(REGION_TRAVEL[p["region"]])
            for t in TRIP_TOOLS.get(REGION_TRAVEL[p["region"]], []):
                add(t + ".html")
        for q in SHOP_LIVE:
            if f in [r if r.endswith(".html") else r + ".html" for r in q["post"].get("related", [])]:
                add(q["file"])
    elif s == "trip":
        rid = travel_of.get(f)
        if rid:
            for _, _, _, gus in [a for a in FOOD_AREAS if a[0] == rid]:
                for pre, _ in gus:
                    add(pre + ".html")
        for t in TRIP_TOOLS.get(f, []):
            add(t + ".html")
        for q in SHOP_LIVE:
            if kind_of(q) == "travel":
                add(q["file"])
    elif s == "tools":
        for g, calcs in GUIDE_LINKS.items():
            if f[:-5] in calcs:
                add(g)
        for t, calcs in TRIP_TOOLS.items():
            if f[:-5] in calcs:
                add(t)
        for q in SHOP_LIVE:
            if f in [r if r.endswith(".html") else r + ".html" for r in q["post"].get("related", [])]:
                add(q["file"])
    elif s == "guide":
        for c in GUIDE_LINKS.get(f, []):
            add(c + ".html")
        for g in GUIDE_LINKS:
            add(g)
    elif s == "connect":
        if kind_of(p) == "travel":
            for t in TRIP_PAGES:
                add(t[0] + ".html")
    return out[:6]


def cross_tag(q):
    if q["section"] == "connect":
        return ("여행" if kind_of(q) == "travel" else "제품"), "shop"
    return {"food": ("맛집", "food"), "gu": ("맛집", "food"), "tools": ("생활툴", ""), "trip": ("여행", "trip"),
            "guide": ("가이드", "etc"), "connect": ("추천", "shop")}.get(q["section"], ("안내", "etc"))


def cross_html(p):
    items = cross_links(p)
    if not items:
        return ""
    rows = []
    for f in items:
        q = PAGES[f]
        tag, cls = cross_tag(q)
        title = q.get("title") if q["section"] in ("connect", "trip", "guide") else q["name"] + (" 계산기" if q["section"] == "tools" and "계산" not in q["name"] else "")
        rows.append(row("/" + f, title, tag, cls, None, "", None))
    return f"""<section class="at-related at-cross" aria-label="다른 섹션에서 함께 보기">
  <div class="at-box-head"><h2>함께 보면 좋은 글</h2></div>
  <div class="at-box-body"><ul class="at-list">{"".join(rows)}</ul></div>
</section>"""


def related_html(p):
    s = p["section"]
    rows, head, more = [], "", ""
    if s == "food":
        head = f"{p['region_short']} 다른 맛집 기록"
        more = f'<a class="more" href="/food.html#r-{p["region"]}">{esc(p["region_short"])} 전체</a>'
        same = [q for q in FOOD_OK if q["region"] == p["region"] and q["file"] != p["file"] and q["prefix"] != p["prefix"]]
        if len(same) < 4:
            same += [q for q in FOOD_OK if q["prefix"] == p["prefix"] and q["file"] != p["file"]]
        if len(same) < 4:
            same += [q for q in FOOD_OK if q["region"] != p["region"] and not q["special"] and q["slug"] == p["slug"]]
        seen = []
        for q in same:
            if q["file"] not in seen:
                seen.append(q["file"])
        for f in seen[:8]:
            q = PAGES[f]
            rows.append(row("/" + q["file"], q["name"], q["region_short"], "food", q["count"] or None, "", q["date"]))
        if p["region"] in REGION_TRAVEL:
            tp = PAGES[REGION_TRAVEL[p["region"]]]
            rows.insert(0, row("/" + tp["file"], tp["name"] + " — 코스·예산·교통", "여행", "trip", None, "", tp["date"]))
    elif s == "tools":
        head = "함께 쓰는 계산기"
        more = '<a class="more" href="/tools.html">전체 계산기</a>'
        rel = CALCS.get(p["file"][:-5], {}).get("related") or []
        g = next(x for x in TOOL_GROUPS if x[0] == p["group"])[2]
        pool = [r for r in rel] + [x for x in g if x not in rel]
        pool = [x for x in pool if x + ".html" != p["file"] and x + ".html" in PAGES][:8]
        for slug in pool:
            q = PAGES[slug + ".html"]
            rows.append(row("/" + q["file"], q["name"], q["group_name"].split("·")[0], "", None, "", q["date"], is_new(q["date"])))
    elif s == "trip":
        head = "여행지 맛집 기록"
        more = '<a class="more" href="/food.html">전국 맛집</a>'
        rid = {v: k for k, v in REGION_TRAVEL.items()}.get(p["file"])
        pool = [q for q in FOOD_OK if q["region"] == rid][:8] if rid else []
        if not pool:
            pool = [PAGES[x] for x in ("japan_travel_calculator.html", "exchange_rate_calculator.html", "fuel_economy_calculator.html")]
            head = "여행 계산기"
            more = '<a class="more" href="/tools.html#g-trip">여행 도구</a>'
        for q in pool:
            rows.append(row("/" + q["file"], q["name"], q.get("region_short") or "도구", "food" if q["section"] == "food" else "", q.get("count") or None, "", q["date"]))
    elif s == "guide":
        head = "관련 계산기"
        more = '<a class="more" href="/tools.html#g-labor">노동 계산기</a>'
        slugs = ("salary_calculator", "holiday_pay_calculator", "severance_calculator", "unemployment_benefit_calculator", "freelancer_tax_calculator", "pto_calculator")
        gd = p.get("guide") or {}
        if gd and (gd.get("slug") in TRIP_GUIDE_WHEN or any(k in gd.get("title", "") for k in TRIP_GUIDE_KEYS)):
            # 2026-11-17: 여행 준비 가이드에는 노동 계산기 대신 여행 계산기를 붙인다
            head, more = "여행 계산기", '<a class="more" href="/tools.html#g-trip">여행 도구</a>'
            trip = next(x for x in TOOL_GROUPS if x[0] == "trip")[2]
            slugs = [x for x in list(gd.get("tools", [])) + trip if x + ".html" in PAGES]
            slugs = list(dict.fromkeys(slugs))[:6]
        for slug in slugs:
            q = PAGES[slug + ".html"]
            rows.append(row("/" + q["file"], q["name"], "생활툴", "", None, "", q["date"], is_new(q["date"])))
    elif s == "connect":
        k = kind_of(p)
        head = f"다른 {KINDS[k]} 글"
        more = f'<a class="more" href="/connect.html#{k}">전체 글</a>'
        for q in sorted([x for x in SHOP_LIVE if x["file"] != p["file"]], key=lambda x: kind_of(x) != k)[:6]:
            rows.append(row("/" + q["file"], card_name(q), "여행" if kind_of(q) == "travel" else "제품", "shop", None, "", q["date"], is_new(q["date"])))
        for f in p["post"].get("related", []):
            f = f if f.endswith(".html") else f + ".html"
            if f in PAGES:
                q = PAGES[f]
                rows.append(row("/" + f, q["name"] + (" 계산기" if q["section"] == "tools" else ""), "생활툴" if q["section"] == "tools" else "관련", "", None, "", q["date"]))
        if not rows:
            return ""
    else:
        return ""
    note = ""
    if s == "food":
        _d = p.get("date", BASE_DATE)
        note = (f'<p class="at-note" style="margin:0 0 .75rem"><b>조사 기준</b> {int(_d[:4])}년 {int(_d[5:7])}월 조사. '
                '가격·영업시간·휴무는 바뀔 수 있으니 방문 전 확인하세요. '
                '협찬·체험단·원고료를 받은 콘텐츠는 검증 근거에서 제외했습니다. <a href="/editorial.html" style="color:var(--at-brand)">선정 기준 보기</a></p>')
    return f"""<section class="at-related" aria-label="{esc(head)}">
  <div class="at-box-head"><h2>{esc(head)}</h2>{more}</div>
  <div class="at-box-body">{note}<ul class="at-list">{"".join(rows)}</ul></div>
</section>"""


def side_html():
    key = "".join(row("/" + PAGES[s + ".html"]["file"], PAGES[s + ".html"]["name"], None, "", None, "", None) for s in KEY_TOOLS[:8])
    shops = "".join(row("/" + q["file"], card_name(q), KINDS[kind_of(q)][:2], "shop is-trip" if kind_of(q) == "travel" else "shop", None, "", q["date"], is_new(q["date"])) for q in SHOP_LIVE[:5])
    regions = "".join(f'<a href="/food.html#r-{rid}">{esc(rshort)} <span>{region_count(rid)}</span></a>'
                      for rid, _, rshort, _ in FOOD_AREAS)
    trips_new = "".join(row("/" + sl + ".html", n, k, "trip", None, "", None) for sl, n, k in TRIP_PAGES[::-1][:5])
    # 2026-11-14 리뉴얼: 상자 수를 줄였다 — K링크 → 새 여행 코스 → 지역별 맛집 → 주요 계산기 → 추천 모음 → 사이트 숫자·방문자 → 원칙(상자 없이 글만)
    return f"""<aside class="at-side" aria-label="사이드바">
  <a class="at-side-klink" href="/klink/"><span class="ah-klink-mark">{K_MARK}</span><span class="tx"><b>K링크 여행 일정 짜기</b><span>가고 싶은 곳을 저장하면 날짜별 동선과 숙소를 추천해요</span></span></a>
  <section class="at-box is-trip"><div class="at-box-head"><p>새 여행 코스</p><a class="more" href="/travel.html">전체</a></div>
    <div class="at-box-body"><ul class="at-list is-wrap">{trips_new}</ul></div></section>
  <section class="at-box is-food"><div class="at-box-head"><p>지역별 맛집</p><a class="more" href="/food.html">전체</a></div>
    <div class="at-regions">{regions}</div></section>
  <section class="at-box is-tool"><div class="at-box-head"><p>주요 계산기</p><a class="more" href="/tools.html">전체</a></div>
    <div class="at-box-body"><ul class="at-list">{key}</ul></div></section>
  <section class="at-box is-shop"><div class="at-box-head"><p>추천 모음 새 글</p><a class="more" href="/connect.html">전체</a></div>
    <div class="at-box-body"><ul class="at-list is-wrap">{shops}</ul></div></section>
  <section class="at-box"><div class="at-stat">
    <div><b>{N_TOOLS}</b><span>생활 계산기</span></div>
    <div><b>{N_PLACES}</b><span>맛집 기록</span></div>
    <div><b>{N_GU}</b><span>수록 지역</span></div>
  </div>
</section>
  <p class="at-side-note">계산기는 계산 기준과 공식을 화면에 밝힙니다. 맛집은 광고·협찬 글을 근거에서 빼고 단점도 적습니다. <a href="/editorial.html">편집 방침 읽기</a></p>
</aside>"""


def footer_html():
    regions = "".join(f'<li><a href="/{gus[0][0]}.html">{esc(rshort)} {esc(gus[0][1])} 맛집</a></li>' for rid, _, rshort, gus in FOOD_AREAS[:5])  # 2026-11-12 대표 지시: 푸터 칸마다 5개
    groups = "".join(f'<li><a href="/tools.html#g-{gid}">{esc(gname)}</a></li>' for gid, gname, _ in TOOL_GROUPS)
    trips = "".join(f'<li><a href="/{slug}.html">{esc(name)}</a></li>' for slug, name, _ in TRIP_PAGES[::-1][:5])  # 최근 5개
    shop_links = "".join(f'<li><a href="/{q["file"]}">{esc(q["post"]["keyword"])}</a></li>' for q in SHOP_LIVE[:5])
    return f"""<footer class="at-footer"><div class="at-in">
  <div class="at-footer-brand"><a class="at-logo" href="/" aria-label="{NAME} 홈">{LOGO_IMG}</a>
    <p>어딜 가나 가볍게, 여행을 엽니다. 여행 일정 플래너 K링크와 여행 코스, 대가 없이 근거를 밝힌 맛집 기록, 여행·생활 계산기. 회원가입 없이 모든 페이지를 볼 수 있습니다.</p></div>
  <div class="at-footer-cols">
    <div><p>여행</p><ul><li><a href="/klink/">K링크 여행 일정 짜기</a></li>{trips}<li><a href="/travel.html">여행 전체</a></li></ul></div>
    <div><p>맛집</p><ul>{regions}<li><a href="/food.html">전체 지역</a></li></ul></div>
    <div><p>생활툴</p><ul>{groups}<li><a href="/tools.html">계산기 전체</a></li></ul></div>
    <div><p>가이드</p><ul><li><a href="/guide_2026_wage.html">2026 노동법 변경</a></li><li><a href="/guide_2026_tax.html">2026 세금 가이드</a></li><li><a href="/etc.html">텍스트 도구</a></li><li><a href="/search.html">검색</a></li></ul></div>
    <div><p>추천 모음</p><ul>{shop_links}<li><a href="/connect.html">추천 모음 전체</a></li></ul></div>
  </div>
  <div class="at-footer-legal">
    <nav aria-label="정책"><a href="/privacy.html">개인정보처리방침</a><a href="/terms.html">이용약관</a><a href="/about.html">사이트 소개</a><a href="/editorial.html">편집 방침</a><a href="/contact.html">문의하기</a><a href="/sitemap.html">사이트맵</a></nav>
    <small>© 2026 {NAME}. 계산 결과와 지역 정보는 참고용이며 법적 효력이 없습니다.</small>
  </div>
</div></footer>"""


# ── 추천 모음 홍보: 페이지 주제와 맞는 추천 글을 사이트 곳곳에 연결 ──
SHOP_TOPIC_BY_SLUG = {
    "electricity_bill_calculator": ["bespoke-ai-fridge-4door", "bespoke-ai-steam-ultra", "food-waste-disposer", "jbl-authentics-200"],
    "gas_bill_calculator": ["bespoke-ai-fridge-4door", "food-waste-disposer", "bespoke-ai-steam-ultra"],
    "interior_calculator": ["bespoke-ai-fridge-4door", "bespoke-ai-steam-ultra", "food-waste-disposer", "jbl-authentics-200"],
    "pyeong_calculator": ["bespoke-ai-fridge-4door", "bespoke-ai-steam-ultra", "food-waste-disposer"],
    "acquisition_tax_calculator": ["bespoke-ai-fridge-4door", "bespoke-ai-steam-ultra", "food-waste-disposer"],
    "brokerage_fee_calculator": ["bespoke-ai-fridge-4door", "bespoke-ai-steam-ultra", "food-waste-disposer"],
    "bmi_calculator": ["calf-foot-air-massager", "neck-traction", "mung-bean-cleanser", "queens-collagen-rg3"],
    "bmr_calculator": ["calf-foot-air-massager", "neck-traction", "queens-collagen-rg3"],
    "calorie_calculator": ["calf-foot-air-massager", "food-waste-disposer", "neck-traction"],
    "due_date_calculator": ["calf-foot-air-massager", "mung-bean-cleanser", "queens-collagen-rg3"],
    "age_calculator": ["queens-collagen-rg3", "prael-thermashot-ultimate", "calf-foot-air-massager"],
    "discount_calculator": ["galaxy-s26-ultra", "galaxy-tab-s12-ultra", "bespoke-ai-fridge-4door", "student-office-laptop"],
    "discount_rate_calculator": ["galaxy-s26-ultra", "galaxy-tab-s12-ultra", "bespoke-ai-steam-ultra", "student-office-laptop"],
    "percent_calculator": ["galaxy-s26-ultra", "student-office-laptop", "c-type-65w-charger"],
    "dutch_pay_calculator": ["fukuoka-3days", "danang-5days", "west-europe-3-10days"],
    "exchange_rate_calculator": ["fukuoka-3days", "danang-5days", "west-europe-3-10days"],
    "japan_travel_calculator": ["fukuoka-3days", "danang-5days", "west-europe-3-10days", "c-type-65w-charger"],
    "fuel_economy_calculator": ["fukuoka-3days", "danang-5days", "c-type-65w-charger"],
    "camping_gear_calculator": ["jbl-authentics-200", "c-type-65w-charger", "danang-5days"],
    "character_counter": ["student-office-laptop", "wireless-gaming-keyboard", "galaxy-tab-s12-ultra"],
    "spell_checker": ["student-office-laptop", "wireless-gaming-keyboard", "galaxy-tab-s12-ultra"],
    "spacing_checker": ["student-office-laptop", "wireless-gaming-keyboard", "galaxy-tab-s12-ultra"],
    "hourly_monthly_wage_calculator": ["student-office-laptop", "c-type-65w-charger", "galaxy-s26-ultra"],
    "job_fortune_teller": ["student-office-laptop", "wireless-gaming-keyboard", "c-type-65w-charger"],
    "qr_generator": ["c-type-65w-charger", "galaxy-s26-ultra", "student-office-laptop"],
    "travel-osaka.html": ["fukuoka-3days", "danang-5days", "west-europe-3-10days"],
}
SHOP_TOPIC_BY_GROUP = {
    "money": ["galaxy-s26-ultra", "bespoke-ai-fridge-4door", "galaxy-tab-s12-ultra", "student-office-laptop"],
    "labor": ["student-office-laptop", "neck-traction", "galaxy-s26-ultra", "c-type-65w-charger"],
    "life": ["food-waste-disposer", "c-type-65w-charger", "calf-foot-air-massager", "mung-bean-cleanser"],
    "trip": ["fukuoka-3days", "danang-5days", "west-europe-3-10days"],
    "text": ["student-office-laptop", "wireless-gaming-keyboard"],
}
SHOP_TOPIC_BY_SECTION = {
    "food": ["food-waste-disposer", "bespoke-ai-fridge-4door", "fukuoka-3days", "danang-5days"],
    "gu": ["food-waste-disposer", "bespoke-ai-fridge-4door", "fukuoka-3days", "danang-5days"],
    "hub-food": ["food-waste-disposer", "bespoke-ai-fridge-4door", "fukuoka-3days", "danang-5days"],
    "trip": ["fukuoka-3days", "danang-5days", "west-europe-3-10days", "c-type-65w-charger"],
    "hub-trip": ["fukuoka-3days", "danang-5days", "west-europe-3-10days", "c-type-65w-charger"],
    "hub-guide": ["student-office-laptop", "neck-traction", "galaxy-s26-ultra", "galaxy-tab-s12-ultra"],
}
# 가이드는 주제가 맞는 추천 글만 붙이고, 맞는 글이 없으면 카드를 넣지 않습니다(최신 글로 채우지 않음).
SHOP_TOPIC_BY_GUIDE = {
    "guide-annual-leave-rules": ["fukuoka-3days", "danang-5days", "west-europe-3-10days"],
}
SHOP_PROMO_SKIP = {"connect", "hub-connect", "info", "util", "home", "test"}


def shop_og(post):
    """추천 글 대표 사진으로 1200×630 공유 이미지(og.jpg)를 만듭니다. 사진이 잘리지 않게 가운데 놓고, 배경은 같은 사진을 흐리게 채웁니다."""
    cp = post.get("cta_photo") or {}
    src = cp.get("src")
    if not src or not src.startswith("/"):
        return None
    full = src.lstrip("/")
    out = os.path.join(os.path.dirname(full), "og.jpg")
    try:
        if not os.path.exists(out) or os.path.getmtime(out) < os.path.getmtime(full):
            from PIL import Image, ImageFilter
            W, H = 1200, 630
            im = Image.open(full).convert("RGB")
            sc = max(W / im.width, H / im.height)
            bg = im.resize((round(im.width * sc), round(im.height * sc)), Image.LANCZOS)
            bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H))
            bg = bg.filter(ImageFilter.GaussianBlur(28)).point(lambda v: int(v * 0.85 + 255 * 0.15))
            fs = min(W / im.width, H / im.height)
            fg = im.resize((round(im.width * fs), round(im.height * fs)), Image.LANCZOS)
            bg.paste(fg, ((W - fg.width) // 2, (H - fg.height) // 2))
            bg.save(out, "JPEG", quality=82, optimize=True, progressive=True)
        return "/" + out
    except Exception:
        return None


def shop_thumb(post):
    """추천 글 대표 사진의 작은 썸네일(가로 320px)을 만들어 주소를 돌려줍니다."""
    cp = post.get("cta_photo") or {}
    src = cp.get("src") or (post.get("images") or [("", "")])[0][0]
    if not src or not src.startswith("/"):
        return src, None
    full = src.lstrip("/")
    th = os.path.join(os.path.dirname(full), "thumb.jpg")
    try:
        if not os.path.exists(th) or os.path.getmtime(th) < os.path.getmtime(full):
            from PIL import Image
            im = Image.open(full).convert("RGB")
            w = 320
            im = im.resize((w, max(1, round(im.height * w / im.width))), Image.LANCZOS)
            im.save(th, "JPEG", quality=72, optimize=True, progressive=True)
        from PIL import Image as _I
        with _I.open(th) as im2:
            return "/" + th, im2.size
    except Exception:
        return src, None


def shop_pick(p, n=4):
    by_slug = {q["post"]["slug"]: q for q in SHOP_LIVE}
    f = p["file"]
    if p["section"] == "guide":
        return [by_slug[s] for s in SHOP_TOPIC_BY_GUIDE.get(f[:-5], []) if s in by_slug][:n]
    want = SHOP_TOPIC_BY_SLUG.get(f[:-5]) or SHOP_TOPIC_BY_SLUG.get(f)
    if not want and p["section"] == "tools":
        want = SHOP_TOPIC_BY_GROUP.get(p.get("group"))
    if not want:
        want = SHOP_TOPIC_BY_SECTION.get(p["section"], [])
    out = [by_slug[s] for s in want if s in by_slug]
    for q in SHOP_LIVE:  # 최신 글로 채움
        if len(out) >= n:
            break
        if q not in out:
            out.append(q)
    return out[:n]


def card_name(q):
    """목록·카드에 보이는 이름. 모델 번호로 시작하는 긴 제목은 posts 의 "card" 로 짧게 쓴다(글 제목은 그대로)."""
    return (q.get("post") or {}).get("card") or q["title"]


def shop_card(q, heading="h3"):
    post = q["post"]
    src, wh = shop_thumb(post)
    alt = (post.get("cta_photo") or {}).get("alt") or post["title"]
    size = f' width="{wh[0]}" height="{wh[1]}"' if wh else ""
    img = f'<img src="{esc(src)}" alt="{esc(alt)}"{size} loading="lazy" decoding="async">' if src else ""
    return (f'<li><a class="at-sp-card" href="/{q["file"]}"{track_attr("promo-" + post["slug"], post, "promo", "internal")}><span class="at-sp-img">{img}</span>'
            f'<span class="at-sp-k">{esc(KINDS[kind_of(q)])}</span><{heading} class="at-sp-t">{esc(card_name(q))}</{heading}>'
            f'<span class="at-sp-x">{esc(post["keyword"])}</span></a></li>')


def shop_promo_html(p, n=4, title="추천 모음에서 함께 보면 좋은 글"):
    if not SHOP_LIVE or p["section"] in SHOP_PROMO_SKIP or p["file"] in ("index.html", "search.html", "404.html", "connect.html",
                                                                        "privacy.html", "terms.html", "contact.html", "about.html", "editorial.html", "sitemap.html"):
        return ""
    cards = "".join(shop_card(q) for q in shop_pick(p, n))
    if not cards:
        return ""
    return (f'<section class="at-related at-shop-promo" aria-label="추천 모음">'
            f'<div class="at-box-head"><h2>{esc(title)}</h2><a class="more" href="/connect.html">추천 모음 전체</a></div>'
            f'<ul class="at-sp-grid">{cards}</ul>'
            f'</section>')


# ── 정보성 → 추천 글 문맥 링크 (2026-11-26 대표 컨펌, SEO 제안 S2) ──
# 노출 많은 계산기·가이드에서 주제가 맞는 추천 글 하나로 이어 주는 한 줄. 제목·URL은 바꾸지 않는다.
CONTEXT_LINKS = {
    "japan_travel_calculator": ("fukuoka-3days", "일본 여행 경비를 계산해 봤다면, 후쿠오카 2박 3일 코스와 비용을 정리한 글도 함께 보세요."),
    "guide-japan-travel-budget": ("fukuoka-3days", "예산을 잡았다면 후쿠오카 2박 3일 코스와 비용을 정리한 글로 일정을 비교해 보세요."),
    "exchange_rate_calculator": ("danang-5days", "해외여행 환전 금액을 정하는 중이라면, 다낭 5일 코스와 비용을 정리한 글도 참고해 보세요."),
    "heater_electricity_cost_calculator": ("navien-water-mat", "난방기 전기요금이 부담된다면, 온수매트 고르는 기준을 정리한 글도 참고해 보세요."),
    "spacing_checker": ("student-office-laptop", "과제·자기소개서를 자주 쓴다면, 인강·사무용 노트북 고르는 법을 정리한 글도 참고해 보세요."),
}


def context_link_html(p):
    item = CONTEXT_LINKS.get(p["file"][:-5])
    if not item or not SHOP_LIVE:
        return ""
    q = next((q for q in SHOP_LIVE if q["post"]["slug"] == item[0]), None)
    if not q:
        return ""
    post = q["post"]
    return (f'<p class="at-ctx-link">{esc(item[1])} '
            f'<a href="/{q["file"]}"{track_attr("ctx-" + post["slug"], post, "ctx", "internal")}>{esc(q["title"])} →</a></p>\n')


def top_block(p, board=True):
    return (f"<!-- at:top -->\n{header_html(p)}\n<div class=\"at-wrap\">\n{crumb_html(p)}\n"
            f"<div class=\"at-layout\">\n<div class=\"at-content\" id=\"at-main\" tabindex=\"-1\">\n"
            f"{board_html(p) if board else ''}\n<!-- /at:top -->")


# ── K링크 연결 (2026-11-11 대표 지시) ─────────────────────────────
# K링크(/klink/)의 지역과 어라운드툴 여행·맛집 페이지를 서로 잇는다.
# 여행 가이드(travel-<지역>.html)나 맛집 지역(FOOD_AREAS)이 늘면 다음 빌드에서 자동으로 연결된다.
TRIP_TOOL_SLUGS = next(xs for gid, _, xs in TOOL_GROUPS if gid == "trip")
TRIP_TOOL_WHEN = {"japan_travel_calculator": "jp", "fuel_economy_calculator": "kr", "camping_gear_calculator": "kr",  # K링크 준비 탭: 어느 여행에 보여 줄지
                  "overseas_travel_budget_calculator": "ov", "time_difference_calculator": "ov", "exchange_rate_calculator": "ov",
                  "tip_calculator": "ov", "volumetric_weight_calculator": "ov",
                  "excess_baggage_fee_calculator": "ov", "duty_free_limit_calculator": "ov", "overseas_card_fee_calculator": "ov",
                  "incheon_airport_parking_calculator": "ov", "roaming_esim_compare_calculator": "ov", "rental_car_total_cost_calculator": "all",
                  "currency_exchange_fee_calculator": "ov", "domestic_trip_cost_calculator": "kr",  # 11-17
                  "tokyo_subway_ticket_calculator": "jp", "japan_tax_refund_calculator": "jp",
                  "flight_delay_compensation_calculator": "ov", "ktx_refund_fee_calculator": "kr", "mileage_value_calculator": "ov", "overseas_atm_fee_calculator": "ov", "travel_cash_amount_calculator": "ov",
                  "flight_arrival_time_calculator": "ov", "airport_transport_compare_calculator": "ov", "japan_accommodation_tax_calculator": "jp", "driving_break_plan_calculator": "kr",  # 11-18
                  "passport_validity_calculator": "ov", "schengen_90_180_calculator": "ov", "visa_free_last_day_calculator": "ov", "highway_toll_calculator": "kr",
                  "layover_connection_time_calculator": "ov", "jr_pass_value_calculator": "jp", "duty_free_shop_price_compare_calculator": "ov"}  # 11-19
TRIP_GUIDE_KEYS = ("여행", "여권", "환전", "로밍", "출국", "입국", "공항", "수하물", "캠핑", "면세점", "항공")
TRIP_GUIDE_WHEN = {"japan-travel-budget": "jp", "passport-reissue": "ov", "overseas-trip-departure-checklist": "ov", "winter-camping-checklist": "kr",
                   "incheon-airport-arrival-time": "ov", "travel-insurance-coverage": "ov", "visit-japan-web": "jp", "incheon-airport-arex-limousine": "ov",
                   "international-driving-permit": "ov", "travel-advisory-levels": "ov", "flight-delay-compensation": "ov", "baggage-delay-compensation": "ov",
                   "korea-entry-meat-fruit-quarantine": "ov", "smart-entry-service": "ov", "korail-ticket-refund-fee": "kr", "us-esta-application": "ov",
                   "thailand-digital-arrival-card": "ov", "vietnam-evisa": "ov",
                   "travel-duty-free-allowance": "ov", "carry-on-liquids-rules": "ov", "lost-passport-abroad": "ov", "china-visa-free-30-days": "ov",
                   "taiwan-online-arrival-card": "ov", "philippines-etravel": "ov", "singapore-sg-arrival-card": "ov", "malaysia-mdac": "ov",
                   "uk-eta": "ov", "japan-tax-free-refund-2026": "jp"}  # 11-18  # 11-17


def travel_guides():
    """여행 준비에 쓰는 가이드 글 (제목 기준). 새 글이 올라오면 자동으로 잡힌다."""
    out = [g for g in GUIDES if any(k in (g.get("title") or g.get("name") or "") for k in TRIP_GUIDE_KEYS) and "해외직구" not in (g.get("title") or "")]
    return sorted(out, key=lambda g: g.get("date", ""), reverse=True)


KLINK_REGIONS = {  # K링크 지역 id → (지역 이름, 맛집 FOOD_AREAS 지역 id, 추가로 묶을 맛집 권역 prefix)
    "seoul": ("서울", "seoul", []), "busan": ("부산", "busan", []), "jeju": ("제주", "jeju", []),
    "gyeongju": ("경주", None, []), "gangneung": ("강릉", None, []), "jeonju": ("전주", None, []),
    "yeosu": ("여수", None, ["jeonnam-dongbu"]),
    "gunsan": ("군산", None, []), "mokpo": ("목포", None, []),  # 2026-11-20 매일 콘텐츠 새 지역
    "danyang": ("단양", None, []), "pohang": ("포항", None, []),  # 2026-11-21 매일 콘텐츠 새 지역
    "sokcho": ("속초", "gangwon", []), "daegu": ("대구", None, []),  # 2026-11-21(2차) 매일 콘텐츠 새 지역
    "chuncheon": ("춘천", None, []), "tongyeong": ("통영", None, []),  # 2026-11-25 매일 콘텐츠 새 지역
    "ulsan": ("울산", None, []), "damyang": ("담양", None, []),  # 2026-11-26 매일 콘텐츠 새 지역
    "gapyeong": ("가평", None, []), "incheon": ("인천", "incheon", []),  # 2026-11-27 매일 콘텐츠 새 지역
    "andong": ("안동", None, []), "namhae": ("남해", None, []),  # 2026-11-28 매일 콘텐츠 새 지역
    "daejeon": ("대전", "daejeon", []), "wonju": ("원주", None, []),  # 2026-11-29 매일 콘텐츠 새 지역
    "cheongju": ("청주", None, []), "paju": ("파주", None, []),  # 2026-11-30 매일 콘텐츠 새 지역
    "suncheon": ("순천", None, []), "suwon": ("수원", None, []),  # 2026-12-02 매일 콘텐츠 새 지역
    "jecheon": ("제천", None, []), "pocheon": ("포천", None, []),  # 2026-12-03 매일 콘텐츠 새 지역
    "buyeo": ("부여", None, []),  # 2026-12-04 매일 콘텐츠 새 지역
    "asan": ("아산", None, []),  # 2026-12-05 매일 콘텐츠 새 지역
    "namwon": ("남원", None, []),  # 2026-12-07 매일 콘텐츠 새 지역
    "geoje": ("거제", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "yangyang": ("양양", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "pyeongchang": ("평창", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "jeongseon": ("정선", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "taean": ("태안", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "boryeong": ("보령", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "gongju": ("공주", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "ganghwa": ("강화", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "jinju": ("진주", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "samcheok": ("삼척", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "yeongwol": ("영월", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "hadong": ("하동", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "boseong": ("보성", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "yangpyeong": ("양평", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "donghae": ("동해", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "gurye": ("구례", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "goseong": ("고성", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "inje": ("인제", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "hongcheon": ("홍천", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "gangjin": ("강진", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "haenam": ("해남", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "wando": ("완도", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "jindo": ("진도", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "gochang": ("고창", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "buan": ("부안", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "muju": ("무주", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "iksan": ("익산", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "yeongju": ("영주", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "mungyeong": ("문경", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "yeongdeok": ("영덕", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "uljin": ("울진", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "miryang": ("밀양", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "seosan": ("서산", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "yeoju": ("여주", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "icheon": ("이천", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "cheongsong": ("청송", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "ulleungdo": ("울릉도", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "sancheong": ("산청", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "hapcheon": ("합천", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "jinan": ("진안", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "gokseong": ("곡성", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "sinan": ("신안", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "gimhae": ("김해", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "geochang": ("거창", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "hamyang": ("함양", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "goryeong": ("고령", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "yeongcheon": ("영천", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "cheongdo": ("청도", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "bonghwa": ("봉화", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "yecheon": ("예천", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "sangju": ("상주", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "gimcheon": ("김천", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "uiseong": ("의성", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "goesan": ("괴산", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "chungju": ("충주", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "boeun": ("보은", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "yeongdong": ("영동", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "okcheon": ("옥천", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "nonsan": ("논산", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "seocheon": ("서천", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "yesan": ("예산", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "dangjin": ("당진", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "hongseong": ("홍성", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "wanju": ("완주", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "jeongeup": ("정읍", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "gimje": ("김제", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "imsil": ("임실", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "sunchang": ("순창", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "yeonggwang": ("영광", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "naju": ("나주", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "yeongam": ("영암", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "jangheung": ("장흥", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "goheung": ("고흥", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "gwangyang": ("광양", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "hwasun": ("화순", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "cheorwon": ("철원", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "hwacheon": ("화천", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "taebaek": ("태백", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "sacheon": ("사천", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "changnyeong": ("창녕", None, []),  # 2026-12-13 대표: 국내 지역 늘리기
    "gwangju": ("광주", "gwangju", []),  # 2026-12-24 대표 승인: 광주 지역 추가
}


def klink_index():
    """K링크에 들어 있는 지역 목록. scripts/klink/build/regions.json(K링크 데이터 빌드가 만든다)이 없으면 국내만."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "klink", "build", "regions.json")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    return [{"id": rid, "name": v[0], "cc": "kr", "country": "대한민국", "ov": False} for rid, v in KLINK_REGIONS.items()]


KLINK_INDEX = klink_index()
KLINK_OV = {r["id"]: r for r in KLINK_INDEX if r.get("ov")}  # 해외 지역 id → 정보 (travel-<id>.html과 이어진다)
K_MARK = ('<svg class="ah-klink-k" viewBox="0 0 64 64" aria-hidden="true"><g fill="none" stroke="#fff" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round">'
          '<path d="M21 12v42M21 33l25-15M21 33l26 15"/></g><g fill="#2443E8" stroke="#fff" stroke-width="3.5"><circle cx="21" cy="12" r="5"/>'
          '<circle cx="21" cy="33" r="5"/><circle cx="46" cy="18" r="5"/><circle cx="47" cy="48" r="5"/></g></svg>')


def klink_region_of(p):
    """이 페이지가 K링크의 어느 지역에 해당하는지 (없으면 None)."""
    f = p["file"]
    if f.startswith("travel-") and f[7:-5] in KLINK_OV:
        return f[7:-5]
    for rid, (_, food_rid, extra) in KLINK_REGIONS.items():
        if f == f"travel-{rid}.html":
            return rid
        if p.get("section") in ("food", "gu") and ((food_rid and p.get("region") == food_rid) or p.get("prefix") in extra):
            return rid
    return None


def klink_cta_html(p):
    rid = klink_region_of(p)
    if p["file"] == "travel.html":
        return ('<a class="at-klink" href="/klink/"><span class="at-klink-mark" aria-hidden="true">K</span><span class="at-klink-tx">'
                '<b>가고 싶은 곳만 저장하면 일정이 나와요</b><span>K링크 · 지도에서 고르면 날짜별 동선과 숙소를 짜 드려요</span></span>'
                '<span class="at-klink-go" aria-hidden="true">›</span></a>')
    if not rid:
        # 2026-11-12 여행 중심 개편: K링크에 아직 없는 여행 글·여행 계산기도 K링크로 잇는다
        if p.get("section") == "trip" or p["file"][:-5] in TRIP_TOOL_SLUGS:
            return ('<a class="at-klink" href="/klink/"><span class="at-klink-mark" aria-hidden="true">K</span><span class="at-klink-tx">'
                    '<b>여행 일정은 K링크에서 짜 보세요</b><span>K링크 · 가고 싶은 곳을 저장하면 날짜별 동선과 숙소를 추천해요</span></span>'
                    '<span class="at-klink-go" aria-hidden="true">›</span></a>')
        return ""
    name = KLINK_OV[rid]["name"] if rid in KLINK_OV else KLINK_REGIONS[rid][0]
    return (f'<a class="at-klink" href="/klink/#{rid}"><span class="at-klink-mark" aria-hidden="true">K</span><span class="at-klink-tx">'
            f'<b>{esc(name)} 일정, 지도에서 바로 짜 보기</b><span>K링크 · 이 글의 장소를 저장하면 날짜별 동선과 숙소를 추천해요</span></span>'
            f'<span class="at-klink-go" aria-hidden="true">›</span></a>')


# ── 명소 안내 (2026-11-12 대표 지시) ─────────────────────────────
# K링크에서 명소를 누르면 어라운드툴 정보가 보이게: ① spots_data.SPOTS(직접 확인해 쓴 안내)
# ② 그 지역 여행 가이드의 코스·이동·FAQ에서 이 장소가 나오는 줄(자동 추출). 둘 다 around.json 의 spots 로 내보낸다.
KLINK_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "klink", "build")
K_CAT = {"palace": "역사·문화", "food": "맛집", "skin": "피부·뷰티", "shop": "쇼핑", "cafe": "카페", "kpop": "K-POP", "night": "야경",
         "nature": "자연·바다", "fun": "테마파크·체험"}


def klink_places():
    try:
        P = json.load(open(os.path.join(KLINK_DIR, "places.json"), encoding="utf-8"))
        G = json.load(open(os.path.join(KLINK_DIR, "geo.json"), encoding="utf-8"))
    except FileNotFoundError:
        return [], {}
    zones = {d["id"]: d["n"][0] for reg in G["regions"].values() for d in reg["districts"]}
    return P, {pid: zones.get(z, "") for pid, z in G["pd"].items()}


def spot_keys(pl):
    if pl["id"] in SPOT_ALIASES:
        return SPOT_ALIASES[pl["id"]]
    n = pl["n"]["ko"]
    toks = [t.strip() for t in re.split(r"[·()\s]", n) if t.strip()]
    return list(dict.fromkeys([n] + [t for t in toks if len(t) >= 2 and t not in SPOT_GENERIC]))


def body_only(s):
    """글 내용만(2026-12-23): 자동으로 붙는 묶음과 줄바꿈 자리는 빼고 읽는다(K링크 장소 안내가 엉뚱한 글을 집지 않게)."""
    s = re.sub(r"<!-- at:auto -->.*?<!-- /at:auto -->", "", s, flags=re.S)
    s = re.sub(r'<nav\b[^>]*at-calc-next.*?</nav>|<p\b[^>]*class="at-acts".*?</p>|<a\b[^>]*class="at-mapi"[^>]*></a>', "", s, flags=re.S)
    return re.sub(r'<wbr class="b-w"\s*/?>', "", s)


_GUIDE = {}


def guide_parts(f):
    """여행 가이드 본문에서 권역 표·일정·이동 표·FAQ를 뽑는다(명소 안내 영역은 빼고)."""
    if f in _GUIDE:
        return _GUIDE[f]
    out = None
    if os.path.exists(f):
        s = re.sub(r"<!-- at:(spots|kcourse) -->.*?<!-- /at:\1 -->", "", body_only(read(f)), flags=re.S)
        a, b = s.find("<!-- /at:top -->"), s.find("<!-- at:bottom -->")
        soup = BeautifulSoup(s[a:b] if a >= 0 < b else s, "html.parser")
        tx = lambda e: re.sub(r"\s+", " ", e.get_text(" ", strip=True)) if e else ""
        out = {"areas": [], "moves": [], "days": [], "faq": []}
        for t in soup.find_all("table"):
            hs = [tx(c) for c in (t.find("thead") or t).find("tr").find_all(["th", "td"])]
            kind = "moves" if hs and "구간" in hs[0] else "areas" if hs and ("권역" in hs[0] or "지역" in hs[0]) else None
            if not kind:
                continue
            for tr in (t.find("tbody") or t).find_all("tr"):
                cells = [tx(c) for c in tr.find_all(["th", "td"])]
                if cells and cells != hs:
                    out[kind].append(cells[:3])
        for ul in soup.select("ul.days"):
            h = ul.find_previous("h3")
            plan = tx(h)
            for li in ul.find_all("li", recursive=False):
                d, t_, c = li.select_one(".dn"), li.select_one(".dt"), li.select_one(".dc")
                if c:
                    out["days"].append([plan, tx(d), tx(t_), tx(c)])
        for det in soup.find_all("details"):
            if set(det.get("class") or []) & {"b-more", "kx-more", "at-fold", "at-spot-d"}:
                continue
            q = det.find("summary")
            a_ = tx(det)[len(tx(q)):].strip() if q else ""
            if q and a_:
                out["faq"].append([tx(q), a_])
    _GUIDE[f] = out
    return out


def guide_for(pl):
    """이 장소가 그 지역 여행 가이드에서 어떻게 나오는지 (없으면 None)."""
    f = f"travel-{pl['r']}.html"
    g = guide_parts(f) if f in PAGES else None
    if not g:
        return None
    ks = spot_keys(pl)
    hit = lambda *xs: any(k in x for k in ks for x in xs)
    o = {"url": f"{SITE}/{f}", "title": PAGES[f].get("name") or PAGES[f]["title"], "keys": ks}
    area = next((r for r in g["areas"] if hit(*r[:2])), None)
    if area:
        o["area"] = area
    days = [d for d in g["days"] if hit(d[2], d[3])][:3]
    if days:
        o["days"] = days
    moves = [m for m in g["moves"] if hit(m[0])][:2]
    if moves:
        o["moves"] = moves
    faq = [q for q in g["faq"] if hit(q[0])][:2] or [q for q in g["faq"] if hit(q[1])][:1]
    if faq:
        o["faq"] = faq
    return o if len(o) > 3 else None


def spot_photo(name):
    if not name or not photo_ok(name):
        return None
    m = PHOTOS[name]
    lic = LIC_NAME.get(m.get("license"), (m.get("license") or "").upper())
    ver = f" {m['license_version']}" if m.get("license_version") and m.get("license") != "pdm" else ""
    return {"src": f"/assets/photos/{name}.jpg", "alt": m.get("alt", ""), "by": m.get("creator") or "작가 미상", "lic": lic + ver,
            "link": m.get("foreign_landing_url") or m.get("license_url")}


_BRIEF_VAL = re.compile(r"(.*?(?:\d(?:원|엔|동|위안|홍콩달러)|:\d\d|(?:HK\$|NT\$|S\$|RM|MOP) ?[\d.,]*\d))(?:·|\.\s)")


def spot_brief(v):
    """접힌 명소 카드에 보일 요금·시간 앞부분. 값이 끝나는 곳에서만 자른다.
    2026-12-23: 쉼표·가운뎃점에서 잘려 '일반 6'(6,000원), '수'(수·목 10:00~16:30)로 보이던 것 고침."""
    v = re.sub(r"\s*\([^()]*\)", "", v or "")                     # 괄호 설명은 펼친 안쪽에서 보여 준다
    v = re.split(r"\s+·\s+|,(?!\d)\s*", v)[0].strip()            # 6,000원의 쉼표, 수·목의 가운뎃점은 구분점이 아니다
    m = _BRIEF_VAL.match(v)                                       # '24,000원·소인 …'처럼 값 뒤에 이어지면 첫 값까지만
    return m.group(1) if m else v


def spot_card_html(pl, zone):
    sp = SPOTS[pl["id"]]
    ph = photo_html(sp.get("photo")) if sp.get("photo") else ""
    f = sp["facts"]
    facts = "".join(f'<div><dt>{k}</dt><dd>{esc(f[v])}</dd></div>' for k, v in
                    (("운영 시간", "hours"), ("요금", "fee"), ("머무는 시간", "stay"), ("가기 좋은 때", "when"), ("가는 법", "access")) if f.get(v))
    see = "".join(f"<li><b>{esc(a)}</b><span>{esc(b)}</span></li>" for a, b in sp.get("see", []))
    tips = "".join(f"<li>{esc(t)}</li>" for t in sp.get("tips", []))
    src = " · ".join(f'<a href="{esc(u)}" rel="nofollow noopener" target="_blank">{esc(n)}</a>' for n, u in sp.get("src", []) if "aroundtool.com" not in u)
    # 2026-12-23 대표 컨펌 T1: 이름·요금·시간만 보이고, 누르면 펼쳐진다(내용은 페이지 안에 그대로)
    brief = " · ".join(x for x in (spot_brief(f.get("fee")), spot_brief(f.get("hours"))) if x)
    return (f'<article class="at-spot" id="spot-{pl["id"]}"><details class="at-spot-d"><summary><span class="at-spot-c c-{pl["c"]}">{K_CAT.get(pl["c"], "")}</span>'
            f'<h3>{esc(pl["n"]["ko"])}</h3><small>{esc(brief)}</small></summary>{ph}<div class="at-spot-b">'
            f'<p class="at-spot-one">{esc(sp["one"])}</p>'
            f'<dl class="at-spot-facts">{facts}</dl>'
            + (f'<p class="at-spot-h">볼거리</p><ul class="at-spot-see">{see}</ul>' if see else "")
            + (f'<p class="at-spot-h">알아 두면 좋아요</p><ul class="at-spot-tips">{tips}</ul>' if tips else "")
            + f'<p class="at-spot-src">확인 {esc(sp.get("checked", ""))}{" · 출처: " + src if src else ""}</p>'
            f'<a class="at-spot-go" href="/klink/#{pl["id"]}">K링크에서 보기 <span aria-hidden="true">›</span></a></div></details></article>')


def inject_spots():
    """여행 가이드에 '명소 안내' 카드 영역을 넣는다(FAQ 바로 앞, 여러 번 돌려도 같은 결과)."""
    P, zone = klink_places()
    by_r = {}
    for pl in P:
        if pl["id"] in SPOTS and not SPOTS[pl["id"]].get("k"):   # k=1 은 K링크 전용 안내
            by_r.setdefault(pl["r"], []).append(pl)
    for r, pls in by_r.items():
        f = f"travel-{r}.html"
        if f not in PAGES or not os.path.exists(f):
            continue
        s = read(f)
        cards = "".join(spot_card_html(pl, zone.get(pl["id"], "")) for pl in pls)
        sec = (f'<!-- at:spots --><section class="b-card at-spots" id="spots"><h2 class="sec"><span class="b-ht">명소 안내</span></h2>'
               f'<p class="at-spots-lead">누르면 볼거리와 팁이 나옵니다. 운영 시간과 요금은 바뀔 수 있으니 방문 전에 확인하세요.</p>'
               f'<div class="at-spot-list">{cards}</div></section><!-- /at:spots -->')
        if "<!-- at:spots -->" in s:
            s = re.sub(r"<!-- at:spots -->.*?<!-- /at:spots -->", lambda m: sec, s, count=1, flags=re.S)
        else:
            m = re.search(r'<section class="b-card" id="b-s\d+"><h2 class="sec"><span class="b-ht">자주 묻는 질문', s)
            if not m:
                continue
            s = s[:m.start()] + sec + "\n" + s[m.start():]
        if 'href="#spots"' not in s:
            s = re.sub(r'(<li><a href="#b-s\d+">자주 묻는 질문</a></li>)', r'<li><a href="#spots">명소 안내</a></li>\1', s, count=1)
        open(f, "w", encoding="utf-8").write(s)
        _GUIDE.pop(f, None)


# ── K링크 콘텐츠 연결 (2026-11-12 대표 지시: 맛집·여행지·계산기·추천 코스가 K링크의 정보처가 되게) ──
# 새 글이 올라오면 다음 빌드에서 자동으로 잡힌다: 장소 이름이 본문에 나오는 맛집·제철 글과 여행 글, 장소가 있는 구의 맛집 기록,
# 여행 가이드 '일정(ul.days)'에 나온 장소 순서 → 추천 코스.
K_LINK_GENERIC = {"수산시장", "해수욕장", "중앙시장", "돼지국밥", "밤바다", "해산물", "케이블카", "해상케이블카", "전망대", "한옥마을", "해안도로",
                  "버스정류장", "흑돼지", "편집숍", "먹거리", "촬영지", "테마파크", "야시장", "빌리지", "리조트", "국립공원", "쇼핑몰",
                  "차이나타운", "구시가지", "빈원더스", "닭갈비",
                  "로프웨이", "워킹스트리트", "호핑투어", "보호구역", "메이지", "크리스탈"}  # 2026-11-21: 다른 도시 글에 잘못 붙던 낱말(일월담→모이와산 로프웨이, 푸켓→치앙마이 워킹스트리트, 세부→나트랑 호핑투어 등)  # 닭갈비: 홍대 닭갈비 골목이 춘천 여행 글에 잘못 붙던 것(i261113-02 표본 점검)
_PTXT = {}


def page_text(f):
    if f not in _PTXT:
        s = body_only(read(f)) if os.path.exists(f) else ""
        a, b = s.find("<!-- /at:top -->"), s.find("<!-- at:bottom -->")
        s = re.sub(r"<!-- at:(spots|kcourse) -->.*?<!-- /at:\1 -->", "", s[a:b] if a >= 0 < b else s, flags=re.S)
        _PTXT[f] = re.sub(r"\s+", " ", BeautifulSoup(s, "html.parser").get_text(" ")) if s else ""
    return _PTXT[f]


def _place_aliases():
    """scripts/klink/tools/places_master.py 의 ALIASES (2026-11-13 컨펌 i261113-02). 3글자 미만·흔한 낱말은 뺀다."""
    import importlib.util
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "klink", "tools", "places_master.py")
    try:
        spec = importlib.util.spec_from_file_location("klink_places_master", path)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        al = getattr(m, "ALIASES", {})
    except (OSError, SyntaxError):
        return {}
    return {pid: [a for a in v if len(a.replace(" ", "")) >= 3 and a not in K_LINK_GENERIC] for pid, v in al.items()}


PLACE_ALIASES = _place_aliases()


def alias_keys(pl):
    """별칭 중 link_keys 에 없는 것 (긴 것부터)."""
    base = link_keys(pl)
    names = {v[0] for v in KLINK_REGIONS.values()} | {r["name"] for r in KLINK_INDEX}
    return sorted([a for a in PLACE_ALIASES.get(pl["id"], []) if a not in base and a not in names], key=len, reverse=True)


def region_name(rid):
    return KLINK_OV[rid]["name"] if rid in KLINK_OV else KLINK_REGIONS.get(rid, (rid,))[0]


ALIAS_FALSE = ["오사카에", "신포국제시장"]
PLACE_KEY_SKIP = {"gwangju_lift": ("모노레일", "무등산"), "gwangju_tteok": ("떡갈비",)}   # 2026-12-24 다른 지역 글에 걸리는 흔한 말은 그 장소에서만 뺀다(담양 떡갈비·쿠알라룸푸르 모노레일)


def alias_hits(pl, fl, body, title):
    """별칭으로 걸린 횟수. 동명 장소 방지: 이 장소 지역 이름이 글에 나오고, 글이 다른 K링크 지역의 여행 가이드가 아닐 때만."""
    als = alias_keys(pl)
    if not als:
        return 0
    rname = region_name(pl["r"])
    if rname not in body and rname not in title:
        return 0
    if klink_region_of(PAGES[fl]) not in (None, pl["r"]):
        return 0
    for k in link_keys(pl):  # 원래 이름으로 이미 센 자리는 빼고 센다(같은 자리 두 번 세지 않게)
        body = body.replace(k, " ")
    for bad in [b for b in ALIAS_FALSE if not any(b in k for k in link_keys(pl) + als)]:  # 2026-11-27: 다른 낱말 속에 별칭이 들어 있는 경우(오사카에서 → 사카에, 신포국제시장 → 국제시장)
        body, title = body.replace(bad, " "), title.replace(bad, " ")
    n = 0
    for a in als:
        n += body.count(a) + 5 * (a in title)
        body = body.replace(a, " ")
    return n


def link_keys(pl):
    names = {v[0] for v in KLINK_REGIONS.values()} | {r["name"] for r in KLINK_INDEX}
    return [k for k in spot_keys(pl) if len(k) >= 3 and k not in K_LINK_GENERIC and k not in names and k not in PLACE_KEY_SKIP.get(pl["id"], ())]


_PREG = {}


def page_regions(fl):
    """2026-12-24 K38: 글이 어느 K링크 지역 이야기인지(주소와 제목·이름에 나온 지역). 못 정하면 빈 집합."""
    if fl not in _PREG:
        r = klink_region_of_detail(fl) or klink_region_of(PAGES[fl])
        out = {r} if r else set()
        if not out:
            key = re.sub(r"^(season|guide|travel)-|\.html$", "", fl).replace("_", "-") + "-"
            hit = [i for i in list(KLINK_REGIONS) + list(KLINK_OV) if key.startswith(i + "-")]
            out |= {max(hit, key=len)} if hit else set()
            nm = " ".join(str(PAGES[fl].get(k) or "") for k in ("title", "name", "cat"))
            out |= {i for i, v in KLINK_REGIONS.items() if re.search(r"(?<![가-힣])" + re.escape(v[0]), nm)} | {i for i, v in KLINK_OV.items() if re.search(r"(?<![가-힣])" + re.escape(v["name"]), nm)}
        _PREG[fl] = out
    return _PREG[fl]


def same_region(pl, fl):
    """장소와 같은 지역 글만 잇는다. 지역을 알 수 없는 글은 장소 이름 전체(네 글자 이상)가 나올 때만, 제철·맛집 글은 국내 장소에만."""
    rs = page_regions(fl)
    if rs:
        return pl["r"] in rs
    if pl["r"] in KLINK_OV and fl.startswith("season-"):
        return False
    nm = re.sub(r"\s+", "", pl["n"]["ko"])
    return len(nm) >= 4 and nm in re.sub(r"\s+", "", PAGES[fl].get("title", "") + page_text(fl))


def klink_links(pl, zone, gus):
    """이 장소를 다룬 어라운드툴 글: f 맛집·제철 글, t 다른 여행 글, gu 이 구의 맛집 기록."""
    ks, o = link_keys(pl), {}
    if ks or alias_keys(pl):
        food_rid = KLINK_REGIONS.get(pl["r"], (None, None))[1]
        def ranked(files, need):
            sc = []
            for fl in files:
                if not same_region(pl, fl):
                    continue
                t, body = PAGES[fl].get("title", ""), page_text(fl)
                for bad in [b for b in ALIAS_FALSE if not any(b in k for k in ks)]:  # 2026-11-27: 다른 낱말 속 이름(오사카에서 → 사카에, 신포국제시장 → 국제시장)
                    t, body = t.replace(bad, " "), body.replace(bad, " ")
                n = sum(body.count(k) for k in ks) + 5 * any(k in t for k in ks)
                n += alias_hits(pl, fl, body, t)
                if n >= need:
                    sc.append((-n, fl))
            return [fl for _, fl in sorted(sc)[:3]]
        # 맛집: 제철·시장 글은 이름이 한 번만 나와도, 지역 맛집 글은 두 번 이상(구 맛집 기록은 gu 로 따로 잇는다)
        foods = [q["file"] for q in FOOD_OK if q["region"] == "season" and KLINK_FILE_REGION.get(q["file"], pl["r"]) == pl["r"]]
        near = [q["file"] for q in FOOD_OK if food_rid and q["region"] == food_rid and q["special"] in (True, "True") and not q["prefix"].endswith("-winter")]
        o["f"] = [{"url": f"{SITE}/{fl}", "name": PAGES[fl].get("name") if PAGES[fl].get("region") != "season" else PAGES[fl].get("cat") or PAGES[fl]["title"],
                   "desc": PAGES[fl].get("detail", "")} for fl in (ranked(foods, 1) + ranked(near, 2))[:3]]
        trips = [f"{slug}.html" for slug, _, _ in TRIP_PAGES if f"{slug}.html" in PAGES and slug != f"travel-{pl['r']}"]
        trips += [fl for fl in KLINK_EXTRA_1121B + KLINK_EXTRA_1125 + KLINK_EXTRA_1126 + KLINK_EXTRA_1127 + KLINK_EXTRA_1128 + KLINK_EXTRA_1129 + KLINK_EXTRA_1130 + KLINK_EXTRA_1202 + KLINK_EXTRA_1203 + KLINK_EXTRA_1204 + KLINK_EXTRA_1205 + KLINK_EXTRA_1206 + KLINK_EXTRA_1207 + KLINK_EXTRA_1208 if fl in PAGES]  # 2026-11-21: 가이드·계산기도 K링크 '이 장소가 나오는 글'에
        trips = [fl for fl in trips if (klink_region_of_detail(fl) or klink_region_of(PAGES[fl])) in (None, pl["r"])]  # 2026-11-21(2차): 다른 K링크 지역 여행 글은 빼기(하코다테 모토마치 ↔ 고베 모토마치 상점가)
        o["t"] = [{"url": f"{SITE}/{fl}", "name": PAGES[fl].get("name") or PAGES[fl]["title"]} for fl in ranked(trips, 3)]
    z = (zone or "").split("·")[0].split(" ")[0]
    g = next((g for g in gus if g["gu"] == zone or (z and g["gu"] in (z, z + "시"))), None)
    if g:
        o["gu"] = {"gu": g["gu"], "url": g["url"], "count": g["count"], "cats": g["cats"][:4]}
    return {k: v for k, v in o.items() if v}


# 2026-12-14 (아이디어 37) 가이드 일정 낱말 → K링크 장소 id (이름이 달라 자동으로 못 잇는 것만, 같은 장소인 경우만)
KLINK_COURSE_ALIAS = {
    "yangpyeong": {"양평역 시장": "yangpyeong_market"},
    # 2026-12-25 대표 '코스가 K링크에는 없는지': 글의 코스에 적혀 있고 K링크에도 있는데 이름이 달라 빠지던 곳 (도구/course_gaps.py 로 다시 찾는다)
    "boracay": {"디몰": "br_dmall"}, "boseong": {"율포 바다": "boseong_yulpo"}, "busan": {"송정": "busan_songjeong_beach", "해변열차": "bs_blueline", "스카이캡슐": "bs_blueline", "광안리": "bs_gwangan"}, "boryeong": {"굴단지": "boryeong_cheonbuk"}, "daegu": {"앞산 전망대": "dg_apsan"},
    "jeju": {"함덕": "jj_hamdeok", "금능": "jeju_geumneung_beach"}, "jecheon": {"문화재단지": "jc_cheongpung"}, "jinju": {"남강 야경": "jinju_namgang"},
    "pattaya": {"꼬란": "pt_kohlarn"}, "seoul": {"명동": "mdfood", "한강공원 노을": "hangang"}, "taean": {"꽃지": "taean_kkotji"},
    "taebaek": {"유일사": "taebaek_taebaeksan", "천제단": "taebaek_taebaeksan"}, "muju": {"향적봉": "muju_deogyusan"}, "taipei": {"샹산": "tp_xiangshan", "예류": "tp_yehliu"},
    "tongyeong": {"루지": "ty_luge"}, "ulleungdo": {"저동": "ulleungdo_jeodong"}, "yeosu": {"시장": "ys_market"}, "hiroshima": {"미센산": "hs_misen"},
    "nagasaki": {"짬뽕": "nk_champon"}, "takamatsu": {"우동": "tm_udon"}, "kotakinabalu": {"사피": "kk_sapi"},
}


KLINK_BULK = set(json.load(open("scripts/klink/build/place_sources.json", encoding="utf-8"))) if os.path.exists("scripts/klink/build/place_sources.json") else set()


# ── 맛집 → K링크 (2026-12-24 대표 지시: 맛집들도 K링크에 들어가게) ──
# 가게는 scripts/klink/build/shops.json(tools/shops.py)에 따로 둔다. 짧은 이름(미진·안암·할매집)이 다른 글에 붙지 않게 자기 맛집 글하고만 잇고,
# 여행 글의 코스·경비·장소 수(places.json)에는 넣지 않는다.
SHOPS = json.load(open("scripts/klink/build/shops.json", encoding="utf-8")) if os.path.exists("scripts/klink/build/shops.json") else []
SHOP_BY = {(p["_"]["food"], re.sub(r"\s+", "", n)): p for p in SHOPS for n in p["_"]["names"] + [p["n"]["ko"]]}


def shop_of(name, f):
    """맛집 글 f 의 가게 이름 → K링크에 있는 가게(없으면 None). 같은 맛집 지역일 때만."""
    q = PAGES.get(f) or {}
    return SHOP_BY.get((q.get("region"), re.sub(r"\s+", "", name or ""))) if q.get("section") in ("food", "gu") else None


def klink_shops(regions):
    """around.json 의 spots 가운데 맛집: 영업시간·값·팁과 그 가게가 나오는 맛집 글."""
    where = {}
    for q in sorted(FOOD_OK, key=lambda q: (q.get("special") in (True, "True") and str(q.get("prefix", "")).endswith("-winter"), q["file"])):
        if not os.path.exists(q["file"]):
            continue
        for aid, a in re.findall(r'<article class="entry[^"]*"(?: id="([^"]*)")?[^>]*>(.*?)</article>', read(q["file"]), re.S):
            h = re.search(r"<h2[^>]*>(.*?)</h2>", a, re.S)
            p = shop_of(html.unescape(re.sub(r"<[^>]+>", "", h.group(1))), q["file"]) if h else None
            if p and q["file"] not in [x[0] for x in where.setdefault(p["id"], [])]:
                where[p["id"]].append((q["file"], aid))
    out = {}
    for p in SHOPS:
        x, W = p["_"], where.get(p["id"], [])
        when = {"lunch": "점심", "dinner": "저녁"}.get(p["meal"], "언제나" if p["c"] == "cafe" else "점심, 저녁")
        o = {"s": {"one": p["d"]["ko"], "see": [], "facts": {"hours": x["hours"], "fee": x["fee"] or "확인 필요", "stay": "약 2시간" if p["h"] > 1 else "약 1시간", "when": when, "access": p["st"] + (" (정확한 위치 확인 필요)" if p.get("lo") else "")},
                   "tips": x["tips"], "src": x["src"], "checked": x["checked"], "photo": None, "url": f"{SITE}/{W[0][0]}#{W[0][1]}" if W else None},
             "f": [{"url": f"{SITE}/{f}" + (f"#{aid}" if aid else ""), "name": PAGES[f].get("name") or PAGES[f]["title"], "desc": ""} for f, aid in W[:2]]}
        pre = next((PAGES[f].get("prefix") for f, _ in W if not str(PAGES[f].get("prefix", "")).endswith("-winter")), None)
        g = next((g for g in regions.get(p["r"], {}).get("gus", []) if g["url"].endswith(f"/{pre}.html")), None)
        if g:
            o["gu"] = {"gu": g["gu"], "url": g["url"], "count": g["count"], "cats": g["cats"][:4]}
        out[p["id"]] = {k: v for k, v in o.items() if v}
    lost = [p["n"]["ko"] for p in SHOPS if p["id"] not in where]
    if lost:
        print("K링크 맛집인데 맛집 글에서 못 찾음:", ", ".join(lost))
    return out


# 2026-12-24 K37: 글의 일정 낱말 → K링크 장소. '한시장'↔'한 시장'처럼 띄어쓰기가 다르거나 이름이 짧은 곳, 섬 투어처럼 부르는 말이 다른 곳
KLINK_FILL_ALIAS = {
    "tokyo": {"신주쿠 저녁": "tk_kabukicho"}, "fukuoka": {"텐진 쇼핑": "fk_tenjin"},
    "hongkong": {"침사추이": "hk_avenue", "야경": "hk_symphony", "몽콕": "hk_mongkok"}, "shanghai": {"티엔즈팡": "sh_tianzifang"},
    "nhatrang": {"호핑투어": "nt_hopping"}, "hanoi": {"구시가지": "hn_36"}, "hochiminh": {"카페 거리": "hc_apartment"},
    "bangkok": {"왕궁": "bk_palace", "왓포": "bk_watpho", "왓아룬": "bk_watarun", "루프톱": "bk_sky", "짜뚜짝": "bk_chatuchak"},
    "cebu": {"쇼핑": "cb_ayala"}, "guam": {"투몬": "gm_tumon_night", "남부 드라이브": "gm_umatac"},
    "bali": {"케착": "bl_kecak"}, "phuket": {"빠통": "pk_patong", "빅붓다": "pk_bigbuddha"}, "boracay": {"섬 호핑": "br_crystalcove"},
    "busan": {"광안리": "bs_gwangan", "해변열차": "bs_blueline"}, "daejeon": {"장태산": "dj_jangtae", "원도심": "daejeon_bread"},
    "kualalumpur": {"쇼핑": "kl_pavilion"}, "dalat": {"크레이지 하우스": "dl_crazyhouse", "죽림사": "dl_truclam"},
}


def klink_fill(rid, c, P):
    """2026-12-24 K37 (대표 컨펌): 글은 '3박 5일'인데 이어진 장소가 적어 당일치기로 담기던 코스를 글의 날수대로 채운다.
    글에 나온 곳은 그날 그대로 두고, 빈자리만 그날 동선에서 가까운 K링크 장소로 채운다. 글 본문은 바꾸지 않는다.
    날수 = 박 + 1. 밤에 도착하는 'N박 N+2일'(late)은 첫날을 비워 두고 마지막 날을 밤 비행 전까지 쓴다."""
    import math
    m = re.search(r"(\d+)박\s*(\d+)일", c["t"])
    if not m or c.get("auto"):
        return c
    n, late = int(m[1]) + 1, int(m[2]) > int(m[1]) + 1
    if sum(1 for d in c["days"] if d["ids"]) >= n:
        return c
    mine = [p for p in P if p["r"] == rid]
    by = {p["id"]: p for p in mine}
    days = [dict(d, ids=[i for i in d["ids"] if i in by]) for d in c["days"][:n]]
    while len(days) < n:
        days.append({"d": f"DAY {len(days) + 1}", "t": "출발", "ids": []})
    late = late and not days[0]["ids"]
    km = lambda a, b: math.hypot((a[0] - b[0]) * 111, (a[1] - b[1]) * 111 * math.cos(math.radians(a[0])))
    near = [p for p in mine if not p.get("far")] or mine
    pt = lambda p: (p["lat"], p["lng"])
    hub = pt(max(near, key=lambda p: sum(km(pt(p), pt(q)) < 3 for q in near)))
    used = {i for d in days for i in d["ids"]}
    old = {"hwacheon_trout", "sp_snowfest", "nk_chinatown_lantern"}
    def ok(p):
        return (p["id"] not in used and p["id"] not in old and p["c"] not in ("food", "cafe") and not p.get("na") and not p.get("season") and not p.get("closed")
                and p.get("h", 1) <= 2.5 and not re.search(r"일요|토요|주말", p["n"]["ko"]))
    bare = lambda s: re.sub(r"\s|[·()].*", "", s)
    for k, d in enumerate(days):
        if late and k == 0:
            continue
        last = k == n - 1
        have = [by[i] for i in d["ids"]]
        hrs = sum(p.get("h", 1) for p in have)
        want = (2 if int(m[2]) > n else 1) if last else 2 if k == 0 else 3
        if any(p.get("far") for p in have) and hrs >= 2.5 or any(p.get("h", 1) >= 4 for p in have):   # 먼 곳·하루 투어는 그대로
            want = len(have)
        at = (sum(p["lat"] for p in have) / len(have), sum(p["lng"] for p in have) / len(have)) if have else hub
        while len(d["ids"]) < want and hrs < 5:
            names = [bare(by[i]["n"]["ko"]) for i in used]
            kinds = [by[i]["c"] for i in d["ids"]]
            L = []
            for p in mine:
                x = km(at, pt(p))
                if not ok(p) or x > 12 or (last and (p.get("o") or [9])[0] > 14) or hrs + p.get("h", 1) > 6.5:
                    continue
                b = bare(p["n"]["ko"])
                if any(b[:4] == q[:4] or (len(b) > 2 and b in q) or (len(q) > 2 and q in b) for q in names):
                    continue
                L.append((x + (3 if p["id"] in KLINK_BULK else 0) + (0 if p["id"] in SPOTS else 2) + 2 * kinds.count(p["c"]), p["id"]))
            if not L:
                break
            q = by[min(L)[1]]
            d["ids"].append(q["id"]); used.add(q["id"]); hrs += q.get("h", 1)
        # 글에 나온 곳은 글의 순서 그대로, 채운 곳은 저녁에 여는 곳이면 맨 뒤, 아니면 저녁 장소 앞에
        eve = lambda i: by[i].get("best") in ("eve", "night") or (by[i].get("o") or [9])[0] >= 16 or bool(re.search(r"쇼$|댄스|밤거리|야시장|나이트|야경", by[i]["n"]["ko"]))
        own = [p["id"] for p in have]
        add = sorted([i for i in d["ids"] if i not in own], key=lambda i: (eve(i), i == "pk_bangla", (by[i].get("o") or [9])[0] if eve(i) else 0))
        cut = next((k for k, i in enumerate(own) if eve(i)), len(own))
        d["ids"] = own[:cut] + [i for i in add if not eve(i)] + own[cut:] + [i for i in add if eve(i)]
    return dict(c, days=days, n=n, **({"late": 1} if late else {}))


def klink_courses(rid, P):
    """여행 가이드의 일정(ul.days)을 K링크 장소 id 순서로 바꾼 추천 코스. 날수가 모자라면 klink_fill 로 채운다."""
    cs = klink_courses0(rid, P)
    if not cs or cs[0].get("auto"):
        return cs
    m = re.search(r"(\d+)박", cs[0]["t"])
    if m and sum(1 for d in cs[0]["days"] if d["ids"]) < int(m[1]) + 1:
        L = [c for c in klink_courses0(rid, P, True) if c["t"] == cs[0]["t"]]
        cs = [klink_fill(rid, L[0] if L else cs[0], P)] + cs[1:]
    return cs


def klink_courses0(rid, P, loose=False):
    f = f"travel-{rid}.html"
    g = guide_parts(f) if f in PAGES else None
    if not g or not g["days"]:
        return klink_auto_course(rid, P)
    mine = sorted([p for p in P if p["r"] == rid], key=lambda p: p["id"] in KLINK_BULK)   # '수족관'처럼 짧은 말은 전부터 있던 장소와 먼저 잇는다
    def match(tok):
        tok = tok.strip()
        if loose:
            b = re.sub(r"\s+", "", tok)
            for p in mine:
                nm = re.sub(r"\s+", "", p["n"]["ko"])
                if len(nm) >= 3 and (nm in b or (len(b) >= 3 and b in nm and p["c"] != "food")):
                    return p["id"]
            for k, v in KLINK_FILL_ALIAS.get(rid, {}).items():
                if k in tok:
                    return v
        core = re.sub(r"\s*(산책|야경|구경|관람|투어|출발|도착)$", "", tok)
        for p in mine:
            nm = p["n"]["ko"]
            if any(k in tok for k in link_keys(p) + [nm]) or (len(core) >= 3 and core in nm):
                return p["id"]
        # 2026-12-14 (아이디어 37): '삼악산 케이블카'처럼 낱말이 모두 장소 이름에 들어 있으면 같은 곳(낱말 2개 이상일 때만)
        ws = [w for w in re.split(r"\s+", core) if len(w) >= 2]
        if len(ws) >= 2:
            for p in mine:
                nm = p["n"]["ko"].replace(" ", "")
                if all(w in nm for w in ws):
                    return p["id"]
        for k, v in KLINK_COURSE_ALIAS.get(rid, {}).items():
            if k in tok:
                ali.add(v)
                return v
        return None
    out, cur, ali = [], None, set()   # ali: 별칭으로 이은 곳. 대표 코스를 고를 때는 세지 않는다
    for plan, dn, dt, dc in g["days"]:
        if not cur or cur["t"] != plan:
            cur = {"t": plan, "url": f"{SITE}/{f}", "days": []}
            out.append(cur)
        ids = []
        for tok in re.split(r"[→·,]", dc):
            i = match(tok)
            if i and i not in ids and not any(i in d["ids"] for d in cur["days"]):
                ids.append(i)
        cur["days"].append({"d": dn, "t": dt, "ids": ids})
    # 2026-12-23 한꺼번에 넣은 장소(place_sources.json) 때문에 글에 보이는 대표 코스가 바뀌지 않게, 코스를 고를 때는 그 전부터 있던 장소로 센다(담기는 장소에는 새 장소도 들어감)
    out = [c for c in out if sum(i not in KLINK_BULK and (i not in ali or rid in ("taebaek", "yangpyeong")) for d in c["days"] for i in d["ids"]) >= 3] or [c for c in out if sum(len(d["ids"]) for d in c["days"]) >= 3]
    return out or klink_auto_course(rid, P)


def klink_auto_course(rid, P):
    """가이드 코스가 없거나 장소와 이어지지 않는 지역용 K링크 기본 코스 (2026-12-05 대표 지시: 빈 추천 코스 채우기).
    새 글을 만들지 않고, 그 지역 장소를 거리로 묶어 하루 3~4곳씩 가까운 순서로 잇는다(근교 far 제외)."""
    import math
    if not any(p["r"] == rid for p in P):   # 해외 장소는 K링크 places.json 에 있다
        P = json.load(open("scripts/klink/build/places.json", encoding="utf-8"))
    P = [p for p in P if p["id"] not in KLINK_BULK]
    mine = [p for p in P if p["r"] == rid and not p.get("far")] or [p for p in P if p["r"] == rid]
    if len(mine) < 3:
        return []
    nd = 1 if len(mine) <= 4 else 2 if len(mine) <= 8 else 3
    pts = sorted(mine, key=lambda p: (p["lng"], p["lat"]))
    cent = [(pts[int(i * (len(pts) - 1) / max(1, nd - 1))]["lat"], pts[int(i * (len(pts) - 1) / max(1, nd - 1))]["lng"]) for i in range(nd)]
    dist = lambda a, b: math.hypot(a[0] - b[0], (a[1] - b[1]) * math.cos(math.radians(a[0])))
    for _ in range(12):
        groups = [[] for _ in range(nd)]
        for p in mine:
            groups[min(range(nd), key=lambda k: dist((p["lat"], p["lng"]), cent[k]))].append(p)
        cent = [(sum(q["lat"] for q in g) / len(g), sum(q["lng"] for q in g) / len(g)) if g else cent[k] for k, g in enumerate(groups)]
    groups = [g for g in groups if g]
    days = []
    for g in sorted(groups, key=lambda g: -len(g)):
        order, rest = [], sorted(g, key=lambda q: (q.get("best") != "am", -q["lat"]))
        cur = rest.pop(0); order.append(cur)
        while rest:
            cur = min(rest, key=lambda q: dist((cur["lat"], cur["lng"]), (q["lat"], q["lng"]))); rest.remove(cur); order.append(cur)
        night = [q for q in order if q.get("best") in ("eve", "night")]
        order = [q for q in order if q not in night] + night   # 노을·야경 장소는 그날 마지막으로
        days.append(order[:5])
    trip = f"travel-{rid}.html"
    return [{"t": f"K링크 기본 코스 · {len(days)}일 — 가까운 곳끼리 묶은 자동 동선", "url": f"{SITE}/{trip}" if trip in PAGES else None, "auto": True,
             "days": [{"d": f"DAY {i + 1}", "t": "가까운 곳끼리", "ids": [q["id"] for q in d]} for i, d in enumerate(days)]}]


# 2026-12-14 (아이디어 16) 장소 id → scripts/photos.json 사진 이름 (위키미디어 공용 무료 사진, 사람 얼굴 위주 사진 제외, 직접 보고 고름)
PLACE_PHOTOS = json.load(open("scripts/klink/place_photos.json", encoding="utf-8")) if os.path.exists("scripts/klink/place_photos.json") else {}


def klink_spots(regions=None):
    """around.json 의 spots: 장소 id → {s: 어라운드툴 명소 안내, g: 가이드에서 나온 줄, f/t/gu: 이 장소를 다룬 글}. 안내가 없는 곳은 spots_todo.json 에 남긴다."""
    P, zone = klink_places()
    out, todo = {}, {}
    for pl in P:
        o = klink_links(pl, zone.get(pl["id"], ""), (regions or {}).get(pl["r"], {}).get("gus", []))
        if pl["id"] in SPOTS:
            sp = dict(SPOTS[pl["id"]])
            sp["photo"] = spot_photo(sp.get("photo"))
            f = f"travel-{pl['r']}.html"
            only = sp.pop("k", None)   # K링크 전용 안내는 이어지는 여행 글이 없다
            sp["url"] = f"{SITE}/{f}#spot-{pl['id']}" if f in PAGES and not only else None
            sp["src"] = [list(x) for x in sp.get("src", [])]
            sp["see"] = [list(x) for x in sp.get("see", [])]
            o["s"] = sp
        g = guide_for(pl)
        if g:
            o["g"] = g
        if not (o.get("s") or {}).get("photo") and PLACE_PHOTOS.get(pl["id"]):   # 2026-12-14 (아이디어 16) 사진 없는 장소(명소 안내가 없어도)에 대표 사진
            ph = spot_photo(PLACE_PHOTOS[pl["id"]])
            if ph:
                o.setdefault("s", {})["photo"] = ph
        if o:
            out[pl["id"]] = o
        if pl["id"] not in SPOTS:
            todo.setdefault(pl["r"], []).append({"id": pl["id"], "name": pl["n"]["ko"], "guide": bool(g)})
    if P:
        with open(os.path.join(KLINK_DIR, "spots_todo.json"), "w", encoding="utf-8") as fh:
            json.dump({"done": len(SPOTS), "todo": sum(len(v) for v in todo.values()), "regions": todo}, fh, ensure_ascii=False, indent=1)
        # 글이 하나도 연결되지 않은 장소(맛집·제철 f, 다른 여행 글 t, 구 맛집 기록 gu 모두 없음) → 다음 콘텐츠 안건 근거 (i261113-02)
        gaps, linked = {}, 0
        for pl in P:
            o = out.get(pl["id"], {})
            if any(o.get(k) for k in ("f", "t", "gu")):
                linked += 1
            else:
                gaps.setdefault(pl["r"], []).append({"id": pl["id"], "name": pl["n"]["ko"], "keys": link_keys(pl) + alias_keys(pl)})
        with open(os.path.join(KLINK_DIR, "link_gaps.json"), "w", encoding="utf-8") as fh:
            json.dump({"date": (__import__("datetime").datetime.now(__import__("datetime").timezone.utc) + __import__("datetime").timedelta(hours=9)).strftime("%Y-%m-%d"), "places": len(P), "linked": linked, "gaps": len(P) - linked,
                       "note": "글이 연결되지 않은 장소. 이 장소 이름(keys 중 하나)이 본문에 나오는 맛집·제철 글이나 다른 여행 글(3번 이상 또는 제목)을 쓰면 다음 빌드에서 자동 연결",
                       "regions": gaps}, fh, ensure_ascii=False, indent=1)
    return out


def build_klink_data():
    """K링크가 읽는 연결 데이터(/klink/around.json)."""
    def page(f):
        q = PAGES[f]
        return {"url": f"{SITE}/{f}", "name": q["name"], "title": q.get("title") or q["name"], "desc": q.get("desc", "")}
    def gu_entry(pre, gu, rshort):
        cats = [{"cat": q["cat"], "url": f"{SITE}/{q['file']}", "count": q["count"]} for q in FOOD
                if q.get("prefix") == pre and not q.get("research") and q.get("count")]
        return {"gu": gu, "area": rshort, "url": f"{SITE}/{pre}.html", "count": gu_count(pre), "cats": cats}
    regions = {}
    for rid, (name, food_rid, extra) in KLINK_REGIONS.items():
        r = {"name": name, "trip": None, "food": None, "gus": []}
        if f"travel-{rid}.html" in PAGES:
            r["trip"] = page(f"travel-{rid}.html")
        for frid, _, rshort, gus in FOOD_AREAS:
            for pre, gu in gus:
                if (frid == food_rid or pre in extra) and gu_count(pre):
                    r["gus"].append(gu_entry(pre, gu, rshort))
        if food_rid and r["gus"]:
            r["food"] = {"url": f"{SITE}/food.html#r-{food_rid}", "count": region_count(food_rid)}
        elif r["gus"]:
            r["food"] = {"url": r["gus"][0]["url"], "count": sum(g["count"] for g in r["gus"])}
        regions[rid] = r
    for rid, info in KLINK_OV.items():  # 해외: 여행 가이드만 잇는다 (맛집 기록은 국내만 있음)
        f = f"travel-{rid}.html"
        regions[rid] = {"name": info["name"], "trip": page(f) if f in PAGES else None, "food": None, "gus": []}
    linked = {f"travel-{rid}" for rid in list(KLINK_REGIONS) + list(KLINK_OV)}
    more = [{"url": f"{SITE}/{slug}.html", "name": name} for slug, name, kind in TRIP_PAGES[::-1] if kind != "해외" and slug not in linked]
    # 여행 준비: 계산기·가이드가 K링크의 '준비' 탭에 정보를 댄다
    def tool(slug, when="all"):
        q = PAGES[slug + ".html"]
        return {"url": f"{SITE}/{slug}.html", "name": q["name"], "desc": q.get("desc", ""), "when": when}
    prep_tools = [tool(sl, TRIP_TOOL_WHEN.get(sl, "all")) for sl in TRIP_TOOL_SLUGS if sl + ".html" in PAGES]
    prep_guides = [{"url": f"{SITE}/guide-{g['slug']}.html", "name": PAGES["guide-" + g["slug"] + ".html"]["name"], "when": TRIP_GUIDE_WHEN.get(g["slug"], "all")}
                   for g in travel_guides()]
    data = {"site": SITE, "name": NAME, "travel": f"{SITE}/travel.html", "food": f"{SITE}/food.html",
            "counts": {"places": N_PLACES, "gu": N_GU, "trips": len(TRIP_PAGES)}, "regions": regions, "moreTrips": more,
            "prep": {"tools": prep_tools, "guides": prep_guides}, "spots": {**klink_spots(regions), **klink_shops(regions)}}
    P, _ = klink_places()
    for rid, r in regions.items():
        r["courses"] = klink_courses(rid, P)
    os.makedirs("klink", exist_ok=True)
    with open("klink/around.json", "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, separators=(",", ":"))
    # 2026-12-13 K링크 가볍게: 페이지가 읽는 가벼운 사본(명소 안내는 지역별 spots 파일로, 여기엔 대표 사진만)
    lite = dict(data, spots={k: {"s": {"photo": v["s"]["photo"]}} for k, v in data["spots"].items() if (v.get("s") or {}).get("photo")})
    with open("klink/around-lite.json", "w", encoding="utf-8") as fh:
        json.dump(lite, fh, ensure_ascii=False, separators=(",", ":"))


KLINK_FILE_REGION = {  # 2026-11-28: 파일명으로 지역을 알 수 없는 가이드·제철 글의 K링크 지역 (다른 지역 동명 장소 오연결 막기)
    "guide-yokohama-from-tokyo.html": "yokohama", "guide-sapporo-winter-weather.html": "sapporo",
    "season-andong-food.html": "andong", "season-namhae-food.html": "namhae", "season-damyang-noodle-street.html": "damyang",
    # 2026-11-29
    "season-daejeon-food.html": "daejeon", "season-jeju-heukdwaeji.html": "jeju", "season-eonyang-bulgogi.html": "ulsan",
    "guide-zhangjiajie-weather-prep.html": "zhangjiajie", "guide-hanoi-airport-to-city.html": "hanoi",
    "nami_island_ticket_family_calculator.html": "gapyeong", "namhae_trip_budget_calculator.html": "namhae", "hkd_hongkong_budget_calculator.html": "hongkong",
    # 2026-11-30
    "season-cheongju-food.html": "cheongju", "season-wonju-food.html": "wonju",
    "guide-manila-airport-to-city.html": "manila", "guide-nagoya-airport-to-city.html": "nagoya",
    "andong_trip_budget_calculator.html": "andong", "sogeumsan_ticket_family_calculator.html": "wonju", "myr_kualalumpur_budget_calculator.html": "kualalumpur",
    # 2026-12-02
    "season-suncheon-food.html": "suncheon", "season-suwon-food.html": "suwon", "season-gunsan-isungdang.html": "gunsan",
    "guide-yufuin-from-fukuoka.html": "yufuin", "guide-guam-rental-car.html": "guam",
    "gapyeong_ticket_combo_calculator.html": "gapyeong", "chuncheon_skywalk_cable_ticket_calculator.html": "chuncheon", "sgd_singapore_budget_calculator.html": "singapore",
    "gunsan_trip_budget_calculator.html": "gunsan",  # 2026-12-03: 제천 의림지 역사박물관에 잘못 붙던 것 수정
    # 2026-12-08
    "guide-busan-shimonoseki-ferry.html": "shimonoseki", "travel-takayama-old-town.html": "takayama", "season-asan-food.html": "asan",
    # 2026-12-07
    "season-namwon-chueotang.html": "namwon", "travel-pocheon-art-valley.html": "pocheon", "beppu_jigoku_fee_calculator.html": "beppu",
    # 2026-12-06
    "season-buyeo-food.html": "buyeo", "travel-miyazaki.html": "miyazaki",
    # 2026-12-05
    "travel-asan-onyang-oncheon.html": "asan", "travel-takamatsu-udon.html": "takamatsu", "macau_pataca_budget_calculator.html": "macau",
    # 2026-12-04
    "guide-miyakojima-rental-car.html": "miyakojima", "cny_beijing_budget_calculator.html": "beijing",
    "travel-buyeo-baekje-land.html": "buyeo", "travel-takayama-shirakawago.html": "takayama", "travel-yufuin-food.html": "yufuin",
    # 2026-12-03
    "season-jecheon-food.html": "jecheon", "season-pocheon-food.html": "pocheon", "season-paju-food.html": "paju",
    "guide-sapa-from-hanoi.html": "sapa", "guide-kanazawa-from-tokyo.html": "kanazawa",
    "damyang_ticket_family_calculator.html": "damyang", "paju_gondola_ticket_calculator.html": "paju", "php_manila_budget_calculator.html": "manila",
}


def klink_region_of_detail(f):
    """travel-<지역>-<세부>.html 세부 글의 지역 (파일명 앞부분이 K링크 지역 id와 맞을 때, 가장 긴 id 우선). 없으면 None (2026-11-20 컨펌 i261120-01)."""
    if f in KLINK_FILE_REGION:
        return KLINK_FILE_REGION[f]
    if not f.startswith("travel-"):
        return None
    key = f[7:-5]
    ids = set(KLINK_OV) | set(KLINK_REGIONS)
    hits = [r for r in ids if key.startswith(r + "-")]
    return max(hits, key=len) if hits else None


def inject_klink_course():
    """여행 가이드 '일정별 추천'(ul.days) 아래 주요 버튼 1개: K링크에서 이 코스 담기 (2026-11-13 컨펌 i261113-01).
    가이드 일정이 K링크 추천 코스로 잡히면 /klink/#course-<지역>-0(첫 코스를 바로 담음), 코스가 없으면 그 지역(#<지역>).
    K링크에 없는 도시의 글에는 두지 않는다.
    클릭은 GA4 이벤트 klink_from_travel(assets/site.js)로 잰다. 여러 번 돌려도 같은 결과."""
    P, _ = klink_places()
    n = 0
    for f, p in PAGES.items():
        if not f.startswith("travel-") or not os.path.exists(f):
            continue
        s = read(f)
        s0 = s
        s = re.sub(r"<!-- at:kcourse -->.*?<!-- /at:kcourse -->", "", s, flags=re.S)
        i = s.find('<ul class="days"')
        det = None   # 2026-12-23 R4: 세부 글은 요약 상자 아래 코스 상자(inject_klink_preview)와 글 끝 이어서 보기가 맡는다
        if i < 0 and det:
            end = s.find("<!-- at:bottom -->")
        elif i < 0:
            if s != s0:
                open(f, "w", encoding="utf-8").write(s)
            continue
        else:
            end = s.find("</section>", i)
        if end < 0:
            continue
        rid = klink_region_of(p) or det or klink_region_of_detail(f)
        cs = [c for c in (klink_courses(rid, P) if rid else []) if not c.get("auto")]   # K링크 자동 코스는 가이드 버튼에 쓰지 않는다(가이드 코스와 다름)
        if cs:
            href, sub = f"/klink/#course-{rid}-0", f"「{cs[0]['t']}」 코스를 지도에 담아 날짜별 동선으로 봐요"
            label = "이 코스 담기"
        elif rid:
            name = KLINK_OV[rid]["name"] if rid in KLINK_OV else KLINK_REGIONS[rid][0]
            href, sub, label = f"/klink/#{rid}", f"{name} 장소를 지도에서 골라 날짜별 동선으로 짜요", "K링크에서 이 일정 짜기"
        else:  # K링크에 아직 없는 도시: 지도에서 짤 수 없으니 주요 버튼을 두지 않는다(글 끝 K링크 상자만)
            if s != s0:
                open(f, "w", encoding="utf-8").write(s)
            continue
        slug = f[:-5]
        btn = (f'<!-- at:kcourse --><div class="at-kcourse"><a class="at-kcourse-btn" href="{href}" data-klink-from="{slug}" '
               f'data-klink-kind="{"course" if cs else "region"}">{esc(label)} <span aria-hidden="true">›</span></a>'
               f'<p class="at-kcourse-sub">{esc(sub)}</p></div><!-- /at:kcourse -->')
        s = s[:end] + btn + s[end:]
        if s != s0:
            open(f, "w", encoding="utf-8").write(s)
        _GUIDE.pop(f, None)
        _PTXT.pop(f, None)
        n += 1
    return n


_KEV = None


def klink_event_line(rid, slug):
    """2026-12-24 R6 (대표 컨펌): 그 지역에 넉 달 안에 열리는 행사(날짜 확정)를 코스 상자 끝에 한 줄로. 끝나면 다음 빌드에서 빠지고, 그 전에도 화면에서 숨는다(site.js data-end)."""
    global _KEV
    import datetime as dt
    if _KEV is None:
        f = "scripts/klink/build/events.json"
        _KEV = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else []
    now = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=9)).date()
    L = [e for e in _KEV if e["r"] == rid and not e["ev"].get("kp") and e["ev"].get("s") and e["ev"]["e"] >= now.isoformat() and e["ev"]["s"] <= (now + dt.timedelta(days=120)).isoformat()]
    out = ""
    for e in sorted(L, key=lambda e: e["ev"]["s"])[:2]:
        a, b = (dt.date.fromisoformat(e["ev"][k]) for k in ("s", "e"))
        when = f"{a.month}월 {a.day}일" + ("" if a == b else f"~{b.day}일" if a.month == b.month else f"~{b.month}월 {b.day}일")
        out += f'<a class="kx-ev" href="/klink/#{e["id"]}" data-end="{e["ev"]["e"]}" data-klink-from="{slug}" data-klink-kind="event"><b>{esc(e["n"]["ko"])}</b> <span>{when}</span></a>'
    return out


# 2026-12-27 업무판 F35(대표 컨펌): 방문 많은 여행 글 10개로 시험 — 하루 코스에 작은 동선 그림과 '시간·요금 확인' 표시. 2주 뒤 넓힐지 여쭙는다
COURSE_MAP = {"travel-yeosu.html", "travel-danang.html", "travel-okinawa.html", "travel-nhatrang.html", "travel-singapore.html", "travel-gyeongju.html", "travel-fukuoka.html", "travel-tokyo.html", "travel-muju.html", "travel-taebaek.html"}
_CKJ = None


def course_check(c, late, PBY):
    """(날짜별 줄, 동선 그림, 확인 한 줄). 확인 기준은 K링크와 같다(klink/tools/checked.py). 그림은 좌표로만 그린 약도라 축척이 없다."""
    global _CKJ
    if _CKJ is None:
        sys.path.insert(0, os.path.join("scripts", "klink", "tools")); import checked
        _CKJ = checked.judge(".", os.path.join("scripts", "klink"))[0]
    days = [[PBY[i] for i in d.get("ids", []) if i in PBY] for d in c["days"]]; days = [d for d in days if d]
    pts = [x for d in days for x in d]; good = {x["id"]: _CKJ(x["id"]) for x in pts}
    n, k = len(good), sum(good.values())
    la, lo = [x["lat"] for x in pts], [x["lng"] for x in pts]; f = math.cos(math.radians(sum(la) / len(la)))
    w, h = max((max(lo) - min(lo)) * f, 1e-4), max(max(la) - min(la), 1e-4); sc = min(300 / w, 130 / h)
    ox, oy = (340 - w * sc) / 2, (170 - h * sc) / 2
    xy = lambda x: ((x["lng"] - min(lo)) * f * sc + ox, (max(la) - x["lat"]) * sc + oy)
    col = ["#1D4ED8", "#FF5500", "#0D1B3E", "#6B8AE8"]; g = ""; used = []; num = 0; rows = ""
    for i, d in enumerate(days):
        c_ = col[i % 4]; P_ = []
        for x in d:                                              # 겹치는 점은 조금 비켜 그린다
            a, b = xy(x)
            for _ in range(12):
                q = next((u for u in used if abs(u[0] - a) < 22 and abs(u[1] - b) < 22), None)
                if not q: break
                a += 12 if a >= q[0] else -12; b += 9 if b >= q[1] else -9
            a, b = min(max(a, 14), 326), min(max(b, 14), 156); used.append((a, b)); P_.append((a, b))
        if len(P_) > 1: g += f'<polyline points="{" ".join(f"{a:.0f},{b:.0f}" for a, b in P_)}" fill="none" stroke="{c_}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" opacity=".45"/>'
        li = []
        for x, (a, b) in zip(d, P_):
            num += 1; g += f'<circle cx="{a:.0f}" cy="{b:.0f}" r="11" fill="{c_}"/><text x="{a:.0f}" y="{b + 4.5:.0f}" text-anchor="middle" font-size="13" font-weight="700" fill="#fff">{num}</text>'
            li.append(f'<span class="kx-s" data-p="{x["id"]}"><i style="background:{c_}">{num}</i>{esc(x["n"]["ko"])}' + ('<em title="시간·요금 확인함">✓</em>' if good[x["id"]] else "") + "</span>")
        rows += f'<li><b>{i + 1 + (1 if late else 0)}일</b><span class="kx-ss">{"".join(li)}</span></li>'
    svg = f'<svg class="kx-map" viewBox="0 0 340 170" role="img" aria-label="코스 동선 약도">{g}</svg><p class="kx-mn">번호 순서를 곧게 이은 약도예요. 실제 길과 달라요.</p>' if num > 1 else ""
    ok = f'<p class="kx-ok">✓ {n}곳 모두 시간·요금 확인</p>' if k == n else f'<p class="kx-ok">✓ {n}곳 중 {k}곳 시간·요금 확인 · 나머지는 가기 전에 확인하세요</p>' if k else ""
    return rows, svg, ok


def course_embed(rid, name, term, svg, rows, ok, slug):
    """2026-12-27 업무판 R28: 블로그에 붙이는 코스 카드(embed/course-<지역>.html, 검색 제외)와 코드 상자"""
    t = f"{name} {term} 코스"; u = url_of(slug + ".html")
    write(f"embed/course-{rid}.html", f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(t)} | {NAME}</title>
<meta name="robots" content="noindex, follow">
<link rel="canonical" href="{u}">
<link rel="stylesheet" href="/assets/site.css?v={CSS_V}">
<style>html body{{background:#fff!important;margin:0;padding:8px}}</style>
</head>
<body class="b"><section class="b-card kx" style="margin:0"><p class="kx-h">{esc(t)}</p>{svg}<ol class="kx-l">{rows}</ol>{ok}<a class="kx-btn" href="{SITE}/klink/?utm_source=embed&amp;utm_campaign=course-{rid}#course-{rid}-0" target="_blank" rel="noopener">이 코스 담기</a><a class="kx-btn2" href="{u}?utm_source=embed&amp;utm_campaign=course-{rid}" target="_blank" rel="noopener">{NAME}에서 자세히 보기 ›</a></section></body>
</html>
""")
    n = rows.count("kx-s\"")
    code = f'<iframe src="{SITE}/embed/course-{rid}.html" title="{t}" width="100%" height="{430 + 34 * n + 20 * rows.count("<li>")}" style="border:0;max-width:640px" loading="lazy"></iframe>\n<p style="font-size:14px">출처: <a href="{u}">{NAME} {t}</a></p>'
    return (f'<details class="at-fold at-embed-f"><summary>내 블로그에 이 코스 넣기</summary><p>코드를 복사해 HTML 편집 화면에 붙여 넣으세요. 네이버 블로그는 코드를 막아 두어 링크로 공유하는 편이 좋습니다.</p>'
            f'<div class="at-embed"><textarea id="embed-code" readonly rows="4" aria-label="퍼가기 코드">{esc(code)}</textarea><button type="button" class="at-copy" data-copy="embed-code">코드 복사</button></div></details>')


def inject_klink_preview():
    """2026-12-17 대표 지시(샘플 확인 후 '적용해'): 지역 여행 글 요약 상자 아래 'K링크로 본 코스·예상 경비' 상자.
    K링크 추천 코스(첫 코스, #course-<지역>-0 과 같음)를 날짜별로 보이고, 국내는 입장료(places.json cost)와
    식사(하루 2끼 또는 그날 맛집 수, 한 끼 기본 12,000원 = K링크 기본값)로 1인 예상 경비를 낸다. 해외는 금액 없이 코스만.
    교통·숙박은 K링크에서. 제목·URL·기존 본문은 그대로. 여러 번 돌려도 같은 결과."""
    P, _ = klink_places()
    PBY = {x["id"]: x for x in P}
    n = 0
    for f in list(PAGES):
        if not f.startswith("travel-") or not os.path.exists(f):
            continue
        s = read(f); s0 = s
        s = re.sub(r"<!-- at:(way|kprev) -->.*?<!-- /at:\1 -->\n?", "", s, flags=re.S)      # at:way(이동 시간표)는 맨 뒤에 다시 넣는다
        rid = f[len("travel-"):-5]
        mini = rid not in KLINK_REGIONS and rid not in KLINK_OV      # 2026-12-23 R4: 세부 글(도톤보리·감천문화마을 …)도 같은 모양으로
        if mini:
            rid = klink_region_of(PAGES[f]) or klink_region_of_detail(f)
        cs = [c for c in (klink_courses(rid, P) if rid else []) if not c.get("auto")]
        if not cs:
            if s != s0: open(f, "w", encoding="utf-8").write(s)
            continue
        c = cs[0]; ov = rid in KLINK_OV
        name = KLINK_OV[rid]["name"] if ov else KLINK_REGIONS[rid][0]
        def hrs(h):
            if not h: return ""
            m = int(round(h * 60)); return f"약 {m // 60}시간" + (f" {m % 60}분" if m % 60 else "") if m >= 60 else f"약 {m}분"
        days_html, ticket, meals, meal_cost, line, unk = [], 0, 0, 0, [], []
        for dk, d in enumerate(c["days"]):
            items, foods = [], []
            for pid in d.get("ids", []):
                pl = PBY.get(pid)
                if not pl: continue
                meta = [x for x in [hrs(pl.get("h"))] if x]
                if pl["c"] == "food":
                    foods.append(pl)
                elif pl.get("cost") and not ov:
                    ticket += pl["cost"]; meta.append(f"약 {pl['cost']:,}원")
                elif pl.get("est") and not pl.get("fee") and pl["c"] in ("fun", "palace", "nature", "night") and not ov:      # 2026-12-23: 요금을 아직 확인 못 한 곳은 0원처럼 보이지 않게
                    unk.append(pl["n"]["ko"]); meta.append("요금 확인 필요")
                items.append(f'<li>{esc(pl["n"]["ko"])} <span>{esc(" · ".join(meta))}</span></li>')
            if not items: continue
            line.append((dk + 1 if c.get("late") else len(line) + 1, [PBY[i]["n"]["ko"] for i in d.get("ids", []) if i in PBY]))
            k = max(2, len(foods)); meals += k
            meal_cost += sum(x.get("cost") or 12000 for x in foods) + 12000 * (k - len(foods))
            days_html.append(f'<div class="kx-day"><p class="kx-d">{esc(d.get("d", ""))}{" · " + esc(d["t"]) if d.get("t") else ""}</p><ol>{"".join(items)}</ol></div>')
        if not days_html:
            if s != s0: open(f, "w", encoding="utf-8").write(s)
            continue
        if ov:
            cost = ('<div class="kx-cost"><p class="kx-note" style="margin:0">해외 일정은 K링크에서 입장료·식비·교통·숙박을 항목으로 정리하고, 금액은 직접 넣어 계산해요.</p></div>')
        else:
            tot = ticket + meal_cost
            man = f"약 {tot // 10000}만" + (f" {tot % 10000 // 1000}천" if tot % 10000 >= 1000 else "") + " 원" if tot >= 10000 else f"약 {tot:,}원"
            exc = "교통·숙박, 요금 확인이 필요한 곳" if unk else "교통·숙박"
            tk = (f"약 {ticket:,}원" if ticket else "무료" if not unk else "곳마다 확인") if not (ticket and unk) else f"약 {ticket:,}원 (확인된 곳만)"
            cost = (f'<div class="kx-cost"><div class="kx-row"><span>입장료·이용료</span><span>{tk}</span></div>'
                    f'<div class="kx-row"><span>식사 {meals}끼 (한 끼 약 1.2만 원)</span><span>약 {meal_cost:,}원</span></div>'
                    '<div class="kx-row"><span>교통 · 숙박</span><span>출발지·숙소에 따라 K링크에서</span></div>'
                    f'<div class="kx-tot"><span>1인 예상<small style="display:block;font-weight:600;font-size:12px;color:#7a8394">{exc} 제외</small></span><b>{man}</b></div>'
                    '<p class="kx-note">예상값이라 실제와 다를 수 있어요. 요금은 바뀔 수 있으니 떠나기 전에 다시 확인해 주세요.</p></div>')
        slug = f[:-5]
        # 2026-12-23 R4: 날짜별 한 줄 → 담기 버튼이 바로 보이게. 시간·요금은 접어 둔다
        rows = ("<li><b>1일</b><span>밤 도착</span></li>" if c.get("late") else "") + "".join(f'<li><b>{k}일</b><span>{esc(" → ".join(x))}</span></li>' for k, x in line)
        term = c["t"].split(" — ")[0]
        btn = f'<a class="kx-btn" href="/klink/#course-{rid}-0" data-klink-from="{slug}" data-klink-kind="{"detail" if mini else "preview"}">이 코스 담기</a>'
        if mini:
            here = next((PBY[i]["n"]["ko"] for d in c["days"] for i in d.get("ids", []) if i in PBY and PBY[i]["n"]["ko"].replace(" ", "") in (PAGES[f]["name"] + PAGES[f]["title"]).replace(" ", "")), None)
            head = f"{here}{'이' if (ord(here[-1]) - 0xAC00) % 28 else '가'} 들어간 {name} {term} 코스" if here and "가" <= here[-1] <= "힣" else f"{name} {term} 코스에 함께 담기"
            blk = (f'<!-- at:kprev --><section class="b-card kx" id="b-klink" aria-label="K링크 코스"><p class="kx-h">{esc(head)}</p><ol class="kx-l">{rows}</ol>{btn}</section><!-- /at:kprev -->\n')
        else:
            short = "" if ov else (f'<div class="kx-sum" data-one="{tot}"><span><span class="kx-w">1인</span> 예상 <b>{man}</b></span>'      # 2026-12-23 F12: 인원을 누르면 금액이 바뀐다(입장료·식사는 1인 값이라 그대로 곱한다)
                                          '<span class="kx-p" role="group" aria-label="인원"><button type="button" aria-pressed="true" data-n="1">1명</button><button type="button" aria-pressed="false" data-n="2">2명</button><button type="button" aria-pressed="false" data-n="4">4명</button></span>'
                                          f'<small>{exc} 제외 · 예상값이라 실제와 다를 수 있어요</small></div>')
            cost = "" if ov else cost.replace('<p class="kx-note">예상값이라 실제와 다를 수 있어요. 요금은', '<p class="kx-note">요금은')
            mp = okl = emb = ""
            if f in COURSE_MAP:
                r2, mp, okl = course_check(c, c.get("late"), PBY); rows = ("<li><b>1일</b><span>밤 도착</span></li>" if c.get("late") else "") + r2; emb = course_embed(rid, name, term, mp, rows, okl, slug)
            blk = (f'<!-- at:kprev --><section class="b-card kx" id="b-klink"><h2>K링크로 본 {esc(name)} {esc(term)} 코스{"" if ov else "·예상 경비"}</h2>'
                   f'{mp}<ol class="kx-l">{rows}</ol>{okl}{short}{btn}'
                   f'<details class="kx-more"><summary>{"머무는 시간" if ov else "머무는 시간·요금"} 보기</summary>{"".join(days_html)}{cost}</details>'
                   f'<a class="kx-btn2" href="/klink/#{rid}" data-klink-from="{slug}" data-klink-kind="region">{esc(name)} 장소 직접 고르기 ›</a>{emb}</section><!-- /at:kprev -->\n')
        lk = f in LOOK.TRAVEL and not mini
        if lk:
            pls = [x for x in ([PBY[i] for i in d.get("ids", []) if i in PBY] for d in c["days"]) if x]
            _r, sk, _o = course_check(c, c.get("late"), PBY); good = {x["id"]: bool(_CKJ(x["id"])) for d in pls for x in d}
            blk = LOOK.course(rid, f"K링크로 본 {esc(name)} {esc(term)} 코스{'' if ov else '·예상 경비'}", pls, c.get("late"), rid in __import__("way_table").big_cities(ROOT), good, short, btn,
                              f'<details class="kx-more"><summary>{"머무는 시간" if ov else "머무는 시간·요금"} 보기</summary>{"".join(days_html)}{cost}</details>', "",
                              f'<a class="kx-btn2" href="/klink/#{rid}" data-klink-from="{slug}" data-klink-kind="region">{esc(name)} 장소 직접 고르기</a>', emb, sk, klink_event_line(rid, slug))
        else: blk = blk.replace("</section><!-- /at:kprev -->", klink_event_line(rid, slug) + "</section><!-- /at:kprev -->")
        _KTOP[f] = "" if lk else (f'<p class="b-ktop"><a href="/klink/#course-{rid}-0" data-klink-from="{slug}" data-klink-kind="top">{esc(name + " " if mini else "")}{esc(term)} 코스 담기 ›</a></p>')
        i = s.find("b-sum")
        if lk and s.find("<main") >= 0: j = s.find(">", s.find("<main")) + 1      # 코스가 제목 바로 아래
        else: j = s.find("<section", i) if i >= 0 else s.find('<section class="b-card')
        if j < 0:
            if s != s0: open(f, "w", encoding="utf-8").write(s)
            continue
        s = s[:j] + blk + s[j:]
        if s != s0:
            open(f, "w", encoding="utf-8").write(s)
        _GUIDE.pop(f, None); _PTXT.pop(f, None)
        n += 1
    return n


_NX = None
# 2026-12-25 F28 (대표 '모두 적용'): 여행 글 첫 화면에 그 글에 이미 있는 사진. 10쪽 먼저, 검색 반응을 보고 넓힌다
HEAD_PH = {"travel-singapore.html": "b-1210s-sentosaex-purple", "travel-kaohsiung.html": "b-1218-kh-bridge", "travel-taichung.html": "b-1218-tc-gaomei",
           "travel-chiangmai.html": "k-cm-doisuthep", "travel-asan.html": "k-as-gongseri", "travel-sokcho.html": "seoraksan-valley", "travel-jeju.html": "k-jj-seongsan",
           "travel-osaka.html": "osaka-castle", "travel-busan.html": "k-bs-gwangan", "travel-gyeongju.html": "k-gj-bulguksa"}


import look as LOOK      # 2026-12-29 대표 '적용해': 사진·번호·잇는 선으로 보여 주는 홈과 여행 글 20개(scripts/look.py)
HEAD_PH.update({f: n for f, n in LOOK.TRAVEL.items() if n})



def head_photo(f):
    n = HEAD_PH.get(f)
    if not n or not photo_ok(n):
        return ""
    from thumbs import head
    src = head(f"/assets/photos/{n}.jpg")
    wh, m = img_size(src), PHOTOS[n]
    who = esc(m.get("creator") or "작가 미상")
    if m.get("foreign_landing_url"):
        who = f'<a href="{esc(m["foreign_landing_url"])}" rel="nofollow noopener" target="_blank">{who}</a>'
    lic = esc((LIC_NAME.get(m.get("license"), (m.get("license") or "").upper()) + (f" {m['license_version']}" if m.get("license_version") and m.get("license") != "pdm" else "")).strip())
    if m.get("license_url"):
        lic = f'<a href="{esc(m["license_url"])}" rel="license nofollow noopener" target="_blank">{lic}</a>'
    return (f'<figure class="b-hph"><img src="{src}" alt="{esc(m["alt"])}" width="{wh[0]}" height="{wh[1]}" fetchpriority="high" decoding="async">'
            f'<figcaption>사진 {who} · {lic}</figcaption></figure>')


_KTOP = {}      # 2026-12-25 F23 (대표 '좋아 바꾸고'): 여행 글 첫 화면의 코스 담기 버튼. K링크 상자가 있는 글에만


def nx():
    global _NX
    if _NX is None:
        import next_links
        _NX = next_links.Next(PAGES, CALCS, GUIDE_LINKS, TRIP_TOOLS, indexable)
    return _NX


def trip_dates():
    """2026-12-24 F18: 여행 글 제목 아래에 최종 수정일. 이미 갖고 있는 날짜(dateModified)를 그대로 보여 주기만 한다."""
    for f, p in PAGES.items():
        if p["section"] != "trip" or not os.path.exists(f):
            continue
        s = open(f, encoding="utf-8").read()
        t = re.sub(r'<p class="b-upd">.*?</p>(?:<p class="b-ktop">.*?</p>)?', "", s)
        t = re.sub(r'<figure class="b-hph">.*?</figure>', "", t, flags=re.S)
        i = t.find("<!-- /at:top -->")
        hp = head_photo(f)
        h = re.compile(r'<div class="head[^"]*">\s*<div class="in">').search(t, i) if hp else None
        if h and h.end() - i < 3000:
            t = t[:h.end()] + hp + t[h.end():]
        m = re.compile(r'<div class="head[^"]*">\s*<div class="in">.*?</p>', re.S).search(t, i)
        d = str(p.get("updated") or p["date"])
        if m and m.end() - i < 4000:
            t = t[:m.end()] + f'<p class="b-upd">최종 수정 <time datetime="{d}">{d.replace("-", ".")}</time></p>' + (_KTOP.get(f, "") if "<!-- at:kprev -->" in t else "") + t[m.end():]
        if t != s:
            open(f, "w", encoding="utf-8").write(t)


def link_phones():
    """2026-12-23 U5: 본문 전화번호를 누르면 걸리게."""
    import place_btns
    for f, p in PAGES.items():
        if p["section"] in ("food", "gu", "trip", "guide", "tools", "connect") and os.path.exists(f):
            s = open(f, encoding="utf-8").read()
            r = nx().reg.get(f)
            t = place_btns.tel(s, bool(r and nx().R[r].get("cc") != "kr"))
            if t != s:
                open(f, "w", encoding="utf-8").write(t)


def bottom_block(p):
    return (f"<!-- at:bottom -->\n{context_link_html(p)}{nx().end_html(p['file'])}{klink_cta_html(p)}\n{shop_promo_html(p)}\n{related_html(p)}\n{cross_html(p)}\n</div>\n{side_html()}\n</div>\n</div>\n{footer_html()}\n"
            f'<script src="/assets/site.js?v={JS_V}" defer></script>\n<!-- /at:bottom -->')


# ════════════════════════════════════════════════════════════════
# 5. <head>
# ════════════════════════════════════════════════════════════════

OG_IMG = {"food": "og-food.png", "hub-food": "og-food.png", "tools": "og-tools.png", "hub-tools": "og-tools.png",
          "trip": "og-trip.png", "hub-trip": "og-trip.png"}


def page_ld(p, extra=None):
    f = p["file"]
    u = url_of(f)
    graph = []
    typ = {"hub-food": "CollectionPage", "hub-tools": "CollectionPage", "hub-trip": "CollectionPage",
           "hub-guide": "CollectionPage", "hub-connect": "CollectionPage", "gu": "CollectionPage"}.get(p["section"], "WebPage")
    if f == "about.html":
        typ = "AboutPage"
    if f == "contact.html":
        typ = "ContactPage"
    if f == "search.html":
        typ = "SearchResultsPage"
    wp = {"@type": typ, "@id": u + "#webpage", "url": u, "name": p["title"], "description": p["desc"],
          "inLanguage": "ko-KR", "isPartOf": {"@id": SITE + "/#website"},
          "publisher": {"@id": SITE + "/#org"}, "dateModified": p.get("updated", p["date"]),
          "primaryImageOfPage": image_ld("/assets/og/og-default.png", "어라운드툴 대표 이미지")}
    if p["section"] == "connect" and p.get("post") and shop_og(p["post"]):
        cp = p["post"].get("cta_photo") or {}
        wp["primaryImageOfPage"] = image_ld(shop_og(p["post"]), cp.get("alt") or p["title"], seller=p["post"].get("brand") or "판매처")
        wp["thumbnailUrl"] = SITE + shop_og(p["post"])
    bc = crumb_ld(p)
    if bc:
        wp["breadcrumb"] = {"@id": u + "#breadcrumb"}
        bc["@id"] = u + "#breadcrumb"
        graph.append(bc)
    graph.insert(0, wp)
    if extra:
        graph += extra
    return {"@context": "https://schema.org", "@graph": graph}


# 2026-12-24 옛 주소 정리(대표 승인, 시범 3쪽): 7~8월에 .html 없는 주소로 사이트맵·canonical을 올려 같은 글이 두 주소로 남음.
# GitHub Pages는 301이 안 되므로 .html 없는 주소로 들어온 때만 정식 주소로 넘긴다. noindex·robots 차단은 정식 글까지 빠지니 쓰지 않는다.
OLD_URL_MOVE = ("acquisition_tax_calculator.html", "character_counter.html", "spacing_checker.html")


def old_url_move(f):
    if f not in OLD_URL_MOVE:
        return ""
    return (f'<script>if(location.hostname==="www.aroundtool.com"&&location.pathname==="/{f[:-5]}")'
            f'location.replace("/{f}"+location.search+location.hash)</script>\n')


def head_block(p, robots=None):
    f = p["file"]
    u = url_of(f)
    title = p["title"] if f == "index.html" else f"{p['title']} | {NAME}"
    desc = p["desc"]
    img = f"{SITE}/assets/og/og-default.png"
    img_alt = NAME
    if p["section"] == "connect" and p.get("post"):
        og = shop_og(p["post"])
        if og:
            img = SITE + og
            img_alt = (p["post"].get("cta_photo") or {}).get("alt") or p["title"]
    if p.get("og"):   # 2026-12-18: 페이지 전용 대표 이미지(1200×630)
        img, img_alt = SITE + p["og"], p.get("og_alt") or p["title"]
    if robots is None:
        robots = "index, follow, max-snippet:-1, max-image-preview:large, max-video-preview:-1" if indexable(p) else "noindex, follow"
    og_type = "article" if p["section"] in ("food", "trip", "guide", "connect") else "website"
    return f"""<!-- at:head -->
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{u}">
{old_url_move(f)}<meta name="robots" content="{robots}">
<meta name="theme-color" content="#2443E8">
<meta name="naver-site-verification" content="{NAVER_VERIFY}">
<meta name="msvalidate.01" content="14B6BD6C2AF11B0D12515414F9FCDD11">
<meta name="google-adsense-account" content="{ADSENSE}">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{NAME}">
<meta property="og:locale" content="ko_KR">
<meta property="og:url" content="{u}">
<meta property="og:title" content="{esc(p['title'])}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(img_alt)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(p['title'])}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{img}">
<meta property="article:modified_time" content="{p.get('updated', p['date'])}">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png">
<link rel="icon" type="image/png" sizes="16x16" href="/favicon-16x16.png">
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
<link rel="alternate" type="application/rss+xml" title="{NAME}" href="{SITE}/feed.xml">
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&display=swap">
<script>try{{if(localStorage.getItem("at_big"))document.documentElement.classList.add("at-big")}}catch(e){{}}</script>
<!-- /at:head -->"""


def assets_block(p, ld_obj, adsense=False):
    ads = (f'\n<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ADSENSE}" crossorigin="anonymous"></script>'
           if adsense else "")
    return f"""<!-- at:assets -->
<link rel="stylesheet" href="/assets/site.css?v={CSS_V}">
{ld(ld_obj)}
<script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','{GA_ID}');</script><script>(function(c,l,a,r,i,t,y){{c[a]=c[a]||function(){{(c[a].q=c[a].q||[]).push(arguments)}};t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);}})(window,document,"clarity","script","zj3h69kfyh");</script>{ads}
<!-- 2026-12-16 대표 지시: 구글 태그 관리자 GTM-P78J66BB -->
<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-P78J66BB"></script>
<script>window.dataLayer=window.dataLayer||[];dataLayer.push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});</script>
<!-- /at:assets -->"""


def faq_ld(pairs):
    return {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": strip_tags(q), "acceptedAnswer": {"@type": "Answer", "text": strip_tags(a)}}
        for q, a in pairs]}


# ════════════════════════════════════════════════════════════════
# 6. 기존 페이지 변환 (본문 보존 + 공통 영역 교체)
# ════════════════════════════════════════════════════════════════

FONT_FIX = [('"Gowun Batang",serif', 'var(--at-font)'), ("'Gowun Batang',serif", 'var(--at-font)'),
            ('"IBM Plex Sans KR"', '"Pretendard Variable",Pretendard'),
            ("'IBM Plex Sans KR'", '"Pretendard Variable",Pretendard')]


def split_jsonld(blocks):
    """기존 페이지 JSON-LD에서 BreadcrumbList·WebSite·Organization 을 걷어내고 나머지만 남김."""
    keep, has_faq = [], False
    for raw in blocks:
        try:
            data = json.loads(raw)
        except Exception:
            keep.append(raw)
            continue
        def ok(n):
            return isinstance(n, dict) and n.get("@type") not in ("BreadcrumbList", "WebSite", "Organization")
        if isinstance(data, dict) and "@graph" in data:
            data["@graph"] = [n for n in data["@graph"] if ok(n)]
            if not data["@graph"]:
                continue
            nodes = data["@graph"]
        elif isinstance(data, dict):
            if not ok(data):
                continue
            nodes = [data]
        else:
            nodes = data
        if any(isinstance(n, dict) and n.get("@type") == "FAQPage" for n in nodes):
            has_faq = True
        keep.append(json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    return keep, has_faq


def html_faq_pairs(body):
    soup = BeautifulSoup(body, "html.parser")
    pairs = []
    for d in soup.find_all("details"):
        sm = d.find("summary")
        if not sm:
            continue
        q = sm.get_text(" ", strip=True)
        # 2026-12-14: '더 보기'(b-more)로 접은 본문 소제목은 질문이 아니므로 FAQ 구조화 데이터에 넣지 않는다
        if "b-more" in (d.get("class") or []) and not q.rstrip().endswith("?"):
            continue
        sm.extract()
        a = d.get_text(" ", strip=True)
        if q and a and len(a) > 10:
            pairs.append((q, a))
    return pairs


# 페이지별 사진: scripts/photo_map.json  {"파일.html": ["사진 이름", ...]}
#   기존 페이지(맛집·여행·가이드)는 1번째·3번째 <h2> 앞에, 계산기·지역 허브는 핵심 답변 아래에 들어갑니다.
try:
    PHOTO_MAP = json.load(open(os.path.join(_ROOT, "scripts", "photo_map.json"), encoding="utf-8"))
except FileNotFoundError:
    PHOTO_MAP = {}


def page_photo_block(f):
    names = [n for n in PHOTO_MAP.get(f, []) if photo_ok(n)]
    return "".join(photo_html(n) for n in names[:1]), [image_ld(f"/assets/photos/{n}.jpg", PHOTOS[n]["alt"], PHOTOS[n]) for n in names[:1]]


def inject_page_photos(f, body):
    """<!-- at:photo --> 블록을 지우고 다시 넣습니다(여러 번 빌드해도 같은 결과)."""
    body = re.sub(r"<!-- at:photo -->.*?<!-- /at:photo -->\n?", "", body, flags=re.S)
    names = [n for n in PHOTO_MAP.get(f, []) if photo_ok(n)]
    start = body.find("</h1>") + 1
    if PAGES.get(f, {}).get("section") == "tools":
        # 직접 만든 계산기 화면 안에도 <h2>가 있어서, '자주 묻는 질문' 앞에 넣습니다.
        spots = [m.start() for m in re.finditer(r"<h2[^>]*>\s*자주 묻는 질문", body)]
    else:
        spots = [m.start() for m in re.finditer(r"<h2[\s>]", body) if m.start() > start]
    placed = []
    for k, name in reversed(list(enumerate(names))):
        idx = k * 2
        if idx < len(spots):
            body = body[:spots[idx]] + f"<!-- at:photo -->{photo_html(name)}<!-- /at:photo -->\n" + body[spots[idx]:]
            placed.append(name)
    return body, [image_ld(f"/assets/photos/{n}.jpg", PHOTOS[n]["alt"], PHOTOS[n]) for n in reversed(placed)]


def transform_existing(p):
    f = p["file"]
    s = read(f)
    if "<!-- at:head -->" in s:
        # 이미 변환된 페이지: 보존 영역 추출
        preserved = re.search(r"<!-- /at:head -->(.*?)<!-- at:assets -->", s, re.S).group(1).strip()
        body = re.search(r"<!-- /at:top -->(.*?)<!-- at:bottom -->", s, re.S).group(1).strip()
        body_attr = re.search(r"<body([^>]*)>", s).group(1)
    else:
        head = re.search(r"<head[^>]*>(.*?)</head>", s, re.S).group(1)
        styles = re.findall(r"<style[^>]*>.*?</style>", head, re.S)
        links = [l for l in re.findall(r"<link[^>]+>", head) if 'rel="stylesheet"' in l and "fonts.googleapis" not in l]
        lds = re.findall(r'<script type="application/ld\+json">\s*(.*?)\s*</script>', head, re.S)
        keep_ld, _ = split_jsonld(lds)
        css = "\n".join(styles)
        for a, b in FONT_FIX:
            css = css.replace(a, b)
        links = [l.replace('href="style.css"', 'href="/style.css"') for l in links]
        preserved = "\n".join(links + [css] + [f'<script type="application/ld+json">{x}</script>' for x in keep_ld])
        m = re.search(r"<body([^>]*)>(.*)</body>", s, re.S)
        body_attr, body_html = m.group(1), m.group(2)
        soup = BeautifulSoup(body_html, "html.parser")
        tops = [c for c in soup.contents if getattr(c, "name", None)]
        # 첫 헤더(사이트 상단)와 마지막 푸터 제거
        if tops and (tops[0].name == "header" or "masthead" in (tops[0].get("class") or [])):
            tops[0].decompose()
        tops = [c for c in soup.contents if getattr(c, "name", None)]
        foot = [c for c in tops if c.name == "footer"]
        if foot:
            foot[-1].decompose()
        for sc in soup.find_all("script", src=re.compile("common_head")):
            sc.decompose()
        for c in soup.find_all(string=lambda t: isinstance(t, Comment)):
            if "at:" in c:
                c.extract()
        body = str(soup).strip()
        for a, b in FONT_FIX:
            body = body.replace(a, b)
    body, photo_lds = inject_page_photos(f, body)
    # 직접 만든 계산기 페이지에도 '관련 가이드' 연결 (자주 묻는 질문 앞)
    body = re.sub(r"<!-- at:guides -->.*?<!-- /at:guides -->\n?", "", body, flags=re.S)
    # 직접 만든 계산기: 사용 방법 3~4단계 + 참고용·개인정보 안내 (+ HowTo 구조화 데이터)
    body = re.sub(r"<!-- at:howto -->.*?<!-- /at:howto -->\n?", "", body, flags=re.S)
    howto_ld = None
    if p.get("section") == "tools" and f[:-5] in LEGACY_STEPS:
        steps = LEGACY_STEPS[f[:-5]]
        lis = "".join(f"<li>{s}</li>" for s in steps)
        blk = (f'<!-- at:howto --><section class="at-prose" style="margin:1.5rem auto"><h2>이렇게 쓰세요</h2>'
               f'<ol class="at-steps">{lis}</ol><p class="at-note">{LEGACY_NOTE}</p></section><!-- /at:howto -->\n')
        m = re.search(r"<h2[^>]*>\s*(관련 가이드|자주 묻는 질문)", body)
        body = body[:m.start()] + blk + body[m.start():] if m else body + blk
        howto_ld = {"@type": "HowTo", "name": f"{p.get('name') or strip_tags(p.get('title', ''))} 사용 방법",
                    "step": [{"@type": "HowToStep", "position": i + 1, "text": strip_tags(s)} for i, s in enumerate(steps)]}
    if p.get("section") == "tools":
        gl = guide_links_for(f[:-5])
        if gl:
            blk = f'<!-- at:guides --><section class="at-prose" style="margin:1.5rem auto">{gl}</section><!-- /at:guides -->\n'
            m = re.search(r"<h2[^>]*>\s*자주 묻는 질문", body)
            body = body[:m.start()] + blk + body[m.start():] if m else body + blk
    # 맛집 게시판의 짧은 H1('밥집', '갈치')에 지역명을 붙여 검색어와 맞춥니다 (한 번만 적용).
    if p.get("section") == "food" and p.get("gu") and p.get("prefix") != "season":
        def _h1(m):
            x = m.group(1).strip()
            if p["gu"] in x or len(x) > 10:
                return m.group(0)
            tail = "" if x.endswith("집") else " 맛집"
            return f"<h1>{p['region_short']} {p['gu']} {x}{tail}</h1>"
        body = re.sub(r"<h1>([^<]{1,12})</h1>", _h1, body, count=1)
    # 맛집 게시판: 이 페이지에 실린 가게 목록·조사 기준·선정 기준을 묻는 질문 (본문에 이미 있는 사실만)
    body = re.sub(r"<!-- at:ffaq -->.*?<!-- /at:ffaq -->\n?", "", body, flags=re.S)
    if p.get("section") == "food" and "FAQPage" in preserved:
        # 페이지 고유 FAQ 구조화 데이터는 빼고, 아래에서 본문 질문 전체로 다시 만듭니다 (화면과 개수 일치).
        def _drop_faq(m):
            try:
                d = json.loads(m.group(1))
            except ValueError:
                return m.group(0)
            if isinstance(d, dict) and "@graph" in d:
                d["@graph"] = [o for o in d["@graph"] if not (isinstance(o, dict) and o.get("@type") == "FAQPage")]
                return f'<script type="application/ld+json">{json.dumps(d, ensure_ascii=False)}</script>'
            if isinstance(d, dict) and d.get("@type") == "FAQPage":
                return ""
            return m.group(0)
        preserved = re.sub(r'<script type="application/ld\+json">(.*?)</script>', _drop_faq, preserved, flags=re.S)
    if p.get("section") == "food" and not p.get("research") and p.get("cat") and p.get("prefix") != "season":
        bs = BeautifulSoup(body, "html.parser")
        names = []
        for art_ in bs.select("article.entry, article[class*=entry]"):
            hd = art_.find(["h2", "h3"])
            if hd and hd.get_text(strip=True):
                names.append(re.sub(r"\s+", " ", hd.get_text(" ", strip=True)))
        if not names:
            names = re.findall(r'"@type"\s*:\s*"Restaurant"[^{}]*?"name"\s*:\s*"([^"]+)"', read(f))
        names = list(dict.fromkeys(names))[:8]
        area = f"{p['region_short']} {p['gu']}"
        qs = []
        if names:
            qs.append((f"{area} {p['cat']}{'' if p['cat'].endswith('집') else ' 맛집'}은 어디가 있나요?",
                       f"이 페이지에는 {', '.join(esc(n) for n in names)}{' 등' if len(names) >= 8 else ''} {len(names)}곳을 정리했습니다. "
                       "곳마다 대표 메뉴와 선정 근거, 아쉬운 점을 함께 적었습니다."))
        qs.append(("가격과 영업시간은 언제 기준인가요?",
                   f"{int(p.get('date', BASE_DATE)[:4])}년 {int(p.get('date', BASE_DATE)[5:7])}월 조사 기준입니다. 바뀌었을 수 있으니 방문 전 가게 공지나 지도 앱에서 확인하세요."))
        qs.append(("맛집은 어떤 기준으로 골랐나요?",
                   "리뷰 개수보다 재방문 언급을 보고, 다이닝코드 지역 랭킹·미쉐린 가이드·백년가게·지자체 지정처럼 광고비로 살 수 없는 근거와 "
                   "교차 확인했습니다. 협찬·체험단 글은 근거에서 뺐습니다. 자세한 기준은 <a href=\"/editorial.html\">편집 방침</a>에 있습니다."))
        have = body
        qs = [(q, a) for q, a in qs if q not in have]
        if qs:
            items = "".join(f"<details><summary>{q}</summary><div class=\"a\"><p>{a}</p></div></details>" for q, a in qs)
            blk = f'<!-- at:ffaq --><section class="at-prose" style="margin:1.5rem auto"><h2>자주 묻는 질문</h2><div class="at-faq">{items}</div></section><!-- /at:ffaq -->\n'
            m = re.search(r"<h2[^>]*>[^<]*(다른 맛집 기록|함께 보면|함께 보기)", body)
            if "<details" in body:
                # 이미 FAQ가 있으면 그 목록 끝에 덧붙임
                if 'class="ans"' in body:
                    items = "".join(f'<details><summary>{q}</summary>\n<div class="ans">{a}</div></details>' for q, a in qs)
                i = body.rfind("</details>") + len("</details>")
                body = body[:i] + "<!-- at:ffaq -->" + items + "<!-- /at:ffaq -->" + body[i:]
            else:
                body = body[:m.start()] + blk + body[m.start():] if m else body + blk
    # 구조화 데이터: 페이지 고유 JSON-LD 에 FAQ가 없으면 본문 <details>로 생성
    has_faq = "FAQPage" in preserved
    extra = list(photo_lds)
    if howto_ld and '"HowTo"' not in preserved:
        extra.append(howto_ld)
    if not has_faq:
        pairs = html_faq_pairs(body)
        if pairs:
            extra.append(faq_ld(pairs))
    body_attr = re.sub(r'\sclass="[^"]*"', "", body_attr)
    out = f"""<!DOCTYPE html>
<html lang="ko">
<head>
{head_block(p)}
{preserved}
{assets_block(p, page_ld(p, extra))}
</head>
<body{body_attr}>
{top_block(p)}
{body}
{bottom_block(p)}
</body>
</html>
"""
    write(f, out)


# ════════════════════════════════════════════════════════════════
# 7. 새로 만드는 페이지
# ════════════════════════════════════════════════════════════════

def page_shell(p, content, extra_ld=None, board=True, adsense=False, robots=None, extra_head=""):
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
{head_block(p, robots)}
{extra_head}
{assets_block(p, page_ld(p, extra_ld), adsense)}
</head>
<body>
{top_block(p, board)}
<main>
{content}
</main>
{bottom_block(p)}
</body>
</html>
"""


def faq_html(pairs, title="자주 묻는 질문"):
    items = "".join(f"<details><summary>{esc(q)}</summary><div class=\"a\"><p>{a}</p></div></details>" for q, a in pairs)
    return f'<h2 id="faq">{title}</h2><div class="at-faq">{items}</div>'


EMBED_H = {"tojeong_bigyeol_2027": 760, "sinnyeon_unse": 860, "character_counter": 620, "spell_checker": 720, "spacing_checker": 640, "percent_calculator": 420,
           "pyeong_calculator": 330, "exchange_rate_calculator": 640, "freelancer_tax_calculator": 760,
           "lotto_generator": 560, "qr_generator": 640, "loan_calculator": 720, "electricity_bill_calculator": 720}


def build_embed(slug, tool, head_css, ext_scripts):
    c = CALCS[slug]
    u = url_of(slug + ".html")
    write(f"embed/{slug}.html", f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(c['h1'])} | {NAME}</title>
<meta name="robots" content="noindex, follow">
<link rel="canonical" href="{u}">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="/assets/site.css?v={CSS_V}">
<style>html body{{background:#fff!important}}.at-tool{{margin:0;max-width:none;border:1px solid var(--at-line-2);border-radius:16px}}
.at-embed-credit{{margin:.6rem 0 0;font-size:.8125rem;color:var(--at-sub);text-align:right}}
.at-embed-credit a{{color:var(--at-ink);font-weight:700;text-decoration:none}}.at-embed-credit a:hover{{text-decoration:underline}}</style>
{head_css}
{chr(10).join(ext_scripts)}
</head>
<body style="padding:8px">
<section class="at-tool" aria-label="{esc(c['h1'])}">
<p style="margin:0 0 1rem;font-weight:800;font-size:1.0625rem">{esc(c['h1'])}</p>
{tool}
</section>
<p class="at-embed-credit">계산기 제공 <a href="{u}?utm_source=embed&amp;utm_campaign={slug}" target="_blank" rel="noopener">{NAME} {esc(c['h1'])}</a></p>
</body>
</html>
""")


def embed_box(slug):
    c = CALCS[slug]
    h = EMBED_H.get(slug, 560)
    code = (f'<iframe src="{SITE}/embed/{slug}.html" title="{c["h1"]}" width="100%" height="{h}" '
            f'style="border:0;max-width:640px" loading="lazy"></iframe>\n'
            f'<p style="font-size:13px">출처: <a href="{url_of(slug + ".html")}">{NAME} {c["h1"]}</a></p>')
    # 2026-12-23 대표 컨펌 T3: 코드는 접어 두고 설명은 짧게
    return f"""<details class="at-fold at-embed-f" id="embed"><summary>내 블로그에 이 계산기 넣기</summary>
<p>코드를 복사해 HTML 편집 화면에 붙여 넣으세요. 출처 링크는 남겨 주세요. 네이버 블로그는 코드를 막아 두어 링크로 공유하는 편이 좋습니다.</p>
<div class="at-embed"><textarea id="embed-code" readonly rows="4" aria-label="퍼가기 코드">{esc(code)}</textarea>
<button type="button" class="at-copy" data-copy="embed-code">코드 복사</button></div></details>"""


def build_calc(slug):
    c = CALCS[slug]
    p = PAGES[slug + ".html"]
    tool = read(f"src/tools/{slug}.html")
    head_css = ""
    m = re.match(r"\s*(<style>.*?</style>)", tool, re.S)
    if m:
        head_css = m.group(1)
        tool = tool[m.end():]
    ext_scripts = re.findall(r'<script[^>]+src="[^"]+"[^>]*>\s*</script>', tool)
    for x in ext_scripts:
        tool = tool.replace(x, "")
    cu = calc_ui.dress(slug, tool.strip())   # 2026-12-30 계산기 겉틀(결과 위로·한 줄 칸·숫자판). 퍼가기에는 입히지 않는다
    steps = "".join(f"<li>{s}</li>" for s in c["steps"])
    formula = f'<h2>계산 방법</h2><div class="at-formula">{c["formula"]}</div>' if c.get("formula") else ""
    related = "".join(f'<li><a href="/{r}.html">{esc(PAGES[r + ".html"]["name"])}</a></li>'
                      for r in c["related"] if r + ".html" in PAGES)
    g = p["group_name"]
    photo_blk, photo_ld = page_photo_block(p["file"])
    # 2026-12-05: 본문 속 <!--PHOTOn--> 자리에 photo_map 의 n+1 번째 사진 (계산기 글도 사진 여러 장)
    body_html = c.get('body', '')
    extra_photos = PHOTO_MAP.get(p["file"], [])[1:]
    for k in range(1, 5):
        body_html = body_html.replace(f"<!--PHOTO{k}-->", photo_html(extra_photos[k - 1]) if k <= len(extra_photos) else "")
    content = f"""<article itemscope itemtype="https://schema.org/WebApplication">
<header class="at-page-head">
  <h1 itemprop="name">{esc(c['h1'])}</h1>
  <p class="lede" itemprop="description">{esc(c['lede'])}</p>
  <p class="meta"><span>최종 수정 <time datetime="{p.get('updated', p['date'])}">{p.get('updated', p['date']).replace('-', '.')}</time></span></p>
</header>
<div class="at-page">
<section class="at-tool {cu[0]}" aria-label="{esc(c['h1'])}">
{cu[1].strip()}
</section>
<div class="at-prose">
<div class="at-answer"><p>{c['answer']}</p></div>
{photo_blk}
<h2>사용 방법</h2>
<ol class="at-steps">{steps}</ol>
{formula}
{body_html}
{faq_html(c['faq'])}
{guide_links_for(slug)}
<h2>함께 보면 좋은 계산기</h2>
<ul class="b-chips">{related}</ul>
{embed_box(slug)}
<p class="at-note">참고용 계산이며 법적 효력은 없습니다. 넣은 값은 서버로 보내지 않습니다. 틀린 곳은 <a href="/contact.html">문의하기</a>로 알려 주세요.</p>
</div>
</div>
</article>"""
    app = {"@type": "WebApplication", "name": c["h1"], "url": url_of(p["file"]), "description": c["desc"],
           "applicationCategory": c["cat"], "operatingSystem": "All", "inLanguage": "ko-KR",
           "isAccessibleForFree": True, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"},
           "publisher": {"@id": SITE + "/#org"}}
    if photo_ld:
        app["image"] = photo_ld[0]
    howto = {"@type": "HowTo", "name": f"{c['h1']} 사용 방법",
             "step": [{"@type": "HowToStep", "position": i + 1, "text": strip_tags(s)} for i, s in enumerate(c["steps"])]}
    extra_head = head_css + "\n" + "\n".join(ext_scripts)
    build_embed(slug, tool.strip(), head_css, ext_scripts)
    write(p["file"], page_shell(p, content, [app, howto, faq_ld(c["faq"])], adsense=True, extra_head=extra_head))


def tag_for(p):
    s = p["section"]
    if s == "food":
        return p["region_short"], "food"
    if s == "tools":
        return "생활툴", ""
    if s == "trip":
        return "여행", "trip"
    if s == "guide":
        return "가이드", "etc"
    return "안내", "etc"


# ── 추천 모음 (브랜드 커넥트 · 쇼핑 커넥트) ──────────────────────

def disclosure_box(post, where="top"):
    text = DISCLOSURE.get(post.get("program", "shopping"), DISCLOSURE["shopping"])
    if where == "top":
        return f'<aside class="at-disclose" role="note" aria-label="광고 표시"><p>{esc(text)}</p></aside>'
    return f'<p class="at-disclose-sm"><b>광고</b> {esc(text)}</p>'


def buy_button(post, label=None):
    label = label or f"{post['product']} 판매 페이지 보기"
    return (f'<p class="at-buy"><a class="at-buy-btn" href="{esc(post.get("direct") or post["link"])}"{web_attr(post)} target="_blank" '
            f'rel="sponsored nofollow noopener">{esc(label)}</a>'
            f'<span>광고 링크 · 구매 시 사이트가 수수료를 받으며, 구매자가 내는 가격은 같습니다.</span></p>')


from shop_pick import PICK  # noqa: E402


def cta_label(post):
    """버튼 문구: 제품은 '제품 가격 알아보기 >>', 여행은 '여행 비용 알아보기 >>'."""
    if post["slug"] in PICK:
        return PICK[post["slug"]]["btn"]
    return "여행 비용 알아보기 >>" if post.get("kind") == "travel" else "제품 가격 알아보기 >>"


def track_attr(name, post, pos, typ):
    """버튼마다 고유 이름(id)과 클릭 추적용 정보. site.js 가 GA4 'cta_click' 이벤트로 보냅니다."""
    return (f' id="{name}" data-track="{name}" data-track-post="{esc(post["slug"])}" data-track-pos="{pos}" data-track-type="{typ}"')


def link_card(post, pos="end"):
    """제휴 링크 버튼: 빨간 바탕·흰 글씨, 은은하게 깜빡이는 강조. 위치(pos): top·mid·end·pop"""
    label = cta_label(post)
    return (f'<a class="at-cta" href="{esc(post.get("direct") or post["link"])}"{web_attr(post)}{track_attr(f"cta-{post['slug']}-{pos}", post, pos, "affiliate")} target="_blank" rel="sponsored nofollow noopener">'
            f'{esc(label)}</a>')


def popup_html(post):
    """3초 이상 읽으면 뜨는 '제품 가격 알아보기' 팝업 (assets/site.js 가 띄움)."""
    is_trip = post.get("kind") == "travel"
    head = "여행 코스가 궁금하다면?" if is_trip else "이 제품, 직접 확인해 볼까요?"
    sub = post.get("cta_hook") or ("일정·가격·포함 내역을 한 번에 볼 수 있어요." if is_trip else "현재 가격과 옵션, 상세 정보를 바로 볼 수 있어요.")
    label = cta_label(post)
    d = DISCLOSURE.get(post.get("program", "shopping"), DISCLOSURE["shopping"])
    cp = post.get("cta_photo")
    pop_visual = (f'<div class="at-pop-imgbox"><img class="at-pop-img" src="{esc(cp["src"])}" alt="{esc(cp["alt"])}" width="320" height="180" loading="lazy" decoding="async"></div>' if cp
                  else f'<p class="at-pop-emoji" aria-hidden="true">{"✈️" if is_trip else "🎁"}</p>')
    return f"""<div class="at-pop" data-at-popup="{esc(post['slug'])}"{' data-at-when="half"' if post['slug'] in PICK else ''} hidden>
  <div class="at-pop-back" data-pop-close></div>
  <div class="at-pop-box" role="dialog" aria-modal="true" aria-labelledby="at-pop-h">
    <button type="button" class="at-pop-x" data-pop-close aria-label="닫기">×</button>
    {pop_visual}
    <p class="at-pop-h" id="at-pop-h">{esc(head)}</p>
    <p class="at-pop-s">{esc(sub)}</p>
    <a class="at-cta" href="{esc(post.get('direct') or post['link'])}"{web_attr(post)}{track_attr(f"cta-{post['slug']}-pop", post, "pop", "affiliate")} target="_blank" rel="sponsored nofollow noopener" data-pop-go>{esc(label)}</a>
    <button type="button" class="at-pop-later" data-pop-close>계속 읽을게요</button>
    <p class="at-pop-ad">광고 · {esc(d)}</p>
  </div>
</div>"""


def web_url(post):
    """브랜드 커넥트 연결 페이지의 '웹으로 보기'와 같은 주소(서버 리디렉트, 제휴 추적 포함).
    휴대폰에서 이 주소로 바로 이동하면 앱 선택창 없이 상품 페이지가 열립니다."""
    d = post.get("direct") or ""
    m = re.match(r"https://brandconnect\.naver\.com/affiliates/(\d+)\?channelProductNo=(\d+)", d)
    if m:
        return (f"https://gw-brandconnect.naver.com/affiliate/query/redirect/{m.group(1)}"
                f"?channelProductNo={m.group(2)}&originAccessLogChannel=UNKNOWN&ctid=&cid=")
    m = re.match(r"https://brandconnect\.naver\.com/connect/(\d+)", d)
    if m:
        return f"https://gw-brandconnect.naver.com/affiliate/query/connect-urls/{m.group(1)}/redirect"
    return ""


def web_attr(post):
    w = web_url(post)
    return f' data-web="{esc(w)}"' if w else ""


def top_photo(post):
    """대가성 문구 아래 첫 번째 버튼 바로 위 상품·여행 사진 (첫 화면이라 바로 불러옴)."""
    cp = post.get("cta_photo")
    if not cp:
        return ""
    wh = img_size(cp["src"])
    size = f' width="{wh[0]}" height="{wh[1]}"' if wh else ""
    return (f'<figure class="vx-cta-photo vx-cta-top"><img src="{esc(cp["src"])}" alt="{esc(cp["alt"])}"{size} fetchpriority="high" decoding="async">'
            f'<figcaption>{esc(cp.get("caption", ""))}</figcaption></figure>')


def pick_card(post):
    """첫 화면 제품 카드: 사진·한 줄 결론·핵심 3개·버튼·맞는 분 (scripts/shop_pick.py 에 있는 글만)."""
    x, cp = PICK[post["slug"]], post["cta_photo"]
    wh = img_size(cp["src"])
    size = f' width="{wh[0]}" height="{wh[1]}"' if wh else ""
    nums = "".join(f"<div><dt>{esc(a)}</dt><dd>{esc(b)}</dd></div>" for a, b in x["nums"])
    return (f'<section class="at-pick" aria-label="제품 한눈에 보기"><div class="pk-t"><img src="{esc(cp["src"])}" alt="{esc(cp["alt"])}"{size} fetchpriority="high" decoding="async">'
            f'<p><b>{esc(x["name"])}</b><span>{esc(x["one"])}</span></p></div><dl class="pk-n">{nums}</dl>{link_card(post, "top")}'
            f'<dl class="pk-f"><dt>맞는 분</dt><dd>{esc(x["yes"])}</dd><dt>안 맞는 분</dt><dd>{esc(x["no"])}</dd></dl><p class="pk-s">{esc(x["note"])}</p></section>\n')


def first_answer(post):
    """2026-12-23 R1(대표 컨펌): 보기만 하고 누르지 않는 글은 사진보다 먼저, 찾아온 사람이 궁금한 답을 한눈에 준다."""
    x = post.get("first")
    if not x:
        return ""
    li = "".join(f"<li><b>{esc(a)}</b><span>{esc(b)}</span></li>" for a, b in x["rows"])
    note = f'<p>{esc(x["note"])}</p>' if x.get("note") else ""
    return f'<section class="vx-first"><p class="vx-first-h">{esc(x["h"])}</p><ul>{li}</ul>{note}</section>\n'


def summary_html(sx):
    """추천 글 정리 표 (scripts/shop_extra.py summary)."""
    if not sx.get("summary"):
        return ""
    st, head, rows = sx["summary"]
    th = "".join(f"<th>{esc(h)}</th>" for h in head)
    tr = "".join("<tr>" + f"<th>{esc(r[0])}</th>" + "".join(f"<td>{esc(c)}</td>" for c in r[1:]) + "</tr>" for r in rows)
    return f'<h2>{esc(st)}</h2><div class="at-table"><table><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


def lead_html(post):
    """블로그형 첫머리 두 문장: 대가성 표시 바로 아래."""
    x = post.get("lead")
    return f'<div class="vx-lead">{"".join(f"<p>{t}</p>" for t in x)}</div>\n' if x else ""


def build_connect_blog(p):
    """블로그형 글: 소제목·표 없이 문단과 이미지 3장, 마무리 안내 + 구매 링크."""
    post = p["post"]
    imgs = post.get("images", [])
    parts, ld_imgs = [], []
    # 2026-12-25 블로그형 원고: 정리 표({summary})와 마무리·버튼({close})을 본문 안 원하는 자리에 놓을 수 있다
    sx = SHOP_EXTRA.get(post["slug"], {})
    closing = "".join(f"<p>{x}</p>" for x in post.get("closing", []))
    for para in post["body"]:
        if para == "{summary}":
            parts.append(summary_html(sx))
            continue
        if para == "{close}":
            parts.append(closing + link_card(post, "close"))
            continue
        m = re.fullmatch(r"\{img(\d)\}", para.strip())
        ph = re.fullmatch(r"\{photo:([\w-]+)\}", para.strip())
        if ph:
            name = ph.group(1)
            if photo_ok(name):
                parts.append(photo_html(name))
                ld_imgs.append(image_ld(f"/assets/photos/{name}.jpg", PHOTOS[name]["alt"], PHOTOS[name]))
        elif m:
            i = int(m.group(1)) - 1
            if i < len(imgs):
                src, alt = imgs[i]
                parts.append(figure_html(src, alt))
                ld_imgs.append(image_ld(src, alt))
        elif para.strip() == "{cta}":
            # 중간 버튼: 판매 페이지 사진은 넣지 않고, 무료 사진(mid_photo = photos.json 이름)이 있을 때만 넣음
            ph = ""
            mp = post.get("mid_photo")
            if mp and photo_ok(mp):
                ph = photo_html(mp).replace('class="at-fig"', 'class="at-fig vx-cta-photo"', 1)
                ld_imgs.append(image_ld(f"/assets/photos/{mp}.jpg", PHOTOS[mp]["alt"], PHOTOS[mp]))
            parts.append(f'<div class="vx-cta-mid">{ph}<p>{esc(post.get("cta_hook") or "가격과 옵션이 궁금하다면?")}</p>{link_card(post, "mid")}</div>')
        elif para.lstrip().startswith("<"):
            parts.append(para)
        else:
            parts.append(f"<p>{para}</p>")
    if post.get("cta_photo"):
        ld_imgs.insert(0, image_ld(post["cta_photo"]["src"], post["cta_photo"]["alt"], seller=post.get("brand") or "판매처"))
    if "{close}" in post["body"]:
        closing = ""
    # 보강: 한눈에 보는 정리 표 + 자주 묻는 질문 + 이 글의 기준 (scripts/shop_extra.py)
    extra_html = "" if "{summary}" in post["body"] else summary_html(sx)
    if sx.get("faq"):
        extra_html += faq_html(sx["faq"])
    srcs = SHOP_SOURCES.get(post["slug"], [])  # 컨펌 i08 근거 자료 (scripts/shop_sources.py)
    if srcs:
        li = "".join(f'<li><a href="{esc(u)}" rel="nofollow noopener" target="_blank">{esc(n)}</a></li>' for n, u in srcs)
        extra_html += f'<h2>근거 자료</h2><ul class="at-sources">{li}</ul>'
    trust = TRUST_NOTE_TRAVEL if post.get("kind") == "travel" else TRUST_NOTE
    extra_html += f'<h2>이 글의 기준</h2><p class="at-note">{trust}</p>'
    if post["slug"] in PICK:
        first_screen = pick_card(post) + lead_html(post) + first_answer(post)
    else:
        hook = f'<p class="vx-top-hook">{esc(post["top_hook"])}</p>' if post.get("top_hook") else ""
        first_screen = f'{lead_html(post)}{first_answer(post)}<div class="at-og-wrap">{top_photo(post)}{hook}{link_card(post, "top")}</div>'
    content = f"""<article>
<header class="at-page-head">
  <h1>{esc(post['title'])}</h1>
  <p class="meta"><span>{esc(KINDS[kind_of(p)])} · 광고</span>{f"<span>{esc(post['brand'])}</span>" if post.get('brand') else ''}<span>작성 <time datetime="{p['date']}">{p['date'].replace('-', '.')}</time></span>{f'<span>수정 <time datetime="{post["updated"]}">{post["updated"].replace("-", ".")}</time></span>' if str(post.get("updated") or "") >= BLOG_FROM else ""}</p>
</header>
{disclosure_box(post)}
{first_screen}
<div class="at-page"><div class="at-prose at-blog">
{"".join(parts)}
{closing}
{extra_html}
{disclosure_box(post, 'bottom')}
{link_card(post)}
</div></div>
</article>
{popup_html(post)}"""
    art = {"@type": "BlogPosting", "headline": post["title"], "description": post["desc"], "inLanguage": "ko-KR",
           "datePublished": p["date"], "dateModified": max(post.get("updated", p["date"]), SHOP_UPDATED if post["slug"] in SHOP_EXTRA else ""), "author": {"@id": SITE + "/#org"},
           "publisher": {"@id": SITE + "/#org"}, "mainEntityOfPage": url_of(p["file"]),
           "image": ld_imgs or [SITE + src if src.startswith("/") else src for src, _ in imgs],
           "keywords": ", ".join([post["keyword"]] + post.get("sub_keywords", []))}
    # Product 스키마는 가격·리뷰 없이 쓰면 구글에서 오류로 잡혀서, 글의 주제(about)로만 표시합니다.
    art["about"] = {"@type": "Thing", "name": post["product"]}
    extra = [art]
    if sx.get("faq"):
        extra.append(faq_ld(sx["faq"]))
    write(p["file"], page_shell(p, content, extra))


def guide_links_for(slug):
    """계산기 페이지에 붙일 '관련 가이드' 목록."""
    gs = [g for g in GUIDES if slug in g.get("tools", [])]
    if not gs:
        return ""
    li = [f'<li><a href="/guide-{g["slug"]}.html">{esc(g["title"])}</a></li>' for g in gs]
    more = ""
    if len(li) > 5:      # 2026-12-23 U9: 길게 늘어지지 않게 4개만 펼쳐 두고 나머지는 접는다
        more = f'<details class="at-more"><summary>관련 가이드 {len(li) - 4}개 더 보기</summary><ul>{"".join(li[4:])}</ul></details>'
        li = li[:4]
    return f"<h2>관련 가이드</h2><ul>{''.join(li)}</ul>{more}"


def build_qguide(p):
    g = p["guide"]
    # 2026-11-17: "photos"(사진 키 목록)가 있는 가이드만 사진을 넣는다 — 첫 장은 첫 소제목 앞, 다음 장은 두 소제목 뒤마다
    ph = [n for n in g.get("photos", []) if photo_ok(n)]
    parts = []
    for i, (h, html_) in enumerate(g["body"]):
        if i % 2 == 0 and ph[i // 2:i // 2 + 1]:
            parts.append(photo_html(ph[i // 2]))
        parts.append(f"<h2>{esc(h)}</h2>{html_}")
    secs = "".join(parts)
    tool_btns = "".join(
        f'<a class="at-guide-tool" href="/{s}.html"><b>{esc(PAGES[s + ".html"]["name"])}{"" if "계산" in PAGES[s + ".html"]["name"] or "검사" in PAGES[s + ".html"]["name"] else " 계산기"}</b>'
        '</a>'   # 2026-12-29 대표 '심플하게': 설명이 '…'로 잘려 뜻이 끊기던 것 → 이름만
        for s in g.get("tools", []) if s + ".html" in PAGES)
    src = "".join(f'<li><a href="{esc(u)}" rel="nofollow noopener" target="_blank">{esc(n)}</a></li>' for n, u in g.get("sources", []))
    pool = sorted((x for x in GUIDES if x is not g), key=lambda x: (len(set(x.get("tools", [])) & set(g.get("tools", []))), x.get("date", "")), reverse=True)[:6]
    others = "".join(f'<li><a href="/guide-{x["slug"]}.html">{esc(x["title"])}</a></li>' for x in pool)
    # 2026-12-13: 보강한 가이드는 화면에도 최종 수정일을 보여 줍니다.
    upd = f'<span>최종 수정 <time datetime="{p["updated"]}">{p["updated"].replace("-", ".")}</time></span>' if p.get("updated") else ""
    content = f"""<article>
<header class="at-page-head">
  <h1>{esc(g['title'])}</h1>
  <p class="meta"><span>생활 가이드</span><span>작성 <time datetime="{p['date']}">{p['date'].replace('-', '.')}</time></span>{upd}<span><a href="/editorial.html">편집 방침</a></span></p>
</header>
<div class="at-page"><div class="at-prose at-blog">
<div class="at-answer"><p>{g['answer']}</p></div>
{f'<div class="at-guide-tools">{tool_btns}</div>' if tool_btns else ''}
{secs}
{faq_html(g['faq'][:5]) if g.get('faq') else ''}
{f'<h2>근거 자료</h2><ul class="at-sources">{src}</ul>' if src else ''}
<h2>다른 생활 가이드</h2><ul>{others}</ul>
<p class="at-note">이 글은 작성일 기준 법령·공식 자료를 바탕으로 정리한 일반 안내이며, 개별 상황에 따라 다를 수 있습니다. 중요한 결정 전에는 관할 기관이나 전문가에게 확인하세요.</p>
</div></div>
</article>"""
    art = {"@type": "Article", "headline": g["title"], "description": g["desc"], "inLanguage": "ko-KR",
           "datePublished": p["date"], "dateModified": p.get("updated", g.get("updated", p["date"])), "author": {"@id": SITE + "/#org"},
           "publisher": {"@id": SITE + "/#org"}, "mainEntityOfPage": url_of(p["file"]),
           "image": image_ld("/assets/og/og-default.png", g["title"])}
    extra = [art] + ([faq_ld(g["faq"][:5])] if g.get("faq") else []) + [image_ld(f"/assets/photos/{n}.jpg", PHOTOS[n]["alt"], PHOTOS[n]) for n in ph]
    write(p["file"], page_shell(p, content, extra))


def build_connect_post(p):
    post = p["post"]
    if post.get("body"):
        return build_connect_blog(p)
    price = ""
    if post.get("price"):
        pr = post["price"]
        price = f'<tr><th>판매가</th><td>{pr["value"]:,}원 <small>({pr["date"].replace("-", ".")} 확인, 할인·옵션에 따라 다름)</small></td></tr>'
    specs = "".join(f"<tr><th>{esc(k)}</th><td>{v}</td></tr>" for k, v in post.get("specs", []))
    sections = "".join(f"<h2>{esc(h)}</h2>{body}" for h, body in post.get("sections", []))
    fit = ""
    if post.get("fit_yes") or post.get("fit_no"):
        y = "".join(f"<li>{x}</li>" for x in post.get("fit_yes", []))
        n = "".join(f"<li>{x}</li>" for x in post.get("fit_no", []))
        fit = f'<h2>이런 분께 맞고, 이런 분께는 아닙니다</h2><div class="at-fit"><div><p>잘 맞는 경우</p><ul>{y}</ul></div><div><p>다시 생각해 볼 경우</p><ul>{n}</ul></div></div>'
    kind = "직접 사용해 본 기록" if post.get("hands_on") else "공식 상세페이지 정보를 정리한 글"
    content = f"""<article>
{disclosure_box(post)}
<header class="at-page-head">
  <h1>{esc(post['title'])}</h1>
  <p class="lede">{esc(post['lede'])}</p>
  <p class="meta"><span>{esc(KINDS[kind_of(p)])} · 광고</span><span>{esc(post['brand'])}</span><span>작성 <time datetime="{p['date']}">{p['date'].replace('-', '.')}</time></span><span>{kind}</span></p>
</header>
<div class="at-page"><div class="at-prose">
<div class="at-answer"><p>{post['answer']}</p></div>
<h2>{esc(post['product'])} 기본 정보</h2>
<div class="at-table"><table><tbody><tr><th>상품명</th><td>{esc(post['product'])}</td></tr><tr><th>브랜드</th><td>{esc(post['brand'])}</td></tr>{price}{specs}</tbody></table></div>
{buy_button(post)}
{sections}
{fit}
{faq_html(post.get('faq', [])) if post.get('faq') else ''}
{buy_button(post, '최신 가격과 옵션 확인하기')}
{disclosure_box(post, 'bottom')}
<p class="at-note">가격·구성·배송 조건은 판매처 사정에 따라 바뀔 수 있습니다. 구매 전 판매 페이지에서 최종 정보를 확인하세요. 이 글의 상품 정보는 작성일 기준 판매처 상세페이지를 바탕으로 정리했습니다.</p>
</div></div>
</article>"""
    art = {"@type": "Article", "headline": post["title"], "description": post["desc"], "inLanguage": "ko-KR",
           "datePublished": p["date"], "dateModified": p["date"], "author": {"@id": SITE + "/#org"},
           "publisher": {"@id": SITE + "/#org"}, "mainEntityOfPage": url_of(p["file"]),
           "keywords": ", ".join([post["keyword"]] + post.get("sub_keywords", []))}
    prod = {"@type": "Product", "name": post["product"], "brand": {"@type": "Brand", "name": post["brand"]},
            "description": post["desc"]}
    if post.get("price"):
        prod["offers"] = {"@type": "Offer", "price": str(post["price"]["value"]), "priceCurrency": "KRW",
                          "url": post["link"], "availability": "https://schema.org/InStock"}
    extra = [art, prod] + ([faq_ld(post["faq"])] if post.get("faq") else [])
    write(p["file"], page_shell(p, content, extra))


CONNECT_FAQ = [
    ("직접 사용해 본 후기인가요?", "아닙니다. 제조사·판매처 공식 자료와 공개된 정보를 정리해 고르는 기준을 알려 드리는 글입니다."),
    ("가격은 어디서 확인하나요?", "각 글의 ‘제품 가격 알아보기’·‘여행 비용 알아보기’ 버튼을 누르면 판매 페이지에서 현재 가격을 볼 수 있습니다. 가격은 판매처와 시점마다 달라집니다."),
]


def build_connect_hub():
    p = PAGES["connect.html"]
    p["title"] = "추천 모음 — 제품 추천·여행 추천"
    p["desc"] = "제품을 고르는 기준과 여행 코스를 정리한 추천 글 모음입니다. 갤럭시·비스포크 가전·노트북·뷰티 디바이스부터 후쿠오카·다낭·서유럽 여행 코스까지, 공식 자료를 바탕으로 한눈에 정리했습니다."
    tabs, panes = [], []
    for i, (k, label) in enumerate(KINDS.items()):
        items = [q for q in SHOP_LIVE if kind_of(q) == k]
        sel = "true" if i == 0 else "false"
        tabs.append(f'<li role="presentation"><button type="button" role="tab" id="t-{k}" aria-controls="{k}" aria-selected="{sel}" tabindex="{0 if i == 0 else -1}">{esc(label)} <span class="c">{len(items)}</span></button></li>')
        def card(q):
            post = q["post"]
            cp = post.get("cta_photo") or {}
            thumb, twh = shop_thumb(post)
            tsz = f' width="{twh[0]}" height="{twh[1]}"' if twh else ""
            img = (f'<a class="at-shop-thumb" href="/{q["file"]}"><img src="{esc(thumb)}" alt="{esc(cp.get("alt") or post["title"])}"{tsz} loading="lazy" decoding="async"></a>'
                   if thumb else "")
            # 목록에는 제휴 링크를 두지 않고 글로 연결합니다 (대가성 표시는 글 안에서만).
            btn = f'<a class="at-cta at-cta-sm" href="/{q["file"]}"{track_attr("hub-" + post["slug"], post, "hub", "internal")}>{"코스 자세히 보기 >>" if kind_of(q) == "travel" else "제품 자세히 보기 >>"}</a>'
            return (f'<li class="at-shop-item">{img}<div class="at-shop-txt"><span class="tag shop">{esc(KINDS[kind_of(q)])}</span>'
                    f'<a class="t" href="/{q["file"]}">{esc(card_name(q))}</a>'
                    f'<span class="x">{esc(post["keyword"])} · {short_date(q["date"])}</span>{btn}</div></li>')
        body = (f'<ul class="at-shop-list" data-paginate="5">{"".join(card(q) for q in items)}</ul>'
                if items else '<p class="at-empty">아직 올라온 글이 없습니다.</p>')
        panes.append(f'<section class="at-pane" role="tabpanel" id="{k}" aria-labelledby="t-{k}"{" hidden" if i else ""}>'
                     f'<h2 class="at-sr">{esc(label)}</h2>{body}</section>')
    content = f"""<header class="at-page-head">
  <h1>추천 모음</h1>
  <p class="lede">살 만한 제품을 고르는 기준과, 가 볼 만한 여행 코스를 정리했습니다. 직접 사용해 본 후기가 아니라, 제조사 공식 자료 등 공개된 정보를 정리한 글입니다.</p>
</header>
<ul class="at-tabs at-tabs-lg" role="tablist" data-at-tabs aria-label="분류 선택">{"".join(tabs)}</ul>
{"".join(panes)}
<div class="at-prose" style="margin-top:1.5rem">{faq_html(CONNECT_FAQ)}</div>"""
    lst = {"@type": "ItemList", "name": "추천 모음 글", "numberOfItems": len(SHOP_LIVE), "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": q["title"], "url": url_of(q["file"])} for i, q in enumerate(SHOP_LIVE)]}
    write("connect.html", page_shell(p, content, [lst, faq_ld(CONNECT_FAQ)], board=False, robots=None if SHOP_LIVE else "noindex, follow"))


HOME_TILES = [  # (계산기, 아이콘 글자, 한 줄) — 한 줄은 각 계산기 페이지에 실제로 있는 내용만
    ("salary_calculator", "₩", "2026 4대보험 반영"), ("severance_calculator", "퇴", "평균임금·근속 기준"),
    ("unemployment_benefit_calculator", "실", "하루 상한 68,100원"), ("loan_calculator", "%", "상환 방식 3가지 비교"),
    ("exchange_rate_calculator", "$", "8개 통화"), ("holiday_pay_calculator", "주", "2027 최저임금 버튼"),
    ("character_counter", "자", "공백 포함·제외"),
]
# 2026-12-24 U13 대표 확정: 홈 계산기 칸의 글자('총'·'시'·'L')를 뜻이 보이는 그림으로
HOME_ICO = {
    "exchange_rate_calculator": '<rect x="3" y="7" width="18" height="10" rx="2"/><circle cx="12" cy="12" r="2.4"/><path d="M6.2 12h.01M17.8 12h.01"/>',
    "overseas_travel_budget_calculator": '<path d="M4 8h14a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2h11v3"/><path d="M16 14h.01"/>',
    "japan_travel_calculator": '<path d="M3 6c5 1.6 13 1.6 18 0M5 10.5h14M7.5 7v13M16.5 7v13M12 7.2v3.3"/>',
    "time_difference_calculator": '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
    "tip_calculator": '<ellipse cx="12" cy="7" rx="7" ry="3"/><path d="M5 7v5c0 1.7 3.1 3 7 3s7-1.3 7-3V7M5 12v5c0 1.7 3.1 3 7 3s7-1.3 7-3v-5"/>',
    "fuel_economy_calculator": '<path d="M5 20V6a2 2 0 0 1 2-2h5a2 2 0 0 1 2 2v14M4 20h11M7.5 8h4M14 11h2a2 2 0 0 1 2 2v3a1.5 1.5 0 0 0 3 0V9l-3-3"/>',
    "camping_gear_calculator": '<path d="M12 5 3 19h18L12 5ZM12 5l-1-1.6M12 5l1-1.6M12 12l-3.6 7M12 12l3.6 7"/>',
    "volumetric_weight_calculator": '<path d="M12 3.5 20 8v8l-8 4.5L4 16V8l8-4.5ZM4 8l8 4.5L20 8M12 12.5v8"/>',
}


def home_ico(slug, mk):
    d = HOME_ICO.get(slug)
    return f'<svg viewBox="0 0 24 24" width="21" height="21" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{d}</svg>' if d else esc(mk)


HOME_TRIP_TILES = [  # 여행 준비 계산기 (한 줄은 각 계산기 페이지에 실제로 있는 내용만)
    ("exchange_rate_calculator", "$", "8개 통화"), ("overseas_travel_budget_calculator", "총", "항공·숙소·현지 경비"),
    ("japan_travel_calculator", "¥", "도시별 예산·코스"), ("time_difference_calculator", "시", "도시 17곳 시차"),
    ("tip_calculator", "팁", "15·18·20%"), ("fuel_economy_calculator", "L", "거리·연비로 주유비"),
    ("camping_gear_calculator", "캠", "텐트캠핑·차박"), ("volumetric_weight_calculator", "kg", "해외 배송·특송"),
]
HOME_TRIP_SITUATIONS = [  # 2026-11-12 대표 지시: 홈은 여행 관련만
    ("떠나기 전", ["exchange_rate_calculator", "overseas_travel_budget_calculator", "roaming_esim_compare_calculator", "overseas_card_fee_calculator"]),
    ("공항 가는 날", ["incheon_airport_parking_calculator", "excess_baggage_fee_calculator", "duty_free_limit_calculator"]),
    ("현지에서", ["tip_calculator", "time_difference_calculator", "japan_travel_calculator"]),
    ("국내 여행", ["fuel_economy_calculator", "rental_car_total_cost_calculator", "camping_gear_calculator"]),
]
HOME_OV_FIRST = ["tokyo", "osaka", "fukuoka", "kyoto", "sapporo", "okinawa", "taipei", "danang", "bangkok", "hongkong", "singapore", "cebu", "guam"]
HOME_SITUATIONS = [  # (상황, [계산기])
    ("월급날", ["salary_calculator", "holiday_pay_calculator", "hourly_monthly_wage_calculator"]),
    ("퇴사할 때", ["severance_calculator", "unemployment_benefit_calculator", "pto_calculator"]),
    ("대출 받기 전", ["loan_calculator", "dsr_calculator", "prepayment_penalty_calculator"]),
    ("집 살 때", ["acquisition_tax_calculator", "brokerage_fee_calculator", "ltv_calculator"]),
    ("집 가질 때·팔 때", ["property_tax_calculator", "comprehensive_property_tax_calculator", "capital_gains_tax_calculator"]),
    ("해외여행 준비", ["exchange_rate_calculator", "japan_travel_calculator"]),
]


def shop_points(post):
    """추천 카드 한 줄 요약: 글의 '한눈에 보는 기준' 표 첫 칸(볼 것)만 이어 붙입니다. 새 주장은 넣지 않습니다."""
    ex = SHOP_EXTRA.get(post["slug"], {}).get("summary")
    if ex and ex[2]:
        return " · ".join(r[0] for r in ex[2][:3])
    return post.get("keyword", "")


def shop_card_a(q, heading="h3"):
    post = q["post"]
    src, wh = shop_thumb(post)
    alt = (post.get("cta_photo") or {}).get("alt") or post["title"]
    size = f' width="{wh[0]}" height="{wh[1]}"' if wh else ""
    img = f'<img src="{esc(src)}" alt="{esc(alt)}"{size} loading="lazy" decoding="async">' if src else ""
    travel = kind_of(q) == "travel"
    return (f'<li><a class="ah-pick" href="/{q["file"]}"{track_attr("promo-" + post["slug"], post, "promo", "internal")}>'
            f'<span class="ah-pick-img">{img}</span><span class="ah-pick-b">'
            f'<span class="ah-pick-k">{"여행" if travel else "제품"}</span><{heading} class="ah-pick-t">{esc(card_name(q))}</{heading}>'
            f'<span class="ah-pick-x">{esc(shop_points(post))}</span>'
            f'<span class="ah-pick-go">자세히</span></span></a></li>')


def build_home():
    p = PAGES["index.html"]
    tool_name = lambda slug: PAGES[slug + ".html"]["name"]
    tiles = "".join(f'<li><a class="ah-tile" href="/{slug}.html"><span class="ah-ico" aria-hidden="true">{home_ico(slug, mk)}</span>'
                    f'<b>{esc(tool_name(slug))}</b><span class="ah-sub">{esc(sub)}</span></a></li>' for slug, mk, sub in HOME_TILES)
    tiles += (f'<li><a class="ah-tile is-all" href="/tools.html"><span class="ah-ico" aria-hidden="true">{N_TOOLS}</span>'
              f'<b>전체 계산기</b><span class="ah-sub">{len(TOOL_GROUPS)}개 분야</span></a></li>')
    sits = "".join(f'<div class="ah-sit"><p>{esc(t)}</p><ul>' +
                   "".join(f'<li><a href="/{x}.html">{esc(tool_name(x))}</a></li>' for x in xs if x + ".html" in PAGES) + "</ul></div>"
                   for t, xs in HOME_SITUATIONS)
    trav = [q for q in SHOP_LIVE if kind_of(q) == "travel"]  # 2026-11-12 대표 지시: 홈 추천 칸은 여행 추천만
    picks = "".join(shop_card_a(q) for q in (trav or SHOP_LIVE)[:6])
    regions = []      # 2026-12-23 T4: 지역 이름은 한 번만
    for rid, rname, rshort, gus in FOOD_AREAS:
        pre, gu = gus[0]
        label = gu if len(gus) == 1 else rshort
        href = f"/{pre}.html" if len(gus) == 1 else f"/food.html#r-{rid}"
        regions.append(f'<li><a class="ah-reg" href="{href}"><b>{esc(label if label == rshort or rid == "season" else rshort + " " + label)}</b>{"" if rid == "season" else "<span>" + str(region_count(rid)) + "곳</span>"}</a></li>')
    regions.append(f'<li><a class="ah-reg is-all" href="/food.html"><b>전체 {N_GU}개 지역</b><span>맛집 {N_PLACES}곳</span></a></li>')
    # 2026-11-06 대표 지시: 홈 여행·가이드는 최신 15개만 (여행 10 + 가이드 5)
    trips = "".join(f'<li><a href="/{slug}.html">{esc(name)}<span>{"해외" if kind == "해외" else "국내"}</span></a></li>' for slug, name, kind in TRIP_PAGES[::-1][:10])
    new_guides = sorted(GUIDES, key=lambda g: g.get("date", ""), reverse=True)[:5]
    guides = "".join(f'<li><a href="/guide-{g["slug"]}.html">{esc(PAGES["guide-" + g["slug"] + ".html"]["name"])}</a></li>' for g in new_guides)
    sec_tag = {"tools": "계산기", "guide": "가이드", "trip": "여행", "food": "맛집", "connect": "추천"}
    order = {f: i for i, f in enumerate(PAGES)}
    pool = [q for q in PAGES.values() if q["section"] in sec_tag and not q.get("draft") and not q.get("research")]
    added = first_added()
    now = int(datetime.now(timezone.utc).timestamp())
    latest = sorted(pool, key=lambda q: (added.get(q["file"], now), order[q["file"]]), reverse=True)[:10]  # 2026-11-06 대표 지시: 더보기 없앰
    def up_time(q):
        t = datetime.fromtimestamp(added.get(q["file"], now), timezone(timedelta(hours=9)))
        return t.strftime("%Y-%m-%dT%H:%M+09:00"), t.strftime("%Y.%m.%d %H:%M")
    news = "".join(f'<li><a href="/{q["file"]}"><span class="t"><span class="ah-tag">{sec_tag[q["section"]]}</span><span class="tt">{esc(q.get("title") or q["name"])}</span></span>'
                   f'<time datetime="{up_time(q)[0]}">{up_time(q)[1]}</time></a></li>' for q in latest)
    ups = "".join(f'<li><a href="{u}"><span class="t">{esc(t)}</span><time datetime="{d}">{short_date(d)}</time></a></li>' for d, tag, t, u in UPDATES[:4])
    faq_home = [(q, a) for q, a in FAQ_HOME if not q.startswith(("계산 결과", "입력한 값"))]
    faqs = "".join(f"<details><summary>{esc(q)}</summary><div class=\"a\"><p>{esc(a)}</p></div></details>" for q, a in faq_home)
    # ── 2026-11-12 대표 지시: 여행 중심 개편. K링크가 맨 위, 여행·맛집이 그다음, 계산기·추천·가이드는 여행을 돕는 서브 ──
    # ── 2026-12-14 대표 지시: 지역 칩 나열 대신 눈에 띄는 배너 박스(숫자 + 인기 여행지 + 국내·해외 전체 보기) ──
    kr_all = [r for r in KLINK_INDEX if not r.get("ov")]
    ov_all = [r for r in KLINK_INDEX if r.get("ov")]
    try:
        _kp = json.load(open("scripts/klink/build/places.json", encoding="utf-8")); n_spots = len(_kp)
    except Exception:
        n_spots = 0
    pick_kr = [r for rid in ["seoul", "busan", "jeju", "gyeongju", "gangneung", "yeosu"] for r in kr_all if r["id"] == rid]
    pick_ov = [r for rid in HOME_OV_FIRST[:5] for r in ov_all if r["id"] == rid]
    pick = "".join(f'<li><a href="/klink/#{r["id"]}">{esc(r["name"])}</a></li>' for r in pick_kr + pick_ov)
    dest = (f'<div class="ah-kbox-num"><div><b>{len(kr_all)}</b><span>국내 여행지</span></div>'
            f'<div><b>{len(ov_all)}</b><span>해외 여행지</span></div>'
            + (f'<div><b>{n_spots:,}</b><span>명소·맛집</span></div>' if n_spots else '') + '</div>'
            f'<p class="ah-kbox-h">많이 찾는 여행지</p><ul class="ah-kbox-pick">{pick}</ul>'
            f'<div class="ah-kbox-go"><a href="/klink/#korea">국내 {len(kr_all)}곳 전체 <span aria-hidden="true">›</span></a>'
            + (f'<a href="/klink/#overseas">해외 {len(ov_all)}곳 전체 <span aria-hidden="true">›</span></a>' if ov_all else '') + '</div>')
    trip_li = lambda slug, name: f'<li><a href="/{slug}.html">{esc(name)}</a></li>'
    trip_name = {sl: n for sl, n, _ in TRIP_PAGES}
    def first_trips(ids, kind_ov):  # K링크와 이어진 여행지를 먼저, 모자라면 최신 글로 채운다
        out = [(f"travel-{i}", trip_name[f"travel-{i}"]) for i in ids if f"travel-{i}" in trip_name]
        out += [(sl, n) for sl, n, k in TRIP_PAGES[::-1] if (k == "해외") == kind_ov and (sl, n) not in out]
        return out[:6]
    kr_list = first_trips([r["id"] for r in KLINK_INDEX if not r.get("ov")], False)
    ov_list = first_trips(HOME_OV_FIRST, True)
    n_kr = sum(1 for _, _, k in TRIP_PAGES if k != "해외"); n_ov = len(TRIP_PAGES) - n_kr
    trip_tiles = "".join(f'<li><a class="ah-tile" href="/{slug}.html"><span class="ah-ico" aria-hidden="true">{home_ico(slug, mk)}</span>'
                         f'<b>{esc(tool_name(slug))}</b><span class="ah-sub">{esc(sub)}</span></a></li>'
                         for slug, mk, sub in HOME_TRIP_TILES if slug + ".html" in PAGES)
    prep_guides = "".join(f'<li><a href="/guide-{g["slug"]}.html">{esc(PAGES["guide-" + g["slug"] + ".html"]["name"])}</a></li>' for g in travel_guides()[:6])
    # 2026-12-23 대표 컨펌 T4: 아이콘 칸에 이미 있는 계산기는 두 번 넣지 않는다(링크는 하나씩 모두 남는다)
    _tiles = {x[0] for x in HOME_TRIP_TILES}
    tsits = '<ul class="ah-chips">' + "".join(f'<li><a href="/{x}.html">{esc(tool_name(x))}</a></li>' for _, xs in HOME_TRIP_SITUATIONS for x in xs if x + ".html" in PAGES and x not in _tiles) + "</ul>"
    # ── 2026-12-18 대표 지시: 홈 맨 위는 같은 크기 배너 3개(K링크 → MBTI 여행 성향 테스트 → 2027 토정비결). 홈 h1 문구는 그대로 K링크 배너 설명 자리에 ──
    content = f"""<div class="ah-bns">
<a class="ah-bn is-kl" href="/klink/"><span class="ah-bn-ic" aria-hidden="true">{K_MARK}</span><span class="ah-bn-tx"><b>K링크 여행 일정 플래너</b><h1 id="ah-h1">가고 싶은 곳만 고르면<br class="ah-bn-m"> 여행 일정이 나와요</h1><span class="ah-ai"><img src="/klink/img/ttmong.webp?v=4" alt="떠몽이" width="18" height="18" loading="lazy">떠몽이(A.I)와 함께</span></span><span class="ah-bn-go" aria-hidden="true"><i>›</i><em>일정 짜기 ›</em></span><span class="ah-rib" aria-hidden="true"><i>★</i>AI</span></a>
<a class="ah-bn is-mt" href="/{MBTI_FILE}"><span class="ah-bn-ic" aria-hidden="true"><img src="/klink/img/ttmong.webp" alt="떠몽이 캐릭터" width="52" height="52" loading="eager"></span><span class="ah-bn-tx"><b>MBTI 여행 성향 테스트</b><span>12문항, 나는 어떤 여행 떠몽이?</span></span><span class="ah-bn-go" aria-hidden="true"><i>›</i><em>테스트 하기 ›</em></span></a>
<a class="ah-bn is-tj" href="/tojeong_bigyeol_2027.html"><span class="ah-bn-ic" aria-hidden="true">🐑</span><span class="ah-bn-tx"><b>2027 토정비결</b><span>음력 생일만 넣으면 무료로</span></span><span class="ah-bn-go" aria-hidden="true"><i>›</i><em>운세 보기 ›</em></span></a>
</div>
<section class="ah-card" id="my-now" aria-labelledby="ah-now" hidden><div class="ah-head"><h2 id="ah-now">이어 하기</h2></div></section>
<section class="ah-card" id="my-saved" aria-labelledby="ah-saved" hidden><div class="ah-head"><h2 id="ah-saved">담아 둔 글</h2></div><ul class="ah-links"></ul></section>
<div class="ah-row">
  <section class="ah-card" aria-labelledby="ah-trip">
    <div class="ah-head"><h2 id="ah-trip">여행 코스 가이드</h2><a href="/travel.html">전체 {len(TRIP_PAGES)}곳</a></div>
    <p class="ah-note">일정별 코스·이동 시간·예산 정리</p>
    <div class="ah-two">
      <div><h3>국내 <span>{n_kr}곳</span></h3><ul class="ah-links">{"".join(trip_li(sl, n) for sl, n in kr_list)}</ul></div>
      <div><h3>해외 <span>{n_ov}곳</span></h3><ul class="ah-links">{"".join(trip_li(sl, n) for sl, n in ov_list)}</ul></div>
    </div>
  </section>
  <section class="ah-card" aria-labelledby="ah-reg">
    <div class="ah-head"><h2 id="ah-reg">여행지 맛집·제철 음식</h2><a href="/food.html">전체 보기</a></div>
    <p class="ah-note">광고·협찬 빼고 근거로 고른 맛집</p>
    <ul class="ah-regs">{"".join(regions)}</ul>
  </section>
</div>
<section class="ah-card ah-prep" aria-labelledby="ah-prep">
  <div class="ah-head"><h2 id="ah-prep">여행 준비 계산기</h2><a href="/tools.html#g-trip">여행 도구 전체</a></div>
  <ul class="ah-tiles">{trip_tiles}</ul>
  {tsits}
</section>
<section class="ah-sec" aria-labelledby="ah-picks">
  <div class="ah-head"><h2 id="ah-picks">여행 상품 고르기</h2><a href="/connect.html#travel">전체 {len(trav or SHOP_LIVE)}개</a></div>
  <ul class="ah-picks">{picks}</ul>
</section>
<div class="ah-row">
  <section class="ah-card" aria-labelledby="ah-guides">
    <div class="ah-head"><h2 id="ah-guides">여행 준비 가이드</h2><a href="/etc.html">가이드 전체</a></div>
    <ul class="ah-links">{prep_guides}</ul>
  </section>
  <section class="ah-card" aria-labelledby="ah-faq">
    <div class="ah-head"><h2 id="ah-faq">자주 묻는 질문</h2><a href="/about.html">사이트 소개</a></div>
    <div class="at-faq">{faqs}</div>
  </section>
</div>"""
    P_, _ = klink_places(); PB_ = {x["id"]: x for x in P_}; hr, hk = LOOK.HOME
    hc = [c for c in klink_courses(hr, P_) if not c.get("auto")][hk]; hd = [[PB_[i] for i in d["ids"] if i in PB_] for d in hc["days"]]; course_check(hc, False, PB_)
    content = LOOK.home(content, hd, f'{KLINK_REGIONS[hr][0]} {hc["t"].split(" — ")[0]}', {x["id"]: bool(_CKJ(x["id"])) for d in hd for x in d}, hr in __import__("way_table").big_cities(ROOT), PHOTOS, None)
    website = {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": NAME, "alternateName": "AroundTool",
               "inLanguage": "ko-KR", "description": p["desc"], "publisher": {"@id": SITE + "/#org"},
               "potentialAction": {"@type": "SearchAction",
                                   "target": {"@type": "EntryPoint", "urlTemplate": SITE + "/search.html?q={search_term_string}"},
                                   "query-input": "required name=search_term_string"}}
    org = {"@type": "Organization", "@id": SITE + "/#org", "name": NAME, "url": SITE + "/",
           "logo": image_ld("/assets/logo-512.png", "어라운드툴 로고"),
           "contactPoint": {"@type": "ContactPoint", "contactType": "customer support", "email": "aroundtool2026@gmail.com", "url": SITE + "/contact.html", "availableLanguage": ["Korean"]}}
    sections = {"@type": "ItemList", "name": "어라운드툴 주요 섹션", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "url": SITE + "/" + u} for i, (n, u) in
        enumerate([("K링크 여행 플래너", "klink/"), ("여행", "travel.html"), ("전국 맛집", "food.html"), ("생활툴", "tools.html"), ("가이드", "etc.html"), ("추천 모음", "connect.html")])]}
    # 홈은 at-content 상자 없이 박스들을 직접 배치
    html_ = page_shell(p, content, [website, org, sections, faq_ld(faq_home)], board=False)
    html_ = html_.replace('<div class="at-content" id="at-main" tabindex="-1">', '<div class="at-home" id="at-main" tabindex="-1">', 1)
    html_ = html_.replace('<div class="at-layout">', '<div class="at-layout is-home">', 1).replace(side_html(), "", 1)
    html_ = re.sub(r'\s*<small class="at-foot-visitors"[^>]*>.*?</small>', "", html_, count=1, flags=re.S)
    # 2027-01-01 구글 검색 아이콘은 48의 배수 크기를 요구한다. 구글은 홈의 것을 읽으므로 홈에만 연결
    _ic = '<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png">'
    assert html_.count(_ic) == 1
    html_ = html_.replace(_ic, '<link rel="icon" type="image/png" sizes="192x192" href="/favicon-192x192.png">\n<link rel="icon" type="image/png" sizes="96x96" href="/favicon-96x96.png">\n' + _ic)
    write("index.html", html_)


def restaurants_in(f):
    """카테고리 글에서 가게 이름과 첫 줄 정보(주소·대표 메뉴 등)를 뽑습니다."""
    soup = BeautifulSoup(read(f), "html.parser")
    out = []
    for a in soup.select("article.entry"):
        h = a.find("h2")
        if not h:
            continue
        for r in h.select(".rom"):
            r.decompose()
        name = h.get_text(" ", strip=True)
        meta = a.select_one(".meta span")
        out.append((name, meta.get_text(" ", strip=True) if meta else ""))
    return out


def merged_entries(f):
    """2026-12-07 얇은 글 정리 2차: noindex한 맛집 소분류의 가게 항목을 구 페이지로 옮겨 보여 줍니다(사진 제외, 문구 그대로)."""
    soup = BeautifulSoup(read(f), "html.parser")
    out = []
    for a in soup.select("article.entry"):
        wrap = a.select_one(".wrap") or a
        for el in wrap.find_all(recursive=False):
            cls = el.get("class") or []
            if el.name in ("figure", "span"):
                continue
            if el.name == "h2":
                for r in el.select(".rom"):
                    r.decompose()
                out.append(f"<h3>{esc(el.get_text(' ', strip=True))}</h3>")
            elif el.name == "h3":
                out.append(f"<p><b>{esc(el.get_text(' ', strip=True))}</b></p>")
            elif "meta" in cls:
                mt = " · ".join(x.get_text(" ", strip=True) for x in el.find_all("span", recursive=False))
                out.append(f"<p>{esc(mt)}</p>")
            elif "verify" in cls:
                out.append("<ul>" + "".join(f"<li>{'확인' if 'pass' in (li.get('class') or []) else '미확인·주의'}: {li.decode_contents().strip()}</li>" for li in el.find_all("li")) + "</ul>")
            elif "fit-grid" in cls:
                for box in el.select(".fit"):
                    out.append(f"<p><b>{esc(box.find('h4').get_text(strip=True))}</b></p>{box.find('ul')}")
            else:
                out.append(str(el))
    if not out:   # 가게가 없는 글(시군 대표 음식 표)
        for el in soup.select("section.compare .tablewrap, section.compare .note"):
            out.append(str(el))
    return "".join(out)


def shop_tels(f):
    """가게 이름 → 전화번호(그 글에 적힌 번호만)."""
    import place_btns
    out = {}
    if os.path.exists(f):
        for a in BeautifulSoup(read(f), "html.parser").select("article.entry"):
            h = a.find("h2")
            for r in (h.select(".rom,.b-num") if h else []):
                r.decompose()
            m = a.select_one("p.meta, .meta")
            t = place_btns.TEL.search(m.get_text(" ", strip=True)) if m else None
            if h and t:
                out[re.sub(r"\s+", " ", h.get_text(" ", strip=True)).strip()] = t.group(1)
    return out


def shop_do(n, m, gu, tel, f=""):
    """2026-12-23 대표 컨펌 F5: 지역 목록에서 바로 지도·전화."""
    import place_btns
    c = place_btns.CITY.match(m or "")
    q = ((c.group(0) if c else gu) + " " + re.sub(r"\s*\(.*?\)", "", n)).strip()
    return ('<span class="at-gu-do">' + (f'<a href="tel:{tel.replace("-", "")}" data-nx="tel" aria-label="{esc(n)} 전화하기">전화</a>' if tel else "")
            + f'<a href="{esc(place_btns._map(q))}" data-nx="map" target="_blank" rel="noopener nofollow" aria-label="{esc(n)} 지도에서 보기">지도</a>'
            + (f'<a href="/klink/#{shop_of(n, f)["id"]}" data-nx="klink" aria-label="{esc(n)} 일정에 담기">일정에 담기</a>' if shop_of(n, f) else "") + "</span>")


def build_gu_hub(p):
    pages = [q for q in food_pages(p["prefix"]) if not q["research"]]
    total = gu_count(p["prefix"])
    area = f"{p['region_short']} {p['gu']}"
    p["title"] = f"{area} 맛집 {total}곳 — 카테고리별 전체 정리"
    blocks, names, ld_items = [], [], []
    chips = "".join(f'<a href="#c{i}">{esc(q["cat"])}</a>' for i, q in enumerate(pages, 1)) if len(pages) > 2 and p["prefix"] != "season" else ""
    for k, q in enumerate(pages, 1):
        rs = restaurants_in(q["file"])
        merged = RETIRE.get(q["file"], {}).get("batch") == 2
        if rs:
            tels = shop_tels(q["file"])
            li = "".join(f'<li><a href="/{q["file"]}"><span class="t">{esc(n)}</span></a>' + (f'<span class="x">{esc(m)}</span>' if m else "") + shop_do(n, m, p["gu"], tels.get(n), q["file"]) + "</li>" for n, m in rs)
            names.append(f"{q['cat']} {', '.join(n for n, _ in rs[:3])}")
            for n, _ in rs:
                ld_items.append({"@type": "ListItem", "position": len(ld_items) + 1,
                                 "item": {"@type": "Restaurant", "name": n, "url": url_of(p["file"] if merged else q["file"]),
                                          "address": {"@type": "PostalAddress", "addressRegion": p["region_name"], "addressLocality": p["gu"], "addressCountry": "KR"}}})
        else:
            li = f'<li><a href="/{q["file"]}"><span class="t">{esc(q["title"])}</span></a></li>'
        desc = whole_desc(q["desc"])
        cnt = f'<span class="c">{q["count"]}곳</span>' if q["count"] else ""
        if merged:
            blocks.append(f'<section class="at-gu-cat" id="c{k}"><h2>{esc(q["cat"])}{cnt}</h2>{merged_entries(q["file"])}</section>')
            continue
        blocks.append(f'<section class="at-gu-cat" id="c{k}"><h2><a href="/{q["file"]}">{esc(q["cat"])}</a>{cnt}</h2>'
                      f'<p class="d">{esc(desc)}</p><ul class="at-gu-list">{li}</ul></section>')
    p["desc"] = (f"{p['region_name']} {p['gu']} 맛집 {total}곳을 카테고리별로 모았습니다. "
                 f"광고·협찬을 빼고 재방문 언급과 공식 지정 근거로 골랐고, 가게별 단점과 확인하지 못한 정보도 함께 적었습니다.")
    answer = f"{area}에서 이 사이트가 기록한 맛집은 <b>{total}곳</b>입니다. " + " · ".join(esc(x) for x in names[:6]) + (" 등입니다." if names else "")
    others = [g for r, _, _, gus in FOOD_AREAS if r == p["region"] for g in gus if g[0] != p["prefix"]]
    other_html = ""
    _sl = HUB_SEASON_LINKS.get(p["prefix"], [])  # 2026-11-12 i261111-02: 지역 제철 안내 연결
    season_html = ("<p>제철 안내: " + " · ".join(f'<a href="/{u}">{esc(t)}</a>' for u, t in _sl) + "</p>") if _sl else ""
    if others:
        other_html = "<p>" + esc(p["region_short"]) + "의 다른 지역: " + " · ".join(f'<a href="/{pre}.html">{esc(gu)} 맛집</a>' for pre, gu in others) + "</p>"
    travel = ""
    if p["region"] in REGION_TRAVEL:
        t = PAGES[REGION_TRAVEL[p["region"]]]
        travel = f'<p>여행 일정을 짜고 있다면 <a href="/{t["file"]}">{esc(t["name"])} 코스·예산·교통 정리</a>와 함께 보면 동선을 잡기 쉽습니다.</p>'
    lede_tail = "가게 이름을 누르면 선정 근거와 단점, 가격과 영업시간 확인 여부를 볼 수 있습니다."
    if any(RETIRE.get(q["file"], {}).get("batch") == 2 for q in pages):
        lede_tail = "가게별 선정 근거와 단점, 가격과 영업시간 확인 여부를 함께 적었습니다."
    photo_blk, photo_ld = page_photo_block(p["file"])
    extra_blk = GU_EXTRA.get(p["prefix"], "")  # 2026-12-10 간판 글 보강: 구 허브 덧붙임 본문
    for k, name in enumerate(PHOTO_MAP.get(p["file"], [])[1:], 1):
        extra_blk = extra_blk.replace(f"<!--PHOTO{k}-->", photo_html(name))
    content = f"""<header class="at-page-head">
  <h1>{esc(area)} 맛집 {total}곳</h1>
  <p class="lede">{esc(p['gu'])}에서 광고·협찬을 빼고 고른 가게를 카테고리별로 모았습니다. {lede_tail}</p>
  <p class="meta"><span>{len(pages)}개 카테고리</span><span>{int(max([x["date"] for x in pages] or [BASE_DATE])[:4])}년 {int(max([x["date"] for x in pages] or [BASE_DATE])[5:7])}월 조사</span><span><a href="/editorial.html">선정 기준</a></span></p>
</header>
<div class="at-page"><div class="at-prose" style="max-width:none">
<div class="at-answer"><p>{answer}</p></div>
{f'<nav class="b-chips" aria-label="종류">{chips}</nav>' if chips else ""}{photo_blk}
{extra_blk}{"".join(blocks)}
<h2>함께 보기</h2>
{travel}{other_html}{season_html}
<p>전국 다른 지역은 <a href="/food.html">전국 맛집 기록</a>에서 볼 수 있습니다.</p>
</div></div>"""
    if p["prefix"] == "season":  # 제철·시장 안내 묶음: 가게 목록이 아니므로 '맛집 N곳' 문구와 Restaurant 구조화 데이터를 쓰지 않음
        n = len([q for q in pages if q["file"] != "season-winter-food-guide.html"])  # 2026-12-09: 모음 글은 가짓수에서 빼서 허브 제목 유지
        p["title"] = f"제철 음식·시장 안내 {n}가지 — 제철 시기·먹는 법"
        p["desc"] = "방어·꼬막·대게·과메기·굴·감귤·딸기·전복 등 전국 제철 음식과 시장을 제철 시기·장소·먹는 법 중심으로 정리했습니다. 가게 추천은 하지 않습니다."
        content = content.replace(f"<h1>{esc(area)} 맛집 {total}곳</h1>", f"<h1>제철 음식·시장 {n}가지</h1>")
        content = content.replace(f"{esc(p['gu'])}에서 광고·협찬을 빼고 고른 가게를 카테고리별로 모았습니다. 가게 이름을 누르면 선정 근거와 단점, 가격과 영업시간 확인 여부를 볼 수 있습니다.",
                                  "철마다 많이 찾는 제철 음식과 시장을 모았습니다. 가게 추천이 아니라 제철 시기·장소·먹는 법 안내입니다.")
        content = content.replace(f"<p>{answer}</p>", "<p>제철 음식은 시기가 짧습니다. 대게는 12월부터(6~11월 금어기), 새조개는 12~3월, 매생이는 12~2월에 나옵니다. 아래에서 음식별 제철과 가는 법을 보세요.</p>")
        ld_items = []
    lst = {"@type": "ItemList", "name": f"{area} 맛집", "numberOfItems": len(ld_items), "itemListElement": ld_items}
    if photo_ld:
        lst["image"] = photo_ld[0]
    write(p["file"], page_shell(p, content, [lst]))


def build_food_hub():
    p = PAGES["food.html"]
    rows = []
    jump = []
    for rid, rname, rshort, gus in FOOD_AREAS:
        jump.append(f'<a href="#r-{rid}">{esc(rshort)} <span class="c">{region_count(rid)}</span></a>')
        rows.append(f'<tr class="at-gr" id="r-{rid}"><td colspan="4">{esc(rname)}<span>{"안내" if rid == "season" else str(region_count(rid)) + "곳"}</span></td></tr>')
        for pre, gu in gus:
            _mid = (f'<td><a href="/{pre}.html"><b>제철 음식·시장 안내 전체 보기</b></a><span class="x">제철 시기·장소·먹는 법 (가게 추천 없음)</span></td>' if pre == "season" else f'<td><a href="/{pre}.html"><b>{esc(rshort)} {esc(gu)} 맛집 전체 보기</b></a><span class="x">카테고리별 가게 목록을 한 페이지에</span></td>')
            rows.append(f'<tr data-k="{esc(rname)} {esc(gu)}"><td class="k"><span class="tag food">{esc(gu)}</span></td>' + _mid +

                        f'<td class="c">{"—" if pre == "season" else gu_count(pre)}</td><td class="d">{short_date(TODAY)}</td></tr>')
            for q in food_pages(pre):
                dim = ' class="is-dim"' if q["research"] else ""
                cnt = q["count"] if q["count"] else "—"
                lab = esc(q["name"]) + (" (조사 중)" if q["research"] else "")
                rows.append(f'<tr{dim} data-k="{esc(rname)} {esc(q["cat"])}"><td class="k"><span class="tag food">{esc(gu)}</span></td>'
                            f'<td><a href="/{q["file"]}">{lab}</a><span class="x">{esc(q["desc"][:70])}{"…" if len(q["desc"]) > 70 else ""}</span></td>'
                            f'<td class="c">{cnt}</td><td class="d">{short_date(q["date"])}</td></tr>')
    content = f"""<header class="at-page-head">
  <h1>전국 맛집 기록</h1>
  <p class="lede">리뷰 수보다 재방문 언급을 보고, 미쉐린·백년가게·지자체 지정처럼 광고비로 살 수 없는 근거와 교차 확인했습니다. 협찬·체험단 글은 근거에서 빼고, 단점과 확인하지 못한 항목도 그대로 적습니다.</p>
  <p class="meta"><span>{len(FOOD_AREAS)}개 시도 · {N_GU}개 지역</span><span>맛집 {N_PLACES}곳</span><span>{len(FOOD_OK)}개 게시판</span></p>
</header>
<div class="at-board is-food"><ul class="at-board-tabs" aria-label="지역 바로가기">{"".join(f"<li>{j}</li>" for j in jump)}</ul></div>
<div class="at-filter"><label class="at-sr" for="ff">지역·음식으로 거르기</label><input id="ff" type="search" placeholder="지역이나 음식으로 거르기 (예: 국밥, 제주, 카페)" data-at-filter="food-table" data-at-empty="food-empty"></div>
<table class="at-btable" id="food-table"><thead><tr><th>지역</th><th>게시판</th><th class="c">수록</th><th class="d">갱신</th></tr></thead><tbody>{"".join(rows)}</tbody></table>
<p class="at-empty" id="food-empty" hidden>조건에 맞는 게시판이 없습니다.</p>
<div class="at-page"><div class="at-prose">
<h2>맛집을 고르는 방법</h2>
<ol class="at-steps"><li>지역 랭킹, 공공 자료, 미쉐린 가이드에서 후보를 모읍니다.</li>
<li>협찬·체험단·원고료 표기가 있는 글을 걸러내고, 서로 무관한 출처 3곳 이상에서 겹치는지 확인합니다.</li>
<li>주차, 웨이팅, 휴무, 플랫폼별 평점 차이 같은 단점을 함께 찾습니다.</li>
<li>확인하지 못한 항목은 ‘확인 필요’로 그대로 표시합니다.</li></ol>
<p>자세한 기준은 <a href="/editorial.html">편집 방침</a>에 정리했습니다.</p>
</div></div>"""
    lst = {"@type": "ItemList", "name": "지역별 맛집 게시판", "numberOfItems": len(FOOD_OK), "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": q["name"], "url": url_of(q["file"])} for i, q in enumerate(FOOD_OK)]}
    write("food.html", page_shell(p, content, [lst], board=False))


def build_tools_hub():
    p = PAGES["tools.html"]
    rows, jump = [], []
    for gid, gname, slugs in TOOL_GROUPS:
        jump.append(f'<a href="#g-{gid}">{esc(gname)} <span class="c">{len(slugs)}</span></a>')
        rows.append(f'<tr class="at-gr" id="g-{gid}"><td colspan="3">{esc(gname)}<span>{len(slugs)}종</span></td></tr>')
        for slug in slugs:
            q = PAGES[slug + ".html"]
            new = '<span class="n" style="display:inline-flex;align-items:center;justify-content:center;width:1rem;height:1rem;border-radius:3px;background:var(--at-new);color:#fff;font-size:.625rem;font-weight:800;margin-left:.3rem">N</span>' if is_new(q["date"]) else ""
            rows.append(f'<tr data-k="{esc(gname)}"><td class="k"><span class="tag">{esc(gname.split("·")[0])}</span></td>'
                        f'<td><a href="/{q["file"]}">{esc(q["name"])} 계산기</a>{new}<span class="x">{esc(q["desc"][:78])}{"…" if len(q["desc"]) > 78 else ""}</span></td>'
                        f'<td class="d">{short_date(q["date"])}</td></tr>')
    content = f"""<header class="at-page-head">
  <h1>생활툴 — 무료 생활 계산기 {N_TOOLS}종</h1>
  <p class="lede">연봉·퇴직금·세금·요금부터 여행 경비까지. 각 계산기에 계산 기준과 공식을 적어 두었고, 2026년 바뀐 요율과 법령을 반영했습니다. 입력값은 브라우저 밖으로 나가지 않습니다.</p>
  <p class="meta"><span>{len(TOOL_GROUPS)}개 분류</span><span>로그인 없이 무료</span><span>최종 갱신 {TODAY.replace('-', '.')}</span></p>
</header>
<div class="at-board is-tool"><ul class="at-board-tabs" aria-label="분류 바로가기">{"".join(f"<li>{j}</li>" for j in jump)}</ul></div>
<div class="at-filter"><label class="at-sr" for="tf">계산기 이름으로 찾기</label><input id="tf" type="search" placeholder="계산기 이름으로 찾기 (예: 퇴직금, 세금, 칼로리)" data-at-filter="tool-table" data-at-empty="tool-empty"></div>
<table class="at-btable" id="tool-table"><thead><tr><th>분류</th><th>계산기</th><th class="d">갱신</th></tr></thead><tbody>{"".join(rows)}</tbody></table>
<p class="at-empty" id="tool-empty" hidden>찾는 계산기가 없습니다. <a href="/contact.html">문의하기</a>로 필요한 계산기를 알려 주세요.</p>"""
    lst = {"@type": "ItemList", "name": "생활 계산기 목록", "numberOfItems": N_TOOLS, "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": q["name"], "url": url_of(q["file"])} for i, q in enumerate(TOOLS)]}
    write("tools.html", page_shell(p, content, [lst], board=False))


def quote_(w):
    from urllib.parse import quote
    return quote(w)


def build_search():
    p = PAGES["search.html"]
    content = """<header class="at-page-head">
  <h1>사이트 검색</h1>
  <form action="/search.html" method="get" role="search" class="at-filter" style="padding:1rem 0 0;border:0">
    <label class="at-sr" for="at-search-page-q">검색어</label>
    <input id="at-search-page-q" type="search" name="q" placeholder="오사카 여행, 해운대 국밥, 환율">
  </form>
  <p class="meta" id="at-search-info" aria-live="polite"></p>
  <div class="at-stabs" id="at-search-tabs"></div>
  <div class="at-popq" id="at-popq"><p>많이 찾는 말</p>__POPQ__</div>
</header>
<div class="at-page"><ul class="at-results at-sr2" id="at-search-results"></ul></div>
<script src="/assets/search.js?v=__SEARCH_V__" defer></script>"""
    pops = ["퍼센트 계산기", "평수 계산기", "오사카 여행", "연봉 실수령액", "제주 맛집", "후쿠오카 여행", "환율", "부산 맛집"]      # 2026-12-23 T5
    content = content.replace("__POPQ__", "".join(f'<a href="/search.html?q={quote_(w)}" rel="nofollow">{esc(w)}</a>' for w in pops))
    content = content.replace("__SEARCH_V__", _hl.md5(open("assets/search.js", "rb").read()).hexdigest()[:8])
    write("search.html", page_shell(p, content, board=False, robots="noindex, follow"))


MBTI_N = [0]
MBTI_FAQ = [
    ("MBTI 여행 성향 테스트는 무료인가요?", "네. 가입이나 결제 없이 바로 할 수 있어요. 12문항에 답하면 결과와 맞춤 일정이 나와요."),
    ("공식 MBTI 검사인가요?", "아니요. MBTI의 4가지 성향 축을 여행 상황에 빗대 본 재미용 테스트예요. 정확한 성격 유형은 공식 검사로 확인하세요."),
    ("결과는 몇 가지로 나오나요?", "16가지 MBTI 코드가 나오고, 비슷한 여행 스타일끼리 묶어 8가지 여행 떠몽이 유형으로 보여 줘요."),
    ("저장한 여행 성향은 어디에 쓰이나요?", "K링크에서 여행 계획을 세울 때 장소 순서와 코스를 고르는 데 참고해요. 회원은 내 정보에, 비회원은 이 기기에만 저장돼요."),
    ("다시 테스트할 수 있나요?", "네. 결과 화면의 '다시 테스트'를 누르면 처음부터 다시 할 수 있고, 새로 저장하면 마지막 결과로 바뀌어요."),
]


def build_mbti_test():
    """2026-12-18 대표 지시: MBTI 여행 성향 테스트 독립 페이지. 사이트 CSS와 섞이지 않게 테스트 자체 스타일로 만들고,
    머리말(SEO 메타·구조화 데이터·GA·GTM)만 사이트 공통을 쓴다."""
    src_p = os.path.join(ROOT, "scripts/mbti_test/src.html")
    if not os.path.exists(src_p):
        return
    p = PAGES[MBTI_FILE]
    src = open(src_p, encoding="utf-8").read()
    # 2026-12-18: 일정 받기 여행지를 K링크 국내 전체로(명소 6곳 이상인 지역). 장소 = [이름, 종류, 머무는 시간, 입장료, 위도, 경도, K링크 id]
    kp, _ = klink_places()
    ovr = set()
    try:
        ovr = set(json.load(open(os.path.join(KLINK_DIR, "overseas.json"), encoding="utf-8"))["regions"])
    except Exception:
        pass
    pl = {}
    for q in kp:
        if q["r"] in ovr or q["r"] not in KLINK_REGIONS:
            continue
        pl.setdefault(q["r"], []).append([q["n"]["ko"], q["c"], q.get("h") or 1, q.get("cost") or 0, round(q["lat"], 4), round(q["lng"], 4), q["id"]])
    pl = {r: v for r, v in pl.items() if sum(1 for x in v if x[1] != "food") >= 6}
    places = json.dumps(pl, ensure_ascii=False, separators=(",", ":"))
    rname = json.dumps({r: KLINK_REGIONS[r][0] for r in pl}, ensure_ascii=False, separators=(",", ":"))
    MBTI_N[0] = len(pl)
    types = re.findall(r"(\w{3}):\{id:'\w{3}',mb:\['(\w{4})', '(\w{4})'\],name:'([^']+)'.*?one:'([^']+)'", src)
    rows = "".join(f"<tr><th>{a} · {b}</th><td>{esc(n)}</td><td>{esc(o)}</td></tr>" for _, a, b, n, o in types)
    seo = f"""<section class="seo" aria-labelledby="seo-h">
<style>.seo{{margin-top:28px;background:var(--card);border-radius:24px;padding:22px 18px;font-size:15px;line-height:1.7}}.seo h2{{font-size:22px;margin:22px 0 8px}}.seo h2:first-child{{margin-top:0}}
.seo table{{width:100%;border-collapse:collapse;font-size:14px}}.seo th,.seo td{{text-align:left;vertical-align:top;padding:8px 6px;border-top:1px solid var(--line)}}.seo th{{white-space:nowrap;color:var(--brand)}}
.seo ul{{padding-left:1.1em;margin:0}}.seo details{{border-top:1px solid var(--line);padding:10px 0}}.seo summary{{font-weight:700;cursor:pointer}}.seo .tm{{font-size:13px;color:var(--sub);margin-top:16px}}
.wrap:has(#v-intro:not(.on)) .seo{{display:none}}</style>
<h2 id="seo-h">MBTI 여행 성향 테스트는 이렇게 진행돼요</h2>
<p>여행에서 겪는 12가지 상황에 네 가지 답 중 하나를 고르면 끝나요. 질문은 MBTI의 4가지 축마다 3문항씩이고, 답에 따라 <b>16가지 MBTI 코드</b>와 <b>8가지 여행 떠몽이</b> 유형이 나와요. 결과가 내 성향과 맞으면 저장하고, <a href="/klink/">K링크</a>에서 여행 계획을 세우면 K링크가 저장한 성향을 참고해 장소와 코스를 골라요.</p>
<h2>4가지 축이 여행에서 뜻하는 것</h2>
<ul><li><b>E · I</b> — 북적이는 핫플을 도는 액티브형인지, 조용히 쉬는 힐링형인지</li><li><b>S · N</b> — 검증된 인기 명소를 고르는지, 새로운 풍경을 찾는지</li><li><b>T · F</b> — 시간과 가성비를 따지는지, 분위기와 감성을 따지는지</li><li><b>J · P</b> — 일정표를 미리 짜는지, 그날 기분대로 움직이는지</li></ul>
<h2>MBTI별 여행 떠몽이 8가지</h2>
<div style="overflow-x:auto"><table><thead><tr><th>MBTI</th><th>떠몽이</th><th>여행 스타일</th></tr></thead><tbody>{rows}</tbody></table></div>
<h2>자주 묻는 질문</h2>
{"".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in MBTI_FAQ)}
<p class="tm">이 테스트는 공식 MBTI 검사가 아니며, MBTI는 해당 상표권자의 등록 상표예요. 어라운드툴은 상표권자와 관련이 없어요. 일정의 경비는 예상값이라 실제와 다를 수 있어요.</p>
<p class="tm"><a href="/klink/">K링크 여행 일정 플래너</a> · <a href="/travel.html">여행 코스 가이드</a> · <a href="/">어라운드툴 홈</a></p>
</section>"""
    src = src.replace("__PLACES__", places).replace("__RNAME__", rname).replace("<!-- at:mbti-seo -->", seo)
    app = {"@type": "WebApplication", "name": p["name"], "url": url_of(MBTI_FILE), "applicationCategory": "EntertainmentApplication",
           "operatingSystem": "All", "inLanguage": "ko-KR", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"}}
    assets = assets_block(p, page_ld(p, [app, faq_ld(MBTI_FAQ)]))
    assets = re.sub(r'<link rel="stylesheet" href="/assets/site\.css[^"]*">\n', "", assets)
    head = (head_block(p) + '\n<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Jua&display=swap">\n' + assets)
    html = '<!DOCTYPE html>\n<html lang="ko">\n<head>\n' + head + "\n" + src.replace("<!-- at:mbti-head -->", "", 1)
    write(MBTI_FILE, html)


def build_404():
    p = PAGES["404.html"]
    links = "".join(row("/" + PAGES[s + ".html"]["file"], PAGES[s + ".html"]["name"] + " 계산기", "생활툴", "", None, "", None) for s in KEY_TOOLS[:6])
    content = f"""<header class="at-page-head">
  <h1>페이지를 찾을 수 없습니다</h1>
  <p class="lede">주소가 바뀌었거나 아직 공개하지 않은 페이지입니다. 검색하거나 아래 목록에서 찾아보세요.</p>
  <form action="/search.html" method="get" role="search" class="at-filter" style="padding:1rem 0 0;border:0">
    <label class="at-sr" for="nf-q">검색어</label><input id="nf-q" type="search" name="q" placeholder="계산기, 지역, 음식 이름으로 검색">
  </form>
</header>
<div class="at-page"><div class="at-prose"><h2>많이 찾는 페이지</h2></div><ul class="at-list">{links}
{row('/food.html', '전국 맛집 게시판', '맛집', 'food')}{row('/travel.html', '여행 가이드', '여행', 'trip')}{row('/sitemap.html', '전체 페이지 목록', '안내', 'etc')}</ul></div>"""
    html_ = page_shell(p, content, board=False, robots="noindex, follow")
    # 404 는 어느 경로에서든 열리므로 canonical·og:url 을 넣지 않음
    html_ = re.sub(r'<link rel="canonical"[^>]+>\n', "", html_)
    html_ = re.sub(r'<meta property="og:url"[^>]+>\n', "", html_)
    write("404.html", html_)


def build_sitemap_html():
    p = PAGES["sitemap.html"]
    secs = []
    for gid, gname, slugs in TOOL_GROUPS:
        items = "".join(f'<li><a href="/{s}.html">{esc(PAGES[s + ".html"]["name"])}</a></li>' for s in slugs)
        secs.append(f'<h2 class="at-sm-h">생활툴 · {esc(gname)} ({len(slugs)})</h2><ul class="at-cols">{items}</ul>')
    for rid, rname, rshort, gus in FOOD_AREAS:
        items = "".join(f'<li><a href="/{q["file"]}">{esc(q["name"])}</a>{" <small>(조사 중)</small>" if q["research"] else ""}</li>'
                        for pre, _ in gus for q in food_pages(pre))
        secs.append(f'<h2 class="at-sm-h">맛집 · {esc(rname)}</h2><ul class="at-cols">{items}</ul>')
    items = "".join(f'<li><a href="/{s}.html">{esc(n)}</a></li>' for s, n, _ in TRIP_PAGES)
    secs.append(f'<h2 class="at-sm-h">여행</h2><ul class="at-cols"><li><a href="/travel.html">여행 전체</a></li>{items}</ul>')
    items = "".join(f'<li><a href="/{s}.html">{esc(n)}</a></li>' for s, n in Q_GUIDES + GUIDE_PAGES)
    secs.append(f'<h2 class="at-sm-h">가이드</h2><ul class="at-cols"><li><a href="/etc.html">가이드·텍스트 도구</a></li>{items}</ul>')
    items = "".join(f'<li><a href="/{s}.html">{esc(n)}</a></li>' for s, n in INFO_PAGES)
    secs.append(f'<h2 class="at-sm-h">사이트 안내</h2><ul class="at-cols"><li><a href="/">홈</a></li><li><a href="/food.html">전국 맛집</a></li><li><a href="/tools.html">생활툴</a></li>{items}</ul>')
    n_idx = len([q for q in PAGES.values() if indexable(q)])
    content = f"""<header class="at-page-head"><h1>사이트맵</h1>
  <p class="lede">어라운드툴의 모든 페이지를 분류별로 모았습니다. 검색엔진용 목록은 <a href="/sitemap.xml">sitemap.xml</a>, AI 검색용 요약은 <a href="/llms.txt">llms.txt</a>에 있습니다.</p>
  <p class="meta"><span>계산기 {N_TOOLS}</span><span>맛집 게시판 {len(FOOD)}</span><span>공개 페이지 {n_idx}</span><span>갱신 {TODAY.replace('-', '.')}</span></p></header>
<div class="at-page"><div class="at-prose at-sitemap" style="max-width:none">{"".join(secs)}</div></div>
<style>.at-sitemap .at-cols{{columns:2 12rem;column-gap:1.5rem;padding-left:1.1rem}}.at-sitemap h3{{margin-top:1.75rem}}</style>"""
    write("sitemap.html", page_shell(p, content, board=False))


def build_redirects():
    for old, new in LEGACY_REDIRECTS.items():
        u = url_of(new)
        write(old, f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<title>페이지가 이동했습니다 | {NAME}</title>
<link rel="canonical" href="{u}">
<meta name="robots" content="noindex, follow">
<meta http-equiv="refresh" content="0; url=/{new}">
<script>location.replace('/{new}'+location.hash);</script>
</head>
<body>
<p>이 페이지는 <a href="/{new}">{u}</a>로 이동했습니다.</p>
</body>
</html>
""")


def mark_untouched_noindex():
    for f in ("Portfolio.dc.html", "categories-section.html"):
        if not os.path.exists(f):
            continue
        s = read(f)
        if 'name="robots"' not in s:
            s = re.sub(r"(<head[^>]*>)", r'\1\n<meta name="robots" content="noindex, nofollow">', s, count=1)
            write(f, s)


GOOGLE_HIDE_TAG = '<meta name="googlebot" content="noindex">\n'


def mark_google_hide():
    """2026-12-26 대표 승인: scripts/google_hide.json 의 글은 구글에서만 숨긴다. 모든 화면을 다 만든 뒤 맨 끝에 돌린다(여러 번 돌려도 같다)."""
    j = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "google_hide.json"), encoding="utf-8"))
    hide = {f for k, v in j.items() if k != "about" for f in v}
    for f in sorted(x for x in os.listdir(".") if x.endswith(".html")):
        s = open(f, encoding="utf-8", newline="").read()
        t = s.replace(GOOGLE_HIDE_TAG, "")
        if f in hide:
            t, k = re.subn(r'(<meta name="robots" content="index[^>]*>\n)', lambda m: m.group(1) + GOOGLE_HIDE_TAG, t, count=1)
            if not k:
                print("⚠ 구글에서 숨기지 못함:", f)
        if t != s:
            open(f, "w", encoding="utf-8", newline="").write(t)      # 표시 한 줄만 바꾼다


# ════════════════════════════════════════════════════════════════
# 8. sitemap.xml · feed.xml · llms.txt · 검색 색인
# ════════════════════════════════════════════════════════════════

def all_index_pages():
    order = ["index.html", "travel.html", "food.html", "tools.html", "etc.html"]
    ps = [PAGES[f] for f in order] + sorted([q for q in PAGES.values() if q["file"] not in order], key=lambda q: q["file"])
    return [q for q in ps if indexable(q)]


GUIDE_GROUPS = [
    ("세금·연말정산", ("연말정산", "세액공제", "소득공제", "부가세", "종합소득", "세금", "양도", "재산세", "종부세", "고향사랑", "증여세", "연금저축")),
    ("노동·급여", ("최저임금", "퇴직", "실업급여", "연차", "주휴", "4대보험", "급여", "육아휴직", "성과급", "근로장려금")),
    ("부동산·주거", ("전세", "전입", "부동산", "취득세", "중개", "평수", "인테리어", "실거래", "청약")),
]


def guide_hub_list(s):
    """기타(가이드) 게시판에 모든 생활 가이드를 분류별·최신순으로 보여 줍니다."""
    groups = {name: [] for name, _ in GUIDE_GROUPS}
    groups["생활·건강·여행"] = []
    for g in sorted(GUIDES, key=lambda x: x.get("date", ""), reverse=True):
        order = [GUIDE_GROUPS[2], GUIDE_GROUPS[0], GUIDE_GROUPS[1]]  # 부동산 키워드를 먼저 봄 (전세·실거래 글이 세금으로 가지 않게)
        name = next((n for n, keys in order if any(k in g["title"] for k in keys)), "생활·건강·여행")
        groups[name].append(g)
    secs = ""
    for name, items in groups.items():
        if not items:
            continue
        li = "".join(f'<li><a href="/guide-{g["slug"]}.html" title="{esc(g["title"])}">{esc(re.sub(r"\s*\(.*?\)$", "", re.split(r"(?<=\?) ", g["title"].split(" — ")[0])[0]))}</a></li>' for g in items)
        secs += f'<section class="grp grp-guide"><h2>{esc(name)}<span class="c">{len(items)}</span></h2><ul>{li}</ul></section>'
    extra = ('<section class="grp"><h2>연도별 정리·사이트 안내<span class="c">3</span></h2><ul>'
             '<li><a href="/guide_2026_wage.html">2026 최저임금·노동법</a></li><li><a href="/guide_2026_tax.html">2026 세금·연말정산</a></li>'
             '<li><a href="/about.html">사이트 소개</a></li></ul></section>')
    block = f'<div class="at-guides">{secs}{extra}</div>'
    s = re.sub(r'<div class="at-guides">.*?</div>\s*', "", s, flags=re.S)
    s = re.sub(r"<!-- at:guides -->.*?<!-- /at:guides -->", "", s, flags=re.S)
    s = re.sub(r'<section class="grp">\s*<h2>정보 및 가이드.*?</section>', "", s, count=1, flags=re.S)
    s = s.replace('<section class="faq">', block + '\n<section class="faq">', 1)
    s = re.sub(r'<span class="n">텍스트 3 · 가이드 \d+</span>', f'<span class="n">텍스트 3 · 가이드 {len(GUIDES)}</span>', s)
    s = s.replace("<h1>기타</h1>", "<h1>생활 가이드</h1>").replace("글자수·맞춤법 검사와 <b>연도별 제도 가이드</b>, 사이트 안내를 모았습니다.", "세금·노동·부동산·생활 제도를 <b>질문에 바로 답하는 가이드</b>로 정리했습니다. 글자수·맞춤법 검사 도구도 여기 있습니다.")
    s = re.sub(r"계산기와 실용 도구 <b>\d+개</b>", f"계산기와 실용 도구 <b>{N_TOOLS}개</b>", s)
    return s


def trip_hub_list(s):
    """여행 게시판: 모든 여행 글을 국내·해외로 나눠 카드로 보여 줍니다."""
    trips = [q for q in PAGES.values() if q.get("section") == "trip"]
    def card(q):
        cls = "d-dom" if q.get("kind") == "국내" else "d-abr"
        first = re.split(r"(?<=다)\.\s", q.get("desc", ""), maxsplit=1)[0].rstrip(".")
        first = re.sub(r"^\S+ 여행 코스를 (.*)로 정리했습니다$", r"\1 코스", first)
        first = re.sub(r"^\S+ (.*)(을|를) 정리했습니다$", r"\1", first)
        return (f'<a class="dest {cls}" href="/{q["file"]}"><h3>{esc(q["name"].replace(" 여행", ""))}</h3>'
                f'<p>{esc(first)}</p><span class="go">코스·예산 보기</span></a>')
    dom = [q for q in trips if q.get("kind") == "국내"]
    abr = [q for q in trips if q.get("kind") != "국내"]
    block = (f'<div class="at-trips"><h2 class="sec">국내 <span class="c">{len(dom)}</span></h2><div class="dests">{"".join(card(q) for q in dom)}</div>'
             f'<h2 class="sec">해외 <span class="c">{len(abr)}</span></h2><div class="dests">{"".join(card(q) for q in abr)}</div></div>\n')
    s = re.sub(r'<div class="at-trips">.*?</div></div>\n?', "", s, flags=re.S)
    s = re.sub(r'<h2 class="sec">국내</h2>.*?(?=<h2 class="sec">여행 도구</h2>)', "", s, count=1, flags=re.S)
    s = s.replace('<h2 class="sec">여행 도구</h2>', block + '<h2 class="sec">여행 도구</h2>', 1)
    s = re.sub(r'<span class="n">국내 \d+곳 · 해외 \d+곳(?: · 도구 \d+종)?</span>', f'<span class="n">국내 {len(dom)}곳 · 해외 {len(abr)}곳</span>', s)
    s = re.sub(r'<div class="note">\s*<b>목적지는 계속 늘려갑니다\.</b>.*?</div>', "", s, flags=re.S)
    return s


def first_added():
    """파일이 처음 저장소에 올라간 시각(업로드 순서). 아직 안 올라간 파일은 빠짐."""
    import subprocess
    out = subprocess.run(["git", "log", "--diff-filter=A", "--format=@%ct", "--name-only", "--", "*.html"],
                         capture_output=True, text=True).stdout
    res, ts = {}, None
    for line in out.splitlines():
        if line.startswith("@"):
            ts = int(line[1:])
        elif line.strip() and ts is not None:
            res.setdefault(line.strip(), ts)  # 로그는 최신순 → 가장 오래된 추가가 마지막에 덮어써야 함
            res[line.strip()] = ts
    return res


def git_date(f):
    import subprocess
    try:
        d = subprocess.run(["git", "log", "-1", "--format=%cs", "--", f], capture_output=True, text=True).stdout.strip()
        return d or None
    except Exception:
        return None


def sitemap_images(file):
    """본문(article)에 들어간 사진·설명 이미지를 이미지 사이트맵으로 알립니다."""
    path = os.path.join(_ROOT, file)
    if not os.path.exists(path):
        return ""
    soup = BeautifulSoup(open(path, encoding="utf-8").read(), "html.parser")
    seen, out = set(), []
    for img in soup.select("article img, main figure img"):
        src = img.get("src") or ""
        if not src.startswith("/assets/") or src in seen or src.endswith(".svg"):
            continue
        seen.add(src)
        out.append(f"    <image:image><image:loc>{SITE}{html.escape(src)}</image:loc></image:image>\n")
    return "".join(out[:20])


_BH_PATH = os.path.join(_ROOT, "scripts", "body_hashes.json")


def body_hash(s):
    """2026-12-23: 글 내용(보이는 글과 사진)만 본다. 표 모양·자동으로 붙는 묶음(<!-- at:auto --> … <!-- /at:auto -->)만 바뀐 날은 수정일로 치지 않는다."""
    a, b = s.find("<!-- /at:top -->"), s.find("<!-- at:bottom -->")
    body = s[a:b] if a >= 0 and b > a else s
    body = re.sub(r"<!-- at:auto -->.*?<!-- /at:auto -->", "", body, flags=re.S)
    pics = re.findall(r'<img[^>]+src="([^"?]+)', body)
    body = re.sub(r"<(script|style)\b.*?</\1>", " ", body, flags=re.S)
    body = re.sub(r"\s+", "", re.sub(r"<!--.*?-->|<[^>]+>", " ", body, flags=re.S))
    return _hl.md5((body + "|" + "|".join(pics)).encode("utf-8")).hexdigest()[:16]


def body_date(file):
    """사이트맵 수정일: 공통 영역(상단·하단)을 뺀 본문이 실제로 바뀐 날만 갱신합니다."""
    global _BH
    if "_BH" not in globals():
        try:
            _BH = json.load(open(_BH_PATH, encoding="utf-8"))
        except Exception:
            _BH = {}
    path = os.path.join(_ROOT, file)
    if not os.path.exists(path):
        return None
    h = body_hash(open(path, encoding="utf-8").read())
    old = _BH.get(file)
    if old and (old.get("h") == h or os.environ.get("BH_KEEP")):   # BH_KEEP=1: 화면 틀만 바꾼 날, 수정일은 그대로 두고 값만 새로 적는다
        old["h"] = h
        return old["d"]
    d = (old and git_date(file)) or git_date(file) or None
    if old:  # 본문이 바뀜 → 오늘(한국 날짜)
        import datetime as _dt
        d = (_dt.datetime.utcnow() + _dt.timedelta(hours=9)).strftime("%Y-%m-%d")
    _BH[file] = {"h": h, "d": d}
    return d


def build_sitemap_xml():
    urls = []
    for q in all_index_pages():
        lm = max(filter(None, [body_date(q["file"]), q["date"]]))
        urls.append(f"  <url>\n    <loc>{url_of(q['file'])}</loc>\n    <lastmod>{lm}</lastmod>\n{sitemap_images(q['file'])}  </url>")
    # K링크(여행 일정 플래너, 2026-11-12부터 색인 대상): 별도 빌드 파일이라 PAGES 밖에 있다
    if os.path.exists("klink/index.html"):
        urls.insert(1, f"  <url>\n    <loc>{SITE}/klink/</loc>\n    <lastmod>{TODAY}</lastmod>\n  </url>")
    try:
        json.dump(globals().get("_BH", {}), open(_BH_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=0, sort_keys=True)
    except Exception:
        pass
    write("sitemap.xml", f"""<?xml version="1.0" encoding="UTF-8"?>
<!-- aroundtool.com · scripts/build.py 가 생성 · {TODAY} · {len(urls)} URL -->
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">
{chr(10).join(urls)}
</urlset>
""")
    return len(urls)


def build_feed():
    items = []
    # 2026-12-29 대표 지시: 전체 주소는 sitemap.xml 이 맡고, feed 는 '최근에 쓰거나 고친 글'만 담는다 (구글 권고).
    # 기준일 = 사이트맵 수정일과 같은 값(본문이 실제로 바뀐 날, 없으면 발행일). 최신순 FEED_MAX 개.
    FEED_MAX = 30
    def _mod(q):
        return max(filter(None, [body_date(q["file"]), q["date"]]))
    ps = sorted([q for q in all_index_pages() if q["section"] in ("food", "trip", "guide", "tools", "connect")],
                key=lambda q: (_mod(q), q["file"]), reverse=True)[:FEED_MAX]
    for q in ps:
        d = datetime.strptime(_mod(q), "%Y-%m-%d").replace(hour=9, tzinfo=KST)
        cat = {"food": "맛집", "trip": "여행", "guide": "가이드", "tools": "생활툴", "connect": "추천 모음"}[q["section"]]
        items.append(f"""    <item>
      <title>{esc(q['title'])}</title>
      <link>{url_of(q['file'])}</link>
      <guid isPermaLink="true">{url_of(q['file'])}</guid>
      <category>{cat}</category>
      <description>{esc(q['desc'])}</description>
      <pubDate>{format_datetime(d)}</pubDate>
    </item>""")
    now = datetime.now(KST)   # 빌드한 시각 (TODAY 는 고정값이라 feed 갱신 신호가 되지 못했다)
    write("feed.xml", f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>{NAME} — 생활 계산기·전국 맛집·여행 가이드</title>
    <link>{SITE}/</link>
    <atom:link href="{SITE}/feed.xml" rel="self" type="application/rss+xml"/>
    <description>{esc(PAGES['index.html']['desc'])}</description>
    <language>ko</language>
    <lastBuildDate>{format_datetime(now)}</lastBuildDate>
{chr(10).join(items)}
  </channel>
</rss>
""")


def build_llms():
    lines = [f"# {NAME} (aroundtool.com)", "",
             f"> 무료 생활 계산기 {N_TOOLS}종과, 광고·협찬을 배제하고 선정 근거를 밝힌 전국 {N_GU}개 지역 맛집 {N_PLACES}곳 기록, 국내외 여행 코스·예산 가이드를 제공하는 한국어 사이트입니다. 회원가입 없이 모든 페이지를 볼 수 있습니다.",
             "", f"- 최종 갱신: {TODAY}", f"- 전체 페이지 목록: {SITE}/sitemap.html", f"- 편집 방침: {SITE}/editorial.html", "",
             "## 인용 시 유의사항", "",
             "- 계산 결과는 **참고용 추정치**이며 법적 효력이 없습니다. 각 계산기 페이지에 계산식과 기준 연도가 적혀 있습니다.",
             "- 맛집 정보의 가격·영업시간·휴무는 2026년 8월 조사 기준이며 변동될 수 있습니다.",
             "- \"확인 필요\"로 표시된 항목은 검증되지 않은 정보입니다.", "",
             "## 맛집 선정 기준", "",
             "리뷰 개수가 아니라 재방문 언급을 봅니다. 다이닝코드 지역 랭킹, 미쉐린 가이드, 중소벤처기업부 백년가게, 지자체 공식 지정처럼 광고비로 살 수 없는 근거와 교차 확인합니다. 협찬·체험단·원고료 표기가 있는 글은 근거에서 제외하고, 단점도 함께 적습니다.", ""]
    lines += ["## 생활 계산기", ""]
    for gid, gname, slugs in TOOL_GROUPS:
        lines.append(f"### {gname}")
        for s in slugs:
            q = PAGES[s + ".html"]
            lines.append(f"- [{q['name']}]({url_of(q['file'])}): {q['desc']}")
        lines.append("")
    lines += ["## 지역별 맛집 모아보기", ""] + [f"- [{PAGES[pre + '.html']['title']}]({SITE}/{pre}.html)" for _, _, _, gus in FOOD_AREAS for pre, _ in gus] + [""]
    lines += ["## 지역별 맛집", ""]
    for rid, rname, rshort, gus in FOOD_AREAS:
        lines.append(f"### {rname}")
        for pre, gu in gus:
            for q in food_pages(pre):
                if not q["research"]:
                    lines.append(f"- [{q['name']}]({url_of(q['file'])})" + (f" — {q['count']}곳" if q["count"] else ""))
        lines.append("")
    lines += ["## 여행", ""] + [f"- [{n}]({SITE}/{s}.html): {PAGES[s + '.html']['desc']}" for s, n, _ in TRIP_PAGES] + [""]
    lines += ["## 가이드", ""] + [f"- [{PAGES[s + '.html'].get('title') or n}]({SITE}/{s}.html)" for s, n in Q_GUIDES + GUIDE_PAGES] + [""]
    if SHOP_LIVE:
        lines += ["## 추천 모음 — 제품 추천·여행 추천", ""]
        lines += [f"- [{q['title']}]({url_of(q['file'])})" for q in SHOP_LIVE] + [""]
    write("llms.txt", "\n".join(lines))


# 2026-12-23 대표 컨펌 F3·F4: 평소 말로 찾기 + 여행지를 조건으로 고르기. 글 본문에 그 말이 충분히 나오는지로 정한다.
THEME_RX = {
    "kid": r"아이(?:와|랑|가|도|를| |·)|어린이|유아|가족", "par": r"부모님|어르신|휠체어|효도", "free": r"무료\s?(?:관람|입장|개방|이용|전망)|(?:입장|관람)(?:료)?(?:은|는|도)?\s?(?:모두 )?무료",
    "rain": r"비 오는|비가 오|실내|우천", "snow": r"눈썰매|눈꽃|스키|썰매", "lny": r"설 연휴|설날|명절", "date": r"데이트|연인|커플|야경",
    "night": r"야경|밤바다|야시장|조명", "spa": r"온천|스파|찜질", "win": r"겨울|눈꽃|스키|동계", "solo": r"혼자|1인 여행|혼밥", "sun": r"해돋이|일출|해맞이",
    "day": r"당일치기|당일 (?:코스|여행|일정)|당일로", "ski": r"스키장|스키(?!야키|야)|스노보드", "spr": r"벚꽃|유채|봄꽃|매화|봄 ?여행", "sum": r"해수욕|물놀이|피서|여름 ?여행", "aut": r"단풍|억새|가을 ?여행",   # 12-24 F22
}
THEME_MIN = {"free": 2, "kid": 4, "win": 4, "rain": 2, "night": 3, "date": 3, "day": 2, "ski": 5, "spr": 4, "sum": 4, "aut": 4}
_TH = {}


def page_themes(f):
    """{주제: 세기}. 세기 = 본문에 나온 횟수(제목·설명에 있으면 크게)."""
    if f in _TH:
        return _TH[f]
    out = {}
    if os.path.exists(f):
        s = read(f)
        a, b = s.find("<!-- /at:top -->"), s.find("<!-- at:bottom -->")
        body = re.sub(r"<!-- at:auto -->.*?<!-- /at:auto -->|<(script|style)\b.*?</\1>", " ", s[a:b] if a >= 0 < b else s, flags=re.S)
        t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body))
        q = PAGES.get(f, {})
        head = f"{q.get('name', '')} {q.get('title', '')} {q.get('desc', '')}"
        for k, rx in THEME_RX.items():
            n = len(re.findall(rx, t)) + 6 * len(re.findall(rx, head))
            if n >= THEME_MIN.get(k, 2):
                out[k] = min(n, 40)
    _TH[f] = out
    return out


def trip_flags(f):
    """여행 목록 조건: 글 제목·설명·소제목에 적힌 기간(당일·1박 2일…)과 계절·동행."""
    if not os.path.exists(f):
        return []
    s = read(f)
    a, b = s.find("<!-- /at:top -->"), s.find("<!-- at:bottom -->")
    body = re.sub(r"<!-- at:auto -->.*?<!-- /at:auto -->", " ", s[a:b] if a >= 0 < b else s, flags=re.S)
    q = PAGES.get(f, {})
    t = " ".join([q.get("name", ""), q.get("title", ""), q.get("desc", "")] + [re.sub(r"<[^>]+>", " ", x) for x in re.findall(r"<h[1-4][^>]*>(.*?)</h[1-4]>", body, re.S)])
    out = ["day"] if re.search(r"당일", t) else []
    ns = {int(x) for x in re.findall(r"(\d)박\s?\d일", t)}
    out += [f"n{n}" for n in (1, 2, 3) if n in ns] + (["n4"] if any(n > 3 for n in ns) else [])
    th = page_themes(f)
    out += [k for k in ("win", "kid", "spa", "night") if re.search(THEME_RX[k], t) or (k == "kid" and th.get(k, 0) >= 5)]
    return out


def build_suggest(items):
    """2026-12-23 F2: 검색창 자동 후보용 가벼운 목록 [이름, 주소, 묶음]. 추천 모음은 넣지 않는다(광고 글이 먼저 뜨지 않게)."""
    sec = {"생활툴": "계산기", "K링크 장소": "K링크"}
    keep = [[x["t"].replace(" 지도에서 일정 짜기", " 지도"), x["u"], sec.get(x["s"], x["s"])] for x in items if x["s"] in ("맛집", "생활툴", "여행", "가이드", "K링크 장소")]
    try:
        pop = json.load(open(os.path.join(ROOT, "scripts/hub_popular.json"), encoding="utf-8"))["impressions"]
    except Exception:
        pop = {}
    try:   # 2026-12-24 F17: 사이트 검색용 K링크 장소(해외 포함)
        kp = json.load(open(os.path.join(ROOT, "scripts/klink/build/places.json"), encoding="utf-8"))
        sp = json.load(open(os.path.join(ROOT, "story/places.json"), encoding="utf-8")) if os.path.exists(os.path.join(ROOT, "story/places.json")) else {}
        sp.update({q["id"]: [q["n"].get("ko") or q["n"].get("en"), q["r"]] for q in kp})   # 이야기 쪽 목록에는 맛집이 있고 해외가 없다
        write("assets/search-places.json", json.dumps(sp, ensure_ascii=False, separators=(",", ":")))
    except FileNotFoundError:
        pass
    keep.sort(key=lambda x: -pop.get(x[1].strip("/").replace(".html", ""), 0))
    write("assets/suggest.json", json.dumps(keep, ensure_ascii=False, separators=(",", ":")))


EV_ALIAS = {"Stray Kids": "스트레이키즈 스키즈", "방탄소년단": "BTS 비티에스 방탄", "아이브": "IVE", "에이티즈": "ATEEZ", "투모로우바이투게더": "TXT 투바투", "엔하이픈": "ENHYPEN", "NCT WISH": "엔시티 위시", "BOYNEXTDOOR": "보이넥스트도어 보넥도",
            "베이비몬스터": "BABYMONSTER 베몬", "빅뱅": "BIGBANG", "아이유": "IU", "제로베이스원": "ZB1 제베원", "캣츠아이": "KATSEYE", "플레이브": "PLAVE", "태연": "TAEYEON 소녀시대", "마마무": "MAMAMOO", "에픽하이": "EPIK HIGH", "씨엔블루": "CNBLUE",
            "슈퍼주니어": "슈주", "골든디스크": "시상식 골디", "EXO": "엑소", "온유": "ONEW 샤이니", "태용": "TAEYONG NCT", "킥플립": "KICKFLIP"}


def event_items():
    """2026-12-24 F21 (대표 컨펌): K링크 행사·K팝 공연을 사이트 검색에서도 찾는다. e=끝나는 날(지나면 search.js 가 뺀다), b=시작하는 날(가까운 것부터)."""
    import datetime as dt
    f = os.path.join(KLINK_DIR, "events.json")
    if not os.path.exists(f):
        return []
    R = json.load(open(os.path.join(KLINK_DIR, "regions.json"), encoding="utf-8"))
    nm = {x["id"]: x["name"] for x in (R if isinstance(R, list) else R.values())}
    out = []
    for x in json.load(open(f, encoding="utf-8")):
        ev, r = x["ev"], nm.get(x["r"], "")
        if ev.get("s"):
            a, b = (dt.date.fromisoformat(ev[k]) for k in ("s", "e"))
            when = f"{a.year}년 {a.month}월 {a.day}일" + ("" if a == b else f"~{b.day}일" if a.month == b.month else f"~{b.month}월 {b.day}일")
        else:
            when = "날짜 발표 전"
        al = " ".join(v for k, v in EV_ALIAS.items() if k.lower() in x["n"]["ko"].lower())
        it = {"t": x["n"]["ko"], "u": f'/klink/#{x["id"]}', "d": " · ".join(filter(None, [when, r, x["d"]["ko"]])), "s": "행사·공연",
              "k": f'{r} {"K팝 케이팝 콘서트 공연" if ev.get("kp") else "행사 축제"} {al}'.strip()}
        if ev.get("s"):
            it["b"], it["e"] = ev["s"], ev["e"]
        out.append(it)
    return out


def build_search_index():
    items = []
    for q in all_index_pages():
        if q["file"] in ("sitemap.html",):
            continue
        k = " ".join(filter(None, [q.get("region_name"), q.get("gu"), q.get("cat"), q.get("group_name"), q.get("kind")]))
        sec = {"food": "맛집", "gu": "맛집", "tools": "생활툴", "trip": "여행", "guide": "가이드", "info": "사이트 안내", "connect": "추천 모음"}.get(q["section"], "안내")
        title = q["name"] + (" 계산기" if q["section"] == "tools" and "계산" not in q["name"] and "생성" not in q["name"] and "검사" not in q["name"] and "세기" not in q["name"] and "운세" not in q["name"] else "")
        if q["section"] in ("home",) or q["section"].startswith("hub"):
            title = q["title"]
        _r = nx().reg.get(q["file"])
        if _r:
            k = f'{nx().R[_r]["name"]} {k}'
        if q["section"] in ("food", "gu") and q["file"] in nx().P:
            title = nx().name(q["file"])
        items.append({"t": title, "u": "/" + ("" if q["file"] == "index.html" else q["file"]), "d": q["desc"], "s": sec, "k": k})
        if q["section"] in ("trip", "food", "gu", "guide"):
            th = dict(page_themes(q["file"]))
            if q["section"] != "trip":      # 무료·비 오는 날은 여행 글에서만 뜻이 있다
                th = {k: v for k, v in th.items() if k not in ("free", "rain", "win", "night", "day", "ski", "spr", "sum", "aut")}
            if th:
                items[-1]["h"] = th
    # 2026-12-23 U2: K링크 지역(지도로 바로 가기). r=지역 id, n=이름 — 장소 검색에도 지역 이름으로 쓴다
    _R = json.load(open(os.path.join(KLINK_DIR, "regions.json"), encoding="utf-8"))
    for x in (_R if isinstance(_R, list) else _R.values()):
        items.append({"t": f"{x['name']} 지도에서 일정 짜기", "u": f"/klink/#{x['id']}", "d": "", "s": "K링크 장소", "k": x["name"], "r": x["id"], "n": x["name"]})
    items += event_items()
    write("assets/search-index.json", json.dumps(items, ensure_ascii=False, separators=(",", ":")))
    build_suggest(items)
    return len(items)


# ════════════════════════════════════════════════════════════════
# 실행
# ════════════════════════════════════════════════════════════════

def hub_v2_data():
    """카테고리 첫 화면 새 틀(hub_v2)에 넘길 여행·가이드 목록 (2026-11-19)."""
    trips = [(q["name"].replace(" 여행", ""), "/" + q["file"], "국내" if q.get("kind") == "국내" else "해외")
             for q in PAGES.values() if q.get("section") == "trip"]
    order = [GUIDE_GROUPS[2], GUIDE_GROUPS[0], GUIDE_GROUPS[1]]
    guides = []
    for g in sorted(GUIDES, key=lambda x: x.get("date", ""), reverse=True):
        name = next((n for n, keys in order if any(k in g["title"] for k in keys)), "생활·건강·여행")
        short = re.sub(r"\s*\(.*?\)$", "", re.split(r"(?<=\?) ", g["title"].split(" — ")[0])[0])
        guides.append((short, f"/guide-{g['slug']}.html", name))
    text_tools = [("글자수 세기", "/character_counter.html", None), ("맞춤법 검사", "/spell_checker.html", None), ("띄어쓰기 검사", "/spacing_checker.html", None)]
    text_tools = [t for t in text_tools if os.path.exists(os.path.join(ROOT, t[1].lstrip("/")))]
    return {"trips": trips, "guides": guides, "text_tools": text_tools, "flags": {u: trip_flags(u.lstrip("/")) for _, u, _ in trips}}


def main():
    try:   # 2026-12-19: K링크 테마 탭 데이터(이야기 최근 인기 여행지)
        import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'klink_themes.py')], check=False)
    except Exception as ex:
        print('klink_themes 실패', ex)
    for slug in CALCS:
        build_calc(slug)
    for q in SHOP:
        build_connect_post(q)
    build_connect_hub()
    for g in GUIDES:
        build_qguide(PAGES[f"guide-{g['slug']}.html"])
    for _, _, _, gus in FOOD_AREAS:
        for pre, _ in gus:
            build_gu_hub(PAGES[pre + ".html"])
    generated = {pre + ".html" for _, _, _, gus in FOOD_AREAS for pre, _ in gus} | {"index.html", "food.html", "tools.html", "search.html", "404.html", "sitemap.html", "connect.html"} | {s + ".html" for s in CALCS} | {q["file"] for q in SHOP} | {f"guide-{g['slug']}.html" for g in GUIDES} | {MBTI_FILE}
    for f, p in PAGES.items():
        if f in generated or f in UNTOUCHED:
            continue
        transform_existing(p)
    inject_spots()
    build_klink_data()
    inject_klink_course()
    inject_klink_preview()
    link_phones()
    trip_dates()
    build_home()
    build_food_hub()
    build_tools_hub()
    build_search()
    build_404()
    build_mbti_test()
    build_sitemap_html()
    build_redirects()
    mark_untouched_noindex()
    n = build_sitemap_xml()
    build_feed()
    build_llms()
    m = build_search_index()
    import hub_v2; hub_v2.run(ROOT, hub_v2_data())
    import calc_fields; print('이어지는 계산기 칸', *calc_fields.run(ROOT, write))   # 2026-12-29 E28
    import hub_tools_data; print('견주기·맛집 자료', *hub_tools_data.run(ROOT, write))   # 2026-12-28 F38·F39
    import carry_data; print('비행기 물건', carry_data.build(ROOT))   # 2026-12-29 F53
    import trip_jump; print('여행으로 잇기', *trip_jump.run(ROOT, write))   # 2026-12-29 R32
    import way_table; print('이동 시간표·쉬는 요일 글, 걸어서 갈 볼거리 글·곳', *way_table.run(ROOT, write))   # 2026-12-29 R33~R35
    import main_link; print('대표 글로 잇기', sum(len(v) for v in main_link.run(ROOT, write).values()))   # 2026-12-29 R31
    for f in PAGES:      # 화면을 마지막으로 다듬은 뒤, 검색용 질문을 화면과 맞춘다
        if os.path.exists(f):
            s = open(f, encoding="utf-8").read()
            t = number_heads(faq_match(s))
            t = re.sub(r'(<p class="eyebrow">[^<]*?) · 카테고리 \d+(</p>)', r"\1\2", t)      # 2026-12-24 U17: 우리끼리 쓰던 번호는 읽는 사람에게 뜻이 없다
            if t != s:
                open(f, "w", encoding="utf-8").write(t)
    mark_google_hide()
    import rates as _rt; [print('✗ 기준값', x) for x in _rt.run()]   # 2026-12-28 U30 기준값 한곳(scripts/rates.json)
    import dead_links; print('없어진 바깥 링크', *dead_links.run(ROOT))   # 2026-12-28 C14
    import heads as _hd; print('글 속 소제목', *_hd.run())   # 2026-12-28 F42 찾기에서 글 속 그 자리로
    import saved_map as _sm; print('글과 K링크', *_sm.run())   # 2026-12-28 F41 담아 둔 글로 일정
    print('새 모양 쪽', LOOK.run())
    import css_split; print('모양 파일', *css_split.run(ROOT))   # 2026-12-28 U27 쪽 종류마다 쓰는 모양만
    print(f"shop_posts={len(SHOP)} live={len(SHOP_LIVE)}")
    print(f"pages={len(PAGES)} tools={N_TOOLS} food_boards={len(FOOD)} places={N_PLACES} gu={N_GU} sitemap={n} search={m}")


if __name__ == "__main__":
    main()
