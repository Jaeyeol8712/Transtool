#!/usr/bin/env python3
"""지역 추천 특산물 (2026-12-25 대표 "국내 해외 지역마다 추천 특산물도 알려주고") → klink/specialty.json
한 줄 = 지역 | 챙겨 올 것 ; … | 현지에서 먹을 것 ; …     한 항목 = 한국어/영어/중국어/일본어
근거가 있는 것만 넣는다. 근거가 없는 지역은 비워 둔다(화면에 카드가 나오지 않음). 가게·상표 이름은 넣지 않는다.
근거
 - 국내 농산물: 농식품부 지리적표시 등록 / 수산물: 국립수산물품질관리원·해양수산부 지리적표시 / 임산물: 산림청 지리적표시(정책브리핑·일본 특허청에 실린 협정 목록)
 - 이천도자기: 특허청 지리적표시 단체표장
 - 일본: 경제산업성 지정 전통적 공예품, 농림수산성 GI, 후쿠오카현·일본정부관광국 안내
 - 대만: 교통부 관광서 기념품 안내 / 베트남·태국·말레이시아·인도네시아: 지리적표시 등록(ASEAN GI)
 - 12-25 추가: 문경시 농특산품 안내, 경기도귀농귀촌지원센터(양평), 전북농업기술원(김제), 디지털제천문화대전, 옥천군·화순군 발표, 고성군 축제 안내, 수협(동해)
   태국 지식재산국 GI 등록표(2023-11-02), 필리핀 IPOPHL GI 4종, 베트남 지식재산국 GI 책자
 - 그 밖의 먹거리: K링크에 이미 확인해 실은 장소와 여행 글
해외의 고기·육가공품·생과일은 한국에 가져올 수 없어 '현지에서' 쪽에만 둔다."""
import json, os, sys
D = """
busan|기장 미역·다시마/Gijang seaweed/机张裙带菜·海带/機張わかめ・昆布;대저 토마토/Daejeo tomatoes/大渚番茄/大渚トマト|
jeju|한라봉/Hallabong tangerines/汉拿峰柑橘/ハルラボン;제주 녹차/Jeju green tea/济州绿茶/済州緑茶;제주 돼지고기/Jeju pork/济州猪肉/済州豚|
gyeongju|찰보리빵/Glutinous barley pancakes/糯大麦饼/もち麦パン;천년한우/Gyeongju Hanwoo beef/庆州韩牛/慶州韓牛|
gangneung||초당 순두부/Chodang soft tofu/草堂嫩豆腐/草堂スンドゥブ
jeonju|초코파이/Jeonju choco pie/全州巧克力派/全州チョコパイ;모주/Moju (mild spiced rice drink)/母酒/母酒（モジュ）|
yeosu|돌산 갓김치/Dolsan mustard-leaf kimchi/突山芥菜泡菜/突山カラシナキムチ;거문도 쑥/Geomundo mugwort/巨文岛艾草/巨文島よもぎ;여수 굴/Yeosu oysters/丽水牡蛎/麗水カキ|
gunsan|찰쌀보리쌀/Glutinous barley/糯大麦/もち麦;군산 쌀/Gunsan rice/群山大米/群山米|
mokpo||홍어/Fermented skate/斑鳐/ホンオ（ガンギエイ）
danyang|단양 마늘/Danyang garlic/丹阳大蒜/丹陽にんにく|
pohang|포항 시금치/Pohang spinach/浦项菠菜/浦項ほうれん草|
sokcho||오징어순대/Stuffed squid/鱿鱼米肠/イカスンデ;닭강정/Sweet crispy chicken/甜辣炸鸡块/タッカンジョン
daegu||막창구이/Grilled makchang (tripe)/烤牛皱胃/マクチャン焼き
chuncheon||닭갈비/Dakgalbi/铁板鸡排/タッカルビ;막국수/Buckwheat noodles/荞麦面/マッククス
tongyeong|꿀빵/Honey buns/蜂蜜面包/ハチミツパン;나전칠기/Mother-of-pearl lacquerware/螺钿漆器/螺鈿漆器;누비 소품/Quilted goods/绗缝制品/ヌビ小物|
ulsan|외고산 옹기/Oegosan onggi pottery/外高山瓮器/外高山オンギ|언양불고기/Eonyang bulgogi/彦阳烤肉/彦陽プルコギ
damyang|담양 딸기/Damyang strawberries/潭阳草莓/潭陽いちご;담양 죽순/Damyang bamboo shoots/潭阳竹笋/潭陽たけのこ|
gapyeong|가평 잣/Gapyeong pine nuts/加平松子/加平の松の実|
incheon|소래포구 젓갈/Sorae Port salted seafood/苏莱浦口虾酱·鱼酱/蘇莱浦口の塩辛|짜장면/Jajangmyeon/炸酱面/ジャージャー麺
andong|안동 간고등어/Andong salted mackerel/安东咸青花鱼/安東塩サバ;안동포/Andong hemp cloth/安东麻布/安東布（麻布）|
namhae|남해 마늘/Namhae garlic/南海大蒜/南海にんにく|
wonju|치악산 복숭아/Chiaksan peaches/雉岳山桃子/雉岳山の桃|
paju|장단콩/Jangdan soybeans/长湍大豆/長湍大豆|
suncheon|순천만 가리맛조개/Suncheon Bay razor clams/顺天湾缢蛏/順天湾のアゲマキ貝|
suwon||수원 왕갈비/Suwon galbi/水原王排骨/水原カルビ;통닭/Whole fried chicken/炸全鸡/丸揚げチキン
pocheon||이동갈비/Idong galbi/二东排骨/二東カルビ
buyeo|부여 밤/Buyeo chestnuts/扶余栗子/扶余の栗;부여 표고/Buyeo shiitake/扶余香菇/扶余しいたけ|
namwon||추어탕/Loach soup/泥鳅汤/どじょう汁
geoje|맹종죽순/Moso bamboo shoots/孟宗竹笋/孟宗竹のたけのこ|겨울 대구/Winter cod/冬季鳕鱼/冬のタラ
yangyang|양양 송이/Yangyang pine mushrooms/襄阳松茸/襄陽松茸|
pyeongchang|진부 당귀/Jinbu angelica root/珍富当归/珍富トウキ|
jeongseon|정선 황기/Jeongseon astragalus/旌善黄芪/旌善黄耆;정선 찰옥수수/Jeongseon waxy corn/旌善糯玉米/旌善もちとうもろこし|
taean|태안 달래/Taean wild chives/泰安小根蒜/泰安のヒメニラ|
boryeong||키조개/Pen shells/江珧蛤/タイラギ
gongju|정안 밤/Jeongan chestnuts/正安栗子/正安の栗|
ganghwa|강화 약쑥/Ganghwa mugwort/江华药艾/江華薬よもぎ|
jinju||육회비빔밥/Beef tartare bibimbap/生拌牛肉拌饭/ユッケビビンバ
samcheok|삼척 마늘/Samcheok garlic/三陟大蒜/三陟にんにく|
yeongwol|영월 고추·고춧가루/Yeongwol chili and powder/宁越辣椒·辣椒粉/寧越唐辛子・粉|
hadong|하동 녹차/Hadong green tea/河东绿茶/河東緑茶;악양 대봉감/Agyang Daebong persimmons/岳阳大峰柿/岳陽テボン柿|
boseong|보성 녹차/Boseong green tea/宝城绿茶/宝城緑茶;벌교 꼬막/Beolgyo cockles/筏桥泥蚶/筏橋コマク貝;보성 키위/Boseong kiwis/宝城猕猴桃/宝城キウイ|
gurye|구례 산수유/Gurye cornelian cherries/求礼山茱萸/求礼サンシュユ|
inje|인제 곰취/Inje gomchwi greens/麟蹄熊蔬/麟蹄コムチュィ;인제 콩/Inje soybeans/麟蹄大豆/麟蹄大豆|
hongcheon|홍천 찰옥수수/Hongcheon waxy corn/洪川糯玉米/洪川もちとうもろこし;홍천 한우/Hongcheon Hanwoo beef/洪川韩牛/洪川韓牛|
gangjin|강진 청자/Gangjin celadon/康津青瓷/康津青磁|
haenam|해남 고구마/Haenam sweet potatoes/海南红薯/海南さつまいも;해남 김/Haenam laver/海南紫菜/海南のり;겨울배추/Winter cabbage/冬白菜/冬白菜|
wando|완도 전복/Wando abalone/莞岛鲍鱼/莞島アワビ;완도 김·미역·다시마/Wando seaweed/莞岛海藻/莞島の海藻|
jindo|진도 홍주/Jindo Hongju liquor/珍岛红酒（烧酒）/珍島紅酒;진도 울금/Jindo turmeric/珍岛郁金/珍島ウコン;진도 대파/Jindo green onions/珍岛大葱/珍島ネギ|
gochang|고창 복분자주/Gochang black raspberry wine/高敞覆盆子酒/高敞覆盆子酒;고창 수박/Gochang watermelon/高敞西瓜/高敞スイカ|
buan|부안 오디/Buan mulberries/扶安桑葚/扶安の桑の実|
muju|무주 사과/Muju apples/茂朱苹果/茂朱りんご;무주 머루와인/Muju wild grape wine/茂朱山葡萄酒/茂朱山ぶどうワイン|
iksan|익산 보석·귀금속/Iksan jewelry/益山珠宝/益山の宝飾品|
yeongju|풍기 인삼/Punggi ginseng/丰基人参/豊基高麗人参|
yeongdeok|영덕 송이/Yeongdeok pine mushrooms/盈德松茸/盈徳松茸|영덕 대게/Yeongdeok snow crab/盈德雪蟹/盈徳ズワイガニ
uljin|울진 송이/Uljin pine mushrooms/蔚珍松茸/蔚珍松茸|울진 대게/Uljin snow crab/蔚珍雪蟹/蔚珍ズワイガニ
miryang|얼음골 사과/Eoreumgol apples/冰谷苹果/オルムゴルりんご;밀양 대추/Miryang jujubes/密阳大枣/密陽ナツメ|
seosan|팔봉산 감자/Palbongsan potatoes/八峰山土豆/八峰山じゃがいも|
yeoju|여주 쌀/Yeoju rice/骊州大米/驪州米|
icheon|이천 쌀/Icheon rice/利川大米/利川米;이천 도자기/Icheon ceramics/利川陶瓷/利川陶磁器|
cheongsong|청송 사과/Cheongsong apples/青松苹果/青松りんご|
ulleungdo|울릉도 삼나물·참고비·미역취/Ulleungdo mountain greens/郁陵岛山野菜/鬱陵島の山菜;울릉도 고로쇠 수액/Ulleungdo maple sap/郁陵岛枫树液/鬱陵島カエデ樹液|
sancheong|산청 곶감/Sancheong dried persimmons/山清柿饼/山清干し柿|
hapcheon||삼가 한우/Samga Hanwoo beef/三嘉韩牛/三嘉韓牛
jinan|진안 홍삼/Jinan red ginseng/镇安红参/鎮安紅参|
gokseong|곡성 멜론/Gokseong melons/谷城甜瓜/谷城メロン;곡성 토란/Gokseong taro/谷城芋头/谷城里芋|
sinan|신안 천일염/Sinan sea salt/新安日晒盐/新安天日塩;신안 김/Sinan laver/新安紫菜/新安のり|
gimhae|진영 단감/Jinyeong sweet persimmons/进永甜柿/進永の甘柿|
geochang|거창 사과/Geochang apples/居昌苹果/居昌りんご|거창 한우/Geochang Hanwoo beef/居昌韩牛/居昌韓牛
hamyang|함양 곶감/Hamyang dried persimmons/咸阳柿饼/咸陽干し柿|
goryeong|고령 감자/Goryeong potatoes/高灵土豆/高霊じゃがいも;고령 수박/Goryeong watermelon/高灵西瓜/高霊スイカ|
yeongcheon|영천 포도/Yeongcheon grapes/永川葡萄/永川ぶどう|
cheongdo|청도 반시/Cheongdo flat persimmons/清道盘柿/清道盤柿;한재 미나리/Hanjae water dropwort/汉峙水芹/ハンジェせり|
bonghwa|봉화 송이/Bonghwa pine mushrooms/奉化松茸/奉化松茸|한약우/Herb-fed Hanwoo beef/韩药牛/韓薬牛
yecheon|예천 참기름/Yecheon sesame oil/醴泉芝麻油/醴泉ごま油|
sangju|상주 곶감/Sangju dried persimmons/尚州柿饼/尚州干し柿|
gimcheon|김천 자두/Gimcheon plums/金泉李子/金泉すもも;김천 포도/Gimcheon grapes/金泉葡萄/金泉ぶどう|
uiseong|의성 마늘/Uiseong garlic/义城大蒜/義城にんにく|
goesan|괴산 찰옥수수/Goesan waxy corn/槐山糯玉米/槐山もちとうもろこし;괴산 고추/Goesan chili/槐山辣椒/槐山唐辛子|
chungju|충주 사과/Chungju apples/忠州苹果/忠州りんご;충주 밤/Chungju chestnuts/忠州栗子/忠州の栗|
boeun|보은 대추/Boeun jujubes/报恩大枣/報恩ナツメ|
yeongdong|영동 포도/Yeongdong grapes/永同葡萄/永同ぶどう;영동 곶감/Yeongdong dried persimmons/永同柿饼/永同干し柿|
nonsan|논산 딸기/Nonsan strawberries/论山草莓/論山いちご|
seocheon|한산 소곡주/Hansan Sogokju rice wine/韩山素谷酒/韓山素麹酒;한산 모시/Hansan ramie/韩山苎麻布/韓山モシ|
yesan|예산 사과/Yesan apples/礼山苹果/礼山りんご|
dangjin|꽈리고추/Shishito peppers/皱皮辣椒/シシトウ|
hongseong|토굴 새우젓/Cave-aged salted shrimp/土窟虾酱/土窟アミの塩辛|홍성 한우/Hongseong Hanwoo beef/洪城韩牛/洪城韓牛
wanju|동상 곶감/Dongsang dried persimmons/东上柿饼/東上干し柿|
jeongeup||쌍화차/Ssanghwa-cha herbal tea/双和茶/双和茶
imsil|임실 치즈/Imsil cheese/任实奶酪/任実チーズ|
sunchang|순창 고추장/Sunchang gochujang/淳昌辣椒酱/淳昌コチュジャン|
yeonggwang|모싯잎 송편/Ramie-leaf songpyeon/苎麻叶松饼/モシの葉ソンピョン;영광 고추/Yeonggwang chili/灵光辣椒/霊光唐辛子|
naju|나주 배/Naju pears/罗州梨/羅州梨|
yeongam|영암 무화과/Yeongam figs/灵岩无花果/霊岩いちじく;영암 대봉감/Yeongam Daebong persimmons/灵岩大峰柿/霊岩テボン柿|
jangheung|장흥 표고버섯/Jangheung shiitake/长兴香菇/長興しいたけ;장흥 키조개/Jangheung pen shells/长兴江珧蛤/長興タイラギ;장흥 매생이/Jangheung maesaengi seaweed/长兴青海苔/長興メセンイ|
goheung|고흥 유자/Goheung yuja/高兴柚子/高興柚子;고흥 석류/Goheung pomegranates/高兴石榴/高興ザクロ;고흥 김/Goheung laver/高兴紫菜/高興のり|
gwangyang|광양 매실/Gwangyang plums (maesil)/光阳青梅/光陽の梅;백운산 고로쇠 수액/Baegunsan maple sap/白云山枫树液/白雲山カエデ樹液|
cheorwon|철원 쌀/Cheorwon rice/铁原大米/鉄原米|
hwacheon|화천 토마토/Hwacheon tomatoes/华川番茄/華川トマト|산천어/Mountain trout/山鳟鱼/ヤマメ
taebaek|태백 곰취/Taebaek gomchwi greens/太白熊蔬/太白コムチュィ|
sacheon|사천 풋마늘/Sacheon green garlic/泗川青蒜/泗川葉にんにく|
changnyeong|창녕 양파/Changnyeong onions/昌宁洋葱/昌寧玉ねぎ;창녕 마늘/Changnyeong garlic/昌宁大蒜/昌寧にんにく|
gwangju||송정 떡갈비/Songjeong tteokgalbi/松汀牛肉饼/松汀トッカルビ
tokyo|에도 키리코 유리/Edo Kiriko cut glass/江户切子玻璃/江戸切子;에도 목판화/Edo woodblock prints/江户木版画/江戸木版画|
osaka|사카이 칼(부치는 짐에)/Sakai blades (checked bag)/堺打刀具（须托运）/堺打刃物（預け荷物へ）;오사카 주석 그릇/Osaka tinware/大阪锡器/大阪浪華錫器|타코야키/Takoyaki/章鱼烧/たこ焼き
kyoto|우지 녹차/Uji tea/宇治茶/宇治茶;기요미즈 도자기/Kiyomizu ware/清水烧/清水焼;교토 부채/Kyoto fans/京扇子/京扇子|
fukuoka|명란(멘타이코)/Mentaiko (spicy cod roe)/明太子/明太子;야메 녹차/Yame tea/八女茶/八女茶;하카타 인형/Hakata dolls/博多人偶/博多人形|
sapporo||삿포로 라멘/Sapporo ramen/札幌拉面/札幌ラーメン
okinawa|류큐 유리/Ryukyu glass/琉球玻璃/琉球ガラス;쓰보야 도자기/Tsuboya ware/壶屋烧/壺屋焼;빈가타 염색/Bingata textiles/红型染/びんがた|
nagoya|핫초미소(된장)/Hatcho miso/八丁味噌/八丁味噌;아리마쓰 홀치기염색/Arimatsu shibori/有松绞染/有松・鳴海絞|히쓰마부시/Hitsumabushi eel/鳗鱼三吃/ひつまぶし
hakodate||오징어회/Squid sashimi/鱿鱼刺身/イカ刺し;시오라멘/Shio ramen/盐味拉面/塩ラーメン
beppu|벳푸 대나무 공예/Beppu bamboo craft/别府竹艺/別府竹細工|온천 증기찜/Onsen-steamed food/温泉蒸料理/地獄蒸し
matsuyama|도베 도자기/Tobe ware/砥部烧/砥部焼|귤 주스/Mandarin juice/蜜橘汁/みかんジュース
kagoshima|사쓰마 도자기/Satsuma ware/萨摩烧/薩摩焼;가루칸 떡/Karukan cake/轻羹/かるかん;항아리 흑초/Jar-aged black vinegar/壶造黑醋/壺造り黒酢|흑돼지/Kurobuta pork/黑猪肉/黒豚
shizuoka|시즈오카 녹차/Shizuoka tea/静冈茶/静岡茶;스루가 대나무 공예/Suruga bamboo craft/骏河竹艺/駿河竹千筋細工|장어덮밥/Eel rice bowl/鳗鱼饭/うな重
takamatsu|마루가메 부채/Marugame fans/丸龟团扇/丸亀うちわ;가가와 칠기/Kagawa lacquerware/香川漆器/香川漆器;사누키 흰 된장/Sanuki white miso/赞岐白味噌/讃岐白みそ|
nagasaki|카스텔라/Castella/长崎蛋糕/カステラ;하사미 도자기/Hasami ware/波佐见烧/波佐見焼|나가사키 짬뽕/Nagasaki champon/长崎什锦面/長崎ちゃんぽん
hiroshima|모미지 만주/Momiji manju/红叶馒头/もみじ饅頭;구마노 붓/Kumano brushes/熊野笔/熊野筆|굴구이/Grilled oysters/烤牡蛎/焼き牡蠣
kobe|단바 도자기/Tamba ware/丹波立杭烧/丹波立杭焼|고베규/Kobe beef/神户牛/神戸ビーフ
hakone|요세기 나무 공예/Yosegi marquetry/寄木细工/寄木細工|검은 달걀/Black eggs/黑鸡蛋/黒たまご
nara|나라 먹·붓/Nara ink and brushes/奈良墨·笔/奈良墨・奈良筆|감잎초밥/Persimmon-leaf sushi/柿叶寿司/柿の葉寿司
kanazawa|금박 공예/Gold leaf craft/金箔工艺/金沢箔;구타니 도자기/Kutani ware/九谷烧/九谷焼|
kumamoto|히고 상감 공예/Higo inlay/肥后镶嵌/肥後象がん|바사시(말고기회)/Basashi (horse sashimi)/马肉刺身/馬刺し
yokohama||차이나타운 만두·딤섬/Chinatown dumplings/中华街包子·点心/中華街の肉まん・点心
miyakojima|미야코 직물/Miyako-jofu cloth/宫古上布/宮古上布|망고/Mango/芒果/マンゴー
sendai|미야기 고케시 인형/Miyagi kokeshi dolls/宫城木芥子/宮城伝統こけし|규탄(소 혀 구이)/Gyutan (grilled beef tongue)/烤牛舌/牛たん;즌다모치/Zunda mochi/毛豆泥年糕/ずんだ餅
yufuin|벳푸 대나무 공예/Beppu bamboo craft/别府竹艺/別府竹細工|롤케이크/Roll cake/蛋糕卷/ロールケーキ
takayama|히다 슌케이 칠기/Hida Shunkei lacquerware/飞驒春庆漆器/飛騨春慶|히다규/Hida beef/飞驒牛/飛騨牛;미타라시 당고/Mitarashi dango/酱油团子/みたらし団子
miyazaki||미야자키규/Miyazaki beef/宫崎牛/宮崎牛
shimonoseki|아카마 벼루/Akama inkstones/赤间砚/赤間硯|복어/Fugu/河豚/ふく
karuizawa|과일 잼/Fruit jams/果酱/ジャム|
kitakyushu||야키카레/Baked curry/焗烤咖喱/焼きカレー
aomori|쓰가루 칠기/Tsugaru lacquerware/津轻漆器/津軽塗;난부 센베이/Nanbu crackers/南部煎饼/南部せんべい;사과 시드르/Apple cider/苹果酒/シードル|
shirahama|긴잔지미소/Kinzanji miso/金山寺味噌/金山寺味噌;기슈 칠기/Kishu lacquerware/纪州漆器/紀州漆器|
tokushima|아와 쪽빛 직물/Awa indigo shijira cloth/阿波正蓝织/阿波正藍しじら織;오타니 도자기/Otani ware/大谷烧/大谷焼|도쿠시마 라멘/Tokushima ramen/德岛拉面/徳島ラーメン
kochi|도사 종이/Tosa washi paper/土佐和纸/土佐和紙|가쓰오 다타키/Seared bonito/炙烤鲣鱼/カツオのたたき
matsumoto|와사비 가공품/Wasabi products/山葵制品/わさび加工品|신슈 소바/Shinshu soba/信州荞麦面/信州そば
okayama|비젠 도자기/Bizen ware/备前烧/備前焼|과일 파르페/Fruit parfait/水果芭菲/フルーツパフェ
toyama|다카오카 구리 공예/Takaoka copperware/高冈铜器/高岡銅器|흰새우·방어 초밥/White shrimp and yellowtail sushi/白虾·鰤鱼寿司/白えび・ぶりの寿司
niigata|니가타 사케/Niigata sake/新潟清酒/新潟の日本酒;쓰바메 구리 그릇/Tsubame copperware/燕锤起铜器/燕鎚起銅器|
ise|진주/Pearls/珍珠/真珠|팥소 떡/Red bean mochi/红豆沙年糕/あんころ餅
taipei|펑리수(파인애플 과자)/Pineapple cakes/凤梨酥/パイナップルケーキ;마오쿵 차/Maokong tea/猫空茶/猫空の茶|
taichung|태양병(타이양빙)/Sun cakes/太阳饼/太陽餅|버블티/Bubble tea/珍珠奶茶/タピオカミルクティー
hualien|화롄 모찌/Hualien mochi/花莲麻糬/花蓮餅|
tainan|새우과자/Shrimp crackers/虾饼/えびせんべい|단자이면/Danzai noodles/担仔面/担仔麺
yilan|소 혀 모양 과자/Ox-tongue biscuits/牛舌饼/牛舌餅|파 기름떡/Scallion pancakes/葱油饼/葱油餅
kenting||헝춘 양파/Hengchun onions/恒春洋葱/恒春の玉ねぎ
hongkong||딤섬/Dim sum/点心/点心;에그와플·밀크티/Egg waffles and milk tea/鸡蛋仔·奶茶/エッグワッフル・ミルクティー
macau|아몬드 쿠키/Almond cookies/杏仁饼/アーモンドクッキー|에그타르트/Egg tarts/蛋挞/エッグタルト;육포/Pork jerky/肉干/豚ジャーキー
qingdao|칭다오 맥주/Tsingtao beer/青岛啤酒/青島ビール|조개볶음/Stir-fried clams/辣炒蛤蜊/アサリ炒め
hangzhou|룽징 녹차/Longjing green tea/龙井茶/龍井茶|
harbin||하얼빈 소시지/Harbin sausage/哈尔滨红肠/ハルビンソーセージ;꿔바로우/Guobaorou pork/锅包肉/鍋包肉
xiamen||사차면/Satay noodles/沙茶面/沙茶麺
danang|논느억 대리석 공예/Non Nuoc marble carvings/五行山大理石雕/ノンヌオックの大理石彫刻|
nhatrang||연유 아이스커피/Iced milk coffee/炼乳冰咖啡/練乳アイスコーヒー
hanoi||에그커피/Egg coffee/鸡蛋咖啡/エッグコーヒー
phuquoc|느억맘(생선 소스)/Nuoc mam fish sauce/鱼露/ヌックマム;푸꾸옥 후추/Phu Quoc pepper/富国岛胡椒/フーコック胡椒|
dalat|아티초크 차/Artichoke tea/洋蓟茶/アーティチョーク茶;말린 감/Dried persimmons/柿饼/干し柿|딸기/Strawberries/草莓/いちご
muine|느억맘(생선 소스)/Nuoc mam fish sauce/鱼露/ヌックマム|
bangkok||망고 찰밥/Mango sticky rice/芒果糯米饭/マンゴースティッキーライス
chiangmai|셀라돈 도자기/Celadon ceramics/青瓷/セラドン焼き;보상 우산/Bo Sang umbrellas/博桑纸伞/ボーサーンの傘|
phuket|푸껫 진주/Phuket pearls/普吉珍珠/プーケット真珠|푸껫 파인애플/Phuket pineapple/普吉菠萝/プーケットのパイナップル
samui||짜이야 소금 달걀/Chaiya salted eggs/猜也咸蛋/チャイヤーの塩漬け卵
chiangrai|도이퉁·도이창 커피/Doi Tung and Doi Chaang coffee/董山·象山咖啡/ドイトゥン・ドイチャーンコーヒー|푸래 파인애플/Phulae pineapple/普雷菠萝/プーレーパイナップル
singapore||칠리크랩/Chili crab/辣椒螃蟹/チリクラブ;치킨라이스/Chicken rice/海南鸡饭/チキンライス
kotakinabalu|사바 차/Sabah tea/沙巴茶/サバ茶;진주/Pearls/珍珠/真珠|
penang|발릭풀라우 육두구/Balik Pulau nutmeg/浮罗山背豆蔻/バリックプラウのナツメグ|락사/Laksa/叻沙/ラクサ
malacca||뇨냐 락사/Nyonya laksa/娘惹叻沙/ニョニャラクサ;첸돌/Cendol/煎蕊/チェンドル
ipoh|이포 화이트 커피/Ipoh white coffee/怡保白咖啡/イポーホワイトコーヒー|
bali|킨타마니 커피/Kintamani coffee/金塔马尼咖啡/キンタマーニコーヒー|나시짬뿌르/Nasi campur/印尼什锦饭/ナシチャンプル
yogyakarta|바틱 천/Batik/蜡染布/バティック;쿨론프로고 코코넛 설탕/Kulon Progo coconut sugar/库隆普罗戈椰糖/クロンプロゴのココナツシュガー|
lombok||롬복 캉쿵(공심채)/Lombok water spinach/龙目空心菜/ロンボクの空芯菜
labuanbajo|플로레스 바자와 커피/Flores Bajawa coffee/弗洛勒斯巴贾瓦咖啡/フローレス・バジャワコーヒー|
guam||차모로 바비큐·레드라이스/Chamorro barbecue and red rice/查莫罗烧烤·红米饭/チャモロBBQ・レッドライス
mungyeong|문경 오미자/Mungyeong omija berries/闻庆五味子/聞慶五味子;문경 사과/Mungyeong apples/闻庆苹果/聞慶りんご;전통 한지/Traditional hanji paper/传统韩纸/伝統韓紙|
yangpyeong|양평 부추/Yangpyeong chives/杨平韭菜/楊平ニラ;양평 수박/Yangpyeong watermelon/杨平西瓜/楊平スイカ|
jecheon|제천 약초/Jecheon medicinal herbs/堤川药草/堤川の薬草;제천 사과/Jecheon apples/堤川苹果/堤川りんご|
gimje|김제 쌀/Gimje rice/金堤大米/金堤米;김제 보리/Gimje barley/金堤大麦/金堤麦|
okcheon|옥천 포도/Okcheon grapes/沃川葡萄/沃川ぶどう;옥천 복숭아/Okcheon peaches/沃川桃子/沃川の桃|
goseong||명태 요리/Pollack dishes/明太鱼料理/スケトウダラ料理;저도어장 문어/Jeodo octopus/猪岛渔场章鱼/猪島漁場のタコ
hwasun|화순 복숭아/Hwasun peaches/和顺桃子/和順の桃;기정떡/Gijeong-tteok rice cake/起酵米糕/キジョン餅|
donghae||오징어/Squid/鱿鱼/イカ
hue|후에 논라(잎 모자)/Hue conical hats/顺化斗笠/フエのノンラー（葉の帽子）|
hagiang||메오박 박하꿀/Meo Vac mint honey/苗旺薄荷蜜/メオヴァックのミント蜂蜜
krabi|크라비 커피/Krabi coffee/甲米咖啡/クラビコーヒー|
sukhothai|상칼록 도자기/Sangkhalok ceramics/宋加洛陶瓷/サンカローク焼き|
kanchanaburi|깐짜나부리 검은 보석(닐)/Nil (black gemstone)/北碧黑宝石/黒い宝石ニル|통파품 두리안/Thong Pha Phum durian/通帕蓬榴莲/トーンパープームのドリアン
pattaya||시라차 파인애플/Si Racha pineapple/是拉差菠萝/シラチャのパイナップル
bohol|아신 티부옥(항아리 소금)/Asin tibuok salt/陶罐海盐/アシン・ティブオック（壺の塩）|
boracay|아클란 피냐 직물/Aklan pina cloth/阿克兰菠萝纤维布/アクラン・ピーニャ織|
"""
L = ('ko', 'en', 'zh', 'ja')
def parse(root):
    ids = {r['id']: r for r in json.load(open(os.path.join(root, 'scripts/klink/build/regions.json'), encoding='utf-8'))}
    out = {}
    for ln in D.strip().splitlines():
        r, a, b = ln.split('|'); assert r in ids and r not in out, ln
        def I(x):
            q = [y.split('/') for y in x.split(';') if y]
            for y in q: assert len(y) == 4 and all(y), (r, y)
            return q
        out[r] = [I(a), I(b)]; assert out[r][0] or out[r][1], r
    return out, ids
if __name__ == '__main__':
    o, ids = parse(sys.argv[1] if len(sys.argv) > 1 else '.')
    print('국내', sum(1 for r in o if not ids[r]['ov']), '/', sum(1 for r in ids.values() if not r['ov']), '해외', sum(1 for r in o if ids[r]['ov']), '/', sum(1 for r in ids.values() if r['ov']))
    print('비어 있음:', ' '.join(v['name'] for k, v in ids.items() if k not in o))
