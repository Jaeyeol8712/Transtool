# -*- coding: utf-8 -*-
"""2026-12-29 F53 비행기에 실어도 되나: 물건별 답. 글 두 쪽과 K링크 준비물이 같은 /assets/carry.json 을 읽는다.
c 들고 타기 · b 부치는 짐: o 돼요, c 조건 있음, x 안 돼요, q 확인 필요
근거(2026-12-29 확인): 인천국제공항 기내·위탁 제한 물품(airport.kr 905·906), 대한항공 운송 제한 물품, 국토교통부 반입금지 물품 안내,
정책브리핑 안내, 우리 글 guide-power-bank-airplane-rules·guide-carry-on-liquids-rules. 근거를 못 찾은 것은 q 로 둔다.
고친 뒤 python3 scripts/carry_data.py 로 다시 만든다."""
import json, os
LIQ = ['국제선은 용기 하나 100mL 이하, 1L 지퍼백 1개. 국내선은 제한이 없어요', 'International: containers up to 100 mL in one 1 L zip bag. No limit on domestic flights', '国际航班：单件不超过100毫升，装入1个1升密封袋。国内航班不限', '国際線は1容器100mL以下、1Lの透明袋1つまで。国内線は制限なし']
SPR = ['국제선은 100mL 이하. 부치는 짐은 불이 안 붙는 것만 1개 500mL, 모두 2L까지', 'Up to 100 mL in cabin. Checked: non-flammable only, 500 mL each, 2 L in total', '随身不超过100毫升。托运仅限不可燃，每件500毫升、共2升', '機内は100mL以下。預け荷物は不燃性だけ、1本500mL・合計2Lまで']
KN = ['부치는 짐에 넣어요', 'Put it in your checked bag', '请放入托运行李', '預け荷物に入れてください']
NO = ['비행기에 실을 수 없어요', 'Not allowed on the plane at all', '不能带上飞机', '飛行機に載せられません']
CAB = ['꼭 들고 타요. 부치는 짐에는 넣을 수 없어요', 'Carry it with you. Not allowed in checked bags', '必须随身携带，不能托运', '必ず機内へ。預け荷物には入れられません']
ASK = ['항공보안365나 항공사에 확인해 주세요', 'Please check with your airline', '请向航空公司确认', '航空会社に確認してください']
I = [
 (['보조배터리', 'Power bank', '充电宝', 'モバイルバッテリー'], ['배터리', '파워뱅크', '대용량배터리'], 'c', 'x', ['1인 2개까지, 1개 160Wh 이하. 100Wh가 넘으면 항공사 승인을 받아요. 비행기 안에서는 쓰거나 충전할 수 없어요', 'Up to 2 per person, 160 Wh each. Over 100 Wh needs airline approval. No use or charging on board', '每人最多2个，每个不超过160Wh，超过100Wh需航空公司批准。机上不能使用或充电', '1人2個まで、1個160Wh以下。100Whを超える物は航空会社の承認が必要。機内では使用も充電もできません']),
 (['카메라·노트북 여분 배터리', 'Spare camera/laptop battery', '备用相机·电脑电池', 'カメラ・PCの予備電池'], ['여분배터리', '교체용배터리', '리튬배터리', '드론배터리', '건전지'], 'c', 'x', ['100Wh 이하 1인 5개까지(대한항공 기준). 단자를 막아 들고 타요', 'Up to 5 per person, 100 Wh or less (Korean Air). Cover the terminals', '每人5个以内，100Wh以下（大韩航空标准），请保护端子', '100Wh以下を1人5個まで（大韓航空の基準）。端子を保護してください']),
 (['전자담배', 'E-cigarette', '电子烟', '電子タバコ'], ['액상담배', '아이코스', '글로', '릴', 'vape', '궐련형'], 'c', 'x', ['100Wh 이하만. 몸에 지니고 타고, 비행기 안에서 피우거나 충전할 수 없어요', '100 Wh or less, kept on you. No smoking or charging on board', '100Wh以下，随身携带。机上不能吸或充电', '100Wh以下。身につけて搭乗し、機内で使用・充電はできません']),
 (['라이터', 'Lighter', '打火机', 'ライター'], ['일회용라이터', '가스라이터', '지포'], 'c', 'x', ['1인 1개, 몸에 지녀요. 중국에서 떠나는 비행기는 아예 안 돼요', '1 per person, kept on you. Not allowed at all on flights from China', '每人1个，随身携带。从中国出发的航班完全不允许', '1人1個、身につけて。中国発の便では持ち込めません']),
 (['성냥', 'Matches', '火柴', 'マッチ'], [], 'c', 'x', ['1인 1개, 몸에 지녀요', '1 per person, kept on you', '每人1盒，随身携带', '1人1個、身につけて']),
 (['토치 라이터', 'Torch lighter', '防风喷射打火机', 'ターボライター'], ['터보라이터', '플라즈마라이터', '토치'], 'x', 'x', NO),
 (['샴푸·린스', 'Shampoo', '洗发水', 'シャンプー'], ['컨디셔너', '바디워시', '비누', '세면도구', '세면용품'], 'c', 'o', LIQ),
 (['치약', 'Toothpaste', '牙膏', '歯みがき粉'], ['칫솔'], 'c', 'o', LIQ),
 (['화장품(액체·크림)', 'Liquid cosmetics', '液体化妆品', '液体の化粧品'], ['스킨', '로션', '크림', '에센스', '파운데이션', '마스카라', '클렌징', '젤', '매니큐어', '쿠션', '마스크팩'], 'c', 'o', LIQ),
 (['선크림', 'Sunscreen', '防晒霜', '日焼け止め'], ['썬크림', '자외선차단제', '선스프레이'], 'c', 'o', LIQ),
 (['향수', 'Perfume', '香水', '香水'], [], 'c', 'o', LIQ),
 (['헤어스프레이·미스트', 'Hair spray', '发胶喷雾', 'ヘアスプレー'], ['스프레이', '데오드란트', '헤어왁스', '무스'], 'c', 'c', SPR),
 (['모기 퇴치제', 'Mosquito repellent', '驱蚊剂', '虫よけ'], ['모기약', '벌레퇴치제', '버물리', '모기스프레이'], 'c', 'c', ['몸에 바르는 것은 액체 기준대로 100mL 이하. 뿌리는 살충제는 안 돼요', 'Skin repellent follows the 100 mL liquid rule. Insecticide spray is not allowed', '涂抹型按液体规定不超过100毫升，杀虫喷雾不允许', '塗るタイプは液体の規定で100mL以下。殺虫スプレーは不可']),
 (['살충제', 'Insecticide spray', '杀虫剂', '殺虫剤'], ['에프킬라', '모기향스프레이'], 'x', 'x', NO),
 (['손소독제', 'Hand sanitizer', '免洗洗手液', '手指消毒液'], ['소독제', '알코올젤'], 'c', 'q', ['100mL 이하 용기로 1인 500mL까지 들고 타요. 부치는 짐은 항공사에 확인해요', 'Containers up to 100 mL, 500 mL per person in cabin. Ask your airline about checked bags', '随身单件100毫升以下，每人共500毫升。托运请向航空公司确认', '100mL以下の容器で1人500mLまで機内可。預け荷物は航空会社に確認']),
 (['물·음료수', 'Water and drinks', '水·饮料', '水・飲み物'], ['생수', '물', '커피', '주스', '텀블러', '음료'], 'c', 'o', LIQ),
 (['술', 'Alcohol', '酒', 'お酒'], ['소주', '와인', '위스키', '맥주', '막걸리', '사케', '양주'], 'c', 'c', ['들고 탈 때는 액체 100mL 기준. 부치는 술은 도수와 양에 제한이 있어 항공사에 확인해요', 'Cabin: 100 mL liquid rule. Checked alcohol has strength and volume limits, so ask your airline', '随身按100毫升液体规定。托运有度数和容量限制，请向航空公司确认', '機内は液体100mLの規定。預ける場合は度数と量に制限があるので航空会社に確認']),
 (['김치', 'Kimchi', '泡菜', 'キムチ'], ['젓갈', '반찬', '장아찌', '깍두기'], 'c', 'o', LIQ),
 (['고추장·된장', 'Gochujang and pastes', '辣椒酱·大酱', 'コチュジャン・味噌'], ['쌈장', '간장', '소스', '잼', '꿀', '참기름', '요거트', '푸딩', '마요네즈', '케첩'], 'c', 'o', LIQ),
 (['컵라면·과자', 'Instant noodles and snacks', '方便面·零食', 'カップ麺・お菓子'], ['라면', '과자', '빵', '초콜릿', '김', '햇반', '컵밥'], 'o', 'o', ['비행기에는 실을 수 있어요. 고기가 든 것은 도착하는 나라에서 못 들여오는 곳이 있어요', 'Fine on the plane. Some countries do not let in food with meat', '可以带上飞机。含肉食品有些国家不允许入境', '飛行機には載せられます。肉入りは持ち込めない国があります']),
 (['즉석 발열식품', 'Self-heating meals', '自热食品', '加熱剤つき食品'], ['발열도시락', '자가발열', '핫앤쿡', '발열팩', '자열라면'], 'x', 'x', NO),
 (['액체 약', 'Liquid medicine', '液体药', '液体の薬'], ['시럽', '물약', '안약', '인슐린', '렌즈세척액', '감기약'], 'o', 'o', ['여행에 필요한 만큼은 지퍼백 밖으로도 돼요. 처방전이나 약 이름이 보이게 챙겨 검색대에서 보여 줘요', 'What you need for the trip may go outside the zip bag. Show the label or prescription at security', '旅途所需的量可以不装密封袋，安检时出示药名或处方', '旅行に必要な量は袋の外でも可。薬の名前や処方箋を検査で見せてください']),
 (['알약·파스', 'Pills and patches', '药片·膏药', '錠剤・湿布'], ['진통제', '타이레놀', '비타민', '영양제', '밴드', '연고'], 'o', 'o', ['돼요. 처방약은 처방전을 함께 챙기면 좋아요', 'Fine. Bring the prescription for prescribed drugs', '可以。处方药建议携带处方', '大丈夫です。処方薬は処方箋もあると安心です']),
 (['분유·이유식', 'Baby milk and food', '奶粉·婴儿食品', '粉ミルク・離乳食'], ['아기우유', '모유', '유아식', '젖병'], 'o', 'o', ['아기와 함께 타면 필요한 만큼 100mL가 넘어도 돼요', 'With a baby, the amount you need may exceed 100 mL', '与婴儿同行时，所需的量可以超过100毫升', '赤ちゃんと一緒なら、必要な量は100mLを超えても可']),
 (['면세점 술·화장품', 'Duty-free liquids', '免税店液体', '免税店の液体'], ['면세품', '면세술', '면세화장품'], 'o', 'o', ['봉인된 봉투를 뜯지 말고 영수증과 함께 들고 타요. 갈아타는 공항은 규정이 다를 수 있어요', 'Keep the sealed bag unopened with the receipt. Transfer airports may differ', '密封袋不要拆开并保留收据。转机机场规定可能不同', '封をした袋は開けず、レシートと一緒に。乗り継ぎ空港では規定が違うことも']),
 (['칼', 'Knife', '刀', 'ナイフ・包丁'], ['과도', '식칼', '커터칼', '맥가이버칼', '스위스칼', '멀티툴', '캠핑칼', '도검'], 'x', 'o', KN),
 (['가위', 'Scissors', '剪刀', 'はさみ'], ['문구가위', '미용가위', '눈썹가위'], 'q', 'o', ['날 길이에 따라 달라요. 부치는 짐에 넣는 편이 안전해요', 'Depends on blade length. Checked bag is safer', '取决于刃长，建议放入托运行李', '刃の長さで変わります。預け荷物が安心です']),
 (['손톱깎이·족집게', 'Nail clippers and tweezers', '指甲剪·镊子', '爪切り・毛抜き'], ['손톱깍이', '핀셋', '바늘', '실', '반짇고리', '손톱정리'], 'o', 'o', ['둘 다 돼요', 'Both are fine', '都可以', 'どちらも可']),
 (['면도기', 'Razor', '剃须刀', 'かみそり'], ['안전면도기', '전기면도기', '면도날', '눈썹칼'], 'c', 'o', ['날이 덮인 안전면도기와 전기면도기는 돼요. 날이 드러난 것은 부치는 짐에', 'Safety and electric razors are fine. Open blades go in checked bags', '安全剃须刀和电动剃须刀可以，裸露刀片请托运', '安全かみそりと電気シェーバーは可。むき出しの刃は預け荷物へ']),
 (['수저·포크', 'Spoon and fork', '勺子·叉子', 'スプーン・フォーク'], ['숟가락', '젓가락', '병따개', '와인따개', '감자칼', '버터칼'], 'o', 'o', ['둘 다 돼요', 'Both are fine', '都可以', 'どちらも可']),
 (['우산', 'Umbrella', '雨伞', '傘'], ['장우산', '긴우산', '양산'], 'o', 'o', ['둘 다 돼요', 'Both are fine', '都可以', 'どちらも可']),
 (['망치·렌치 같은 공구', 'Tools (hammer, wrench)', '锤子·扳手等工具', '工具(ハンマー・レンチ)'], ['공구', '드라이버', '스패너', '펜치', '드릴', '톱', '육각렌치'], 'x', 'o', KN),
 (['골프채·야구방망이', 'Golf club, baseball bat', '高尔夫球杆·棒球棍', 'ゴルフクラブ・バット'], ['골프', '배트', '당구큐', '하키스틱'], 'q', 'o', ['부치는 짐으로 보내요. 큰 짐은 항공사에 미리 물어봐요', 'Send it as checked baggage. Ask the airline about large items', '请托运。大件请事先咨询航空公司', '預け荷物へ。大きい物は航空会社に確認']),
 (['등산스틱·스키', 'Trekking poles, skis', '登山杖·滑雪板', '登山ポール・スキー'], ['스틱', '스키폴', '스노보드', '낚싯대', '트레킹폴'], 'q', 'o', ['부치는 짐으로 보내는 편이 안전해요. 들고 타려면 항공사에 확인해요', 'Checked baggage is safer. Ask the airline before carrying on', '建议托运。随身携带请先向航空公司确认', '預け荷物が安心。機内に持ち込む場合は航空会社に確認']),
 (['호신용 스프레이·전기충격기', 'Pepper spray, stun gun', '防狼喷雾·电击器', '催涙スプレー・スタンガン'], ['호신용품', '너클', '삼단봉', '전자충격기', '가스총'], 'x', 'q', ['들고 탈 수 없어요. 부칠 때는 허가 서류가 필요한 것이 있어 항공사에 확인해요', 'Not in cabin. Some need permits when checked, so ask the airline', '不能随身携带。托运有些需要许可文件，请向航空公司确认', '機内不可。預ける場合も許可書類が必要な物があるので航空会社に確認']),
 (['부탄가스·캠핑 가스', 'Butane gas canister', '丁烷气罐', 'カセットガス'], ['이소가스', '가스통', '휴대용가스', '산소캔', '버너가스'], 'x', 'x', NO),
 (['캠핑 버너', 'Camping stove', '露营炉', 'キャンプ用バーナー'], ['버너', '가스버너', '스토브'], 'q', 'q', ASK),
 (['폭죽', 'Fireworks', '烟花爆竹', '花火'], ['불꽃놀이', '스파클라', '총알', '화약'], 'x', 'x', NO),
 (['휘발유·라이터 기름', 'Fuel, lighter fluid', '汽油·打火机油', 'ガソリン・ライターオイル'], ['기름', '등유', '지포오일', '알코올연료'], 'x', 'x', NO),
 (['페인트·락스', 'Paint, bleach', '油漆·漂白剂', 'ペンキ・漂白剤'], ['표백제', '시너', '신나', '세정제'], 'x', 'x', NO),
 (['노트북·태블릿', 'Laptop, tablet', '笔记本电脑·平板', 'ノートPC・タブレット'], ['아이패드', '맥북', '휴대폰', '카메라', '게임기', '닌텐도', '스마트폰'], 'o', 'q', ['배터리가 든 기기는 들고 타는 편이 안전해요. 부치려면 항공사에 확인해요', 'Devices with batteries are safer in the cabin. Ask the airline before checking them', '含电池的设备建议随身携带，托运请先确认', '電池入りの機器は機内が安心。預ける場合は航空会社に確認']),
 (['무선 고데기', 'Cordless hair iron', '无线卷发棒', 'コードレスヘアアイロン'], ['고데기', '무선고데기', '봉고데기'], 'q', 'q', ['배터리를 뺄 수 있는지에 따라 달라요. 항공사에 확인해요', 'Depends on whether the battery comes out. Ask your airline', '取决于电池能否取出，请向航空公司确认', '電池を外せるかで変わります。航空会社に確認']),
 (['전동 킥보드·스마트 캐리어', 'E-scooter, smart suitcase', '电动滑板车·智能行李箱', '電動キックボード・スマートスーツケース'], ['킥보드', '전동휠', '스마트캐리어', '전기자전거'], 'q', 'q', ASK),
 (['드라이아이스', 'Dry ice', '干冰', 'ドライアイス'], ['아이스팩', '보냉제', '얼음팩'], 'q', 'q', ASK),
 (['과일·채소·씨앗', 'Fruit, vegetables, seeds', '水果·蔬菜·种子', '果物・野菜・種'], ['사과', '귤', '망고', '농산물', '꽃', '모종'], 'q', 'q', ['나라마다 못 들여오는 것이 있어요. 도착하는 나라의 검역 안내를 확인해요', 'Many countries restrict these. Check quarantine rules at your destination', '许多国家限制入境，请确认目的地检疫规定', '国ごとに持ち込めない物があります。到着国の検疫を確認']),
 (['고기·햄·소시지', 'Meat, ham, sausage', '肉类·火腿·香肠', '肉・ハム・ソーセージ'], ['육포', '육류', '소시지', '햄', '순대', '만두'], 'q', 'q', ['한국으로 들어올 때는 못 가져와요. 다른 나라도 막는 곳이 많아 확인해요', 'Not allowed into Korea. Many other countries also ban it', '不能带入韩国，许多国家也禁止', '韓国へは持ち込めません。他の国でも禁止が多いので確認']),
 (['현금 1만 달러 초과', 'Cash over US$10,000', '超过1万美元现金', '1万ドルを超える現金'], ['현금', '돈', '외화', '달러', '엔화'], 'c', 'q', ['미화 1만 달러를 넘으면 세관에 신고해요', 'Declare to customs if over US$10,000', '超过1万美元需向海关申报', '1万米ドルを超える場合は税関に申告']),
]
def build(root):
    out = {'at': '2026-12-29', 'more': 'https://www.avsec365.or.kr/', 'items': []}
    for n, w, c, b, t in I:
        assert len(n) == 4 and len(t) == 4 and c in 'ocxq' and b in 'ocxq', n
        out['items'].append({'n': n, 'w': w, 'c': c, 'b': b, 't': t})
    p = os.path.join(root, 'assets', 'carry.json'); s = json.dumps(out, ensure_ascii=False, separators=(',', ':'))
    if not os.path.exists(p) or open(p, encoding='utf-8').read() != s: open(p, 'w', encoding='utf-8').write(s)
    return len(out['items'])
if __name__ == '__main__': print('물건', build(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
