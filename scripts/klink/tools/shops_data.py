# -*- coding: utf-8 -*-
"""K링크에 넣은 맛집 (2026-12-24 대표 지시: 맛집들도 K링크에 들어가게).

- 애매한 정보는 알 수 있는 데까지만 적고 나머지는 '확인 필요'로 보인다(대표 지시 12-24 05:56). 위치를 모르는 가게도 동네까지만 적어 넣고, 지도에는 핀을 찍지 않는다.
- 한 줄에 한 곳. 칸은 | 로 나눈다.
  id | 이름 | 영문 이름 | 지역 | 종류(food·cafe) | 위도,경도(~ 같은 길 건물 번호로 잡은 근처 위치 · ? 동네만 앎 · ?? 주소는 알지만 지도 자리는 모름. ?·?? 는 동네 가운데 값이고 핀을 찍지 않는다) | 주소 | 음식(DISH 열쇠) |
  영업시간 글 | 여는·닫는 시각(요일마다 다르면 겹치는 시간만) | 쉬는 요일(0=일 … 6=토) | 1인 값;값 글 | 표시 | 출처(m:이름=미쉐린 공식 페이지, k번호·t번호=한국관광공사 자료) | 글 속 이름(이름과 다를 때, ; 로 여러 개)
- 영업시간이나 값을 모르면 비워 둔다. 화면에는 '확인 필요'로 나온다. 짐작해서 채우지 않는다.
- 표시: b26 2026 미쉐린 빕 구르망 · s1 미쉐린 1스타(예약) · old 백년가게 · rsv 예약 필요 · pz 가격대가 높아 식비를 짐작해 넣지 않음
- 고친 뒤: python3 scripts/klink/tools/shops.py → K링크 빌드 → 사이트 빌드 → K링크 빌드
"""
DISH = {   # 음식: (한국어, 영어, 중국어, 일본어)
    "hanjeong": ("한정식", "Korean set meal", "韩定食", "韓定食"), "sundaeguk": ("순대국밥", "Sundae soup with rice", "血肠汤饭", "スンデクッパ"),
    "bakery": ("베이커리", "Bakery", "面包店", "ベーカリー"), "bakerycafe": ("베이커리 카페", "Bakery café", "面包咖啡馆", "ベーカリーカフェ"), "coffee": ("커피", "Coffee", "咖啡", "コーヒー"),
    "makchang": ("막창구이", "Grilled makchang (beef or pork tripe)", "烤肥肠", "マクチャン焼き"), "hanwoo": ("한우 생등심", "Hanwoo beef sirloin", "韩牛里脊", "韓牛サーロイン"),
    "bajirak": ("바지락칼국수", "Clam knife-cut noodles", "蛤蜊刀切面", "アサリカルグクス"), "patkal": ("팥칼국수·바지락칼국수", "Red bean and clam knife-cut noodles", "红豆刀切面、蛤蜊刀切面", "小豆カルグクス・アサリカルグクス"),
    "jjamppong": ("고기짬뽕", "Spicy pork noodle soup", "猪肉炒码面", "豚肉チャンポン"), "taco": ("타코", "Tacos", "塔可", "タコス"), "yeonpo": ("산낙지 연포탕", "Octopus soup", "章鱼清汤", "手長ダコの鍋"),
    "chueo": ("추어탕", "Loach soup", "泥鳅汤", "どじょう汁"), "pynaeng": ("평양냉면", "Pyongyang cold noodles", "平壤冷面", "平壌冷麺"), "gopjangjeongol": ("곱창전골·해장국", "Beef tripe hot pot, hangover soup", "牛肠火锅、醒酒汤", "ホルモン鍋・ヘジャングク"),
    "mandu": ("만두", "Dumplings", "饺子", "餃子(マンドゥ)"), "manduguk": ("만둣국", "Dumpling soup", "饺子汤", "マンドゥクク"), "noodle": ("자가제면 국수", "House-made noodles", "自制面条", "自家製麺"),
    "gejang": ("게장", "Marinated crab", "酱蟹", "ケジャン"), "gomtang": ("곰탕", "Beef bone soup", "牛骨汤", "コムタン"), "ramyeon": ("떡라면·칼국수", "Ramyeon with rice cakes, knife-cut noodles", "年糕拉面、刀切面", "トッラーメン・カルグクス"),
    "burger": ("수제버거", "Handmade burgers", "手工汉堡", "手作りバーガー"), "samgyeop": ("삼겹살 소금구이", "Grilled pork belly", "盐烤五花肉", "サムギョプサル塩焼き"), "gamja": ("감자탕", "Pork backbone stew", "脊骨土豆汤", "カムジャタン"),
    "thai": ("태국 음식", "Thai", "泰国菜", "タイ料理"), "veganch": ("비건 중식", "Vegan Chinese", "素食中餐", "ヴィーガン中華"), "miyeok": ("들깨 미역국 백반", "Perilla seaweed soup set", "苏子海带汤套餐", "エゴマわかめスープ定食"),
    "minari": ("미나리 곰탕", "Beef soup with water parsley", "水芹牛肉汤", "セリ入りコムタン"), "dwaeji": ("돼지국밥", "Pork soup with rice", "猪肉汤饭", "テジクッパ"), "kalguksu": ("칼국수", "Knife-cut noodles", "刀切面", "カルグクス"), "kalmandu": ("칼국수·만두", "Knife-cut noodles, dumplings", "刀切面、饺子", "カルグクス・マンドゥ"),
    "sujebi": ("수제비", "Hand-torn dough soup", "面片汤", "スジェビ"), "gaeseong": ("개성만두", "Gaeseong-style dumplings", "开城饺子", "開城マンドゥ"), "naengmemil": ("냉메밀국수", "Cold buckwheat noodles", "冷荞麦面", "冷やしそば"),
    "naengguksu": ("냉국수·만둣국", "Cold noodles, dumpling soup", "冷面条、饺子汤", "冷麺・マンドゥクク"), "jokbal": ("족발", "Braised pig's trotters", "酱猪蹄", "チョッパル"), "dogani": ("도가니탕", "Ox knee soup", "牛膝汤", "トガニタン"),
    "memil": ("메밀국수", "Buckwheat noodles", "荞麦面", "そば"), "soba": ("소바", "Soba", "日式荞麦面", "そば"), "porkbbq": ("돼지고기 구이", "Pork barbecue", "烤猪肉", "豚焼肉"), "vegan": ("채식", "Vegan", "素食", "ヴィーガン"),
    "seolleong": ("설렁탕", "Seolleongtang (ox bone soup)", "雪浓汤", "ソルロンタン"), "bulgogi": ("바싹불고기", "Crispy grilled bulgogi", "干烤烤肉", "パサップルコギ"), "dubu": ("두부 요리", "Tofu dishes", "豆腐料理", "豆腐料理"), "chinese": ("중식", "Chinese", "中餐", "中華料理"),
    "veg": ("채소 요리", "Vegetable-focused Korean", "蔬菜韩餐", "野菜の韓国料理"), "paitan": ("닭 파이탄 라멘", "Chicken paitan ramen", "鸡白汤拉面", "鶏白湯ラーメン"), "shio": ("시오 라멘", "Shio ramen", "盐味拉面", "塩ラーメン"), "ramen": ("라멘", "Ramen", "日式拉面", "ラーメン"),
    "udon": ("사누키 우동", "Sanuki udon", "赞岐乌冬面", "讃岐うどん"), "nanmyeon": ("난면", "Egg noodles", "鸡蛋面", "卵麺"), "moksal": ("목살 구이", "Grilled pork neck", "烤猪颈肉", "豚肩ロース焼き"), "makguksu": ("막국수", "Buckwheat makguksu noodles", "荞麦凉面", "マッククス"),
    "samgye": ("삼계탕", "Ginseng chicken soup", "参鸡汤", "サムゲタン"), "dakgom": ("닭곰탕", "Chicken soup with rice", "鸡肉汤", "タッコムタン"), "ganjang": ("간장게장", "Soy-marinated crab", "酱油蟹", "カンジャンケジャン"), "hwgomtang": ("한우 곰탕", "Hanwoo beef soup", "韩牛牛骨汤", "韓牛コムタン"),
    "amso": ("소갈비", "Beef ribs", "烤牛排骨", "牛カルビ"), "milmyeon": ("밀면", "Busan wheat noodles", "釜山小麦冷面", "ミルミョン"), "hitsu": ("장어덮밥 (히츠마부시)", "Grilled eel on rice (hitsumabushi)", "鳗鱼饭（三吃）", "ひつまぶし"), "tonkotsu": ("돈코츠 라멘", "Tonkotsu ramen", "豚骨拉面", "豚骨ラーメン"),
    "naeng": ("냉면·수육", "Cold noodles, boiled meat slices", "冷面、白切肉", "冷麺・スユク"), "kaiseki": ("일식 코스 (가이세키)", "Japanese kaiseki course", "日式怀石料理", "懐石料理"), "contemp": ("컨템퍼러리 코스", "Contemporary course", "现代料理套餐", "コンテンポラリーコース"),
    "abai": ("아바이순대·오징어순대", "Abai sundae, stuffed squid", "阿爸依血肠、鱿鱼米肠", "アバイスンデ・イカスンデ"), "grillfish": ("생선구이", "Grilled fish", "烤鱼", "焼き魚"), "mulhoe": ("물회", "Cold raw fish soup", "冷汤生鱼片", "ムルフェ"), "daegu": ("생대구탕", "Fresh cod soup", "鲜鳕鱼汤", "生タラ鍋"),
    "mulchong": ("동죽 칼국수", "Clam knife-cut noodles", "蛤蜊刀切面", "貝入りカルグクス"), "garak": ("가락국수", "Udon-style noodle soup", "粗面条汤", "カラッククス"), "bread": ("튀김소보로·부추빵", "Fried soboro and chive buns", "炸酥粒面包、韭菜面包", "揚げソボロパン・ニラパン"),
    "duruchigi": ("두부두루치기", "Spicy stir-fried tofu", "辣炒豆腐", "豆腐の辛炒め"), "gukbap": ("국밥", "Beef soup with rice", "牛肉汤饭", "クッパ"), "seakal": ("해물칼국수", "Seafood knife-cut noodles", "海鲜刀切面", "海鮮カルグクス"),
    "gogiguksu": ("고기국수", "Jeju pork noodle soup", "济州猪肉汤面", "コギグクス"), "gosari": ("고사리육개장·몸국", "Bracken stew, gulfweed soup", "蕨菜肉汤、马尾藻汤", "ワラビユッケジャン・モムクク"), "momguk": ("몸국·돔베고기", "Gulfweed soup, boiled pork on a board", "马尾藻汤、砧板白切肉", "モムクク・トンベコギ"),
    "gimbap": ("김밥", "Gimbap", "紫菜包饭", "キンパ"), "galchi": ("갈치조림·갈치구이", "Braised and grilled hairtail", "炖带鱼、烤带鱼", "太刀魚の煮付け・塩焼き"), "galchiguk": ("갈칫국·갈치구이", "Hairtail soup, grilled hairtail", "带鱼汤、烤带鱼", "太刀魚スープ・塩焼き"), "dombe": ("돔베고기", "Boiled pork on a board", "砧板白切肉", "トンベコギ"),
    "ppol": ("돼지 뽈살", "Grilled pork cheek", "烤猪颊肉", "豚ほほ肉焼き"), "beer": ("수제맥주", "Craft beer", "精酿啤酒", "クラフトビール"), "kkomak": ("꼬막정식", "Cockle set meal", "泥蚶套餐", "コマク(ハイガイ)定食"), "jjajang": ("짜장면·중식", "Black bean noodles, Chinese", "炸酱面、中餐", "ジャージャー麺・中華"),
    "samhap": ("키조개 관자 삼합", "Pen shell, pork and kimchi grill", "江珧柱三合烧烤", "タイラギ貝の三合焼き"), "centasia": ("중앙아시아 음식", "Central Asian", "中亚菜", "中央アジア料理"), "budae": ("부대찌개", "Budae-jjigae (army stew)", "部队锅", "プデチゲ"), "hanwoogui": ("한우 차돌박이·생삼겹살", "Beef brisket, pork belly", "牛胸肉、五花肉", "牛バラ・サムギョプサル"),
    "galbi": ("돼지갈비·소갈비", "Pork and beef ribs", "猪排骨、牛排骨", "豚カルビ・牛カルビ"), "dimsum": ("딤섬", "Dim sum", "港式点心", "点心"), "peking": ("북경오리구이", "Peking duck", "北京烤鸭", "北京ダック"), "sundaejokbal": ("순대국·족발", "Sundae soup, braised pig's trotters", "血肠汤、酱猪蹄", "スンデクッ・チョッパル"), "saengseonbaek": ("생선구이 백반", "Grilled fish set meal", "烤鱼套餐", "焼き魚定食"),
    "pocha": ("포차·술집", "Korean pub", "韩式小酒馆", "ポチャ(居酒屋)"), "kebab": ("레바논식 케밥", "Lebanese kebab", "黎巴嫩烤肉卷", "レバノン式ケバブ"), "saltbread": ("소금빵", "Salt bread", "盐面包", "塩パン"), "italian": ("이탈리아 음식", "Italian", "意大利菜", "イタリア料理"), "jorim": ("생선조림", "Braised fish", "炖鱼", "魚の煮付け"), "makgeolli": ("막걸리빵", "Makgeolli bread", "米酒面包", "マッコリパン"), "daepae": ("대패삼겹살·시오야끼", "Thin-sliced pork belly", "薄切五花肉", "薄切りサムギョプサル"),
    "hongge": ("붉은대게 (홍게)", "Red snow crab", "红雪蟹", "紅ズワイガニ"), "hoe": ("회", "Sliced raw fish", "生鱼片", "刺身"), "unknown": ("음식점", "Restaurant", "餐厅", "飲食店"), "hotelres": ("호텔 레스토랑", "Hotel restaurant", "酒店餐厅", "ホテルレストラン"), "ppyeo": ("뼈구이", "Grilled pork bones", "烤猪骨", "骨焼き"), "donkkaseu": ("경양식 돈까스", "Korean-style pork cutlet", "韩式猪排", "韓国式とんかつ"),
    "jejuguk": ("장대국·각재기국·몸국", "Jeju fish soup, gulfweed soup", "济州鱼汤、马尾藻汤", "済州の魚スープ・モムクク"), "dombeguksu": ("고기국수·돔베고기", "Jeju pork noodle soup, boiled pork", "济州猪肉汤面、砧板白切肉", "コギグクス・トンベコギ"), "bunsik": ("집밥·분식", "Home-style and snack dishes", "家常菜、小吃", "家庭料理・粉食"), "heukdwaeji": ("흑돼지", "Jeju black pork", "济州黑猪肉", "黒豚"), "godeungeo": ("고등어회", "Raw mackerel", "鲭鱼生鱼片", "サバの刺身"),
    "hallabulgogi": ("한라산불고기", "Hallasan bulgogi", "汉拿山烤肉", "漢拏山プルコギ"), "haemulramyeon": ("문어해물라면", "Octopus seafood ramyeon", "章鱼海鲜拉面", "タコ海鮮ラーメン"),
    "tangsuyuk": ("탕수육", "Sweet and sour pork", "糖醋肉", "酢豚"), "dakgalbi": ("닭갈비", "Dakgalbi (spicy stir-fried chicken)", "辣炒鸡", "タッカルビ"), "bibimbap": ("비빔밥", "Bibimbap", "拌饭", "ビビンバ"), "mulgalbi": ("돼지물갈비", "Pork mulgalbi (ribs in broth)", "猪肉汤排骨", "豚ムルカルビ"), "morigukso": ("모리국수", "Mori noodle soup", "海鲜汤面", "モリ麺"), "ujja": ("우짜", "Ujja (udon in jajang)", "乌冬炸酱汤", "ウジャ(うどん＋ジャージャー)"), "agujjim": ("아귀찜", "Braised monkfish", "辣炖鮟鱇鱼", "アンコウの蒸し煮"), "baekban": ("가정식백반", "Home-style set meal", "家常套餐", "家庭料理定食"),
    "jjimdak": ("안동찜닭","Andong jjimdak (braised chicken)","安东炖鸡","安東チムタク"),
    "hwangtae": ("황태구이정식","Grilled dried pollack set","烤黄太鱼套餐","ファンテ焼き定食"), "deodeok": ("더덕구이","Grilled deodeok (bellflower root)","烤沙参","トドクのグイ"),
    "ssambap": ("우렁이쌈밥", "Snail ssambap (rice wraps)", "田螺包饭", "タニシのサムパプ"), "ori": ("오리탕", "Duck soup", "鸭汤", "鴨鍋"), "boribap": ("보리밥", "Barley rice with vegetables", "大麦饭", "麦ご飯"), "sushi": ("초밥", "Sushi", "寿司", "寿司"), "chocopie": ("수제 초코파이", "Handmade choco pies", "手工巧克力派", "手作りチョコパイ"), "panini": ("파니니·카페", "Panini, café", "帕尼尼、咖啡", "パニーニ・カフェ"), "tteokgalbi": ("떡갈비", "Tteokgalbi (grilled short rib patties)", "牛肉饼", "トッカルビ"), "gopchang": ("곱창", "Grilled beef intestines", "烤牛肠", "コプチャン"),
}
ROWS = """
eat_hanbakgung | 한박궁 | Hanbakgung | incheon | food | 37.41713,126.67814 | 인천 연수구 벚꽃로 114 | hanjeong |  |  |  | 14000;한정식 14,000원 |  |  | 막퍼주는 시골집밥 · 한박궁
eat_yeogisonmat | 여기손맛국밥 | Yeogi Sonmat Gukbap | incheon | food | 37.41916,126.68094 | 인천 연수구 먼우금로252번길 27-4 | sundaeguk | 매일 08:00~24:00 | 8,24 |  | 7900;순대국밥 7,900원 |  |  |
eat_ans_yeonsu | 안스베이커리 연수점 | Ans Bakery Yeonsu | incheon | cafe | 37.4164,126.67387 | 인천 연수구 청명로3번길 1 | bakery | 매일 08:00~23:00 | 8,23 |  |  |  |  |
eat_forestoutings | 포레스트아웃팅스 송도점 | Forest Outings Songdo | incheon | cafe | 37.42005,126.65301~ | 인천 연수구 청량로 145 | bakerycafe | 매일 10:00~22:00 | 10,22 |  |  |  |  |
eat_namdomakchang | 남도막창구이 | Namdo Makchang | incheon | food | 37.4186,126.6743~ | 인천 연수구 청능대로53번길 28 | makchang | 월~토 14:30~22:00 · 일 휴무 | 14.5,22 | 0 | 16000;돼지막창 16,000원~ |  |  |
eat_upan | 우판등심 인천점 | Upan Deungsim Incheon | incheon | food | 37.41397,126.65852 | 인천 연수구 청량로 61 | hanwoo | 매일 11:00~22:00 | 11,22 |  |  | pz | k135427 |
eat_yungane | 윤가네칼국수 | Yungane Kalguksu | incheon | food | 37.42382,126.65704 | 인천 연수구 청룡로30번길 2 | bajirak | 화~일 11:00~16:00 · 월 휴무 | 11,16 | 1 |  |  | k2907416 |
eat_choegojip | 최고집칼국수 인천점 | Choegojip Kalguksu Incheon | incheon | food | 37.41883,126.67975 | 인천 연수구 새말로 91 | patkal | 화~일 10:00~15:00·16:30~20:00 · 월 휴무 | 10,20 | 1 |  |  |  |
eat_jeongagak | 정아각 | Jeongagak | incheon | food | 37.3845,126.644~ | 인천 연수구 하모니로 144 A동 2층 | jjamppong | 화~일 11:00~15:30 · 월 휴무 | 11,15.5 | 1 | 10000;고기짬뽕 10,000원 |  |  |
eat_moritos | 모리토스타코스 송도점 | Moritos Tacos Songdo | incheon | food | 37.38748,126.66367 | 인천 연수구 송도과학로27번길 55 C동 2층 | taco | 매일 11:00~21:20 | 11,21.33 |  | 15000;2인 세트 30,000원 |  |  |
eat_godeat | 갓잇 송도점 | God Eat Songdo | incheon | food | 37.39427,126.64721 | 인천 연수구 컨벤시아대로 100 602동 | taco | 매일 11:00~15:00·16:30~21:30 | 11,21.5 |  |  |  |  | 갓잇 송도점GOD EAT
eat_songdosikdang | 송도식당 | Songdo Sikdang | incheon | food | 37.4267,126.6575~ | 인천 연수구 한나루로196번길 8 | yeonpo | 매일 11:00~21:00 | 11,21 |  | 25000;연포탕 1인 25,000원 |  |  |
eat_wonju_chueo | 강남 원주추어탕 | Gangnam Wonju Chueotang | seoul | food | 37.50404,127.02545 | 서울 강남구 강남대로110길 6 | chueo | 월~금 09:30~22:00, 토 09:30~21:00 · 일 휴무 | 9.5,21 | 0 | 14000;추어탕 14,000원 |  |  |
eat_nongmin | 농민백암순대 본점 | Nongmin Baegam Sundae | seoul | food | 37.50374,127.05306 | 서울 강남구 선릉로86길 40-4 | sundaeguk | 월~금 11:10~21:00, 토 11:10~15:30 · 일 휴무 | 11.17,15.5 | 0 | 11000;순대국밥 11,000원 |  |  |
eat_jinmi | 진미평양냉면 | Jinmi Pyongyang Naengmyeon | seoul | food | 37.51612,127.03594 | 서울 강남구 학동로 305-3 | pynaeng | 매일 11:00~21:30 | 11,21.5 |  | 15000;평양냉면 15,000원 |  | k2782140 |
eat_jungang_haejang | 중앙해장 | Jungang Haejang | seoul | food | 37.50829,127.06549 | 서울 강남구 영동대로86길 17 | gopjangjeongol | 화~토 24시간, 일 21:30까지, 월 11:00~24:00 | 11,21.5 |  |  |  |  |
eat_mandujip | 만두집 | Mandujip | seoul | food | 37.5279,127.03902 | 서울 강남구 압구정로 338 | manduguk | 월~토 12:00~20:00 · 일 휴무 | 12,20 | 0 |  | b26 | m:mandujip |
eat_myeonseoul | 면서울 | Myeon Seoul | seoul | food | 37.52413,127.03898 | 서울 강남구 선릉로 805 | noodle | 월~금 11:00~15:00·17:00~22:00, 토 10:30~22:00 · 일 휴무 | 11,22 | 0 |  | b26 | m:myeon-seoul |
eat_gebang | 게방식당 | Gebang Sikdang | seoul | food | 37.51728,127.03944 | 서울 강남구 선릉로131길 17 | gejang | 월~토 11:30~15:00·17:30~21:00 · 일 휴무 | 11.5,21 | 0 |  | b26 | m:gebang-sikdang |
eat_gomtanglab | 곰탕랩 | Gomtang Lab | seoul | food | 37.50849,127.05956 | 서울 강남구 테헤란로 517 현대백화점 10층 | gomtang |  |  |  |  | b26 | m:gomtang-lab |
eat_motungi | 모퉁이집 | Motungijip | seoul | food | 37.49966,127.02781 | 서울 강남구 테헤란로1길 20 | ramyeon | 매일 11:00~22:00 | 11,22 |  | 8000;칼국수 8,000원 |  |  |
eat_comfortable | 콤포타블 남산 | Komfortable Coffee Namsan | seoul | cafe | 37.54922,126.98335 | 서울 용산구 두텁바위로60길 49 | coffee |  |  |  |  |  |  | 콤포타블
eat_theback | 더백푸드트럭 | The 100 Food Truck | seoul | food | 37.54751,126.98404 | 서울 용산구 신흥로20길 45 | burger |  |  |  |  |  |  |
eat_ssangdaepo | 쌍대포소금구이 본점 | Ssangdaepo Sogeumgui | seoul | food | 37.5456,126.9702 | 서울 용산구 청파로 291 | samgyeop | 매일 10:00~24:00 | 10,24 |  |  |  | k2855553 | 쌍대포소금구이
eat_ilmijip | 일미집 | Ilmijip | seoul | food | 37.54618,126.97828 | 서울 용산구 후암로 1-1 | gamja |  |  |  |  |  |  |
eat_youhan | 유한 | Youhan | seoul | food | 37.5348,127.0008~ | 서울 용산구 대사관로5길 10-5 | thai | 화~금 18:00~24:00, 토·일 11:30~15:00·17:00~22:00 · 월 휴무 | 18,22 | 1 |  | b26 pz | m:youhan | 유한;유한Youhan
eat_alta | 알트에이 | Alt.a | seoul | food | 37.53263,126.99444 | 서울 용산구 보광로 109 | veganch | 매일 11:30~15:00 | 11.5,15 |  |  | b26 | m:alt-a |
eat_ohilje | 오일제 | Oilje | seoul | food | 37.53253,126.97471 | 서울 용산구 한강대로62다길 29 | miyeok | 월~금 09:30~13:30 · 토·일 휴무 | 9.5,13.5 | 0,6 |  | b26 | m:oilje |
eat_neungdong | 능동미나리 | Neungdong Minari | seoul | food | 37.5301,126.97077~ | 서울 용산구 한강대로40길 28 | minari | 월~금 10:00~23:00, 토·일 09:30~23:00 | 10,23 |  |  | b26 | m:neungdong-minari |
eat_anam | 안암 | Anam | seoul | food | 37.57943,126.98448 | 서울 종로구 북촌로5길 10 | dwaeji | 월~수 11:30~15:00·17:00~21:00, 목~일 11:30~21:00 | 11.5,21 |  |  | b26 | m:anam |
eat_hwangsaengga | 황생가 칼국수 | Hwangsaengga Kalguksu | seoul | food | 37.58014,126.98068 | 서울 종로구 북촌로5길 78 | kalmandu | 매일 11:00~21:30 | 11,21.5 |  |  | b26 | m:hwangsaengga-kalguksu k837020 |
eat_samcheong | 삼청동 수제비 | Samcheongdong Sujebi | seoul | food | 37.58454,126.98193 | 서울 종로구 삼청로 101-1 | sujebi | 매일 11:00~20:00 | 11,20 |  |  | b26 | m:samcheongdong-sujebi k402994 |
eat_gung | 개성만두 궁 | Gaeseong Mandu Koong | seoul | food | 37.57429,126.9854 | 서울 종로구 인사동10길 11-3 | gaeseong | 월~금 11:30~15:00·16:00~20:30, 토 11:30~21:00, 일 11:30~20:00 | 11.5,20 |  |  | b26 | m:gaeseong-mandu-koong k398373 |
eat_mijin | 미진 | Mijin | seoul | food | 37.57085,126.97988 | 서울 종로구 종로 19 르메이에르 1층 | naengmemil | 매일 10:30~21:00 | 10.5,21 |  |  | b26 | m:mijin |
eat_horapa | 호라파 | Horapa | seoul | food | 37.5794,126.9712~ | 서울 종로구 자하문로 37-1 2층 | thai | 화~토 11:30~15:00·18:00~22:00 · 일·월 휴무 | 11.5,22 | 0,1 |  | b26 rsv | m:horapa |
eat_yonggeumok | 용금옥 | Yonggeumok | seoul | food | 37.5797,126.9711~ | 서울 종로구 자하문로 41-2 | chueo | 월~금 11:30~15:00·17:00~21:00, 토 11:30~20:00 · 일 휴무 | 11.5,20 | 0 |  | b26 | m:yonggeumok |
eat_andeok | 안덕 | Andeok | seoul | food | 37.5815,126.9688~ | 서울 종로구 자하문로17길 18 | naengguksu | 수~일 11:30~15:00 · 월·화 휴무 | 11.5,15 | 1,2 |  | b26 | m:andeok |
eat_halmaejip | 할매집 | Halmaejip | seoul | food | 37.57565,126.97142 | 서울 종로구 사직로12길 1-5 | jokbal | 화 17:00~21:00, 수~일 11:50~14:00·17:00~21:00 · 월 휴무 | 17,21 | 1 |  | b26 | m:halmaejip |
eat_daeseongjip | 대성집 | Daesungjip | seoul | food | 37.57268,126.9609 | 서울 종로구 사직로 5 | dogani | 월~금 10:30~14:30·17:00~20:00, 토 10:30~14:00·17:00~19:00 · 일 휴무 | 10.5,20 | 0 |  | b26 | m:daesungjip k2438867 |
eat_jaha | 자하 손만두 | Jaha Son Mandu | seoul | food | 37.59315,126.96601 | 서울 종로구 백석동길 12 | mandu | 화~일 11:00~21:00 · 월 휴무 | 11,21 | 1 |  | b26 pz | m:jaha-son-mandu k834669 |
eat_wooraeok | 우래옥 | Woo Lae Oak | seoul | food | 37.56822,126.99882 | 서울 중구 창경궁로 62-29 | pynaeng | 화~일 11:30~21:00 · 월 휴무 | 11.5,21 | 1 |  | b26 | m:woo-lae-oak k133339 |
eat_pildong | 필동면옥 | Pildong Myeonok | seoul | food | 37.56039,126.997 | 서울 중구 서애로 26 | pynaeng | 월~토 11:00~15:00·17:00~20:00 · 일 휴무 | 11,20 | 0 |  | b26 | m:pildong-myeonok k403081 |
eat_yurimmyeon | 유림면 | Yurimmyeon | seoul | food | 37.5642,126.97607 | 서울 중구 서소문로 139-1 | memil | 월~토 11:00~20:00 · 일 휴무 | 11,20 | 0 |  | b26 | m:yurimmyeon |
eat_seoryeong | 서령 | Seoryung | seoul | food | 37.55852,126.97545 | 서울 중구 소월로 10 | memil | 매일 11:00~21:30 | 11,21.5 |  |  | b26 | m:seoryung |
eat_geumdwaeji | 금돼지식당 | Geumdwaeji Sikdang | seoul | food | 37.55714,127.01181 | 서울 중구 다산로 149 | porkbbq | 매일 11:30~23:00 | 11.5,23 |  |  | b26 | m:geumdwaeji-sikdang k2778424 |
eat_suzu | 소바키리 스즈 | Sobakeeri Suzu | seoul | food | 37.55949,127.01243 | 서울 중구 동호로12길 98 | soba |  |  |  |  | b26 | m:sobakeeri-suzu |
eat_gosari | 고사리 익스프레스 | Gosari Express | seoul | food | 37.56691,127.01952 | 서울 중구 퇴계로85길 12-10 | vegan | 화~금 11:00~14:00·17:00~20:30, 토 11:00~20:30 · 일·월 휴무 | 11,20.5 | 0,1 |  | b26 | m:gosari-express |
eat_mapook | 마포옥 | Mapo Ok | seoul | food | 37.53988,126.94335 | 서울 마포구 토정로 312 | seolleong | 월~금 07:00~21:00, 토·일 07:00~17:00 | 7,17 |  |  | b26 | m:mapo-ok |
eat_yeokjeon | 역전회관 | Yukjeon Hoekwan | seoul | food | 37.54293,126.94698 | 서울 마포구 토정로37길 47 | bulgogi | 월~금 11:00~15:00·17:00~21:50, 토·일 11:00~15:00·16:30~21:20 | 11,21.33 |  |  | b26 pz | m:yukjeon-hoekwan k2438633 |
eat_hwanggeum | 황금콩밭 | Hwanggeum Kongbat | seoul | food | 37.55095,126.95669 | 서울 마포구 마포대로16길 9 | dubu | 월~금 11:30~21:00, 토·일 11:00~21:00 | 11.5,21 |  |  | b26 | m:hwanggeum-kongbat k2709706 |
eat_okdongsik | 옥동식 | Okdongsik | seoul | food | 37.55265,126.91449 | 서울 마포구 양화로7길 44-10 | dwaeji | 월~금 11:00~15:00·17:00~22:00, 토·일 11:00~20:30 | 11,20.5 |  |  | b26 | m:okdongsik k2871220 |
eat_hapjeongok | 합정옥 | Hapjeongok | seoul | food | 37.54959,126.91046 | 서울 마포구 양화로1길 21 2층 | gomtang | 월~토 11:00~22:00 · 일 휴무 | 11,22 | 0 |  | b26 | m:hapjeongok k2871395 |
eat_mipildam | 미필담 | Mipildam | seoul | food | 37.54662,126.91421 | 서울 마포구 성지3길 22 | manduguk | 수~일 11:30~14:30·17:30~20:30 · 월·화 휴무 | 11.5,20.5 | 1,2 |  | b26 | m:mipildam |
eat_jinjin | 진진 | Jin Jin | seoul | food | 37.55376,126.91842~ | 서울 마포구 월드컵북로1길 60 | chinese | 월~토 11:30~15:00·17:00~21:00, 일 12:00~15:00·17:00~21:30 | 12,21 |  |  | b26 pz | m:jin-jin |
eat_baseisnice | 베이스 이즈 나이스 | Base is Nice | seoul | food | 37.53962,126.94911 | 서울 마포구 도화2길 20 | veg | 화~일 11:00~15:00 · 월 휴무 | 11,15 | 1 |  | b26 rsv | m:base-is-nice k2931861 |
eat_oreno | 오레노 라멘 | Oreno Ramen | seoul | food | 37.5472,126.918~ | 서울 마포구 독막로8길 16 | paitan | 매일 11:00~22:00 | 11,22 |  |  | b26 | m:oreno-ramen |
eat_damtaek | 담택 | Damtaek | seoul | food | 37.55445,126.91516 | 서울 마포구 동교로12안길 51 | shio | 매일 11:30~21:00 (화~토 15:00~17:00 쉬는 시간) | 11.5,21 |  |  | b26 | m:damtaek |
eat_sarukame | 사루카메 | Sarukame | seoul | food | 37.56107,126.92268 | 서울 마포구 연남로 15 | ramen | 매일 11:30~15:00·17:30~20:30 | 11.5,20.5 |  |  | b26 | m:sarukame |
eat_nishimura | 니시무라멘 | Nishimuramen | seoul | food | 37.56337,126.92527 | 서울 마포구 동교로 265 4층 | ramen |  |  |  |  | b26 | m:nishimuramen |
eat_kyodaiya | 교다이야 | Kyodaiya | seoul | food | 37.54686,126.91321 | 서울 마포구 성지길 39 | udon | 화~일 11:00~15:00·17:00~20:30 · 월 휴무 | 11,20.5 | 1 |  | b26 | m:kyodaiya k2853890 |
eat_nanmyeonbang | 서교난면방 | Seokyo Nanmyunbang | seoul | food | 37.55359,126.91232 | 서울 마포구 동교로12길 16 | nanmyeon | 월·수~금 11:00~15:00·17:30~21:00, 토·일 11:00~15:00·17:00~21:00 · 화 휴무 | 11,21 | 2 |  | b26 | m:seokyonanmyunbang |
eat_ggupdang | 꿉당 | Ggupdang | seoul | food | 37.5166,127.019~ | 서울 서초구 강남대로 615 | moksal | 월~금 15:00~22:50, 토·일 12:00~22:50 | 15,22.83 |  |  | b26 pz | m:ggupdang |
eat_imbyeongju | 임병주 산동 칼국수 | Limbyungjoo Sandong Kalguksu | seoul | food | 37.48459,127.03002 | 서울 서초구 강남대로37길 65 | kalguksu | 화~금 11:00~21:30, 토·일 11:00~21:00 · 월 휴무 | 11,21 | 1 |  | b26 | m:limbyungjoo-sandong-kalguksu |
eat_subaru | 스바루 | Subaru | seoul | food | 37.4925,126.9861~ | 서울 서초구 방배중앙로21길 7 | soba | 화~일 11:30~15:00·17:30~21:00 · 월 휴무 | 11.5,21 | 1 |  | b26 | m:subaru |
eat_yangyang | 양양 메밀 막국수 | Yangyang Memil Makguksu | seoul | food | 37.4927,126.9881~ | 서울 서초구 동광로15길 10 | makguksu | 매일 11:00~15:00·17:00~21:00 | 11,21 |  |  | b26 | m:yangyang-memil-makguksu |
eat_samgyejangin | 3대 삼계장인 | 3Dae Samgyejangin | seoul | food | 37.49136,127.01159 | 서울 서초구 반포대로28길 56-3 | samgye | 매일 10:45~22:00 | 10.75,22 |  |  | b26 | m:3rd-samgyetang k2855762 |
eat_gyewol | 계월 | Kyewol Gomtang | seoul | food | 37.53954,127.04758 | 서울 성동구 성덕정3길 8 | dakgom | 매일 11:00~14:30·17:00~20:30 | 11,20.5 |  |  | b26 | m:kyewol-gomtang |
eat_maetdol | 맷돌 | Mattdol | seoul | food | 37.5381,127.0506~ | 서울 성동구 성덕정길 63 | taco | 화~토 18:00~21:00 · 일·월 휴무 | 18,21 | 0,1 |  | b26 | m:mattdol |
eat_jeongin | 정인면옥 | Jungin Myeonok | seoul | food | 37.53066,126.92156 | 서울 영등포구 국회대로76길 10 | pynaeng | 월~금 11:00~15:00·17:00~21:15, 토·일 11:00~15:30·17:00~21:00 | 11,21 |  |  | b26 | m:jungin-myeonok |
eat_hwahaedang | 화해당 여의도점 | Hwa Hae Dang Yeouido | seoul | food | 37.52709,126.91693 | 서울 영등포구 국회대로62길 15 | ganjang | 화~토 11:00~15:00·17:30~21:00 · 일·월 휴무 | 11,21 | 0,1 |  | b26 pz | m:hwa-hae-dang k2855255 | 화해당
eat_geodae | 거대곰탕 | Geodae Gomtang | busan | food | 35.15836,129.1497 | 부산 해운대구 해운대해변로 163 상가동 | hwgomtang | 매일 07:00~21:00 | 7,21 |  |  |  | k2904908 |
eat_subyeon | 수변최고돼지국밥 해운대점 | Subyeon Choego Dwaeji Gukbap Haeundae | busan | food | 35.1606,129.1614~ | 부산 해운대구 구남로 39 | dwaeji | 매일 24시간 | 0,24 |  | 11000;돼지국밥 11,000원대 |  |  |
eat_amsogalbi | 해운대암소갈비집 | Haeundae Amso Galbijip | busan | food | 35.16316,129.16642 | 부산 해운대구 해운대해변로 333 | amso | 매일 11:30~15:00·17:00~22:00 | 11.5,22 |  |  | pz | k133262 |
eat_moemil | 뫼밀집 | Moemiljip | busan | food | 35.15658,129.14694 | 부산 해운대구 마린시티3로 23 2층 | memil |  |  |  |  | b26 |  |
eat_buda | 부다면옥 | Buda Myeonok | busan | food | 35.1623,129.1632~ | 부산 해운대구 중동1로 36 | naeng | 화~일 11:00~20:00 · 월 휴무 | 11,20 | 1 |  | b |  |
eat_milmyeon | 해운대밀면 | Haeundae Milmyeon | busan | food | 35.1634,129.1657 | 부산 해운대구 중동2로10번길 21 | milmyeon | 매일 10:40~20:30 | 10.67,20.5 |  |  |  | k2903812 |
eat_haemok | 해목 | Haemok | busan | food | 35.16182,129.15965 | 부산 해운대구 구남로24번길 8 | hitsu | 매일 11:00~22:00 | 11,22 |  |  | b pz | k2786766 |
eat_nagahama | 나가하마만게츠 | Nagahama Mangetsu | busan | food | 35.16656,129.15751 | 부산 해운대구 우동1로 57 1층 | tonkotsu | 매일 11:00~20:30 | 11,20.5 |  |  | b | k2859101 |
eat_mori | 모리 | Mori | busan | food | 35.1621,129.1603~ | 부산 해운대구 구남로 21 3층 | kaiseki | 화·수·금 19:00~22:00, 목 19:00~24:00, 토·일 17:00~22:00 · 월 휴무 | 19,22 | 1 |  | s1 |  | Mori모리
eat_palate | 팔레트 | Palate | busan | food | 35.157,129.1782~ | 부산 해운대구 달맞이길65번길 154 3층 | contemp | 수 18:00~22:00, 목~일 12:00~15:00·18:00~22:00 · 월·화 휴무 | 18,22 | 1,2 |  | s1 |  | Palate팔레트
eat_dancheon | 단천식당 | Dancheon Sikdang | sokcho | food | 38.20261,128.59367 | 강원 속초시 아바이마을길 17 | abai | 매일 08:30~19:00 | 8.5,19 |  |  |  | k579035 |
eat_sindasin | 신다신 | Sindasin | sokcho | food | 38.20286,128.59399 | 강원 속초시 아바이마을길 22 | abai | 매일 09:00~19:00 | 9,19 |  |  |  | k1936796 |
eat_88fish | 88생선구이 | 88 Saengseongui | sokcho | food | 38.20376,128.59196 | 강원 속초시 중앙부두길 71 | grillfish | 매일 08:30~15:00·16:30~20:15 | 8.5,20.25 |  |  |  | k134033 |
eat_bongbread | 봉브레드 | Bong Bread | sokcho | cafe | 38.20288,128.56839 | 강원 속초시 동해대로 4344-1 | bakery | 월~수·금·토 08:30~20:00, 일 08:30~18:30 · 목 휴무 | 8.5,18.5 | 4 |  |  | k2839817 |
eat_cheongcho | 청초수물회 | Cheongchosu Mulhoe | sokcho | food | 38.19215,128.59054 | 강원 속초시 엑스포로 12-36 | mulhoe | 매일 10:00~20:50 | 10,20.83 |  |  |  | k1936779 |
eat_saengdaegu | 속초생대구 | Sokcho Saengdaegu | sokcho | food | 38.21473,128.5962 | 강원 속초시 영랑해안3길 14 | daegu | 수~월 10:00~14:30·17:00~20:00 · 화 휴무 | 10,20 | 2 |  |  | k2892032 |
eat_namgyeong | 남경막국수 | Namgyeong Makguksu | sokcho | food | 38.17281,128.60637 | 강원 속초시 대포항희망길 47 | makguksu | 매일 10:00~21:00 | 10,21 |  |  |  | k2891819 |
eat_ossi | 오씨칼국수 본점 | Ossi Kalguksu | daejeon | food | 36.342,127.42508 | 대전 동구 옛신탄진로 13 | mulchong | 화~일 11:00~21:00 · 월 휴무 | 11,21 | 1 |  |  | k2581759 |
eat_sindo | 신도칼국수 | Sindo Kalguksu | daejeon | food | 36.3325,127.431 | 대전 동구 대전로825번길 11 | kalguksu | 매일 10:00~15:00·17:00~19:30 | 10,19.5 |  |  |  | k1914224 |
eat_garak | 대전역 가락국수 | Daejeon Station Garakguksu | daejeon | food | 36.33225,127.43465 | 대전 동구 중앙로 218 대전역 2층 | garak |  |  |  |  |  |  |
eat_taehwajang | 태화장 | Taehwajang | daejeon | food | 36.33379,127.42933 | 대전 동구 중앙로203번길 78 | jjajang | 매일 11:30~15:00·17:00~21:00 · 첫째·셋째 월요일 휴무 | 11.5,21 |  |  |  | k1807586 |
eat_seongsimdang | 성심당 본점 | Sungsimdang | daejeon | cafe | 36.32769,127.42722 | 대전 중구 대종로480번길 15 | bread | 매일 08:00~22:00 | 8,22 |  |  |  | k1796079 |
eat_jinrojip | 진로집 | Jinrojip | daejeon | food | 36.32588,127.42469 | 대전 중구 중교로 45-5 | duruchigi | 수~월 11:30~15:00·16:30~22:00 · 화 휴무 | 11.5,22 | 2 |  | old | k2582117 |
eat_gwangcheon | 광천식당 | Gwangcheon Sikdang | daejeon | food | 36.32853,127.42356 | 대전 중구 대종로505번길 29 | duruchigi | 화~일 10:30~15:00·17:00~21:30 · 월 휴무 | 10.5,21.5 | 1 |  |  | k1807489 |
eat_taepyeongso | 태평소국밥 유성본점 | Taepyeong So Gukbap Yuseong | daejeon | food | 36.35748,127.35023 | 대전 유성구 온천동로65번길 50 | gukbap |  |  |  |  |  |  | 태평소국밥
eat_buchu | 부추해물칼국수 | Buchu Haemul Kalguksu | daejeon | food | 36.44956,127.43165 | 대전 대덕구 신탄진로804번길 31 | seakal | 화~일 11:00~21:00 · 월 휴무 | 11,21 | 1 |  |  | k2581103 |
eat_mippeun | 미쁜제과 | Mippeun Jegwa | jeju | cafe | 33.26913,126.18013 | 제주 서귀포시 도원남로 16 | bakerycafe | 매일 09:00~20:00 | 9,20 |  |  |  | k2831622 |
eat_jejumidam | 제주미담 | Jeju Midam | jeju | food | 33.50235,126.53728 | 제주 제주시 가령로 19 | gogiguksu | 수~월 09:00~16:30·17:30~21:30 · 화 휴무 (첫째 주는 수요일도 휴무) | 9,21.5 | 2 |  |  | k2854271 |
eat_ollae | 올래국수 | Ollae Guksu | jeju | food | 33.49146,126.49719 | 제주 제주시 귀아랑길 24 | gogiguksu | 월~토 08:00~15:05 · 일 휴무 | 8,15.08 | 0 |  |  | k1827714 |
eat_ujin | 우진해장국 | Ujin Haejangguk | jeju | food | 33.51156,126.52002 | 제주 제주시 서사로 11 | gosari | 매일 06:00~22:00 | 6,22 |  |  |  | k2679127 |
eat_sinseoloreum | 신설오름 | Sinseol Oreum | jeju | food | 33.50544,126.54143 | 제주 제주시 고마로17길 | momguk |  |  |  |  |  |  |
eat_oneunjeong | 오는정김밥 | Oneunjeong Gimbap | jeju | food | 33.24962,126.56761 | 제주 서귀포시 동문동로 2 | gimbap |  |  |  |  |  |  |
eat_yudong | 유동커피 | Yudong Coffee | jeju | cafe | 33.24454,126.56379 | 제주 서귀포시 태평로 406-1 | coffee | 매일 08:00~18:00 | 8,18 |  |  |  | k2833269 |
eat_bonjour | 봉주르마담 | Bonjour Madame | jeju | cafe | 33.25277,126.50333 | 제주 서귀포시 대청로 33 | bakery | 목~월 10:00~18:00 · 화·수 휴무 | 10,18 | 2,3 |  |  | k2871913 |
eat_horim | 호림식당 | Horim Sikdang | jeju | food | 33.23971,126.56433 | 제주 서귀포시 칠십리로 78 | galchi |  |  |  |  |  |  |
eat_negeori | 네거리식당 | Negeori Sikdang | jeju | food | 33.24852,126.55925 | 제주 서귀포시 서문로29번길 20 | galchiguk |  |  |  |  |  |  |
eat_cheonjitgol | 천짓골식당 | Cheonjitgol Sikdang | jeju | food | 33.24824,126.5613 | 제주 서귀포시 중앙로41번길 4 | dombe | 월~토 17:10~21:30 · 일 휴무 | 17.17,21.5 | 0 |  |  | k2831961 |
eat_ppolsaljip | 뽈살집 본점 | Ppolsaljip | jeju | food | 33.25083,126.56285 | 제주 서귀포시 중정로91번길 41 | ppol | 매일 15:00~24:00 | 15,24 |  |  |  | k4068781 | 뽈살집
eat_guksubada | 국수바다 본점 | Guksu Bada | jeju | food | 33.25299,126.44721 | 제주 서귀포시 일주서로 580 | gogiguksu | 매일 08:00~21:00 (쉬는 날은 가게 공지) | 8,21 |  |  |  | k2753021 | 국수바다
eat_yeongchun | 영춘반점 | Yeongchun Banjeom | jeju | food | 33.25833,126.56031 | 제주 서귀포시 중앙로 154 | jjajang |  |  |  |  |  |  |
eat_yaksuteo | 제주약수터 | Jeju Yaksuteo | jeju | food | 33.24773,126.5617 | 제주 서귀포시 중앙로 35 | beer | 매일 17:00~24:00 | 17,24 |  |  |  | k2863719 |
eat_wonjokkomak | 원조꼬막식당 | Wonjo Kkomak Sikdang | boseong | food | 34.84241,127.34296 | 전남 보성군 벌교읍 태백산맥길 1 | kkomak |  |  |  |  |  |  |
eat_sansu | 산수쌈밥 | Sansu Ssambap | gwangju | food | 35.1529,126.9243? | 광주 동구 산수동 | ssambap | | | | | | |
eat_yudong_ori | 유동 오리탕거리 | Yudong Duck Soup Street | gwangju | food | 35.1614,126.9059 | 광주 북구 경양로 125 일대 | ori | 가게마다 다름 (확인 필요) | | | | | t1621447 | 유동오리탕거리
eat_mudeung_bori | 무등산 보리밥거리 | Mudeungsan Barley Rice Street | gwangju | food | 35.1465,126.987? | 광주 북구 무등산 방면 | boribap | | | | | | | 무등산보리밥거리
eat_sangmu | 상무초밥 | Sangmu Chobap | gwangju | food | 35.1565,126.8386? | 광주 서구 상무지구 | sushi | | | | | | |
eat_ssuks | 쑥스초코파이 | Ssuks Choco Pie | gwangju | cafe | 35.1353,126.7917? | 광주 광산구 송정동 1913송정역시장 근처 | chocopie | | | | | | |
eat_apilko | 아필코 본점 | Apilko | gwangju | cafe | 35.2141,126.8385?? | 광주 광산구 월계동 874-7 | panini | | | | | | |
eat_chwihong | 취홍 | Chwihong | gwangju | food | 35.21438,126.84955 | 광주 광산구 월계로 223-11 | chinese | 매일 11:20~14:30·17:20~21:00 · 첫째·셋째 월요일 휴무 | 11.33,21 | | | | k2758276 |
eat_hwajeong | 화정떡갈비 | Hwajeong Tteokgalbi | gwangju | food | 35.13927,126.79494 | 광주 광산구 광산로29번길 6 | tteokgalbi | 매일 09:30~21:30 | 9.5,21.5 | | | | k133461 |
eat_songjeong_tteok | 송정떡갈비 | Songjeong Tteokgalbi | gwangju | food | 35.13891,126.79482 | 광주 광산구 광산로29번길 1 | tteokgalbi | 월~토 09:30~21:20 · 일 휴무 · 첫째 월요일 휴무 | 9.5,21.33 | 0 | | | k134997 |
eat_seoulgop | 서울곱창 | Seoul Gopchang | gwangju | food | 35.13878,126.7966 | 광주 광산구 송정로15번길 71 | gopchang | 매일 10:30~21:00 | 10.5,21 | | | | k2849243 |
eat_buwonjip | 부원집 | Buwonjip | incheon | food | 37.4191,126.686? | 인천 연수구 연수동 연수역 근처 | samhap | | | | | | |
eat_baekmyeonok | 백면옥 | Baekmyeonok | incheon | food | 37.4163,126.678?? | 인천 연수구 먼우금로222번길 41 | pynaeng | | | | 12000;물냉면 12,000원대 | | |
eat_chaikhana | 차이하나 | Chaikhana | incheon | food | 37.42444,126.68102? | 인천 연수구 함박마을 | centasia | | | | | | | 차이하나Chaikhana
eat_shosh | 쇼쉬 | Shosh | incheon | food | 37.42444,126.68102? | 인천 연수구 함박마을 | centasia | | | | | | | 쇼쉬Shosh
eat_ikhlas | 이흘라스 | Ikhlas | incheon | food | 37.42444,126.68102? | 인천 연수구 함박마을 | centasia | | | | | | |
eat_tandir | 탄드르 하우스 | Tandir House | incheon | cafe | 37.42444,126.68102? | 인천 연수구 함박마을 | bakery | | | | | | |
eat_assorti | 아써르티 | Assorti | incheon | cafe | 37.42444,126.68102? | 인천 연수구 함박마을 공영주차장 근처 | bakery | | | | | | |
eat_drunkenthai | 드렁킨타이 송도점 | Drunken Thai Songdo | incheon | food | 37.3875,126.6637?? | 인천 연수구 송도과학로28번길 8 | thai | | | | 12000;팟타이 12,000원 | | |
eat_mirojeong | 미로정 | Mirojeong | seoul | food | 37.51717,127.04128? | 서울 강남구 | budae | | | | | old | |
eat_betong | 베통 | Betong | seoul | cafe | 37.51717,127.04128? | 서울 강남구 | bakery | | | | | | |
eat_seowon | 서원정육식당 | Seowon Jeongyuk Sikdang | seoul | food | 37.50115,127.03826? | 서울 강남구 역삼동 | hanwoogui | | | | | | |
eat_yeongdong | 영동삼미숯불갈비 | Yeongdong Sammi Galbi | seoul | food | 37.5123,127.0295? | 서울 강남구 논현동 영동시장 먹자골목 | galbi | | | | | pz | |
eat_timhowan | 팀호완 삼성점 | Tim Ho Wan Samseong | seoul | food | 37.51522,127.05497? | 서울 강남구 삼성동 | dimsum | | | | | b | |
eat_beijingduck | 베이징덕 | Beijing Duck | seoul | food | 37.51717,127.04128? | 서울 강남구 | peking | | | | | old pz | |
eat_gamasot | 순대국가마솥족발 | Sundaeguk Gamasot Jokbal | seoul | food | 37.5501,126.9803? | 서울 용산구 후암로 일대 | sundaejokbal | | | | | | |
eat_daewon | 대원식당 | Daewon Sikdang | seoul | food | 37.543,126.9856? | 서울 용산구 용산동 | saengseonbaek | | | | | | |
eat_sonmun | 손문 대구막창 갈매기살 | Sonmun Daegu Makchang | seoul | food | 37.5298,126.9646? | 서울 용산구 용산역 근처 | makchang | | | | | | |
eat_jeongseong | 정성손칼국수 | Jeongseong Son Kalguksu | seoul | food | 37.5298,126.9646? | 서울 용산구 용산역 근처 | kalguksu | | | | | | |
eat_eunhaeng | 은행나무포차 | Eunhaengnamu Pocha | seoul | food | 37.5298,126.9646? | 서울 용산구 용산역 근처 | pocha | | | | | | |
eat_alaziz | 알아지즈 | Al Aziz | seoul | food | 37.5322,126.9961? | 서울 용산구 우사단로 | kebab | | | | | | |
eat_istanbul | 이스탄불 딜라이트 | Istanbul Delight | seoul | cafe | 37.5334,126.9975? | 서울 용산구 우사단로 서울중앙성원 맞은편 | bakery | | | | | | |
eat_jayeondo | 자연도 소금빵 | Jayeondo Salt Bread | busan | cafe | 35.1631,129.1636? | 부산 해운대구 | saltbread | | | | | | | 자연도 소금빵 & 자연도해
eat_momos | 모모스커피 (해운대) | Momos Coffee Haeundae | busan | cafe | 35.1631,129.1636? | 부산 해운대구 | coffee | | | | | | | 모모스커피
eat_daegung | 대궐암소갈비 | Daegwol Amso Galbi | busan | food | 35.1631,129.1636? | 부산 해운대구 | amso | | | | | pz | |
eat_fiotto | 피오또 | Fiotto | busan | food | 35.1583,129.1817?? | 부산 해운대구 달맞이길117번가길 219 2층 | italian | | | | | s1 | | Fiotto피오또
eat_eojeonga | 어전가 | Eojeonga | sokcho | food | 38.2073,128.592? | 강원 속초시 | jorim | | | | | | |
eat_makgeollippang | 강원도막걸리빵 | Gangwondo Makgeolli Ppang | sokcho | cafe | 38.2073,128.592? | 강원 속초시 | makgeolli | | | | | | |
eat_janggun | 장군시오야끼 | Janggun Sioyaki | sokcho | food | 38.2073,128.592? | 강원 속초시 | daepae | | | | | | |
eat_seungjinho | 승진호 홍게무한리필 | Seungjinho Red Crab | sokcho | food | 38.2073,128.592? | 강원 속초시 수협어판장 근처 | hongge | | | | | pz | |
eat_hoega | 회가 | Hoega | sokcho | food | 38.2073,128.592? | 강원 속초시 | hoe | | | | | pz | |
eat_sonamu | 소나무집 | Sonamujip | daejeon | food | 36.3266,127.4297?? | 대전 중구 대종로460번길 57 | unknown | | | | | | |
eat_onoma | 호텔 오노마 라운지 | Hotel Onoma Lounge | daejeon | food | 36.3543,127.389? | 대전 서구 둔산 권역 | hotelres | | | | | pz | |
eat_galma | 갈마살롱 | Galma Salon | daejeon | food | 36.3485,127.3696? | 대전 서구 갈마동 | italian | | | | | | |
eat_oncheonkal | 온천칼국수 | Oncheon Kalguksu | daejeon | food | 36.3537,127.345? | 대전 유성구 봉명동 | kalguksu | | | | | | |
eat_nongminppyeo | 농민뜨끈이 옥천뼈구이 | Nongmin Ttukkeuni | daejeon | food | 36.3537,127.345? | 대전 유성구 봉명동 | ppyeo | | | | | | |
eat_chunbok | 춘복여관경양식 | Chunbok Gyeongyangsik | daejeon | food | 36.4486,127.4285? | 대전 대덕구 신탄진 권역 | donkkaseu | | | | | | |
eat_jejuguk | 정성듬뿍제주국 | Jeongseong Deumppuk Jejuguk | jeju | food | 33.51204,126.52018?? | 제주 제주시 삼도2동 1069-2 | jejuguk | | | | | | |
eat_haengbokmil | 행복밀 | Haengbokmil | jeju | cafe | 33.4998,126.5313? | 제주 제주시 | bakery | | | | | | |
eat_moderndombe | 제주고기국수 모던돔베 | Modern Dombe | jeju | food | 33.4781,126.4755? | 제주 제주시 노형동 | dombeguksu | | | | | | |
eat_kimheeseon | 김희선 몸국 | Kim Heeseon Momguk | jeju | food | 33.514,126.512?? | 제주 제주시 용담3동 1174-1 | momguk | | | | | | |
eat_mosalmul | 모살물 | Mosalmul | jeju | food | 33.4998,126.5313? | 제주 제주시 | hoe | | | | | pz | |
eat_mokhwa | 목화백화점 뽕뽕스넥 | Mokhwa Ppongppong Snack | jeju | food | 33.2483,126.561? | 제주 서귀포시 | bunsik | | | | | | |
eat_nammaene | 남매네흑돼지 | Nammaene Heukdwaeji | jeju | food | 33.2483,126.561? | 제주 서귀포시 | heukdwaeji | | | | | pz | |
eat_giheung | 기흥어물 | Giheung Eomul | jeju | food | 33.2483,126.561? | 제주 서귀포시 | godeungeo | | | | | pz | |
eat_hamdeokhoechun | 함덕회춘 | Hamdeok Hoechun | jeju | food | 33.54313,126.66248 | 제주 제주시 조천읍 신북로 489 | hanjeong | 화~일 10:30~21:00 (준비시간 15:00~17:00) · 월 휴무 | 10.5,21 | 1 |  |  | k2854403 |
eat_woljeongribbap | 월정리갈비밥 | Woljeongri Galbibap | jeju | food | 33.55489,126.79681 | 제주 제주시 구좌읍 월정7길 46 | heukdwaeji | 매일 11:00~19:30 (브레이크타임 14:30~17:00) | 11,19.5 |  |  |  | k2779435 |
eat_geuriunbada | 그리운바다성산포 | Geuriun Bada Seongsanpo | jeju | food | 33.46989,126.92999 | 제주 서귀포시 성산읍 성산등용로 94 | godeungeo | 수~월 09:00~21:30 (마지막 주문 20:30) · 화 휴무 | 9,21.5 | 2 |  |  | k2859164 |
eat_haewat | 해왓 | Haewat | jeju | food | 33.43852,126.91717 | 제주 서귀포시 성산읍 신고로 30-1 | galchi | 목~화 09:00~21:00 (마지막 주문 19:50) · 수 휴무 | 9,21 | 3 |  |  | k2755470 |
eat_jejugwanghae | 제주광해 애월점 | Jeju Gwanghae Aewol | jeju | food | 33.48775,126.39043 | 제주 제주시 애월읍 애월해안로 867 | galchi | 매일 10:00~20:00 (마지막 주문 19:00, 재료 소진 시 조기 마감) | 10,20 |  |  |  | k2758900 |
eat_ttungttanji | 뚱딴지 애월본점 | Ttungttanji Aewol | jeju | food | 33.47456,126.35468 | 제주 제주시 애월읍 부룡수길 17 | hallabulgogi | 매일 11:00~23:00 (마지막 주문 22:30) | 11,23 |  |  |  | k2870602 |
eat_jungmun_ramyeon | 중문해물라면오빠네 본점 | Jungmun Haemul Ramyeon Oppane | jeju | food | 33.25836,126.40808 | 제주 서귀포시 일주서로 962 | haemulramyeon | 매일 10:00~20:30 (마지막 주문 20:00) | 10,20.5 |  |  |  | k2858991 |
eat_jojoeun | 이조은식당 | Ijoeun Sikdang | jeju | food | 33.25511,126.41613 | 제주 서귀포시 천제연로 97 | galchi | 매일 08:30~22:00 | 8.5,22 |  |  |  | k2843955 |
eat_mokhwa_asan | 목화반점 | Mokhwa Banjeom | asan | food | 36.76154,127.01915 | 충남 아산시 온주길 28-8 | tangsuyuk | 화~일 10:40~18:00 · 월 휴무 | 10.67,18 | 1 |  |  | k800487 |
eat_15dakgalbi | 1.5닭갈비 본점 | 1.5 Dakgalbi | chuncheon | food | 37.87635,127.75313 | 강원 춘천시 후만로 77 | dakgalbi | 매일 11:00~22:00 (마지막 주문 20:30) · 매달 넷째 주 수요일 휴무 | 11,22 |  |  |  | k2914168 |
eat_nanseolheon | 난설헌메밀촌 | Nanseolheon Memilchon | gangneung | food | 37.78530,128.90383 | 강원 강릉시 난설헌로 105 | makguksu | 매일 10:30~18:00 · 매월 첫째·셋째 수요일 휴무 | 10.5,18 |  |  |  | k3536590 |
eat_gangneungguksi | 강릉국시집 | Gangneung Guksijip | gangneung | food | 37.75976,128.89690 | 강원 강릉시 강릉대로 244 | kalguksu | 매일 17:00~06:00 | 17,24 |  |  |  | k3532520 |
eat_hwangnambibim | 황남비빔밥 | Hwangnam Bibimbap | gyeongju | food | 35.83408,129.21028 | 경북 경주시 첨성로73번길 11 | bibimbap | 매일 10:00~21:00 (준비 15:30~17:00, 마지막 주문 20:30) | 10,21 |  |  |  | k2840919 |
eat_hyanghwajeong | 향화정 | Hyanghwajeong | gyeongju | food | 35.83808,129.20921 | 경북 경주시 사정로57번길 17 | bibimbap | 매일 11:00~21:30 (준비 15:00~17:00, 저녁 마지막 주문 20:30) | 11,21.5 |  |  |  | k2736673 |
eat_hanulbapsang | 한울밥상 | Hanul Bapsang | jeonju | food | 35.81872,127.15497 | 전북 전주시 완산구 기린대로 104 | hanjeong | 목~화 10:30~21:00 (준비 15:00~17:00) · 수 휴무 | 10.5,21 | 3 |  |  | k2840189 |
eat_hwasanmulgalbi | 화산물갈비 전주본점 | Hwasan Mulgalbi Jeonju | jeonju | food | 35.81758,127.11607 | 전북 전주시 완산구 신촌4길 19 | mulgalbi | 매일 11:30~22:00 (평일 준비 15:00~17:00) | 11.5,22 |  |  |  | k2930201 |
eat_neulpureun | 늘푸른식당 게장백반 | Neulpureun Sikdang | yeosu | food | 34.73129,127.72297 | 전남 여수시 봉산남8길 14 | gejang | 매일 06:00~21:00 | 6,21 |  |  |  | k2931142 |
eat_guryongpo_yurim | 구룡포유림식당 | Guryongpo Yurim Sikdang | pohang | food | 35.99088,129.55524 | 경북 포항시 남구 호미로 227-6 | morigukso | 매일 11:00~18:00 (재료 소진 시 마감) | 11,18 |  |  |  | k2839194 |
eat_hangnamujja | 항남우짜 | Hangnam Ujja | tongyeong | food | 34.84118,128.42228 | 경남 통영시 동충4길 15 | ujja | 10:00~03:00 · 비정기 휴무 | 10,24 |  |  |  | k2788054 |
eat_namhaehyangchon | 남해향촌 | Namhae Hyangchon | namhae | food | 34.80743,128.03618 | 경남 남해군 삼동면 동부대로 1278 | unknown | 매일 09:00~21:00 (마지막 주문 20:00) | 9,21 |  |  |  | k2766671 |
eat_pomiaguzzim | 포미아구찜 평화광장점 | Pomi Agujjim Peace Plaza | mokpo | food | 34.79615,126.43061 | 전남 목포시 평화로 53-3 1층 | agujjim | 화~일 11:00~21:30 (브레이크 15:00~17:00) · 월 휴무 | 11,21.5 | 1 |  |  | k2876266 |
eat_gunsandaejeon | 군산대전횟집 | Gunsan Daejeon Hoetjip | gunsan | food | 35.99351,126.70886 | 전북 군산시 내항2길 149 | hoe | 화~일 10:00~22:00 · 월 휴무 | 10,22 | 1 |  |  | k2904934 |
eat_ttungbo | 뚱보식당 | Ttungbo Sikdang | gunsan | food | 35.98228,126.71007 | 전북 군산시 오룡로 58-2 | baekban | 수~월 08:00~16:00 (재료 소진 시 종료) · 화 휴무 | 8,16 | 2 |  |  | k2904356 |
eat_hyangmi | 향미식당 | Hyangmi Sikdang | danyang | food | 37.02982,128.30375 | 충북 단양군 매포읍 평동4길 5 | tangsuyuk | 화~일 11:00~19:00 (마지막 주문 18:40) · 월 휴무 | 11,19 | 1 |  |  | k2761721 |
eat_sigolsikdang | 시골식당 (포천) | Sigol Sikdang Pocheon | pocheon | food | 37.92926,127.22398 | 경기 포천시 신북면 호국로 2006 | galchi | 목~화 05:00~15:00 (마지막 주문 14:55) · 수 휴무 | 5,15 | 3 |  |  | k2855916 |
eat_yetgoeul | 옛고을토속순두부 | Yetgoeul Sundubu | gyeongju | food | 35.84146,129.25053 | 경북 경주시 숲머리길 132 | dubu | 매일 09:30~20:00 | 9.5,20 |  |  |  | k2904285 |
eat_yetjeong | 옛정 | Yetjeong | gyeongju | food | 35.84105,129.24931 | 경북 경주시 숲머리길 120 | hanjeong | 화~일 11:00~21:00 (준비 15:00~17:00, 마지막 주문 20:00) · 월 휴무 | 11,21 | 1 |  |  | k2840380 |
eat_jorongbak | 조롱박 | Jorongbak | yeosu | food | 34.74080,127.73333 | 전남 여수시 통제영2길 8-9 | agujjim | 매일 10:00~22:00 | 10,22 |  |  |  | k2925083 |
eat_sunsimwon | 순심원 | Sunsimwon | yeosu | food | 34.73977,127.73446 | 전남 여수시 교동남1길 5-17 | jjajang | 토~목 11:00~20:00 (준비 15:00~17:00, 목 11:00~15:00) · 금 휴무 | 11,20 | 5 |  |  | k2752500 |
eat_haedonghoe | 해동회수산 | Haedong Hoesusan | pohang | food | 36.04625,129.36935 | 경북 포항시 북구 대신로26번길 12 | hoe | 매일 09:30~21:30 | 9.5,21.5 |  |  |  | k2929394 |
eat_123gimbap | 123할매김밥 | 123 Halmae Gimbap | tongyeong | food | 34.84052,128.42155 | 경남 통영시 통영해안로 233-1 | gimbap |  |  |  |  |  | k2572306 |
eat_myeongin | 명인집 | Myeonginjip | mokpo | food | 34.79886,126.42223 | 전남 목포시 하당로30번길 14 | galchi | 매일 11:00~22:00 (준비 16:00~17:00) | 11,22 |  |  |  | k1841405 |
eat_yuseong | 유성횟집 | Yuseong Hoetjip | mokpo | food | 34.80798,126.36559 | 전남 목포시 청호로219번길 34-15 | hoe | 목~화 11:00~21:00 (일 11:30~) · 수 휴무 | 11,21 | 3 |  |  | k1985851 |
eat_gyeongnam | 경남식당 | Gyeongnam Sikdang | danyang | food | 36.98838,128.38219 | 충북 단양군 단양읍 고수동굴길 4-2 | tteokgalbi | 매일 08:30~19:00 (마지막 주문 18:30) | 8.5,19 |  |  |  | k2857693 |
eat_borigotgan | 보리곳간 | Bori Gotgan | danyang | food | 37.02615,128.38486 | 충북 단양군 가곡면 사평3길 6-1 | baekban | 매일 10:00~19:00 (준비 15:00~16:30) | 10,19 |  |  |  | k2857930 |
eat_cheonggiwa | 청기와민속식당 | Cheonggiwa Minsok Sikdang | andong | food | 36.54936,128.52667 | 경북 안동시 풍천면 전서로 214-6 | jjimdak | 매일 09:00~19:00 | 9,19 |  |  |  | k2679320 |
eat_eruwha | 에루화 | Eruwha | jeonju | food | 35.83702,127.10732 | 전북 전주시 완산구 고사평5길 25 | tteokgalbi | 매일 11:00~21:00 (마지막 주문 20:20) | 11,21 |  |  |  | k1985795 |
eat_unakmountain | 운악산의뜰 | Unaksan Euitteul | pocheon | food | 37.92054,127.30590 | 경기 포천시 일동면 화동로599번길 38 | ori | 화~일 09:30~21:30 · 월 휴무 | 9.5,21.5 | 1 |  |  | k1983374 |
eat_8beon | 8번식당 | 8beon Sikdang | daegu | food | 35.87236,128.58689 | 대구 중구 서성로13길 8 | gukbap | 월~토 10:00~21:30 (마지막 주문 21:00), 일 10:00~20:30 | 10,21.5 |  |  |  | k2778496 |
eat_imo | 이모식당 | Imo Sikdang | daegu | food | 35.87224,128.58689 | 대구 중구 서성로13길 9 | sundaeguk | 화~일 10:00~20:00 · 월 휴무 | 10,20 | 1 |  |  | k2866206 |
eat_jingogae | 진고개식당 | Jingogae Sikdang | pyeongchang | food | 37.70273,128.60241 | 강원 평창군 진부면 진고개로 406-4 | boribap | 매일 11:30~20:00 (마지막 주문 19:00) | 11.5,20 |  |  |  | k2793338 |
eat_mukhyang | 묵향 | Mukhyang | andong | food | 36.57320,128.68535 | 경북 안동시 경동로 220 | hanwoo | 매일 11:00~21:30 (마지막 주문 20:30) | 11,21.5 |  |  |  | k1693775 |
eat_kongirang | 소양강농원 콩이랑두부랑 | Soyanggang Nongwon Kongirang | chuncheon | food | 37.90838,127.73207 | 강원 춘천시 사우벌길 15 | dubu | 목~화 10:30~21:00 (준비 15:00~17:00, 마지막 주문 20:00) · 수 휴무 | 10.5,21 | 3 |  |  | k2893930 |
eat_hwangtae_tongnamu | 황태통나무집식당 | Hwangtae Tongnamujip | pyeongchang | food | 37.68654,128.69474 | 강원 평창군 대관령면 경강로 5098 | deodeok | 매일 07:00~22:00 | 7,22 |  |  |  | k2783799 |
eat_hwangtaechon | 대관령황태촌 | Daegwallyeong Hwangtaechon | pyeongchang | food | 37.66486,128.70923 | 강원 평창군 대관령면 송전길 14 | hwangtae | 매일 07:00~19:00 (마지막 주문 18:40) | 7,19 |  |  |  | k135473 |
"""
