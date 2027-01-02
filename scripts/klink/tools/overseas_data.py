# -*- coding: utf-8 -*-
"""K링크 해외 도시 원본 데이터 (2026-11-12 대표 지시: K링크를 해외여행으로 넓힘, 3D 거리는 준비 중).

장소는 어라운드툴 여행 가이드(travel-<id>.html)의 '지역별 볼거리'에 나온 곳만 넣는다 — 가이드가 K링크의 정보처.
새 해외 가이드를 올리면 여기에 같은 id로 도시를 추가하고 `python3 scripts/klink/tools/build_overseas.py`를 돌린다.

줄 형식 ( | 로 구분, 이름은 ko|zh|en|ja — 비우면 zh는 ja→en, ja는 en으로 채움 )
  C id cc lat lng sub fly | 이름 | 한 줄 소개(ko) | 한 줄 소개(en)          sub: 1=대중교통 촘촘, 0=차·택시 위주 / fly: 인천 출발 비행 분
  A code lat lng apMin | 공항 이름                                           apMin: 공항→도심 이동 분 (가이드의 '이동 시간' 기준)
  S id lat lng | 숙소 권역 이름 | 설명(ko) | 설명(en)
  Z id | 구역 이름(ko) | 구역 이름(en)
  P id cat lat lng h [옵션] | 이름 | 설명(ko) | 설명(en)
     옵션: am·eve·night(가기 좋은 때) / o=A(종일) D(낮 9~17) S(상점 10~21) N(야시장 17~23) M(아침시장 6~14) F(식당 11~21) T(테마파크 9~19)
           lunch·dinner(식사) / x=요일(쉬는 요일, 0=일) / 좌표는 대표 지점의 대략적 위치
운영 시간·요금은 확인된 값이 아니라 일정 계산용 기본값이다. 화면에는 '현지 확인'으로 표시한다(est).
"""

COUNTRIES = {  # cc: [ko, zh, en, ja]
    "jp": ["일본", "日本", "Japan", "日本"], "tw": ["대만", "台湾", "Taiwan", "台湾"], "hk": ["홍콩", "香港", "Hong Kong", "香港"],
    "mo": ["마카오", "澳门", "Macau", "マカオ"], "cn": ["중국", "中国", "China", "中国"], "th": ["태국", "泰国", "Thailand", "タイ"],
    "vn": ["베트남", "越南", "Vietnam", "ベトナム"], "ph": ["필리핀", "菲律宾", "Philippines", "フィリピン"],
    "sg": ["싱가포르", "新加坡", "Singapore", "シンガポール"], "my": ["말레이시아", "马来西亚", "Malaysia", "マレーシア"],
    "id": ["인도네시아", "印度尼西亚", "Indonesia", "インドネシア"],
    "gu": ["괌", "关岛", "Guam", "グアム"], "mp": ["사이판", "塞班", "Saipan", "サイパン"],
    "kh": ["캄보디아", "柬埔寨", "Cambodia", "カンボジア"], "la": ["라오스", "老挝", "Laos", "ラオス"],
}
COUNTRY_ORDER = ["jp", "tw", "hk", "mo", "cn", "vn", "th", "kh", "la", "ph", "sg", "my", "id", "gu", "mp"]

DATA = r"""
C tokyo jp 35.6812 139.7671 1 150 | 도쿄|东京|Tokyo|東京 | 옛 절과 쇼핑 거리, 도쿄만 야경 | Old temples, shopping streets and bay views
A HND 35.5494 139.7798 30 | 하네다공항|羽田机场|Haneda (HND)|羽田空港
A NRT 35.7720 140.3929 60 | 나리타공항|成田机场|Narita (NRT)|成田空港
S tk_s1 35.7118 139.7800 | 우에노·아사쿠사|上野·浅草|Ueno & Asakusa|上野・浅草 | 우에노역 · 나리타 스카이라이너 | Ueno Stn · Skyliner to Narita
S tk_s2 35.6896 139.7006 | 신주쿠|新宿|Shinjuku|新宿 | 신주쿠역 · JR·지하철 여러 노선 | Shinjuku Stn · JR & subway lines
S tk_s3 35.6740 139.7650 | 도쿄역·긴자|东京站·银座|Tokyo Stn & Ginza|東京駅・銀座 | 도쿄역 · 하네다 이동 편리 | Tokyo Stn · easy for Haneda
Z tk_z1 | 아사쿠사·우에노 | Asakusa & Ueno
P tk_sensoji palace 35.7148 139.7967 1.5 am o=A | 센소지||Senso-ji Temple|浅草寺 | 아사쿠사의 옛 절 · 붉은 가미나리몬이 입구 | Asakusa's old temple behind the red Kaminarimon gate
P tk_nakamise shop 35.7118 139.7964 0.75 | 나카미세 거리||Nakamise Street|仲見世通り | 센소지로 이어지는 기념품·간식 거리 | Souvenir and snack street leading to Senso-ji
P tk_ueno nature 35.7148 139.7745 1.5 | 우에노 공원||Ueno Park|上野公園 | 박물관·동물원이 모인 큰 공원 | Large park with museums and a zoo
P tk_ameyoko food 35.7100 139.7745 1 | 아메요코 시장||Ameyoko Market|アメ横 | 우에노역 옆 시장 골목 · 간식·건어물 | Market street by Ueno Station for snacks and dried goods
P tk_akiba shop 35.6984 139.7730 1.5 | 아키하바라||Akihabara|秋葉原 | 전자제품·애니메이션 상점가 | Electronics and anime shopping district
P tk_skytree shop 35.7102 139.8111 2 o=9-22.5 | 도쿄 스카이트리 타운·솔라마치||Tokyo Skytree Town & Solamachi|東京スカイツリータウン・ソラマチ | 전망대 아래 쇼핑몰 | Shopping mall below the Skytree observation tower
P tk_kappabashi shop 35.7143 139.7889 1 | 갓파바시 도구 거리||Kappabashi Kitchen Town|かっぱ橋道具街 | 주방용품·음식 모형 가게 거리 | Street of kitchenware and food-model shops
P tk_ueno_museum palace 35.7190 139.7760 1.5 | 도쿄 국립박물관|东京国立博物馆|Tokyo National Museum|東京国立博物館 | 일본 최대 미술·유물 박물관 | Japan's largest art and history museum
P tk_yanaka palace 35.7275 139.7652 1 | 야나카 긴자|谷中银座|Yanaka Ginza|谷中銀座 | 옛 동네 상점가와 골목 | Old-town shopping street and lanes
P tk_sumida nature 35.7155 139.8031 1 | 스미다 공원|隅田公园|Sumida Park|隅田公園 | 강변 벚꽃 산책 | Riverside cherry blossom walk
P tk_skytree_town shop 35.7102 139.8111 1.5 | 도쿄 소라마치|东京晴空街道|Tokyo Solamachi|東京ソラマチ | 스카이트리 아래 쇼핑몰 | Mall beneath the Skytree
P tk_kanda palace 35.7019 139.7677 0.5 | 간다 묘진|神田明神|Kanda Myojin|神田明神 | 아키하바라 옆 신사 | Shrine next to Akihabara
P tk_nezu palace 35.7200 139.7607 0.75 | 네즈 신사|根津神社|Nezu Shrine|根津神社 | 붉은 도리이 터널 · 봄 철쭉 | Torii tunnel and spring azaleas
P tk_rikugien nature 35.7334 139.7463 1 | 리쿠기엔|六义园|Rikugien Garden|六義園 | 에도 시대 회유식 정원 | Edo-period stroll garden
P tk_kiyosumi nature 35.6800 139.7978 1 o=9-17 | 기요스미 정원|清澄庭园|Kiyosumi Gardens|清澄庭園 | 돌다리 연못 정원 | Pond garden with stepping stones
P tk_ryogoku palace 35.6969 139.7935 1.5 | 료고쿠 국기관·에도도쿄박물관|两国国技馆|Ryogoku Kokugikan|両国国技館 | 스모 경기장 · 일정 확인 | Sumo arena; check tournament dates
P tk_ikebukuro shop 35.7290 139.7190 2 | 이케부쿠로 선샤인시티|池袋阳光城|Ikebukuro Sunshine City|サンシャインシティ | 수족관·쇼핑 단지 | Aquarium and shopping complex
P tokyo_koishikawa_korakuen nature 35.7056 139.7492 1 | 고이시카와 고라쿠엔|小石川后乐园|Koishikawa Korakuen|小石川後楽園 | 도쿄돔 옆 에도시대 정원 | Edo-period garden beside Tokyo Dome
P tokyo_national_museum_western palace 35.7156 139.7759 1.5 o=9.5-17.5 x=1 | 국립서양미술관|国立西洋美术馆|National Museum of Western Art|国立西洋美術館 | 르코르뷔지에가 설계한 우에노 미술관 | Le Corbusier-designed museum in Ueno
Z tk_z2 | 시부야·하라주쿠 | Shibuya & Harajuku
P tk_shibuya shop 35.6595 139.7005 1 eve | 시부야 스크램블 교차로||Shibuya Scramble Crossing|渋谷スクランブル交差点 | 한 번에 수많은 사람이 건너는 교차로 · 쇼핑 거리 | The famous all-way crossing and shopping streets
P tk_meiji palace 35.6764 139.6993 1.25 am o=A | 메이지 신궁||Meiji Shrine|明治神宮 | 숲길 끝에 있는 신사 · 하라주쿠역 옆 | Shrine at the end of a forest path by Harajuku Stn
P tk_takeshita shop 35.6716 139.7031 1 | 다케시타 거리||Takeshita Street|竹下通り | 하라주쿠의 젊은 쇼핑 골목 | Harajuku's youthful shopping lane
P tk_ebisu food 35.6482 139.7107 1.5 eve dinner | 에비스 요코초||Ebisu Yokocho|恵比寿横丁 | 작은 이자카야가 모인 골목 | Covered alley of small izakaya
P tk_omotesando shop 35.6652 139.7124 1.5 | 오모테산도||Omotesando|表参道 | 가로수길 브랜드 매장 거리 | Tree-lined avenue of brand stores
P tk_shibuya_sky nature 35.6583 139.7023 1 | 시부야 스카이|涩谷SKY|Shibuya Sky|SHIBUYA SKY | 옥상 전망대 · 예약 | Rooftop observatory; booking advised
P tk_yoyogi nature 35.6714 139.6952 1 | 요요기 공원|代代木公园|Yoyogi Park|代々木公園 | 넓은 도심 공원 | Large city park
P tk_shimokita shop 35.6616 139.6671 1.5 | 시모키타자와|下北泽|Shimokitazawa|下北沢 | 빈티지 옷·카페 동네 | Vintage clothing and café district
P tk_nakameguro nature 35.6441 139.6990 1 | 나카메구로 강변|中目黑|Nakameguro Canal|中目黒 | 벚꽃 강변과 카페 | Cherry-lined canal and cafés
P tk_roppongi nature 35.6604 139.7291 1 | 롯폰기 힐스 전망대|六本木新城展望台|Roppongi Hills Tokyo City View|東京シティビュー | 도시 전망대·미술관 | City view and art museum
P tk_gotokuji palace 35.6485 139.6473 0.5 | 고토쿠지 (마네키네코 절)|豪德寺|Gotokuji Temple|豪徳寺 | 복고양이 인형 절 | Temple of beckoning cats
P tk_daikanyama shop 35.6498 139.7001 1 | 다이칸야마 쓰타야·거리|代官山|Daikanyama|代官山 | 서점과 편집숍 거리 | Bookstore and boutique streets
P tk_harajuku_crepe food 35.6712 139.7050 0.5 | 하라주쿠 크레페|原宿可丽饼|Harajuku Crepes|原宿クレープ | 길거리 크레페 | Street crepes
P tokyo_hie_shrine palace 35.6747 139.7396 .5 | 히에 신사|日枝神社|Hie Shrine|日枝神社 | 아카사카의 붉은 도리이 계단 | Red torii stairway in Akasaka
P tokyo_national_art_center palace 35.6653 139.7263 1.5 o=10-18 x=2 | 국립신미술관|国立新美术馆|National Art Center, Tokyo|国立新美術館 | 물결 모양 유리 건물의 미술관 | Museum with a rippling glass facade
Z tk_z3 | 신주쿠 | Shinjuku
P tk_tocho night 35.6896 139.6917 1 night | 도쿄도청 전망실||Tokyo Metropolitan Govt. Observatory|東京都庁展望室 | 도청 건물 전망실에서 보는 시내 야경 | City night view from the government building's deck
P tk_omoide food 35.6929 139.6995 1.25 dinner | 오모이데 요코초||Omoide Yokocho|思い出横丁 | 신주쿠역 옆 작은 술집·꼬치 골목 | Alley of tiny bars and skewer shops by Shinjuku Stn
P tk_harmonica food 35.7038 139.5793 1 eve dinner | 기치조지 하모니카 요코초||Kichijoji Harmonica Yokocho|吉祥寺ハモニカ横丁 | 좁은 골목의 작은 식당·술집 | Narrow alleys of tiny eateries and bars
P tk_gyoen nature 35.6851 139.7095 1.5 x=1 | 신주쿠 교엔|新宿御苑|Shinjuku Gyoen|新宿御苑 | 큰 정원 · 봄 벚꽃 | Large garden, cherry blossoms in spring
P tk_kabukicho night 35.6940 139.7030 1 | 가부키초·골든가이|歌舞伎町黄金街|Kabukicho & Golden Gai|歌舞伎町・ゴールデン街 | 작은 바 골목 밤거리 | Night lanes of tiny bars
P tk_ghibli palace 35.6963 139.5705 2 | 지브리 미술관|吉卜力美术馆|Ghibli Museum|三鷹の森ジブリ美術館 | 예약제 애니메이션 미술관 | Animation museum, tickets in advance
P tk_nakano shop 35.7092 139.6657 1 | 나카노 브로드웨이|中野百老汇|Nakano Broadway|中野ブロードウェイ | 애니·피규어 상가 | Anime and figure arcade
P tokyo_inokashira_park nature 35.7008 139.5742 1 | 이노카시라 공원|井之头公园|Inokashira Park|井の頭公園 | 기치조지의 연못 공원 | Pond park in Kichijoji
P tokyo_yomiuriland fun 35.6258 139.5186 4 o=T | 요미우리랜드|读卖乐园|Yomiuriland|よみうりランド | 겨울 조명 축제로도 알려진 놀이공원 | Amusement park known for winter lights
Z tk_z4 | 오다이바 | Odaiba
P tk_odaiba nature 35.6300 139.7750 1.5 eve | 오다이바 해변공원||Odaiba Seaside Park|お台場海浜公園 | 레인보우 브리지가 보이는 도쿄만 해변 · 쇼핑몰 | Bay-side beach facing Rainbow Bridge, with malls nearby
P tk_toyosu food 35.6450 139.7846 1.5 am | 도요스 시장||Toyosu Market|豊洲市場 | 수산 도매시장 · 견학과 초밥 | Wholesale fish market with sushi and viewing decks
P tk_gundam fun 35.6244 139.7755 0.5 | 오다이바 실물 크기 건담|台场高达|Unicorn Gundam Statue|ユニコーンガンダム立像 | 실물 크기 로봇 상 | Life-size robot statue
P tk_rainbow nature 35.6370 139.7630 0.5 | 레인보우 브리지 산책로|彩虹桥|Rainbow Bridge Walk|レインボーブリッジ遊歩道 | 다리 위 바다 산책 | Walk across the bay bridge
P tk_disney fun 35.6297 139.8828 8 | 도쿄 디즈니리조트|东京迪士尼度假区|Tokyo Disney Resort|東京ディズニーリゾート | 테마파크 | Theme parks
P tokyo_kasai_rinkai_park nature 35.6420 139.8600 1.5 | 가사이 린카이 공원|葛西临海公园|Kasai Rinkai Park|葛西臨海公園 | 대관람차와 수족관이 있는 바다 공원 | Seaside park with a Ferris wheel and aquarium
Z tk_z5 | 근교 | Day trips
P tk_kamakura palace 35.3167 139.5357 3.5 | 가마쿠라 대불||Kamakura Great Buddha|鎌倉大仏 | 가마쿠라 당일치기의 대표 볼거리 | The highlight of a Kamakura day trip
P tk_hakone nature 35.2324 139.1069 5 | 하코네||Hakone|箱根 | 온천과 호수를 도는 당일치기 | Hot springs and lake on a day trip
P tk_enoshima nature 35.3001 139.4806 3 | 에노시마|江之岛|Enoshima|江の島 | 바다 섬 신사·전망대 | Island shrine and lighthouse
P tk_nikko palace 36.7578 139.6004 5 o=9-16 | 닛코 도쇼구|日光东照宫|Nikko Toshogu|日光東照宮 | 화려한 세계유산 신사 | Ornate World Heritage shrine
P tk_kawagoe palace 35.9225 139.4829 3 | 가와고에 구라즈쿠리 거리|川越藏造老街|Kawagoe Kurazukuri Street|川越蔵造りの町並み | 작은 에도 옛 거리 | 'Little Edo' old street
P tk_kawaguchiko nature 35.5131 138.7448 5 | 가와구치코|河口湖|Lake Kawaguchi|河口湖 | 후지산 호수 | Lake with Mt Fuji views
P tokyo_mount_takao nature 35.6253 139.2436 4 | 다카오산|高尾山|Mount Takao|高尾山 | 케이블카로 오르는 근교 산 | Easy day-trip mountain with a cable car
P tokyo_sanrio_puroland fun 35.6244 139.4292 4 o=T | 산리오 퓨로랜드|三丽鸥彩虹乐园|Sanrio Puroland|サンリオピューロランド | 헬로키티를 만나는 실내 테마파크 | Indoor Hello Kitty theme park
Z tk_z6 | 긴자·도쿄역 | Ginza & Tokyo Stn
P tk_tsukiji food 35.6654 139.7705 1.5 am lunch | 츠키지 장외시장||Tsukiji Outer Market|築地場外市場 | 해산물·초밥·계란말이 가게가 모인 시장 | Market streets of seafood, sushi and tamagoyaki
P tk_ramenst food 35.6802 139.7679 1 lunch | 도쿄역 라멘 스트리트||Tokyo Ramen Street|東京ラーメンストリート | 도쿄역 지하의 라멘 가게 모음 | Row of ramen shops under Tokyo Station
P tk_monja food 35.6643 139.7825 1.5 dinner | 쓰키시마 몬자 거리||Tsukishima Monja Street|月島もんじゃストリート | 몬자야키 가게가 늘어선 거리 | Street lined with monjayaki restaurants
P tk_ginza shop 35.6721 139.7639 2 | 긴자||Ginza|銀座 | 백화점과 명품 거리 | Department stores and luxury streets
P tk_imperial palace 35.6867 139.7574 1 | 고쿄 히가시교엔|皇居东御苑|Imperial Palace East Gardens|皇居東御苑 | 옛 에도성 터 정원 | Gardens on the old Edo Castle site
P tk_teamlab fun 35.6494 139.7897 2 | 팀랩 플래닛 도쿄|teamLab Planets|teamLab Planets Tokyo|チームラボプラネッツ | 물속을 걷는 디지털 아트 · 예약 | Walk-through digital art; booking needed
P tk_tokyotower nature 35.6584 139.7455 1 o=9-23 | 도쿄 타워|东京塔|Tokyo Tower|東京タワー | 붉은 전망 타워 | Red observation tower
P tk_hamarikyu nature 35.6602 139.7638 1 o=9-17 | 하마리큐 정원|滨离宫恩赐庭园|Hama-rikyu Gardens|浜離宮恩賜庭園 | 바닷물 연못 정원·찻집 | Tidal-pond garden with teahouse
P tk_marunouchi nature 35.6799 139.7648 0.5 | 마루노우치 KITTE 옥상정원|丸之内KITTE屋顶|KITTE Garden, Marunouchi|KITTEガーデン | 도쿄역 전망 옥상 | Rooftop view of Tokyo Station
P tk_nihonbashi palace 35.6841 139.7745 0.5 | 니혼바시|日本桥|Nihonbashi Bridge|日本橋 | 도로 원표 다리 | Zero-mile bridge of Japan
P tokyo_zojoji_temple palace 35.6575 139.7484 .75 | 조조지|增上寺|Zojoji Temple|増上寺 | 도쿄타워가 뒤로 보이는 절 | Temple with Tokyo Tower behind it

C osaka jp 34.6937 135.5023 1 110 | 오사카|大阪|Osaka|大阪 | 먹거리 골목과 오사카성, 테마파크 | Food alleys, Osaka Castle and a theme park
A KIX 34.4320 135.2304 50 | 간사이공항|关西机场|Kansai (KIX)|関西空港
S os_s1 34.6664 135.5010 | 난바·신사이바시|难波·心斋桥|Namba & Shinsaibashi|難波・心斎橋 | 난바역 · 공항 난카이선 종점 | Namba Stn · Nankai line from the airport
S os_s2 34.7025 135.4960 | 우메다|梅田|Umeda|梅田 | 오사카역·우메다역 · 교토·고베 이동 편리 | Osaka/Umeda Stn · easy for Kyoto & Kobe
Z os_z1 | 미나미(난바) | Minami (Namba)
P os_dotonbori food 34.6687 135.5013 1.5 eve dinner | 도톤보리||Dotonbori|道頓堀 | 간판과 먹거리가 늘어선 운하 거리 | Canal street lined with signs and street food
P os_shinsaibashi shop 34.6730 135.5010 1.25 | 신사이바시||Shinsaibashi|心斎橋 | 아케이드로 이어진 쇼핑 거리 | Covered arcade shopping street
P os_kuromon food 34.6654 135.5063 1 lunch o=M | 구로몬 시장||Kuromon Market|黒門市場 | 해산물·간식을 사 먹는 시장 | Market for seafood and snacks
P os_shinsekai night 34.6525 135.5063 1.25 eve | 신세카이·츠텐카쿠||Shinsekai & Tsutenkaku|新世界・通天閣 | 옛 분위기 번화가와 전망 타워 · 쿠시카츠 골목 | Retro district with a tower and kushikatsu lane
P os_uranamba food 34.6640 135.5030 1.5 eve dinner | 우라난바||Ura-Namba|裏なんば | 난바 뒷골목의 작은 술집·식당 | Back alleys of small bars and eateries in Namba
P os_hozenji food 34.6680 135.5033 0.75 eve | 호젠지 요코초||Hozenji Yokocho|法善寺横丁 | 돌길 골목의 오래된 식당가 | Stone-paved alley of old restaurants
P os_kizu food 34.6573 135.5000 1 am lunch | 기즈 시장||Kizu Market|木津市場 | 아침 도매시장 · 해산물 식당 | Morning wholesale market with seafood eateries
P os_tsuruhashi food 34.6650 135.5310 1 lunch | 쓰루하시 시장||Tsuruhashi Market|鶴橋市場 | 야키니쿠와 시장 골목 | Market alleys famous for yakiniku
P os_parks shop 34.6617 135.5021 1.5 | 난바 파크스||Namba Parks|なんばパークス | 옥상 정원이 있는 쇼핑몰 | Shopping mall with a rooftop garden
P os_amemura shop 34.6721 135.4979 1 | 아메리카무라||Amerikamura|アメリカ村 | 젊은 패션·잡화 거리 | Youth fashion and vintage shopping area
P os_denden shop 34.6592 135.5058 1 | 덴덴타운||Den Den Town|でんでんタウン | 전자제품·애니메이션 거리 | Electronics and anime street
P os_harukas nature 34.6458 135.5140 1 | 아베노 하루카스 300|阿倍野HARUKAS|Abeno Harukas 300|あべのハルカス | 초고층 전망대 | Skyscraper observatory
P os_shitennoji palace 34.6545 135.5150 1 | 시텐노지|四天王寺|Shitennoji Temple|四天王寺 | 일본에서 가장 오래된 절 중 하나 | One of Japan's oldest temples
P os_sumiyoshi palace 34.6130 135.4931 1 | 스미요시 타이샤|住吉大社|Sumiyoshi Taisha|住吉大社 | 붉은 아치 다리 신사 | Shrine with an arched red bridge
P os_namba_yasaka palace 34.6615 135.4967 0.25 | 난바 야사카 신사|难波八阪神社|Namba Yasaka Shrine|難波八阪神社 | 사자 머리 무대 신사 | Shrine with a giant lion head
P os_takoyaki food 34.6690 135.5016 0.5 | 도톤보리 다코야키·구시카쓰|道顿堀章鱼烧|Dotonbori Takoyaki & Kushikatsu|たこ焼き・串カツ | 오사카 명물 길거리 음식 | Osaka street food classics
P os_okonomi food 34.6687 135.4982 0.75 | 오코노미야키 (오사카식)|大阪烧|Osaka Okonomiyaki|お好み焼き | 철판 부침 명물 | Savory griddle pancake
P os_nipponbashi food 34.6521 135.5062 0.5 | 구시카쓰 (신세카이)|新世界炸串|Kushikatsu in Shinsekai|串カツ | 튀김 꼬치 | Fried skewers
P osaka_mozu_tombs palace 34.5640 135.4870 1.5 | 모즈 고분군|百舌鸟古坟群|Mozu Tombs|百舌鳥古墳群 | 닌토쿠 천황릉이 있는 세계유산 | World Heritage tombs, incl. Emperor Nintoku's
P osaka_tennoji_zoo fun 34.6526 135.5085 1.5 o=9.5-17 x=1 | 덴노지 동물원|天王寺动物园|Tennoji Zoo|天王寺動物園 | 신세카이 옆 도심 동물원 | City zoo beside Shinsekai
Z os_z2 | 오사카성·우메다 | Osaka Castle & Umeda
P os_castle palace 34.6873 135.5262 1.5 | 오사카성||Osaka Castle|大阪城 | 천수각과 넓은 성곽 공원 | Castle keep and wide moat-side park
P os_umeda night 34.7053 135.4903 1 night | 우메다 공중정원||Umeda Sky Building|梅田スカイビル | 두 빌딩을 잇는 옥상 전망대 | Rooftop observatory linking two towers
P os_tenma food 34.7049 135.5123 1.5 eve dinner | 덴마 이자카야 거리||Tenma|天満 | 저렴한 이자카야가 모인 동네 | Neighbourhood packed with cheap izakaya
P os_ohatsu food 34.7010 135.5010 1 eve | 오하쓰텐진 우라산도||Ohatsu Tenjin Urasando|お初天神裏参道 | 우메다의 작은 식당 골목 | Alley of small eateries in Umeda
P os_tenjinbashi shop 34.6990 135.5120 1.5 | 덴진바시스지 상점가||Tenjinbashisuji Shopping Street|天神橋筋商店街 | 일본에서 가장 긴 아케이드 상점가 | Japan's longest covered shopping street
P os_umeda_sky nature 34.7053 135.4905 1 | 우메다 스카이 빌딩 공중정원|梅田蓝天大厦|Umeda Sky Building|梅田スカイビル | 공중 정원 전망대 | Floating Garden Observatory
P os_tenjin palace 34.6961 135.5128 0.5 | 오사카 텐만구|大阪天满宫|Osaka Tenmangu|大阪天満宮 | 학문의 신 신사 | Shrine of learning
P os_nakanoshima nature 34.6924 135.5078 1 | 나카노시마 공원|中之岛公园|Nakanoshima Park|中之島公園 | 강 사이 장미 정원 | Rose garden between rivers
P os_grandfront shop 34.7040 135.4947 1.5 | 그랜드 프런트 오사카|大阪站前|Grand Front Osaka|グランフロント大阪 | 우메다 쇼핑몰 | Umeda shopping complex
P os_expo nature 34.8120 135.5302 2 | 엑스포 기념공원·태양의 탑|万博纪念公园|Expo '70 Commemorative Park|万博記念公園 | 태양의 탑과 큰 공원 | Tower of the Sun and large park
P os_mintmuseum nature 34.6952 135.5210 0.5 | 조폐국 벚꽃길|造币局樱花通道|Japan Mint Cherry Path|造幣局桜の通り抜け | 봄 한정 벚꽃길 | Cherry path open only in spring
P os_castle_park nature 34.6865 135.5272 1 | 오사카성 공원 매화숲|大阪城公园梅林|Osaka Castle Park Plum Grove|大阪城梅林 | 2~3월 매화 | Plum blossoms in Feb–Mar
P os_nakazakicho shop 34.7072 135.5056 1 | 나카자키초|中崎町|Nakazakicho|中崎町 | 옛 골목 카페·잡화 | Old lanes of cafés and shops
P os_hep nature 34.7041 135.5004 0.5 | 헵 파이브 관람차|HEP FIVE摩天轮|HEP FIVE Ferris Wheel|HEP FIVE観覧車 | 빌딩 위 빨간 관람차 | Red Ferris wheel on a mall
P os_keitaku nature 34.6497 135.5114 0.75 | 덴노지 공원·게이타쿠엔|天王寺公园庆泽园|Tennoji Park & Keitakuen|天王寺公園・慶沢園 | 정원과 동물원 | Garden and zoo
P os_sakuranomiya nature 34.70292 135.52099 1 | 오카와 강변 (사쿠라노미야)|樱之宫公园|Sakuranomiya Park|桜之宮公園 | 강변 벚꽃길 | Riverside cherry path
P osaka_osaka_museum_history palace 34.6826 135.5208 1.5 | 오사카 역사박물관|大阪历史博物馆|Osaka Museum of History|大阪歴史博物館 | 오사카성이 내려다보이는 박물관 | Museum overlooking Osaka Castle
P osaka_national_museum_art palace 34.6918 135.4920 1.5 o=10-17 x=1 | 국립국제미술관|国立国际美术馆|National Museum of Art, Osaka|国立国際美術館 | 나카노시마의 지하 현대미술관 | Underground contemporary art museum
P osaka_osaka_museum_housing palace 34.7105 135.5114 1 | 오사카 주택박물관|大阪今昔生活馆|Osaka Museum of Housing and Living|大阪くらしの今昔館 | 에도시대 오사카 거리를 재현한 전시 | Recreated Edo-period Osaka street
P osaka_isshinji_temple palace 34.6531 135.5108 .5 o=5-18 | 잇신지|一心寺|Isshinji Temple|一心寺 | 현대적인 산문이 있는 절 | Temple with a strikingly modern gate
P osaka_expocity shop 34.8050 135.5356 3 o=S | 엑스포시티|EXPOCITY|EXPOCITY|EXPOCITY | 관람차와 니후레루가 있는 복합몰 | Mall with a Ferris wheel and Nifrel
P osaka_osaka_science_museum fun 34.6912 135.4915 1.5 | 오사카 과학관|大阪市立科学馆|Osaka Science Museum|大阪市立科学館 | 플라네타륨이 있는 과학관 | Science museum with a planetarium
Z os_z3 | 베이 에어리어 | Bay area
P os_usj fun 34.6654 135.4323 7 o=T | 유니버설 스튜디오 재팬||Universal Studios Japan|ユニバーサル・スタジオ・ジャパン | 하루를 통째로 쓰는 테마파크 | Theme park that takes a full day
P os_kaiyukan fun 34.6545 135.4290 2 o=T | 가이유칸(카이유칸)||Osaka Aquarium Kaiyukan|海遊館 | 덴포잔의 대형 수족관 | Large aquarium at Tempozan
P os_tempozan nature 34.6562 135.4310 0.5 | 덴포잔 대관람차|天保山摩天轮|Tempozan Ferris Wheel|天保山大観覧車 | 항구 관람차 | Harbour Ferris wheel
P os_cupnoodle palace 34.8181 135.4267 1 o=9.5-16.5 | 컵누들 뮤지엄 오사카 이케다|方便面博物馆大阪|Cupnoodles Museum Osaka Ikeda|カップヌードルミュージアム大阪池田 | 라면 만들기 체험 | Make your own noodles
P os_ussgate shop 34.6683 135.4376 1.5 | 유니버설 시티워크|环球城市大道|Universal CityWalk Osaka|ユニバーサル・シティウォーク | 테마파크 앞 식당가 | Dining street by the park
P os_santamaria fun 34.6550 135.4290 1 | 산타마리아 유람선|圣玛利亚号|Santa Maria Cruise|サンタマリア | 오사카항 유람선 | Osaka Bay cruise
P osaka_sakishima_building_observatory nature 34.6383 135.4150 .75 eve | 사키시마 청사 전망대|咲洲厅舍展望台|Sakishima Building Observatory|さきしまコスモタワー展望台 | 오사카만이 보이는 높은 전망대 | High-rise views over Osaka Bay
Z os_z4 | 근교 | Day trips
P os_nara palace 34.6851 135.8430 4 | 나라 공원·도다이지||Nara Park & Todai-ji|奈良公園・東大寺 | 사슴 공원과 큰 불상의 절 · 전철 당일치기 | Deer park and great-Buddha temple by train
P os_himeji palace 34.8393 134.6940 3 | 히메지성|姬路城|Himeji Castle|姫路城 | 흰 백로성 · 세계유산 | White Heron Castle, World Heritage
P os_minoo nature 34.8530 135.4710 3 | 미노오 폭포|箕面大瀑布|Minoo Falls|箕面大滝 | 단풍 숲길 폭포 | Waterfall on a maple trail
P osaka_katsuoji_temple palace 34.8658 135.4911 2 | 가쓰오지|胜尾寺|Katsuoji Temple|勝尾寺 | 경내를 가득 채운 달마 인형 | Temple filled with daruma dolls
P osaka_rinku_town shop 34.4123 135.3002 3 o=S | 린쿠타운|临空城|Rinku Town|りんくうタウン | 간사이공항 앞 아웃렛과 해변 | Outlets and seaside near Kansai Airport

C kyoto jp 35.0116 135.7681 1 110 | 교토|京都|Kyoto|京都 | 절과 신사, 대나무숲의 옛 수도 | Old capital of temples, shrines and bamboo
A KIX 34.4320 135.2304 80 | 간사이공항|关西机场|Kansai (KIX)|関西空港
S ky_s1 34.9858 135.7588 | 교토역|京都站|Kyoto Station|京都駅 | 교토역 · 공항 특급 하루카 | Kyoto Stn · Haruka airport express
S ky_s2 35.0037 135.7700 | 기온·가와라마치|祇园·河原町|Gion & Kawaramachi|祇園・河原町 | 한큐 가와라마치역 · 히가시야마 도보 | Hankyu Kawaramachi · walk to Higashiyama
Z ky_z1 | 히가시야마 | Higashiyama
P ky_kiyomizu palace 34.9949 135.7850 1.5 am o=6-18 | 기요미즈데라||Kiyomizu-dera|清水寺 | 언덕 위 나무 무대로 알려진 절 | Hillside temple known for its wooden stage
P ky_gion palace 35.0037 135.7752 1 eve o=A | 기온||Gion|祇園 | 전통 가옥이 이어지는 거리 | Streets of traditional townhouses
P ky_sannenzaka shop 34.9960 135.7810 1 | 산넨자카·니넨자카||Sannenzaka & Ninenzaka|三年坂・二年坂 | 기요미즈데라로 오르는 기념품 돌길 | Stone-paved slopes of shops leading to Kiyomizu-dera
P ky_kodaiji palace 35.0003 135.7806 1 | 고다이지|高台寺|Kodaiji Temple|高台寺 | 대나무숲 정원 절 | Temple with bamboo garden
P ky_yasaka palace 35.0036 135.7783 0.5 | 야사카 신사|八坂神社|Yasaka Shrine|八坂神社 | 기온 입구 신사 | Shrine at the head of Gion
P ky_philosopher nature 35.0251 135.7962 1 | 철학의 길|哲学之道|Philosopher's Path|哲学の道 | 수로 따라 벚꽃 산책로 | Canal-side cherry walk
P ky_ginkakuji palace 35.0269 135.7984 1 o=9-16.5 | 은각사|银阁寺|Ginkaku-ji|銀閣寺 | 모래 정원 절 | Temple with a sand garden
P ky_nanzenji palace 35.0111 135.7921 1 | 난젠지|南禅寺|Nanzen-ji|南禅寺 | 붉은 벽돌 수로각 절 | Temple with a brick aqueduct
P ky_kenninji palace 35.0003 135.7737 0.75 | 겐닌지|建仁寺|Kennin-ji|建仁寺 | 풍신뇌신도·쌍룡 천장 | Wind and thunder gods screen
P ky_heian palace 35.0161 135.7829 0.75 | 헤이안 신궁|平安神宫|Heian Shrine|平安神宮 | 큰 붉은 도리이 | Giant red torii gate
P ky_matcha food 35.0047 135.7784 0.5 | 말차 디저트 (기온)|抹茶甜品|Matcha Sweets in Gion|抹茶スイーツ | 말차 파르페 | Matcha parfaits
P ky_hanamikoji palace 35.0054 135.7753 0.5 | 하나미코지|花见小路|Hanamikoji Street|花見小路 | 기온 찻집 거리 | Gion teahouse street
P kyoto_eikando_temple palace 35.0145 135.7953 1 | 에이칸도|永观堂|Eikando Temple|永観堂 | 단풍으로 이름난 절 | Temple famous for autumn leaves
P kyoto_shorenin_temple palace 35.0073 135.7832 .75 o=9-17 | 쇼렌인|青莲院|Shorenin Temple|青蓮院 | 큰 녹나무가 있는 조용한 절 | Quiet temple with giant camphor trees
P kyoto_chionin_temple palace 35.0064 135.7839 .75 | 지온인|知恩院|Chionin Temple|知恩院 | 거대한 산몬 문 | Temple with a colossal Sanmon gate
P kyoto_maruyama_park nature 35.0038 135.7815 .75 | 마루야마 공원|圆山公园|Maruyama Park|円山公園 | 수양벚나무로 이름난 기온 옆 공원 | Park by Gion with a famed weeping cherry
Z ky_z2 | 후시미 | Fushimi
P ky_fushimi palace 34.9671 135.7727 2 am o=A | 후시미 이나리 신사||Fushimi Inari Shrine|伏見稲荷大社 | 붉은 도리이가 이어지는 산길 | Mountain path through rows of red torii gates
P ky_sake food 34.9289 135.7616 1.5 | 후시미 사케 양조 거리||Fushimi Sake District|伏見酒蔵 | 사케 양조장과 시음 · 운하 | Sake breweries and tastings by the canal
P ky_uji palace 34.8885 135.8079 3 | 우지 뵤도인|宇治平等院|Byodoin, Uji|平等院 | 10엔 동전의 봉황당 · 녹차 | Phoenix Hall on the 10-yen coin
P ky_tofukuji palace 34.9811 135.7722 1 o=9-16 | 도후쿠지|东福寺|Tofuku-ji|東福寺 | 단풍 다리 절 | Temple with a maple bridge
P ky_fushimi_boat fun 34.9285 135.7615 0.75 | 짓코쿠부네 뱃놀이|十石舟|Jukkokubune Boat Ride|十石舟 | 사케 양조장 수로 배 | Canal boat past sake breweries
P kyoto_daigoji_temple palace 34.9515 135.8218 1.5 o=9-16.5 | 다이고지|醍醐寺|Daigoji Temple|醍醐寺 | 벚꽃과 오층탑의 세계유산 | World Heritage temple of cherry trees and a pagoda
Z ky_z3 | 아라시야마 | Arashiyama
P ky_bamboo nature 35.0170 135.6713 1.25 am | 아라시야마 대나무숲||Arashiyama Bamboo Grove|嵐山竹林 | 대나무 사이로 난 산책길 | Walking path through tall bamboo
P ky_togetsu nature 35.0094 135.6778 0.5 | 도게츠교||Togetsukyo Bridge|渡月橋 | 아라시야마 강 위의 다리 | Bridge over the river at Arashiyama
P ky_arashiyamast food 35.0103 135.6816 1 | 아라시야마 상점가||Arashiyama Main Street|嵐山商店街 | 간식·기념품 가게 거리 | Street of snacks and souvenir shops
P ky_tenryuji palace 35.0158 135.6736 1 | 덴류지|天龙寺|Tenryu-ji|天龍寺 | 아라시야마 세계유산 정원 | World Heritage garden in Arashiyama
P ky_monkeypark nature 35.0114 135.6767 1 | 아라시야마 몽키파크|岚山猴子公园|Arashiyama Monkey Park|嵐山モンキーパーク | 원숭이와 시내 전망 | Monkeys and city views
P ky_sagano fun 35.0185 135.6808 1 | 사가노 토롯코 열차|嵯峨野观光小火车|Sagano Romantic Train|嵯峨野トロッコ列車 | 계곡 따라 관광열차 | Scenic train along the gorge
P ky_hozugawa fun 35.0172 135.5869 2 | 호즈강 뱃놀이|保津川漂流|Hozugawa River Boat Ride|保津川下り | 계곡 나룻배 | Traditional boat down the gorge
P ky_okochi palace 35.0166 135.6696 1 | 오코치 산소|大河内山庄|Okochi Sanso Villa|大河内山荘 | 산책 정원 별장 | Villa with stroll garden
P kyoto_saihoji_moss_temple palace 34.9925 135.6842 1.5 | 사이호지|西芳寺|Saihoji (Moss Temple)|西芳寺 | 예약해야 들어가는 이끼 절 | Moss temple; reservation required
P kyoto_daikakuji_temple palace 35.0283 135.6778 1 | 다이카쿠지|大觉寺|Daikakuji Temple|大覚寺 | 오사와 연못을 낀 사가노의 절 | Sagano temple beside Osawa Pond
P kyoto_amanohashidate nature 35.5694 135.1915 3 | 아마노하시다테|天桥立|Amanohashidate|天橋立 | 바다를 가로지르는 솔숲 모래톱 | Pine-covered sandbar across a bay
Z ky_z4 | 기타(북쪽) | North Kyoto
P ky_kinkaku palace 35.0394 135.7292 1 | 금각사||Kinkaku-ji|金閣寺 | 연못에 비치는 금빛 누각 | Golden pavilion reflected in a pond
P ky_ryoan palace 35.0345 135.7183 0.75 | 료안지||Ryoan-ji|龍安寺 | 돌 정원으로 알려진 절 | Temple known for its rock garden
P ky_demachi food 35.0303 135.7692 1 | 데마치 마스가타 상점가||Demachi Masugata Shopping Street|出町桝形商店街 | 동네 시장 분위기의 아케이드 | Local covered market street
P ky_ichijoji food 35.0442 135.7874 1 lunch dinner | 이치조지 라멘 거리||Ichijoji Ramen Street|一乗寺ラーメン街道 | 라멘 가게가 모인 거리 | Street known for many ramen shops
P ky_handicraft shop 35.0176 135.7803 1 | 교토 핸디크래프트 센터||Kyoto Handicraft Center|京都ハンディクラフトセンター | 전통 공예품 상점 | Store for traditional crafts
P ky_kamigamo palace 35.0605 135.7523 0.75 | 가미가모 신사|上贺茂神社|Kamigamo Shrine|上賀茂神社 | 교토에서 가장 오래된 신사 중 하나 | One of Kyoto's oldest shrines
P ky_kurama nature 35.1226 135.7643 3 | 구라마·기부네|鞍马贵船|Kurama & Kibune|鞍馬・貴船 | 산속 절과 계곡 신사 | Mountain temple and valley shrine
P ky_daitokuji palace 35.0422 135.7442 1 | 다이토쿠지|大德寺|Daitoku-ji|大徳寺 | 선종 탑두 사원 정원 | Zen sub-temple gardens
P ky_kitano palace 35.0282 135.7360 0.75 o=7-17 | 기타노 텐만구|北野天满宫|Kitano Tenmangu|北野天満宮 | 매화 신사 | Plum blossom shrine
P ky_shimogamo palace 35.0370 135.7725 0.75 | 시모가모 신사|下鸭神社|Shimogamo Shrine|下鴨神社 | 다다스 숲 신사 | Shrine in Tadasu Forest
P kyoto_kyoto_imperial_palace palace 35.0253 135.7622 1.5 | 교토고쇼|京都御所|Kyoto Imperial Palace|京都御所 | 옛 황궁과 넓은 공원 | Former imperial palace and park
P kyoto_sanzenin_temple palace 35.1197 135.8344 1.5 o=9-16.5 | 산젠인|三千院|Sanzenin Temple|三千院 | 오하라의 이끼 정원 | Moss garden in Ohara
P kyoto_ninnaji_temple palace 35.0311 135.7138 1 | 닌나지|仁和寺|Ninnaji Temple|仁和寺 | 늦게 피는 오무로 벚꽃 | Temple of the late-blooming Omuro cherries
P kyoto_toei_kyoto_studio fun 35.0160 135.7080 3 | 도에이 우즈마사 영화촌|东映太秦映画村|Toei Kyoto Studio Park|東映太秦映画村 | 시대극 거리를 걷는 테마파크 | Samurai film sets and theme park
Z ky_z5 | 교토역·가와라마치 | Kyoto Stn & Kawaramachi
P ky_nishiki food 35.0050 135.7656 1 lunch o=10-18 | 니시키 시장||Nishiki Market|錦市場 | 교토의 부엌으로 불리는 시장 골목 | Covered market street called Kyoto's kitchen
P ky_pontocho food 35.0060 135.7711 1 eve dinner | 폰토초||Pontocho|先斗町 | 강변 좁은 골목의 식당가 | Narrow riverside alley of restaurants
P ky_kiyamachi food 35.0100 135.7705 1 eve | 기야마치 거리||Kiyamachi|木屋町 | 운하를 따라 늘어선 식당·술집 | Restaurants and bars along a small canal
P ky_ramenkoji food 34.9850 135.7590 1 lunch | 교토 라멘 고지||Kyoto Ramen Koji|京都拉麺小路 | 교토역 빌딩 10층 라멘 가게 모음 | Ramen shops on the 10th floor of Kyoto Station
P ky_kawaramachi shop 35.0037 135.7682 1.5 | 시조 가와라마치||Shijo Kawaramachi|四条河原町 | 백화점이 모인 교토 번화가 | Kyoto's main shopping crossroads
P ky_teramachi shop 35.0050 135.7677 1 | 데라마치·신쿄고쿠 상점가||Teramachi & Shinkyogoku|寺町・新京極 | 지붕 덮인 상점가 | Covered shopping arcades
P ky_station shop 34.9867 135.7585 1.5 o=10-22 | 교토역 빌딩||Kyoto Station Building|京都駅ビル | 역과 백화점·식당가가 한 건물 | Station building with department store and restaurants
P ky_nijo palace 35.0140 135.7485 1.5 o=8.75-16 | 니조성|二条城|Nijo Castle|二条城 | 쇼군의 성 · 꾀꼬리 마루 | Shogun's castle with nightingale floors
P ky_sanjusangendo palace 34.9891 135.7717 0.75 | 산주산겐도|三十三间堂|Sanjusangen-do|三十三間堂 | 천 개의 관음상 | Hall of 1,001 Kannon statues
P ky_toji palace 34.9819 135.7498 0.75 o=8-17 | 도지|东寺|To-ji Temple|東寺 | 일본 최고 목조 오층탑 | Japan's tallest wooden pagoda
P ky_aquarium fun 34.9876 135.7479 1.5 | 교토 수족관|京都水族馆|Kyoto Aquarium|京都水族館 | 장수도롱뇽 수족관 | Aquarium with giant salamanders
P ky_tower nature 34.9876 135.7593 0.5 | 교토 타워|京都塔|Kyoto Tower|京都タワー | 역 앞 전망 타워 | Observation tower by the station
P ky_railway palace 34.9865 135.7427 2 | 교토 철도박물관|京都铁道博物馆|Kyoto Railway Museum|京都鉄道博物館 | 증기기관차 전시 | Steam locomotives
P kyoto_nishi_honganji palace 34.9920 135.7516 .75 | 니시혼간지|西本愿寺|Nishi Honganji|西本願寺 | 세계유산에 오른 큰 사찰 | Grand World Heritage temple
P kyoto_higashi_honganji palace 34.9910 135.7585 .75 o=6.5-16.5 | 히가시혼간지|东本愿寺|Higashi Honganji|東本願寺 | 교토역에서 가까운 큰 목조 불당 | Huge wooden halls near Kyoto Station
P kyoto_kyoto_international_manga palace 35.0116 135.7592 1.5 o=10-17 | 교토 국제만화박물관|京都国际漫画博物馆|Kyoto International Manga Museum|京都国際マンガミュージアム | 만화책 벽이 있는 옛 학교 건물 | Walls of manga in an old school
P kyoto_kyoto_national_museum palace 34.9899 135.7729 1.5 | 교토 국립박물관|京都国立博物馆|Kyoto National Museum|京都国立博物館 | 산주산겐도 맞은편 박물관 | Museum across from Sanjusangendo
P kyoto_katsura_imperial_villa palace 34.9839 135.7094 1 | 가쓰라 이궁|桂离宫|Katsura Imperial Villa|桂離宮 | 안내를 받아 보는 정원 별궁 | Garden villa seen on guided tours

C fukuoka jp 33.5902 130.4017 1 80 | 후쿠오카|福冈|Fukuoka|福岡 | 공항이 가까운 쇼핑·포장마차 도시 | Compact city of shopping and food stalls
A FUK 33.5859 130.4507 10 | 후쿠오카공항|福冈机场|Fukuoka (FUK)|福岡空港
S fk_s1 33.5897 130.4207 | 하카타|博多|Hakata|博多 | 하카타역 · 공항 지하철 약 10분 | Hakata Stn · about 10 min by subway from the airport
S fk_s2 33.5914 130.3990 | 텐진|天神|Tenjin|天神 | 텐진역 · 쇼핑·야타이 도보 | Tenjin Stn · walk to shops and food stalls
Z fk_z1 | 하카타 | Hakata
P fk_station shop 33.5897 130.4207 0.75 o=10-20 | 하카타역||Hakata Station|博多駅 | 역 빌딩 쇼핑·식당가 | Station building with shops and restaurants
P fk_canal shop 33.5898 130.4108 1.5 | 캐널시티 하카타||Canal City Hakata|キャナルシティ博多 | 운하가 흐르는 복합 쇼핑몰 | Shopping complex built around a canal
P fk_menkaido food 33.5900 130.4200 1 lunch | 하카타 멘카이도||Hakata Menkaido|博多めん街道 | 하카타역 라멘 가게 모음 | Row of ramen shops in Hakata Station
P fk_hakata1 food 33.5900 130.4210 1 | 하카타 1번가||Hakata 1st Street|博多1番街 | 하카타역 지하 식당가 | Restaurant arcade under Hakata Station
P fk_kawabata shop 33.5940 130.4060 1 | 가와바타 상점가||Kawabata Shopping Arcade|川端通商店街 | 하카타의 오래된 아케이드 | Old covered shopping arcade in Hakata
P fk_kushida palace 33.5931 130.4107 0.5 | 구시다 신사|栉田神社|Kushida Shrine|櫛田神社 | 하카타 수호 신사 | Guardian shrine of Hakata
P fk_tochoji palace 33.5960 130.4140 0.5 | 도초지|东长寺|Tochoji Temple|東長寺 | 큰 목조 좌불 | Large wooden seated Buddha
P fk_nokonoshima nature 33.6300 130.3030 3 | 노코노시마 아일랜드 파크|能古岛|Nokonoshima Island Park|のこのしまアイランドパーク | 배로 가는 꽃 섬 | Flower island by ferry
P fk_marinoa shop 33.5944 130.3228 1.5 | 마리노아 시티 아울렛|玛利诺亚城|Marinoa City Fukuoka|マリノアシティ福岡 | 바닷가 아울렛 | Seaside outlet mall
P fk_itoshima nature 33.6402 130.1967 3 | 이토시마 해안|糸岛|Itoshima Coast|糸島 | 부부바위와 해안 카페 | Wedded rocks and seaside cafés
P fk_hakata_ramen food 33.5900 130.4199 0.75 | 하카타 돈코쓰 라멘|博多豚骨拉面|Hakata Tonkotsu Ramen|博多豚骨ラーメン | 진한 돼지뼈 라멘 | Rich pork-bone ramen
P fk_umi palace 33.61486 130.42229 1 | 하코자키구|筥崎宫|Hakozaki Shrine|筥崎宮 | 큰 하치만 신사 | Major Hachiman shrine
P fk_uminonakamichi nature 33.6626 130.3557 3 | 우미노나카미치 해변공원|海之中道海滨公园|Uminonakamichi Seaside Park|海の中道海浜公園 | 꽃밭·동물 해변공원 | Seaside park with flowers and animals
P fk_hakata_machiya palace 33.5937 130.4115 0.75 | 하카타 마치야 향토관|博多町家故乡馆|Hakata Machiya Folk Museum|博多町家ふるさと館 | 하카타 옛 생활 전시 | Old Hakata life exhibits
P fk_rakusuien nature 33.5866 130.4133 0.5 o=9-17 x=2 | 라쿠스이엔|乐水园|Rakusuien Garden|楽水園 | 찻집 있는 작은 정원 | Small garden with teahouse
P fukuoka_fukuoka_asian_art palace 33.5952 130.4059 1 | 후쿠오카 아시아 미술관|福冈亚洲美术馆|Fukuoka Asian Art Museum|福岡アジア美術館 | 하카타 리버레인의 아시아 현대미술관 | Asian modern art museum in Hakata Riverain
P fukuoka_sumiyoshi_shrine palace 33.5859 130.4137 .5 | 스미요시 신사|住吉神社|Sumiyoshi Shrine|住吉神社 | 하카타역에서 걸어가는 오래된 신사 | Old shrine within walking distance of Hakata Station
P fukuoka_hakozaki_shrine palace 33.6144 130.4233 .75 | 하코자키궁|筥崎宫|Hakozaki Shrine|筥崎宮 | 9월 방생회로 이름난 신사 | Shrine known for the September Hojoya festival
P fukuoka_marine_world_uminonakamichi fun 33.6608 130.3633 2 o=T | 마린월드 우미노나카미치|海洋世界海之中道|Marine World Uminonakamichi|マリンワールド海の中道 | 돌고래 공연이 있는 수족관 | Aquarium with dolphin shows
P fukuoka_lalaport_fukuoka shop 33.5648 130.4403 2 | 라라포트 후쿠오카|LaLaport福冈|LaLaport Fukuoka|ららぽーと福岡 | 실물 크기 건담이 선 쇼핑몰 | Mall with a life-size Gundam
Z fk_z2 | 텐진·나카스 | Tenjin & Nakasu
P fk_tenjin shop 33.5914 130.3990 1 | 텐진 지하상가||Tenjin Underground Mall|天神地下街 | 길게 이어진 지하 쇼핑 거리 | Long underground shopping street
P fk_yatai food 33.5925 130.4055 1.25 eve dinner o=N | 나카스 야타이||Nakasu Yatai Stalls|中洲屋台 | 강변에 늘어서는 저녁 포장마차 | Evening food stalls along the river
P fk_yanagibashi food 33.5850 130.4040 1 am lunch | 야나기바시 연합시장||Yanagibashi Rengo Market|柳橋連合市場 | 해산물 가게와 식당이 있는 시장 | Market of seafood stalls and eateries
P fk_nagahama food 33.5946 130.3896 1 lunch dinner | 나가하마 라멘 거리||Nagahama|長浜 | 하카타 라멘으로 알려진 시장 동네 | Fish-market area known for Hakata ramen
P fk_tenjinyatai food 33.5903 130.3998 1.5 night dinner | 텐진 야타이||Tenjin yatai|天神屋台 | 텐진 거리의 포장마차 | Open-air food stalls in Tenjin
P fk_nishijin food 33.5830 130.3600 1 | 니시진 상점가||Nishijin Shopping Street|西新商店街 | 동네 시장과 리어카 노점 | Local shopping street with cart stalls
P fk_daimyo shop 33.5893 130.3932 1.5 | 다이묘 거리||Daimyo|大名 | 편집숍·카페가 모인 동네 | Area of select shops and cafés
P fk_ohori nature 33.5861 130.3763 1 | 오호리 공원|大濠公园|Ohori Park|大濠公園 | 호수 공원 산책 | Lakeside park walk
P fk_fukuokatower nature 33.5933 130.3515 1 o=9.5-22 | 후쿠오카 타워|福冈塔|Fukuoka Tower|福岡タワー | 해변 전망 타워 | Seaside observation tower
P fk_momochi nature 33.5949 130.3508 1 | 모모치 해변|百道海滨|Momochi Seaside Park|シーサイドももち | 인공 해변과 야경 | Artificial beach and night views
P fk_maizuru palace 33.5858 130.3842 0.75 | 후쿠오카성터 (마이즈루 공원)|舞鹤公园|Fukuoka Castle Ruins|福岡城跡 | 성터 공원 · 벚꽃 | Castle ruins park
P fk_motsunabe food 33.5903 130.3998 1 | 모쓰나베·미즈타키|内脏火锅|Motsunabe & Mizutaki|もつ鍋・水炊き | 후쿠오카 전골 요리 | Fukuoka hot pots
P fk_shofukuji palace 33.5960 130.4120 0.5 | 쇼후쿠지|圣福寺|Shofukuji Temple|聖福寺 | 일본 최초 선종 사원 | Japan's first Zen temple
P fk_akasaka nature 33.5876 130.3996 0.5 | 케고 신사·텐진 중앙공원|警固神社|Kego Shrine & Tenjin Central Park|警固神社 | 도심 신사 공원 | Downtown shrine and park
P fk_mentaiko food 33.5903 130.3998 0.5 | 멘타이코 (명란)|明太子|Mentaiko|明太子 | 후쿠오카 명란 | Fukuoka spicy cod roe
P fukuoka_fukuoka_city_museum palace 33.5898 130.3531 1.5 o=9.5-17.5 x=1 | 후쿠오카시 박물관|福冈市博物馆|Fukuoka City Museum|福岡市博物館 | 금인을 전시하는 모모치의 박물관 | Museum in Momochi with the ancient gold seal
P fukuoka_fukuoka_art_museum palace 33.5839 130.3798 1.5 o=9.5-17.5 x=1 | 후쿠오카시 미술관|福冈市美术馆|Fukuoka Art Museum|福岡市美術館 | 오호리 공원 옆 미술관 | Art museum beside Ohori Park
P fukuoka_fukuoka_paypay_dome fun 33.5953 130.3622 1 | 후쿠오카 PayPay돔|福冈PayPay巨蛋|Fukuoka PayPay Dome|みずほPayPayドーム福岡 | 소프트뱅크 호크스의 야구장 | Home ballpark of the SoftBank Hawks
P fukuoka_hakata_port_tower nature 33.6043 130.3978 .5 eve o=10-20 x=3 | 하카타 포트타워|博多港塔|Hakata Port Tower|博多ポートタワー | 무료로 오르는 항구 전망대 | Free harbor observation tower
P fukuoka_ohori_park_japanese nature 33.5828 130.3787 .75 | 오호리 공원 일본정원|大濠公园日本庭园|Ohori Park Japanese Garden|大濠公園日本庭園 | 연못과 다실이 있는 정원 | Garden with ponds and a teahouse
P fukuoka_yusentei_park nature 33.5629 130.3763 .75 | 유센테이 공원|友泉亭公园|Yusentei Park|友泉亭公園 | 연못을 보며 말차를 마시는 정원 | Pond garden where you can sip matcha
Z fk_z3 | 다자이후 | Dazaifu
P fk_dazaifu palace 33.5215 130.5349 2 | 다자이후 텐만구||Dazaifu Tenmangu|太宰府天満宮 | 학문의 신을 모신 신사 · 전철 약 40분 | Shrine of learning, about 40 min by train
P fk_dazaifust food 33.5200 130.5320 1 o=9-17 | 다자이후 오모테산도||Dazaifu Omotesando|太宰府表参道 | 우메가에모치 가게가 늘어선 참배길 | Approach lined with umegae-mochi shops
P fk_yanagawa fun 33.1631 130.4058 3 | 야나가와 뱃놀이|柳川游船|Yanagawa River Cruise|柳川川下り | 수로 나룻배 | Punt boats on canals
P fk_kyuhaku palace 33.5182 130.5385 1.5 o=9.5-17 x=1 | 규슈 국립박물관|九州国立博物馆|Kyushu National Museum|九州国立博物館 | 아시아 교류 박물관 | Museum of Asian exchange
P fukuoka_nanzoin_temple palace 33.6198 130.5729 1.5 o=9-17 | 난조인|南藏院|Nanzoin Temple|南蔵院 | 길이 41m 청동 와불 | 41 m bronze reclining Buddha
P fukuoka_homangu_kamado_shrine palace 33.5398 130.5690 .75 | 호만구 가마도 신사|宝满宫灶门神社|Homangu Kamado Shrine|宝満宮竈門神社 | 다자이후 산자락의 인연 신사 | Hillside shrine for good matches in Dazaifu
Z fk_z4 | 유후인 | Yufuin
P fk_yufuin nature 33.2659 131.3690 4 | 유후인 긴린코||Lake Kinrin, Yufuin|由布院 金鱗湖 | 온천 마을과 호수 · 버스 당일치기 | Hot-spring town and lake on a bus day trip

C sapporo jp 43.0621 141.3544 1 180 | 삿포로|札幌|Sapporo|札幌 | 눈과 라멘, 오타루 운하 | Snow, ramen and the Otaru canal
A CTS 42.7752 141.6923 40 | 신치토세공항|新千岁机场|New Chitose (CTS)|新千歳空港
S sp_s1 43.0687 141.3508 | 삿포로역|札幌站|Sapporo Station|札幌駅 | 삿포로역 · 공항 JR 쾌속 | Sapporo Stn · JR rapid from the airport
S sp_s2 43.0555 141.3535 | 스스키노|薄野|Susukino|すすきの | 스스키노역 · 밤거리 도보 | Susukino Stn · nightlife on foot
Z sp_z1 | 오도리·스스키노 | Odori & Susukino
P sp_odori nature 43.0603 141.3470 0.75 | 오도리 공원||Odori Park|大通公園 | 시내를 가로지르는 공원 · 눈축제 회장 | Park across downtown, the snow festival site
P sp_tvtower night 43.0611 141.3564 0.75 night | 삿포로 TV타워||Sapporo TV Tower|さっぽろテレビ塔 | 오도리 공원을 내려다보는 전망대 | Observation deck over Odori Park
P sp_clock palace 43.0625 141.3537 0.5 | 삿포로 시계탑||Sapporo Clock Tower|札幌市時計台 | 시내의 오래된 목조 시계탑 | Old wooden clock tower downtown
P sp_susukino food 43.0548 141.3535 1.25 eve dinner | 스스키노·라멘 골목||Susukino & Ramen Alley|すすきの・ラーメン横丁 | 밤거리와 라멘집 골목 | Nightlife district with a ramen alley
P sp_nijo food 43.0582 141.3585 0.75 | 니조 시장|二条市场|Nijo Market|二条市場 | 해산물 덮밥 아침 시장 | Morning market for seafood rice bowls
P sp_tanuki shop 43.0570 141.3506 1 | 다누키코지 상점가|狸小路商店街|Tanukikoji Shopping Street|狸小路商店街 | 지붕 덮인 긴 상점가 | Long covered shopping arcade
P sp_beer palace 43.0714 141.3690 1 | 삿포로 맥주 박물관|札幌啤酒博物馆|Sapporo Beer Museum|サッポロビール博物館 | 붉은 벽돌 맥주 역사관 · 시음 | Red-brick beer museum with tastings
P sp_jogai food 43.0700 141.3215 0.75 | 삿포로 장외시장|札幌场外市场|Sapporo Curb Market|札幌場外市場 | 게·해산물 시장 | Market for crab and seafood
P sp_moerenuma nature 43.1220 141.4285 1.5 | 모에레누마 공원|莫埃来沼公园|Moerenuma Park|モエレ沼公園 | 이사무 노구치가 설계한 예술 공원 | Art park designed by Isamu Noguchi
P sp_hokudai nature 43.0796 141.3373 1 | 홋카이도 대학 은행나무길|北海道大学|Hokkaido University Campus|北海道大学 | 가을 은행나무 캠퍼스 | Ginkgo avenue in autumn
P sp_shiroi fun 43.0887 141.2717 1.5 | 시로이 코이비토 파크|白色恋人公园|Shiroi Koibito Park|白い恋人パーク | 과자 공장 견학 | Sweet factory tour
P sp_jozankei fun 42.9652 141.1652 3 | 조잔케이 온천|定山溪温泉|Jozankei Onsen|定山渓温泉 | 계곡 온천 마을 | Valley hot spring town
P sp_soupcurry food 43.0581 141.3551 0.75 | 삿포로 수프카레|札幌汤咖喱|Sapporo Soup Curry|スープカレー | 채소 듬뿍 수프카레 | Soup curry with vegetables
P sp_jingisukan food 43.0560 141.3530 1 | 징기스칸 (양고기 구이)|成吉思汗烤羊肉|Jingisukan Lamb BBQ|ジンギスカン | 홋카이도 양고기 구이 | Hokkaido grilled lamb
P sp_okurayama nature 43.0508 141.2859 1 | 오쿠라야마 전망대|大仓山展望台|Okurayama Ski Jump Stadium|大倉山ジャンプ競技場 | 스키점프대 위 전망 | View from the ski jump
P sp_hitsujigaoka nature 42.9986 141.3950 1 o=9-17 | 히쓰지가오카 전망대|羊之丘展望台|Hitsujigaoka Observation Hill|羊ヶ丘展望台 | 클라크 박사 동상 | Statue of Dr Clark
P sp_mitsui shop 43.0682 141.3526 1 | 삿포로역 쇼핑 (JR 타워·스텔라)|札幌站购物|Sapporo Station Shopping|札幌駅ショッピング | 역 직결 쇼핑몰 | Malls connected to the station
P sp_snowfest fun 43.0599 141.3475 1 | 삿포로 눈 축제 (2월)|札幌冰雪节|Sapporo Snow Festival (Feb)|さっぽろ雪まつり | 2월 눈 조각 축제 · 날짜 확인 | February snow sculptures; check dates
P sapporo_hokkaido_shrine palace 43.0542 141.3077 1 | 홋카이도 신궁|北海道神宫|Hokkaido Shrine|北海道神宮 | 마루야마 공원과 이어진 신궁 | Shrine next to Maruyama Park
P sapporo_nakajima_park nature 43.0439 141.3542 1 | 나카지마 공원|中岛公园|Nakajima Park|中島公園 | 연못과 서양식 저택이 있는 도심 공원 | City park with a pond and historic mansion
P sapporo_maruyama_zoo fun 43.0488 141.3061 2 | 마루야마 동물원|圆山动物园|Maruyama Zoo|円山動物園 | 북극곰과 코끼리를 보는 동물원 | Zoo with polar bears and elephants
P sapporo_former_hokkaido_government palace 43.0639 141.3481 .75 | 홋카이도청 구 본청사|北海道厅旧本厅舍|Former Hokkaido Government Office|北海道庁旧本庁舎 | 아카렌가로 불리는 붉은 벽돌 건물 | Red-brick landmark called Akarenga
P sapporo_historical_village_hokkaido palace 43.0482 141.4970 2 o=9-16.5 | 홋카이도 개척촌|北海道开拓村|Historical Village of Hokkaido|北海道開拓の村 | 개척 시대 건물을 옮겨 놓은 마을 | Open-air museum of pioneer-era buildings
P sapporo_hokkaido_museum palace 43.0531 141.4968 1.5 | 홋카이도 박물관|北海道博物馆|Hokkaido Museum|北海道博物館 | 아이누 문화와 홋카이도의 역사 | Ainu culture and Hokkaido history
P sapporo_lake_shikotsu nature 42.8000 141.3500 3 | 시코쓰호|支笏湖|Lake Shikotsu|支笏湖 | 물이 맑은 칼데라 호수 | Crystal-clear caldera lake
P sapporo_takino_suzuran_hillside nature 42.9168 141.3888 2 | 다키노스즈란 구릉공원|泷野铃兰丘陵公园|Takino Suzuran Hillside Park|滝野すずらん丘陵公園 | 봄꽃과 겨울 썰매를 즐기는 국영공원 | National park of flowers and winter sledding
P sapporo_hokkaido_museum_modern palace 43.0603 141.3305 1 | 홋카이도 도립 근대미술관|北海道立近代美术馆|Hokkaido Museum of Modern Art|北海道立近代美術館 | 유리 공예로 알려진 미술관 | Museum known for its glass collection
P sapporo_hill_buddha palace 42.9206 141.3628 1 | 붓다의 언덕|头大佛|Hill of the Buddha|頭大仏殿 | 안도 다다오가 설계한 라벤더 언덕 대불 | Giant Buddha in a lavender hill by Tadao Ando
P sapporo_sapporo_art_park palace 42.9386 141.3393 2 o=9.75-17 x=1 | 삿포로 예술의 숲|札幌艺术之森|Sapporo Art Park|札幌芸術の森 | 숲속 야외 조각 미술관 | Outdoor sculpture museum in the woods
P sapporo_hoheikyo_dam nature 42.9158 141.1536 1.5 | 호헤이쿄 댐|丰平峡水坝|Hoheikyo Dam|豊平峡ダム | 10월 단풍으로 이름난 협곡 댐 | Gorge dam famous for October foliage
Z sp_z2 | 모이와산 | Mt. Moiwa
P sp_moiwa night 43.0335 141.3296 1.5 night | 모이와산 로프웨이||Mt. Moiwa Ropeway|藻岩山ロープウェイ | 로프웨이로 올라 보는 삿포로 야경 | Ropeway up to a night view of Sapporo
Z sp_z3 | 오타루 | Otaru
P sp_otaru nature 43.1994 141.0020 2 eve | 오타루 운하||Otaru Canal|小樽運河 | 창고가 늘어선 운하 산책길 · JR 약 30~40분 | Canal lined with warehouses, 30–40 min by JR
P sp_orgel shop 43.1907 141.0079 1 | 오타루 오르골당||Otaru Music Box Museum|小樽オルゴール堂 | 오르골 전시·판매 건물 | Hall selling and showing music boxes
P sp_sakaimachi shop 43.1911 141.0068 1 | 오타루 사카이마치 거리|小樽堺町通|Sakaimachi Street, Otaru|堺町通り | 유리 공방·디저트 거리 | Street of glass shops and sweets
P sp_tenguyama nature 43.1779 140.9752 1 | 덴구야마 로프웨이|天狗山缆车|Mt Tengu Ropeway|天狗山ロープウェイ | 오타루 야경 | Otaru night view
P sp_otaru_sushi food 43.1944 140.9984 1 | 오타루 스시 거리|小樽寿司街|Otaru Sushi Street|小樽寿司屋通り | 초밥 식당 거리 | Street of sushi restaurants
P sapporo_otaru_aquarium fun 43.2381 141.0131 2 o=10-16 | 오타루 수족관|小樽水族馆|Otaru Aquarium|おたる水族館 | 바다표범과 펭귄을 보는 수족관 | Aquarium with seals and penguins
P sapporo_yoichi_distillery fun 43.1872 140.7917 1.5 | 요이치 증류소|余市蒸馏所|Yoichi Distillery|余市蒸溜所 | 견학 예약이 필요한 위스키 증류소 | Whisky distillery; tours need booking

C okinawa jp 26.2124 127.6792 0 140 | 오키나와|冲绳|Okinawa|沖縄 | 바다 드라이브와 수족관 | Coastal drives and the big aquarium
A OKA 26.2064 127.6465 15 | 나하공항|那霸机场|Naha (OKA)|那覇空港
S ok_s1 26.2144 127.6850 | 나하 국제거리|那霸国际通|Naha Kokusai-dori|那覇・国際通り | 모노레일 · 공항 가까움 | Monorail · close to the airport
S ok_s2 26.3165 127.7575 | 차탄(아메리칸 빌리지)|北谷|Chatan|北谷 | 중부 해안 · 렌터카 추천 | Central coast · car recommended
Z ok_z1 | 나하 | Naha
P ok_kokusai shop 26.2153 127.6862 1.5 | 국제거리||Kokusai-dori Street|国際通り | 나하 중심의 쇼핑·식당 거리 | Naha's main street of shops and restaurants
P ok_shuri palace 26.2170 127.7195 1.5 | 슈리성 공원||Shurijo Castle Park|首里城公園 | 류큐 왕국의 성터 공원 | Castle park of the Ryukyu Kingdom
P ok_makishi food 26.2145 127.6883 0.75 | 마키시 공설시장|牧志公设市场|Makishi Public Market|第一牧志公設市場 | 1층에서 산 해산물을 2층에서 조리 | Buy seafood downstairs, cooked upstairs
P ok_tsuboya shop 26.2132 127.6914 0.75 | 쓰보야 야치문 거리|壶屋陶器街|Tsuboya Pottery Street|壺屋やちむん通り | 오키나와 도자기 골목 | Lane of Okinawan pottery shops
P ok_naminoue nature 26.2213 127.6722 0.5 | 나미노우에 해변|波上海滩|Naminoue Beach|波の上ビーチ | 시내 해변과 절벽 위 신사 | City beach below a cliff-top shrine
P ok_shikinaen nature 26.2054 127.7148 1 | 시키나엔|识名园|Shikinaen Garden|識名園 | 류큐 왕가 정원 | Ryukyu royal garden
P ok_shuri_soba food 26.2127 127.6900 0.75 | 오키나와 소바|冲绳荞麦面|Okinawa Soba|沖縄そば | 돼지고기 얹은 국수 | Noodles topped with pork
P ok_tamaudun palace 26.2181 127.7147 0.5 | 다마우둔|玉陵|Tamaudun|玉陵 | 류큐 왕릉 | Ryukyu royal tomb
P ok_kokusai_food food 26.2150 127.6850 0.5 | 블루씰 아이스크림·사타안다기|冲绳甜点|Okinawan Ice Cream & Sata Andagi|ブルーシール・サーターアンダギー | 오키나와 간식 | Okinawan snacks
P ok_dfs shop 26.2190 127.6970 1.5 | T 갤러리아 오키나와 면세점|T广场冲绳|T Galleria Okinawa|Tギャラリア沖縄 | 시내 면세점 | Downtown duty free
P okinawa_okinawa_prefectural_museum palace 26.2269 127.6927 1.5 | 오키나와 현립박물관·미술관|冲绳县立博物馆·美术馆|Okinawa Prefectural Museum & Art Museum|沖縄県立博物館・美術館 | 오키나와 자연과 역사를 한곳에 | Okinawa's nature, history and art in one place
P okinawa_naminoue_shrine palace 26.2206 127.6714 .5 | 나미노우에 궁|波上宫|Naminoue Shrine|波上宮 | 해변 절벽 위의 신사 | Shrine on a bluff above the beach
P okinawa_fukushuen_garden nature 26.2180 127.6759 .75 | 후쿠슈엔|福州园|Fukushuen Garden|福州園 | 나하의 중국식 정원 | Chinese-style garden in Naha
Z ok_z2 | 중부 | Central
P ok_american shop 26.3165 127.7575 2 eve | 아메리칸 빌리지||American Village|アメリカンビレッジ | 바닷가 쇼핑·식당 단지 | Seaside complex of shops and restaurants
P ok_manzamo nature 26.5050 127.8503 0.75 | 만좌모||Cape Manzamo|万座毛 | 코끼리 코 모양 절벽 전망 | Cliff view shaped like an elephant's trunk
P ok_ashibinaa shop 26.1589 127.6571 1.5 | 아시비나 아울렛|芦比那奥特莱斯|Okinawa Outlet Mall Ashibinaa|あしびなー | 공항 가까운 아울렛 | Outlet mall near the airport
P ok_zakimi palace 26.4085 127.7416 0.75 | 자키미 성터|座喜味城迹|Zakimi Castle Ruins|座喜味城跡 | 곡선 성벽 세계유산 | Curved-walled World Heritage castle
P ok_sefa palace 26.1734 127.8274 1 | 세화우타키|斋场御岳|Sefa-utaki|斎場御嶽 | 류큐 성지 · 세계유산 | Sacred Ryukyu site, World Heritage
P ok_okinawaworld fun 26.1398 127.7490 2 | 오키나와 월드 (교쿠센도)|冲绳世界玉泉洞|Okinawa World Gyokusendo Cave|おきなわワールド | 종유굴과 민속 마을 | Limestone cave and folk village
P ok_kaichu nature 26.3319 127.9326 1 | 가이추 도로|海中道路|Kaichu Road|海中道路 | 바다 위 드라이브 길 | Drive across the sea
P okinawa_cape_zanpa nature 26.4405 127.7119 .75 eve | 잔파곶|残波岬|Cape Zanpa|残波岬 | 하얀 등대와 절벽 노을 | White lighthouse and cliff sunsets
P okinawa_ryukyu_mura fun 26.4294 127.7753 2 | 류큐무라|琉球村|Ryukyu Mura|琉球村 | 옛 류큐 민가와 전통 공연 | Old Ryukyu houses and traditional shows
P okinawa_bios_hill nature 26.4217 127.7969 1.5 | 비오스의 언덕|BIOS之丘|Bios Hill|ビオスの丘 | 호수 유람선을 타는 아열대 숲 | Subtropical forest with a lake cruise
P okinawa_nakagusuku_castle_ruins palace 26.2856 127.8033 1 | 나카구스쿠 성터|中城城迹|Nakagusuku Castle Ruins|中城城跡 | 바다가 보이는 세계유산 성터 | World Heritage castle ruins with sea views
P okinawa_katsuren_castle_ruins palace 26.3308 127.8786 1 o=9-18 | 가쓰렌 성터|胜连城迹|Katsuren Castle Ruins|勝連城跡 | 언덕 위 곡선 성벽의 세계유산 | World Heritage ruins with curving walls
P okinawa_tokashiki_island nature 26.1974 127.3643 6 | 도카시키섬|渡嘉敷岛|Tokashiki Island|渡嘉敷島 | 나하에서 배로 가는 게라마의 섬 | Kerama island reached by ferry from Naha
P okinawa_zamami_island nature 26.2289 127.3032 6 | 자마미섬|座间味岛|Zamami Island|座間味島 | 후루자마미 해변의 맑은 바다 | Clear water at Furuzamami Beach
P okinawa_umikaji_terrace_senaga cafe 26.1752 127.6474 1.5 eve | 세나가섬 우미카지 테라스|濑长岛海风露台|Umikaji Terrace, Senaga Island|瀬長島ウミカジテラス | 비행기와 노을이 보이는 하얀 가게 거리 | White terraces with sunset and plane views
P okinawa_cape_maeda nature 26.4459 127.7714 2 | 마에다곶|真荣田岬|Cape Maeda|真栄田岬 | 푸른 동굴 스노클링 출발지 | Starting point for Blue Cave snorkeling
P okinawa_okinawa_peace_memorial palace 26.0952 127.7250 1.5 | 평화기념공원|冲绳和平祈念公园|Okinawa Peace Memorial Park|沖縄平和祈念公園 | 오키나와 전투를 기억하는 바닷가 공원 | Seaside park remembering the Battle of Okinawa
P okinawa_himeyuri_monument palace 26.0964 127.6908 .75 | 히메유리 탑|姬百合之塔|Himeyuri Monument|ひめゆりの塔 | 전쟁에 희생된 학생들을 기리는 곳 | Memorial to student nurses lost in the war
P okinawa_cape_chinen_park nature 26.1662 127.8305 .5 | 치넨미사키 공원|知念岬公园|Cape Chinen Park|知念岬公園 | 동쪽 바다가 탁 트인 언덕 | Grassy cape with wide ocean views
P okinawa_kudaka_island nature 26.1628 127.8955 4 | 구다카섬|久高岛|Kudaka Island|久高島 | 신의 섬으로 불리는 자전거 섬 | Sacred island explored by bicycle
P okinawa_dmm_kariyushi_aquarium fun 26.1563 127.6507 1.5 o=S | DMM 가리유시 수족관|DMM Kariyushi水族馆|DMM Kariyushi Aquarium|DMMかりゆし水族館 | 공항 가까운 실내 수족관 | Indoor aquarium near the airport
Z ok_z3 | 북부 | North
P ok_churaumi fun 26.6943 127.8779 3 o=T | 츄라우미 수족관||Churaumi Aquarium|美ら海水族館 | 큰 수조로 알려진 수족관 · 차 약 2시간 | Aquarium known for its huge tank, about 2 h by car
P ok_kouri nature 26.6936 128.0190 1 | 고우리 대교||Kouri Bridge|古宇利大橋 | 바다 위로 뻗은 다리 드라이브 | Drive across a bridge over clear sea
P ok_bise nature 26.7090 127.8800 1 | 비세 후쿠기 가로수길|备濑福木林道|Bise Fukugi Tree Road|備瀬のフクギ並木 | 바닷가 마을 나무 터널 | Tree tunnels in a seaside village
P ok_nago food 26.6166 127.9709 0.75 | 나고 파인애플 파크|名护菠萝园|Nago Pineapple Park|ナゴパイナップルパーク | 파인애플 농원과 시식 | Pineapple farm with tastings
P ok_nakijin palace 26.6909 127.9297 1 o=8-18 | 나키진 성터|今归仁城迹|Nakijin Castle Ruins|今帰仁城跡 | 바다 보이는 성벽 | Castle walls with sea views
P ok_kourijima nature 26.7000 128.0230 1 | 고우리섬 하트록|古宇利岛心形石|Kouri Island Heart Rock|ハートロック | 하트 모양 바위 해변 | Heart-shaped rock beach
P ok_cape nature 26.8720 128.2656 1 | 헤도 곶|边户岬|Cape Hedo|辺戸岬 | 섬 북쪽 끝 절벽 | Northern-tip cliffs
P ok_emerald nature 26.6995 127.8784 0.5 | 에메랄드 비치|翡翠海滩|Emerald Beach|エメラルドビーチ | 수족관 옆 해변 | Beach next to the aquarium
P okinawa_sesoko_island nature 26.6414 127.8641 1.5 | 세소코섬|濑底岛|Sesoko Island|瀬底島 | 다리로 건너가는 하얀 해변 | White beach reached by bridge
P okinawa_nago_castle_park nature 26.5912 127.9957 .75 | 나고성 공원|名护城公园|Nago Castle Park|名護城公園 | 1월 말 벚꽃으로 이름난 언덕 | Hill known for late-January cherry blossoms
P okinawa_daisekirinzan nature 26.8614 128.2512 2 | 다이세키린잔|大石林山|Daisekirinzan|大石林山 | 북쪽 끝의 기암과 숲길 | Rock formations and forest trails in the far north

C nagoya jp 35.1709 136.8815 1 110 | 나고야|名古屋|Nagoya|名古屋 | 성과 상점가, 겨울 조명 | Castle, shopping arcades and winter lights
A NGO 34.8584 136.8054 30 | 주부공항|中部机场|Chubu Centrair (NGO)|中部国際空港
S ng_s1 35.1709 136.8815 | 나고야역|名古屋站|Nagoya Station|名古屋駅 | 나고야역 · 공항 메이테츠 특급 | Nagoya Stn · Meitetsu express from the airport
S ng_s2 35.1700 136.9085 | 사카에|荣|Sakae|栄 | 사카에역 · 쇼핑 도보 | Sakae Stn · shopping on foot
Z ng_z1 | 나고야역 | Nagoya Station
P ng_noritake palace 35.1802 136.8802 1 | 노리타케의 숲||Noritake Garden|ノリタケの森 | 도자기 회사 터에 만든 공원·전시관 | Park and museum on a ceramics maker's site
P ng_toyota palace 35.1825 136.8765 1.5 | 도요타 산업기술기념관|丰田产业技术纪念馆|Toyota Commemorative Museum|トヨタ産業技術記念館 | 방직기와 자동차 기술 전시 | Looms and car technology exhibits
P ng_scmaglev palace 35.0489 136.8512 1.5 | 리니어·철도관|磁浮铁道馆|SCMAGLEV and Railway Park|リニア・鉄道館 | 신칸센·자기부상 열차 전시 | Shinkansen and maglev exhibits
P ng_legoland fun 35.0506 136.8437 3 o=9.5-18 | 레고랜드 재팬|日本乐高乐园|Legoland Japan|レゴランド・ジャパン | 어린이 레고 테마파크 | Lego theme park for kids
P ng_inuyama palace 35.3883 136.9393 2 | 이누야마성|犬山城|Inuyama Castle|犬山城 | 국보 천수각 · 옛 거리 | National-treasure keep and old town
P ng_ghibli fun 35.1751 137.0888 3 o=10-17 | 지브리 파크|吉卜力公园|Ghibli Park|ジブリパーク | 예약제 지브리 테마 공원 | Ghibli park, tickets in advance
P ng_meijimura palace 35.3441 136.9905 3 | 메이지무라|明治村|Meiji Mura|博物館明治村 | 메이지 건축 야외 박물관 | Open-air museum of Meiji buildings
P ng_science palace 35.1650 136.8990 1.5 | 나고야시 과학관|名古屋市科学馆|Nagoya City Science Museum|名古屋市科学館 | 대형 플라네타리움 | Giant planetarium
Z ng_z2 | 사카에·오스 | Sakae & Osu
P ng_sakae shop 35.1709 136.9098 1.5 | 사카에||Sakae|栄 | 백화점과 상점이 모인 번화가 | Downtown of department stores and shops
P ng_osu shop 35.1596 136.9020 1.5 | 오스 상점가||Osu Shopping Street|大須商店街 | 아케이드 상점가와 절 | Covered shopping arcades around a temple
P ng_osu_food food 35.1597 136.8993 1 | 오스 상점가 먹거리|大须美食|Osu Street Food|大須食べ歩き | 데바사키·미소카쓰 길거리 음식 | Chicken wings and miso cutlets
P ng_oasis night 35.1711 136.9097 0.5 | 오아시스 21|绿洲21|Oasis 21|オアシス21 | 유리 지붕 '물의 우주선' 야경 | Glass 'spaceship of water' at night
P ng_tokugawa palace 35.1837 136.9331 1.5 | 도쿠가와 미술관|德川美术馆|Tokugawa Art Museum|徳川美術館 | 무사 가문 보물 | Samurai family treasures
P ng_hitsumabushi food 35.1694 136.9086 1 | 히쓰마부시·미소니코미|鳗鱼饭三吃|Hitsumabushi & Miso Nikomi|ひつまぶし | 나고야 장어덮밥 | Nagoya's eel rice
P ng_tower nature 35.1723 136.9083 0.5 | 추부전력 미라이 타워|中部电力MIRAI塔|Chubu Electric Power Mirai Tower|中部電力MIRAI TOWER | 사카에 전망 타워 | Sakae observation tower
P ng_tebasaki food 35.1694 136.9086 0.75 | 데바사키 (나고야 닭날개)|名古屋鸡翅|Tebasaki Chicken Wings|手羽先 | 나고야 명물 닭날개 | Nagoya chicken wings
P ng_osu_kannon palace 35.1597 136.8993 0.5 | 오스 관음|大须观音|Osu Kannon|大須観音 | 상점가 옆 절 | Temple by the shopping streets
P ng_misokatsu food 35.1680 136.9070 0.5 | 미소카쓰|味噌猪排|Miso Katsu|味噌カツ | 된장 소스 돈가스 | Pork cutlet in miso sauce
Z ng_z3 | 나고야성 | Nagoya Castle
P ng_castle palace 35.1856 136.8991 1.5 | 나고야성||Nagoya Castle|名古屋城 | 성과 혼마루 궁전 | Castle with the Honmaru Palace
P ng_atsuta palace 35.1254 136.9090 1 | 아쓰타 신궁|热田神宫|Atsuta Shrine|熱田神宮 | 숲속 큰 신사 | Large forest shrine
P ng_shirotori nature 35.1259 136.9008 0.5 o=9-17 | 시라토리 정원|白鸟庭园|Shirotori Garden|白鳥庭園 | 일본식 회유 정원 | Japanese stroll garden
Z ng_z4 | 근교 | Day trips
P ng_nabana night 35.07948 136.70488 2 night | 나바나노사토||Nabana no Sato|なばなの里 | 겨울 조명으로 알려진 꽃 공원 · 버스 | Flower park known for winter illuminations, by bus
P ng_nagashima fun 35.0307 136.7333 5 | 나가시마 스파랜드|长岛温泉乐园|Nagashima Spa Land|ナガシマスパーランド | 놀이공원·아울렛 | Amusement park and outlets

C hakodate jp 41.7737 140.7265 1 160 | 하코다테|函馆|Hakodate|函館 | 야경과 아침시장의 항구 도시 | Port city of night views and a morning market
A CTS 42.7752 141.6923 235 | 신치토세공항|新千岁机场|New Chitose (CTS)|新千歳空港
S hd_s1 41.7737 140.7265 | 하코다테역|函馆站|Hakodate Station|函館駅 | 하코다테역 · 아침시장 옆 | Hakodate Stn · next to the morning market
S hd_s2 41.7790 140.7870 | 유노카와 온천|汤之川温泉|Yunokawa Onsen|湯の川温泉 | 온천 숙소 · 노면전차 | Hot-spring inns · tram
Z hd_z1 | 하코다테역·항구 | Station & bay
P hd_asaichi food 41.7727 140.7262 1 am lunch o=M | 하코다테 아침시장||Hakodate Morning Market|函館朝市 | 역 옆 해산물 시장 | Seafood market next to the station
P hd_brick shop 41.7664 140.7166 1.25 | 가네모리 붉은벽돌창고||Kanemori Red Brick Warehouse|金森赤レンガ倉庫 | 항구 창고를 고친 상점가 | Shops in converted harbour warehouses
P hd_motomachi palace 41.7632 140.7126 1 | 모토마치||Motomachi|元町 | 언덕길과 옛 서양식 건물 | Sloping streets with old Western-style buildings
P hd_ropeway night 41.7606 140.7137 1.5 night | 하코다테산 로프웨이||Mt. Hakodate Ropeway|函館山ロープウェイ | 산 위에서 보는 항구 야경 | Harbour night view from the mountain top
P hd_bay shop 41.7670 140.7199 1 | 하코다테 베이 에어리어|函馆湾区|Hakodate Bay Area|函館ベイエリア | 창고 쇼핑·항구 산책 | Warehouse shops by the harbour
P hd_hachiman palace 41.7638 140.7118 0.5 | 하치만자카|八幡坂|Hachiman-zaka Slope|八幡坂 | 바다로 뻗은 언덕길 전망 | Slope with a straight view to the sea
P hd_trappist palace 41.7876 140.8226 1 | 트라피스틴 수도원|特拉皮斯修道院|Trappistine Convent|トラピスチヌ修道院 | 붉은 벽돌 수녀원과 정원 | Red-brick convent and gardens
P hd_ramen food 41.7743 140.7262 0.75 | 하코다테 시오라멘|函馆盐味拉面|Hakodate Shio Ramen|函館塩ラーメン | 맑은 소금 라멘 식당가 | Clear salt-broth ramen
P hd_luckypierrot food 41.7670 140.7199 0.5 | 하코다테 햄버거 명물 (지역 체인)|函馆汉堡|Hakodate Local Burger|函館バーガー | 지역 명물 버거 | Local burger specialty
P hd_church palace 41.7628 140.7122 0.5 o=10-16 | 하리스토스 정교회|函馆东正教堂|Hakodate Orthodox Church|ハリストス正教会 | 흰 러시아 정교회 | White Russian Orthodox church
P hd_kaisendon food 41.7722 140.7248 0.75 | 하코다테 해산물 덮밥|函馆海鲜盖饭|Hakodate Seafood Bowls|函館海鮮丼 | 성게·연어알 덮밥 | Sea urchin and salmon roe bowls
P hd_motomachi_park nature 41.7656 140.7095 0.5 | 모토마치 공원|元町公园|Motomachi Park|元町公園 | 항구 보이는 언덕 공원 | Hill park over the harbour
Z hd_z2 | 고료카쿠·유노카와 | Goryokaku & Yunokawa
P hd_goryokaku palace 41.7969 140.7570 1.5 | 고료카쿠 공원·타워||Goryokaku Park & Tower|五稜郭公園・タワー | 별 모양 요새와 전망 타워 | Star-shaped fort with a viewing tower
P hd_yunokawa fun 41.7790 140.7870 1.5 eve | 유노카와 온천||Yunokawa Onsen|湯の川温泉 | 공항 가까운 온천 마을 | Hot-spring town near the airport
P hd_tower nature 41.7948 140.7540 0.75 | 고료카쿠 타워|五棱郭塔|Goryokaku Tower|五稜郭タワー | 별 모양 요새를 내려다보는 전망대 | Lookout over the star-shaped fort
P hd_ikaramen food 41.7722 140.7248 0.75 | 하코다테 오징어 요리|函馆鱿鱼|Hakodate Squid Dishes|函館イカ | 활오징어회 | Live squid sashimi
P hd_onuma nature 41.9854 140.6570 3 | 오누마 국정공원|大沼国定公园|Onuma Quasi-National Park|大沼国定公園 | 호수와 고마가타케 | Lakes and Mt Komagatake

C beppu jp 33.2796 131.5003 0 80 | 벳푸|别府|Beppu|別府 | 지옥 온천과 유후인 | Hell hot springs and Yufuin
A FUK 33.5859 130.4507 130 | 후쿠오카공항|福冈机场|Fukuoka (FUK)|福岡空港
S bp_s1 33.2796 131.5003 | 벳푸역|别府站|Beppu Station|別府駅 | 벳푸역 · 온천·상점가 도보 | Beppu Stn · baths and arcades on foot
S bp_s2 33.3160 131.4750 | 칸나와 온천|铁轮温泉|Kannawa Onsen|鉄輪温泉 | 온천 마을 · 역에서 버스 약 20분 | Onsen quarter · about 20 min by bus
Z bp_z1 | 칸나와 | Kannawa
P bp_jigoku nature 33.3185 131.4695 2.5 o=8-17 | 벳푸 지옥 온천 순례||Beppu Hells (Jigoku)|別府地獄めぐり | 색이 다른 온천 못을 차례로 둘러보는 코스 | A circuit of vividly coloured hot-spring ponds
P bp_kannawa fun 33.3155 131.4755 1 o=10-19 | 칸나와 온천 마을||Kannawa Onsen Town|鉄輪温泉 | 김이 오르는 골목과 온천 | Steamy lanes and bathhouses
P bp_jigokumushi food 33.3170 131.4750 1 | 지옥찜 공방 간나와|地狱蒸工房|Jigoku Mushi Kobo Kannawa|地獄蒸し工房鉄輪 | 온천 증기로 직접 쪄 먹는 체험 | Steam your own food over hot springs
P bp_umijigoku nature 33.3168 131.4687 0.5 | 우미지고쿠|海地狱|Umi Jigoku|海地獄 | 코발트빛 온천 연못 | Cobalt-blue hot spring pond
P bp_chinoike nature 33.3275 131.4784 0.5 | 지노이케 지고쿠|血池地狱|Chinoike Jigoku|血の池地獄 | 붉은 온천 연못 | Red hot spring pond
P bp_kannawa_steam nature 33.3157 131.4741 0.5 | 간나와 김 오르는 거리|铁轮蒸汽街|Kannawa Steam Streets|鉄輪の湯けむり | 온천 증기 골목 | Steam-filled lanes
P bp_tatsumaki nature 33.3270 131.4794 0.25 | 다쓰마키 지고쿠|龙卷地狱|Tatsumaki Jigoku|龍巻地獄 | 간헐천 | Geyser
P bp_hyotan fun 33.3144 131.4794 1.5 | 효탄 온천|瓢箪温泉|Hyotan Onsen|ひょうたん温泉 | 폭포탕·모래탕 | Waterfall and sand baths
Z bp_z2 | 벳푸역 | Beppu Station
P bp_takegawara fun 33.2766 131.5046 1 o=6.5-22.5 | 벳푸역 앞 온천·상점가||Baths & arcades near Beppu Stn|別府駅前 | 역 주변 온천과 상점가 | Bathhouses and arcades around the station
P bp_ropeway nature 33.2815 131.4411 1.5 | 벳푸 로프웨이|别府缆车|Beppu Ropeway|別府ロープウェイ | 쓰루미다케 정상 전망 | Cable car up Mt Tsurumi
P bp_marine fun 33.2599 131.5341 1.5 | 우미타마고 수족관|海卵水族馆|Umitamago Aquarium|うみたまご | 바닷가 수족관 | Seaside aquarium
P bp_takasaki nature 33.2583 131.5328 1.5 | 다카사키야마 자연동물원|高崎山自然动物园|Takasakiyama Monkey Park|高崎山自然動物園 | 야생 원숭이 공원 | Wild monkey park
P bp_toriten food 33.2796 131.5003 0.75 | 벳푸 도리텐·냉면|别府鸡肉天妇罗|Beppu Toriten & Reimen|とり天 | 닭튀김·냉면 명물 | Chicken tempura and cold noodles
P bp_suginoi fun 33.2841 131.4729 2 | 스기노이 호텔 아쿠아가든|杉乃井|Suginoi Aqua Garden|杉乃井ホテル | 분수 쇼 온천 | Hot spring with fountain show
P bp_beppu_tower nature 33.2817 131.5059 0.5 o=9.5-21.5 | 벳푸 타워|别府塔|Beppu Tower|別府タワー | 레트로 전망 타워 | Retro observation tower
Z bp_z3 | 유후인 | Yufuin
P bp_kinrin nature 33.2659 131.3690 1.5 am | 긴린코 호수||Lake Kinrin|金鱗湖 | 유후인의 작은 호수 · 버스 약 1시간 | Small lake in Yufuin, about 1 h by bus
P bp_yunotsubo shop 33.2653 131.3620 1.5 | 유노쓰보 거리||Yunotsubo Street|湯の坪街道 | 유후인 역에서 호수로 이어지는 상점 거리 | Shop-lined street from Yufuin Stn to the lake

C matsuyama jp 33.8392 132.7657 1 90 | 마쓰야마|松山|Matsuyama|松山 | 도고온천과 언덕 위 성 | Dogo Onsen and a hilltop castle
A MYJ 33.8272 132.6997 20 | 마쓰야마공항|松山机场|Matsuyama (MYJ)|松山空港
S my_s1 33.8400 132.7700 | 오카이도|大街道|Okaido|大街道 | 시내 중심 · 노면전차 | City centre · tram
S my_s2 33.8515 132.7860 | 도고온천|道后温泉|Dogo Onsen|道後温泉 | 온천 숙소 · 노면전차 종점 | Onsen inns · tram terminus
Z my_z1 | 도고 | Dogo
P my_dogo fun 33.8520 132.7864 1.5 eve | 도고온천 본관||Dogo Onsen Honkan|道後温泉本館 | 오래된 목조 온천 건물 | Historic wooden bathhouse
P my_haikara shop 33.8510 132.7850 0.75 | 도고 상점가||Dogo Shopping Arcade|道後商店街 | 온천 앞 기념품·간식 거리 | Souvenir and snack arcade by the bathhouse
P my_botchan fun 33.8500 132.7860 0.25 | 봇짱 시계탑|少爷机关钟|Botchan Karakuri Clock|坊っちゃんカラクリ時計 | 정시에 움직이는 시계 | Mechanical clock that moves on the hour
P my_ishiteji palace 33.8480 132.7964 0.75 | 이시테지|石手寺|Ishite-ji Temple|石手寺 | 시코쿠 순례 51번 절 | Temple 51 of the Shikoku pilgrimage
P my_tart food 33.8504 132.7851 0.5 | 도고 상점가 먹거리|道后美食|Dogo Street Food|道後食べ歩き | 미캉 주스·도미밥 | Mikan juice and sea-bream rice
P my_asuka fun 33.8523 132.7847 1 o=6-23 | 도고온천 별관 아스카노유|道后温泉别馆飞鸟乃汤|Dogo Onsen Asuka-no-Yu|飛鳥乃湯泉 | 아스카 양식 별관 온천 | Asuka-style annex bath
P my_bocchan_train fun 33.8450 132.7700 0.5 o=9.25-15.75 x=1,2,3,4,5 | 봇짱 열차|少爷列车|Botchan Train|坊っちゃん列車 | 증기기관차 모양 노면전차 | Steam-style tram
Z my_z2 | 시내 | City centre
P my_castle palace 33.8456 132.7655 1.5 | 마쓰야마성||Matsuyama Castle|松山城 | 로프웨이로 오르는 언덕 위 성 | Hilltop castle reached by ropeway
P my_okaido shop 33.8400 132.7700 1 | 오카이도||Okaido Arcade|大街道 | 시내 중심 아케이드 상점가 | Covered shopping arcade downtown
P my_ropeway nature 33.8444 132.7699 0.5 | 마쓰야마성 로프웨이|松山城缆车|Matsuyama Castle Ropeway|松山城ロープウェイ | 성으로 오르는 리프트 | Chairlift up to the castle
P my_bansuiso palace 33.8425 132.7682 0.5 o=9-18 x=1 | 반스이소|万翠庄|Bansuiso|萬翠荘 | 프랑스풍 옛 별장 | French-style former villa
P my_taimeshi food 33.8412 132.7699 0.75 | 마쓰야마 도미밥|松山鲷鱼饭|Matsuyama Taimeshi|鯛めし | 도미 날밥·솥밥 | Sea-bream rice
P my_shiki palace 33.8497 132.7870 0.5 o=9-17 x=2 | 시키 기념 박물관|子规纪念博物馆|Shiki Memorial Museum|子規記念博物館 | 하이쿠 시인 박물관 | Haiku poet museum
P my_iyo food 33.8398 132.7508 0.5 | 에히메 귤 주스 가게|爱媛橘子汁|Ehime Mikan Juice|愛媛みかんジュース | 귤 주스 수도꼭지 | Mikan juice taps
P my_dogo_park nature 33.8483 132.7849 0.5 o=0-24 | 도고 공원|道后公园|Dogo Park|道後公園 | 성터 공원 | Castle-ruin park
Z my_z3 | 이요시 | Iyo
P my_shimonada nature 33.6617 132.5896 1 eve | 시모나다역||Shimonada Station|下灘駅 | 바다 바로 앞 작은 역 · 차 약 40분 | Tiny station right by the sea, about 40 min by car
P my_uchiko palace 33.5496 132.6500 1.5 | 우치코 옛 거리|内子|Uchiko Old Town|内子町 | 목랍 상인 옛 거리 | Old wax-merchant town
P my_shimanami nature 34.1000 133.0000 4 | 시마나미 해도 자전거길|岛波海道|Shimanami Kaido|しまなみ海道 | 섬 다리 자전거 길 | Island-hopping bike route

C kagoshima jp 31.5966 130.5571 1 100 | 가고시마|鹿儿岛|Kagoshima|鹿児島 | 사쿠라지마 화산과 온천 | Sakurajima volcano and hot springs
A KOJ 31.8034 130.7194 50 | 가고시마공항|鹿儿岛机场|Kagoshima (KOJ)|鹿児島空港
S kg_s1 31.5907 130.5553 | 덴몬칸|天文馆|Tenmonkan|天文館 | 시내 번화가 · 노면전차 | Downtown · tram
S kg_s2 31.5840 130.5410 | 가고시마추오역|鹿儿岛中央站|Kagoshima-Chuo Stn|鹿児島中央駅 | 신칸센·이부스키 열차 | Shinkansen & trains to Ibusuki
Z kg_z1 | 시내 | City centre
P kg_tenmonkan shop 31.5907 130.5553 1.25 | 덴몬칸||Tenmonkan|天文館 | 아케이드 번화가 | Covered downtown arcades
P kg_shiroyama night 31.5975 130.5497 0.75 eve | 시로야마 전망대||Shiroyama Observatory|城山展望台 | 시내와 사쿠라지마가 보이는 전망대 | Lookout over the city and Sakurajima
P kg_tenmonkan_food food 31.5901 130.5546 1 | 덴몬칸 시로쿠마·흑돼지|天文馆白熊刨冰|Tenmonkan Shirokuma & Kurobuta|天文館しろくま | 빙수 시로쿠마와 흑돼지 | Shirokuma shaved ice and black pork
P kg_aquarium fun 31.5960 130.5648 1.5 o=9.5-18 | 가고시마 수족관|鹿儿岛水族馆|Kagoshima City Aquarium|いおワールドかごしま水族館 | 고래상어가 있는 항구 수족관 | Harbour aquarium with a whale shark
P kg_shiroyama_food food 31.5847 130.5435 1 | 가고시마 중앙역 주변 먹거리|鹿儿岛中央站美食|Kagoshima-Chuo Food Streets|鹿児島中央駅グルメ | 역 앞 골목 이자카야 | Izakaya lanes by the station
P kg_reimeikan palace 31.5986 130.5545 1 | 레이메이칸 (가고시마 역사박물관)|黎明馆|Reimeikan Museum|黎明館 | 성터 역사 박물관 | History museum on castle grounds
P kg_kurobuta food 31.5901 130.5546 1 | 가고시마 흑돼지 샤브샤브|黑猪涮锅|Kagoshima Kurobuta Shabu|黒豚しゃぶしゃぶ | 흑돼지 전골 | Black pork hot pot
P kg_tenmonkan_arcade shop 31.5900 130.5550 1 | 덴몬칸 아케이드|天文馆商店街|Tenmonkan Arcade|天文館アーケード | 지붕 상점가 | Covered shopping arcade
P kg_terukuni palace 31.5945 130.5506 0.5 | 데루쿠니 신사|照国神社|Terukuni Shrine|照国神社 | 시내 큰 신사 | Downtown shrine
Z kg_z2 | 이소 | Iso
P kg_sengan palace 31.6177 130.5773 1.5 | 센간엔||Sengan-en Garden|仙巌園 | 사쿠라지마를 바라보는 옛 영주 정원 | Feudal lord's garden facing Sakurajima
P kg_chiran palace 31.3780 130.4470 1.5 | 지란 무가 저택|知览武家屋敷|Chiran Samurai Residences|知覧武家屋敷 | 옛 무사 저택 정원 거리 | Samurai house gardens
P kg_shoko palace 31.6173 130.5763 0.5 o=9-17 | 쇼코슈세이칸|尚古集成馆|Shoko Shuseikan|尚古集成館 | 근대 산업 유산 | Industrial heritage museum
Z kg_z3 | 사쿠라지마 | Sakurajima
P kg_sakurajima nature 31.5925 130.6397 3 | 사쿠라지마||Sakurajima|桜島 | 페리 약 15분으로 건너는 활화산 섬 | Active volcano island, about 15 min by ferry
P kg_yunohira nature 31.5915 130.6300 0.5 | 유노히라 전망소|汤之平展望所|Yunohira Observatory|湯之平展望所 | 사쿠라지마 분화구 가까운 전망 | Lookout closest to Sakurajima's crater
P kg_ferry fun 31.5965 130.5628 0.5 | 사쿠라지마 페리|樱岛渡轮|Sakurajima Ferry|桜島フェリー | 24시간 15분 페리 · 우동 | 15-min ferry with famous udon
P kg_kurokami palace 31.5846 130.7062 0.5 | 구로카미 매몰 도리이|黑神埋没鸟居|Buried Torii at Kurokami|黒神埋没鳥居 | 화산재에 묻힌 도리이 | Torii buried by volcanic ash
Z kg_z4 | 이부스키 | Ibusuki
P kg_ibusuki fun 31.2278 130.6515 2.5 | 이부스키 모래찜질 온천||Ibusuki Sand Bath|指宿 砂むし温泉 | 따뜻한 모래에 몸을 묻는 온천 · 열차 약 1시간 | Hot-sand bathing, about 1 h by train
P kg_kaimondake nature 31.1800 130.5284 2 | 가이몬다케|开闻岳|Mt Kaimon|開聞岳 | 사쓰마 후지 | The Satsuma Fuji
P kg_ikeda nature 31.2349 130.5638 1 | 이케다호|池田湖|Lake Ikeda|池田湖 | 칼데라 호수와 가이몬다케 | Caldera lake with Kaimondake

C shizuoka jp 34.9716 138.3890 0 120 | 시즈오카|静冈|Shizuoka|静岡 | 후지산이 보이는 바다와 언덕 | Sea and hills with views of Mt. Fuji
A FSZ 34.7960 138.1894 50 | 시즈오카공항|静冈机场|Shizuoka (FSZ)|静岡空港
S sz_s1 34.9716 138.3890 | 시즈오카역|静冈站|Shizuoka Station|静岡駅 | 시즈오카역 · 신칸센 | Shizuoka Stn · Shinkansen
Z sz_z1 | 시내 | City centre
P sz_sunpu palace 34.9790 138.3830 1 | 시즈오카역 주변·슨푸성 공원||Sunpu Castle Park|駿府城公園 | 역에서 걸어가는 성터 공원 | Castle-ruins park within walking distance of the station
P sz_toro palace 34.9580 138.4060 1 o=9-16.5 x=1 | 도로 유적||Toro Ruins|登呂遺跡 | 야요이 시대 논·집터 유적과 박물관 | Yayoi-period rice-field village site and museum
P sz_tea fun 34.8144 138.1342 1.5 | 후지노쿠니 차의 도시 뮤지엄||Fujinokuni Tea City Museum|ふじのくに茶の都ミュージアム | 녹차밭 언덕의 차 박물관 · 차 약 1시간 | Tea museum among tea fields, about 1 h by car
P sz_sengen palace 35.2229 138.6106 1 | 후지산 혼구 센겐타이샤||Fujisan Hongu Sengen Taisha|富士山本宮浅間大社 | 후지산 신앙의 중심 신사 · 차 약 1시간 | Head shrine of Mt. Fuji worship, about 1 h by car
P sz_oden food 34.9720 138.3880 0.75 | 시즈오카 오뎅 거리|静冈关东煮街|Aoba Oden Street|青葉おでん街 | 검은 국물 오뎅 골목 | Lane of black-broth oden stalls
P sz_sakuraebi food 34.9715 138.3883 0.75 | 시즈오카 벚꽃새우·시라스|樱花虾|Sakura Shrimp & Shirasu|桜えび | 지역 해산물 덮밥 | Local seafood bowls
P sz_gotemba shop 35.3078 138.9651 2 | 고텐바 프리미엄 아울렛|御殿场奥特莱斯|Gotemba Premium Outlets|御殿場プレミアム・アウトレット | 후지산 보이는 아울렛 | Outlet with Fuji views
P sz_hamamatsu food 34.7036 137.7349 1 | 하마마쓰 장어·교자|滨松鳗鱼饺子|Hamamatsu Unagi & Gyoza|浜松うなぎ・餃子 | 장어덮밥과 교자 | Eel rice and gyoza
P sz_mishima nature 35.1501 138.9827 1 o=9-17 | 미시마 스카이워크|三岛天空步道|Mishima Skywalk|三島スカイウォーク | 후지산 보이는 현수교 | Suspension bridge with Fuji views
P sz_hamanako nature 34.7391 137.5661 2 | 하마나호|滨名湖|Lake Hamana|浜名湖 | 장어 양식 호수 | Lake famous for eel
P sz_hamamatsu_castle palace 34.7116 137.7257 0.75 | 하마마쓰성|滨松城|Hamamatsu Castle|浜松城 | 이에야스의 성 | Ieyasu's castle
P sz_atami fun 35.0965 139.0718 3 | 아타미 온천|热海温泉|Atami Onsen|熱海温泉 | 바닷가 온천 마을 | Seaside hot spring town
Z sz_z2 | 니혼다이라 | Nihondaira
P sz_nihondaira nature 34.9735 138.4639 1.5 am | 니혼다이라||Nihondaira|日本平 | 후지산과 바다가 보이는 언덕 · 로프웨이 | Hilltop with Mt. Fuji and sea views, with a ropeway
P sz_kunozan palace 34.9648 138.4676 1.5 am o=9-17 | 구노잔 도쇼구||Kunozan Toshogu Shrine|久能山東照宮 | 도쿠가와 이에야스를 모신 신사 · 니혼다이라에서 로프웨이 | Shrine to Tokugawa Ieyasu, by ropeway from Nihondaira
Z sz_z3 | 시미즈 | Shimizu
P sz_miho nature 34.9953 138.5247 1.25 am | 미호노마쓰바라||Miho no Matsubara|三保の松原 | 소나무 해변 너머로 보는 후지산 | Mt. Fuji seen across a pine-lined beach
P sz_shimizu shop 35.0090 138.4950 1.5 | 시미즈 항||Shimizu Port|清水港 | 항구 주변 상점·식당가 | Shops and restaurants around the port
P sz_dream shop 35.0110 138.4890 1.5 o=10-20 | 에스펄스 드림플라자||S-Pulse Dream Plaza|エスパルスドリームプラザ | 시미즈항 쇼핑몰 · 스시 거리 | Shimizu port mall with a sushi street
P sz_satta nature 35.0720 138.5409 1 am | 사쓰타토게 고개||Satta Pass|薩埵峠 | 바다와 후지산이 함께 보이는 고개 · 차 약 30분 | Pass with views of the sea and Mt. Fuji, about 30 min by car
P sz_kashi food 35.0197 138.4903 1 | 시미즈 어시장 가시노이치|清水鱼市河岸之市|Kashi no Ichi Fish Market|河岸の市 | 참치 덮밥 어시장 | Fish market for tuna bowls
P sz_maruko nature 34.9600 138.3300 1 | 마루코 녹차밭|丸子茶园|Mariko Tea Fields|丸子の茶畑 | 녹차밭과 찻집 | Tea fields and tea houses
P sz_miho_museum palace 34.9973 138.5216 0.75 | 미호 노마쓰바라 소나무길|三保松原|Miho no Matsubara Pine Path|三保松原 神の道 | 소나무 길과 후지산 | Pine path with Mt Fuji views
P sz_shiraito nature 35.3130 138.5872 1 | 시라이토 폭포|白丝瀑布|Shiraito Falls|白糸の滝 | 실처럼 퍼지는 폭포 | Silky curtain waterfall

C takamatsu jp 34.3401 134.0434 0 90 | 다카마쓰|高松|Takamatsu|高松 | 정원과 예술의 섬 | A grand garden and art islands
A TAK 34.2142 134.0156 40 | 다카마쓰공항|高松机场|Takamatsu (TAK)|高松空港
S tm_s1 34.3507 134.0467 | 다카마쓰역·항구|高松站·港口|Takamatsu Stn & Port|高松駅・高松港 | 역과 페리 터미널 도보 | Station and ferry terminal on foot
Z tm_z1 | 시내 | City centre
P tm_ritsurin nature 34.3297 134.0444 1.5 am | 리쓰린 공원||Ritsurin Garden|栗林公園 | 연못과 소나무가 어우러진 큰 정원 | Large garden of ponds and pines
P tm_arcade shop 34.3445 134.0497 1 | 다카마쓰 상점가||Takamatsu Shopping Arcades|高松中央商店街 | 길게 이어진 아케이드 상점가 | Long covered shopping arcades
P tm_udon food 34.3400 134.0460 1 | 사누키 우동 가게 거리|赞岐乌冬|Sanuki Udon in Takamatsu|讃岐うどん | 셀프 우동집이 많은 시내 | Self-service udon shops downtown
P tm_tamamo palace 34.3501 134.0510 0.75 | 다마모 공원 (다카마쓰성)|玉藻公园|Tamamo Park (Takamatsu Castle)|玉藻公園 | 바닷물 해자의 성터 | Castle ruins with a seawater moat
P tm_yashima nature 34.3604 134.1023 1.5 | 야시마|屋岛|Yashima|屋島 | 바다 전망 평평한 산 · 절 | Flat-topped hill with sea views and a temple
P tm_kitahama shop 34.3512 134.0569 0.75 | 기타하마 앨리|北滨巷|Kitahama Alley|北浜alley | 창고를 고친 카페·잡화 | Warehouse cafés and shops
P tm_marugame palace 34.2860 133.8001 1 | 마루가메성|丸龟城|Marugame Castle|丸亀城 | 높은 돌담 성 | Castle on tall stone walls
P tm_shikoku_mura palace 34.3451 134.1096 1.5 o=9.5-17 x=2 | 시코쿠무라|四国村|Shikoku Mura|四国村 | 옛 민가 야외 박물관 | Open-air museum of old houses
P tm_bukkake food 34.3426 134.0465 0.5 | 붓카케 우동|拌乌冬|Bukkake Udon|ぶっかけうどん | 차가운 국물 우동 | Udon with cold broth
P tm_ritsurin_boat fun 34.3295 134.0439 0.5 | 리쓰린 공원 뱃놀이|栗林公园游船|Ritsurin Garden Boat|栗林公園和船 | 정원 연못 나룻배 | Boat ride in the garden pond
Z tm_z2 | 나오시마 | Naoshima
P tm_naoshima fun 34.4586 133.9753 5 | 나오시마||Naoshima|直島 | 미술관과 야외 작품의 섬 · 페리 약 50분~1시간 | Island of museums and outdoor art, 50–60 min by ferry
P tm_chichu palace 34.4499 133.9859 1.5 | 지추 미술관|地中美术馆|Chichu Art Museum|地中美術館 | 땅속에 지은 미술관 · 예약 | Underground art museum; booking needed
P tm_pumpkin nature 34.4540 133.9960 0.5 | 노란 호박 (나오시마)|黄色南瓜|Yellow Pumpkin, Naoshima|黄色いかぼちゃ | 바닷가 쿠사마 작품 | Kusama artwork by the sea
P tm_benesse palace 34.4452 133.9907 1.5 | 베네세 하우스 뮤지엄|倍乐生之家|Benesse House Museum|ベネッセハウス | 바다 위 미술관 | Seaside art museum
P tm_teshima palace 34.4900 134.0913 2 | 데시마 미술관|丰岛美术馆|Teshima Art Museum|豊島美術館 | 물방울 같은 미술관 | Droplet-shaped art museum
Z tm_z3 | 고토히라 | Kotohira
P tm_kotohira palace 34.1839 133.8095 3 am | 고토히라궁||Kotohira-gu Shrine|金刀比羅宮 | 긴 돌계단을 오르는 신사 · 전철 약 1시간 | Shrine up a long stone stairway, about 1 h by train
P tm_iya nature 33.8800 133.8300 4 | 이야 계곡 덩굴다리|祖谷葛藤桥|Iya Valley Vine Bridge|祖谷のかずら橋 | 덩굴로 만든 다리 | Bridge made of vines
Z tm_z4 | 쇼도시마 | Shodoshima
P tm_shodo nature 34.4720 134.2710 5 | 쇼도시마||Shodoshima|小豆島 | 드라이브로 도는 섬 · 페리 약 1시간 | Island for a scenic drive, about 1 h by ferry
P tm_angel nature 34.4776 134.1886 1 | 엔젤로드 (쇼도시마)|天使之路|Angel Road, Shodoshima|エンジェルロード | 썰물 때 열리는 모래길 | Sandbar path at low tide

C taipei tw 25.0478 121.5170 1 150 | 타이베이|台北|Taipei|台北 | 야시장과 101, 근교 지우펀 | Night markets, Taipei 101 and Jiufen
A TPE 25.0777 121.2328 40 | 타오위안공항|桃园机场|Taoyuan (TPE)|桃園空港
S tp_s1 25.0478 121.5170 | 타이베이역|台北车站|Taipei Main Station|台北駅 | 공항철도·MRT 환승 | Airport MRT and metro interchange
S tp_s2 25.0421 121.5081 | 시먼딩|西门町|Ximending|西門町 | 시먼역 · 쇼핑 거리 | Ximen Stn · shopping streets
Z tp_z1 | 신이 | Xinyi
P tp_101 night 25.0340 121.5645 1.5 eve | 타이베이 101|台北101|Taipei 101| | 전망대가 있는 초고층 빌딩 | Skyscraper with an observatory
P tp_xiangshan nature 25.0272 121.5746 1.25 eve o=A | 샹산 전망|象山|Xiangshan (Elephant Mountain)| | 계단을 올라 101과 시내를 보는 전망 | Stair climb to a view of Taipei 101
P tp_raohe food 25.0507 121.5760 1.5 night dinner | 라오허제 야시장||Raohe Night Market|饒河街夜市 | 후추빵으로 알려진 야시장 | Night market known for pepper buns
P tp_yongkang food 25.0325 121.5297 1.5 lunch | 융캉제||Yongkang Street|永康街 | 우육면·소룡포 식당이 모인 거리 | Street of beef-noodle and soup-dumpling restaurants
P tp_linjiang food 25.0298 121.5557 1 night dinner | 린장제(통화) 야시장||Linjiang Street Night Market|臨江街夜市 | 101 근처 동네 야시장 | Neighbourhood night market near Taipei 101
P tp_gongguan food 25.0133 121.5347 1 night | 공관 야시장||Gongguan Night Market|公館夜市 | 대학가 야시장 · 버블티 | University-area night market, bubble tea
P tp_dongmen food 25.0340 121.5290 1 am | 동먼 시장||Dongmen Market|東門市場 | 아침 시장과 간식 | Morning market with snacks
P tp_xinyi shop 25.0360 121.5669 2 | 신이 쇼핑구||Xinyi Shopping District|信義商圈 | 101 주변 백화점 거리 | Department stores around Taipei 101
P tp_eastdistrict shop 25.0416 121.5493 1.5 | 둥취(중샤오둔화)||East District|東區 | 브랜드 매장과 골목 상점 | Brand stores and side-street shops
P tp_songshan shop 25.0450 121.5595 1 | 송산 문창원구||Songshan Cultural and Creative Park|松山文創園區 | 옛 담배공장을 바꾼 디자인 공간 | Former tobacco factory turned design space
P tp_cks palace 25.0346 121.5218 1 | 중정기념당|中正纪念堂|Chiang Kai-shek Memorial Hall|中正紀念堂 | 위병 교대식 기념관 | Memorial with guard change
P tp_longshan palace 25.0372 121.4999 0.75 | 룽산사|龙山寺|Longshan Temple|龍山寺 | 타이베이 대표 사원 | Taipei's best-known temple
P tp_sunyatsen palace 25.0400 121.5603 0.75 | 국부기념관|国父纪念馆|Sun Yat-sen Memorial Hall|国父紀念館 | 101 전망 기념관 | Memorial with Taipei 101 views
P tp_elephant nature 25.0270 121.5710 1 | 샹산 (코끼리산) 등산로|象山步道|Elephant Mountain Trail|象山歩道 | 101 야경 명소 | Classic Taipei 101 viewpoint
P tp_dadaocheng nature 25.0566 121.5078 1 | 다다오청 부두 노을|大稻埕码头|Dadaocheng Wharf|大稲埕埠頭 | 강변 노을과 컨테이너 상점 | Riverside sunset and container stalls
P tp_huashan_nightview night 25.0338 121.5645 0.5 | 신이 101 야경|101夜景|Taipei 101 Night View|台北101夜景 | 빛나는 101 주변 야경 | Night lights around Taipei 101
P tp_jianguo food 25.0360 121.5370 0.75 | 젠궈 주말 꽃·옥 시장|建国假日花市|Jianguo Holiday Flower & Jade Market|建国假日花市 | 주말 고가 아래 시장 | Weekend market under the overpass
P tp_beef food 25.0300 121.5300 0.75 | 우육면 (타이베이 명물)|牛肉面|Taiwanese Beef Noodles|牛肉麺 | 대만 대표 국수 | Taiwan's signature noodle soup
P tp_xiaolongbao food 25.0325 121.5297 0.75 | 융캉제 소룡포·망고빙수|永康街小笼包|Yongkang Street Dumplings & Mango Ice|永康街小籠包 | 소룡포와 망고빙수 | Soup dumplings and mango shaved ice
P tp_shida food 25.0242 121.5291 1 | 스다 야시장|师大夜市|Shida Night Market|師大夜市 | 학생가 야시장 | Student-area night market
P tp_rainbow nature 25.0425 121.5075 0.25 | 시먼딩 무지개 횡단보도|西门町彩虹|Ximending Rainbow Crossing|西門町レインボー | 포토 스폿 | Photo spot
P tp_dinghao shop 25.0417 121.5437 1 | 중샤오푸싱 백화점 거리|忠孝复兴|Zhongxiao Fuxing Shopping|忠孝復興 | 백화점·골목 숍 | Department stores and lanes
P taipei_lin_family_garden palace 25.0103 121.4556 1 | 린자 화원|林本源园邸|Lin Family Garden|林本源園邸 | 반차오의 청나라 때 정원 | Qing-era garden in Banqiao
P taipei_daan_forest_park nature 25.0297 121.5361 1 | 다안 삼림공원|大安森林公园|Daan Forest Park|大安森林公園 | 도심 속 넓은 숲 공원 | Large forest park in the city
Z tp_z2 | 스린 | Shilin
P tp_shilin food 25.0880 121.5241 1.5 night dinner o=N | 스린 야시장|士林夜市|Shilin Night Market| | 타이베이에서 손꼽히는 큰 야시장 | One of Taipei's biggest night markets
P tp_palace palace 25.1024 121.5485 2.5 | 국립고궁박물원|故宫博物院|National Palace Museum| | 중국 황실 유물을 모은 박물관 | Museum of Chinese imperial collections
P tp_maokong nature 24.9686 121.5880 2 | 마오쿵 곤돌라|猫空缆车|Maokong Gondola|猫空ゴンドラ | 차밭 언덕 곤돌라 | Gondola up to tea hills
P tp_beitou fun 25.1366 121.5072 2 | 베이터우 온천|北投温泉|Beitou Hot Springs|北投温泉 | 도심 온천 마을 | Hot spring district in the city
P tp_yangmingshan nature 25.1775 121.5475 3 | 양명산 국가공원|阳明山|Yangmingshan National Park|陽明山 | 화산 지형 산 공원 | Volcanic mountain park
P tp_zoo fun 24.9975 121.5786 3 | 타이베이 동물원|台北市立动物园|Taipei Zoo|台北市立動物園 | 판다가 있는 동물원 | Zoo with pandas
P tp_guandu palace 25.1179 121.4651 0.5 | 관두궁|关渡宫|Guandu Temple|関渡宮 | 강가 큰 사원 | Large riverside temple
P taipei_martyrs_shrine palace 25.0805 121.5328 .75 | 충렬사|国民革命忠烈祠|Martyrs' Shrine|国民革命忠烈祠 | 매시 교대식이 열리는 사당 | Shrine with an hourly guard change
P taipei_taipei_fine_arts palace 25.0725 121.5247 1.5 o=9.5-17.5 x=1 | 타이베이 시립미술관|台北市立美术馆|Taipei Fine Arts Museum|台北市立美術館 | 현대미술을 보는 하얀 건물 | Modern art in a striking white building
P taipei_dalongdong_baoan_temple palace 25.0732 121.5156 .75 | 바오안궁|大龙峒保安宫|Dalongdong Baoan Temple|大龍峒保安宮 | 화려한 채색의 도교 사원 | Richly painted folk temple
P taipei_taipei_confucius_temple palace 25.0729 121.5166 .5 | 타이베이 공자묘|台北孔子庙|Taipei Confucius Temple|台北孔子廟 | 바오안궁 옆 공자 사당 | Confucius temple next to Baoan Temple
Z tp_z3 | 시먼딩 | Ximending
P tp_ximen shop 25.0421 121.5081 1.5 eve | 시먼딩|西门町|Ximending| | 젊은 층이 모이는 쇼핑 거리 | Youthful shopping district
P tp_ningxia food 25.0562 121.5152 1.5 night dinner | 닝샤 야시장||Ningxia Night Market|寧夏夜市 | 대만 길거리 음식이 모인 야시장 | Night market packed with Taiwanese street food
P tp_dihua food 25.0560 121.5100 1 | 디화제||Dihua Street|迪化街 | 건어물·차·한약재 옛 거리 | Old street of dried goods, tea and herbs
P tp_huashan shop 25.0440 121.5290 1 | 화산1914 문창원구||Huashan 1914 Creative Park|華山1914文化創意產業園區 | 옛 양조장을 바꾼 디자인 상점·전시 공간 | Former winery turned design shops and galleries
P tp_ximen_redhouse palace 25.0421 121.5063 0.5 | 시먼홍러우|西门红楼|Red House Ximending|西門紅楼 | 붉은 벽돌 문화 공간 | Red-brick culture house
P tp_bopiliao palace 25.0369 121.5016 0.5 | 보피랴오 옛 거리|剥皮寮|Bopiliao Historic Block|剝皮寮 | 청나라 시대 거리 | Qing-era street
P taipei_national_taiwan_museum palace 25.0428 121.5150 1 | 국립타이완박물관|国立台湾博物馆|National Taiwan Museum|国立台湾博物館 | 228공원 안의 가장 오래된 박물관 | Taiwan's oldest museum, in 228 Peace Park
P taipei_xingtian_temple palace 25.0631 121.5338 .5 | 싱톈궁|行天宫|Xingtian Temple|行天宮 | 관우를 모신 참배객 많은 사원 | Busy temple dedicated to Guan Yu
Z tp_z4 | 단수이 | Tamsui
P tp_tamsui nature 25.1689 121.4400 2 eve o=A | 단수이|淡水|Tamsui| | 강변 일몰로 알려진 MRT 종점 | River-mouth sunsets at the end of the MRT
P tp_fishermans nature 25.1836 121.4083 1 | 단수이 위런마터우 (어인부두)|渔人码头|Tamsui Fisherman's Wharf|淡水漁人碼頭 | 연인교 노을 | Lover's Bridge at sunset
P tp_fortsantodomingo palace 25.1750 121.4330 0.75 | 홍마오청 (산토도밍고 요새)|红毛城|Fort San Domingo|紅毛城 | 붉은 옛 요새 | Red colonial fort
Z tp_z5 | 근교 북동부 | Northeast coast
P tp_jiufen palace 25.1092 121.8443 3 eve o=A | 지우펀|九份|Jiufen| | 홍등이 걸린 산비탈 옛 거리 · 버스 약 1시간 | Hillside old street with red lanterns, about 1 h by bus
P tp_shifen fun 25.0413 121.7754 1.5 | 스펀|十分|Shifen| | 기찻길에서 천등을 날리는 마을 | Village where sky lanterns are released on the tracks
P tp_yehliu nature 25.2063 121.6905 1.5 am | 예류 지질공원|野柳地质公园|Yehliu Geopark| | 바닷가 기암괴석 공원 | Seaside park of unusual rock formations
P tp_shifen_falls nature 25.0490 121.7873 1 | 스펀 폭포|十分瀑布|Shifen Waterfall|十分瀑布 | 대만판 나이아가라 | Wide curtain waterfall
P tp_houtong nature 25.0868 121.8269 1 | 허우통 고양이 마을|猴硐猫村|Houtong Cat Village|猴硐猫村 | 고양이가 많은 옛 탄광 마을 | Old mining village full of cats
P tp_pingxi fun 25.0258 121.7386 1 | 핑시 천등 날리기|平溪天灯|Pingxi Sky Lanterns|平渓ランタン | 소원 천등 | Wish lanterns
P tp_keelung food 25.1290 121.7440 1.5 | 지룽 먀오커우 야시장|基隆庙口夜市|Keelung Miaokou Night Market|基隆廟口夜市 | 항구 해산물 야시장 | Harbour seafood night market
P tp_jinguashi palace 25.1074 121.8577 1.5 | 진과스 황금박물관|金瓜石黄金博物馆|Jinguashi Gold Museum|金瓜石黄金博物館 | 금광 마을 박물관 | Gold-mining town museum
P taipei_wulai_hot_spring nature 24.8640 121.5513 4 | 우라이 온천마을|乌来温泉|Wulai Hot Spring Village|烏来温泉 | 폭포와 꼬마열차가 있는 온천 마을 | Hot spring village with a waterfall and mini train
P taipei_yingge_ceramics_museum palace 24.9493 121.3520 1.5 | 잉거 도자기 박물관|莺歌陶瓷博物馆|Yingge Ceramics Museum|鶯歌陶瓷博物館 | 도자기 마을 잉거의 박물관 | Museum in the pottery town of Yingge
P taipei_sanxia_old_street shop 24.9330 121.3694 1.5 | 싼샤 옛 거리|三峡老街|Sanxia Old Street|三峡老街 | 붉은 벽돌 상점가와 쇠뿔빵 | Red-brick arcades and horn croissants

C kaohsiung tw 22.6273 120.3014 1 180 | 가오슝|高雄|Kaohsiung|高雄 | 항구 예술 거리와 야시장 | Harbour art district and night markets
A KHH 22.5771 120.3500 20 | 가오슝공항|高雄机场|Kaohsiung (KHH)|高雄空港
S kh_s1 22.6316 120.3019 | 메이리다오역|美丽岛站|Formosa Boulevard|美麗島駅 | MRT 환승역 · 야시장 도보 | MRT interchange · walk to the night market
Z kh_z1 | 시내 | City centre
P kh_dome palace 22.6316 120.3019 0.5 | 메이리다오역 빛의 돔|美丽岛站 光之穹顶|Dome of Light, Formosa Blvd Stn| | 역 안의 대형 스테인드글라스 천장 | Huge stained-glass ceiling inside the station
P kh_liuhe food 22.6320 120.2990 1.25 night dinner o=N | 리우허 야시장|六合夜市|Liuhe Night Market| | 메이리다오역 옆 야시장 | Night market beside Formosa Blvd Stn
P kh_ruifeng food 22.6662 120.2994 1 | 루이펑 야시장|瑞丰夜市|Ruifeng Night Market|瑞豊夜市 | 현지인 많은 야시장 | Night market popular with locals
P kh_foguang palace 22.7560 120.4430 2 | 불광산 불타기념관|佛光山佛陀纪念馆|Fo Guang Shan Buddha Museum|佛光山仏陀記念館 | 큰 불상과 사원 단지 | Giant Buddha and temple complex
P kh_shinkuchan shop 22.6228 120.3026 1 | 신굴강 상권|新堀江商圈|Shinkuchan Shopping District|新堀江 | 젊은 쇼핑 거리 | Youth shopping street
P kh_pier2_art palace 22.6203 120.2783 1 | 보얼예술특구 창고 거리|驳二艺术特区|Pier-2 Art Center|駁二芸術特区 | 창고 예술 거리 | Warehouse art district
P kh_cultural palace 22.6567 120.2881 1 | 가오슝 시립미술관|高雄市立美术馆|Kaohsiung Museum of Fine Arts|高雄市立美術館 | 호숫가 미술관 공원 | Lakeside art museum
P kh_shoushan nature 22.6420 120.2656 1 | 서우산 원숭이 산|寿山|Shoushan|寿山 | 원숭이와 항구 전망 | Monkeys and harbour views
P kh_papaya food 22.6323 120.2998 0.5 | 파파야 우유·가오슝 간식|木瓜牛奶|Papaya Milk|パパイヤミルク | 가오슝 명물 음료 | Kaohsiung's signature drink
Z kh_z2 | 항구 | Harbour
P kh_pier2 shop 22.6200 120.2817 1.5 | 보얼예술특구|驳二艺术特区|Pier-2 Art Center| | 창고를 고친 예술 거리 | Art district in converted warehouses
P kh_love night 22.6260 120.2880 1 eve o=A | 아이허(러브 리버)|爱河|Love River| | 저녁 산책하기 좋은 강변 | Riverside for an evening stroll
P kh_dream shop 22.5950 120.3070 1.5 | 드림몰|梦时代|Dream Mall|夢時代 | 관람차가 있는 대형 쇼핑몰 | Large mall with a Ferris wheel
P kh_british palace 22.6185 120.2660 0.75 | 옛 영국 영사관|打狗英国领事馆|Former British Consulate at Takow|打狗英国領事館 | 바다 보이는 붉은 벽돌 건물 | Red-brick consulate with sea views
P kh_music palace 22.6184 120.2921 0.5 | 가오슝 뮤직센터|高雄流行音乐中心|Kaohsiung Music Center|高雄流行音楽センター | 항구 공연장 건축 | Harbour music venue
P kh_sizihwan nature 22.6276 120.2618 1 | 시쯔완 노을|西子湾|Sizihwan Sunset|西子湾 | 바다 노을 명소 | Sunset by the sea
Z kh_z3 | 치진섬 | Cijin
P kh_cijin nature 22.6130 120.2670 2.5 | 치진섬|旗津|Cijin Island| | 페리 약 10분 · 해변과 해산물 거리 | 10 min by ferry to a beach and seafood street
P kh_seafood food 22.6140 120.2690 1 | 치진 해산물 거리|旗津海产街|Cijin Seafood Street|旗津海産街 | 섬 해산물 식당가 | Island seafood street
P kh_cijin_lighthouse palace 22.6142 120.2672 0.5 | 치진 등대·포대|旗津灯塔|Cihou Lighthouse & Fort|旗後灯台 | 항구 입구 등대 | Lighthouse at the harbour mouth
Z kh_z4 | 연지담 | Lotus Pond
P kh_lotus palace 22.6818 120.2939 1.5 | 연지담 용호탑|莲池潭 龙虎塔|Dragon & Tiger Pagodas, Lotus Pond| | 호수 위 용과 호랑이 탑 | Dragon and tiger pagodas on the lake
P kh_sanfeng palace 22.6358 120.2942 0.5 | 삼봉궁|三凤宫|Sanfeng Temple|三鳳宮 | 화려한 도교 사원 | Ornate Taoist temple

C taichung tw 24.1477 120.6736 0 170 | 타이중|台中|Taichung|台中 | 야시장과 무지개마을, 습지 노을 | Night market, Rainbow Village and wetland sunsets
A RMQ 24.2647 120.6210 40 | 타이중공항|台中机场|Taichung (RMQ)|台中空港
S tc_s1 24.1370 120.6850 | 타이중역|台中站|Taichung Station|台中駅 | 타이중역 · 시내 버스·택시 | Taichung Stn · buses and taxis
Z tc_z1 | 시내 | City centre
P tc_miyahara cafe 24.1378 120.6835 0.75 | 궁원안과|宫原眼科|Miyahara| | 옛 안과 건물을 고친 디저트 가게 | Dessert shop in a restored eye-clinic building
P tc_museum palace 24.1410 120.6630 1.5 | 국립대만미술관|国立台湾美术馆|National Taiwan Museum of Fine Arts| | 시내의 큰 미술관 | Major art museum in the city
P tc_yizhong food 24.1498 120.6852 1 | 이중가 야시장|一中街|Yizhong Street Night Market|一中街 | 학생가 야시장 | Student-area night market
P tc_opera palace 24.1629 120.6405 0.75 | 국립타이중가극원|台中国家歌剧院|National Taichung Theater|台中国家歌劇院 | 곡선 동굴 같은 건축 | Curved cave-like architecture
P tc_fantasy nature 24.1450 120.6631 0.5 | 심계신촌|审计新村|Shen Ji New Village|審計新村 | 옛 관사 골목 공방·카페 | Old quarters turned craft lanes
P tc_sun food 24.1380 120.6830 0.5 | 태양병 거리|太阳饼街|Sun Cake Street|太陽餅 | 타이중 명물 태양병 | Taichung's famous sun cakes
P tc_fengchia_food food 24.1750 120.6460 1 | 펑자 야시장 길거리 음식|逢甲夜市小吃|Fengchia Street Food|逢甲夜市グルメ | 대왕 오징어·두부 | Giant squid and stinky tofu
P tc_park nature 24.1441 120.6841 0.5 | 타이중 공원|台中公园|Taichung Park|台中公園 | 호숫가 정자 공원 | Lake pavilion park
P tc_bubbletea food 24.1498 120.6643 0.5 | 버블티 원조 도시|珍珠奶茶发源地|Birthplace of Bubble Tea|タピオカミルクティー発祥 | 버블티 발상지 찻집 | Original bubble tea houses
P tc_cultural palace 24.1380 120.6650 1 | 타이중 문화창의산업원구|台中文创园区|Taichung Cultural & Creative Park|台中文創園区 | 옛 양조장 문화 공간 | Old brewery arts park
P tc_artstreet shop 24.1448 120.6648 1 | 근명 예술 거리 (진밍이제)|勤美诚品绿园道|Calligraphy Greenway|草悟道 | 녹지 길 쇼핑 | Greenway shopping
P tc_dongfeng nature 24.2500 120.7200 2 | 둥펑 자전거길|东丰自行车道|Dongfeng Bikeway|東豊自転車道 | 옛 철길 자전거길 | Old railway bike path
Z tc_z2 | 펑자 | Fengjia
P tc_fengjia food 24.1790 120.6465 1.5 night dinner o=N | 펑자 야시장|逢甲夜市|Fengjia Night Market| | 타이중의 대표 야시장 | Taichung's best-known night market
Z tc_z3 | 남둔 | Nantun
P tc_rainbow palace 24.1335 120.6100 0.75 | 무지개마을|彩虹眷村|Rainbow Village| | 알록달록한 벽화 마을 | Small village of colourful murals
Z tc_z4 | 근교 | Day trips
P tc_gaomei nature 24.3120 120.5490 2 eve o=A | 가오메이 습지|高美湿地|Gaomei Wetlands| | 풍차와 노을로 알려진 갯벌 | Tidal flats known for windmills and sunsets
P tc_sunmoon nature 23.8650 120.9160 4 | 일월담|日月潭|Sun Moon Lake| | 산속 큰 호수 · 차·버스 1~2시간 | Mountain lake, 1–2 h by car or bus
P tc_lavender nature 24.20354 120.80899 1 | 신사 꽃바다|新社花海|Xinshe Flower Sea|新社花海 | 가을 꽃 축제 들판 | Autumn flower fields
P tc_sunmoon_boat fun 23.8669 120.9149 1 | 일월담 유람선|日月潭游艇|Sun Moon Lake Boat|日月潭遊覧船 | 호수 선착장 순환 | Lake pier boat loop
P tc_lukang palace 24.0563 120.4326 2 | 루강 옛 거리|鹿港老街|Lukang Old Street|鹿港老街 | 옛 항구 마을 · 사원 | Old port town and temples

C hongkong hk 22.2988 114.1722 1 220 | 홍콩|香港|Hong Kong|香港 | 야경과 피크, 야시장 | Harbour lights, the Peak and night markets
A HKG 22.3080 113.9185 30 | 홍콩공항|香港机场|Hong Kong (HKG)|香港空港
S hk_s1 22.2988 114.1722 | 침사추이|尖沙咀|Tsim Sha Tsui|尖沙咀 | MTR 침사추이역 · 야경 도보 | MTR Tsim Sha Tsui · harbour view on foot
S hk_s2 22.2819 114.1580 | 센트럴|中环|Central|セントラル | 공항철도 홍콩역 | Airport Express Hong Kong Stn
Z hk_z1 | 침사추이 | Tsim Sha Tsui
P hk_avenue night 22.2930 114.1740 1 night o=A | 스타의 거리|星光大道|Avenue of Stars| | 빅토리아 항구 야경을 보는 산책로 | Promenade for the harbour skyline and night view
P hk_ferry fun 22.2937 114.1687 0.5 o=6.5-23.5 | 스타페리|天星小轮|Star Ferry| | 침사추이와 센트럴을 잇는 배 · 약 10분 | Ferry between Tsim Sha Tsui and Central, about 10 min
P hk_knutsford food 22.3010 114.1731 1 eve dinner | 너츠포드 테라스||Knutsford Terrace|諾士佛臺 | 침사추이 식당·바 골목 | Tsim Sha Tsui terrace of restaurants and bars
P hk_harbourcity shop 22.2970 114.1684 2 | 하버시티||Harbour City|海港城 | 침사추이 바닷가 대형 쇼핑몰 | Huge harbourfront mall in Tsim Sha Tsui
P hk_symphony night 22.2878 114.1736 0.5 | 빅토리아 하버 야경|维港夜景|Victoria Harbour night view|ビクトリア・ハーバーの夜景 | 항구 건너 빌딩 불빛을 보는 자리 | Skyline lights across the harbour
P hk_m_plus palace 22.3020 114.1600 1.5 o=10-18 x=1 | M+ 박물관|M+博物馆|M+ Museum|M+ | 시각 문화 박물관 | Museum of visual culture
P hk_skyline nature 22.3033 114.1604 1 | 스카이 100 전망대|天际100|Sky100 Observation Deck|スカイ100 | ICC 100층 전망대 | 100th-floor observatory
P hk_kowloonpark nature 22.3005 114.1701 0.75 | 구룡 공원|九龙公园|Kowloon Park|九龍公園 | 도심 공원 | City park
P hk_nathan shop 22.2966 114.1723 1 | 네이선 로드|弥敦道|Nathan Road|ネイザン・ロード | 간판 가득한 쇼핑 거리 | Neon shopping road
P hongkong_west_kowloon_cultural nature 22.3010 114.1550 1.5 eve | 서구룡 문화지구|西九文化区|West Kowloon Cultural District|西九龍文化区 | 항구 노을을 보는 잔디 공원 | Harborside lawns with sunset views
P hongkong_hong_kong_palace palace 22.3021 114.1556 2 | 홍콩 고궁박물관|香港故宫文化博物馆|Hong Kong Palace Museum|香港故宮文化博物館 | 베이징 고궁 유물을 보는 박물관 | Treasures from Beijing's Palace Museum
P hongkong_hong_kong_museum palace 22.3019 114.1774 1.5 | 홍콩 역사박물관|香港历史博物馆|Hong Kong Museum of History|香港歴史博物館 | 홍콩의 옛 거리와 역사 전시 | Hong Kong's history and old streets
P hongkong_hong_kong_museum_2 palace 22.2935 114.1720 1.5 | 홍콩 예술관|香港艺术馆|Hong Kong Museum of Art|香港芸術館 | 침사추이 바닷가의 미술관 | Waterfront art museum in Tsim Sha Tsui
Z hk_z2 | 센트럴 | Central
P hk_peak night 22.2713 114.1500 2 eve | 피크트램·빅토리아 피크|山顶缆车·太平山顶|Peak Tram & Victoria Peak| | 트램으로 올라 보는 홍콩 전경 | Tram ride up to the classic Hong Kong view
P hk_central shop 22.2836 114.1548 1.25 | 센트럴|中环|Central| | 홍콩섬 중심가 · 언덕 골목 | Hong Kong Island's core with hillside lanes
P hk_graham food 22.2832 114.1538 0.75 am | 그레이엄 스트리트 시장||Graham Street Market|嘉咸街街市 | 센트럴의 오래된 노천 시장 | Old open-air market in Central
P hk_soho food 22.2823 114.1529 1.5 eve dinner | 소호·할리우드 로드||SoHo & Hollywood Road|蘇豪 | 언덕 골목의 식당가 | Hillside lanes of restaurants
P hk_dried shop 22.2879 114.1477 1 | 성완 건어물 거리||Sheung Wan Dried Seafood Street|上環海味街 | 건어물·약재 가게 거리 | Street of dried seafood and herbal shops
P hk_causeway shop 22.2794 114.1829 2 | 코즈웨이베이||Causeway Bay|銅鑼灣 | 백화점과 쇼핑몰이 모인 번화가 | Busy district of department stores and malls
P hk_manmo palace 22.2840 114.1501 0.5 | 만모 사원|文武庙|Man Mo Temple|文武廟 | 나선형 향 사원 | Temple of spiral incense
P hk_escalator fun 22.2799 114.1508 0.5 | 미드레벨 에스컬레이터|半山扶手电梯|Mid-Levels Escalator|ミッドレベル・エスカレーター | 세계 최장 옥외 에스컬레이터 | World's longest outdoor escalator
P hk_taikwun palace 22.2812 114.1540 1 | 타이퀀|大馆|Tai Kwun|大館 | 옛 경찰서 문화 공간 | Former police station arts hub
P hk_repulse nature 22.2381 114.1963 1 | 리펄스 베이|浅水湾|Repulse Bay|レパルスベイ | 초승달 모양 해변 | Crescent beach
P hk_stanley shop 22.2183 114.2125 1.5 | 스탠리 마켓|赤柱市集|Stanley Market|スタンレー・マーケット | 바닷가 시장 | Seaside market
P hk_oceanpark fun 22.2348 114.1708 5 | 오션파크|海洋公园|Ocean Park|オーシャンパーク | 바다 테마파크 | Marine theme park
P hk_dimsum food 22.2847 114.1580 1 | 홍콩 딤섬 (얌차)|港式饮茶|Hong Kong Dim Sum|飲茶 | 아침 딤섬 문화 | Morning dim sum culture
P hk_eggwaffle food 22.2794 114.1829 0.5 | 에그와플·밀크티|鸡蛋仔奶茶|Egg Waffles & Milk Tea|鶏蛋仔とミルクティー | 홍콩 길거리 간식 | Street snacks
P hk_tram fun 22.2845 114.1558 1 | 홍콩 트램 (딩딩)|叮叮电车|Hong Kong Tramways|香港トラム | 2층 전차 | Double-decker trams
P hk_pmq shop 22.2833 114.1518 1 | PMQ (원창)|元创方|PMQ|PMQ | 옛 경찰 숙소 디자인 숍 | Design shops in former police quarters
P hk_dragonback nature 22.2393 114.2420 3 | 드래곤스 백 트레일|龙脊|Dragon's Back Trail|ドラゴンズバック | 바다 능선 하이킹 | Ridge hike above the sea
P hk_lankwaifong night 22.2807 114.1556 1 | 란콰이퐁|兰桂坊|Lan Kwai Fong|蘭桂坊 | 바 거리 | Bar district
P hongkong_lamma_island nature 22.2095 114.1497 4 | 라마섬|南丫岛|Lamma Island|ラマ島 | 해산물 마을을 잇는 섬 산책길 | Island walk between seafood villages
P hongkong_hong_kong_park nature 22.2775 114.1617 1 | 홍콩 공원|香港公园|Hong Kong Park|香港公園 | 새 온실과 다기 박물관이 있는 공원 | Park with an aviary and teaware museum
P hongkong_central_market shop 22.2838 114.1554 1 | 센트럴 마켓|中环街市|Central Market|中環街市 | 1930년대 시장을 고친 상점가 | Restored 1930s market hall
P hongkong_aberdeen nature 22.2478 114.1517 1.5 | 애버딘|香港仔|Aberdeen|アバディーン | 삼판선을 타는 어항 | Fishing harbor with sampan rides
P hongkong_shek_o_beach nature 22.2306 114.2519 2 | 섹오 해변|石澳|Shek O Beach|石澳ビーチ | 드래곤스 백과 이어지는 해변 마을 | Beach village near Dragon's Back
Z hk_z3 | 몽콕 | Mong Kok
P hk_mongkok shop 22.3193 114.1708 1.5 night o=N | 몽콕 야시장|旺角夜市|Mong Kok Night Markets| | 거리 음식과 노점이 모인 야시장 | Night markets with stalls and street food
P hk_temple food 22.3064 114.1700 1.5 night dinner | 템플 스트리트 야시장||Temple Street Night Market|廟街夜市 | 노점과 해산물 대排档이 있는 야시장 | Night market with stalls and open-air seafood
P hk_leiyuemun food 22.2850 114.2385 1.5 dinner | 레이유문 해산물 거리||Lei Yue Mun Seafood Bazaar|鯉魚門 | 직접 고른 해산물을 요리해 주는 어촌 | Fishing village where seafood is cooked to order
P hk_mkfood food 22.3191 114.1712 1 eve | 몽콕 길거리 음식 거리||Mong Kok street food|旺角小食 | 어묵·와플 등 노점 간식 | Stalls of fish balls, egg waffles and snacks
P hk_wongtaisin palace 22.3428 114.1936 0.75 o=7.5-16.5 | 웡타이신 사원|黄大仙祠|Wong Tai Sin Temple|黄大仙祠 | 소원 비는 도교 사원 | Taoist wishing temple
P hk_chilin palace 22.3401 114.2043 1 | 치린 수도원·난리안 가든|志莲净苑南莲园池|Chi Lin Nunnery & Nan Lian Garden|志蓮浄苑 | 목조 사원과 정원 | Wooden temple and garden
P hk_ladies shop 22.3177 114.1709 1 | 레이디스 마켓|女人街|Ladies' Market|女人街 | 몽콕 노점 거리 | Street market in Mong Kok
P hk_flower nature 22.3250 114.1714 0.5 | 꽃시장·새 공원|花墟雀鸟花园|Flower Market & Bird Garden|フラワーマーケット | 꽃 거리와 새 정원 | Flower street and bird garden
P hk_sneaker shop 22.3191 114.1712 1 | 스니커즈 거리 (파윤가)|波鞋街|Sneakers Street|スニーカー・ストリート | 운동화 가게 거리 | Street of sneaker shops
P hongkong_sai_kung nature 22.3814 114.2733 3 | 사이쿵|西贡|Sai Kung|西貢 | 해산물 거리와 섬으로 가는 배 | Seafood promenade and island boats
P hongkong_ten_thousand_buddhas palace 22.3875 114.1847 1 | 만불사|万佛寺|Ten Thousand Buddhas Monastery|万仏寺 | 금빛 불상이 늘어선 계단길 | Stairway lined with golden Buddhas
Z hk_z4 | 란타우 | Lantau
P hk_ngongping palace 22.2540 113.9050 3.5 | 옹핑 케이블카·빅부다|昂坪360·天坛大佛|Ngong Ping 360 & Big Buddha| | 케이블카로 가는 큰 불상 · 공항 가까움 | Cable car to the giant Buddha, near the airport
P hk_taio food 22.2542 113.8636 2 | 타이오 어촌||Tai O Fishing Village|大澳 | 수상가옥과 건어물 어촌 | Stilt-house fishing village with dried seafood
P hk_citygate shop 22.2895 113.9415 2 | 시티게이트 아울렛||Citygate Outlets|東薈城名店倉 | 공항 가까운 퉁청 아울렛 | Outlet mall in Tung Chung near the airport
P hk_disney fun 22.3131 114.0410 6 | 홍콩 디즈니랜드|香港迪士尼乐园|Hong Kong Disneyland|香港ディズニーランド | 테마파크 | Theme park
P hk_bigbuddha palace 22.2540 113.9050 1 | 천단대불|天坛大佛|Tian Tan Buddha|天壇大仏 | 거대 청동 좌불 | Giant bronze Buddha
P hk_cheungchau nature 22.2096 114.0296 4 | 청차우섬|长洲|Cheung Chau|長洲島 | 배로 가는 어촌 섬 | Fishing island by ferry
P hongkong_lantau_peak nature 22.2498 113.9213 5 am | 란타우 피크|凤凰山|Lantau Peak|鳳凰山 | 해돋이 산행으로 이름난 봉우리 | Peak famous for sunrise hikes
P hongkong_hong_kong_wetland nature 22.4687 114.0051 2 | 홍콩 습지공원|香港湿地公园|Hong Kong Wetland Park|香港湿地公園 | 철새와 맹그로브를 보는 공원 | Mangroves and migratory birds

C macau mo 22.1937 113.5439 0 210 | 마카오|澳门|Macau|マカオ | 옛 광장과 리조트 거리 | Old squares and resort boulevards
A MFM 22.1496 113.5916 15 | 마카오공항|澳门机场|Macau (MFM)|マカオ空港
S mc_s1 22.1900 113.5420 | 마카오 반도|澳门半岛|Macau Peninsula|マカオ半島 | 구시가지 도보 | Old town on foot
S mc_s2 22.1450 113.5620 | 코타이|路氹|Cotai|コタイ | 리조트 · 무료 셔틀 | Resorts · free shuttles
Z mc_z1 | 구시가지 | Old town
P mc_senado palace 22.1936 113.5399 0.75 o=A | 세나도 광장|议事亭前地|Senado Square| | 물결무늬 바닥의 옛 광장 | Old square with wave-pattern paving
P mc_stpaul palace 22.1975 113.5409 0.75 am o=0-24 | 성 바울 성당 유적|大三巴牌坊|Ruins of St. Paul's| | 계단 위에 남은 성당 정면 | Church façade standing atop a stairway
P mc_rua shop 22.1960 113.5410 0.75 | 육포·에그타르트 골목|手信街|Rua do Cunha & Snack Street|手信街 | 육포·쿠키 기념품 거리 | Jerky and cookie souvenir lanes
P mc_monte palace 22.1980 113.5420 0.75 | 몬테 요새|大炮台|Monte Fort|モンテの砦 | 성 바울 성당 위 요새 · 박물관 | Fort above St Paul's with a museum
P mc_redmarket food 22.2054 113.5448 0.75 | 마카오 레드마켓|红街市|Red Market|紅街市 | 현지 재래시장 | Local wet market
P mc_lou palace 22.1942 113.5412 0.5 | 노가옥|卢家大屋|Lou Kau Mansion|盧家大屋 | 중국·포르투갈 혼합 저택 | Chinese-Portuguese mansion
P mc_guia palace 22.1965 113.5497 0.75 | 기아 요새·등대|东望洋炮台|Guia Fortress & Lighthouse|ギア要塞 | 언덕 위 등대 | Hilltop lighthouse
P mc_porkchop food 22.1550 113.5560 0.5 | 쭈빠빠오 (포크촙 번)|猪扒包|Pork Chop Bun|ポークチョップバーガー | 마카오 명물 빵 | Macau pork chop bun
P mc_stdominic palace 22.1948 113.5404 0.5 | 성 도미니크 성당|玫瑰堂|St Dominic's Church|聖ドミニコ教会 | 노란 바로크 성당 | Yellow baroque church
P mc_almonds food 22.1938 113.5400 0.5 | 아몬드 쿠키·육포 맛보기|杏仁饼|Almond Cookies & Jerky Tasting|アーモンドクッキー | 기념품 시식 | Souvenir tasting
Z mc_z2 | 타이파 | Taipa
P mc_taipa food 22.1530 113.5570 1.25 | 타이파 빌리지|氹仔旧城区|Taipa Village| | 에그타르트와 식당이 있는 옛 골목 | Old lanes with egg tarts and eateries
P mc_lordstow food 22.1164 113.5513 0.5 | 콜로안 빌리지 에그타르트|路环蛋挞|Coloane Village Egg Tarts|コロアン・エッグタルト | 원조 포르투갈식 에그타르트 | Original Portuguese egg tarts
P mc_houses palace 22.1539 113.5597 0.5 | 타이파 주택 박물관|龙环葡韵|Taipa Houses Museum|タイパ・ハウス博物館 | 민트색 포르투갈 주택 | Mint-green Portuguese houses
Z mc_z3 | 코타이 | Cotai
P mc_cotai fun 22.1470 113.5590 2 night o=A | 코타이 리조트|路氹金光大道|Cotai Strip| | 대형 리조트와 공연이 모인 거리 | Boulevard of large resorts and shows
P mc_cotai_show night 22.1481 113.5714 1 | 코타이 분수·조명 쇼|路氹灯光秀|Cotai Light & Fountain Shows|コタイ・ショー | 리조트 분수 쇼 | Resort fountain shows
P mc_venetian shop 22.1467 113.5602 2 | 베네시안 마카오 쇼핑몰|威尼斯人购物中心|The Venetian Macao Shoppes|ベネチアン・マカオ | 운하 곤돌라 쇼핑몰 | Mall with canal gondolas
P mc_gallaxy fun 22.1474 113.5546 2 | 갤럭시 마카오|银河澳门|Galaxy Macau|ギャラクシー・マカオ | 리조트·파도 수영장 | Resort with wave pool
Z mc_z4 | 남쪽 | South
P mc_tower night 22.1797 113.5367 1.25 eve | 마카오 타워|澳门旅游塔|Macau Tower| | 전망대가 있는 타워 | Tower with an observation deck
P mc_ama palace 22.1861 113.5313 0.5 | 아마 사원|妈阁庙|A-Ma Temple|媽閣廟 | 마카오 이름의 유래가 된 사원 | Temple that gave Macau its name
P mc_hacsa nature 22.1183 113.5693 1 | 학사 해변|黑沙海滩|Hac Sa Beach|黒沙海灘 | 검은 모래 해변 | Black-sand beach
P mc_bungee fun 22.1798 113.5368 0.5 | 마카오 타워 번지점프|澳门塔笨猪跳|Macau Tower Bungee|マカオタワー・バンジー | 233m 번지점프 | 233m bungee jump

C shanghai cn 31.2304 121.4737 1 120 | 상하이|上海|Shanghai|上海 | 와이탄 야경과 옛 정원 | The Bund at night and a classical garden
A PVG 31.1443 121.8083 50 | 푸둥공항|浦东机场|Pudong (PVG)|浦東空港
S sh_s1 31.2352 121.4790 | 난징둥루|南京东路|East Nanjing Road|南京東路 | 지하철 난징둥루역 · 와이탄 도보 | Metro East Nanjing Rd · walk to the Bund
Z sh_z1 | 와이탄 | The Bund
P sh_bund night 31.2400 121.4900 1.25 night o=A | 와이탄|外滩|The Bund| | 강 건너 고층 빌딩을 보는 강변 | Riverside facing the skyline across the water
P sh_nanjing shop 31.2352 121.4790 1.25 | 난징루|南京路步行街|Nanjing Road| | 와이탄으로 이어지는 보행자 쇼핑 거리 | Pedestrian shopping street leading to the Bund
P sh_xintiandi shop 31.2219 121.4704 1 | 신톈디|新天地|Xintiandi|新天地 | 석고문 골목 쇼핑·식당가 | Shikumen lanes of shops and restaurants
P sh_tianzifang shop 31.2103 121.4641 1 | 톈쯔팡|田子坊|Tianzifang|田子坊 | 좁은 골목 공방·카페 | Narrow lanes of craft shops and cafés
P sh_frenchcon nature 31.2080 121.4346 1.5 | 우캉루 (옛 프랑스 조계)|武康路|Wukang Road (Former French Concession)|武康路 | 플라타너스 옛 양관 거리 | Plane-tree street of old villas
P sh_museum palace 31.2302 121.4710 1.5 | 상하이 박물관|上海博物馆|Shanghai Museum|上海博物館 | 중국 고대 미술 박물관 | Museum of ancient Chinese art
P sh_nanjing_food food 31.2350 121.4780 1 | 난징루 길거리 음식|南京路小吃|Nanjing Road Snacks|南京路グルメ | 생지엔·고기 월병 | Pan-fried buns and pastries
P sh_jingan palace 31.2253 121.4422 0.5 | 징안사|静安寺|Jing'an Temple|静安寺 | 도심 속 황금 사원 | Golden temple downtown
P sh_bundnight night 31.2353 121.4876 1 | 와이탄 야경 (푸둥 쪽 전망)|外滩夜景|The Bund Night View|外灘夜景 | 강 건너 마천루 야경 | Skyline across the river at night
P sh_disney fun 31.1463 121.6563 6 | 상하이 디즈니랜드|上海迪士尼乐园|Shanghai Disneyland|上海ディズニーランド | 테마파크 | Theme park
P sh_peoplespark nature 31.2339 121.4710 0.75 | 인민광장·인민공원|人民广场|People's Square|人民広場 | 도심 광장 공원 | Central square and park
P sh_fuxing nature 31.2187 121.4646 0.5 | 푸싱 공원|复兴公园|Fuxing Park|復興公園 | 아침 태극권 공원 | Morning tai chi park
Z sh_z2 | 루자쭈이 | Lujiazui
P sh_pearl night 31.2397 121.4998 1.5 eve | 동방명주|东方明珠|Oriental Pearl Tower| | 강 건너편의 전망 타워 | Observation tower across the river
P sh_tower nature 31.2356 121.5013 1 | 상하이 타워 전망대|上海中心大厦观光厅|Shanghai Tower Observation Deck|上海タワー | 중국 최고층 전망대 | China's tallest observation deck
P sh_aquarium fun 31.2426 121.4973 1.5 | 상하이 해양수족관|上海海洋水族馆|Shanghai Ocean Aquarium|上海海洋水族館 | 해저 터널 수족관 | Aquarium with underwater tunnel
P sh_jinmao nature 31.2373 121.5014 1 | 진마오 타워|金茂大厦|Jin Mao Tower|金茂タワー | 탑 모양 마천루 전망 | Pagoda-style skyscraper
Z sh_z3 | 구시가지 | Old city
P sh_yuyuan palace 31.2270 121.4920 1.5 | 예원·위위안 상가|豫园|Yu Garden & Bazaar| | 옛 정원과 전통 상가 | Classical garden with a traditional bazaar
P sh_xiaolongbao food 31.2270 121.4920 0.75 | 위위안 소룡포 거리|豫园小笼包|Yuyuan Xiaolongbao|豫園の小籠包 | 소룡포 먹거리 | Soup dumplings near Yu Garden
P sh_citygod palace 31.2279 121.4882 0.5 | 성황묘|城隍庙|City God Temple|城隍廟 | 위위안 옆 사원 | Temple next to Yu Garden
P sh_shikumen palace 31.2200 121.4730 0.75 | 석고문 옛집 (우리샹 박물관)|石库门屋里厢|Shikumen Open House Museum|石庫門博物館 | 옛 상하이 주택 | Old Shanghai house
Z sh_z4 | 근교 | Day trips
P sh_zhujiajiao palace 31.1110 121.0530 3.5 | 주자자오 수향|朱家角|Zhujiajiao Water Town| | 운하가 흐르는 옛 마을 · 차 약 1시간 | Old canal town about 1 h away by car
P sh_qibao palace 31.1562 121.3533 1.5 | 치바오 고진|七宝古镇|Qibao Ancient Town|七宝古鎮 | 지하철로 가는 수향 마을 | Canal town by metro
P sh_xujiahui palace 31.1930 121.4315 0.5 | 쉬자후이 성당|徐家汇天主堂|Xujiahui Cathedral|徐家匯天主堂 | 고딕 쌍탑 성당 | Twin-spired Gothic cathedral

C danang vn 16.0544 108.2022 0 270 | 다낭|岘港|Da Nang|ダナン | 해변 리조트와 호이안, 바나힐 | Beach resorts, Hoi An and Ba Na Hills
A DAD 16.0439 108.1994 15 | 다낭공항|岘港机场|Da Nang (DAD)|ダナン空港
S dn_s1 16.0600 108.2440 | 미케 해변|美溪海滩|My Khe Beach|ミーケービーチ | 해변 호텔 · 공항 차 약 15분 | Beach hotels · about 15 min from the airport
S dn_s2 16.0680 108.2210 | 한강 주변|汉江|Han River|ハン川 | 시내 · 한시장·용다리 도보 | Downtown · walk to Han Market and Dragon Bridge
Z dn_z1 | 다낭 시내 | Da Nang city
P dn_mykhe nature 16.0600 108.2470 1.5 o=A | 미케 해변||My Khe Beach| | 길게 이어진 시내 해변 | Long city beach
P dn_han shop 16.0683 108.2243 1 | 한 시장||Han Market| | 기념품·건과일을 사는 시장 | Market for souvenirs and dried fruit
P dn_dragon night 16.0612 108.2270 0.75 night o=A | 용다리||Dragon Bridge| | 용 모양 조명 다리 | Bridge shaped like a dragon, lit at night
P dn_conmarket food 16.0681 108.2145 1 | 꼰 시장|昆市场|Con Market|コン市場 | 현지 먹거리 시장 | Local food market
P dn_church palace 16.0667 108.2231 0.25 | 다낭 대성당 (핑크 성당)|岘港大教堂|Da Nang Cathedral|ダナン大聖堂 | 분홍색 성당 | Pink cathedral
P dn_sontra nature 16.1003 108.2779 1.5 | 선짜 반도·영응사|山茶半岛灵应寺|Son Tra Peninsula & Linh Ung Pagoda|ソンチャー半島 | 바다를 보는 큰 관음상 | Giant Lady Buddha facing the sea
P dn_nightmarket night 16.0607 108.2315 1 | 선짜 야시장|山茶夜市|Son Tra Night Market|ソンチャー夜市 | 용다리 옆 야시장 | Night market by the Dragon Bridge
P dn_museum palace 16.0601 108.2231 1 | 참 조각 박물관|占婆雕刻博物馆|Museum of Cham Sculpture|チャム彫刻博物館 | 참파 왕국 조각 | Champa kingdom sculptures
P dn_miquang food 16.0716 108.2093 0.5 | 미꽝 (다낭 국수)|广南面|Mi Quang Noodles|ミークアン | 중부 비빔 국수 | Central Vietnam noodles
P dn_asia fun 16.0412 108.2264 2 | 아시아 파크 (선월드)|亚洲公园|Asia Park (Sun World Danang Wonders)|アジアパーク | 관람차 놀이공원 | Ferris wheel amusement park
P dn_banhxeo food 16.0685 108.2240 0.5 | 반쎄오·넴루이|越南煎饼|Banh Xeo & Nem Lui|バインセオ | 중부 명물 | Central Vietnam specialties
P dn_helio food 16.0362 108.2247 1 | 헬리오 야시장|Helio夜市|Helio Night Market|ヘリオ夜市 | 먹거리 야시장 | Food night market
P danang_hai_van_pass nature 16.18745 108.13072 1.5 | 하이반 고개|海云关|Hai Van Pass|ハイヴァン峠 | 다낭과 후에를 잇는 바다 고갯길 | Coastal mountain pass between Da Nang and Hue
P danang_love_bridge_dhc night 16.0642 108.2296 .5 night | 사랑의 다리|爱情桥|Love Bridge (DHC Marina)|愛の橋 | 하트 등과 용잉어상이 있는 강변 | Riverside pier with heart lights and a dragon-carp statue
Z dn_z2 | 오행산 | Marble Mountains
P dn_marble nature 16.0040 108.2630 1.5 am | 오행산||Marble Mountains| | 대리석 산과 동굴 사원 | Marble hills with cave temples
P dn_nonnuoc shop 16.0030 108.2620 0.5 | 논느억 돌 조각 마을|五行山石雕村|Non Nuoc Stone Village|ノンヌオック石彫村 | 대리석 공예 | Marble carving village
Z dn_z3 | 바나힐 | Ba Na Hills
P dn_bana fun 15.9950 107.9960 6 o=T | 바나힐·골든브리지||Ba Na Hills & Golden Bridge| | 케이블카로 오르는 산 위 테마파크 · 차 약 40분 | Mountain-top park by cable car, about 40 min by car
P dn_fantasy fun 15.9950 107.9960 3 | 바나힐 판타지 파크|巴拿山梦幻乐园|Ba Na Hills Fantasy Park|バーナーヒルズ・ファンタジーパーク | 실내 놀이공원 | Indoor amusement park
Z dn_z4 | 호이안 | Hoi An
P dn_hoian palace 15.8770 108.3280 3.5 eve o=A | 호이안 구시가지||Hoi An Ancient Town| | 등불이 켜지는 옛 거리 · 차 약 40분 | Old streets lit by lanterns, about 40 min by car
P dn_anbang nature 15.9130 108.3420 1 | 안방 해변|安邦海滩|An Bang Beach|アンバンビーチ | 호이안 근처 조용한 해변 | Quiet beach near Hoi An
P dn_hoianmarket food 15.8768 108.3313 0.75 | 호이안 시장|会安市场|Hoi An Market|ホイアン市場 | 까오러우·반미 먹거리 | Cao lau and banh mi
P dn_coconut fun 15.8750 108.3742 1 | 바구니배 코코넛 마을|椰子林竹篮船|Bay Mau Coconut Forest|ココナッツ村 | 둥근 바구니배 체험 | Round basket boat ride
P dn_lantern night 15.8758 108.3259 1 | 호이안 등불 강변|会安灯笼|Hoi An Lanterns by the River|ホイアンのランタン | 강 위 소원 등 | Wish lanterns on the river
P dn_japanbridge palace 15.8770 108.3260 0.25 | 내원교 (일본교)|来远桥|Japanese Covered Bridge|来遠橋 | 호이안 상징 다리 | Hoi An's symbol bridge
P dn_tra_que nature 15.9022 108.3377 1 | 짜께 채소 마을|茶桂菜村|Tra Que Vegetable Village|チャークエ村 | 허브 농장 체험 | Herb farm village
P dn_cuadai nature 15.8981 108.3662 1 | 끄어다이 해변|岱港海滩|Cua Dai Beach|クアダイビーチ | 호이안 해변 | Hoi An beach
P danang_cham_islands nature 15.9509 108.5227 6 | 참섬|占婆岛|Cham Islands|チャム島 | 호이안에서 배로 가는 스노클링 섬 | Snorkeling islands off Hoi An

C nhatrang vn 12.2388 109.1967 0 300 | 나트랑|芽庄|Nha Trang|ニャチャン | 긴 해변과 섬 투어, 머드 온천 | Long beach, island tours and mud baths
A CXR 11.9982 109.2194 40 | 깜라인공항|金兰机场|Cam Ranh (CXR)|カムラン空港
S nt_s1 12.2388 109.1967 | 나트랑 해변 시내|芽庄市区|Nha Trang beachfront|ニャチャン市内 | 해변·야시장 도보 | Beach and night market on foot
Z nt_z1 | 시내 | City
P nt_beach nature 12.2400 109.1970 1.5 o=A | 나트랑 해변||Nha Trang Beach| | 시내 앞 긴 해변 | Long beach in front of the city
P nt_night shop 12.2410 109.1960 1 night o=N | 나트랑 야시장||Nha Trang Night Market| | 해변 옆 저녁 시장 | Evening market by the beach
P nt_ponagar palace 12.2654 109.1955 1 | 포나가르 탑||Po Nagar Towers| | 언덕 위 참파 유적 | Cham-era towers on a hill
P nt_damarket food 12.2553 109.1917 1 | 담 시장|坝市场|Dam Market|ダム市場 | 해산물·건어물 시장 | Seafood and dried-fish market
P nt_longson palace 12.2510 109.1810 0.75 | 롱선사|龙山寺|Long Son Pagoda|ロンソン寺 | 언덕 위 흰 좌불상 | Hilltop white seated Buddha
P nt_cathedral palace 12.2467 109.1881 0.25 | 나트랑 대성당|芽庄大教堂|Nha Trang Cathedral|ニャチャン大聖堂 | 돌로 지은 고딕 성당 | Stone Gothic cathedral
P nt_seafood food 12.2277 109.1998 1 | 나트랑 해산물 거리|芽庄海鲜街|Nha Trang Seafood Streets|ニャチャン海鮮 | 해변 해산물 식당가 | Beachside seafood restaurants
P nt_hon_chong nature 12.2728 109.2066 0.5 | 혼쫑곶|鸿冲岬|Hon Chong Promontory|ホンチョン岬 | 바닷가 바위 곶 | Rocky seaside headland
P nt_beachclub nature 12.2390 109.1960 0.5 | 나트랑 해변 공원|芽庄海滨公园|Nha Trang Beach Park|ニャチャン海辺公園 | 해변 산책로 | Beach promenade
P nt_tower palace 12.2406 109.1969 0.5 | 나트랑 탑 땀 (침향탑)|沉香塔|Tram Huong Tower|沈香タワー | 해변 연꽃 모양 탑 | Lotus-shaped beach tower
P nt_oceanography palace 12.2070 109.2150 1 | 국립 해양학 박물관|海洋博物馆|National Oceanographic Museum|国立海洋学博物館 | 바다 생물 표본 | Marine specimens
P nt_coffee food 12.2485 109.1843 0.5 | 베트남 커피 (카페 쓰어다)|越南滴漏咖啡|Vietnamese Iced Coffee|ベトナムコーヒー | 연유 아이스커피 | Iced coffee with condensed milk
P nt_xomoi food 12.2560 109.1880 0.5 | 쏨모이 시장|Xom Moi市场|Xom Moi Market|ソムモイ市場 | 현지 시장 | Local market
P nhatrang_alexandre_yersin_museum palace 12.2515 109.1960 1 | 예르생 박물관|耶尔森博物馆|Alexandre Yersin Museum|イェルサン博物館 | 페스트균을 찾은 의사 예르생의 박물관 | Museum of plague researcher Alexandre Yersin
P nhatrang_doc_let_beach nature 12.56332 109.2333 3 | 닥렛 해변|独烈海滩|Doc Let Beach|ゾクレットビーチ | 북쪽의 잔잔하고 얕은 해변 | Calm shallow beach to the north
Z nt_z2 | 머드 온천 | Mud baths
P nt_mud fun 12.2697 109.1766 2.5 | 머드 온천(탑바)||Thap Ba Mud Baths| | 진흙 온천과 온수 풀 · 차 약 15~20분 | Mud baths and warm pools, 15–20 min by car
P nt_banhcan food 12.2485 109.1843 0.5 | 반깐·반쎄오 먹거리|越南小煎饼|Banh Can & Banh Xeo|バインカン | 작은 쌀부침 명물 | Mini rice pancakes
P nt_iresort fun 12.2718 109.1748 2 | 아이리조트 머드 온천|I-Resort泥浴|I-Resort Mud Bath|アイリゾート | 머드·온천 리조트 | Mud and hot spring resort
P nhatrang_ba_ho_waterfall nature 12.3913 109.1396 3 | 바호 폭포|巴湖瀑布|Ba Ho Waterfall|バーホー滝 | 세 개의 물웅덩이를 오르는 계곡 | Hike up to three natural pools
P nhatrang_dien_khanh_citadel palace 12.2543 109.0936 .75 | 디엔칸 고성|延庆古城|Dien Khanh Citadel|ディエンカイン城 | 옛 성문이 남은 성 | Old citadel with surviving gates
Z nt_z3 | 섬 | Islands
P nt_vin fun 12.2190 109.2430 6 o=T | 빈원더스(혼째섬)||VinWonders (Hon Tre)| | 케이블카·배로 가는 섬 놀이공원 | Island theme park by cable car or boat
P nt_hopping nature 12.1680 109.3050 5 am | 호핑투어(혼문섬)||Island hopping (Hon Mun)| | 배로 도는 스노클링 투어 | Snorkelling tour by boat
P nt_yangbay nature 12.1885 108.9106 3 | 양베이 폭포|扬湾瀑布|Yang Bay Waterfall|ヤンベイ滝 | 숲속 폭포 공원 | Forest waterfall park
P nt_hontam nature 12.1747 109.2447 3 | 혼땀섬|红淡岛|Hon Tam Island|ホンタム島 | 섬 리조트 해변 | Island resort beach
P nhatrang_bai_dai_beach nature 12.0500 109.2083 1.5 eve | 바이다이 해변|长滩|Bai Dai Beach|バイダイビーチ | 깜라인 공항 쪽의 긴 해변 | Long beach on the Cam Ranh side
P nhatrang_hon_ba_nature nature 12.1179 108.9669 4 | 혼바 자연보호구역|宏巴自然保护区|Hon Ba Nature Reserve|ホンバー自然保護区 | 서늘한 산길과 예르생의 옛 집 | Cool mountain reserve with Yersin's old house

C hanoi vn 21.0285 105.8542 0 280 | 하노이|河内|Hanoi|ハノイ | 호수와 구시가지, 근교 절경 | Lakes, the Old Quarter and karst scenery
A HAN 21.2212 105.8072 40 | 노이바이공항|内排机场|Noi Bai (HAN)|ノイバイ空港
S hn_s1 21.0320 105.8520 | 구시가지|老城区|Old Quarter|旧市街 | 호안끼엠 호수 도보 | Walk to Hoan Kiem Lake
Z hn_z1 | 구시가지 | Old Quarter
P hn_hoankiem nature 21.0287 105.8524 1 o=A | 호안끼엠 호수||Hoan Kiem Lake| | 구시가지 한가운데 호수 | Lake at the heart of the Old Quarter
P hn_36 shop 21.0340 105.8500 1.5 | 36거리||Old Quarter (36 Streets)| | 가게와 음식점이 빼곡한 옛 거리 | Dense old streets of shops and eateries
P hn_dongxuan food 21.0383 105.8497 1 | 동쑤언 시장|同春市场|Dong Xuan Market|ドンスアン市場 | 구시가지 큰 시장 | Big market in the Old Quarter
P hn_trainstreet night 21.0296 105.8433 0.5 | 하노이 기찻길 마을|河内火车街|Hanoi Train Street|ハノイ・トレインストリート | 집 사이를 지나는 철길 · 운행 시간 확인 | Rail line between houses; check access
P hn_pho food 21.0330 105.8500 0.75 | 구시가지 쌀국수·분짜|河粉烤肉米线|Old Quarter Pho & Bun Cha|旧市街フォー | 쌀국수·분짜 골목 | Pho and bun cha lanes
P hn_waterpuppet fun 21.0317 105.8535 1 | 탕롱 수상인형극|升龙水上木偶剧院|Thang Long Water Puppet Theatre|タンロン水上人形劇場 | 물 위 전통 인형극 | Traditional water puppet show
P hn_hoalo palace 21.0254 105.8465 0.75 | 호아로 수용소|火炉监狱|Hoa Lo Prison|ホアロー収容所 | 옛 감옥 박물관 | Former prison museum
P hn_egg food 21.0340 105.8520 0.5 | 하노이 에그커피|河内鸡蛋咖啡|Hanoi Egg Coffee|エッグコーヒー | 달걀 크림 커피 | Coffee topped with egg cream
P hn_bunbo food 21.0300 105.8490 0.5 | 분짜 (하노이 명물)|烤肉米线|Bun Cha|ブンチャー | 숯불 고기 쌀국수 | Grilled pork with noodles
P hn_longbien nature 21.0432 105.8584 0.5 | 롱비엔 다리|龙编桥|Long Bien Bridge|ロンビエン橋 | 프랑스 시대 철교 | French-era iron bridge
P hn_ngocson palace 21.0307 105.8524 0.5 o=7-18 | 응옥썬 사원·더후크 다리|玉山祠|Ngoc Son Temple|玉山祠 | 붉은 다리 호수 사원 | Lake temple with red bridge
P hn_weekend night 21.0320 105.8520 1 | 호안끼엠 주말 보행자 거리|还剑湖步行街|Hoan Kiem Weekend Walking Street|ホアンキエム歩行者天国 | 주말 밤 보행자 거리 | Weekend night pedestrian zone
P hanoi_st_josephs_cathedral palace 21.0286 105.8489 .5 | 성 요셉 성당|河内圣约瑟夫大教堂|St. Joseph's Cathedral|ハノイ大教会 | 구시가지 옆 고딕 성당 | Gothic cathedral by the Old Quarter
P hanoi_vietnamese_womens_museum palace 21.0234 105.8516 1 | 베트남 여성 박물관|越南妇女博物馆|Vietnamese Women's Museum|ベトナム女性博物館 | 여성의 삶과 역사 전시 | Lives and history of Vietnamese women
Z hn_z2 | 시내 | City
P hn_temple palace 21.0294 105.8355 1 | 문묘||Temple of Literature| | 베트남 최초의 대학 터 | Site of Vietnam's first university
P hn_hcm palace 21.0369 105.8346 1 am | 호찌민 묘소||Ho Chi Minh Mausoleum| | 바딘 광장의 묘소 | Mausoleum on Ba Dinh Square
P hn_westlake nature 21.0479 105.8368 1 | 서호·쩐꾸옥 사원|西湖镇国寺|West Lake & Tran Quoc Pagoda|西湖・鎮国寺 | 호수 위 오래된 탑 | Old pagoda on the lake
P hn_opera palace 21.0242 105.8578 0.75 | 하노이 오페라하우스|河内歌剧院|Hanoi Opera House|ハノイ大劇場 | 프랑스풍 극장 | French-style opera house
P hn_ethnology palace 21.0401 105.7988 1.5 | 베트남 민족학 박물관|越南民族学博物馆|Vietnam Museum of Ethnology|ベトナム民族学博物館 | 소수민족 가옥 전시 | Ethnic minority houses
P hn_lotte nature 21.0323 105.8126 1 | 롯데센터 하노이 전망대|乐天中心观景台|Lotte Center Observation Deck|ロッテセンター展望台 | 고층 전망대 | High-rise observatory
P hn_onepillar palace 21.0359 105.8336 0.25 | 한기둥 사원|独柱寺|One Pillar Pagoda|一柱寺 | 연못 위 한 기둥 사원 | Pagoda on a single pillar
P hanoi_imperial_citadel_thang palace 21.0363 105.8403 1.5 | 탕롱 황성|升龙皇城|Imperial Citadel of Thang Long|タンロン皇城 | 하노이 옛 왕궁, 유네스코 세계유산 | Former royal citadel, a UNESCO site
P hanoi_ba_dinh_square palace 21.0367 105.8358 .5 | 바딘 광장|巴亭广场|Ba Dinh Square|バーディン広場 | 호찌민 묘소 앞 광장 | Square in front of Ho Chi Minh Mausoleum
P hanoi_vietnam_fine_arts palace 21.0306 105.8370 1.5 | 베트남 미술관|越南美术博物馆|Vietnam Fine Arts Museum|ベトナム美術博物館 | 옻칠화와 불교 조각 | Lacquer paintings and Buddhist sculpture
P hanoi_vietnam_military_history palace 21.0116 105.7547 2 | 베트남 군사역사박물관|越南军事历史博物馆|Vietnam Military History Museum|ベトナム軍事歴史博物館 | 전투기와 전차를 전시하는 박물관 | Museum with aircraft and tanks
P hanoi_quan_thanh_temple palace 21.0431 105.8365 .5 | 꽌탄 사원|镇武观|Quan Thanh Temple|クアンタイン寺 | 서호 옆의 큰 청동 상 | Temple with a large bronze statue by West Lake
P hanoi_duong_lam_ancient palace 21.1481 105.4761 3 | 드엉럼 고촌|唐林古村|Duong Lam Ancient Village|ドゥオンラム古村 | 홍토 벽돌집이 남은 옛 마을 | Old village of laterite houses
Z hn_z3 | 닌빈 | Ninh Binh
P hn_trangan nature 20.2527 105.9150 5 | 닌빈 짱안||Trang An, Ninh Binh| | 나룻배로 도는 석회암 절경 · 차 약 2시간 | Boat ride through karst scenery, about 2 h by car
P hn_tamcoc nature 20.2151 105.9350 4 | 땀꼭|三谷|Tam Coc|タムコック | 논 사이 동굴 뱃놀이 | Boat ride through caves and rice fields
P hn_mua nature 20.2287 105.9352 1.5 | 무아 동굴 전망대|舞洞|Hang Mua Viewpoint|ムア洞窟 | 계단 위 용 전망대 | Dragon viewpoint up the steps
P hanoi_hoa_lu_ancient palace 20.2823 105.9034 1.5 | 호아루 고도|华闾古都|Hoa Lu Ancient Capital|古都ホアルー | 닌빈의 10세기 옛 도읍 | 10th-century capital in Ninh Binh
P hanoi_bai_dinh_pagoda palace 20.2769 105.8628 2 | 바이딘 사원|拜顶寺|Bai Dinh Pagoda|バイディン寺 | 닌빈의 거대한 불교 사원 | Vast Buddhist complex in Ninh Binh
Z hn_z4 | 하롱베이 | Ha Long Bay
P hn_halong nature 20.9101 107.1839 6 o=6.5-18.5 | 하롱베이||Ha Long Bay| | 섬 사이를 도는 크루즈 · 차 약 2시간 30분 | Cruise among limestone islands, about 2.5 h by car

C hochiminh vn 10.7769 106.7009 0 330 | 호치민|胡志明市|Ho Chi Minh City|ホーチミン | 시장과 프랑스풍 건물, 근교 투어 | Markets, colonial buildings and day tours
A SGN 10.8188 106.6520 40 | 떤선녓공항|新山一机场|Tan Son Nhat (SGN)|タンソンニャット空港
S hc_s1 10.7750 106.7000 | 1군|第一郡|District 1|1区 | 주요 볼거리 도보 | Main sights on foot
Z hc_z1 | 1군 | District 1
P hc_benthanh shop 10.7725 106.6980 1 | 벤탄 시장||Ben Thanh Market| | 기념품과 먹거리 시장 | Market for souvenirs and food
P hc_post palace 10.7799 106.6999 0.5 | 중앙우체국||Central Post Office| | 프랑스풍 옛 우체국 건물 | French-colonial post office building
P hc_palace palace 10.7770 106.6953 1.25 | 통일궁||Independence Palace| | 옛 대통령궁 | Former presidential palace
P hc_buivien night 10.7674 106.6940 1.5 night o=A | 부이비엔 거리||Bui Vien Street| | 여행자가 모이는 밤 거리 | Backpacker street that fills up at night
P hc_notredame palace 10.7797 106.6990 0.25 | 사이공 노트르담 성당|西贡圣母大教堂|Saigon Notre-Dame Cathedral|サイゴン大聖堂 | 붉은 벽돌 성당 · 보수 공사 확인 | Red-brick cathedral; check renovation
P hc_warmuseum palace 10.7794 106.6923 1.5 | 전쟁 증적 박물관|战争遗迹博物馆|War Remnants Museum|戦争証跡博物館 | 베트남 전쟁 박물관 | Vietnam War museum
P hc_bookstreet shop 10.7810 106.6990 0.5 | 사이공 책 거리|西贡书街|Nguyen Van Binh Book Street|書籍通り | 서점·카페 거리 | Bookshop and café street
P hc_landmark nature 10.7950 106.7220 1 | 랜드마크 81 전망대|地标81|Landmark 81 SkyView|ランドマーク81 | 베트남 최고층 전망대 | Vietnam's tallest observation deck
P hc_streetfood food 10.7644 106.7011 1 | 호찌민 길거리 음식 (4군·5군)|胡志明街头小吃|Saigon Street Food|サイゴン屋台 | 반미·껌땀·해산물 노점 | Banh mi, broken rice and seafood stalls
P hc_cholon palace 10.7734 106.6889 1 | 쩌런 (차이나타운)·티엔허우 사원|堤岸天后宫|Cholon & Thien Hau Temple|チョロン・天后宮 | 화교 사원과 시장 | Chinese temple and markets
P hc_nguyenhue nature 10.7737 106.7040 0.5 | 응우옌후에 보행자 거리|阮惠步行街|Nguyen Hue Walking Street|グエンフエ通り | 시청 앞 광장 거리 | Plaza street before City Hall
P hc_saigonsky nature 10.7719 106.7045 1 | 비텍스코 사이공 스카이덱|西贡天际观景台|Saigon Skydeck|サイゴン・スカイデッキ | 고층 전망대 | High-rise observatory
P hc_operahouse palace 10.7767 106.7032 0.5 | 사이공 오페라하우스|西贡歌剧院|Saigon Opera House|サイゴン市民劇場 | 프랑스풍 극장 | French-era theatre
P hc_comtam food 10.7720 106.6980 0.5 | 껌땀 (쌀밥 정식)|碎米饭|Com Tam|コムタム | 부서진 쌀 돼지갈비 밥 | Broken rice with grilled pork
P hc_tao_dan nature 10.7745 106.6928 0.5 | 따오단 공원|苏丹公园|Tao Dan Park|タオダン公園 | 아침 새 시장 공원 | Park with a morning bird market
P hc_saigonsquare shop 10.7728 106.7002 1 | 사이공 스퀘어|西贡广场|Saigon Square|サイゴンスクエア | 의류 잡화 시장 | Clothes and goods market
P hc_pink palace 10.7884 106.6906 0.25 | 떤딘 성당 (분홍 성당)|新定教堂|Tan Dinh Church|タンディン教会 | 분홍 성당 | Pink church
P hc_fineart palace 10.7696 106.6993 1 | 호찌민 미술관|胡志明美术馆|Ho Chi Minh City Fine Arts Museum|ホーチミン美術館 | 콜로니얼 저택 미술관 | Colonial mansion art museum
P hc_apartment shop 10.7741 106.7041 0.5 | 응우옌후에 42번지 카페 아파트|咖啡公寓|The Cafe Apartments|カフェ・アパートメント | 층마다 카페 | Cafés on every floor
Z hc_z2 | 구찌 | Cu Chi
P hc_cuchi palace 11.1410 106.4620 3 | 구찌 터널||Cu Chi Tunnels| | 전쟁 때 쓰인 땅굴 유적 · 차 약 1시간 30분 | Wartime tunnel network, about 1.5 h by car
Z hc_z3 | 메콩델타 | Mekong Delta
P hc_mekong nature 10.3600 106.3600 5 | 메콩델타 보트 투어||Mekong Delta boat tour| | 강과 수로를 도는 투어 · 차 약 2시간 | Tour by boat on the river and canals, about 2 h by car
P hc_cantho food 10.0024 105.7444 5 | 까이랑 수상시장|丐冷水上市场|Cai Rang Floating Market|カイラン水上市場 | 새벽 배 위 시장 | Dawn market on boats

C phuquoc vn 10.2170 103.9590 0 330 | 푸꾸옥|富国岛|Phu Quoc|フーコック | 케이블카와 해변, 야시장 | Cable car, beaches and a night market
A PQC 10.1698 103.9931 15 | 푸꾸옥공항|富国机场|Phu Quoc (PQC)|フーコック空港
S pq_s1 10.2000 103.9630 | 즈엉동|阳东|Duong Dong|ズオンドン | 야시장 · 공항 차 약 15분 | Night market · about 15 min from the airport
S pq_s2 10.0330 104.0020 | 남부(선셋타운)|南部|South (Sunset Town)|南部 | 케이블카 가까움 | Close to the cable car
Z pq_z1 | 즈엉동 | Duong Dong
P pq_night food 10.2135 103.9605 1.25 night dinner o=N | 즈엉동 야시장||Duong Dong Night Market| | 해산물과 간식이 모인 야시장 | Night market of seafood and snacks
P pq_seafood food 10.2160 103.9600 1 | 즈엉동 해산물 거리|阳东海鲜|Duong Dong Seafood|ズオンドン海鮮 | 해산물 식당가 | Seafood restaurants
P pq_dinhcau palace 10.2172 103.9564 0.25 | 딘 꺼우 바위 사원|丁桥庙|Dinh Cau Rock Temple|ディンカウ | 바위 위 등대 사원 | Rock-top lighthouse temple
P pq_starfish nature 10.3661 103.9323 1 | 불가사리 해변 (람박)|海星海滩|Rach Vem Starfish Beach|スターフィッシュビーチ | 얕은 바다 불가사리 · 만지지 않기 | Starfish shallows; please don't touch
P phuquoc_ong_lang_beach nature 10.2574 103.9367 1.5 | 옹랑 해변|翁朗海滩|Ong Lang Beach|オンランビーチ | 조용한 바위 해변 | Quiet beach with rocky coves
Z pq_z2 | 남부 | South
P pq_cable fun 10.0280 104.0060 4 o=T | 혼텀 케이블카||Hon Thom Cable Car| | 바다 위를 건너는 케이블카 · 차 약 30분 | Cable car across the sea, about 30 min by car
P pq_sunset night 10.0330 104.0020 1.5 eve o=A | 선셋타운||Sunset Town| | 노을을 보는 남부 해안 마을 | Seaside quarter for watching the sunset
P pq_fish food 10.0448 104.0169 0.5 | 피시소스 공장|鱼露厂|Phu Quoc Fish Sauce Factory|魚醤工場 | 느억맘 숙성 통 견학 | Fish sauce barrel houses
P pq_prison palace 10.0432 104.0190 1 | 푸꾸옥 감옥|富国监狱|Phu Quoc Prison|フーコック刑務所 | 옛 수용소 박물관 | Former prison museum
P pq_kissbridge night 10.0283 104.0042 0.75 | 키스 브리지 (선셋타운)|亲吻桥|Kiss Bridge|キスブリッジ | 노을 명소 다리 | Sunset bridge
P pq_pepper food 10.2494 104.0202 0.5 | 후추 농장|胡椒园|Pepper Farm|胡椒農園 | 푸꾸옥 후추 | Phu Quoc pepper
P pq_chua_ho palace 10.1300 104.0300 0.75 | 호국사|护国寺|Ho Quoc Pagoda|護国寺 | 바다 보이는 사원 | Seaside pagoda
P phuquoc_phu_quoc_national nature 10.3283 104.0246 2 | 푸꾸옥 국립공원|富国岛国家公园|Phu Quoc National Park|フーコック国立公園 | 섬 북쪽의 열대림 | Tropical forest in the north of the island
P phuquoc_suoi_tranh_waterfall nature 10.1838 104.0153 1 | 수오이짜인 폭포|苏荣瀑布|Suoi Tranh Waterfall|スオイチャイン滝 | 숲길로 걸어가는 작은 폭포 | Small waterfall along a forest path
P phuquoc_long_beach_bai nature 10.1146 103.9809 1.5 eve | 롱비치|长滩|Long Beach (Bai Truong)|ロングビーチ | 섬 서쪽의 긴 노을 해변 | Long west-coast sunset beach
Z pq_z3 | 동쪽 | East
P pq_sao nature 10.0540 104.0370 2.5 o=A | 사오 해변||Sao Beach| | 흰 모래 해변 | White-sand beach
Z pq_z4 | 북부 | North
P pq_vin fun 10.3370 103.8560 6 o=T | 빈원더스·사파리||VinWonders & Safari| | 놀이공원과 사파리 · 차 약 1시간 | Theme park and safari, about 1 h by car
P pq_grandworld fun 10.3249 103.8581 2 | 그랜드 월드|大世界|Grand World Phu Quoc|グランドワールド | 운하 테마 거리 | Canal-themed entertainment town
P phuquoc_ganh_dau_cape nature 10.3708 103.8447 1 | 간더우곶|甘道角|Ganh Dau Cape|ガンザウ岬 | 캄보디아가 보이는 북서쪽 끝 | Northwest tip looking toward Cambodia
P phuquoc_vung_bau_beach nature 10.30432 103.87624 1 | 붕바우 해변|翁宝海滩|Vung Bau Beach|ヴンバウビーチ | 북서쪽의 한적한 해변 | Secluded beach in the northwest

C bangkok th 13.7466 100.5347 1 360 | 방콕|曼谷|Bangkok|バンコク | 왕궁과 사원, 쇼핑과 야경 | Palace, temples, malls and rooftops
A BKK 13.6900 100.7501 35 | 수완나품공항|素万那普机场|Suvarnabhumi (BKK)|スワンナプーム空港
S bk_s1 13.7466 100.5347 | 시암|暹罗|Siam|サイアム | BTS 시암역 · 쇼핑몰 도보 | BTS Siam · malls on foot
S bk_s2 13.7370 100.5600 | 아속·수쿰윗|素坤逸|Asok & Sukhumvit|アソーク | BTS·MRT 환승 | BTS & MRT interchange
Z bk_z1 | 구시가지 | Old city
P bk_palace palace 13.7500 100.4913 2 am | 왕궁·왓 프라깨우||Grand Palace & Wat Phra Kaew| | 방콕의 대표 궁전과 사원 · 복장 규정 확인 | Bangkok's signature palace and temple; check the dress code
P bk_watpho palace 13.7465 100.4927 1 | 왓 포||Wat Pho| | 누워 있는 큰 불상의 사원 | Temple of the reclining Buddha
P bk_watarun palace 13.7437 100.4889 1 eve | 왓 아룬||Wat Arun| | 강 건너 탑이 솟은 사원 | Riverside temple with a tall spire
P bk_yaowarat food 13.7412 100.5083 1.5 night dinner | 야왈랏(차이나타운)||Yaowarat|เยาวราช | 저녁 길거리 음식 거리 | Chinatown street of evening street food
P bk_thatien food 13.7465 100.4906 0.75 am | 타 티안 시장||Tha Tien Market|ท่าเตียน | 왓 포 옆 강변 시장 | Riverside market next to Wat Pho
P bk_goldenmount palace 13.7538 100.5067 1 | 왓 사켓 (골든 마운트)|金山寺|Wat Saket (Golden Mount)|ワット・サケット | 언덕 위 황금 탑 전망 | Hilltop golden stupa with views
P bk_marble palace 13.7662 100.5138 0.75 | 왓 벤차마보핏 (대리석 사원)|大理石寺|Wat Benchamabophit|ワット・ベンチャマボピット | 대리석 사원 | Marble temple
P bk_museum palace 13.7582 100.4915 1.5 | 방콕 국립박물관|曼谷国家博物馆|Bangkok National Museum|バンコク国立博物館 | 태국 역사 박물관 | Thai history museum
P bk_flowermarket food 13.7417 100.4963 0.5 | 빡크롱 꽃시장|帕空花市|Pak Khlong Talat Flower Market|パーククローン市場 | 24시간 꽃·채소 시장 | 24-hour flower and produce market
P bk_chinatown_night night 13.7412 100.5083 1 | 야왈랏 밤 노점|唐人街夜市|Yaowarat Night Stalls|ヤワラート夜市 | 밤 해산물 노점 | Night seafood stalls
P bk_suthat palace 13.7502 100.5003 0.75 | 왓 수탓·대형 그네|苏泰寺大秋千|Wat Suthat & Giant Swing|ワット・スタット | 붉은 대형 그네 | Giant red swing
P bk_rattanakosin palace 13.7561 100.5038 1 o=9-17 x=1 | 라따나꼬신 전시관|拉达那哥欣展览馆|Rattanakosin Exhibition Hall|ラタナコーシン展示館 | 방콕 역사 전시 | Bangkok history exhibits
P bk_chaophraya fun 13.7184 100.5126 1 | 짜오프라야 수상버스|湄南河游船|Chao Phraya Express Boat|チャオプラヤー・エクスプレス | 강 따라 사원 이동 | River boat to temples
P bangkok_wat_traimit palace 13.7381 100.5136 .75 | 왓 뜨라이밋|金佛寺|Wat Traimit|ワット・トライミット | 차이나타운의 황금 불상 | Golden Buddha at the edge of Chinatown
P bangkok_wat_paknam_phasi palace 13.7217 100.4703 1 | 왓 빡남|水门寺|Wat Paknam Phasi Charoen|ワット・パークナム | 에메랄드빛 유리 탑과 큰 불상 | Emerald glass stupa and a giant Buddha
P bangkok_wat_ratchanatdaram palace 13.7547 100.5047 .75 | 왓 랏차낫다람|王孙寺|Wat Ratchanatdaram|ワット・ラーチャナッダーラーム | 첨탑 37개의 로하 쁘라삿 | Loha Prasat with its 37 metal spires
P bangkok_democracy_monument palace 13.7567 100.5017 .25 | 민주기념탑|民主纪念碑|Democracy Monument|民主記念塔 | 랏차담넌 거리의 상징 | Landmark on Ratchadamnoen Avenue
Z bk_z2 | 카오산 | Khao San
P bk_khaosan night 13.7589 100.4974 1.25 night o=A | 카오산 로드||Khao San Road| | 여행자가 모이는 밤 거리 | Travellers' street that comes alive at night
P bk_banglamphu food 13.7629 100.4969 1 | 방람푸 시장||Bang Lamphu Market|ตลาดบางลำพู | 카오산 옆 시장 · 간식 | Market by Khao San for snacks
P bk_phraathit night 13.7640 100.4958 0.5 | 프라 아팃 거리·프라 수멘 요새|帕阿提路|Phra Athit Road & Phra Sumen Fort|プラアーティット通り | 강변 요새와 바 거리 | Riverside fort and bar street
Z bk_z3 | 시암·아속 | Siam & Asok
P bk_siam shop 13.7462 100.5347 2 | 시암 쇼핑몰||Siam shopping malls| | BTS로 이어진 대형 쇼핑몰 | Large malls linked by the BTS
P bk_jodd food 13.7570 100.5660 1.5 night dinner | 쩟페어 야시장||Jodd Fairs|จ๊อดแฟร์ | 길거리 음식 야시장 | Street-food night market
P bk_sooksiam food 13.7268 100.5103 1.5 lunch dinner | 쑥시암(아이콘시암)||SookSiam (ICONSIAM)| | 태국 각 지방 음식을 모은 실내 수상시장 | Indoor floating-market food hall in ICONSIAM
P bk_iconsiam shop 13.7268 100.5103 2 | 아이콘시암||ICONSIAM| | 짜오프라야 강변 대형 쇼핑몰 | Huge riverside shopping mall
P bk_emporium shop 13.7309 100.5692 2 | 엠포리움·엠쿼티어||EmQuartier & Emporium| | 프롬퐁역 쇼핑몰 | Shopping malls at Phrom Phong
P bk_centralworld shop 13.7466 100.5391 2 | 센트럴월드||CentralWorld| | 시암 근처 대형 쇼핑몰 | Huge mall near Siam
P bk_asiatique night 13.7040 100.5030 1.5 night | 아시아티크||Asiatique The Riverfront| | 강변 야시장 쇼핑몰 · 대관람차 | Riverside night-market mall with a Ferris wheel
P bk_jimthompson palace 13.7492 100.5283 1 | 짐 톰슨의 집|金汤普森之家|Jim Thompson House|ジム・トンプソンの家 | 태국 전통 목조 가옥 박물관 | Traditional teak house museum
P bk_lumpini nature 13.7306 100.5415 1 | 룸피니 공원|伦披尼公园|Lumphini Park|ルンピニー公園 | 도심 공원 · 왕도마뱀 | Central park with monitor lizards
P bk_mahanakhon nature 13.7235 100.5283 1 | 마하나콘 스카이워크|大京都大厦|King Power Mahanakhon SkyWalk|マハナコン・スカイウォーク | 유리 바닥 전망대 | Glass-floor observation deck
P bk_erawan palace 13.7443 100.5404 0.25 | 에라완 사당|四面佛|Erawan Shrine|エラワン廟 | 도심 사면불 | Four-faced Brahma shrine
P bk_benjakitti nature 13.7291 100.5548 1 | 벤자키띠 숲 공원|班哲希利森林公园|Benjakitti Forest Park|ベンジャキティ公園 | 습지 산책로 공원 | Wetland boardwalk park
P bk_icon_river food 13.7263 100.5100 1 | 쑥시암 실내 수상시장|室内水上市场|SookSiam Indoor Floating Market|スックサイアム | 실내 지방 음식 시장 | Indoor regional food market
P bk_padthai food 13.7507 100.5041 0.5 | 팟타이·똠얌꿍 (태국 명물)|泰式炒河粉|Pad Thai & Tom Yum|パッタイ | 태국 대표 음식 | Thai classics
P bk_sky night 13.7215 100.5169 0.75 | 시로코 루프탑 (르부아)|天空酒吧|Sky Bar at Lebua|スカイバー | 고층 루프탑 야경 | High-rise rooftop night view
P bk_talad_rotfai night 13.7650 100.5690 1.5 | 쩟페어 야시장 2호 (랏차다)|拉差达火车夜市|Talad Rot Fai Ratchada|ラチャダー鉄道市場 | 컬러 텐트 야시장 | Colourful tent night market
P bk_platinum shop 13.7500 100.5394 1.5 | 플래티넘 패션몰|水门批发中心|Platinum Fashion Mall|プラチナム・ファッションモール | 도매 의류 상가 | Wholesale clothing mall
P bk_mango food 13.7450 100.5320 0.5 | 망고 찰밥 (카오니아오 마무앙)|芒果糯米饭|Mango Sticky Rice|マンゴー・スティッキーライス | 태국 디저트 | Thai dessert
P bk_terminal21 shop 13.7379 100.5593 1.5 | 터미널 21 아속|Terminal 21阿索克|Terminal 21 Asok|ターミナル21アソーク | 공항 테마 쇼핑몰 | Airport-themed mall
P bk_muay fun 13.7610 100.5088 2 | 라차담넌 무에타이 경기장|拉差达慕泰拳场|Rajadamnern Muay Thai Stadium|ラジャダムナン・スタジアム | 무에타이 경기 · 일정 확인 | Muay Thai fights; check schedule
P bangkok_talat_noi cafe 13.7333 100.5139 1.5 | 딸랏 너이|达叻仔|Talat Noi|タラートノーイ | 벽화와 카페가 있는 옛 골목 | Old lanes of murals and cafés
P bangkok_sea_life_bangkok fun 13.7458 100.5353 2 o=10-20 | 시라이프 방콕|曼谷海洋世界|SEA LIFE Bangkok|シーライフ・バンコク | 시암파라곤 지하 수족관 | Aquarium beneath Siam Paragon
P bangkok_bangkok_art_culture palace 13.7467 100.5300 1 o=S | 방콕 아트앤컬처센터|曼谷艺术文化中心|Bangkok Art and Culture Centre|バンコク芸術文化センター | 시암의 현대미술 공간 | Contemporary art space in Siam
P bangkok_bang_krachao nature 13.6807 100.5663 3 | 방끄라짜오|邦喀造|Bang Krachao|バーンガジャオ | 자전거로 도는 강변 녹지 | Riverside green area by bicycle
Z bk_z4 | 짜뚜짝 | Chatuchak
P bk_chatuchak shop 13.7999 100.5500 2 am x=1,2,3,4,5 | 짜뚜짝 주말시장||Chatuchak Weekend Market| | 주말에 여는 큰 시장 | Huge market open on weekends
P bk_otk food 13.7971 100.5476 1 lunch | 오또꼬 시장||Or Tor Kor Market|ตลาด อ.ต.ก. | 과일과 반찬이 좋은 실내 시장 | Covered market of fruit and prepared food
P bangkok_moca_bangkok palace 13.8519 100.5626 1.5 | 방콕 현대미술관|曼谷当代艺术馆|MOCA Bangkok|バンコク現代美術館 | 태국 현대미술을 모은 미술관 | Museum of Thai contemporary art
Z bk_z5 | 근교 | Day trips
P bk_ayutthaya palace 14.3560 100.5680 4 | 아유타야 유적||Ayutthaya ruins| | 옛 수도의 사원 유적 · 약 1시간 30분 | Temple ruins of the old capital, about 1.5 h away
P bk_damnoen food 13.5198 99.9594 3 am | 담넌 사두악 수상시장||Damnoen Saduak Floating Market|ตลาดน้ำดำเนินสะดวก | 배 위 시장 · 차 약 2시간 | Boat market, about 2 h by car
P bk_maeklong food 13.4077 100.0009 1.5 | 매끌롱 기찻길 시장||Maeklong Railway Market|ตลาดร่มหุบ | 기차가 지나가는 시장 · 차 약 1시간 30분 | Market on the railway tracks, about 1.5 h by car
P bk_ancient palace 13.5405 100.6240 3 | 무앙 보란 (고대 도시)|暹罗古城|Ancient City (Muang Boran)|ムアンボーラン | 태국 축소 유적 공원 | Park of Thai landmark replicas
P bk_erawanmuseum palace 13.6285 100.5895 1.5 o=9-18 | 에라완 박물관|三头象神博物馆|Erawan Museum|エラワン博物館 | 머리 셋 코끼리 조형 | Three-headed elephant museum
P bk_amphawa food 13.4249 99.9555 3 | 암파와 수상시장|安帕瓦水上市场|Amphawa Floating Market|アムパワー水上マーケット | 주말 저녁 수상시장 · 반딧불 배 | Weekend evening market with firefly boats
P bangkok_safari_world fun 13.8650 100.7030 5 o=T | 사파리 월드|赛福瑞野生动物园|Safari World|サファリワールド | 차를 타고 도는 동물원과 공연 | Drive-through zoo and marine shows
P bangkok_siam_amazing_park fun 13.8052 100.6972 5 o=10-18 | 시암 어메이징 파크|暹罗惊奇乐园|Siam Amazing Park|サイアム・アメージングパーク | 워터파크가 있는 놀이공원 | Amusement and water park
P bangkok_ko_kret shop 13.9089 100.4796 3 | 꼬끄렛|阁骨岛|Ko Kret|クレット島 | 몬족 도자기 마을이 있는 강섬 | River island with a Mon pottery village

C chiangmai th 18.7883 98.9853 0 360 | 치앙마이|清迈|Chiang Mai|チェンマイ | 사원과 카페, 일요 야시장 | Temples, cafés and the Sunday market
A CNX 18.7668 98.9626 15 | 치앙마이공항|清迈机场|Chiang Mai (CNX)|チェンマイ空港
S cm_s1 18.7883 98.9853 | 올드시티|古城|Old City|旧市街 | 사원 도보 | Temples on foot
S cm_s2 18.7997 98.9680 | 님만해민|宁曼路|Nimman|ニマンヘミン | 카페·쇼핑 거리 | Cafés and shopping
Z cm_z1 | 올드시티 | Old City
P cm_phrasingh palace 18.7885 98.9817 0.75 | 왓 프라싱||Wat Phra Singh| | 올드시티의 대표 사원 | The Old City's best-known temple
P cm_chediluang palace 18.7869 98.9865 0.75 | 왓 체디루앙||Wat Chedi Luang| | 큰 벽돌 탑이 남은 사원 | Temple with a massive brick chedi
P cm_sunday shop 18.7877 98.9932 1.5 night o=N x=1,2,3,4,5,6 | 일요 워킹스트리트||Sunday Walking Street| | 일요일 저녁 올드시티 야시장 | Sunday-evening market in the Old City
P cm_warorot food 18.7902 99.0005 1 | 와로롯 시장|瓦洛洛市场|Warorot Market|ワロロット市場 | 현지 시장·간식 | Local market and snacks
P cm_nightbazaar night 18.7844 99.0004 1.5 | 치앙마이 나이트 바자|清迈夜市|Chiang Mai Night Bazaar|チェンマイナイトバザール | 매일 밤 열리는 시장 | Nightly market
P cm_khaosoi food 18.7881 98.9872 0.75 | 카오소이 먹거리|咖喱面|Khao Soi in Chiang Mai|カオソーイ | 북부식 카레 국수 | Northern curry noodle soup
P cm_tha_phae palace 18.7878 98.9933 0.25 | 타페 게이트|塔佩门|Tha Phae Gate|ターペー門 | 옛 성문 광장 | Old city gate square
P cm_elephant fun 19.2147 98.8616 4 | 코끼리 보호 공원 (자연 친화형)|大象保护营|Ethical Elephant Sanctuary|象の保護施設 | 타지 않는 코끼리 관찰 | Observe elephants without riding
P cm_saturday night 18.78091 98.98789 1.5 | 토요 워킹스트리트 (우알라이)|周六夜市|Saturday Walking Street|土曜ナイトマーケット | 은세공 거리 토요 시장 | Saturday market on the silver street
P cm_jingjai shop 18.8081 98.9949 1 | 찡짜이 마켓|真心市场|Jing Jai Market|ジンジャイ・マーケット | 주말 수공예 시장 | Weekend craft market
P cm_watumong palace 18.7831 98.9526 1 | 왓 우몽 (동굴 사원)|乌蒙寺|Wat Umong|ワット・ウモーン | 숲속 터널 사원 | Forest tunnel temple
P cm_baansan shop 18.7767 98.9483 1 | 반캉왓 예술 마을|班康瓦艺术村|Baan Kang Wat|バーン・カーン・ワット | 공방 마을 | Artisan village
P cm_wat_chiang_man palace 18.7936 98.9894 0.5 | 왓 치앙만|清曼寺|Wat Chiang Man|ワット・チェンマン | 가장 오래된 사원 | Oldest temple in town
P cm_cooking fun 18.7841 98.9949 4 | 태국 요리 교실|泰式料理课|Thai Cooking Class|タイ料理教室 | 시장 투어와 요리 | Market tour and cooking
Z cm_z2 | 님만해민 | Nimman
P cm_nimman cafe 18.7997 98.9680 1.5 | 님만해민||Nimmanhaemin| | 카페와 가게가 모인 동네 | Neighbourhood of cafés and shops
P cm_onenimman shop 18.8001 98.9681 1 | 원 님만|One Nimman|One Nimman|ワンニマン | 쇼핑·식당 단지 | Shopping and dining complex
P cm_maya shop 18.8024 98.9673 1.5 | 마야 쇼핑센터|MAYA购物中心|Maya Lifestyle Shopping Center|マヤ・ショッピングセンター | 님만 쇼핑몰 | Nimman mall
P cm_artmuseum palace 18.7880 98.9870 1 | 치앙마이 시티 아트 & 컬처 센터|清迈艺术文化中心|Chiang Mai City Arts & Cultural Centre|チェンマイ芸術文化センター | 도시 역사 전시 | City history exhibits
Z cm_z3 | 도이수텝 | Doi Suthep
P cm_doisuthep palace 18.8049 98.9216 2 am | 왓 프라탓 도이수텝||Wat Phra That Doi Suthep| | 산 위 황금 탑 사원 · 차 약 30분 | Golden hilltop temple, about 30 min by car
P cm_bhubing palace 18.8051 98.9011 1 | 푸핑 궁전|普平宫|Bhubing Palace|プーピン宮殿 | 왕실 여름 궁전 정원 | Royal winter palace gardens
P cm_doi_inthanon nature 18.5885 98.4875 6 | 도이 인타논|茵他侬山|Doi Inthanon|ドイ・インタノン | 태국 최고봉 국립공원 | Thailand's highest peak
P cm_mon_jam nature 18.9358 98.8227 3 | 몬쨈|蒙占|Mon Cham|モンチャム | 산 위 꽃밭 전망 | Mountain flower fields
P cm_grandcanyon fun 18.6974 98.8919 2 | 치앙마이 그랜드캐니언|清迈大峡谷|Grand Canyon Chiang Mai|グランドキャニオン・チェンマイ | 채석장 호수 워터파크 | Quarry lake water park

C cebu ph 10.3000 123.9300 0 270 | 세부|宿务|Cebu|セブ | 리조트와 호핑, 성당 | Resorts, island hopping and an old basilica
A CEB 10.3075 123.9794 20 | 막탄세부공항|麦克坦宿务机场|Mactan–Cebu (CEB)|マクタン・セブ空港
S cb_s1 10.3000 124.0050 | 막탄|麦克坦|Mactan|マクタン | 리조트 · 공항 가까움 | Resorts · close to the airport
S cb_s2 10.3100 123.8930 | 세부시티|宿务市|Cebu City|セブシティ | 시내 쇼핑몰·성당 | Malls and churches downtown
Z cb_z1 | 막탄 | Mactan
P cb_mactan nature 10.3090 124.0130 4 am | 막탄 호핑 투어||Mactan island hopping| | 배로 나가는 스노클링 투어 | Snorkelling trip by boat
P cb_shrine palace 10.3110 124.0151 0.5 | 막탄 라푸라푸 기념비|拉普拉普纪念碑|Mactan Shrine (Lapu-Lapu)|マクタン・シュライン | 라푸라푸 동상 공원 | Lapu-Lapu monument park
P cb_mactan_food food 10.3112 124.0147 1 | 막탄 해산물 식당가|麦克坦海鲜|Mactan Seafood|マクタン・シーフード | 골라 먹는 해산물 | Pick-and-cook seafood
P cb_nalusuan nature 10.1878 124.0015 3 | 날루수안 섬|纳卢苏安岛|Nalusuan Island|ナルスアン島 | 해양 보호구역 스노클링 | Marine sanctuary snorkelling
P cebu_olango_island nature 10.2700 124.0500 3 | 올랑고섬|奥兰戈岛|Olango Island|オランゴ島 | 철새 보호구역이 있는 섬 | Island with a migratory bird sanctuary
Z cb_z2 | 세부시티 | Cebu City
P cb_santonino palace 10.2942 123.9021 0.75 | 산토니뇨 성당||Basilica del Santo Niño| | 세부에서 가장 오래된 성당 | Cebu's oldest church
P cb_magellan palace 10.2936 123.9020 0.3 | 마젤란 십자가||Magellan's Cross| | 산토니뇨 성당 옆 십자가 정자 | Cross kiosk beside the Basilica del Santo Niño
P cb_sanpedro palace 10.2925 123.9060 0.75 | 산 페드로 요새||Fort San Pedro| | 스페인 시대 삼각형 요새 | Spanish-era triangular fort
P cb_taoist palace 10.3343 123.8880 0.75 | 세부 도교 사원||Cebu Taoist Temple| | 언덕 위 중국 사원 · 시내 전망 | Hillside Chinese temple with city views
P cb_tops night 10.3683 123.8710 1 night | 탑스 전망대||Tops Lookout| | 세부 시내 야경 전망대 · 차 약 40분 | Night-view lookout over Cebu, about 40 min by car
P cb_ayala shop 10.3180 123.9050 2 o=10-21 | 아얄라 센터 세부||Ayala Center Cebu| | 시내 대형 쇼핑몰 | Large downtown shopping mall
P cb_sm shop 10.3115 123.9180 2 | SM 시티 세부||SM City Cebu| | 항구 근처 대형 쇼핑몰 | Large mall near the port
P cb_larsian food 10.3070 123.8930 1 | 라르시안 바비큐 거리|拉西安烧烤|Larsian sa Fuente|ラルシアン | 꼬치구이 야외 식당가 | Open-air grilled skewer stalls
P cb_carbon food 10.2914 123.8990 0.75 | 카본 시장|碳市场|Carbon Market|カーボン市場 | 세부 최대 재래시장 | Cebu's largest public market
P cb_lechon food 10.3100 123.8920 0.75 | 세부 레촌|宿务烤乳猪|Cebu Lechon|セブのレチョン | 통돼지 구이 명물 | Famous roast pig
P cb_temple_leah palace 10.3689 123.8733 1 | 템플 오브 리아|莉亚神殿|Temple of Leah|テンプル・オブ・リア | 로마풍 기념 신전 | Roman-style memorial temple
P cb_sirao nature 10.4070 123.8850 1 | 시라오 꽃농장|西奥花园|Sirao Flower Garden|シラオ花畑 | 언덕 꽃밭 | Hillside flower farm
P cb_colon shop 10.2964 123.8985 0.5 | 콜론 스트리트|科隆街|Colon Street|コロン通り | 필리핀에서 가장 오래된 거리 | Oldest street in the Philippines
P cb_casa palace 10.2998 123.9050 0.5 | 카사 고로르도 박물관|戈罗多之家|Casa Gorordo Museum|カーサ・ゴロルド博物館 | 스페인 시대 저택 | Spanish-era house
P cb_sky fun 10.3078 123.8941 1 | 크라운 리젠시 스카이 익스피리언스|皇冠摄政天空体验|Sky Experience Adventure|スカイ・エクスペリエンス | 고층 엣지 코스터 | High-rise edge coaster
P cb_fuente palace 10.3103 123.8937 0.25 | 푸엔테 오스메냐 서클|奥斯梅尼亚环岛|Fuente Osmeña Circle|フエンテ・オスメニャ | 시내 분수 광장 | Fountain rotary
P cb_heritage palace 10.2989 123.9036 0.5 | 세부 헤리티지 기념비|宿务遗产纪念碑|Heritage of Cebu Monument|セブ遺産記念碑 | 역사 조각상 | Historic sculpture
P cebu_malapascua_island nature 11.3347 124.1161 6 | 말라파스쿠아섬|马拉帕斯夸岛|Malapascua Island|マラパスクア島 | 환도상어 다이빙으로 이름난 섬 | Island famous for thresher shark dives
P cebu_bantayan_island nature 11.2186 123.7285 6 | 반타얀섬|班塔延岛|Bantayan Island|バンタヤン島 | 하얀 모래 해변의 느긋한 섬 | Laid-back island of white beaches
P cebu_cebu_ocean_park fun 10.2811 123.8783 2 o=S | 세부 오션파크|宿务海洋公园|Cebu Ocean Park|セブオーシャンパーク | 시내의 대형 수족관 | Large aquarium in the city
P cebu_yap_sandiego_ancestral palace 10.2993 123.9039 .5 | 얍산디에고 고가|叶氏古宅|Yap-Sandiego Ancestral House|ヤップ・サンディエゴ邸 | 17세기에 지은 중국계 상인의 집 | 17th-century Chinese merchant house
Z cb_z3 | 모알보알 | Moalboal
P cb_moalboal nature 9.9520 123.3680 5 | 모알보알||Moalboal| | 정어리 떼 스노클링 · 차 약 3시간 | Snorkelling with sardine shoals, about 3 h by car
P cb_kawasan nature 9.8020 123.3739 3 am | 카와산 폭포||Kawasan Falls| | 계단식 폭포 · 캐녀닝 · 차 약 3시간 | Tiered falls and canyoneering, about 3 h by car
P cb_oslob nature 9.5204 123.4335 3 | 오슬롭|奥斯洛布|Oslob|オスロブ | 고래상어 관찰 마을 · 윤리 논란 확인 | Whale shark watching village; consider ethics
P cebu_sumilon_island nature 9.4321 123.3893 3 | 수밀론섬|苏米龙岛|Sumilon Island|スミロン島 | 오슬롭 앞바다의 모래톱 | Sandbar island off Oslob
P cebu_osmena_peak nature 9.8201 123.4424 2 am | 오스메냐 피크|奥斯梅尼亚峰|Osmeña Peak|オスメニャピーク | 뾰족한 봉우리가 이어진 세부 최고봉 | Cebu's highest point with jagged hills
P cebu_tumalog_falls nature 9.4859 123.3694 1 | 투말로그 폭포|图马洛瀑布|Tumalog Falls|トゥマログ滝 | 오슬롭 근처의 커튼 같은 폭포 | Curtain-like falls near Oslob

C bohol ph 9.5500 123.7700 0 285 | 보홀|薄荷岛|Bohol|ボホール | 해변과 초콜릿 힐, 안경원숭이 | Beaches, Chocolate Hills and tarsiers
A TAG 9.5731 123.7750 15 | 보홀팡라오공항|薄荷邦劳机场|Bohol–Panglao (TAG)|ボホール・パングラオ空港
S bh_s1 9.5490 123.7730 | 알로나 해변|阿罗娜海滩|Alona Beach|アロナビーチ | 리조트 · 공항 차 약 15분 | Resorts · about 15 min from the airport
Z bh_z1 | 팡라오 | Panglao
P bh_alona nature 9.5487 123.7735 2 o=A | 알로나 해변||Alona Beach| | 팡라오의 중심 해변 | Panglao's main beach
P bh_balicasag nature 9.5170 123.6830 5 am | 발리카삭 호핑||Balicasag island hopping| | 배 약 30~40분 · 스노클링 | Snorkelling, 30–40 min by boat
P bh_virgin nature 9.5583 123.7225 2 | 버진 아일랜드 (모래톱)|处女岛|Virgin Island sandbar|バージンアイランド | 썰물 모래톱 · 호핑 코스 | Sandbar on hopping tours
P bh_alona_food food 9.5484 123.7734 1 | 알로나 해변 식당가|阿罗纳海滩餐厅|Alona Beach Restaurants|アロナビーチ | 해변 해산물·바 | Beachfront seafood and bars
P bh_hinagdanan nature 9.6255 123.8009 0.5 | 히나그다난 동굴|希纳格达南洞|Hinagdanan Cave|ヒナグダナン洞窟 | 지하 호수 동굴 | Cave with an underground lagoon
P bh_dumaluan nature 9.5594 123.8077 1 | 두말루안 해변|杜马鲁安海滩|Dumaluan Beach|ドゥマルアンビーチ | 넓은 흰 모래 해변 | Wide white-sand beach
Z bh_z2 | 로복 | Loboc
P bh_loboc fun 9.6360 124.0310 1.5 lunch | 로복강||Loboc River| | 강을 따라 가는 배 투어 | Boat tour along the river
P bh_tarsier nature 9.6915 123.9526 1 o=9-16 | 안경원숭이 보호구역||Tarsier sanctuary| | 작은 안경원숭이를 보는 보호구역 | Sanctuary for tiny tarsiers
P bh_baclayon palace 9.6230 123.9125 0.5 | 바클라욘 성당|巴克拉永教堂|Baclayon Church|バクラヨン教会 | 오래된 산호석 성당 | Old coral-stone church
P bh_bloodcompact palace 9.6275 123.8792 0.25 | 혈맹 기념비|血盟纪念碑|Blood Compact Shrine|血盟記念碑 | 스페인-보홀 맹약 기념 | Spanish-Boholano pact monument
P bh_loboc_cruise food 9.6357 124.0303 1.5 | 로복강 런치 크루즈|罗博克河午餐游船|Loboc River Lunch Cruise|ロボック川ランチクルーズ | 배 위 뷔페 | Buffet on a river boat
Z bh_z3 | 내륙 | Inland
P bh_chocolate nature 9.7986 124.1672 1.5 o=6-18 | 초콜릿 힐||Chocolate Hills| | 둥근 언덕이 이어지는 전망 · 차 약 1시간 30분~2시간 | View over rows of rounded hills, 1.5–2 h by car
P bh_manmade nature 9.8400 124.0400 0.5 | 빌라르 맨메이드 숲|人造森林|Bilar Man-made Forest|人工林 | 마호가니 나무 터널 길 | Mahogany tree tunnel road
P bh_hanging fun 9.6500 124.0600 0.25 | 대나무 흔들다리|竹吊桥|Hanging Bamboo Bridge|竹の吊り橋 | 강 위 대나무 다리 | Bamboo bridge over the river

C clark ph 15.1850 120.5600 0 240 | 클락|克拉克|Clark|クラーク | 리조트와 화산 트레킹 | Resorts and a volcano trek
A CRK 15.1860 120.5603 15 | 클락공항|克拉克机场|Clark (CRK)|クラーク空港
S cl_s1 15.1830 120.5350 | 클락 프리포트|克拉克自由港|Clark Freeport|クラーク・フリーポート | 리조트 · 공항 차 약 10~20분 | Resorts · 10–20 min from the airport
Z cl_z1 | 클락·앙헬레스 | Clark & Angeles
P cl_freeport nature 15.1830 120.5350 2 | 클락 프리포트||Clark Freeport Zone| | 리조트와 골프장이 모인 구역 | Zone of resorts and golf courses
P cl_angeles food 15.1450 120.5880 1.5 dinner | 앙헬레스 시내||Angeles City| | 시내 식당가 · 차 약 15분 | Downtown restaurants, about 15 min by car
P cl_smclark shop 15.1676 120.5806 2 | SM 시티 클락||SM City Clark| | 공항 근처 대형 쇼핑몰 | Large mall near the airport
P cl_rosary palace 15.1385 120.5900 0.5 | 앙헬레스 홀리 로사리 성당||Holy Rosary Parish Church, Angeles| | 앙헬레스 시내의 옛 석조 성당 | Old stone church in Angeles
P cl_museum palace 15.1822 120.5269 1 | 클락 박물관||Clark Museum| | 클락 지역 역사 전시관 | Museum of Clark's local history
P cl_parade nature 15.1806 120.5233 1 eve | 클락 퍼레이드 그라운드||Clark Parade Grounds| | 넓은 잔디 광장 · 산책 | Broad lawn for an evening walk
P cl_museoangeles palace 15.1347 120.5910 0.75 | 앙헬레스 시 박물관||Museum of Angeles City| | 앙헬레스 지역 역사 박물관 · 성당 근처 | Local history museum near the church
P cl_aqua fun 15.1878 120.5000 3 | 아쿠아 플래닛||Aqua Planet| | 대형 워터파크 · 아이와 | Large water park for families
P cl_dino fun 15.2075 120.5450 1.5 | 다이노서 아일랜드||Dinosaurs Island| | 공룡 모형 테마파크 · 아이와 | Dinosaur-model theme park for kids
P cl_sisig food 15.1800 120.5500 1 | 클락 먹거리 (앙헬레스 시시그)|安吉利斯西西格|Angeles Sisig|アンヘレス・シシグ | 시시그 원조 도시 | Birthplace of sisig
P cl_puning fun 15.1704 120.4726 2 | 푸닝 온천|普宁温泉|Puning Hot Spring|プーニン温泉 | 화산 모래찜 온천 | Volcanic sand-bath spring
Z cl_z2 | 피나투보 | Pinatubo
P cl_pinatubo nature 15.1430 120.3500 7 am | 피나투보 화산||Mt. Pinatubo| | 분화구 호수 트레킹 · 차·4x4 약 2시간 | Crater-lake trek, about 2 h by car and 4x4
Z cl_z3 | 수빅 | Subic
P cl_subic nature 14.8200 120.2830 4 | 수빅||Subic Bay| | 해변과 프리포트 · 차 약 1시간 | Beach and freeport, about 1 h by car

C singapore sg 1.2903 103.8520 1 390 | 싱가포르|新加坡|Singapore|シンガポール | 마리나베이 야경과 정원, 센토사 | Marina Bay lights, gardens and Sentosa
A SIN 1.3644 103.9915 35 | 창이공항|樟宜机场|Changi (SIN)|チャンギ空港
S sg_s1 1.2850 103.8540 | 마리나베이|滨海湾|Marina Bay|マリーナベイ | MRT · 야경 도보 | MRT · night views on foot
S sg_s2 1.3040 103.8320 | 오차드|乌节路|Orchard|オーチャード | MRT 오차드역 · 쇼핑 | MRT Orchard · shopping
Z sg_z1 | 마리나베이 | Marina Bay
P sg_mbs night 1.2834 103.8607 1.5 night | 마리나베이샌즈|滨海湾金沙|Marina Bay Sands| | 옥상 전망대가 있는 호텔·쇼핑몰 | Hotel and mall with a rooftop deck
P sg_merlion nature 1.2868 103.8545 0.5 o=A | 멀라이언 공원|鱼尾狮公园|Merlion Park| | 멀라이언 상과 마리나베이 전망 | Merlion statue with a Marina Bay view
P sg_gardens nature 1.2816 103.8636 2 eve | 가든스 바이 더 베이|滨海湾花园|Gardens by the Bay| | 슈퍼트리와 온실 · 저녁 조명 쇼 | Supertrees and conservatories with an evening light show
P sg_laupasat food 1.2806 103.8505 1 lunch dinner | 라우파삿||Lau Pa Sat| | 금융가 호커센터 · 밤엔 사테 거리 | Hawker centre in the CBD, satay street at night
P sg_gluttons food 1.2895 103.8569 1 dinner | 글루턴스 베이||Makansutra Gluttons Bay| | 마리나 바닷가 노천 호커 | Open-air hawker stalls by Marina Bay
P sg_mbsshops shop 1.2840 103.8589 2 | 마리나베이샌즈 숍스||The Shoppes at Marina Bay Sands| | 명품 쇼핑몰 · 실내 운하 | Luxury mall with an indoor canal
P sg_helix palace 1.2875 103.8606 0.5 | 헬릭스 다리|双螺旋桥|Helix Bridge|ヘリックス橋 | DNA 모양 보행교 | DNA-shaped footbridge
P sg_esplanade palace 1.2896 103.8560 1 | 에스플러네이드|滨海艺术中心|Esplanade|エスプラネード | 두리안 모양 공연장 | Durian-shaped arts centre
P sg_nationalgallery palace 1.2903 103.8515 1.5 | 내셔널 갤러리 싱가포르|新加坡国家美术馆|National Gallery Singapore|ナショナル・ギャラリー | 동남아 미술관 | Southeast Asian art museum
P sg_clarkequay night 1.2888 103.8466 1 | 클락 키|克拉码头|Clarke Quay|クラーク・キー | 강변 밤 식당·바 | Riverside dining and bars
P sg_jewel shop 1.3602 103.9897 1.5 | 주얼 창이|星耀樟宜|Jewel Changi Airport|ジュエル・チャンギ | 공항 실내 폭포 | Indoor waterfall at the airport
P sg_fortcanning nature 1.2940 103.8460 1 | 포트 캐닝 공원|福康宁公园|Fort Canning Park|フォート・カニング公園 | 언덕 역사 공원 · 나선 계단 | Hilltop history park
P sg_southern nature 1.2761 103.8154 2 | 서던 리지스·헨더슨 웨이브|亨德森波浪桥|Southern Ridges & Henderson Waves|ヘンダーソン・ウェーブ | 나무 물결 다리 산책 | Wavy wooden bridge trail
P sg_satay food 1.2803 103.8500 1 | 사테 스트리트 (라우파삿 밤)|沙爹街|Satay Street|サテー・ストリート | 밤 사테 노점 | Night satay stalls
P sg_spectra night 1.2830 103.8590 0.5 | 스펙트라 레이저 쇼|光影水舞秀|Spectra Light & Water Show|スペクトラ | 매일 밤 무료 쇼 | Free nightly show
Z sg_z2 | 차이나타운·리틀인디아 | Chinatown & Little India
P sg_chinatown food 1.2836 103.8443 1.5 lunch | 차이나타운|牛车水|Chinatown| | 사원과 호커센터가 있는 거리 | Temples and hawker centres
P sg_india palace 1.3066 103.8518 1 | 리틀인디아|小印度|Little India| | 인도 문화 거리 | Indian cultural quarter
P sg_maxwell food 1.2794 103.8467 1 lunch | 맥스웰 푸드센터||Maxwell Food Centre| | 치킨라이스로 알려진 호커센터 | Hawker centre known for chicken rice
P sg_tiongbahru food 1.2852 103.8323 1 am | 티옹바루 시장||Tiong Bahru Market| | 동네 시장과 호커센터 | Neighbourhood market and hawker centre
P sg_tekka food 1.3062 103.8506 1 lunch | 테카 센터||Tekka Centre| | 리틀인디아의 시장·호커센터 | Market and hawker centre in Little India
P sg_chinatownfood food 1.2830 103.8440 1 dinner | 차이나타운 푸드 스트리트||Chinatown Food Street| | 스미스 스트리트 노천 식당가 | Open-air food street on Smith Street
P sg_bugis shop 1.3006 103.8549 1.5 | 부기스 스트리트||Bugis Street| | 저렴한 잡화·기념품 시장 | Market for cheap goods and souvenirs
P sg_haji shop 1.3012 103.8587 1 | 하지 레인·캄퐁글람||Haji Lane & Kampong Glam| | 벽화 골목의 편집숍·카페 | Mural lane of boutiques and cafés
P sg_buddha palace 1.2815 103.8442 0.75 | 불아사|佛牙寺|Buddha Tooth Relic Temple|仏牙寺 | 차이나타운 큰 사원 | Large Chinatown temple
P sg_sriveeramakali palace 1.3075 103.8524 0.5 | 스리 비라마칼리아만 사원|维拉玛卡里雅曼兴都庙|Sri Veeramakaliamman Temple|スリ・ヴィラマカリアマン寺院 | 리틀인디아 힌두 사원 | Hindu temple in Little India
P sg_sultan palace 1.3022 103.8590 0.5 | 술탄 모스크|苏丹回教堂|Sultan Mosque|サルタン・モスク | 황금 돔 모스크 | Golden-domed mosque
P sg_kampong nature 1.30506 103.8661 0.5 | 캄퐁 글람|甘榜格南|Kampong Glam|カンポン・グラム | 아랍 거리 벽화 골목 | Arab Street murals
P sg_chili food 1.2800 103.8437 1 | 칠리크랩·치킨라이스|辣椒螃蟹鸡饭|Chilli Crab & Chicken Rice|チリクラブ | 싱가포르 대표 음식 | Singapore classics
P sg_peranakan palace 1.2943 103.8491 1 | 페라나칸 박물관|土生华人博物馆|Peranakan Museum|プラナカン博物館 | 페라나칸 문화 | Peranakan culture
P sg_joochiat palace 1.3107 103.9031 1 | 주치앗·카통 숍하우스|如切加东|Joo Chiat & Katong Shophouses|ジョーチアット | 파스텔 숍하우스 | Pastel shophouses
P sg_haw_par palace 1.2825 103.7818 1 | 하우파빌라|虎豹别墅|Haw Par Villa|ハウ・パー・ヴィラ | 중국 신화 조각 공원 | Chinese mythology sculpture park
Z sg_z3 | 오차드 | Orchard
P sg_orchard shop 1.3040 103.8320 1.5 | 오차드 로드|乌节路|Orchard Road| | 쇼핑몰이 이어진 거리 | Avenue of shopping malls
P sg_newton food 1.3121 103.8393 1 dinner | 뉴턴 푸드센터||Newton Food Centre| | 해산물·사테 호커센터 | Hawker centre for seafood and satay
P sg_botanic nature 1.3146 103.8156 2 | 싱가포르 보타닉 가든|新加坡植物园|Singapore Botanic Gardens|シンガポール植物園 | 유네스코 정원 · 난 정원 | UNESCO garden with orchids
P sg_zoo fun 1.4037 103.7940 4 o=8.5-18 | 싱가포르 동물원·나이트 사파리|新加坡动物园|Singapore Zoo & Night Safari|シンガポール動物園 | 열대 동물원과 밤 사파리 | Rainforest zoo and night safari
P sg_dempsey food 1.3045 103.8101 1 | 뎀시 힐|登布西山|Dempsey Hill|デンプシーヒル | 숲속 식당·카페 | Restaurants in the greenery
P sg_macritchie nature 1.3440 103.8330 3 | 맥리치 저수지 트리톱 워크|麦里芝蓄水池|MacRitchie TreeTop Walk|マクリッチ貯水池 | 열대숲 현수교 | Rainforest suspension bridge
Z sg_z4 | 센토사 | Sentosa
P sg_sentosa fun 1.2494 103.8303 6 o=T | 센토사|圣淘沙|Sentosa| | 해변과 테마파크가 있는 섬 | Island of beaches and theme parks
P sg_vivo shop 1.2644 103.8230 2 | 비보시티||VivoCity| | 센토사 가는 길의 대형 쇼핑몰 | Large mall on the way to Sentosa
P sg_uss fun 1.2542 103.8227 6 | 유니버설 스튜디오 싱가포르|新加坡环球影城|Universal Studios Singapore|ユニバーサル・スタジオ・シンガポール | 센토사 테마파크 | Sentosa theme park
P sg_sea fun 1.2582 103.8204 2 | S.E.A. 아쿠아리움|SEA海洋馆|S.E.A. Aquarium|S.E.A.アクアリウム | 대형 수족관 | Large aquarium
P sg_siloso nature 1.2544 103.8133 1 | 실로소 비치|西乐索海滩|Siloso Beach|シロソビーチ | 센토사 해변 | Sentosa beach
P sg_skyline fun 1.2550 103.8173 1 | 스카이라인 루지 센토사|斜坡滑车|Skyline Luge Sentosa|スカイライン・リュージュ | 언덕 루지 | Hillside luge

C kualalumpur my 3.1516 101.7110 1 390 | 쿠알라룸푸르|吉隆坡|Kuala Lumpur|クアラルンプール | 트윈타워와 야시장, 바투동굴 | Twin Towers, a food street and Batu Caves
A KUL 2.7456 101.7099 30 | 쿠알라룸푸르공항|吉隆坡机场|Kuala Lumpur (KUL)|クアラルンプール空港
S kl_s1 3.1466 101.7113 | 부킷빈탕|武吉免登|Bukit Bintang|ブキッビンタン | 쇼핑·야시장 도보 | Shopping and food street on foot
S kl_s2 3.1579 101.7116 | KLCC|KLCC|KLCC|KLCC | 트윈타워 옆 | Beside the Twin Towers
Z kl_z1 | KLCC | KLCC
P kl_twin night 3.1579 101.7116 1.5 eve | 페트로나스 트윈타워·KLCC 공원|双子塔|Petronas Twin Towers & KLCC Park| | 쌍둥이 빌딩과 그 앞 공원 | The twin skyscrapers and the park below
P kl_klccpark nature 3.1556 101.7148 0.75 | KLCC 공원|KLCC公园|KLCC Park|KLCC公園 | 트윈타워 앞 분수 공원 | Fountain park below the towers
P kl_suria shop 3.1574 101.7124 1.5 | 수리아 KLCC|阳光广场|Suria KLCC|スリアKLCC | 트윈타워 아래 쇼핑몰 | Mall beneath the towers
P kl_kltower nature 3.1529 101.7038 1 | KL 타워|吉隆坡塔|KL Tower|KLタワー | 도시 전망 타워 | City observation tower
P kl_aquaria fun 3.1533 101.7131 1.5 | 아쿠아리아 KLCC|吉隆坡水族馆|Aquaria KLCC|アクアリアKLCC | 도심 수족관 | City aquarium
P kl_saloma nature 3.1609 101.7090 0.25 | 살로마 다리|萨洛马桥|Saloma Link|サロマ・リンク | 빛나는 보행교 | Glowing footbridge
Z kl_z2 | 부킷빈탕 | Bukit Bintang
P kl_bintang shop 3.1466 101.7113 1.5 | 부킷빈탕|武吉免登|Bukit Bintang| | 쇼핑몰이 모인 번화가 | Downtown of shopping malls
P kl_alor food 3.1458 101.7085 1.25 night dinner o=N | 잘란알로 야시장|亚罗街|Jalan Alor| | 저녁에 열리는 먹거리 거리 | Street-food strip that opens in the evening
P kl_pavilion shop 3.1492 101.7130 1.5 | 파빌리온 KL|柏威年|Pavilion Kuala Lumpur|パビリオンKL | 대형 쇼핑몰 | Large shopping mall
P kl_jalanalor_food food 3.1457 101.7086 1 | 잘란 알로 사테·해산물|亚罗街美食|Jalan Alor Satay|アロー通りグルメ | 사테·볶음면 노점 | Satay and noodle stalls
P kl_nasilemak food 3.1461 101.7115 0.5 | 나시르막·로티차나이|椰浆饭|Nasi Lemak & Roti Canai|ナシレマ | 말레이시아 대표 아침 | Malaysian breakfast classics
P kl_changkat night 3.1467 101.7094 1 | 창캇 부킷빈탕|章卡武吉免登|Changkat Bukit Bintang|チャンカット | 바·식당 거리 | Bar and dining street
Z kl_z3 | 올드타운 | Old town
P kl_merdeka palace 3.1478 101.6935 0.75 o=A | 메르데카 광장|独立广场|Merdeka Square| | 독립 광장과 옛 건물 | Independence Square and colonial buildings
P kl_chinatown shop 3.1440 101.6975 1 | 차이나타운|茨厂街|Chinatown (Petaling Street)| | 노점이 늘어선 시장 거리 | Market street lined with stalls
P kl_central shop 3.1446 101.6955 1 | 센트럴 마켓|中央艺术坊|Central Market|セントラルマーケット | 공예품 시장 | Craft market
P kl_mosque palace 3.1494 101.6965 0.75 | 마스지드 자멕|占美清真寺|Masjid Jamek|マスジッド・ジャメ | 두 강이 만나는 모스크 | Mosque at the river confluence
P kl_petaling night 3.1435 101.6977 1 | 페탈링 스트리트 야시장|茨厂街|Petaling Street|プタリン通り | 차이나타운 밤 시장 | Chinatown night market
P kl_islamic palace 3.1415 101.6899 1.5 | 이슬람 미술관|伊斯兰艺术馆|Islamic Arts Museum|イスラム美術館 | 이슬람 공예 박물관 | Islamic arts museum
P kl_railstation palace 3.1390 101.6940 0.5 | 옛 쿠알라룸푸르 역|吉隆坡旧火车站|Old Kuala Lumpur Railway Station|旧クアラルンプール駅 | 무어 양식 역사 | Moorish-style station
Z kl_z4 | 근교 | Day trips
P kl_batu palace 3.2379 101.6840 1.5 am | 바투동굴|黑风洞|Batu Caves| | 큰 계단과 동굴 사원 · 차 약 30분 | Cave temple up a long stairway, about 30 min by car
P kl_putrajaya palace 2.9361 101.6887 2 | 푸트라자야 핑크 모스크|布城粉红清真寺|Putra Mosque, Putrajaya|プトラモスク | 호숫가 분홍 모스크 | Pink mosque by the lake
P kl_genting fun 3.4237 101.7934 4 | 겐팅 하일랜드|云顶高原|Genting Highlands|ゲンティン・ハイランド | 고원 리조트·케이블카 | Hill resort with cable car
P kl_thean palace 3.1218 101.6876 0.75 o=8-20 | 천후궁|天后宫|Thean Hou Temple|天后宮 | 언덕 위 중국 사원 | Hilltop Chinese temple
P kl_fireflies nature 3.3513 101.2493 3 | 쿠알라 셀랑고르 반딧불|瓜拉雪兰莪萤火虫|Kuala Selangor Fireflies|クアラセランゴールの蛍 | 밤 배 반딧불 투어 | Night boat firefly tour

C kotakinabalu my 5.9804 116.0735 0 300 | 코타키나발루|亚庇|Kota Kinabalu|コタキナバル | 노을 해변과 섬, 키나발루 | Sunset beach, islands and Mt. Kinabalu
A BKI 5.9372 116.0512 15 | 코타키나발루공항|亚庇机场|Kota Kinabalu (BKI)|コタキナバル空港
S kk_s1 5.9790 116.0720 | 시내 워터프런트|市区海滨|Waterfront|ウォーターフロント | 야시장·선착장 도보 | Night market and jetty on foot
Z kk_z1 | 시내 | City
P kk_waterfront food 5.9795 116.0705 1.25 night dinner o=N | 워터프런트·야시장||Waterfront & night market| | 바닷가 식당가와 저녁 시장 | Seaside restaurants and an evening market
P kk_gaya food 5.9853 116.0779 1 | 가야 스트리트 선데이 마켓|加雅街星期天市集|Gaya Street Sunday Market|ガヤストリート | 일요일 아침 거리 시장 | Sunday morning street market
P kk_mosque palace 5.9958 116.1077 0.5 | 사바 주립 모스크 (물 위 모스크)|城市清真寺|Kota Kinabalu City Mosque|コタキナバル市立モスク | 호수 위에 떠 있는 듯한 모스크 | Mosque that seems to float on a lake
P kk_signal nature 5.9856 116.0791 0.5 | 시그널 힐 전망대|信号山|Signal Hill Observatory|シグナルヒル | 시내와 섬 전망 | View over town and islands
P kk_imago shop 5.9709 116.0664 1.5 | 이마고 쇼핑몰|IMAGO购物中心|Imago Shopping Mall|イマゴモール | 대형 쇼핑몰 | Large shopping mall
P kk_seafood food 5.9810 116.0730 1 | 필리피노 마켓 해산물|菲律宾市场海鲜|Filipino Market Seafood|フィリピーノマーケット | 해변 해산물 바비큐 | Seaside seafood barbecue
P kk_nightmarket food 5.9816 116.0720 1 | 코타키나발루 야시장|亚庇夜市|Kota Kinabalu Night Market|コタキナバル夜市 | 해변 야시장 | Seaside night market
P kk_jesselton palace 5.9899 116.0792 0.5 | 제셀턴 포인트|杰斯顿码头|Jesselton Point|ジェッセルトン・ポイント | 섬 배 터미널 | Island ferry terminal
P kk_handicraft shop 5.9820 116.0740 1 | 수공예 시장|手工艺市场|Handicraft Market|ハンディクラフト・マーケット | 진주·기념품 시장 | Pearls and souvenirs
Z kk_z2 | 탄중아루 | Tanjung Aru
P kk_aru nature 5.9460 116.0460 1.5 eve o=A | 탄중아루 해변||Tanjung Aru Beach| | 노을로 알려진 해변 · 차 약 15분 | Beach known for sunsets, about 15 min by car
P kk_aru_food food 5.9357 116.0467 1 | 탄중아루 노을 먹거리|丹绒亚路|Tanjung Aru Sunset Food|タンジュンアル | 해변 노점 | Beach food stalls
Z kk_z3 | 해양공원 | Marine park
P kk_sapi nature 6.0090 116.0040 3 am | 사피섬||Sapi Island| | 배 약 15~20분 · 스노클링 | Snorkelling, 15–20 min by boat
P kk_manukan nature 5.9730 116.0020 3 am | 마누칸섬||Manukan Island| | 해양공원의 해변 섬 | Beach island in the marine park
P kk_island_hop nature 5.9667 116.0000 4 | 툰쿠 압둘 라만 해양공원|东姑阿都拉曼海洋公园|Tunku Abdul Rahman Park|トゥンク・アブドゥル・ラーマン公園 | 섬 호핑 · 스노클링 | Island hopping and snorkelling
Z kk_z4 | 키나발루 | Kinabalu
P kk_kinabalu nature 6.0060 116.5420 4 | 키나발루 국립공원||Kinabalu Park| | 산기슭 국립공원 · 차 약 2시간 | National park at the mountain's foot, about 2 h by car
P kk_poring nature 6.0480 116.7023 2 | 포링 온천|波令温泉|Poring Hot Springs|ポーリン温泉 | 정글 온천·캐노피 | Jungle hot springs and canopy walk
P kk_mari palace 5.9737 116.2038 2 | 마리마리 문화 마을|马里马里文化村|Mari Mari Cultural Village|マリマリ文化村 | 보르네오 부족 문화 | Borneo tribal culture

C guam gu 13.5120 144.8030 0 270 | 괌|关岛|Guam|グアム | 투몬 해변과 쇼핑, 남부 드라이브 | Tumon beach, shopping and a southern drive
A GUM 13.4834 144.7960 15 | 괌공항|关岛机场|Guam (GUM)|グアム空港
S gm_s1 13.5120 144.8030 | 투몬|杜梦湾|Tumon|タモン | 호텔 지구 · 공항 차 약 15분 | Hotel district · about 15 min from the airport
Z gm_z1 | 투몬 | Tumon
P gm_beach nature 13.5130 144.8040 2 o=A | 투몬 비치||Tumon Beach| | 호텔 앞 얕은 해변 | Shallow beach in front of the hotels
P gm_shop shop 13.5146 144.8055 1.5 | 투몬 쇼핑몰||Tumon shopping| | 호텔 지구의 쇼핑몰 | Malls in the hotel district
P gm_gpo shop 13.4895 144.7817 1.5 | 괌 프리미어 아울렛|关岛奥特莱斯|Guam Premier Outlets|グアム・プレミア・アウトレット | 아울렛 쇼핑몰 | Outlet mall
P gm_micronesia shop 13.5204 144.8175 1.5 | 마이크로네시아 몰|密克罗尼西亚购物中心|Micronesia Mall|マイクロネシアモール | 괌 최대 쇼핑몰 | Guam's largest mall
P gm_ypao nature 13.5042 144.7893 1 | 이파오 비치 공원|伊帕奥海滩|Ypao Beach Park|イパオビーチ | 스노클링 해변 공원 | Snorkelling beach park
P gm_fishmarket fun 13.4691 144.7050 0.75 | 괌 피시 아이 해양공원|鱼眼海洋公园|Fish Eye Marine Park|フィッシュアイ | 바다 속 전망대 | Underwater observatory
P gm_tumon_food food 13.5149 144.8044 1 | 괌 바비큐 (레드라이스)|关岛烧烤|Guam BBQ & Red Rice|グアムBBQ | 차모로식 바비큐 | Chamorro-style barbecue
P gm_tumon_night night 13.5130 144.8060 1 | 투몬 밤거리 (플레저 아일랜드)|杜梦夜生活|Pleasure Island, Tumon|プレジャーアイランド | 쇼·식당 거리 | Shows and restaurants
P gm_sandcastle fun 13.5149 144.8044 1.5 | 괌 디너쇼|关岛晚餐秀|Guam Dinner Shows|ディナーショー | 폴리네시안 디너쇼 | Polynesian dinner show
Z gm_z2 | 북부 | North
P gm_lovers nature 13.5350 144.8020 0.75 eve | 사랑의 절벽||Two Lovers Point| | 바다를 내려다보는 절벽 전망대 | Clifftop lookout over the sea
P gm_ritidian nature 13.6505 144.8623 2 | 리티디안 포인트|里蒂迪安角|Ritidian Point|リティディアン・ポイント | 북쪽 끝 야생 해변 | Wild beach at the northern tip
Z gm_z3 | 하갓냐 | Hagatna
P gm_chamorro food 13.4770 144.7530 1.5 night dinner o=N x=0,1,2,4,5,6 | 차모로 빌리지 야시장||Chamorro Village Night Market| | 보통 수요일 저녁에 열리는 야시장 | Night market usually held on Wednesday evenings
P gm_plaza palace 13.4738 144.7515 0.5 | 스페인 광장·아가나 대성당|西班牙广场|Plaza de España & Cathedral|スペイン広場 | 스페인 시대 광장 | Spanish-era plaza
P gm_latte palace 13.4723 144.7513 0.25 | 라테 스톤 공원|拿铁石公园|Latte Stone Park|ラッテ・ストーン公園 | 차모로 돌기둥 | Ancient Chamorro stone pillars
P gm_chamorro_food food 13.4750 144.7530 1 | 차모로 빌리지 수요 야시장|查莫罗夜市|Chamorro Village Wednesday Night Market|チャモロ・ナイトマーケット | 수요일 밤 바비큐 | Wednesday night BBQ market
Z gm_z4 | 남부 | South
P gm_inarajan nature 13.2730 144.7480 1.5 | 이나라한 자연 풀||Inarajan Natural Pool| | 바위로 둘러싸인 천연 수영장 · 차 약 1시간 | Rock-enclosed natural pool, about 1 h by car
P gm_umatac palace 13.2947 144.6610 0.5 | 우마탁 마을·솔레다드 요새|乌马塔克|Umatac & Fort Soledad|ウマタック | 스페인 요새 언덕 | Spanish fort on a hill

C saipan mp 15.2130 145.7200 0 270 | 사이판|塞班|Saipan|サイパン | 맑은 바다와 마나가하섬 | Clear water and Managaha Island
A SPN 15.1190 145.7290 20 | 사이판공항|塞班机场|Saipan (SPN)|サイパン空港
S sn_s1 15.2130 145.7200 | 가라판|加拉班|Garapan|ガラパン | 시내 · 공항 차 약 20분 | Town centre · about 20 min from the airport
Z sn_z1 | 가라판 | Garapan
P sn_micro nature 15.2190 145.7170 1.5 eve o=A | 마이크로 비치||Micro Beach| | 가라판 앞 얕은 해변 | Shallow beach in front of Garapan
P sn_garapan shop 15.2125 145.7190 1 | 가라판 시내||Garapan| | 식당과 상점이 모인 시내 | Town centre of restaurants and shops
P sn_memorial palace 15.2205 145.7215 1 | 아메리칸 메모리얼 파크||American Memorial Park| | 2차 대전 기념 공원 · 가라판 바로 옆 | WWII memorial park next to Garapan
P sn_sugar palace 15.2016 145.7216 0.5 | 슈가킹 공원||Sugar King Park| | 옛 사탕수수 산업 기념 공원 | Park remembering the old sugar industry
P sn_garapan_market food 15.2095 145.7216 1 | 가라판 스트리트 마켓|加拉班街市|Garapan Street Market|ガラパン・ストリートマーケット | 목요일 저녁 먹거리 장터 | Thursday evening food market
P sn_dfs shop 15.2102 145.7181 1 | 가라판 쇼핑 거리|加拉班购物|Garapan Shopping|ガラパン | 면세점·기념품 | Duty free and souvenirs
P sn_paupau nature 15.2526 145.7766 1 | 파우파우 비치|帕乌帕乌海滩|Pau Pau Beach|パウパウビーチ | 조용한 스노클링 해변 | Quiet snorkelling beach
P sn_food food 15.2110 145.7180 1 | 사이판 바비큐·해산물|塞班烧烤|Saipan BBQ & Seafood|サイパンBBQ | 해변 바비큐 | Beach barbecue
Z sn_z2 | 마나가하섬 | Managaha
P sn_managaha nature 15.2410 145.7130 4 am | 마나가하섬||Managaha Island| | 배 약 15분 · 스노클링 해변 | Snorkelling beach, about 15 min by boat
Z sn_z3 | 북부 | North
P sn_north nature 15.2853 145.8156 2 | 북부(만세절벽·새섬·그로토)||North coast (Banzai Cliff, Bird Island, Grotto)| | 차로 도는 북부 해안 전망 · 약 30분 | Coastal lookouts on a northern drive, about 30 min away
P sn_lastcmd palace 15.2808 145.8057 0.5 | 라스트 커맨드 포스트||Last Command Post| | 2차 대전 일본군 마지막 사령부 터 | Site of the last Japanese command post in WWII
P sn_tapochau nature 15.1820 145.7430 1 am | 타포차우산||Mount Tapochau| | 섬 가장 높은 곳 · 섬 전체 전망 · 차 | Island's highest point with a full view, by car
P sn_grotto nature 15.2604 145.8237 1.5 | 그로토|蓝洞|The Grotto|グロット | 다이빙 명소 바다 동굴 | Sea cave famous for diving
P sn_bonzai nature 15.2773 145.7991 0.5 | 반자이 절벽|万岁崖|Banzai Cliff|バンザイクリフ | 북쪽 끝 바다 절벽 | Northern sea cliff
Z sn_z4 | 남부 | South
P sn_ladder nature 15.1050 145.7140 1 | 래더 비치||Ladder Beach| | 절벽 아래 작은 해변 · 공항 가까움 | Small cove beach under cliffs near the airport
P sn_obyan nature 15.1080 145.7350 1.5 am | 오비안 비치||Obyan Beach| | 남부의 맑은 해변 · 스노클링 | Clear southern beach for snorkelling
P sn_birdisland nature 15.2554 145.8104 0.5 | 버드 아일랜드 전망대|鸟岛|Bird Island Lookout|バードアイランド | 바다 새 섬 전망 | Lookout over a seabird islet
C bali id -8.6500 115.2000 0 420 | 발리|巴厘岛|Bali|バリ島 | 우붓의 논과 사원, 남부 해변과 노을 | Ubud rice terraces, temples and southern beaches
A DPS -8.7482 115.1675 40 | 응우라라이공항(덴파사르)|伍拉莱机场|Denpasar (DPS)|デンパサール空港
S bl_s1 -8.5069 115.2625 | 우붓|乌布|Ubud|ウブド | 우붓 시장·몽키 포레스트 걸어서 | Walk to Ubud market & Monkey Forest
S bl_s2 -8.6913 115.1586 | 스미냑|水明漾|Seminyak|スミニャック | 해변 카페·노을 | Beach cafés and sunsets
S bl_s3 -8.7766 115.1665 | 짐바란|金巴兰|Jimbaran|ジンバラン | 공항 가까움 · 울루와투 이동 | Near the airport and Uluwatu
Z bl_z1 | 우붓 | Ubud
P bl_monkey nature -8.5188 115.2585 1 am o=D | 몽키 포레스트||Sacred Monkey Forest Sanctuary|モンキーフォレスト | 원숭이가 사는 숲속 사원 · 우붓 중심가 | Forest temple full of monkeys in central Ubud
P bl_ubudmarket shop -8.5069 115.2625 1 o=S | 우붓 시장||Ubud Art Market|ウブド市場 | 공예품·기념품 시장 · 왕궁 맞은편 | Crafts and souvenirs opposite the palace
P bl_tegallalang nature -8.4317 115.2795 1.5 am o=D | 뜨갈랄랑 계단식 논||Tegallalang Rice Terraces|テガララン棚田 | 우붓 북쪽 계단식 논 산책 | Terraced rice fields north of Ubud
P bl_palace palace -8.5070 115.2627 0.5 | 우붓 왕궁|乌布王宫|Ubud Palace|ウブド王宮 | 저녁 전통 무용 공연 | Evening traditional dance shows
P bl_campuhan nature -8.5035 115.2548 1 | 짬뿌한 능선 산책로|坎普汉山脊步道|Campuhan Ridge Walk|チャンプアン・リッジウォーク | 언덕 능선 산책 | Easy ridge walk
P bl_tirta palace -8.4144 115.3160 1 | 띠르따 엠풀 사원|圣泉寺|Tirta Empul|ティルタ・エンプル | 성스러운 샘물 사원 | Holy spring water temple
P bl_saraswati palace -8.5059 115.2615 0.5 | 사라스와티 사원|萨拉斯瓦蒂神庙|Saraswati Temple|サラスワティ寺院 | 연꽃 연못 사원 | Lotus pond temple
P bl_goagajah palace -8.5234 115.2870 0.75 | 고아 가자|象窟|Goa Gajah|ゴア・ガジャ | 코끼리 동굴 유적 | Elephant Cave ruins
P bl_babiguling food -8.5070 115.2620 0.75 | 바비굴링 (돼지 통구이)|烤乳猪|Babi Guling|バビグリン | 발리 명물 | Bali specialty
P bl_ubud_art palace -8.5229 115.2648 1 | 우붓 미술관 (아궁 라이)|阿贡莱艺术博物馆|ARMA Museum|ARMA美術館 | 발리 회화 미술관 | Balinese painting museum
P bl_ubud_food food -8.5100 115.2630 0.75 | 나시짬뿌르·커피 루왁|印尼杂饭|Nasi Campur & Bali Coffee|ナシチャンプル | 발리 가정식 | Balinese mixed rice
P bl_swing fun -8.4905 115.2401 1 | 발리 스윙 (정글 그네)|巴厘岛秋千|Bali Swing|バリ・スウィング | 계곡 위 그네 | Jungle swing over a valley
P bali_tegenungan_waterfall nature -8.5752 115.2907 1 | 뜨그눙안 폭포|德格嫩甘瀑布|Tegenungan Waterfall|トゥグヌンガン滝 | 우붓에서 가까운 폭포 | Waterfall close to Ubud
P bali_besakih_temple palace -8.3744 115.4509 2 | 베사끼 사원|百沙基母庙|Besakih Temple|ブサキ寺院 | 아궁산 자락 발리의 어머니 사원 | Bali's mother temple on Mount Agung
P bali_ulun_danu_beratan palace -8.2753 115.1664 1 | 울룬다누 브라탄 사원|乌伦达努水神庙|Ulun Danu Beratan Temple|ウルン・ダヌ・ブラタン寺院 | 호수 위에 떠 있는 듯한 사원 | Temple that seems to float on a lake
P bali_lempuyang_temple palace -8.3915 115.6313 2 am | 렘푸양 사원|兰普扬寺|Lempuyang Temple|レンプヤン寺院 | 아궁산이 보이는 천국의 문 | Gates of Heaven framing Mount Agung
P bali_jatiluwih_rice_terraces nature -8.3702 115.1312 1.5 | 자띨루위 계단식 논|贾蒂卢维梯田|Jatiluwih Rice Terraces|ジャティルウィ棚田 | 유네스코 유산의 드넓은 논 | Vast UNESCO-listed rice terraces
P bali_mount_batur nature -8.2389 115.3775 5 am | 바투르 화산|巴杜尔火山|Mount Batur|バトゥール山 | 해돋이 산행으로 이름난 화산 | Volcano known for sunrise hikes
P bali_tirta_gangga palace -8.4119 115.5875 1 | 띠르따 강가|水宫|Tirta Gangga|ティルタ・ガンガ | 잉어 연못이 있는 물의 궁전 | Water palace with koi ponds
P bali_bali_safari_park fun -8.5810 115.3441 5 o=T | 발리 사파리|巴厘岛野生动物园|Bali Safari Park|バリサファリ | 차를 타고 동물을 보는 공원 | Safari rides and animal shows
P bali_taman_ayun_temple palace -8.5416 115.1726 .75 | 따만 아윤 사원|母神庙|Taman Ayun Temple|タマン・アユン寺院 | 해자로 둘러싸인 왕실 사원 | Royal temple surrounded by a moat
P bali_sekumpul_waterfall nature -8.1778 115.1827 3 | 스꿈뿔 폭포|塞昆普尔瀑布|Sekumpul Waterfall|スクンプル滝 | 북부 계곡의 여러 갈래 폭포 | Cluster of falls in the north
P bali_penglipuran_village palace -8.4220 115.3590 1 o=8-18.5 | 뻥리뿌란 전통마을|竹林村|Penglipuran Village|ペングリプラン村 | 대숲 옆 깔끔한 전통 마을 | Tidy traditional village by a bamboo forest
Z bl_z2 | 남부 해안 | South coast
P bl_uluwatu palace -8.8291 115.0849 2 eve o=A | 울루와투 사원||Uluwatu Temple|ウルワツ寺院 | 절벽 위 사원 · 해 질 무렵 케착 댄스 | Cliff-top temple with a sunset Kecak dance
P bl_jimbaran nature -8.7809 115.1639 1.5 eve | 짐바란 해변||Jimbaran Beach|ジンバランビーチ | 노을과 해산물 저녁으로 알려진 해변 | Sunset beach known for seafood dinners
P bl_tanahlot palace -8.6212 115.0869 1 | 따나롯 사원|海神庙|Tanah Lot Temple|タナロット寺院 | 바다 바위 위 사원 · 노을 | Sea-rock temple at sunset
P bl_jimbaran_food food -8.7834 115.1594 1.5 | 짐바란 해산물 바비큐|金巴兰海鲜|Jimbaran Seafood|ジンバラン・シーフード | 해변 노을 해산물 | Beach seafood at sunset
P bl_kecak night -8.8290 115.0850 1 | 울루와투 께짝 댄스|情人崖火舞|Uluwatu Kecak Dance|ケチャックダンス | 절벽 노을 공연 | Clifftop sunset dance
P bl_gwk palace -8.8104 115.1668 1.5 | GWK 문화공원|GWK文化公园|Garuda Wisnu Kencana Park|GWK文化公園 | 거대 가루다 동상 | Giant Garuda statue
P bl_padang nature -8.8112 115.1036 1 | 빠당빠당 해변|帕当帕当海滩|Padang Padang Beach|パダンパダン・ビーチ | 바위 사이 작은 해변 | Cove beach between rocks
P bali_nusa_dua_beach nature -8.8025 115.2275 1.5 | 누사두아 해변|努沙杜瓦海滩|Nusa Dua Beach|ヌサドゥアビーチ | 리조트가 모인 잔잔한 바다 | Calm waters along the resort strip
P bali_melasti_beach nature -8.8483 115.1576 1.5 eve | 멜라스티 해변|梅拉斯蒂海滩|Melasti Beach|ムラスティビーチ | 절벽 길로 내려가는 하얀 해변 | White beach below limestone cliffs
Z bl_z3 | 스미냑 | Seminyak
P bl_seminyak nature -8.6913 115.1586 1.5 eve | 스미냑 해변||Seminyak Beach|スミニャックビーチ | 해변 카페와 노을 | Beach cafés and sunsets
P bl_kuta nature -8.7182 115.1688 1 | 꾸따 해변|库塔海滩|Kuta Beach|クタビーチ | 서핑 해변 | Surf beach
P bl_canggu nature -8.6600 115.1307 1.5 | 짱구 해변|仓古海滩|Canggu Beach|チャングービーチ | 서핑·카페 마을 | Surf and café village
P bali_sanur_beach nature -8.6946 115.2606 1.5 am | 사누르 해변|沙努尔海滩|Sanur Beach|サヌールビーチ | 자전거길이 있는 잔잔한 해변 | Calm beach with a bike path
Z bl_z4 | 누사페니다 | Nusa Penida
P bl_kelingking nature -8.7505 115.4743 6 | 누사페니다 켈링킹 해변||Kelingking Beach, Nusa Penida|クリンキンビーチ | 사누르에서 스피드보트로 가는 절벽 해변 | Cliff beach reached by speedboat from Sanur
P bl_crystalbay nature -8.7155 115.4575 2 | 크리스탈 베이 (누사페니다)|水晶湾|Crystal Bay, Nusa Penida|クリスタルベイ | 스노클링 만 | Snorkelling bay
P bali_nusa_lembongan nature -8.6818 115.4511 6 | 누사렘봉안|蓝梦岛|Nusa Lembongan|レンボンガン島 | 맹그로브와 데블스 티어 | Mangroves and Devil's Tear
P bali_goa_lawah_temple palace -8.5516 115.4688 .5 | 고아라와 사원|蝙蝠洞寺|Goa Lawah Temple|ゴア・ラワ寺院 | 박쥐 동굴 앞의 바다 사원 | Sea temple at a bat cave

C qingdao cn 36.0670 120.3500 1 90 | 칭다오|青岛|Qingdao|青島 | 독일풍 옛 시가지와 맥주, 바닷가 산책 | German-era old town, beer and seaside walks
A TAO 36.3620 120.0880 60 | 칭다오 자오둥공항|青岛胶东机场|Qingdao Jiaodong (TAO)|青島膠東空港
S qd_s1 36.0650 120.3190 | 잔교·중산루|栈桥·中山路|Zhanqiao & Zhongshan Rd|桟橋・中山路 | 옛 시가지 걸어서 · 지하철 3호선 | Old town on foot · Metro Line 3
S qd_s2 36.0623 120.3846 | 5·4광장|五四广场|May Fourth Square|五四広場 | 신시가지 바닷가 · 지하철 2·3호선 | New town seafront · Metro Lines 2 & 3
Z qd_z1 | 옛 시가지 | Old town
P qd_zhanqiao night 36.0617 120.3178 0.75 eve o=A | 잔교|栈桥|Zhanqiao Pier|桟橋 | 바다로 뻗은 옛 부두와 회란각 | Old pier stretching into the bay
P qd_church palace 36.0679 120.3170 0.75 | 천주교당|天主教堂|St. Michael's Cathedral|天主教堂 | 두 첨탑의 성당 · 옛 독일 거리 | Twin-spired cathedral in the German quarter
P qd_pichaiyuan food 36.07128 120.31293 1 dinner o=N | 피차위안|劈柴院|Pichaiyuan Food Street|劈柴院 | 1902년부터 이어진 먹자골목 | Food lane dating from 1902
P qd_taidong food 36.0870 120.3570 1 | 타이둥 보행가 야시장|台东步行街|Taidong Pedestrian Street|台東歩行街 | 야시장·먹거리 거리 | Night market food street
P qd_xinhaoshan nature 36.0663 120.3264 0.75 | 신호산 공원|信号山公园|Signal Hill Park|信号山公園 | 붉은 지붕 옛 시가 전망 | Views over red-roofed old town
P qd_badaguan2 palace 36.0620 120.3500 0.5 | 독일 총독부 구관|德国总督楼|Former German Governor's Residence|ドイツ総督楼 | 독일식 옛 관저 | German-era residence
P qd_church2 palace 36.0670 120.3200 0.5 | 기독교당|基督教堂|Qingdao Protestant Church|基督教堂 | 독일식 시계탑 교회 | German-style church with clock tower
P qd_dumpling food 36.0663 120.3778 0.75 | 칭다오 해산물 만두|海鲜饺子|Qingdao Seafood Dumplings|海鮮餃子 | 바지락·새우 만두 | Clam and shrimp dumplings
P qd_coffee shop 36.0604 120.3255 0.5 | 다쉐루 옛 거리 카페|大学路|Daxue Road Cafés|大学路 | 붉은 담 카페 거리 | Red-wall café street
Z qd_z2 | 맥주 거리 | Beer street
P qd_beer fun 36.07897 120.34166 1.75 o=D | 칭다오 맥주 박물관|青岛啤酒博物馆|Tsingtao Beer Museum|青島ビール博物館 | 옛 양조장 전시와 원장 맥주 시음 | Old brewery exhibits with a fresh-beer tasting
P qd_beerstreet food 36.0787 120.3424 1 | 칭다오 맥주 거리|青岛啤酒街|Qingdao Beer Street|青島ビール街 | 생맥주 식당가 | Draught beer restaurants
P qd_beerfest fun 36.0790 120.3426 1 | 칭다오 맥주 박물관 시음|青岛啤酒博物馆|Tsingtao Beer Tasting|青島ビール試飲 | 생맥주 시음 | Fresh beer tasting
Z qd_z3 | 해안 | Seafront
P qd_badaguan nature 36.0553 120.3497 1.5 | 팔대관|八大关|Badaguan|八大関 | 옛 별장 거리 · 가로수 산책 | Villa district with tree-lined streets
P qd_54 night 36.0623 120.3846 1 night | 5·4광장|五四广场|May Fourth Square|五四広場 | 붉은 횃불 조형물과 해안 야경 | Red 'May Wind' sculpture and seafront lights
P qd_olympic nature 36.05569 120.38716 0.75 | 칭다오 올림픽 요트센터|奥帆中心|Olympic Sailing Center|オリンピックセーリングセンター | 요트 항구 야경 | Yacht harbour at night
P qd_seafood food 36.0640 120.3800 1 | 칭다오 해산물 시장|青岛海鲜市场|Qingdao Seafood Market|青島海鮮市場 | 조개·꼬치 먹거리 | Clams and skewers
P qd_shilaoren nature 36.0930 120.4599 1 | 스라오런 해수욕장|石老人海水浴场|Shilaoren Beach|石老人海水浴場 | 바다 바위 해변 | Beach with a sea stack
P qd_aquarium fun 36.0569 120.3308 1.5 | 칭다오 해저세계|青岛海底世界|Qingdao Underwater World|青島海底世界 | 해저 터널 수족관 | Underwater tunnel aquarium
Z qd_z4 | 근교 | Day trips
P qd_laoshan nature 36.1630 120.6200 5 | 라오산|崂山|Mount Laoshan|嶗山 | 바다를 낀 도교 명산 · 차 약 1시간 | Taoist mountain by the sea, about an hour by car
P qd_jimo fun 36.3885 120.4630 1.5 | 지모 고성|即墨古城|Jimo Ancient Town|即墨古城 | 복원 옛 성읍 | Restored old walled town

C phuket th 7.8804 98.3923 0 380 | 푸켓|普吉岛|Phuket|プーケット | 안다만해 해변과 올드타운, 섬 투어 | Andaman beaches, an old town and island trips
A HKT 8.1132 98.3169 45 | 푸켓공항|普吉机场|Phuket (HKT)|プーケット空港
S pk_s1 7.8960 98.2960 | 빠통|芭东|Patong|パトン | 해변·밤거리 걸어서 | Beach and nightlife on foot
S pk_s2 7.8840 98.3880 | 푸켓 타운|普吉镇|Phuket Town|プーケットタウン | 올드타운·라사다 항 가까움 | Near the old town and Rassada Pier
Z pk_z1 | 서해안 해변 | West-coast beaches
P pk_patong nature 7.8960 98.2960 3 eve o=A | 빠통 비치|芭东海滩|Patong Beach|パトンビーチ | 푸켓 대표 해변 · 방라 로드 밤거리 | Phuket's main beach and Bangla Road nightlife
P pk_karon nature 7.8440 98.2946 3 o=A | 까론 비치|卡伦海滩|Karon Beach|カロンビーチ | 빠통보다 조용한 서해안 해변 | Quieter west-coast beach south of Patong
P pk_bangla night 7.8932 98.2981 1 | 방라 로드|邦拉路|Bangla Road|バングラ通り | 빠통 밤거리 | Patong nightlife street
P pk_jungceylon shop 7.8911 98.2998 1.5 | 정실론 쇼핑몰|江西冷|Jungceylon|ジャンセイロン | 빠통 쇼핑몰 | Patong shopping mall
P pk_kata nature 7.8190 98.2985 1 | 카따 비치|卡塔海滩|Kata Beach|カタビーチ | 서핑·해수욕 해변 | Surf and swimming beach
P pk_freedom nature 7.8748 98.2756 3 | 프리덤 비치|自由海滩|Freedom Beach|フリーダムビーチ | 배로 가는 맑은 해변 | Clear beach reached by boat
P pk_seafood food 7.8914 98.3015 1 | 빠통 해산물 시장 (반잔)|班赞海鲜市场|Banzaan Fresh Market Seafood|バンザン市場 | 해산물 골라 요리 | Pick-and-cook seafood
Z pk_z2 | 푸켓 타운 | Phuket Town
P pk_oldtown shop 7.8840 98.3880 2 eve o=S | 푸켓 올드타운|普吉老城|Phuket Old Town|プーケット・オールドタウン | 시노-포르투갈 건물 거리 · 일요일 워킹스트리트 | Sino-Portuguese streets and a Sunday walking street
P pk_sunday food 7.8840 98.3870 1 | 푸켓 올드타운 일요 야시장|普吉老城周日夜市|Phuket Sunday Walking Street|日曜ナイトマーケット | 탈랑 거리 일요 시장 | Sunday market on Thalang Road
P pk_chalong palace 7.8463 98.3375 0.75 | 왓 찰롱|查龙寺|Wat Chalong|ワット・チャロン | 푸켓 대표 사원 | Phuket's main temple
P pk_chillva night 7.9073 98.3735 1 | 칠바 마켓|Chillva夜市|Chillva Market|チルバマーケット | 컨테이너 야시장 | Container night market
P pk_mookhaimarket food 7.8848 98.3892 1 | 푸켓 올드타운 먹거리|普吉老城美食|Phuket Old Town Food|プーケット旧市街グルメ | 미 홋켄·딤섬 아침 | Hokkien noodles and dim sum
P pk_trickeye fun 7.8834 98.3926 1 | 푸켓 트릭아이 뮤지엄|普吉3D博物馆|Phuket Trickeye Museum|プーケット・トリックアイ | 착시 미술관 | Illusion art museum
P pk_rang nature 7.8924 98.3802 0.5 | 랑 힐 전망대|朗山观景台|Rang Hill Viewpoint|ラン・ヒル | 올드타운 전망 | View over Old Town
P pk_simon fun 7.8789 98.2921 1.5 | 사이먼 카바레|西蒙人妖秀|Simon Cabaret|サイモン・キャバレー | 카바레 공연 | Cabaret show
Z pk_z3 | 남부 언덕·곶 | South hills & cape
P pk_bigbuddha palace 7.8277 98.3128 1 am o=D | 빅 부다|普吉大佛|Big Buddha|ビッグブッダ | 언덕 위 대형 불상과 전망 | Hilltop Buddha statue with views
P pk_promthep nature 7.7620 98.3055 1 eve o=A | 프롬텝 곶|神仙半岛|Promthep Cape|プロムテープ岬 | 섬 남쪽 끝 노을 전망 | Sunset viewpoint at the island's southern tip
P pk_karon_view nature 7.7973 98.3022 0.5 | 카론 뷰포인트|卡伦观景点|Karon Viewpoint|カロン・ビューポイント | 세 해변 전망 | View over three bays
P pk_naiharn nature 7.7757 98.3058 1 | 나이한 비치|奈汉海滩|Nai Harn Beach|ナイハーンビーチ | 조용한 남쪽 해변 | Quiet southern beach
Z pk_z4 | 섬 투어 | Island trips
P pk_phiphi nature 7.7407 98.7784 8 | 피피섬|皮皮岛|Phi Phi Islands|ピピ島 | 라사다 항 등에서 배로 가는 국립공원 섬 · 마야 베이 | National park islands by boat, including Maya Bay
P pk_phangnga nature 8.2750 98.5010 8 | 팡아만|攀牙湾|Phang Nga Bay|パンガー湾 | 석회암 섬 사이 카누·보트 투어 | Boat and canoe trips among limestone islets
P pk_jamesbond nature 8.2754 98.5006 5 | 제임스 본드 섬|詹姆斯邦德岛|James Bond Island|ジェームズボンド島 | 팡아만 바위섬 | Limestone islet in Phang Nga Bay
P pk_khai nature 7.8913 98.5152 4 | 카이섬|开岛|Khai Islands|カイ島 | 가까운 섬 스노클링 | Nearby snorkelling islands

C nagasaki jp 32.7503 129.8779 1 80 | 나가사키|长崎|Nagasaki|長崎 | 항구 언덕의 양관과 짬뽕, 야경 | Harbour-side hills, Western houses, champon and night views
A NGS 32.9169 129.9136 45 | 나가사키공항|长崎机场|Nagasaki (NGS)|長崎空港
S nk_s1 32.7520 129.8700 | 나가사키역|长崎站|Nagasaki Stn|長崎駅 | 공항 리무진·노면전차 출발 | Airport bus and tram hub
S nk_s2 32.7414 129.8757 | 신치·데지마|新地·出岛|Shinchi & Dejima|新地・出島 | 중화가·글로버 가든 걸어서 | Walk to Chinatown and Glover Garden
Z nk_z1 | 미나미야마테 | Minamiyamate
P nk_glover palace 32.7339 129.8686 1.5 o=8-18 | 글로버 가든|哥拉巴园|Glover Garden|グラバー園 | 항구가 보이는 언덕 위 서양식 주택 정원 | Hillside garden of Western-style houses over the harbour
P nk_oura palace 32.7343 129.8701 0.75 am o=D | 오우라 천주당|大浦天主堂|Oura Cathedral|大浦天主堂 | 국보로 지정된 성당 · 글로버 가든 아래 | National Treasure church below Glover Garden
P nk_oranda palace 32.7383 129.8732 0.5 | 오란다자카|荷兰坂|Dutch Slope|オランダ坂 | 서양식 집이 있는 돌길 | Stone slope with Western houses
P nk_huis fun 33.0862 129.7883 5 | 하우스텐보스|豪斯登堡|Huis Ten Bosch|ハウステンボス | 네덜란드 테마파크 | Dutch theme park
P nk_tram fun 32.7507 129.8781 0.5 | 나가사키 노면전차|长崎路面电车|Nagasaki Streetcar|長崎電気軌道 | 시내 노면전차 | City tram
Z nk_z2 | 데지마·중화가 | Dejima & Chinatown
P nk_dejima palace 32.7435 129.8732 1.5 o=D | 데지마|出岛|Dejima|出島 | 복원된 네덜란드 상관 터 | Restored Dutch trading post
P nk_chinatown food 32.7414 129.8757 1 eve dinner o=F | 나가사키 신치 중화가|长崎新地中华街|Nagasaki Shinchi Chinatown|長崎新地中華街 | 짬뽕·사라우동을 먹는 중화가 | Chinatown for champon and sara udon
P nk_champon food 32.7415 129.8753 0.75 | 나가사키 짬뽕·사라우동|长崎什锦面|Nagasaki Champon|長崎ちゃんぽん | 중화가 짬뽕 | Champon noodles in Chinatown
P nk_meganebashi palace 32.7471 129.8785 0.25 | 메가네바시|眼镜桥|Meganebashi Bridge|眼鏡橋 | 물에 비치면 안경 모양 돌다리 | Stone bridge that looks like spectacles
P nk_dejima_wharf food 32.7436 129.8706 1 | 데지마 워프|出岛码头|Dejima Wharf|出島ワーフ | 항구 식당가 | Harbourside dining
P nk_kasutera food 32.7450 129.8780 0.5 | 나가사키 카스텔라|长崎蛋糕|Nagasaki Castella|長崎カステラ | 카스텔라 노포 거리 | Castella bakeries
P nk_sofukuji palace 32.7430 129.8840 0.5 | 소후쿠지|崇福寺|Sofukuji Temple|崇福寺 | 중국풍 붉은 절 | Chinese-style red temple
P nk_chinatown_lantern night 32.7415 129.8753 1 | 나가사키 랜턴 페스티벌 (음력설)|长崎灯会|Nagasaki Lantern Festival|長崎ランタンフェスティバル | 음력설 등불 축제 · 날짜 확인 | Lunar New Year lanterns; check dates
Z nk_z3 | 이나사야마 | Mt. Inasa
P nk_inasa night 32.7550 129.8510 1.5 night | 이나사야마 전망대|稻佐山观景台|Mt. Inasa Observatory|稲佐山展望台 | 로프웨이로 오르는 야경 전망대 | Night-view deck reached by ropeway
P nk_ropeway fun 32.7587 129.8597 0.5 | 나가사키 로프웨이|长崎缆车|Nagasaki Ropeway|長崎ロープウェイ | 야경 전망대로 | Ropeway to the night view
P nk_nightview night 32.7570 129.8560 1 | 나가사키 1,000만 불 야경|长崎千万夜景|Nagasaki Night View|長崎夜景 | 세계 신3대 야경 | One of the 'new' top night views
Z nk_z4 | 평화공원 | Peace Park
P nk_peace palace 32.7760 129.8636 2 am o=D | 평화공원·원폭자료관|和平公园·原爆资料馆|Peace Park & Atomic Bomb Museum|平和公園・原爆資料館 | 평화기념상과 원폭 자료 전시 | Peace Statue and atomic bomb records
P nk_museum palace 32.7728 129.8644 1 o=8.5-17.5 | 나가사키 원폭자료관|长崎原爆资料馆|Nagasaki Atomic Bomb Museum|長崎原爆資料館 | 원폭 피해 기록 | Atomic bomb records
P nk_urakami palace 32.7762 129.8684 0.5 | 우라카미 천주당|浦上天主堂|Urakami Cathedral|浦上天主堂 | 붉은 벽돌 성당 | Red-brick cathedral
Z nk_z5 | 군함도 | Gunkanjima
P nk_gunkanjima nature 32.6278 129.7386 3 am | 군함도|军舰岛|Gunkanjima (Hashima)|軍艦島 | 나가사키항에서 배로 가는 옛 탄광 섬 상륙 투어 | Landing tour of a former coal-mining island by boat

C hiroshima jp 34.3853 132.4553 1 90 | 히로시마|广岛|Hiroshima|広島 | 평화기념공원과 미야지마, 오코노미야키 | Peace Park, Miyajima island and okonomiyaki
A HIJ 34.4361 132.9194 50 | 히로시마공항|广岛机场|Hiroshima (HIJ)|広島空港
S hs_s1 34.3978 132.4753 | 히로시마역|广岛站|Hiroshima Stn|広島駅 | 공항 리무진·노면전차·JR 미야지마 방면 출발 | Airport bus, streetcar and JR to Miyajima
S hs_s2 34.3940 132.4580 | 핫초보리·가미야초|八丁堀·纸屋町|Hatchobori & Kamiyacho|八丁堀・紙屋町 | 평화기념공원·히로시마성 걸어서 | Walk to Peace Park and the castle
Z hs_z1 | 평화기념공원 | Peace Memorial Park
P hs_peace palace 34.3925 132.4527 2 am o=A | 평화기념공원|和平纪念公园|Peace Memorial Park|平和記念公園 | 원폭 돔과 평화기념자료관이 있는 공원 | Park with the Atomic Bomb Dome and Peace Memorial Museum
P hs_dome palace 34.3960 132.4541 0.5 o=0-24 | 원폭 돔|原爆圆顶屋|Atomic Bomb Dome|原爆ドーム | 유네스코 세계유산 | UNESCO World Heritage
P hs_museum2 palace 34.3918 132.4521 1.5 o=7.5-18 | 히로시마 평화기념자료관|广岛和平纪念资料馆|Hiroshima Peace Memorial Museum|広島平和記念資料館 | 원폭 기록 박물관 | Atomic bomb museum
P hs_children palace 34.3941 132.4528 0.25 | 원폭 어린이상|原爆之子像|Children's Peace Monument|原爆の子の像 | 종이학 기념비 | Paper crane monument
Z hs_z2 | 히로시마성·핫초보리 | Castle & Hatchobori
P hs_castle palace 34.4027 132.4592 1 o=D | 히로시마성|广岛城|Hiroshima Castle|広島城 | 해자 둘린 성터 · 천수각은 2026년 3월 폐쇄 | Moated castle grounds; the keep closed in March 2026
P hs_shukkeien nature 34.4000 132.4677 1 o=D | 슈케이엔|缩景园|Shukkeien Garden|縮景園 | 1620년 만든 연못 산책 정원 | Strolling pond garden built in 1620
P hs_okonomimura food 34.3925 132.4612 1 eve dinner o=F | 오코노미무라|御好烧村|Okonomimura|お好み村 | 오코노미야키 가게가 모인 빌딩 | Building of okonomiyaki counters
P hs_okonomi food 34.3913 132.4619 1 | 히로시마 오코노미야키|广岛什锦烧|Hiroshima Okonomiyaki|広島お好み焼き | 면이 들어간 히로시마식 | Layered style with noodles
P hs_hondori shop 34.3930 132.4594 1 | 혼도리 상점가|本通商店街|Hondori Shopping Street|本通商店街 | 지붕 덮인 상점가 | Covered shopping street
P hs_orizuru nature 34.3957 132.4547 0.5 o=10-18 | 오리즈루 타워|折鹤塔|Orizuru Tower|おりづるタワー | 원폭 돔 옆 전망대 | Lookout next to the Dome
P hs_kure palace 34.2412 132.5559 2 o=9-18 x=2 | 구레 야마토 박물관|吴市大和博物馆|Yamato Museum, Kure|大和ミュージアム | 전함 모형 박물관 | Battleship model museum
P hs_tsukemen food 34.3972 132.4760 0.5 | 히로시마 쓰케멘·굴|广岛蘸面|Hiroshima Tsukemen & Oysters|広島つけ麺・牡蠣 | 매운 쓰케멘과 굴 | Spicy dipping noodles and oysters
P hs_mazda palace 34.3608 132.4831 1.5 | 마쓰다 뮤지엄|马自达博物馆|Mazda Museum|マツダミュージアム | 자동차 공장 박물관 | Car factory museum
Z hs_z3 | 미야지마 | Miyajima
P hs_itsukushima palace 34.2959 132.3198 1.5 am | 이쓰쿠시마 신사|严岛神社|Itsukushima Shrine|厳島神社 | 바다 위 도리이의 세계유산 신사 | World Heritage shrine with the sea torii
P hs_misen nature 34.2920 132.3270 2.5 o=D | 미센 로프웨이|弥山缆车|Miyajima Ropeway (Mt. Misen)|宮島ロープウエー | 미센산 중턱까지 오르는 로프웨이 | Ropeway up Mt. Misen
P hs_omotesando food 34.2996 132.3220 1 | 미야지마 오모테산도 상점가|宫岛表参道|Miyajima Omotesando|宮島表参道商店街 | 굴구이·모미지만주 | Grilled oysters and maple cakes
P hs_daishoin palace 34.2902 132.3193 1 o=8-17 | 다이쇼인|大圣院|Daisho-in Temple|大聖院 | 미센산 아래 절 | Temple below Mt Misen
P hs_momiji nature 34.2938 132.3250 1 | 모미지다니 공원|红叶谷公园|Momijidani Park|紅葉谷公園 | 단풍 계곡 | Maple valley
P hs_oyster food 34.2996 132.3220 0.5 | 미야지마 굴구이|宫岛烤牡蛎|Miyajima Grilled Oysters|宮島焼き牡蠣 | 굴구이 노점 | Grilled oyster stalls

C kobe jp 34.6913 135.1830 1 110 | 고베|神户|Kobe|神戸 | 항구 야경과 이진칸 거리, 고베규·난킨마치 먹거리 | Harbour night views, old foreign houses, Kobe beef and Chinatown food
A KIX 34.4320 135.2304 70 | 간사이공항|关西机场|Kansai (KIX)|関西空港
S kb_s1 34.6946 135.1955 | 산노미야|三宫|Sannomiya|三宮 | 산노미야역 · 공항 버스·기타노 걸어서 | Sannomiya Stn · airport bus, walk to Kitano
S kb_s2 34.6890 135.1860 | 모토마치|元町|Motomachi|元町 | 모토마치역 · 난킨마치·메리켄파크 걸어서 | Motomachi Stn · walk to Chinatown and Meriken Park
Z kb_z1 | 산노미야·모토마치 | Sannomiya & Motomachi
P kb_nankinmachi food 34.6880 135.1880 1 lunch o=F | 난킨마치|南京町|Nankinmachi (Chinatown)|南京町 | 부타만·중국 음식점이 모인 고베 차이나타운 | Kobe's Chinatown of pork buns and Chinese eateries
P kb_motomachi shop 34.6890 135.1840 1 o=S | 모토마치 상점가|元町商店街|Motomachi Shopping Street|元町商店街 | 난킨마치 옆 1.2km 아케이드 상점가 | 1.2 km arcade next to Chinatown
P kb_beef food 34.6939 135.1924 1 | 고베규 식당가 (산노미야)|神户牛肉|Kobe Beef in Sannomiya|神戸牛 | 고베규 철판구이 | Kobe beef teppanyaki
P kb_ikuta palace 34.6946 135.1906 0.5 | 이쿠타 신사|生田神社|Ikuta Shrine|生田神社 | 도심 오래된 신사 | Ancient downtown shrine
P kb_sake palace 34.7086 135.2679 1.5 | 나다 사케 양조장 (기쿠마사무네)|滩五乡酒藏|Nada Sake Breweries|灘五郷 | 사케 양조 박물관·시음 | Sake brewery museum and tasting
P kb_sobameshi food 34.6900 135.1900 0.5 | 소바메시·아카시야키|炒面饭|Sobameshi & Akashiyaki|そばめし・明石焼き | 고베 명물 | Kobe local dishes
P kb_chinatown_food food 34.6881 135.1884 0.5 | 난킨마치 돼지만두|南京町猪肉包|Nankinmachi Pork Buns|南京町豚まん | 차이나타운 만두 | Chinatown buns
P kb_sannomiya_shop shop 34.6920 135.1949 1 | 산노미야 센터가|三宫中心街|Sannomiya Center Street|三宮センター街 | 지붕 상점가 | Covered shopping street
Z kb_z2 | 기타노 | Kitano
P kb_ijinkan palace 34.7012 135.1906 1.5 am o=D | 기타노 이진칸|北野异人馆|Kitano Ijinkan|北野異人館 | 언덕 위 서양식 옛 주택 거리 · 가자미도리노야카타 | Hillside street of old foreign residences
P kb_nunobiki nature 34.7151 135.1923 1.5 | 누노비키 허브원·로프웨이|布引香草园|Nunobiki Herb Gardens|布引ハーブ園 | 로프웨이로 가는 허브 정원 | Herb gardens by ropeway
P kb_weathercock palace 34.7014 135.1895 0.5 | 풍향계의 집|风见鸡馆|Weathercock House|風見鶏の館 | 기타노 대표 이진칸 | Signature western house
Z kb_z3 | 하버랜드 | Harborland
P kb_meriken night 34.6826 135.1867 1 eve | 메리켄파크·포트타워|美利坚公园·神户港塔|Meriken Park & Port Tower|メリケンパーク・ポートタワー | 붉은 포트타워와 BE KOBE 조형물이 있는 항구 공원 | Harbour park with the red Port Tower and BE KOBE sign
P kb_harborland shop 34.6795 135.1830 1.5 eve dinner o=S | 하버랜드|神户港湾区|Kobe Harborland|神戸ハーバーランド | 대관람차와 umie MOSAIC 항구 쇼핑 거리 | Waterfront shopping with the Mosaic Ferris wheel
P kb_tower nature 34.6826 135.1867 0.5 | 고베 포트 타워|神户港塔|Kobe Port Tower|神戸ポートタワー | 붉은 항구 타워 | Red harbour tower
P kb_anpanman fun 34.6784 135.1849 1.5 | 고베 호빵맨 박물관|神户面包超人博物馆|Kobe Anpanman Museum|神戸アンパンマンこどもミュージアム | 어린이 캐릭터 박물관 | Kids' character museum
P kb_akashi nature 34.6166 135.0209 1 | 아카시 해협 대교|明石海峡大桥|Akashi Kaikyo Bridge|明石海峡大橋 | 세계 최장급 현수교 | One of the world's longest suspension bridges
P kb_mosaic shop 34.6796 135.1846 1 | 우미에 모자이크|umie MOSAIC|umie MOSAIC|umieモザイク | 항구 쇼핑몰 | Harbour mall
Z kb_z4 | 롯코산·아리마 | Mt. Rokko & Arima
P kb_rokko night 34.7700 135.2400 2 night | 롯코산|六甲山|Mt. Rokko|六甲山 | 케이블카로 오르는 산 위 야경 전망 | Mountain night views reached by cable car
P kb_arima nature 34.7968 135.2478 3 o=D | 아리마 온천|有马温泉|Arima Onsen|有馬温泉 | 붉은 금탕·맑은 은탕 온천 마을 | Hot-spring town of golden and silver waters
P kb_arima_food food 34.7993 135.2463 0.75 | 아리마 온천 거리 먹거리|有马温泉美食|Arima Onsen Street Food|有馬温泉食べ歩き | 탄산 센베이·고로케 | Carbonated crackers and croquettes
P kb_rokko_garden nature 34.7636 135.2460 1 | 롯코 가든 테라스|六甲花园台|Rokko Garden Terrace|六甲ガーデンテラス | 산 위 야경 전망 | Mountain-top night view

C boracay ph 11.9674 121.9248 0 270 | 보라카이|长滩岛|Boracay|ボラカイ | 화이트 비치 노을과 섬 호핑의 필리핀 휴양 섬 | Philippine island of White Beach sunsets and island hopping
A MPH 11.9245 121.9540 30 | 까띠끌란공항|卡蒂克兰机场|Caticlan (MPH)|カティクラン空港
A KLO 11.6794 122.3760 120 | 칼리보공항|卡利博机场|Kalibo (KLO)|カリボ空港
S br_s1 11.9725 121.9222 | 스테이션 1|1号站|Station 1|ステーション1 | 화이트 비치 북쪽, 모래가 가장 넓은 구간 | North White Beach, widest stretch of sand
S br_s2 11.9662 121.9248 | 스테이션 2·디몰|2号站·D'Mall|Station 2 & D'Mall|ステーション2・ディーモール | 디몰·식당 걸어서, 불라복 비치도 가까움 | Walk to D'Mall, restaurants and Bulabog
Z br_z1 | 화이트 비치·디몰 | White Beach & D'Mall
P br_whitebeach nature 11.965 121.924 3 eve o=A | 보라카이 화이트 비치|长滩岛白沙滩|Boracay White Beach|ボラカイ ホワイトビーチ | 스테이션 1~3 이어진 4km 해변 | Powdery west-coast beach, Stations 1 to 3
P br_dmall shop 11.9668 121.9253 1.5 eve dinner o=S | 보라카이 디몰|长滩岛D'Mall|D'Mall Boracay|ディーモール(ボラカイ) | 스테이션 2 쇼핑·식당 거리 | Open-air shopping and dining lanes at Station 2
P br_talipapa food 11.9592 121.9289 1 | 디탈리파파 시장|D'Talipapa市场|D'Talipapa Market|ディタリパパ | 산 해산물을 골라 요리 | Pick seafood and have it cooked
P br_station1 nature 11.9653 121.9265 1 | 스테이션 1 해변|一号站|Station 1 Beach|ステーション1 | 가장 넓은 모래 구간 | Widest stretch of sand
P br_willys palace 11.9681 121.9186 0.25 | 윌리스 록|威利岩|Willy's Rock|ウィリーズロック | 바다 위 성모상 바위 | Sea rock with a Virgin Mary statue
P br_sunset night 11.9679 121.9200 1 | 화이트 비치 노을 세일링|白沙滩日落帆船|White Beach Sunset Sailing|サンセットセーリング | 파라우 배 노을 투어 | Sunset sail on a paraw
P br_bulalo food 11.9611 121.9252 1 | 보라카이 망고 셰이크·해산물|长滩芒果冰沙|Boracay Mango Shakes & Seafood|ボラカイ・マンゴーシェイク | 해변 간식 | Beach snacks
P br_massage fun 11.9679 121.9200 1 | 보라카이 비치 마사지|长滩按摩|Boracay Beach Massage|ボラカイ・ビーチマッサージ | 해변 마사지 | Beach massage
Z br_z2 | 섬 북쪽·동쪽 | North & East
P br_puka nature 11.9937 121.9183 2 o=D | 푸카 셸 비치|普卡贝壳海滩|Puka Shell Beach|プカシェルビーチ | 섬 북쪽 끝의 조용한 해변 | Quieter beach at the island's northern tip
P br_bulabog fun 11.962 121.931 1.5 o=A | 불라복 비치|布拉博海滩|Bulabog Beach|ブラボッグビーチ | 섬 동쪽 카이트서핑 해변 | East-coast kitesurfing beach
P br_luho nature 11.9760 121.9310 1 am o=D | 루호 산 전망대|卢霍山观景台|Mt. Luho View Deck|ルホ山展望台 | 보라카이에서 가장 높은 전망 지점 | Highest viewpoint on Boracay
Z br_z3 | 섬 호핑 | Island hopping
P br_crystalcove nature 11.9426 121.9407 4 am o=D | 크리스탈 코브 섬|水晶湾岛|Crystal Cove Island|クリスタルコーブ島 | 섬 호핑 때 들르는 동굴·바위 섬 | Island-hopping stop with caves and coves
P br_ilig nature 11.9943 121.9253 1 | 일리그 일리간 해변|伊利格伊利甘海滩|Ilig-Iligan Beach|イリグイリガン・ビーチ | 조용한 동쪽 해변 | Quiet east beach

C pattaya th 12.9276 100.8771 0 360 | 파타야|芭提雅|Pattaya|パタヤ | 방콕 근교 바다 도시, 산호섬과 진리의 성전 | Beach city near Bangkok with Coral Island and the Sanctuary of Truth
A BKK 13.6900 100.7501 105 | 수완나품공항|素万那普机场|Suvarnabhumi (BKK)|スワンナプーム空港
A UTP 12.6799 101.0050 45 | 우타파오공항|乌塔堡机场|U-Tapao (UTP)|ウタパオ空港
S pt_stay_beach 12.937 100.885 | 파타야 비치로드 주변|芭提雅海滩路周边|Pattaya Beach Road|パタヤ・ビーチロード周辺 | 워킹 스트리트·발리하이 부두 가깝고 썽태우 타기 쉬움 | Near Walking Street and Bali Hai Pier, easy baht buses
S pt_stay_jomtien 12.885 100.872 | 좀티엔 해변 주변|宗甸海滩周边|Jomtien Beach|ジョムティエン・ビーチ周辺 | 조용한 해변 숙소, 가족 여행과 농눅 빌리지 가기 좋음 | Quieter beach stays, good for families and Nong Nooch
Z pt_z1 | 파타야 시내 | Central Pattaya
P pt_beach nature 12.937 100.8835 1.5 eve o=A | 파타야 비치|芭提雅海滩|Pattaya Beach|パタヤ・ビーチ | 시내 중심 해변로를 따라 놓인 해변 | City beach along Beach Road
P pt_walking night 12.927 100.8718 1.5 night o=N | 파타야 워킹 스트리트|芭提雅步行街|Pattaya Walking Street|パタヤ・ウォーキングストリート | 해변로 남쪽 끝의 밤거리 | Nightlife street at the south end of Beach Road
P pt_viewpoint nature 12.9198 100.8678 0.7 eve o=A | 파타야 뷰포인트 (프라탐낙 언덕)|芭提雅观景台 (帕塔纳克山)|Pattaya Viewpoint (Pratumnak Hill)|パタヤ・ビューポイント (プラタムナックの丘) | 파타야 만과 꼬란이 보이는 언덕 | Hilltop view over Pattaya Bay and Koh Larn
P pt_terminal21 shop 12.9499 100.8898 1.5 | 터미널 21 파타야|Terminal 21芭提雅|Terminal 21 Pattaya|ターミナル21パタヤ | 공항 테마 쇼핑몰 | Airport-themed mall
P pt_floating food 12.8679 100.9048 1.5 | 파타야 수상시장|芭提雅水上市场|Pattaya Floating Market|パタヤ水上マーケット | 배 위 먹거리 시장 | Food on boats
P pt_thepprasit night 12.9084 100.8930 1 | 텝프라싯 야시장|帕拉西夜市|Thepprasit Night Market|テッププラシット夜市 | 주말 야시장 | Weekend night market
P pt_naklua food 12.9734 100.9064 1 | 나끄루아 해산물 시장|那库亚海鲜市场|Naklua Seafood Market|ナクルア海鮮市場 | 현지 해산물 시장 | Local seafood market
P pt_artinparadise fun 12.9483 100.8898 1 | 아트 인 파라다이스|天堂艺术馆|Art in Paradise Pattaya|アート・イン・パラダイス | 착시 3D 미술관 | 3D illusion art museum
P pt_central shop 12.9347 100.8835 1.5 | 센트럴 파타야|中央芭提雅|Central Pattaya|セントラル・パタヤ | 해변 쇼핑몰 | Beachfront mall
P pt_mimosa fun 12.8398 100.9124 1 | 미모사 파타야|米莫萨|Mimosa Pattaya|ミモザ・パタヤ | 유럽풍 테마 거리 | European-style theme village
P pt_alcazar fun 12.9430 100.8890 1.5 | 알카자 쇼|蒂芬妮人妖秀|Alcazar Cabaret Show|アルカサールショー | 카바레 공연 | Cabaret show
Z pt_z2 | 나끄루아 (북쪽) | Naklua (North)
P pt_sanctuary palace 12.9726 100.889 1.5 am o=D | 진리의 성전|真理寺|Sanctuary of Truth|サンクチュアリー・オブ・トゥルース | 나무로만 지은 거대한 바닷가 성전 | Seaside temple-museum carved entirely of wood
P pt_khaokheow fun 13.2135 101.0612 4 | 카오키여우 오픈 주|绿山动物园|Khao Kheow Open Zoo|カオキアオ動物園 | 넓은 개방형 동물원 | Large open zoo
Z pt_z3 | 좀티엔·남쪽 | Jomtien & South
P pt_jomtien nature 12.887 100.8705 2 eve o=A | 좀티엔 해변|宗甸海滩|Jomtien Beach|ジョムティエン・ビーチ | 파타야 남쪽의 길고 조용한 해변 | Long, quieter beach south of Pattaya
P pt_nongnooch nature 12.7646 100.9349 4 o=D | 농눅 빌리지 (농눅 트로피컬 가든)|东芭乐园 (农诺热带植物园)|Nong Nooch Tropical Garden|ノンヌッチ・トロピカルガーデン | 식물 1만 8천여 종의 대형 정원 | Huge garden with 18,000+ plants and Thai shows
P pt_bigbuddha palace 12.9141 100.8687 0.5 | 왓 프라 야이 (빅 붓다 언덕)|大佛山|Big Buddha Hill|ビッグブッダの丘 | 언덕 위 황금 불상 | Golden Buddha on a hill
P pt_cartoon fun 12.7853 100.9143 4 | 콜롬비아 픽처스 아쿠아버스|哥伦比亚影业水上乐园|Columbia Pictures Aquaverse|コロンビア・ピクチャーズ・アクアバース | 영화 테마 워터파크 (옛 카툰 네트워크 아마존) | Film-themed water park (formerly Cartoon Network Amazone)
Z pt_z4 | 꼬란 (섬) | Koh Larn
P pt_kohlarn nature 12.9195 100.7815 6 o=D | 꼬란 (산호섬)|格兰岛 (珊瑚岛)|Koh Larn (Coral Island)|ラン島 (コーラル島) | 발리하이 부두에서 배로 가는 섬 | Island reached by ferry from Bali Hai Pier
P pt_tawaen nature 12.9254 100.7798 3 | 따웬 비치 (꼬란)|塔湾海滩|Tawaen Beach, Koh Larn|タウェンビーチ | 섬 대표 해변 | Main island beach

C dalat vn 11.9410 108.4400 0 300 | 달랏|大叻|Da Lat|ダラット | 해발 1,500m 고원 도시, 호수와 폭포·랑비앙 산 | Cool highland city with a lake, waterfalls and Lang Biang
A DLI 11.7500 108.3673 45 | 리엔크엉공항|连姜机场|Lien Khuong (DLI)|リエンクオン空港
S dl_stay_lake 11.94 108.443 | 쑤언흐엉 호수·시내 중심|春香湖·市中心|Xuan Huong Lake & Center|スアンフーン湖・中心部 | 호수 산책로와 광장이 가깝고 시내 대부분을 걸어서 다님 | Lakeside walks and the square nearby, most sights walkable
S dl_stay_market 11.9435 108.4365 | 달랏 야시장 주변|大叻夜市周边|Da Lat Night Market area|ダラット夜市周辺 | 야시장·달랏 시장 바로 옆, 저녁 먹거리와 택시 잡기 쉬움 | Next to the night market and Da Lat Market, easy food and taxis
Z dl_z1 | 달랏 시내 | Central Da Lat
P dl_xuanhuong nature 11.942 108.445 1.5 eve o=A | 쑤언흐엉 호수|春香湖|Xuan Huong Lake|スアンフーン湖 | 시내 한가운데 둘레 약 5km 호수 | Lake of about 5 km around in the city center
P dl_nightmarket food 11.9428 108.437 1.5 night dinner o=N | 달랏 야시장|大叻夜市|Da Lat Night Market|ダラット夜市 | 달랏 시장 앞 계단 아래 저녁 먹거리 시장 | Evening street-food market below Da Lat Market
P dl_cathedral palace 11.9367 108.4381 0.5 o=D | 달랏 대성당 (닭 성당)|大叻主教座堂 (鸡教堂)|Da Lat Cathedral (Chicken Church)|ダラット大聖堂 (鶏の教会) | 첨탑 위 닭 조형이 있는 1942년 완공 성당 | Cathedral finished in 1942 with a rooster on its spire
P dl_crazyhouse fun 11.9352 108.4307 1 am o=D | 크레이지 하우스 (항응아 빌라)|疯狂屋 (姮娥别墅)|Crazy House (Hang Nga Villa)|クレイジーハウス (ハンガー・ヴィラ) | 나무·동굴 모양의 기묘한 건축 숙소 | Surreal tree-and-cave shaped guesthouse
P dl_market food 11.9435 108.4372 1 | 달랏 중앙시장|大叻中央市场|Da Lat Central Market|ダラット市場 | 딸기·아티초크 차 | Strawberries and artichoke tea
P dl_station palace 11.9416 108.4544 0.5 | 달랏 기차역|大叻火车站|Da Lat Railway Station|ダラット駅 | 프랑스풍 옛 역 | French-era station
P dl_baokhanh palace 11.9400 108.4300 0.5 | 바오다이 여름 궁전|保大皇宫|Bao Dai Summer Palace|バオダイ夏の宮殿 | 마지막 황제 별장 | Last emperor's villa
P dl_flower nature 11.9500 108.4480 1 | 달랏 꽃공원|大叻花园|Da Lat Flower Park|ダラット花公園 | 호숫가 꽃 정원 | Lakeside flower garden
P dl_banhtrang food 11.9415 108.4373 0.5 | 반짱느엉 (달랏 피자)|越式烤米纸|Banh Trang Nuong|バインチャンヌン | 구운 라이스페이퍼 간식 | Grilled rice-paper snack
P dl_domaine palace 11.9497 108.4301 1 | 도멘 드 마리 성당|玛丽修道院|Domaine de Marie Church|ドメーヌ・ド・マリー | 분홍 수도원 성당 | Pink convent church
P dl_clay fun 11.8829 108.4112 1 | 진흙 터널 (뚜옌럼)|泥巴隧道|Clay Tunnel|クレイトンネル | 진흙 조각 공원 | Clay sculpture park
P dl_avocado food 11.9435 108.4372 0.5 | 아보카도 아이스크림·두유|牛油果冰淇淋|Avocado Ice Cream & Soy Milk|アボカドアイス | 달랏 야시장 간식 | Night market treats
P dl_xqmarket food 11.9402 108.4376 0.5 | 달랏 밤 꼬치·라우 (전골)|大叻火锅|Da Lat Hot Pot & Skewers|ダラット鍋 | 서늘한 밤 전골 | Hot pot on cool nights
Z dl_z2 | 남쪽 (뚜옌럼 호수 쪽) | South (Tuyen Lam Lake)
P dl_datanla nature 11.9014 108.4491 2 o=D | 다딴라 폭포|达坦拉瀑布|Datanla Waterfall|ダタンラの滝 | 알파인 코스터로 내려가는 시내 근처 폭포 | Waterfall near town reached by alpine coaster
P dl_truclam palace 11.9277 108.4316 3 am o=D | 죽림선원·로빈힐 케이블카|竹林禅院·罗宾山缆车|Truc Lam Monastery & Robin Hill Cable Car|竹林禅院・ロビンヒル・ケーブルカー | 케이블카로 건너가는 호숫가 언덕의 선원 | Zen monastery on a lakeside hill reached by cable car
P dl_tuyenlam nature 11.8936 108.4256 2 o=A | 뚜옌럼 호수|宣林湖|Tuyen Lam Lake|トゥエンラム湖 | 소나무 숲에 둘러싸인 남쪽 큰 호수 | Large pine-ringed lake south of town
P dl_cable fun 11.9230 108.4434 1 | 달랏 케이블카|大叻缆车|Da Lat Cable Car|ダラット・ケーブルカー | 소나무숲 위 케이블카 | Cable car over pine forest
P dl_elephantfalls nature 11.8235 108.3349 1.5 | 코끼리 폭포|大象瀑布|Elephant Falls|エレファント滝 | 바위 사이 큰 폭포 | Powerful waterfall among rocks
P dl_linhphuoc palace 11.9440 108.4980 1 | 린프억 사원 (유리 조각 사원)|灵福寺|Linh Phuoc Pagoda|リンフック寺 | 깨진 그릇 모자이크 사원 | Pagoda of broken-pottery mosaics
Z dl_z3 | 북쪽 (랑비앙) | North (Lang Biang)
P dl_langbiang nature 12.027 108.4396 4 am o=D | 랑비앙 산|朗边山|Lang Biang Mountain|ランビアン山 | 해발 2,167m, 지프나 걸어서 오르는 산 | 2,167 m peak climbed on foot or by jeep
P dl_valley nature 11.9782 108.4499 1 | 사랑의 계곡|爱情谷|Valley of Love|愛の谷 | 호수 공원 | Lakeside park

C hakone jp 35.2328 139.1067 1 150 | 하코네|箱根|Hakone|箱根 | 온천 료칸과 화산 계곡, 아시노코를 한 바퀴 도는 도쿄 근교 | Hot-spring inns, a volcanic valley and the Lake Ashi loop near Tokyo
A HND 35.5494 139.7798 120 | 하네다공항|羽田机场|Haneda (HND)|羽田空港
A NRT 35.7720 140.3929 180 | 나리타공항|成田机场|Narita (NRT)|成田空港
S ha_s1 35.2328 139.1067 | 하코네유모토역 주변|箱根汤本站周边|Around Hakone-Yumoto Stn|箱根湯本駅周辺 | 로망스카 도착역, 온천가·버스 출발점 | Romancecar terminus, onsen street and bus hub
S ha_s2 35.2497 139.0478 | 고라역 주변|强罗站周边|Around Gora Stn|強羅駅周辺 | 케이블카·로프웨이로 바로 오르는 산 위 거점 | Hillside base right by the cable car and ropeway
Z ha_z1 | 하코네유모토 | Hakone-Yumoto
P ha_yumoto shop 35.2323 139.1048 2 eve o=S | 하코네유모토 온천가|箱根汤本温泉街|Hakone-Yumoto Onsen Street|箱根湯本温泉街 | 로망스카 도착역 앞 온천·상점 거리 | Onsen and shopping street by the Romancecar terminus
P ha_tozan fun 35.2497 139.0478 1 am o=D | 하코네 등산열차|箱根登山电车|Hakone Tozan Train|箱根登山電車 | 스위치백으로 고라까지 오르는 산악 열차 | Switchback mountain train up to Gora
P ha_yumoto_food food 35.2330 139.1050 1 | 하코네유모토 상점가|箱根汤本商店街|Hakone-Yumoto Shopping Street|箱根湯本商店街 | 온천 만주·어묵 먹거리 | Onsen buns and fish cakes
P ha_tenzan fun 35.2250 139.0920 1.5 | 하코네 당일 온천|箱根当日温泉|Hakone Day Onsen|箱根日帰り温泉 | 계곡 노천탕 | Valley open-air baths
P ha_kowakien fun 35.2394 139.0452 2 | 고와키엔 유넷산|小涌园|Hakone Kowakien Yunessun|箱根小涌園ユネッサン | 수영복 온천 테마파크 | Swimsuit hot spring park
Z ha_z2 | 고라·소운잔·오와쿠다니 | Gora, Sounzan & Owakudani
P ha_cablecar fun 35.2551 139.0369 0.5 am o=D | 하코네 등산 케이블카|箱根登山缆车|Hakone Tozan Cable Car|箱根登山ケーブルカー | 고라에서 소운잔까지 오르는 케이블카 | Cable car from Gora up to Sounzan
P ha_ropeway fun 35.2551 139.0369 1 am o=D | 하코네 로프웨이|箱根空中缆车|Hakone Ropeway|箱根ロープウェイ | 소운잔~오와쿠다니~도겐다이 곤돌라 | Gondola from Sounzan over Owakudani to Togendai
P ha_owakudani nature 35.2440 139.0196 1.5 am o=D | 오와쿠다니|大涌谷|Owakudani|大涌谷 | 연기 오르는 화산 계곡과 검은 달걀 | Steaming volcanic valley and black eggs
P ha_openair palace 35.2443 139.0521 2 o=9-17 | 하코네 조각의 숲 미술관|雕刻之森美术馆|Hakone Open-Air Museum|彫刻の森美術館 | 야외 조각 공원 | Outdoor sculpture park
P ha_kuroegg food 35.2434 139.0194 0.5 | 오와쿠다니 검은 달걀|黑蛋|Owakudani Black Eggs|黒たまご | 유황 온천에 삶은 달걀 | Eggs boiled in sulphur springs
P ha_pola palace 35.2567 139.0212 1.5 | 폴라 미술관|宝丽来美术馆|Pola Museum of Art|ポーラ美術館 | 숲속 인상파 미술관 | Impressionist museum in the woods
P ha_gora nature 35.2486 139.0452 1 | 고라 공원|强罗公园|Gora Park|強羅公園 | 프랑스식 정원 | French-style garden
Z ha_z3 | 아시노코·모토하코네 | Lake Ashi & Moto-Hakone
P ha_cruise fun 35.2027 139.0264 1 o=D | 아시노코 해적선|芦之湖海盗船|Lake Ashi Pirate Ship|芦ノ湖海賊船 | 도겐다이~모토하코네 호수 유람선 | Lake Ashi cruise from Togendai to Moto-Hakone
P ha_shrine palace 35.2058 139.0246 1 am o=D | 하코네 신사|箱根神社|Hakone Shrine|箱根神社 | 호수 위 붉은 평화의 도리이 | Lakeside shrine with the red Peace Torii
P ha_onshi nature 35.1963 139.0260 1 | 온시하코네 공원|恩赐箱根公园|Onshi-Hakone Park|恩賜箱根公園 | 아시노코와 후지산 전망 | Views of Lake Ashi and Mt Fuji
P ha_sekisho palace 35.1922 139.0264 0.75 o=9-16.5 | 하코네 세키쇼|箱根关所|Hakone Checkpoint|箱根関所 | 에도 시대 검문소 | Edo-period checkpoint
P ha_cedar nature 35.1967 139.0290 0.5 | 삼나무 가로수길|杉树林荫道|Old Cedar Avenue|箱根旧街道杉並木 | 옛 도카이도 삼나무길 | Old Tokaido cedar path
P ha_moto palace 35.2027 139.0257 0.5 | 하코네 평화의 도리이|和平鸟居|Hakone Torii of Peace|平和の鳥居 | 호수 위 도리이 | Torii gate in the lake

C nara jp 34.6851 135.8400 1 110 | 나라|奈良|Nara|奈良 | 사슴이 노니는 공원과 대불, 천 년 넘은 절과 신사의 옛 수도 | Deer park, the Great Buddha and temples older than a thousand years
A KIX 34.4320 135.2304 90 | 간사이공항|关西机场|Kansai (KIX)|関西空港
S nr_s1 34.6844 135.8279 | 긴테쓰나라역 주변|近铁奈良站周边|Around Kintetsu-Nara Stn|近鉄奈良駅周辺 | 나라 공원까지 걸어서 약 5~8분, 난바 직통 | 5-8 min walk to Nara Park, direct trains to Namba
S nr_s2 34.6811 135.8197 | JR나라역 주변|JR奈良站周边|Around JR Nara Stn|JR奈良駅周辺 | JR 야마토지선·순환 버스 출발점 | JR Yamatoji Line and city loop bus hub
Z nr_z1 | 나라 공원·고후쿠지 | Nara Park & Kofuku-ji
P nr_park nature 34.6850 135.8432 1.5 o=A | 나라 공원|奈良公园|Nara Park|奈良公園 | 사슴 약 1,200마리가 사는 넓은 공원 | Vast park home to about 1,200 deer
P nr_kofukuji palace 34.6832 135.8316 1 am o=D | 고후쿠지|兴福寺|Kofuku-ji Temple|興福寺 | 오층탑과 국보관이 있는 역 앞 절 | Temple with a five-storied pagoda and treasure hall
P nr_museum palace 34.6834 135.8370 1.5 o=9.5-17 x=1 | 나라 국립박물관|奈良国立博物馆|Nara National Museum|奈良国立博物館 | 불교 미술을 모은 공원 안 박물관 | Buddhist art museum inside the park
P nr_isuien nature 34.6858 135.8370 1 o=D x=2 | 이스이엔|依水园|Isui-en Garden|依水園 | 와카쿠사산을 빌려 온 일본 정원 | Japanese garden borrowing the hills as backdrop
P nr_higashimuki shop 34.6803 135.8290 0.75 | 히가시무키 상점가|东向商店街|Higashimuki Shopping Street|東向商店街 | 역 앞 상점가 | Shopping street by the station
P nr_yoshikien nature 34.6851 135.8372 0.5 | 요시키엔|吉城园|Yoshikien Garden|吉城園 | 이끼 정원 | Moss garden
P nr_mochi food 34.6819 135.8289 0.25 | 나카타니도 떡 (빠른 떡치기)|中谷堂|Nakatanidou Mochi|中谷堂 | 빠른 떡치기로 유명한 쑥떡 | Famous for high-speed mochi pounding
P nr_kofukuji_food food 34.6820 135.8084 0.5 | 나라 명물 먹거리|奈良名物|Nara Local Treats|奈良名物 | 감잎초밥·나라즈케 | Persimmon-leaf sushi and pickles
P nr_deer food 34.6829 135.8546 0.25 | 사슴 센베이|鹿仙贝|Deer Crackers|鹿せんべい | 사슴 먹이 과자 | Crackers for the deer
P nr_sarusawa nature 34.6814 135.8309 0.25 | 사루사와 연못|猿泽池|Sarusawa Pond|猿沢池 | 고후쿠지 탑 반영 | Pond reflecting the pagoda
Z nr_z2 | 도다이지·가스가타이샤 | Todai-ji & Kasuga Taisha
P nr_todaiji palace 34.6890 135.8398 1.5 am o=D | 도다이지|东大寺|Todai-ji Temple|東大寺 | 대불전의 큰 불상과 니가쓰도 | Great Buddha Hall and Nigatsu-do
P nr_kasuga palace 34.6812 135.8484 1.25 am o=D | 가스가타이샤|春日大社|Kasuga Taisha Shrine|春日大社 | 등롱 길이 이어지는 숲속 신사 | Forest shrine lined with stone lanterns
P nr_wakakusa nature 34.6866 135.8487 1.5 o=D | 와카쿠사산|若草山|Mt. Wakakusa|若草山 | 나라 시내가 내려다보이는 잔디 산 | Grassy hill overlooking the city
P nr_nigatsudo palace 34.6893 135.8443 0.5 | 니가쓰도|二月堂|Nigatsu-do Hall|二月堂 | 도시 전망 언덕 법당 | Hillside hall with city views
P nr_horyuji palace 34.6140 135.7360 2 | 호류지|法隆寺|Horyu-ji|法隆寺 | 세계에서 가장 오래된 목조 건축 | World's oldest wooden buildings
P nr_yakushiji palace 34.6686 135.7846 1 o=9-17 | 야쿠시지|药师寺|Yakushi-ji|薬師寺 | 붉은 회랑과 탑 | Red corridors and pagodas
P nr_kasuga_lanterns palace 34.6808 135.8471 0.5 o=7-17 | 가스가타이샤 등롱길|春日大社灯笼|Kasuga Lantern Path|春日大社の灯籠 | 수천 개 석등 | Thousands of stone lanterns
Z nr_z3 | 나라마치 | Naramachi
P nr_naramachi shop 34.6775 135.8310 1.5 o=S | 나라마치|奈良町|Naramachi|ならまち | 옛 상가가 남은 골목·카페 거리 | Old merchant-house lanes with cafes
P nr_kakinoha food 34.6780 135.8300 0.75 | 나라마치 감잎 초밥|柿叶寿司|Kakinoha Sushi in Naramachi|柿の葉寿司 | 감잎에 싼 초밥 | Sushi wrapped in persimmon leaves

C kanazawa jp 36.5613 136.6562 1 105 | 가나자와|金泽|Kanazawa|金沢 | 겐로쿠엔과 찻집 거리, 오미초 시장의 '작은 교토' | Castle-town of a great garden, teahouse streets and a seafood market
A KMQ 36.3946 136.4069 40 | 고마쓰공항|小松机场|Komatsu (KMQ)|小松空港
S kz_stay_station 36.5780 136.6485 | 가나자와역 주변|金泽站周边|Around Kanazawa Stn|金沢駅周辺 | 공항버스·신칸센이 서는 역 앞, 오미초 시장까지 걸어서 약 15분 | Airport buses and Shinkansen at the door, Omicho about 15 min on foot
S kz_stay_korinbo 36.5600 136.6545 | 고린보·가타마치|香林坊·片町|Korinbo & Katamachi|香林坊・片町 | 겐로쿠엔·21세기 미술관·나가마치가 걸어서 닿는 번화가 | Downtown within walking distance of Kenrokuen, the museum and Nagamachi
Z kz_z1 | 가나자와역·오미초 | Kanazawa Stn & Omicho
P kz_station palace 36.5781 136.6480 0.5 eve o=A | 가나자와역 쓰즈미몬|金泽站鼓门|Kanazawa Stn Tsuzumi-mon Gate|金沢駅鼓門 | 북 모양 나무 문과 유리 돔이 있는 역 동쪽 출구 | Drum-shaped wooden gate and glass dome at the east exit
P kz_omicho food 36.5714 136.6563 1 lunch o=M | 가나자와 오미초 시장|金泽近江町市场|Omicho Market|近江町市場 | 170곳 넘는 가게가 모인 300년 해산물 시장 | 300-year-old market of 170+ shops and seafood
P kz_omicho_food food 36.5719 136.6558 1 | 오미초 해산물 덮밥|近江町海鲜盖饭|Omicho Kaisendon|近江町海鮮丼 | 노도구로·게 덮밥 | Blackthroat and crab bowls
P kz_museum2 palace 36.5577 136.6614 1 o=9.5-17 x=1 | 스즈키 다이세쓰관|铃木大拙馆|D.T. Suzuki Museum|鈴木大拙館 | 물거울 명상 건축 | Water-mirror architecture
P kz_curry food 36.5616 136.6569 0.5 | 가나자와 카레|金泽咖喱|Kanazawa Curry|金沢カレー | 진한 소스 카레 | Thick-sauce curry
P kz_station_gate palace 36.5778 136.6491 0.25 | 쓰즈미몬 (가나자와역)|鼓门|Tsuzumi Gate|鼓門 | 북 모양 나무 문 | Drum-shaped wooden gate
Z kz_z2 | 겐로쿠엔·고린보 | Kenrokuen & Korinbo
P kz_kenrokuen nature 36.5621 136.6627 1.5 am o=D | 겐로쿠엔|兼六园|Kenrokuen Garden|兼六園 | 일본 3대 정원, 고토지 석등과 겨울 유키즈리 | One of Japan's three great gardens, with snow-rope pines
P kz_castle palace 36.5650 136.6597 1 am o=D | 가나자와성 공원|金泽城公园|Kanazawa Castle Park|金沢城公園 | 겐로쿠엔과 다리로 이어진 무료 성터 공원 | Free castle park linked to Kenrokuen by a bridge
P kz_21museum fun 36.5609 136.6582 1.5 o=10-18 x=1 | 가나자와 21세기 미술관|金泽21世纪美术馆|21st Century Museum of Contemporary Art|金沢21世紀美術館 | 둥근 유리 건물의 현대 미술관, 무료 구역 있음 | Round glass contemporary art museum with a free zone
P kz_nagamachi palace 36.5626 136.6489 1 am o=D | 나가마치 무사 저택 거리|长町武家宅邸遗迹|Nagamachi Samurai District|長町武家屋敷跡 | 흙담과 수로가 남은 옛 무사 마을 | Old samurai quarter of earthen walls and canals
P kz_myoryuji palace 36.5554 136.6490 1 | 묘류지 (닌자데라)|妙立寺|Myoryuji (Ninja Temple)|妙立寺 | 숨은 장치가 있는 절 · 예약 | Temple of hidden traps; booking needed
P kz_nishi palace 36.5580 136.6460 0.5 | 니시 차야가이|西茶屋街|Nishi Chaya District|にし茶屋街 | 조용한 찻집 거리 | Quiet teahouse street
P kz_oyama palace 36.5660 136.6530 0.5 | 오야마 신사|尾山神社|Oyama Shrine|尾山神社 | 스테인드글라스 신문 | Shrine gate with stained glass
P kz_samurai palace 36.5641 136.6500 0.5 | 노무라 가문 무사 저택|野村家|Nomura Samurai House|武家屋敷跡野村家 | 정원 있는 무사 집 | Samurai house with garden
P kz_ishikawa palace 36.5601 136.6611 0.75 o=9.5-18 | 이시카와 현립 미술관|石川县立美术馆|Ishikawa Prefectural Museum of Art|石川県立美術館 | 공예 미술관 | Craft art museum
Z kz_z3 | 히가시차야 | Higashi Chaya
P kz_higashichaya shop 36.5724 136.6667 1 o=A | 히가시차야가이|东茶屋街|Higashi Chaya District|ひがし茶屋街 | 1820년 생긴 찻집 거리, 금박 공예 가게 | Teahouse street from 1820 with gold-leaf craft shops
P kz_kazue palace 36.5723 136.6636 0.5 | 가즈에마치 차야가이|主计町茶屋街|Kazuemachi Chaya District|主計町茶屋街 | 강변 찻집 거리 | Riverside teahouse lane
P kz_gold shop 36.5726 136.6667 0.5 | 금박 공예 가게|金箔工艺|Gold Leaf Crafts|金箔 | 금박 소프트아이스크림·공예 | Gold-leaf ice cream and crafts
P kz_utatsuyama nature 36.5732 136.6777 1 | 우타쓰야마|卯辰山|Mt Utatsu|卯辰山 | 시내 전망 언덕 | Hill with city views

C kumamoto jp 32.8030 130.7100 1 85 | 구마모토|熊本|Kumamoto|熊本 | 구마모토성과 스이젠지 정원, 노면전차로 도는 성 아래 도시 | Castle town of Kumamoto Castle and Suizenji garden, toured by tram
A KMJ 32.8373 130.8551 60 | 구마모토공항|熊本机场|Aso Kumamoto (KMJ)|阿蘇くまもと空港
S km_stay_station 32.7899 130.6888 | 구마모토역 주변|熊本站周边|Around Kumamoto Stn|熊本駅周辺 | 신칸센·공항버스가 서는 역 앞, 노면전차로 성까지 약 15분 | Shinkansen and airport buses at the door, castle about 15 min by tram
S km_stay_shimotori 32.8015 130.7105 | 시모토리·가미토리 번화가|下通·上通繁华街|Shimotori & Kamitori|下通・上通 | 아케이드 식당가 한가운데, 성과 쿠마몬 스퀘어가 걸어서 닿는 곳 | In the arcade dining district, castle and Kumamon Square on foot
Z km_z1 | 구마모토성·시내 | Kumamoto Castle & Downtown
P km_castle palace 32.8063 130.7058 2 am o=D | 구마모토성|熊本城|Kumamoto Castle|熊本城 | 가토 기요마사가 1607년 완성한 성, 천수각 전망층 | Castle completed by Kato Kiyomasa in 1607, keep with a city view
P km_josaien shop 32.8027 130.7037 1 lunch o=D | 사쿠라노바바 조사이엔|樱之马场城彩苑|Sakuranobaba Josaien|桜の馬場 城彩苑 | 성 아래 먹거리·기념품 거리와 역사관 와쿠와쿠자 | Food and souvenir lanes below the castle with the Wakuwakuza museum
P km_arcade shop 32.8015 130.7105 1.5 eve dinner o=S | 시모토리·가미토리 아케이드|下通·上通商店街|Shimotori & Kamitori Arcades|下通・上通アーケード | 현에서 가장 큰 지붕 덮인 쇼핑·식당 거리 | The prefecture's largest covered shopping and dining streets
P km_kumamon fun 32.8025 130.7135 0.75 o=D | 쿠마몬 스퀘어|熊本熊广场|Kumamon Square|くまモンスクエア | 쿠마몬이 무대에 나오는 굿즈·기념품 공간 | Kumamon merchandise space with live stage appearances
P km_basashi food 32.8013 130.7084 1 | 구마모토 바사시·라멘|熊本马肉刺身|Kumamoto Basashi & Ramen|馬刺し・熊本ラーメン | 말고기 회와 마늘 라멘 | Horse sashimi and garlic ramen
P km_hosokawa palace 32.8094 130.6995 0.5 | 구 호소카와 형부 저택|旧细川刑部邸|Former Hosokawa Gyobu Residence|旧細川刑部邸 | 무가 저택과 정원 | Samurai residence and garden
P km_museum2 palace 32.8055 130.7064 1 | 구마모토 성 혼마루 고텐|本丸御殿|Kumamoto Castle Honmaru Goten|本丸御殿 | 복원 궁전 | Restored palace hall
P km_kamitori shop 32.8045 130.7109 1 | 가미토리 상점가|上通商店街|Kamitori Arcade|上通 | 지붕 상점가 | Covered arcade
P km_ikinari food 32.8034 130.7083 0.25 | 이키나리 당고|突然团子|Ikinari Dango|いきなり団子 | 고구마 찹쌀 간식 | Sweet potato rice cake
Z km_z2 | 구마모토역·스이젠지 | Kumamoto Stn & Suizenji
P km_station shop 32.7899 130.6888 1 eve o=A | 구마모토역|熊本站|Kumamoto Station|熊本駅 | 신칸센이 서는 역, 아뮤플라자 구마모토의 숲 정원 | Shinkansen station with the Amu Plaza atrium garden
P km_suizenji nature 32.7905 130.7340 1 am o=D | 스이젠지 조주엔|水前寺成趣园|Suizenji Jojuen Garden|水前寺成趣園 | 아소 용천수 연못을 도는 호소카와 가문 정원 | Hosokawa-clan stroll garden around Aso spring-water ponds
P km_amakusa nature 32.4585 130.1930 4 | 아마쿠사|天草|Amakusa Islands|天草 | 섬과 성당 · 돌고래 | Islands, churches and dolphins
P km_ezuko nature 32.7676 130.7569 1 | 에즈코 공원|江津湖|Ezuko Lake Park|江津湖公園 | 맑은 호수 공원 | Clear lake park
Z km_z3 | 아소·구로카와 (당일) | Aso & Kurokawa (day trips)
P km_kusasenri nature 32.8840 131.0600 5 am | 아소 쿠사센리|阿苏草千里|Aso Kusasenri-ga-hama|阿蘇草千里ヶ浜 | 연못 둘과 말이 풀을 뜯는 아소 화구 초원 | Aso crater meadow with two ponds and grazing horses
P km_kurokawa nature 33.0826 131.1420 5 | 구로카와 온천|黑川温泉|Kurokawa Onsen|黒川温泉 | 입탕 데가타로 노천탕 셋을 도는 산골 온천 마을 | Mountain onsen village with a three-bath pass
P km_daikanbo nature 32.9964 131.0672 0.5 | 다이칸보|大观峰|Daikanbo Lookout|大観峰 | 아소 칼데라 전망 | Lookout over the Aso caldera
P km_nakadake nature 32.8840 131.0840 1 | 아소 나카다케 화구|阿苏中岳火口|Mt Aso Nakadake Crater|中岳火口 | 활화산 분화구 · 출입 상황 확인 | Active crater; check access
P km_aso_jinja palace 32.9477 131.1161 0.75 | 아소 신사|阿苏神社|Aso Shrine|阿蘇神社 | 오래된 큰 신사 | Ancient major shrine

C yokohama jp 35.4540 139.6330 1 150 | 요코하마|横滨|Yokohama|横浜 | 항구 야경과 빨간 벽돌 창고, 차이나타운의 바닷가 도시 | Harbor views, red-brick warehouses and Chinatown by the bay
A HND 35.5494 139.7798 30 | 하네다공항|羽田机场|Haneda (HND)|羽田空港
S yk_s1 35.4658 139.6223 | 요코하마역 주변|横滨站周边|Around Yokohama Stn|横浜駅周辺 | 하네다 게이큐 직통, JR·도큐·미나토미라이선 출발점 | Keikyu direct to Haneda; JR, Tokyu and Minatomirai lines
S yk_s2 35.4560 139.6320 | 사쿠라기초·미나토미라이|樱木町·港未来|Sakuragicho & Minatomirai|桜木町・みなとみらい | 에어 캐빈·항구 산책로가 바로 앞 | Air Cabin and harbor promenade on the doorstep
Z yk_z1 | 미나토미라이·신코 | Minatomirai & Shinko
P yk_mm21 night 35.4547 139.6318 1.5 eve o=A | 미나토미라이 21|港未来21|Minato Mirai 21|みなとみらい21 | 랜드마크 타워가 선 항구 앞 신도심 | Waterfront district around Landmark Tower
P yk_aircabin fun 35.4518 139.6325 0.5 eve o=S | 요코하마 에어 캐빈|横滨空中缆车|Yokohama Air Cabin|ヨコハマエアキャビン | 사쿠라기초역과 운하 파크를 잇는 도시 로프웨이 | Urban ropeway from Sakuragicho to Unga Park
P yk_cupnoodle fun 35.4555 139.6386 1.5 o=D x=2 | 컵누들 뮤지엄 요코하마|横滨合味道杯面博物馆|CUPNOODLES Museum Yokohama|カップヌードルミュージアム 横浜 | 나만의 컵누들을 만드는 체험 박물관 | Museum where you design your own Cup Noodles
P yk_akarenga shop 35.4525 139.6425 1.25 eve o=S | 요코하마 아카렌가 창고|横滨红砖仓库|Yokohama Red Brick Warehouse|横浜赤レンガ倉庫 | 빨간 벽돌 창고 두 동의 가게·이벤트 광장 | Two red-brick warehouses of shops and events
P yk_cosmo fun 35.4557 139.6355 1 | 요코하마 코스모월드|横滨宇宙世界|Yokohama Cosmo World|よこはまコスモワールド | 관람차 놀이공원 | Ferris wheel amusement park
P yk_ramen fun 35.5098 139.6145 1.5 o=11-21 | 신요코하마 라멘 박물관|新横滨拉面博物馆|Shin-Yokohama Ramen Museum|新横浜ラーメン博物館 | 지역 라멘 맛보기 | Taste regional ramen
P yk_landmark nature 35.4546 139.6315 1 | 랜드마크 타워 스카이가든|地标塔空中花园|Landmark Tower Sky Garden|スカイガーデン | 69층 전망대 | 69th-floor observatory
P yk_kishamichi nature 35.4529 139.6347 0.5 | 기샤미치 산책로|汽车道|Kishamichi Promenade|汽車道 | 옛 철길 산책로 | Old railway promenade
P yk_queens shop 35.4560 139.6320 1 o=11-20 | 퀸즈 스퀘어·마크이즈|皇后广场|Queen's Square & MARK IS|クイーンズスクエア | 미나토미라이 쇼핑 | Minato Mirai shopping
Z yk_z2 | 야마시타·차이나타운 | Yamashita & Chinatown
P yk_osanbashi night 35.4512 139.6476 0.75 eve o=A | 오산바시 국제여객터미널|大栈桥国际客船码头|Osanbashi Pier|大さん橋国際客船ターミナル | 24시간 무료 옥상에서 보는 항구 야경 | Free 24-hour rooftop deck with harbor views
P yk_yamashita nature 35.4458 139.6503 1 o=A | 야마시타 공원|山下公园|Yamashita Park|山下公園 | 바다를 따라 걷는 1930년 개원 공원 | Seaside park opened in 1930
P yk_chinatown food 35.4429 139.6460 1.5 lunch o=10-20 | 요코하마 차이나타운|横滨中华街|Yokohama Chinatown|横浜中華街 | 600곳 넘는 가게가 모인 중화 거리 | Over 600 shops in one of the largest Chinatowns
P yk_chinatown_food food 35.4427 139.6452 1 | 차이나타운 먹거리|中华街美食|Chinatown Street Food|中華街食べ歩き | 만두·딤섬 길거리 음식 | Buns and dim sum
P yk_motomachi shop 35.4384 139.6457 1 | 모토마치 쇼핑 스트리트|元町购物街|Motomachi Shopping Street|元町ショッピングストリート | 옛 양식 상점가 | Classic shopping street
P yk_harbor nature 35.4402 139.6547 0.5 | 항구가 보이는 언덕 공원|港见丘公园|Harbor View Park|港の見える丘公園 | 항구 전망 정원 | Garden overlooking the port
P yk_marine palace 35.4467 139.6513 0.5 o=10-17 x=1 | 히카와마루|冰川丸|Hikawa Maru|氷川丸 | 옛 여객선 박물관 | Historic ocean liner
P yk_gaikoku palace 35.4379 139.6509 0.75 | 야마테 서양관|山手西洋馆|Yamate Western Houses|山手西洋館 | 언덕 위 서양 주택 | Western houses on the bluff
P yk_kanteibyo palace 35.4425 139.6452 0.25 | 관제묘|关帝庙|Kanteibyo Temple|関帝廟 | 차이나타운 사원 | Chinatown temple
Z yk_z3 | 혼모쿠 | Honmoku
P yk_sankeien nature 35.4174 139.6629 2 am o=D | 산케이엔|三溪园|Sankeien Garden|三溪園 | 옛 건축 17동을 옮겨 놓은 일본 정원 | Japanese garden with 17 relocated historic buildings
P yk_hakkeijima fun 35.3365 139.6458 4 | 요코하마 핫케이지마 시파라다이스|八景岛海岛乐园|Hakkeijima Sea Paradise|八景島シーパラダイス | 섬 수족관 놀이공원 | Island aquarium and rides

C miyakojima jp 24.8050 125.2810 0 150 | 미야코지마|宫古岛|Miyakojima|宮古島 | 이라부 대교와 요나하 마에하마 비치, 다리로 섬을 잇는 바다 드라이브 | Bridge-hopping sea drives past Irabu Bridge and Yonaha Maehama Beach
A MMY 24.7828 125.2950 15 | 미야코 공항|宫古机场|Miyako (MMY)|宮古空港
A SHI 24.8267 125.1447 25 | 시모지시마 공항|下地岛机场|Shimojishima (SHI)|下地島空港
S mk_stay_hirara 24.8040 125.2800 | 히라라 시내|平良市区|Hirara Downtown|平良市街地 | 미야코 공항에서 가깝고 식당이 모인 섬 중심가 | Island center with restaurants, close to Miyako Airport
S mk_stay_south 24.7280 125.3560 | 남부 리조트 해안|南部度假海岸|South Coast Resorts|南部リゾート | 시기라 비치 쪽 리조트가 모인 남쪽 해안 | Resort strip on the south coast near Shigira Beach
Z mk_z1 | 이라부·시모지시마 | Irabu & Shimoji
P mk_irabu nature 24.8150 125.2430 0.75 o=A | 이라부 대교|伊良部大桥|Irabu Bridge|伊良部大橋 | 길이 3,540m, 통행료 없는 다리 중 일본에서 가장 긴 다리 | 3,540 m, Japan's longest toll-free bridge
P mk_17end nature 24.8440 125.1480 1 eve o=A | 시모지시마 17END|下地岛17END|Shimoji 17END|下地島17END | 활주로 북쪽 끝 해변, 수영 금지 | Beach at the runway's north end, no swimming
P mk_tooriike nature 24.82373 125.13617 0.75 o=A | 도오리이케|通池|Tooriike Ponds|通り池 | 바다와 동굴로 이어진 두 연못, 현 천연기념물 | Twin ponds linked to the sea by caves, prefectural natural monument
P mk_watsu nature 24.8405 125.1600 1 | 와이와이 해변 (사와다)|佐和田海滨|Sawada Beach|佐和田の浜 | 바위가 흩어진 얕은 바다 | Shallow sea dotted with rocks
P mk_nakanoshima nature 24.7900 125.1700 1 | 나카노시마 해변 (시모지)|中之岛海滩|Nakanoshima Beach|中の島ビーチ | 스노클링 명소 | Snorkelling spot
P mk_nagamahama nature 24.8100 125.1600 1 | 나가마하마 해변|长间滨|Nagamahama Beach|長間浜 | 한적한 노을 해변 | Quiet sunset beach
Z mk_z2 | 남부·동부 | South & East
P mk_maehama nature 24.7330 125.2620 1.5 o=A | 요나하 마에하마 비치|与那霸前滨海滩|Yonaha Maehama Beach|与那覇前浜ビーチ | 약 7km 이어지는 흰 모래 해변 | White sand beach stretching about 7 km
P mk_kurima nature 24.72543 125.26371 0.75 o=A | 구리마 대교|来间大桥|Kurima Bridge|来間大橋 | 마에하마 남쪽에서 구리마섬으로 가는 1,690m 다리 | 1,690 m bridge to Kurima Island south of Maehama
P mk_hennazaki nature 24.7190 125.4710 1.25 o=D | 히가시헨나자키|东平安名崎|Cape Higashi-Hennazaki|東平安名崎 | 약 2km 뻗은 동쪽 끝 곶과 24.5m 흰 등대 | Eastern cape about 2 km long with a 24.5 m white lighthouse
P mk_aragusuku nature 24.7613 125.4223 1 | 아라구스쿠 해변|新城海岸|Aragusuku Beach|新城海岸 | 스노클링 해변 | Snorkelling beach
P mk_imgya nature 24.7248 125.3583 1 | 임갸 마린가든|因加海洋花园|Imgya Marine Garden|イムギャーマリンガーデン | 스노클링 만 | Snorkelling cove
P mk_shigira nature 24.7199 125.3348 1 | 시기라 황금 온천|西吉拉黄金温泉|Shigira Ogon Onsen|シギラ黄金温泉 | 바다 보이는 온천 | Ocean-view hot spring
Z mk_z3 | 북부·시내 근교 | North & near Hirara
P mk_sunayama nature 24.83926 125.28061 1 o=A | 스나야마 비치|砂山海滩|Sunayama Beach|砂山ビーチ | 모래 언덕 너머 작은 만, 아치 바위 | Small cove past a sand dune with an arch rock
P mk_ikema nature 24.9190 125.2630 0.75 o=A | 이케마 대교|池间大桥|Ikema Bridge|池間大橋 | 섬 북쪽 끝에서 이케마섬으로 가는 1,425m 다리 | 1,425 m bridge from the north tip to Ikema Island
P mk_hirara food 24.8032 125.3030 1 | 히라라 시내 미야코 소바|宫古荞麦面|Miyako Soba in Hirara|宮古そば | 섬 국수 식당가 | Island noodle restaurants
P mk_island shop 24.8000 125.2850 1 | 미야코 섬 시장 (미야코마루)|宫古岛市场|Miyako Island Market|島の駅みやこ | 망고·특산물 시장 | Mango and local produce market

C zhangjiajie cn 29.1170 110.4790 0 200 | 장가계|张家界|Zhangjiajie|張家界 | 천문산과 무릉원 사암 봉우리 숲, 케이블카·엘리베이터로 오르는 산 | Tianmen Mountain and the sandstone pillars of Wulingyuan, reached by cable car and lift
A DYG 29.1028 110.4433 20 | 장가계 허화 공항|张家界荷花国际机场|Zhangjiajie Hehua (DYG)|張家界荷花空港
S zj_stay_city 29.1250 110.4700 | 장가계 시내·장가계 서역 주변|张家界市区·张家界西站周边|Zhangjiajie City & West Stn|張家界市街・張家界西駅周辺 | 공항·고속철역이 가깝고 천문산 산문까지 셔틀로 가는 곳 | Near the airport and high-speed rail, shuttle to the Tianmen gate
S zj_stay_wly 29.3460 110.5470 | 무릉원 지구|武陵源区|Wulingyuan District|武陵源地区 | 무릉원 입구 마을, 4일 유효 입장권으로 경구를 며칠 드나들기 좋은 곳 | Gateway town for multi-day entry to the Wulingyuan core area
Z zj_z1 | 장가계 시내·천문산 | Zhangjiajie City & Tianmen
P zj_tianmen nature 29.0525 110.4825 5 am o=D | 장가계 천문산|张家界天门山|Tianmen Mountain|天門山 | 천문동 구멍과 절벽 잔도가 있는 시내 남쪽 산, 지금은 C선 케이블카로 올라요 | Mountain with the Heaven's Gate arch and cliff walkways, now reached via Line C
P zj_guihe food 29.1200 110.4800 1 | 장가계 시내 먹거리 거리|张家界美食街|Zhangjiajie Food Street|張家界グルメ街 | 토가족 요리 | Tujia dishes
P zj_tujia palace 29.1275 110.4582 1 | 토가풍정원|土家风情园|Tujia Folk Customs Park|土家風情園 | 토가족 전통 건축 | Tujia traditional buildings
P zj_tianmen_cave nature 29.0507 110.4830 1 | 천문동|天门洞|Tianmen Cave|天門洞 | 산에 뚫린 큰 구멍 | Natural arch in the mountain
P zj_xibu food 29.1200 110.4800 1 | 장가계 시부제|溪布街|Xibu Street|渓布街 | 토가족 풍 거리 | Tujia-style street
Z zj_z2 | 무릉원 핵심 경구 | Wulingyuan Core Area
P zj_jinbian nature 29.33387 110.4389 3 am o=D | 장가계 금편계곡|金鞭溪|Golden Whip Stream|金鞭渓 | 사암 봉우리 사이 7.5km 계곡 산책길 | 7.5 km stream trail between sandstone pillars
P zj_yuanjiajie nature 29.3480 110.4400 4 am o=D | 원가계·백룡 엘리베이터|袁家界·百龙天梯|Yuanjiajie & Bailong Elevator|袁家界・百龍エレベーター | 326m 절벽 엘리베이터로 오르는 봉우리 숲 전망 구역 | Pillar-forest viewpoints reached by a 326 m cliff lift
P zj_huangshizhai nature 29.3328 110.42621 3 o=D | 장가계 황석채|黄石寨|Huangshi Village|黄石寨 | 케이블카로 오르는 국가삼림공원 안 높은 전망대 | Cable-car summit lookout inside the forest park
P zj_tianzi nature 29.3950 110.4500 3 o=D | 장가계 천자산|天子山|Tianzi Mountain|天子山 | 서해 봉우리 숲과 하룡 공원이 있는 북쪽 고원 | Northern plateau with the West Sea pillars and He Long Park
P zj_shili nature 29.36192 110.48867 1.5 o=D | 장가계 십리화랑|十里画廊|Ten-Mile Gallery|十里画廊 | 소형 관광열차로 보는 봉우리 협곡 | Canyon of rock pillars seen from a small sightseeing train
P zj_baofeng nature 29.3258 110.5469 1 | 보봉호|宝峰湖|Baofeng Lake|宝峰湖 | 산속 호수 유람선 | Mountain lake boat ride
P zj_avatar nature 29.3452 110.4372 1 | 아바타 할렐루야산 (건곤주)|乾坤柱|Avatar Hallelujah Mountain|乾坤柱 | 영화 배경 바위 기둥 | Rock pillar of film fame
P zj_bailong fun 29.3519 110.4626 0.5 | 백룡 엘리베이터|百龙天梯|Bailong Elevator|百龍エレベーター | 절벽 유리 엘리베이터 | Glass cliff elevator
Z zj_z3 | 장가계 대협곡 | Zhangjiajie Grand Canyon
P zj_canyon nature 29.3990 110.6970 3 am o=D | 장가계 대협곡 유리다리|张家界大峡谷玻璃桥|Grand Canyon Glass Bridge|張家界大峡谷ガラス橋 | 협곡 위 약 300m 높이에 걸린 길이 430m 유리다리 | 430 m glass bridge about 300 m above the canyon floor

C sendai jp 38.2601 140.8822 1 130 | 센다이|仙台|Sendai|仙台 | 즈이호덴과 센다이성터, 규탄과 마쓰시마 당일치기 | Date Masamune's Zuihoden, castle ruins, beef tongue and Matsushima day trips
A SDJ 38.1397 140.9170 25 | 센다이공항|仙台机场|Sendai (SDJ)|仙台空港
S sd_stay_station 38.2601 140.8822 | 센다이역 주변|仙台站周边|Around Sendai Stn|仙台駅周辺 | 공항 액세스선·센세키선·루프루 버스가 모두 서는 곳 | Hub for the airport line, Senseki Line and Loople bus
S sd_stay_kokubuncho 38.2650 140.8720 | 이치반초·고쿠분초|一番町·国分町|Ichibancho & Kokubuncho|一番町・国分町 | 아케이드 상점가와 식당이 모인 시내 중심 | Downtown arcades and restaurants
Z sd_z1 | 센다이 시내 | Central Sendai
P sd_zuihoden palace 38.25048 140.8667 1 am o=D | 즈이호덴|瑞凤殿|Zuihoden Mausoleum|瑞鳳殿 | 다테 마사무네의 영묘, 화려한 모모야마 양식 | Date Masamune's mausoleum in ornate Momoyama style
P sd_castle palace 38.2530 140.8560 1 o=A | 센다이성터|仙台城迹|Sendai Castle Ruins|仙台城跡 | 아오바성 터, 마사무네 기마상과 시내 전망 | Aoba Castle site with Masamune's statue and city views
P sd_jozenji nature 38.2660 140.8680 0.75 eve o=A | 조젠지 거리|定禅寺通|Jozenji-dori Avenue|定禅寺通 | 느티나무 가로수 길, 겨울 빛의 페이전트 | Zelkova-lined avenue, lit up for the winter Pageant of Starlight
P sd_gyutan food 38.2601 140.8822 1 lunch dinner o=F | 센다이역 규탄 거리|仙台站牛舌街|Sendai Stn Gyutan Street|仙台駅牛たん通り | 역 3층 규탄(소 혀 구이) 식당 골목 | Beef tongue restaurant row on the station's 3rd floor
P sd_ichibancho shop 38.2589 140.8731 1 | 이치반초 상점가|一番町商店街|Ichibancho Shopping Arcade|一番町 | 지붕 덮인 상점가 | Covered shopping arcade
P sd_morning food 38.2586 140.8785 0.75 | 센다이 아침시장|仙台朝市|Sendai Morning Market|仙台朝市 | 역 근처 재래시장 | Market near the station
P sd_osaki palace 38.2696 140.8454 0.5 | 오사키 하치만궁|大崎八幡宫|Osaki Hachimangu|大崎八幡宮 | 국보 검은 옻칠 신사 | National-treasure lacquered shrine
P sd_mediatheque palace 38.2655 140.8655 0.5 | 센다이 미디어테크|仙台媒体中心|Sendai Mediatheque|せんだいメディアテーク | 이토 도요 건축 | Toyo Ito's landmark building
P sd_zundamochi food 38.2604 140.8824 0.5 | 즌다모치|毛豆麻糬|Zunda Mochi|ずんだ餅 | 풋콩 떡 | Edamame paste mochi
P sd_jozenji_light night 38.2645 140.8650 1 | 센다이 빛의 페이전트 (12월)|仙台光之盛宴|Sendai Pageant of Starlight (Dec)|光のページェント | 12월 조명 축제 · 날짜 확인 | December illuminations; check dates
P sd_aoba nature 38.2536 140.8581 0.5 | 아오바산 공원 (다테 마사무네 동상)|青叶山|Aobayama Park|青葉山公園 | 기마상 전망 | Equestrian statue lookout
Z sd_z2 | 마쓰시마 | Matsushima
P sd_zuiganji palace 38.3712 141.0597 1.25 am o=D | 마쓰시마 즈이간지|松岛瑞严寺|Zuiganji Temple|瑞巌寺 | 마사무네가 1609년 다시 지은 국보 선종 사찰 | National Treasure Zen temple rebuilt by Masamune in 1609
P sd_godaido palace 38.3697 141.0629 0.5 o=D | 마쓰시마 고다이도|松岛五大堂|Matsushima Godaido|松島五大堂 | 다리로 건너는 작은 섬 위 불당, 1604년 | Small 1604 hall on an islet reached by bridges
P sd_oshima nature 38.3670 141.0575 0.75 o=D | 마쓰시마 오지마|松岛雄岛|Ojima Island|雄島 | 바위굴과 비석이 남은 수행의 섬 | Island of carved meditation caves and stone monuments
P sd_oyster food 38.3684 141.0588 1 | 마쓰시마 굴구이|松岛烤牡蛎|Matsushima Grilled Oysters|松島焼き牡蠣 | 겨울 굴 오두막 | Winter oyster huts
P sd_entsuin palace 38.3720 141.0610 0.5 o=9-15.5 | 엔쓰인|圆通院|Entsuin Temple|円通院 | 이끼 정원 절 | Moss garden temple
Z sd_z3 | 아키우 | Akiu
P sd_akiu nature 38.2265 140.7180 3 o=D | 아키우 온천|秋保温泉|Akiu Onsen|秋保温泉 | 센다이 시내에서 버스로 가는 온천 마을 | Hot spring town reached by bus from Sendai
P sd_yamadera palace 38.3107 140.4355 3 | 야마데라|山寺|Yamadera|山寺 | 천 개 계단 절벽 절 | Cliffside temple of 1,000 steps
P sd_zao nature 38.1519 140.4100 6 | 자오 수빙·온천|藏王树冰|Zao Snow Monsters & Onsen|蔵王樹氷 | 겨울 수빙 | Winter rime-ice 'snow monsters'

C manila ph 14.5995 120.9842 0 240 | 마닐라|马尼拉|Manila|マニラ | 스페인 시대 성벽 도시 인트라무로스와 마닐라만 노을, 마카티·BGC 도심 | Spanish-era walled city of Intramuros, Manila Bay sunsets and the Makati and BGC business districts
A MNL 14.5086 121.0198 40 | 니노이 아키노 국제공항|尼诺伊·阿基诺国际机场|Ninoy Aquino Intl (MNL)|ニノイ・アキノ国際空港
S ml_stay_makati 14.5547 121.0244 | 마카티|马卡蒂|Makati|マカティ | 쇼핑몰·호텔이 모인 업무 지구, 공항·BGC가 가깝고 그랩 잡기 쉬운 곳 | Business district of malls and hotels, close to the airport and BGC
S ml_stay_malate 14.5720 120.9850 | 말라테·에르미타|马拉特·埃尔米塔|Malate & Ermita|マラテ・エルミタ | 마닐라만·리살 공원 옆, 인트라무로스까지 가까운 구시가 쪽 | Bay-side old town near Rizal Park and Intramuros
Z ml_z1 | 인트라무로스 | Intramuros
P ml_intramuros palace 14.5896 120.9747 3 am o=A | 인트라무로스|王城区|Intramuros|イントラムロス | 스페인 시대 성벽으로 둘러싸인 마닐라의 옛 중심 | Manila's historic core inside Spanish-era walls
P ml_fortsantiago palace 14.5953 120.9707 1.5 am o=D | 산티아고 요새|圣地亚哥堡|Fort Santiago|サンチャゴ要塞 | 파시그강 어귀의 옛 요새, 리살이 갇혔던 국립 성지 | Old fort at the Pasig River mouth, a national shrine linked to Rizal
P ml_sanagustin palace 14.5889 120.9751 1 am o=D | 산 아구스틴 성당|圣奥古斯丁教堂|San Agustin Church|サン・オーガスチン教会 | 유네스코 세계유산 필리핀 바로크 성당, 박물관이 붙어 있어요 | UNESCO-listed baroque church with a museum
P ml_casa palace 14.5897 120.9751 0.75 | 카사 마닐라|马尼拉之家|Casa Manila|カーサ・マニラ | 스페인 시대 저택 박물관 | Spanish-colonial house museum
P ml_jeepney fun 14.5900 120.9750 0.5 | 지프니·칼레사 투어|吉普尼|Jeepney & Kalesa Ride|ジープニー | 인트라무로스 마차 | Horse-cart ride in Intramuros
P ml_manila_cathedral palace 14.5915 120.9736 0.5 | 마닐라 대성당|马尼拉大教堂|Manila Cathedral|マニラ大聖堂 | 인트라무로스 성당 | Intramuros cathedral
Z ml_z2 | 에르미타·말라테 | Ermita & Malate
P ml_rizal nature 14.5826 120.9787 1 am o=A | 리살 공원|黎刹公园|Rizal Park (Luneta)|リサール公園 | 리살 기념비와 순교지가 있는 국가 대표 공원 | National park with the Rizal Monument and martyrdom site
P ml_baywalk night 14.5700 120.9810 1 eve o=A | 마닐라 베이 산책로|马尼拉湾海滨步道|Manila Bay Baywalk|マニラ湾ベイウォーク | 록사스 대로를 따라 마닐라만 노을을 보는 길 | Roxas Boulevard walk for Manila Bay sunsets
P ml_moa shop 14.5352 120.9816 2 | SM 몰 오브 아시아|亚洲购物中心|SM Mall of Asia|SMモール・オブ・アジア | 바닷가 대형 쇼핑몰 · 노을 | Huge bayside mall at sunset
P ml_museum palace 14.5869 120.9813 1.5 | 필리핀 국립박물관|菲律宾国家博物馆|National Museum of the Philippines|フィリピン国立博物館 | 무료 국립박물관 | Free national museum
P ml_bay_sunset night 14.5658 120.9840 1 | 마닐라 베이 노을 산책로|马尼拉湾日落|Manila Bay Sunset Walk|マニラ湾サンセット | 바다 노을 산책 | Bayside sunset walk
P ml_okada fun 14.5142 120.9804 2 | 오카다 마닐라 분수|奥卡达马尼拉|Okada Manila Fountain|オカダ・マニラ | 리조트 분수 쇼 | Resort fountain show
Z ml_z3 | 비논도 | Binondo
P ml_binondo food 14.6000 120.9743 2 lunch o=F | 비논도 차이나타운|岷伦洛华人区|Binondo Chinatown|ビノンド・チャイナタウン | 1594년에 생긴 세계에서 가장 오래된 차이나타운 | The world's oldest Chinatown, founded in 1594
P ml_binondo_food food 14.6002 120.9751 1 | 비논도 먹거리 투어|岷伦洛美食|Binondo Food Crawl|ビノンド食べ歩き | 세계에서 가장 오래된 차이나타운 간식 | Snacks in the world's oldest Chinatown
Z ml_z4 | 마카티·BGC | Makati & BGC
P ml_ayala nature 14.5570 121.0240 1 eve o=A | 아얄라 트라이앵글 가든|阿亚拉三角花园|Ayala Triangle Gardens|アヤラ・トライアングル・ガーデン | 마카티 업무 지구 한가운데 공원, 연말 빛 축제 | Park in the heart of Makati, with a year-end light show
P ml_bgc shop 14.5509 121.0509 2 eve o=S | BGC 하이 스트리트|BGC高街|Bonifacio High Street|ボニファシオ・ハイストリート | 보니파시오 글로벌 시티의 걷기 좋은 쇼핑·식당 거리 | Walkable shopping and dining street in Bonifacio Global City
P ml_greenbelt shop 14.5530 121.0214 1.5 | 그린벨트 몰|绿带购物中心|Greenbelt Mall|グリーンベルト | 공원 속 쇼핑몰 | Mall around a garden
P ml_bgc_food food 14.5511 121.0501 1 | BGC 먹거리 (하이 스트리트)|BGC美食|BGC Dining|BGCグルメ | 신도시 식당가 | New-town dining
P ml_tagaytay nature 14.0993 120.9392 6 | 타가이타이 (따알 화산 전망)|大雅台|Tagaytay (Taal Volcano View)|タガイタイ | 화산 호수 전망 마을 | Ridge town overlooking Taal Volcano
P ml_poblacion night 14.5662 121.0314 1 | 포블라시온 (마카티 밤거리)|波布拉西翁|Poblacion, Makati|ポブラシオン | 바·식당 거리 | Bar and dining district

C yufuin jp 33.2647 131.3564 0 80 | 유후인|由布院|Yufuin|由布院 | 긴린코와 유노츠보 거리, 유후다케가 보이는 온천 마을 | Hot-spring town with Lake Kinrin, Yunotsubo Street and Mt. Yufu views
A FUK 33.5859 130.4507 130 | 후쿠오카공항|福冈机场|Fukuoka (FUK)|福岡空港
S yf_stay_station 33.2640 131.3562 | 유후인 역 주변|由布院站周边|Around Yufuin Stn|由布院駅周辺 | 열차·고속버스가 서는 곳, 짐 두고 걷기 편함 | Train and highway-bus hub, easy to arrive and leave
S yf_stay_kinrinko 33.2652 131.3680 | 긴린코·가와카미|金鳞湖·川上|Lake Kinrin & Kawakami|金鱗湖・川上 | 호수와 유노츠보 거리가 가까운 마을 안쪽 | Inner town by the lake and Yunotsubo Street
Z yf_z1 | 유후인 마을 | Yufuin Town
P yf_station fun 33.2647 131.3564 0.5 o=A | 유후인 역|由布院站|Yufuin Station|由布院駅 | 건축가 이소자키 아라타가 설계한 역, 지금은 임시역사 | Isozaki Arata-designed station, now in a temporary building
P yf_bus fun 33.2642 131.3568 0.25 o=D | 유후인 버스센터|由布院巴士中心|Yufuin Bus Center|由布院駅前バスセンター | 후쿠오카행 고속버스와 유후다케 가는 버스를 타는 곳 | Highway buses to Fukuoka and local buses to Mt. Yufu
P yf_yunotsubo shop 33.2652 131.3640 1.5 o=S | 유노츠보 거리|汤之坪街道|Yunotsubo Street|湯の坪街道 | 역에서 긴린코로 이어지는 가게·카페·갤러리 길 | Street of shops, cafes and galleries toward Lake Kinrin
P yf_kinrinko nature 33.2659 131.3690 1 am o=A | 긴린코|金鳞湖|Lake Kinrin|金鱗湖 | 한 바퀴 약 400m 산책로, 겨울 이른 아침 물안개 | 400m lakeside path, morning mist in winter
P yf_unagi palace 33.2590 131.3630 0.5 o=D | 우나기히메 신사|宇奈岐日女神社|Unagihime Shrine|宇奈岐日女神社 | 유수 도랑이 둘러싼 유후인 마을의 신사 | Village shrine ringed by a flowing moat
P yf_floral shop 33.2675 131.3656 0.5 | 유후인 플로럴 빌리지|汤布院花卉村|Yufuin Floral Village|湯布院フローラルヴィレッジ | 동화풍 소품 마을 | Storybook craft village
P yf_bspeak food 33.2671 131.3639 0.5 | 유노쓰보 롤케이크·고로케|汤之坪美食|Yunotsubo Street Snacks|湯の坪食べ歩き | 롤케이크·금상 고로케 | Roll cakes and croquettes
P yf_museum palace 33.2620 131.3640 0.5 | 유후인 스테인드글라스 미술관|汤布院彩绘玻璃美术馆|Yufuin Stained Glass Museum|湯布院ステンドグラス美術館 | 영국 앤티크 스테인드글라스 | Antique English stained glass
P yf_onsen fun 33.2660 131.3580 1 | 유후인 당일 온천|汤布院温泉|Yufuin Day Onsen|湯布院日帰り温泉 | 노천탕 당일 입욕 | Day-use open-air baths
P yf_kinrin_mist nature 33.2672 131.3678 0.5 | 유후인 마을 산책 (긴린코 아침 안개)|金鳞湖晨雾|Kinrinko Morning Mist|金鱗湖の朝霧 | 겨울 아침 물안개 | Winter morning mist
P yf_toyo fun 33.2629 131.3553 1 | 유후인 소바·디저트 거리|汤布院荞麦面|Yufuin Soba & Desserts|湯布院そば | 소바·푸딩 | Soba and puddings
P yf_snoopy shop 33.2671 131.3639 0.5 | 유후인 캐릭터 숍 거리|汤布院角色商店|Yufuin Character Shops|湯布院キャラクターショップ | 캐릭터 잡화 | Character goods
Z yf_z2 | 유후다케 | Mt. Yufu
P yf_yufudake nature 33.2825 131.3890 5 am o=A | 유후다케|由布岳|Mt. Yufu|由布岳 | 해발 1,583m, 유후인 어디서나 보이는 산 | 1,583m mountain visible from all over Yufuin

C samui th 9.5300 100.0620 0 450 | 코사무이|苏梅岛|Koh Samui|サムイ島 | 빅붓과 폭포, 해변과 앙통 해양공원 | Big Buddha, waterfalls, beaches and Ang Thong Marine Park
A USM 9.5478 100.0622 15 | 사무이공항|苏梅机场|Samui (USM)|サムイ空港
S sm_stay_chaweng 9.5300 100.0630 | 차웽|查汶|Chaweng|チャウエン | 공항에서 가깝고 가게와 식당이 많은 번화한 해변 | Busy beach close to the airport with shops and restaurants
S sm_stay_lamai 9.4760 100.0560 | 라마이|拉迈|Lamai|ラマイ | 힌타 힌야이와 가까운 섬 남동쪽 해변 | Southeast beach near Hin Ta Hin Yai
Z sm_z1 | 북동쪽 | Northeast
P sm_bigbuddha palace 9.57083 100.0598 1 am o=D | 빅붓|大佛寺|Big Buddha (Wat Phra Yai)|ビッグブッダ | 코팬섬 위 높이 12m 황금 불상 | 12 m golden Buddha on Ko Fan islet
P sm_fishermans food 9.5587 100.0315 1.5 | 피셔맨스 빌리지 워킹 스트리트|渔人村夜市|Fisherman's Village Walking Street|フィッシャーマンズ・ビレッジ | 금요일 밤 시장 | Friday night market
P sm_chaweng nature 9.5300 100.0610 1 | 차웽 비치|查汶海滩|Chaweng Beach|チャウエンビーチ | 가장 번화한 해변 | Busiest beach
P sm_central shop 9.5302 100.0608 1 | 센트럴 사무이|中央购物中心|Central Samui|セントラル・サムイ | 차웽 쇼핑몰 | Chaweng shopping mall
P sm_wat_plai palace 9.5711 100.0670 0.5 | 왓 플라이 램|普莱兰寺|Wat Plai Laem|ワット・プライレーム | 호수 위 18팔 관음상 | 18-armed Guanyin on a lake
P sm_bophut night 9.5646 100.0213 1 | 보풋 해변 식당가|波普海滩|Bophut Beach Dining|ボプット | 해변 저녁 식당 | Beachfront dinners
P sm_chaweng_night night 9.5275 100.0593 1 | 차웽 밤거리|查汶夜生活|Chaweng Nightlife|チャウエン・ナイトライフ | 바·쇼 거리 | Bars and shows
Z sm_z2 | 남동쪽·섬 안 | South and interior
P sm_hintahinyai nature 9.452 100.0397 0.75 o=A | 힌타 힌야이|公公婆婆石|Hin Ta Hin Yai|ヒンタ・ヒンヤイ | 라마이 남쪽 바닷가의 두 바위 | Two rock formations on the coast south of Lamai
P sm_khunaram palace 9.44996 100.00066 0.75 o=D | 왓 쿠나람|昆拿兰寺|Wat Khunaram|ワット・クナーラーム | 미라 승려를 모신 절 | Temple that houses a mummified monk
P sm_lamai nature 9.4625 100.0450 1 | 라마이 비치|拉迈海滩|Lamai Beach|ラマイビーチ | 조용한 해변 | Quieter beach
P sm_secret nature 9.4827 99.9948 1 | 시크릿 부다 가든|秘密佛园|Secret Buddha Garden|シークレット・ブッダ・ガーデン | 산속 조각 정원 | Hilltop sculpture garden
Z sm_z3 | 나무앙 일대 | Na Muang area
P sm_namuang nature 9.4667 99.9726 2 am o=D | 나무앙 폭포|那木昂瀑布|Na Muang Waterfall|ナムアン滝 | 2단으로 떨어지는 섬 안 폭포 | Two-tier waterfall in the island's interior
P sm_safari fun 9.46678 99.98811 2 o=D | 나무앙 사파리 파크|那木昂野生动物园|Namuang Safari Park|ナムアン・サファリパーク | 폭포 두 번째 입구 옆 동물 쇼 | Animal shows beside the second entrance to the waterfall
P sm_lipanoi nature 9.4840 99.9262 1 | 리파 노이 해변|利帕诺伊海滩|Lipa Noi Beach|リパノイビーチ | 노을 해변 | Sunset beach
Z sm_z4 | 바다 | Sea
P sm_angthong nature 9.6279 99.6791 8 am o=D | 앙통 국립해양공원|红统国家海洋公园|Ang Thong Marine Park|アントン国立海洋公園 | 42개 섬이 모인 바다 공원, 투어로만 가요 | Archipelago of 42 islands reached by tour

C beijing cn 39.9100 116.3970 1 130 | 베이징|北京|Beijing|北京 | 자금성과 천단공원, 이화원과 만리장성 | Forbidden City, Temple of Heaven, Summer Palace and the Great Wall
A PEK 40.0799 116.6031 40 | 베이징 서우두공항|首都机场|Beijing Capital (PEK)|北京首都空港
A PKX 39.5098 116.4105 50 | 베이징 다싱공항|大兴机场|Beijing Daxing (PKX)|北京大興空港
S bj_stay_wangfujing 39.9140 116.4110 | 왕푸징|王府井|Wangfujing|王府井 | 자금성 동쪽의 번화가 | Busy shopping area east of the Forbidden City
S bj_stay_qianmen 39.8990 116.3980 | 첸먼|前门|Qianmen|前門 | 천안문광장 남쪽, 천단공원으로 가기 좋은 곳 | South of Tiananmen Square, handy for the Temple of Heaven
Z bj_z1 | 도심 | Central Beijing
P bj_forbidden palace 39.9163 116.3972 3 am o=D x=1 | 자금성|故宫|Forbidden City|紫禁城 | 고궁박물원, 월요일 휴관·예약제 | The Palace Museum, booking required, closed Mondays
P bj_tiananmen palace 39.9055 116.3976 1 am o=D | 천안문광장|天安门广场|Tiananmen Square|天安門広場 | 실명 예약 후 들어가는 광장 | Square entered with a real-name reservation
P bj_shichahai night 39.9400 116.3850 2 eve o=A | 스차하이|什刹海|Shichahai|什刹海 | 호수와 후통, 저녁 산책 거리 | Lakes and hutong lanes for an evening stroll
P bj_wangfujing food 39.9069 116.4053 1 | 왕푸징|王府井|Wangfujing|王府井 | 쇼핑·먹거리 거리 | Shopping and snack street
P bj_duck food 39.8937 116.3919 1 | 첸먼 베이징 카오야 거리|前门烤鸭|Qianmen Peking Duck|前門北京ダック | 오리구이 노포 거리 | Roast duck restaurants
P bj_hutong palace 39.9358 116.3969 1 | 난뤄구샹 후퉁|南锣鼓巷|Nanluoguxiang Hutong|南鑼鼓巷 | 옛 골목 상점가 | Old alley shops
P bj_jingshan nature 39.9245 116.3904 0.75 | 징산 공원|景山公园|Jingshan Park|景山公園 | 자금성 전경 언덕 | Hill overlooking the Forbidden City
P bj_lama palace 39.9456 116.4110 1 | 옹화궁|雍和宫|Lama Temple|雍和宮 | 티베트 불교 사원 | Tibetan Buddhist temple
P bj_798 shop 39.9828 116.4905 1.5 | 798 예술구|798艺术区|798 Art District|798芸術区 | 공장 개조 갤러리 지구 | Factory-turned gallery district
P bj_beihai nature 39.9264 116.3825 1.5 | 북해 공원|北海公园|Beihai Park|北海公園 | 흰 탑 호수 공원 | Lake park with White Dagoba
P bj_jianbing food 39.9300 116.4000 0.5 | 젠빙·자장면 (베이징 명물)|煎饼炸酱面|Jianbing & Zhajiangmian|煎餅・炸醤麺 | 베이징 길거리 음식 | Beijing street food
P bj_qianmen shop 39.8937 116.3919 1 | 첸먼 거리|前门大街|Qianmen Street|前門大街 | 옛 상점가 | Old shopping street
P bj_houhai night 39.9410 116.3870 1 | 허우하이 호숫가 바|后海|Houhai Lake Bars|后海 | 호수 밤 산책 | Lakeside night walk
Z bj_z2 | 남쪽 | South
P bj_tiantan palace 39.8822 116.4066 2 am o=D | 천단공원|天坛公园|Temple of Heaven|天壇公園 | 기년전과 원구단이 있는 제단 공원 | Altar park with the Hall of Prayer for Good Harvests
Z bj_z3 | 서북쪽 | Northwest
P bj_summerpalace palace 39.9999 116.2755 3.5 o=D | 이화원|颐和园|Summer Palace|頤和園 | 쿤밍호와 만수산의 황실 정원 | Imperial garden of Kunming Lake and Longevity Hill
P bj_oldsummer palace 40.0050 116.2948 2 | 원명원|圆明园|Old Summer Palace|円明園 | 옛 궁전 유적 | Ruins of the old palace
Z bj_z4 | 근교 | Day trip
P bj_badaling nature 40.35602 116.00683 5 am o=D | 만리장성 팔달령|八达岭长城|Badaling Great Wall|八達嶺長城 | 시내 서북쪽 약 60km의 장성 | Great Wall section about 60 km northwest of the city
P bj_mutianyu nature 40.4345 116.5606 5 | 만리장성 무톈위|慕田峪长城|Mutianyu Great Wall|慕田峪長城 | 덜 붐비는 장성 · 케이블카 | Less crowded section with cable car
P bj_mingtombs palace 40.30333 116.23194 3 | 명십삼릉|明十三陵|Ming Tombs|明の十三陵 | 명나라 황제릉 | Ming dynasty imperial tombs

C sapa vn 22.3364 103.8438 0 280 | 사파|沙坝|Sa Pa|サパ | 판시판 케이블카와 계단식 논, 소수민족 마을의 고원 도시 | Highland town with the Fansipan cable car, rice terraces and hill villages
A HAN 21.2212 105.8072 330 | 노이바이공항|内排机场|Noi Bai (HAN)|ノイバイ空港
S sa_stay_center 22.3358 103.8425 | 사파 성당·시내 중심|沙坝石教堂·镇中心|Church Square & Town Center|サパ教会・中心部 | 광장과 야시장, 판시판행 열차 타는 곳이 가까운 중심가 | Town center near the square, night market and the train toward Fansipan
S sa_stay_valley 22.2990 103.8840 | 타반·므엉호아 계곡|大湾村·芒花谷|Ta Van & Muong Hoa Valley|タヴァン・ムオンホア谷 | 계단식 논 사이 홈스테이가 있는 조용한 마을 | Quiet homestays among the rice terraces
Z sa_z1 | 사파 시내 | Sa Pa Town
P sa_church palace 22.3355 103.8420 0.5 o=A | 사파 성당|沙坝石教堂|Sa Pa Stone Church|サパ石の教会 | 1935년 완공한 시내 한가운데 화강암 성당 | Granite church in the town center, completed in 1935
P sa_hamrong nature 22.3372 103.8455 2 am o=D | 함롱산|含龙山|Ham Rong Mountain|ハムロン山 | 성당 뒤로 올라 시내를 내려다보는 산 | Hill behind the church with views over town
P sa_market food 22.3360 103.8410 1 | 사파 시장|沙坝市场|Sa Pa Market|サパ市場 | 소수민족 시장·먹거리 | Ethnic market and food
P sa_lake nature 22.3350 103.8430 0.5 | 사파 호수|沙坝湖|Sa Pa Lake|サパ湖 | 시내 호수 산책 | Town lake walk
P sa_bbq food 22.3370 103.8420 0.75 | 사파 꼬치구이 거리|沙坝烧烤|Sa Pa Grilled Skewers|サパの串焼き | 저녁 숯불 꼬치 | Evening charcoal skewers
P sa_thangco food 22.3334 103.8427 0.5 | 탕꼬 (말고기 전골)|马肉锅|Thang Co Hot Pot|タンコー鍋 | 소수민족 전골 | Ethnic hot pot
P sa_sunplaza shop 22.3346 103.8405 1 | 선플라자 사파|太阳广场|Sun Plaza Sa Pa|サンプラザ・サパ | 역 겸 쇼핑센터 | Station and shopping centre
Z sa_z2 | 판시판·깟깟 | Fansipan & Cat Cat
P sa_fansipan nature 22.3220 103.8220 5 am o=D | 판시판|番西邦峰|Fansipan|ファンシーパン | 케이블카로 오르는 높이 3,143m 봉우리 | 3,143 m summit reached by cable car
P sa_catcat nature 22.3290 103.8325 2.5 am o=D | 깟깟 마을|猫猫村|Cat Cat Village|カットカット村 | 시내에서 가까운 흐몽족 마을과 폭포 | Hmong village and waterfall close to town
P sa_fansipan_train fun 22.3346 103.8405 0.5 | 무엉호아 산악열차|孟花山地列车|Muong Hoa Mountain Railway|ムオンホア登山鉄道 | 판시판 케이블카 역까지 열차 | Train to the Fansipan cable car
P sa_lao_chai nature 22.3100 103.8700 3 | 라오짜이·따반 계단식 논|老寨|Lao Chai & Ta Van Rice Terraces|ラオチャイ | 계단식 논 트레킹 | Rice terrace trek
Z sa_z3 | 므엉호아 계곡 | Muong Hoa Valley
P sa_tavan nature 22.2985 103.8845 3 o=A | 타반 마을|大湾村|Ta Van Village|タヴァン村 | 계단식 논에 둘러싸인 자이족 마을 | Giay village surrounded by rice terraces
Z sa_z4 | 폭포·고개 (서쪽) | Waterfall & Pass (west)
P sa_silverfall nature 22.3615 103.7790 0.75 o=D | 실버 폭포|银瀑布|Silver Waterfall (Thac Bac)|シルバー滝 | 성당에서 약 12km, 100m 넘게 떨어지는 폭포 | Falls of over 100 m, about 12 km from the church
P sa_oquyho nature 22.3540 103.7735 1 eve o=A | 오꾸이호 고개|乌归湖垭口|O Quy Ho Pass|オクイホー峠 | 라이쩌우로 넘어가는 약 50km 산악 도로 | Mountain road of about 50 km toward Lai Chau
P sa_love nature 22.34734 103.77243 1 | 러브 폭포|爱情瀑布|Love Waterfall|ラブ滝 | 숲속 폭포 | Forest waterfall

C takayama jp 36.1408 137.2513 0 110 | 다카야마·시라카와고|高山·白川乡|Takayama & Shirakawa-go|高山・白川郷 | 옛 상인 거리와 눈 덮인 합장가옥 마을 | Old merchant streets and snowy gassho-zukuri villages
A NGO 34.8584 136.8054 200 | 주부공항|中部机场|Chubu Centrair (NGO)|中部国際空港
S tky_stay_station 36.1410 137.2525 | 다카야마역 주변|高山站周边|Takayama Station|高山駅周辺 | 버스센터 옆, 옛 거리까지 걸어가는 권역 | By the bus center, walkable to the old town
S tky_stay_ogimachi 36.2578 136.9063 | 시라카와고 오기마치|白川乡荻町|Shirakawa-go Ogimachi|白川郷荻町 | 합장가옥 마을 안팎의 민박 권역 | Farmhouse inns in and around the village
Z tky_z1 | 다카야마 시내 | Central Takayama
P tky_sanmachi shop 36.1417 137.2595 1.5 o=S | 산마치 옛 거리|三町古街|Sanmachi Old Town|さんまち通り | 격자창 상가와 양조장이 남은 거리 | Latticed merchant houses and sake breweries
P tky_jinya palace 36.1397 137.2577 0.75 am o=D | 다카야마 진야|高山阵屋|Takayama Jinya|高山陣屋 | 에도 시대 관청 건물 | Edo-period government office
P tky_morningmarket food 36.1440 137.2592 0.75 am o=M | 미야가와 아침시장|宫川朝市|Miyagawa Morning Market|宮川朝市 | 강변에서 오전에만 서는 시장 | Riverside market held in the morning
P tky_hidabeef food 36.1415 137.2596 1 | 히다규 꼬치·초밥|飞驒牛|Hida Beef Snacks|飛騨牛 | 히다규 꼬치·스시 | Hida beef skewers and sushi
P tky_jinya_market food 36.1390 137.2580 0.75 | 진야마에 아침시장|阵屋前朝市|Jinya-mae Morning Market|陣屋前朝市 | 진야 앞 아침 시장 | Morning market in front of the Jinya
P tky_festival palace 36.1484 137.2601 0.75 | 다카야마 마쓰리 야타이 회관|高山祭屋台会馆|Takayama Festival Floats Exhibition Hall|高山祭屋台会館 | 축제 수레 전시 | Festival float exhibits
P tky_sake shop 36.1415 137.2599 0.5 | 산마치 사케 양조장|三町酒藏|Sanmachi Sake Breweries|酒蔵 | 사케 시음 양조장 | Sake tasting breweries
P tky_kusakabe palace 36.1462 137.2583 0.5 | 구사카베 민예관|日下部民艺馆|Kusakabe Folk Museum|日下部民藝館 | 상인 저택 | Merchant house museum
P tky_mitarashi food 36.1415 137.2596 0.25 | 미타라시 당고|酱油团子|Mitarashi Dango|みだらし団子 | 간장 경단 | Soy-glazed rice dumplings
P tky_yatai palace 36.1482 137.2604 0.5 | 사쿠라야마 하치만구|樱山八幡宫|Sakurayama Hachimangu|桜山八幡宮 | 가을 축제 신사 | Autumn festival shrine
Z tky_z2 | 다카야마 서쪽 | West Takayama
P tky_hidanosato palace 36.1328 137.2352 2 o=D | 히다 민속촌|飞驒民俗村|Hida Folk Village|飛騨の里 | 옛 민가를 옮겨 모은 야외 박물관 | Open-air museum of old farmhouses
Z tky_z3 | 시라카와고 | Shirakawa-go
P tky_ogimachi palace 36.2578 136.9061 3 am o=D | 시라카와고 합장촌|白川乡合掌村|Shirakawa-go Gassho Village|白川郷合掌造り集落 | 사람이 사는 세계유산 합장가옥 마을 | Lived-in World Heritage village of thatched houses
P tky_viewpoint nature 36.2636 136.9078 0.75 o=D | 오기마치성터 전망대|荻町城迹展望台|Ogimachi Castle Ruins Viewpoint|荻町城跡展望台 | 마을 전체를 내려다보는 언덕 | Hilltop view over the whole village
P tky_wadake palace 36.2610 136.9076 0.5 o=D | 시라카와고 와다가|和田家|Wada House|和田家 | 안을 볼 수 있는 국가 중요문화재 합장가옥 | Gassho house open to visitors, an Important Cultural Property
P tky_minkaen palace 36.2573 136.9005 1.25 o=D x=4 | 합장가옥 민가원|合掌造民家园|Gassho-zukuri Minka-en|合掌造り民家園 | 합장가옥 25동을 모은 야외 박물관 | Open-air museum of 25 preserved buildings
P tky_shiroyama nature 36.2603 136.9070 0.5 | 시라카와고 전망대|白川乡展望台|Shirakawa-go Viewpoint|白川郷展望台 | 합장촌 전경 | View over the thatched village
P tky_gokayama palace 36.4256 136.9357 3 | 고카야마 합장촌|五箇山|Gokayama|五箇山 | 한적한 합장 마을 | Quieter thatched village

C miyazaki jp 31.9111 131.4239 0 100 | 미야자키|宫崎|Miyazaki|宮崎 | 남국 해안 드라이브와 신화의 신사, 협곡 | Southern coastline, myth-linked shrines and a deep gorge
A KMI 31.8772 131.4486 15 | 미야자키 부겐빌리아 공항|宫崎机场|Miyazaki (KMI)|宮崎ブーゲンビリア空港
S mz_stay_station 31.9157 131.4320 | 미야자키역 주변|宫崎站周边|Miyazaki Station|宮崎駅周辺 | 공항선·니치난선과 버스센터가 가까운 권역 | Close to the airport line, Nichinan Line and bus center
S mz_stay_tachibana 31.9100 131.4220 | 다치바나도리|橘通|Tachibana-dori|橘通り | 식당가가 있는 시내 중심 권역 | Downtown street area with places to eat
Z mz_z1 | 미야자키 시내 | Central Miyazaki
P mz_jingu palace 31.9386 131.4236 1 am o=D | 미야자키 신궁|宫崎神宫|Miyazaki Jingu|宮崎神宮 | 숲에 둘러싸인 진무 천황 신사 | Forested shrine to Emperor Jimmu
P mz_chicken food 31.9160 131.4200 1 | 미야자키 치킨 난반·지토리|宫崎南蛮鸡|Miyazaki Chicken Nanban|チキン南蛮 | 지역 닭 요리 | Local chicken dishes
P mz_heiwadai palace 31.9478 131.4140 0.75 | 헤이와다이 공원|平和台公园|Heiwadai Park|平和台公園 | 탑과 하니와 정원 | Tower and clay-figure garden
P mz_market food 31.9158 131.4320 0.75 | 미야자키 망고·특산 시장|宫崎芒果|Miyazaki Mango & Local Produce|宮崎マンゴー | 망고·휴가나쓰 특산 | Mangoes and local citrus
P mz_aeon shop 31.9150 131.4300 1.5 | 미야자키 시내 쇼핑 (다치바나 거리)|宫崎橘通|Tachibana-dori Shopping|橘通り | 시내 쇼핑 거리 | Downtown shopping street
Z mz_z2 | 아오시마·호리키리 | Aoshima & Horikiri
P mz_aoshima palace 31.8039 131.4752 1.5 am o=D | 아오시마 신사|青岛神社|Aoshima Shrine|青島神社 | 다리 건너 작은 섬 가운데의 신사 | Shrine on a small island reached by bridge
P mz_horikiri nature 31.7736 131.4770 0.5 o=A | 호리키리 고개|堀切峠|Horikiri Pass|堀切峠 | 물결 모양 바위 해안을 내려다보는 고개 | Pass overlooking the washboard-like rock shore
P mz_washboard nature 31.8051 131.4785 0.5 | 도깨비 빨래판|鬼之洗衣板|Devil's Washboard|鬼の洗濯板 | 빨래판 모양 해안 암반 | Washboard-shaped rock shelf
P mz_aoshima_beach nature 31.8050 131.4740 1 | 아오시마 해변|青岛海滩|Aoshima Beach|青島ビーチ | 서핑 해변 | Surf beach
Z mz_z3 | 니치난 | Nichinan
P mz_sunmesse fun 31.66281 131.46065 1.5 o=D x=3 | 산멧세 니치난|日南太阳花园|Sun Messe Nichinan|サンメッセ日南 | 바다를 등지고 선 모아이상 공원 | Seaside park with moai statues
P mz_udo palace 31.6504 131.4665 1.25 o=D | 우도 신궁|鹈户神宫|Udo Jingu|鵜戸神宮 | 바닷가 동굴 안에 본전이 있는 신궁 | Shrine whose main hall sits in a seaside cave
P mz_obi palace 31.6290 131.3510 2.5 o=D | 오비 성하마을|饫肥城下町|Obi Castle Town|飫肥城下町 | 이토 가문 성 아랫마을의 옛 거리 | Old streets of the Ito clan castle town
P mz_kushima nature 31.3670 131.3418 3 | 도이 곶 야생마|都井岬|Cape Toi Wild Horses|都井岬 | 야생 말 곶 | Cape with wild horses
P mz_obi_food food 31.5900 131.3500 0.5 | 오비 덴 (어묵) 먹기 걷기|饫肥天|Obi-ten Fish Cakes|おび天 | 성하마을 어묵 | Fish cakes in the castle town
Z mz_z4 | 다카치호 | Takachiho
P mz_takachiho nature 32.7022 131.3010 2 am o=D | 다카치호 협곡|高千穗峡|Takachiho Gorge|高千穂峡 | 주상절리 절벽과 마나이 폭포 | Columnar basalt cliffs and Manai Falls
P mz_takachiho_boat fun 32.7018 131.3009 1 | 다카치호 협곡 보트|高千穗峡游船|Takachiho Gorge Boat|高千穂峡ボート | 폭포 아래 보트 · 예약 | Rowboat under the falls; booking

C shimonoseki jp 33.9567 130.9415 0 85 | 시모노세키|下关|Shimonoseki|下関 | 부산에서 배로 닿는 간몬 해협의 항구 도시 | Kanmon Strait port city linked to Busan by ferry
A KKJ 33.8459 131.0350 50 | 기타큐슈공항|北九州机场|Kitakyushu (KKJ)|北九州空港
S smn_stay_station 33.9507 130.9222 | 시모노세키역 주변|下关站周边|Shimonoseki Station|下関駅周辺 | 국제터미널까지 걸어서 약 7분 | About 7 minutes on foot to the ferry terminal
S smn_stay_karato 33.9570 130.9420 | 가라토 주변|唐户周边|Karato|唐戸周辺 | 시장·부두·수족관이 가까운 해협 쪽 권역 | Waterfront area near the market, pier and aquarium
Z smn_z1 | 가라토·해협 | Karato waterfront
P smn_karato food 33.9567 130.9459 1.5 am lunch o=M | 시모노세키 가라토시장|唐户市场|Shimonoseki Karato Market|唐戸市場 | 복어와 초밥으로 알려진 해협 옆 어시장 | Strait-side fish market known for fugu and sushi
P smn_kaikyokan fun 33.9546 130.9441 2.5 o=D | 시모노세키 수족관 가이쿄칸|下关水族馆海响馆|Kaikyokan Aquarium|海響館 | 복어 전시와 펭귄 마을이 있는 시립 수족관 | City aquarium with pufferfish and a penguin village
P smn_ganryu nature 33.9308 130.9312 1.5 o=D | 간류지마|岩流岛|Ganryujima Island|巌流島 | 무사시와 고지로의 결투로 알려진 작은 섬 | Small island of the Musashi-Kojiro duel
P smn_karato_food food 33.9566 130.9458 1 | 가라토 시장 복어 초밥|唐户市场河豚寿司|Karato Market Fugu Sushi|唐戸市場ふぐ寿司 | 주말 초밥 노점 | Weekend sushi stalls
P smn_fugu food 33.9566 130.9458 1 | 시모노세키 복어 요리|下关河豚|Shimonoseki Fugu|下関ふぐ | 복어 회·전골 | Fugu sashimi and hot pot
P smn_kaikyo nature 33.9617 130.9588 0.5 | 간몬 해협 야경|关门海峡夜景|Kanmon Straits Night View|関門海峡夜景 | 해협 다리 야경 | Strait bridge at night
Z smn_z2 | 아카마·단노우라 | Akama & Dan-no-ura
P smn_akama palace 33.9595 130.9487 0.75 am o=D | 아카마 신궁|赤间神宫|Akama Shrine|赤間神宮 | 안토쿠 천황을 모시는 붉은 문의 신사 | Red-gated shrine to Emperor Antoku
P smn_tunnel fun 33.9650 130.9575 1 o=A | 간몬 해저터널 인도|关门隧道人行道|Kanmon Undersea Footpath|関門トンネル人道 | 바다 밑을 걸어 규슈로 건너는 780m 보도 | 780 m walkway under the sea to Kyushu
P smn_hinoyama nature 33.9686 130.9565 1 eve o=A | 히노야마 공원|火之山公园|Hinoyama Park|火の山公園 | 간몬 해협과 대교를 내려다보는 산 위 공원 | Hilltop park overlooking the strait and bridge
P smn_mojiko palace 33.9437 130.9635 1 | 모지코 레트로|门司港怀旧区|Mojiko Retro|門司港レトロ | 해협 건너 옛 항구 거리 | Retro port district across the strait
P smn_yakicurry food 33.9451 130.9615 0.5 | 모지코 야키카레|门司港焗咖喱|Mojiko Baked Curry|焼きカレー | 모지코 명물 구운 카레 | Mojiko's baked curry
P smn_kanmon_walk fun 33.9655 130.9561 1 | 간몬 해저 보행 터널|关门海底人行隧道|Kanmon Pedestrian Tunnel|関門トンネル人道 | 걸어서 혼슈-규슈 | Walk under the strait between islands
Z smn_z3 | 시모노세키역 | Around Shimonoseki Station
P smn_yumetower night 33.9500 130.9292 1 eve o=S | 가이쿄 유메타워|海峡梦塔|Kaikyo Yume Tower|海峡ゆめタワー | 143m 유리 전망실이 있는 해협 타워 | Strait tower with a glass deck at 143 m
Z smn_z4 | 조후 | Chofu
P smn_chofu palace 33.9955 130.9835 3 o=D | 조후 성하마을|长府城下町|Chofu Castle Town|城下町長府 | 흙담 골목과 절·정원이 남은 옛 번의 마을 | Old domain town of earthen walls, temples and gardens
P smn_kozanji palace 33.9961 130.9820 0.5 | 고잔지|功山寺|Kozanji Temple|功山寺 | 국보 불전 | National-treasure Buddha hall
C hue vn 16.4637 107.5909 0 300 | 후에|顺化|Hue|フエ | 응우옌 왕조 궁궐과 황제릉의 옛 수도 | Old imperial capital of citadels and royal tombs
A HUI 16.4015 107.7026 25 | 푸바이 공항|富牌机场|Phu Bai Airport (HUI)|フーバイ空港
A DAD 16.0439 108.1994 150 | 다낭 공항|岘港机场|Da Nang Airport (DAD)|ダナン空港
S hue_stay_center 16.4680 107.5960 | 흐엉강 남쪽 시내|香江南岸|South bank city centre|フォン川南岸 | 식당·야시장이 모인 여행자 거리 | Traveller area with food and night market
S hue_stay_citadel 16.4700 107.5790 | 왕궁 주변|皇城周边|Around the Citadel|王宮周辺 | 왕궁을 걸어서 다니는 권역 | Walk to the Imperial City
Z hue_z1 | 왕궁·시내 | Citadel & city
P hue_citadel palace 16.4698 107.5786 2.5 | 후에 왕궁 (황성)|顺化皇城|Imperial City of Hue|フエ王宮 | 응우옌 왕조 궁궐 · 세계유산 | Nguyen dynasty palace, World Heritage
P hue_dongba food 16.4724 107.5886 1 | 동바 시장|东巴市场|Dong Ba Market|ドンバ市場 | 후에 최대 재래시장 | Hue's biggest market
P hue_bunbo food 16.4697 107.5964 0.75 | 분보후에|顺化牛肉粉|Bun Bo Hue|ブンボーフエ | 매콤한 소고기 쌀국수 | Spicy beef noodle soup
P hue_trangtien nature 16.4689 107.5889 0.25 | 짱띠엔 다리|长钱桥|Truong Tien Bridge|チャンティエン橋 | 밤 조명 철교 | Iron bridge lit at night
P hue_nightwalk night 16.4680 107.5960 1 | 흐엉강 야시장·보행자 거리|香江夜市|Perfume River Night Market|フォン川ナイトマーケット | 강변 밤 산책 | Riverside evening walk
P hue_dragonboat fun 16.4690 107.5930 1 | 흐엉강 용배 유람|香江龙舟|Perfume River Dragon Boat|フォン川ドラゴンボート | 강 따라 배 유람 | Boat trip on the river
P hue_banhkhoai food 16.4650 107.5960 0.5 | 반코아이·후에 떡 요리|顺化煎饼|Banh Khoai & Hue Rice Cakes|バインコアイ | 궁중풍 간식 | Royal-style snacks
P hue_museum palace 16.4713 107.5819 1 | 후에 궁정 유물 박물관|顺化宫廷文物博物馆|Hue Royal Antiquities Museum|フエ宮廷骨董博物館 | 왕실 유물 | Royal artefacts
Z hue_z2 | 흐엉강 상류 황제릉 | Royal tombs upriver
P hue_thienmu palace 16.4537 107.5446 1 | 티엔무 사원|天姥寺|Thien Mu Pagoda|ティエンムー寺 | 강가 7층 탑 | Seven-tier riverside pagoda
P hue_khaidinh palace 16.3990 107.5903 1.5 | 카이딘 황제릉|启定陵|Tomb of Khai Dinh|カイディン帝廟 | 유리 모자이크 황제릉 | Glass-mosaic royal tomb
P hue_tuduc palace 16.4330 107.5655 1.5 | 뜨득 황제릉|嗣德陵|Tomb of Tu Duc|トゥドゥック帝廟 | 연못 정원 황제릉 | Royal tomb with lotus ponds
P hue_minhmang palace 16.3878 107.5678 1.5 | 민망 황제릉|明命陵|Tomb of Minh Mang|ミンマン帝廟 | 대칭 정원 황제릉 | Symmetrical garden tomb
P hue_vongcanh nature 16.4284 107.5639 0.75 | 봉까인 언덕|御屏山|Vong Canh Hill|ヴォンカン丘 | 강 굽이 노을 전망 | River-bend sunset view
P hue_abandoned palace 16.40958 107.57632 0.75 | 호투이띠엔 폐 워터파크|天仙湖废弃水上乐园|Ho Thuy Tien Abandoned Water Park|フオトゥイティエン廃墟 | 용 조형 폐허 | Ruined park with a dragon · check access
P hue_namgiao palace 16.4376 107.5825 0.5 | 남자오 제단|南郊坛|Nam Giao Esplanade|南郊壇 | 하늘 제사 제단 | Altar for heaven worship
Z hue_z3 | 바다·근교 | Coast & beyond
P hue_thuanan nature 16.5700 107.6300 1 | 투언안 해변|顺安海滩|Thuan An Beach|トゥアンアンビーチ | 시내 가까운 해변 | Beach near the city
P hue_haivan nature 16.18745 108.13072 1.5 | 하이반 고개|海云关|Hai Van Pass|ハイヴァン峠 | 다낭으로 가는 바다 고갯길 | Coastal pass toward Da Nang
P hue_langco nature 16.2252 108.0928 1 | 랑꼬 석호 마을|朗姑|Lang Co Lagoon|ランコー | 석호와 해변 | Lagoon and beach
P hue_bachma nature 16.2157 107.8534 4 | 박마 국립공원|白马国家公园|Bach Ma National Park|バクマー国立公園 | 산 폭포 국립공원 | Mountain park with waterfalls
P hue_dmz palace 16.9900 107.0500 6 | DMZ 투어 (빈목 터널)|非军事区永墨地道|DMZ Tour & Vinh Moc Tunnels|DMZツアー | 전쟁 유적 투어 | War history tour
C hualien tw 23.9910 121.6110 0 170 | 화롄|花莲|Hualien|花蓮 | 타이루거 협곡과 태평양 해안 | Taroko Gorge and the Pacific coast
A TPE 25.0797 121.2342 180 | 타이베이 타오위안 공항|台北桃园机场|Taipei Taoyuan (TPE)|台北桃園空港
S hl_stay_station 23.9930 121.6010 | 화롄역 주변|花莲站周边|Hualien Station|花蓮駅周辺 | 기차·투어 출발에 편한 권역 | Handy for trains and tours
S hl_stay_city 23.9770 121.6080 | 화롄 시내 (야시장 주변)|花莲市区|Downtown near the night market|花蓮市内 | 야시장·식당 근처 | Near night market and restaurants
Z hl_z1 | 화롄 시내 | Hualien city
P hl_dongdamen food 23.9733 121.6112 1.5 | 둥다먼 야시장|东大门夜市|Dongdamen Night Market|東大門夜市 | 원주민 꼬치 야시장 | Night market with indigenous skewers
P hl_qixingtan nature 24.0384 121.6242 1 | 치싱탄 해변|七星潭|Qixingtan Beach|七星潭 | 자갈 해변과 해돋이 | Pebble beach and sunrise
P hl_pine palace 23.9826 121.6155 0.75 o=9-18 | 송위안 별관|松园别馆|Pine Garden|松園別館 | 소나무 언덕 옛 관사 | Old residence on a pine hill
P hl_culture palace 23.9766 121.6045 1 | 화롄 문화창의산업원구|花莲文创园区|Hualien Cultural & Creative Park|花蓮文創園区 | 옛 양조장 문화 공간 | Old winery arts park
P hl_mochi food 23.9780 121.6080 0.5 | 화롄 모찌·편식(만두)|花莲麻糬扁食|Hualien Mochi & Wontons|花蓮餅 | 지역 명물 간식 | Local snacks
P hl_ocean fun 23.9010 121.6014 4 | 화롄 오션파크|远雄海洋公园|Farglory Ocean Park|遠雄海洋公園 | 해양 테마파크 | Marine theme park
P hl_manbo nature 23.9800 121.6210 0.75 | 화롄 해안 산책로 (태평양 공원)|太平洋公园|Pacific Park Promenade|太平洋公園 | 바다 산책로 | Seaside promenade
P hl_jiqi nature 23.6996 121.5499 1 | 지치 해변|矶崎海水浴场|Jiqi Beach|磯崎海水浴場 | 남쪽 해안 해변 | South-coast beach
Z hl_z2 | 타이루거 협곡 | Taroko Gorge
P hl_taroko nature 24.1580 121.6200 5 | 타이루거 협곡|太鲁阁峡谷|Taroko Gorge|タロコ渓谷 | 대리석 협곡 · 통제 구간 확인 | Marble gorge; check closures
P hl_shakadang nature 24.1690 121.6089 1.5 | 샤카당 트레일|砂卡礑步道|Shakadang Trail|砂卡礑歩道 | 맑은 계곡 산책로 | Clear-stream trail
P hl_swallow nature 24.1728 121.5668 1 | 옌쯔커우 (제비 동굴)|燕子口|Yanzikou (Swallow Grotto)|燕子口 | 협곡 절벽 길 | Cliffside gorge path
P hl_eternal palace 24.1608 121.6030 0.5 | 창춘사 (장춘사)|长春祠|Eternal Spring Shrine|長春祠 | 폭포 옆 사당 | Shrine beside a waterfall
P hl_qingshui nature 24.2186 121.6929 0.5 | 칭수이 절벽|清水断崖|Qingshui Cliffs|清水断崖 | 바다 위 절벽 해안 | Sea cliffs
Z hl_z3 | 화둥 종곡·해안 | East Rift Valley & coast
P hl_liyu nature 23.9298 121.5104 1.5 | 리위탄 (잉어 호수)|鲤鱼潭|Liyu Lake|鯉魚潭 | 산속 호수 자전거 | Mountain lake with bikes
P hl_sixty nature 23.21861 121.31778 2 | 류스스산 원추리 꽃|六十石山|Sixty Stone Mountain|六十石山 | 8~9월 원추리 꽃밭 | Daylily fields in Aug–Sep
P hl_shitiping nature 23.4827 121.5096 1 | 스티핑|石梯坪|Shitiping|石梯坪 | 해안 암반 지형 | Coastal rock terraces
P hl_ruisui fun 23.4965 121.3433 2 | 루이수이 온천·래프팅|瑞穗温泉泛舟|Ruisui Hot Spring & Rafting|瑞穂温泉 | 온천과 수궈란시 래프팅 | Hot spring and river rafting
P hl_tropic palace 23.45135 121.49623 0.5 | 북회귀선 기념탑|北回归线标志塔|Tropic of Cancer Marker|北回帰線標塔 | 북회귀선 표지탑 | Tropic of Cancer monument
C tainan tw 22.9971 120.2027 0 150 | 타이난|台南|Tainan|台南 | 대만의 옛 수도, 사원과 샤오츠 | Taiwan's old capital of temples and snacks
A KHH 22.5771 120.3500 60 | 가오슝 공항|高雄机场|Kaohsiung Airport (KHH)|高雄空港
A TPE 25.0797 121.2342 150 | 타이베이 타오위안 공항|台北桃园机场|Taipei Taoyuan (TPE)|台北桃園空港
S tn_stay_central 22.9930 120.2010 | 중시구 (사원·먹거리 거리)|中西区|West Central District|中西区 | 옛 거리 먹거리 권역 | Old-town food area
S tn_stay_station 22.9970 120.2130 | 타이난역 주변|台南站周边|Tainan Station|台南駅周辺 | 기차 이용 편한 권역 | Handy for trains
Z tn_z1 | 중시구 옛 시가지 | Old town
P tn_chihkan palace 22.9973 120.2027 0.75 | 적감루|赤崁楼|Chihkan Tower|赤崁楼 | 네덜란드 시대 성루 | Dutch-era fort tower
P tn_confucius palace 22.9905 120.2039 0.75 | 타이난 공자묘|台南孔庙|Tainan Confucius Temple|台南孔子廟 | 대만 최초 공자묘 | Taiwan's first Confucius temple
P tn_shennong shop 22.9978 120.1960 0.75 | 선눙제|神农街|Shennong Street|神農街 | 옛 골목 카페·바 | Old lane of cafés and bars
P tn_guohua food 22.9940 120.1990 1 | 궈화제 샤오츠 거리|国华街小吃|Guohua Street Snacks|国華街 | 타이난 길거리 음식 | Tainan street snacks
P tn_beef food 22.9959 120.2006 0.75 | 우육탕 아침|台南牛肉汤|Tainan Beef Soup|牛肉湯 | 아침 소고기탕 | Fresh beef soup breakfast
P tn_danzai food 22.9920 120.2000 0.5 | 단자이면·관차이반|担仔面棺材板|Danzai Noodles & Coffin Bread|担仔麺 | 타이난 명물 | Tainan classics
P tn_hayashi shop 22.9915 120.2026 0.75 | 하야시 백화점|林百货|Hayashi Department Store|林百貨 | 일제 시대 백화점 | Colonial-era department store
P tn_garden_night food 23.0113 120.2004 1.5 | 화위안 야시장|花园夜市|Garden Night Market|花園夜市 | 대형 주말 야시장 | Big weekend night market
P tn_blueprint palace 22.9871 120.1974 0.5 | 블루프린트 문화창의공원|蓝晒图文创园区|Blueprint Culture & Creative Park|藍晒図 | 벽화 예술 공간 | Mural arts space
P tn_tianhou palace 22.9965 120.2017 0.5 | 대천후궁|大天后宫|Grand Matsu Temple|大天后宮 | 마조 사원 | Mazu temple
P tn_museum palace 22.9911 120.2039 1 o=9-18 x=1 | 국립대만문학관|国立台湾文学馆|National Museum of Taiwan Literature|国立台湾文学館 | 옛 관청 건물 박물관 | Museum in a colonial building
Z tn_z2 | 안핑 | Anping
P tn_anping palace 23.0015 120.1606 1 | 안핑구바오 (질란디아 요새)|安平古堡|Anping Old Fort|安平古堡 | 네덜란드 요새 터 | Dutch fort site
P tn_treehouse palace 23.0040 120.1597 0.75 | 안핑 수옥|安平树屋|Anping Tree House|安平樹屋 | 나무가 삼킨 창고 | Warehouse swallowed by banyan trees
P tn_anping_street food 23.0007 120.1627 1 | 안핑 옛 거리 간식|安平老街|Anping Old Street|安平老街 | 새우과자·젤리 | Shrimp crackers and snacks
P tn_yuguang nature 22.9784 120.1589 0.75 | 위광다오 해변 노을|渔光岛|Yuguang Island Sunset|漁光島 | 해변 노을 | Beach sunset
P tn_eternal palace 22.9888 120.1601 0.5 | 이짜이진청 (억재금성)|亿载金城|Eternal Golden Castle|億載金城 | 청나라 포대 | Qing-dynasty fort
Z tn_z3 | 근교 | Beyond the city
P tn_chimei palace 22.9345 120.2265 2 | 치메이 박물관|奇美博物馆|Chimei Museum|奇美博物館 | 서양식 궁전 미술관 | Palace-style art museum
P tn_salt nature 23.1526 120.0989 1.5 | 치구 소금산|七股盐山|Qigu Salt Mountain|七股塩山 | 하얀 소금 언덕 | White salt hill
P tn_sicao fun 23.0193 120.1359 1 | 쓰차오 녹색 터널|四草绿色隧道|Sicao Green Tunnel|四草緑色トンネル | 맹그로브 뱃길 | Mangrove boat tunnel
P tn_jingzaijiao nature 23.2593 120.1083 0.75 | 징자이자오 염전|井仔脚瓦盘盐田|Jingzaijiao Tile-paved Salt Fields|井仔脚瓦盤塩田 | 타일 염전 노을 | Tile salt pans at sunset
C penang my 5.4141 100.3288 0 400 | 페낭|槟城|Penang|ペナン | 조지타운 벽화 거리와 호커 음식 | George Town murals and hawker food
A PEN 5.2971 100.2769 40 | 페낭 공항|槟城机场|Penang Airport (PEN)|ペナン空港
S pn_stay_gt 5.4170 100.3360 | 조지타운|乔治市|George Town|ジョージタウン | 세계유산 구시가지 | World Heritage old town
S pn_stay_batu 5.4800 100.2550 | 바투 페링기|峇都丁宜|Batu Ferringhi|バトゥ・フェリンギ | 해변 리조트 | Beach resorts
Z pn_z1 | 조지타운 | George Town
P pn_murals nature 5.4177 100.3361 1.5 | 조지타운 벽화 거리|乔治市壁画|George Town Street Art|ジョージタウン壁画 | 아르메니안 거리 벽화 | Murals around Armenian Street
P pn_khookongsi palace 5.4143 100.3376 0.75 | 쿠 콩시|邱公司|Khoo Kongsi|クー・コンシー | 화려한 가문 사당 | Ornate clan house
P pn_bluemansion palace 5.4210 100.3350 0.75 | 청팟츠 저택 (블루 맨션)|张弼士故居|Cheong Fatt Tze Blue Mansion|ブルー・マンション | 남색 저택 | Indigo-blue mansion
P pn_jetties palace 5.4120 100.3383 0.75 | 클랜 제티 (추 제티)|姓周桥|Clan Jetties|クラン・ジェティ | 수상 가옥 부두 | Waterfront stilt villages
P pn_gurney food 5.4380 100.3100 1 | 거니 드라이브 호커센터|新关仔角|Gurney Drive Hawker Centre|ガーニードライブ屋台 | 해변 호커 음식 | Seafront hawker food
P pn_assam food 5.4170 100.3330 0.75 | 아쌈 락사·차퀘테오|亚参叻沙炒粿条|Assam Laksa & Char Kway Teow|アッサム・ラクサ | 페낭 명물 국수 | Penang signature noodles
P pn_chulia night 5.4170 100.3360 1 | 출리아 스트리트 야간 노점|牛干冬街|Chulia Street Night Hawkers|チュリア通り | 밤 노점 거리 | Night hawker street
P pn_fortcornwallis palace 5.4208 100.3438 0.5 | 콘월리스 요새|康华丽堡|Fort Cornwallis|コーンウォリス要塞 | 영국 시대 요새 | British-era fort
P pn_peranakan palace 5.4178 100.3411 0.75 | 페낭 페라나칸 맨션|侨生博物馆|Pinang Peranakan Mansion|プラナカン・マンション | 녹색 저택 박물관 | Green mansion museum
P pn_littleindia food 5.4157 100.3359 0.75 | 리틀인디아 (페낭)|小印度|Little India Penang|リトル・インディア | 인도 음식·향신료 | Indian food and spices
Z pn_z2 | 페낭 힐·에어이땀 | Penang Hill & Air Itam
P pn_hill nature 5.4246 100.2690 2 | 페낭 힐 (푸니쿨라)|升旗山|Penang Hill|ペナン・ヒル | 등산 열차 전망 | Funicular to the summit
P pn_kekloksi palace 5.3989 100.2738 1.5 | 극락사|极乐寺|Kek Lok Si Temple|極楽寺 | 거대 불교 사원 | Huge Buddhist temple
P pn_airitam food 5.4000 100.2800 0.5 | 에어이땀 락사|亚依淡叻沙|Air Itam Laksa|アイル・イタム・ラクサ | 시장 락사 | Market laksa
P pn_botanic nature 5.4381 100.2910 1 | 페낭 보타닉 가든|槟城植物园|Penang Botanic Gardens|ペナン植物園 | 원숭이 정원 | Gardens with monkeys
Z pn_z3 | 바투 페링기·북부 | Batu Ferringhi & north
P pn_batu nature 5.4728 100.2454 1 | 바투 페링기 해변|峇都丁宜海滩|Batu Ferringhi Beach|バトゥ・フェリンギ・ビーチ | 리조트 해변 | Resort beach
P pn_batu_night night 5.4751 100.2504 1 | 바투 페링기 야시장|峇都丁宜夜市|Batu Ferringhi Night Market|バトゥ・フェリンギ夜市 | 해변 야시장 | Beach night market
P pn_entopia palace 5.4476 100.2151 1.5 | 엔토피아 (나비 공원)|蝴蝶公园|Entopia|エントピア | 나비·곤충 정원 | Butterfly and insect garden
P pn_national nature 5.4504 100.1977 3 | 페낭 국립공원|槟城国家公园|Penang National Park|ペナン国立公園 | 정글 트레킹·해변 | Jungle trek to beaches
P pn_escape fun 5.4487 100.2166 4 | 이스케이프 테마파크|ESCAPE主题公园|ESCAPE Penang|エスケープ・ペナン | 어드벤처·워터파크 | Adventure and water park
C langkawi my 6.3500 99.8000 0 390 | 랑카위|兰卡威|Langkawi|ランカウイ | 케이블카와 맹그로브, 면세 섬 | Cable car, mangroves and duty-free island
A LGK 6.3297 99.7287 25 | 랑카위 공항|兰卡威机场|Langkawi Airport (LGK)|ランカウイ空港
S lk_stay_cenang 6.2930 99.7280 | 판타이 체낭|珍南海滩|Pantai Cenang|チェナン・ビーチ | 해변 식당가 | Beach dining strip
S lk_stay_kuah 6.3200 99.8500 | 쿠아 타운|瓜镇|Kuah Town|クア・タウン | 페리·면세점 | Ferry and duty-free shops
Z lk_z1 | 체낭·남서부 | Cenang & southwest
P lk_cenang nature 6.29742 99.72152 1 | 체낭 해변|珍南海滩|Cenang Beach|チェナン・ビーチ | 노을 해변 | Sunset beach
P lk_tengah nature 6.2824 99.7293 1 | 텡가 해변|登加海滩|Tengah Beach|テンガー・ビーチ | 조용한 해변 | Quieter beach
P lk_underwater fun 6.2878 99.7286 1.5 | 언더워터 월드 랑카위|兰卡威海底世界|Underwater World Langkawi|アンダーウォーター・ワールド | 수족관 | Aquarium
P lk_cenang_food food 6.2930 99.7280 1 | 체낭 해변 식당가|珍南美食|Cenang Beach Food Strip|チェナン屋台 | 해산물·나시고랭 | Seafood and fried rice
P lk_nightmarket food 6.3100 99.7600 1 | 랑카위 야시장 (요일별)|兰卡威夜市|Langkawi Night Market|ランカウイ夜市 | 요일마다 장소 변경 | Moves location by day
Z lk_z2 | 마창 부팟·서부 | Machinchang & west
P lk_cablecar fun 6.3712 99.6716 2 | 랑카위 스카이캡 (케이블카)|兰卡威缆车|Langkawi SkyCab|ランカウイ・スカイキャブ | 산 정상 케이블카 | Cable car to the summit
P lk_skybridge nature 6.3866 99.6620 1 | 스카이브리지|天空之桥|Langkawi Sky Bridge|スカイブリッジ | 곡선 현수 다리 | Curved suspension bridge
P lk_seventells nature 6.3818 99.6729 1.5 | 텔라가 투주 (일곱 우물 폭포)|七仙井瀑布|Seven Wells Waterfall|セブン・ウェルズ滝 | 계단식 폭포 | Tiered waterfall
P lk_oriental shop 6.3710 99.6719 1 | 오리엔탈 빌리지|东方村|Oriental Village|オリエンタル・ビレッジ | 케이블카 아래 상점 | Shops at the cable car base
P lk_datai nature 6.4287 99.6742 1 | 다타이 만|达泰湾|Datai Bay|ダタイ湾 | 정글 해변 | Jungle-fringed bay
Z lk_z3 | 쿠아·동부 | Kuah & east
P lk_eagle palace 6.3083 99.8520 0.5 | 독수리 광장|鹰广场|Eagle Square|イーグル・スクエア | 거대 독수리 상 | Giant eagle statue
P lk_kilim nature 6.4100 99.8600 3 | 킬림 맹그로브 투어|基林红树林|Kilim Geoforest Mangrove Tour|キリム・マングローブ | 독수리·맹그로브 보트 | Eagles and mangrove boat
P lk_dutyfree shop 6.3200 99.8500 1 | 쿠아 면세 쇼핑|瓜镇免税|Kuah Duty-free Shopping|クア免税店 | 면세 섬 쇼핑 | Duty-free island shopping
P lk_islandhop nature 6.2000 99.7600 4 | 아일랜드 호핑 (다양 분팅 호수)|跳岛游|Island Hopping & Dayang Bunting Lake|アイランド・ホッピング | 섬 호수 수영 | Swim in an island lake
P lk_tanjungrhu nature 6.4585 99.8254 1 | 탄중루 해변|丹绒鲁海滩|Tanjung Rhu Beach|タンジュン・ルー | 조용한 북쪽 해변 | Quiet north beach
C krabi th 8.0863 98.9063 0 370 | 끄라비|甲米|Krabi|クラビ | 석회암 절벽과 섬 호핑 | Limestone cliffs and island hopping
A KBV 8.0992 98.9862 30 | 끄라비 공항|甲米机场|Krabi Airport (KBV)|クラビ空港
S kb2_stay_aonang 8.0330 98.8250 | 아오낭|奥南|Ao Nang|アオナン | 해변 식당·투어 출발 | Beach base for tours
S kb2_stay_town 8.0700 98.9150 | 끄라비 타운|甲米镇|Krabi Town|クラビ・タウン | 야시장·강변 | Night market and riverside
Z kbi_z1 | 아오낭·라일레이 | Ao Nang & Railay
P kbi_aonang nature 8.0311 98.8219 1 | 아오낭 해변|奥南海滩|Ao Nang Beach|アオナン・ビーチ | 절벽 배경 해변 | Beach under cliffs
P kbi_railay nature 8.0114 98.8380 3 | 라일레이 해변|莱利海滩|Railay Beach|ライレイ・ビーチ | 배로만 가는 절벽 해변 | Cliff beach reached by boat
P kbi_phranang nature 8.0060 98.8370 1 | 프라낭 동굴 해변|帕南洞穴海滩|Phra Nang Cave Beach|プラナン・ビーチ | 동굴 옆 해변 | Beach beside a cave
P kbi_fourisland nature 7.9600 98.8000 5 | 4섬 투어 (포다·텁 섬)|四岛游|Four Islands Tour|4アイランドツアー | 썰물 모래길 섬 | Islands linked by a sandbar
P kbi_hong nature 8.0800 98.6800 5 | 홍섬 투어|洪岛|Hong Islands|ホン島 | 석호 섬 카약 | Lagoon island kayaking
P kbi_aonang_night night 8.0430 98.8120 1 | 아오낭 야시장|奥南夜市|Ao Nang Night Market|アオナン夜市 | 먹거리 노점 | Food stalls
Z kbi_z2 | 끄라비 타운 | Krabi Town
P kbi_tigercave palace 8.1263 98.9228 2 | 왓 탐 스어 (타이거 케이브 사원)|虎窟寺|Tiger Cave Temple|タイガー・ケーブ寺院 | 1,237계단 산 정상 불상 | 1,237 steps to a summit Buddha
P kbi_walking night 8.0640 98.9162 1 | 끄라비 타운 주말 워킹 스트리트|甲米镇周末夜市|Krabi Town Walking Street|クラビ週末市 | 주말 밤 시장 | Weekend night market
P kbi_chaofa food 8.0650 98.9170 1 | 짜오파 부두 야시장|乍发码头夜市|Chao Fah Pier Night Market|チャオファー桟橋夜市 | 강변 먹거리 | Riverside food
P kbi_crab palace 8.0640 98.9180 0.25 | 블랙 크랩 조형물|黑蟹雕塑|Black Crab Statue|ブラッククラブ像 | 강변 상징 조형 | Riverside landmark
P kbi_mangrove nature 8.1412 98.7544 1.5 | 맹그로브 카약|红树林皮划艇|Mangrove Kayaking|マングローブ・カヤック | 석회 동굴 카약 | Kayak through limestone caves
Z kbi_z3 | 근교 | Around Krabi
P kbi_emerald nature 7.9251 99.2682 3 | 에메랄드 풀|翡翠池|Emerald Pool|エメラルド・プール | 숲속 맑은 천연 수영장 | Clear jungle pool
P kbi_hotspring fun 7.9329 99.2068 1.5 | 끄라비 온천 폭포|甲米温泉瀑布|Krabi Hot Spring Waterfall|クラビ温泉滝 | 따뜻한 폭포 | Warm-water falls
P kbi_phiphi nature 7.7400 98.7700 8 | 피피섬 당일 투어|皮皮岛|Phi Phi Islands Day Trip|ピピ島 | 끄라비 출발 섬 투어 | Island trip from Krabi
P kbi_klong nature 8.0497 98.7574 1 | 클롱 무앙 해변|空孟海滩|Klong Muang Beach|クロンムアン・ビーチ | 조용한 해변 | Quiet beach
C xian cn 34.2658 108.9541 1 200 | 시안|西安|Xi'an|西安 | 병마용과 성벽의 천년 고도 | Terracotta Army and ancient walls
A XIY 34.4471 108.7516 50 | 시안 셴양 공항|西安咸阳机场|Xi'an Xianyang (XIY)|西安咸陽空港
S xa_stay_bell 34.2610 108.9470 | 종루 주변|钟楼周边|Around the Bell Tower|鐘楼周辺 | 성벽 안 중심가 | Centre inside the walls
S xa_stay_dayan 34.2190 108.9640 | 대안탑 주변|大雁塔周边|Around the Big Wild Goose Pagoda|大雁塔周辺 | 분수 쇼·당나라 거리 | Fountain show and Tang streets
Z xa_z1 | 성벽 안 | Inside the city walls
P xa_wall nature 34.2533 108.9422 2 | 시안 성벽 (자전거)|西安城墙|Xi'an City Wall|西安城壁 | 성벽 위 자전거 한 바퀴 | Cycle on top of the wall
P xa_bell palace 34.2610 108.9470 0.5 | 종루·고루|钟楼鼓楼|Bell & Drum Towers|鐘楼・鼓楼 | 시내 중심 누각 | Central towers
P xa_muslim food 34.2634 108.9389 1.5 | 회족 거리 (후이민제)|回民街|Muslim Quarter|回民街 | 양고기 꼬치·러우자모 | Lamb skewers and roujiamo
P xa_biangbiang food 34.2620 108.9440 0.75 | 뱡뱡면·양러우파오모|biangbiang面羊肉泡馍|Biangbiang Noodles & Paomo|ビャンビャン麺 | 시안 명물 면 | Xi'an noodle specialties
P xa_forest palace 34.2560 108.9530 1 o=9-18 | 비림 박물관|碑林博物馆|Forest of Stone Steles Museum|碑林博物館 | 비석 숲 박물관 | Museum of stone tablets
P xa_mosque palace 34.2634 108.9365 0.5 | 시안 대청진사|西安大清真寺|Great Mosque of Xi'an|西安大清真寺 | 중국식 모스크 | Chinese-style mosque
P xa_wall_night night 34.2520 108.9470 1 | 영녕문 성벽 야경|永宁门夜景|South Gate Night View|永寧門夜景 | 성문 조명 | Illuminated city gate
Z xa_z2 | 대안탑·남쪽 | Big Wild Goose Pagoda & south
P xa_dayan palace 34.2198 108.9594 1 | 대안탑 (대자은사)|大雁塔|Big Wild Goose Pagoda|大雁塔 | 당나라 불탑 | Tang-dynasty pagoda
P xa_fountain night 34.2210 108.9640 0.5 | 대안탑 음악분수|大雁塔音乐喷泉|Big Wild Goose Pagoda Fountain|大雁塔噴水ショー | 저녁 분수 쇼 | Evening fountain show
P xa_datang night 34.1985 108.9593 1.5 | 대당불야성|大唐不夜城|Datang Everbright City|大唐不夜城 | 당나라풍 야경 거리 | Tang-style night street
P xa_museum palace 34.2259 108.9503 2 o=9-17.5 x=1 | 섬서역사박물관|陕西历史博物馆|Shaanxi History Museum|陝西歴史博物館 | 예약제 역사 박물관 | History museum, booking needed
P xa_tangparadise nature 34.2149 108.9693 1.5 | 대당부용원|大唐芙蓉园|Tang Paradise|大唐芙蓉園 | 당나라 정원 공원 | Tang-style garden park
P xa_smallgoose palace 34.2401 108.9379 0.75 | 소안탑|小雁塔|Small Wild Goose Pagoda|小雁塔 | 조용한 옛 탑 | Quiet ancient pagoda
Z xa_z3 | 근교 (린퉁) | Lintong & beyond
P xa_terracotta palace 34.3850 109.2731 3 | 진시황 병마용|秦始皇兵马俑|Terracotta Army|兵馬俑 | 세계유산 토용 군단 | World Heritage clay army
P xa_huaqing palace 34.3676 109.2093 1.5 | 화청지|华清池|Huaqing Palace|華清池 | 양귀비 온천 궁 | Imperial hot spring palace
P xa_lishan nature 34.3335 109.2763 2 | 여산|骊山|Mount Li|驪山 | 케이블카 산 | Mountain with cable car
P xa_huashan nature 34.4778 110.0781 8 | 화산|华山|Mount Hua|華山 | 험준한 명산 · 당일 | Dramatic mountain, full day
C hangzhou cn 30.2741 120.1551 1 120 | 항저우|杭州|Hangzhou|杭州 | 서호와 롱징차, 강남의 호반 도시 | West Lake and Longjing tea
A HGH 30.2295 120.4344 50 | 항저우 샤오산 공항|杭州萧山机场|Hangzhou Xiaoshan (HGH)|杭州蕭山空港
S hz_stay_lake 30.2580 120.1650 | 서호 동쪽 (후빈)|湖滨|Hubin (East of West Lake)|湖浜 | 호숫가 쇼핑 거리 | Lakeside shopping area
S hz_stay_wulin 30.2770 120.1650 | 우린 광장|武林广场|Wulin Square|武林広場 | 지하철 중심가 | Metro hub
Z hz_z1 | 서호 | West Lake
P hz_westlake nature 30.2460 120.1431 2 | 서호|西湖|West Lake|西湖 | 세계유산 호수 산책 | World Heritage lake walk
P hz_sudi nature 30.25245 120.13123 1 | 쑤디 제방|苏堤|Su Causeway|蘇堤 | 버드나무 제방길 | Willow-lined causeway
P hz_leifeng palace 30.2339 120.1450 1 | 뇌봉탑|雷峰塔|Leifeng Pagoda|雷峰塔 | 서호 전망 탑 | Pagoda with lake views
P hz_boat fun 30.2520 120.1560 1 | 서호 유람선|西湖游船|West Lake Boat|西湖遊覧船 | 섬 사이 배 유람 | Boat among islands
P hz_broken nature 30.2609 120.1470 0.5 | 단교|断桥|Broken Bridge|断橋 | 전설의 다리 | Legendary bridge
P hz_musical night 30.25609 120.15574 0.5 | 서호 음악분수|西湖音乐喷泉|West Lake Musical Fountain|西湖音楽噴水 | 저녁 분수 쇼 | Evening fountain show
P hz_louwailou food 30.2560 120.1460 1 | 항저우 요리 (동파육·서호초어)|杭帮菜|Hangzhou Cuisine|杭州料理 | 동파육·식초 생선 | Dongpo pork and vinegar fish
Z hz_z2 | 링인·룽징 | Lingyin & Longjing
P hz_lingyin palace 30.2424 120.0976 2 | 영은사·비래봉|灵隐寺飞来峰|Lingyin Temple & Feilai Peak|霊隠寺 | 석굴 불상과 고찰 | Ancient temple and rock carvings
P hz_longjing nature 30.22187 120.09807 1.5 | 룽징 차밭 마을|龙井村|Longjing Tea Village|龍井村 | 녹차밭과 찻집 | Tea fields and teahouses
P hz_meijiawu nature 30.19527 120.08043 1 | 메이자우 차 마을|梅家坞|Meijiawu Tea Village|梅家塢 | 차밭 산책 | Tea plantation walk
P hz_jiuxi nature 30.2046 120.1085 1.5 | 구계연수 산책로|九溪烟树|Jiuxi Creek Trail|九渓煙樹 | 계곡 숲길 | Creek forest trail
P hz_liuhe palace 30.1983 120.1266 0.75 | 육화탑|六和塔|Liuhe Pagoda|六和塔 | 첸탕강 탑 | Pagoda over the Qiantang River
Z hz_z3 | 시내·근교 | City & beyond
P hz_hefang shop 30.2422 120.1704 1.5 | 허팡제 옛 거리|河坊街|Hefang Street|河坊街 | 옛 상점·간식 거리 | Old shopping and snack street
P hz_hubin shop 30.25594 120.15818 1 | 후빈 보행가|湖滨步行街|Hubin Pedestrian Street|湖浜歩行街 | 호숫가 쇼핑가 | Lakeside shopping street
P hz_xixi nature 30.2673 120.0633 2 | 시시 습지|西溪湿地|Xixi Wetland|西渓湿地 | 습지 배 유람 | Wetland boat ride
P hz_wuzhen palace 30.7408 120.4937 6 | 우전 수향|乌镇|Wuzhen Water Town|烏鎮 | 운하 마을 · 당일 | Canal town day trip
P hz_songcheng fun 30.1750 120.1000 3 | 송성 천고정 쇼|宋城千古情|Songcheng Show|宋城千古情 | 송나라 테마파크 공연 | Song dynasty theme park show
C siemreap kh 13.3633 103.8564 0 350 | 씨엠립|暹粒|Siem Reap|シェムリアップ | 앙코르와트 유적과 펍 스트리트 | Angkor temples and Pub Street
A SAI 13.3700 104.2200 50 | 씨엠립 앙코르 국제공항|暹粒吴哥国际机场|Siem Reap-Angkor Intl (SAI)|シェムリアップ・アンコール国際空港
S sr_stay_pub 13.3540 103.8550 | 펍 스트리트 주변|酒吧街周边|Around Pub Street|パブストリート周辺 | 식당·야시장 권역 | Dining and night market area
S sr_stay_river 13.3600 103.8600 | 씨엠립강 주변|暹粒河周边|Siem Reap Riverside|シェムリアップ川沿い | 조용한 강변 숙소 | Quieter riverside stays
Z sr_z1 | 앙코르 유적 | Angkor temples
P sr_angkorwat palace 13.4125 103.8666 3 am | 앙코르와트|吴哥窟|Angkor Wat|アンコール・ワット | 일출 명소 사원 · 유적 패스 필요 | Sunrise temple; Angkor pass required
P sr_bayon palace 13.4413 103.8603 1.5 | 바욘 사원 (앙코르톰)|巴戎寺|Bayon Temple|バイヨン寺院 | 웃는 얼굴 석탑 | Towers of smiling faces
P sr_taprohm palace 13.4349 103.8896 1.5 | 따프롬|塔布茏寺|Ta Prohm|タ・プローム | 나무뿌리가 감싼 사원 | Temple wrapped in tree roots
P sr_banteay palace 13.5992 103.9630 1.5 | 반테이 스레이|女王宫|Banteay Srei|バンテアイ・スレイ | 붉은 사암 조각 사원 | Pink sandstone carvings
P sr_phnombakheng nature 13.4240 103.8560 1 eve | 프놈바켕 일몰|巴肯山|Phnom Bakheng Sunset|プノン・バケン | 언덕 위 일몰 사원 | Hilltop sunset temple
P sr_terrace palace 13.4458 103.8589 0.5 | 코끼리 테라스|斗象台|Terrace of the Elephants|象のテラス | 코끼리 부조 테라스 | Elephant-carved terrace
P sr_preahkhan palace 13.4619 103.8716 1 | 쁘레아칸|圣剑寺|Preah Khan|プリア・カン | 긴 회랑 사원 | Temple of long corridors
P sr_beng palace 13.4759 104.2292 3 | 벵밀리아|崩密列|Beng Mealea|ベン・メリア | 정글 속 무너진 사원 | Collapsed jungle temple
Z sr_z2 | 씨엠립 시내 | Siem Reap town
P sr_pubstreet night 13.3544 103.8548 1.5 | 펍 스트리트|酒吧街|Pub Street|パブストリート | 밤 식당·바 거리 | Night dining and bar street
P sr_nightmarket shop 13.3561 103.8520 1 | 앙코르 나이트 마켓|吴哥夜市|Angkor Night Market|アンコール・ナイトマーケット | 기념품 야시장 | Souvenir night market
P sr_oldmarket food 13.3538 103.8552 1 | 올드 마켓 (프사 짜)|老市场|Old Market (Psar Chas)|オールドマーケット | 현지 시장·먹거리 | Local market and food
P sr_amok food 13.3540 103.8550 0.75 | 아목·록락 (캄보디아 요리)|阿莫克鱼|Fish Amok & Lok Lak|アモック | 코코넛 생선찜 | Coconut fish curry
P sr_phare fun 13.3539 103.8390 1.5 | 파레 서커스|法雷马戏团|Phare Circus|ファー・サーカス | 캄보디아 서커스 공연 | Cambodian circus show
P sr_museum palace 13.3664 103.8595 1.5 | 앙코르 국립박물관|吴哥国家博物馆|Angkor National Museum|アンコール国立博物館 | 유적 이해 박물관 | Museum explaining the temples
P sr_artisans shop 13.3526 103.8518 0.75 | 아티장 앙코르|吴哥工匠|Artisans Angkor|アーティザン・アンコール | 공예 공방 | Craft workshops
Z sr_z3 | 톤레삽·근교 | Tonle Sap & beyond
P sr_kampong nature 13.2300 103.9700 3 | 깜퐁플럭 수상마을|空邦普鲁水上村|Kampong Phluk Floating Village|コンポンプルック | 수상 가옥 보트 투어 | Stilt village boat tour
P sr_chongkneas nature 13.2500 103.8250 2.5 | 똔레삽 호수 (총크니어스)|洞里萨湖|Tonle Sap Lake|トンレサップ湖 | 동남아 최대 호수 | Southeast Asia's largest lake
P sr_kulen nature 13.6203 104.1166 6 | 프놈 꿀렌 폭포|荔枝山|Phnom Kulen|プノン・クーレン | 성스러운 산 폭포 | Sacred mountain waterfall
C luangprabang la 19.8856 102.1347 0 330 | 루앙프라방|琅勃拉邦|Luang Prabang|ルアンパバーン | 탁발 행렬과 꽝시 폭포의 옛 왕도 | Old royal town of alms and waterfalls
A LPQ 19.8973 102.1610 15 | 루앙프라방 공항|琅勃拉邦机场|Luang Prabang Airport (LPQ)|ルアンパバーン空港
S lp_stay_peninsula 19.8900 102.1370 | 구시가지 반도|老城半岛|Old town peninsula|旧市街 | 사원·야시장 걷는 권역 | Walk to temples and night market
S lp_stay_namkhan 19.8840 102.1430 | 남칸 강변|南康河边|Nam Khan riverside|ナムカーン川沿い | 조용한 강변 숙소 | Quiet riverside stays
Z lp_z1 | 구시가지 | Old town
P lp_alms palace 19.8890 102.1360 0.5 am | 새벽 탁발 행렬|布施|Morning Alms Giving|托鉢 | 새벽 승려 행렬 · 조용히 관람 | Dawn monk procession; watch quietly
P lp_xiengthong palace 19.8975 102.1432 0.75 | 왓 시엥통|香通寺|Wat Xieng Thong|ワット・シェントーン | 대표 왕실 사원 | Signature royal temple
P lp_phousi nature 19.8880 102.1360 1 eve | 푸시산 일몰|浦西山|Mount Phousi Sunset|プーシーの丘 | 시내 언덕 일몰 | Hilltop sunset
P lp_nightmarket shop 19.8910 102.1345 1 | 루앙프라방 야시장|琅勃拉邦夜市|Luang Prabang Night Market|ナイトマーケット | 수공예 야시장 | Handicraft night market
P lp_royal palace 19.8923 102.1356 1 | 왕궁 박물관|皇宫博物馆|Royal Palace Museum|王宮博物館 | 옛 왕궁 | Former royal palace
P lp_morning food 19.8904 102.1340 0.75 | 아침 시장|早市|Morning Market|朝市 | 현지 식재료 시장 | Local produce market
P lp_khaosoi food 19.8890 102.1360 0.5 | 라오 국수·카오소이|老挝米粉|Lao Noodles (Khao Piak & Khao Soi)|ラオスの麺 | 라오스식 국수 | Lao noodle soups
P lp_bamboo nature 19.8930 102.1420 0.25 | 남칸 대나무 다리|竹桥|Nam Khan Bamboo Bridge|竹の橋 | 건기 한정 다리 | Dry-season bamboo bridge
P lp_visoun palace 19.8870 102.1383 0.5 | 왓 위쑨|维苏那拉特寺|Wat Visoun|ワット・ビスン | 수박탑 사원 | Watermelon stupa temple
P lp_utopia food 19.8850 102.1410 1 | 강변 카페 거리|湄公河边咖啡|Riverside Cafés|川沿いカフェ | 메콩강 카페 | Mekong-side cafés
Z lp_z2 | 근교 | Around town
P lp_kuangsi nature 19.7499 101.9922 3 | 꽝시 폭포|光西瀑布|Kuang Si Falls|クアンシーの滝 | 에메랄드 계단 폭포 | Turquoise tiered falls
P lp_pakou palace 20.0491 102.2110 3 | 빡우 동굴|帕乌洞|Pak Ou Caves|パークウー洞窟 | 불상 동굴 · 보트 | Buddha caves by boat
P lp_cruise fun 19.8930 102.1360 1.5 eve | 메콩강 선셋 크루즈|湄公河日落游船|Mekong Sunset Cruise|メコン川サンセットクルーズ | 노을 배 유람 | Sunset boat trip
P lp_tadsae nature 19.8442 102.2192 2 | 탓새 폭포|塔赛瀑布|Tad Sae Waterfall|タートセー滝 | 우기 계단 폭포 | Rainy-season tiered falls
P lp_bearpark nature 19.7510 101.9957 0.5 | 곰 구조센터 (꽝시)|熊救助中心|Bear Rescue Centre|クマ保護センター | 폭포 입구 곰 보호 | Bear sanctuary at the falls
C chiangrai th 19.9071 99.8325 0 340 | 치앙라이|清莱|Chiang Rai|チェンライ | 백색 사원과 골든 트라이앵글 | White Temple and the Golden Triangle
A CEI 19.9523 99.8829 20 | 치앙라이 공항|清莱机场|Chiang Rai Airport (CEI)|チェンライ空港
A CNX 18.7669 98.9626 180 | 치앙마이 공항|清迈机场|Chiang Mai Airport (CNX)|チェンマイ空港
S cr_stay_clock 19.9080 99.8320 | 시계탑·야시장 주변|钟塔夜市周边|Clock Tower & Night Bazaar|時計塔周辺 | 시내 중심 | Town centre
S cr_stay_river 19.9200 99.8400 | 꼭강 강변|湄高河边|Kok River|コック川沿い | 리조트 권역 | Riverside resorts
Z cr_z1 | 시내 | Town
P cr_clocktower night 19.9072 99.8310 0.5 | 치앙라이 시계탑 조명 쇼|清莱钟楼|Chiang Rai Clock Tower|時計塔 | 저녁 조명 쇼 | Evening light show
P cr_nightbazaar food 19.9047 99.8345 1.5 | 치앙라이 나이트 바자|清莱夜市|Chiang Rai Night Bazaar|ナイトバザール | 쑤끼 노점·공연 | Hot pot stalls and shows
P cr_saturday night 19.9050 99.8290 1 | 토요 워킹 스트리트|周六步行街|Saturday Walking Street|土曜ウォーキングストリート | 토요일 밤 시장 | Saturday night market
P cr_khaosoi food 19.9083 99.8266 0.5 | 카오소이 (치앙라이)|清莱咖喱面|Khao Soi|カオソーイ | 북부 카레 국수 | Northern curry noodles
P cr_phrakaew palace 19.9117 99.8271 0.5 | 왓 프라깨우 (치앙라이)|玉佛寺|Wat Phra Kaew Chiang Rai|ワット・プラケオ | 에메랄드 불상 첫 발견지 | Where the Emerald Buddha was found
P cr_ban_dam palace 19.9912 99.8611 1.5 | 반담 박물관 (블랙하우스)|黑屋博物馆|Baan Dam Museum (Black House)|バーンダム | 검은 목조 예술 공간 | Dark wooden art houses
Z cr_z2 | 사원 | Temples
P cr_white palace 19.8239 99.7629 1.5 | 왓 롱쿤 (백색 사원)|白庙|Wat Rong Khun (White Temple)|白い寺院 | 하얀 예술 사원 | All-white art temple
P cr_blue palace 19.9234 99.8418 0.75 | 왓 롱수아텐 (블루 사원)|蓝庙|Wat Rong Suea Ten (Blue Temple)|青い寺院 | 파란 사원 | Vivid blue temple
P cr_bigbuddha palace 19.9488 99.8063 0.75 | 왓 후아이쁠라강|大白佛|Wat Huay Pla Kang|ワット・フアイプラカン | 거대 백색 관음상 | Giant white Guanyin
Z cr_z3 | 골든 트라이앵글·북부 | Golden Triangle & north
P cr_golden nature 20.3536 100.0813 2 | 골든 트라이앵글|金三角|Golden Triangle|ゴールデン・トライアングル | 세 나라 국경 강 | Three-country river border
P cr_opium palace 20.3629 100.0730 1.5 | 아편의 집 박물관|鸦片之厅|Hall of Opium|オピウム博物館 | 아편 역사 박물관 | Opium history museum
P cr_doitung nature 20.3290 99.8150 3 | 도이뚱 왕실 정원|皇太后花园|Doi Tung Royal Villa & Garden|ドイトゥン | 산 위 왕실 정원 | Royal mountain garden
P cr_singha nature 19.8602 99.7314 2 | 싱하 파크|胜狮公园|Singha Park|シンハーパーク | 차밭·호수 공원 | Tea fields and lake park
P cr_choui nature 20.2002 99.8185 3 | 추이퐁 차밭|翠峰茶园|Choui Fong Tea Plantation|チュイフォン茶園 | 계단식 차밭 카페 | Terraced tea and café
P cr_maesai shop 20.4300 99.8800 2 | 매사이 국경 시장|美塞边境市场|Mae Sai Border Market|メーサイ国境市場 | 미얀마 국경 시장 | Myanmar border market
C quynhon vn 13.7765 109.2237 0 330 | 꾸이년|归仁|Quy Nhon|クイニョン | 조용한 해변과 참파 탑 | Quiet beaches and Cham towers
A UIH 13.9550 109.0420 40 | 푸깟 공항|富吉机场|Phu Cat Airport (UIH)|フーカット空港
S qn_stay_beach 13.7700 109.2300 | 꾸이년 해변 시내|归仁海滩|Quy Nhon city beach|クイニョン・ビーチ | 해변 산책로 권역 | Beachfront promenade
S qn_stay_ghenh 13.7400 109.2200 | 남쪽 해안 리조트|南部海岸|South coast resorts|南海岸リゾート | 리조트 권역 | Resort area
Z qn_z1 | 시내·해변 | City & beach
P qn_beach nature 13.7587 109.2208 1 | 꾸이년 해변|归仁海滩|Quy Nhon Beach|クイニョン・ビーチ | 시내 긴 해변 | Long city beach
P qn_twin palace 13.7863 109.2111 0.5 | 쌍탑 (짬 탑)|双塔|Twin Towers (Thap Doi)|ツインタワー | 참파 쌍둥이 탑 | Cham twin towers
P qn_seafood food 13.7702 109.2309 1 | 꾸이년 해산물 거리|归仁海鲜|Quy Nhon Seafood|クイニョン海鮮 | 해변 해산물 | Beachfront seafood
P qn_banhxeo food 13.7841 109.2232 0.5 | 반쎄오 똠 (새우 반쎄오)|虾煎饼|Banh Xeo Tom Nhay|バインセオ | 꾸이년식 반쎄오 | Local shrimp pancakes
P qn_market food 13.7724 109.2246 0.75 | 꾸이년 시장|归仁市场|Quy Nhon Market|クイニョン市場 | 현지 시장 | Local market
P qn_hanmac palace 13.7420 109.2140 0.75 | 한막뜨 시인 기념지|韩墨子纪念区|Han Mac Tu Memorial|ハンマクトゥ記念 | 바다 언덕 시인 묘역 | Poet's seaside memorial
Z qn_z2 | 남쪽 해안 | South coast
P qn_ghenhrang nature 13.7400 109.2200 1 | 게잉랑 (띠엔사)|仙沙|Ghenh Rang Tien Sa|ゲンラン | 바위 해안 산책 | Rocky coast walk
P qn_ky_co nature 13.8501 109.2923 4 | 끼꼬 해변|奇谷海滩|Ky Co Beach|キーコー・ビーチ | 배로 가는 맑은 해변 | Clear beach by boat
P qn_eogio nature 13.89088 109.29141 1 | 에오지오|风口|Eo Gio|エオヨー | 바람 고개 해안 절벽 | Windy coastal cliffs
P qn_bai_xep nature 13.6850 109.2300 1 | 바이쎕 어촌 해변|白石海滩|Bai Xep Beach|バイセップ | 조용한 어촌 해변 | Quiet fishing-village beach
P qn_flc nature 13.7000 109.2300 1 | 년리 반도 언덕길|仁理|Nhon Ly Peninsula|ニョンリー | 언덕 위 바다 전망 | Hilltop sea views
Z qn_z3 | 근교 | Beyond
P qn_banit palace 13.8684 109.1352 1 | 반잇 탑|银塔|Banh It Towers|バインイット塔 | 언덕 위 참파 탑 | Hilltop Cham towers
P qn_quangtrung palace 13.9239 108.9209 1.5 | 꽝쭝 박물관|光中博物馆|Quang Trung Museum|クアンチュン博物館 | 떠이선 왕조 박물관 | Tay Son dynasty museum
P qn_hamho nature 14.0500 108.9300 2 | 함호 계곡|含湖|Ham Ho|ハムホー | 바위 계곡 공원 | Rocky stream park
C elnido ph 11.1950 119.4100 0 330 | 엘니도|爱妮岛|El Nido|エルニド | 석회암 섬과 라군 투어 | Limestone islands and lagoons
A ENI 11.2020 119.4160 15 | 엘니도 릴로안 공항|爱妮岛机场|El Nido Airport (ENI)|エルニド空港
A PPS 9.7420 118.7590 330 | 푸에르토프린세사 공항|公主港机场|Puerto Princesa (PPS)|プエルトプリンセサ空港
S en_stay_town 11.1950 119.4030 | 엘니도 타운|爱妮岛镇|El Nido town|エルニド・タウン | 투어 출발 마을 | Base for island tours
S en_stay_corong 11.1850 119.3970 | 코롱코롱 해변|科隆科隆|Corong-Corong|コロンコロン | 노을 해변 숙소 | Sunset beach stays
Z en_z1 | 엘니도 타운 | El Nido town
P en_town nature 11.1960 119.4020 0.75 | 엘니도 타운 해변|爱妮岛镇海滩|El Nido Town Beach|エルニド・タウン・ビーチ | 절벽 아래 마을 해변 | Beach below the cliffs
P en_taraw nature 11.1980 119.4040 2 | 타라우 절벽 전망|塔拉乌山|Taraw Cliff|タラウ・クリフ | 가이드 동반 암벽 등반 | Guided cliff climb
P en_corong nature 11.1675 119.3963 1 eve | 코롱코롱 노을|科隆科隆日落|Corong-Corong Sunset|コロンコロン夕日 | 노을 해변 | Sunset beach
P en_seafood food 11.1950 119.4030 1 | 엘니도 해산물 바비큐|爱妮岛海鲜|El Nido Seafood BBQ|エルニド・シーフード | 저녁 해산물 | Evening seafood
P en_nacpan nature 11.3221 119.4284 3 | 낙판 비치|纳克潘海滩|Nacpan Beach|ナクパン・ビーチ | 4km 모래 해변 | 4km sandy beach
P en_lascabanas nature 11.1457 119.3958 1.5 | 라스 카바나스 해변 (집라인)|拉斯卡巴纳斯|Las Cabanas Beach|ラス・カバナス | 집라인·노을 | Zipline and sunset
P en_marimegmeg nature 11.1469 119.3970 1 | 마리멕멕 해변|马里梅格梅格|Marimegmeg Beach|マリメグメグ | 노을 바 해변 | Sunset bar beach
Z en_z2 | 바퀴트 만 투어 | Bacuit Bay tours
P en_tourA nature 11.1500 119.3300 7 | 투어 A (빅·스몰 라군)|A线跳岛|Tour A (Big & Small Lagoons)|ツアーA | 카약 라군 투어 | Kayak lagoon tour
P en_tourC nature 11.1300 119.3000 7 | 투어 C (시크릿 비치·히든 비치)|C线跳岛|Tour C (Secret & Hidden Beaches)|ツアーC | 숨은 해변 투어 | Hidden beach tour
P en_helicopter nature 11.1963 119.3385 1 | 헬리콥터 섬|直升机岛|Helicopter Island|ヘリコプター島 | 하얀 모래 섬 | White-sand island
P en_seven nature 11.1700 119.3600 1 | 세븐 코만도 비치|七突击队海滩|Seven Commando Beach|セブン・コマンド | 야자수 해변 | Palm-fringed beach
P en_shimizu nature 11.1390 119.3184 1 | 시미즈 섬|清水岛|Shimizu Island|シミズ島 | 스노클링 섬 | Snorkelling island
Z en_z3 | 팔라완 근교 | Palawan beyond
P en_duli nature 11.3531 119.4650 2 | 둘리 비치|杜利海滩|Duli Beach|ドゥリ・ビーチ | 서핑 해변 | Surf beach
P en_undergroundriver nature 10.1998 118.9263 8 | 푸에르토프린세사 지하강|普林塞萨港地下河|Puerto Princesa Underground River|地底河川 | 세계유산 동굴 강 · 예약 | World Heritage cave river; permit needed
C yogyakarta id -7.7956 110.3695 0 420 | 족자카르타|日惹|Yogyakarta|ジョグジャカルタ | 보로부두르와 술탄 왕궁의 문화 도시 | Borobudur and the Sultan's palace
A YIA -7.9000 110.0570 70 | 족자카르타 국제공항|日惹国际机场|Yogyakarta International (YIA)|ジョグジャカルタ国際空港
S yg_stay_malioboro -7.7930 110.3660 | 말리오보로 거리|马里奥波罗街|Malioboro|マリオボロ | 쇼핑·먹거리 중심가 | Shopping and food street
S yg_stay_prawirotaman -7.8180 110.3680 | 프라위로타만|普拉维罗塔曼|Prawirotaman|プラウィロタマン | 여행자 카페 거리 | Traveller café street
Z yg_z1 | 시내 | City
P yg_kraton palace -7.8088 110.3627 1.5 | 크라톤 (술탄 왕궁)|苏丹王宫|Kraton (Sultan's Palace)|クラトン | 자바 왕궁 | Javanese royal palace
P yg_tamansari palace -7.8100 110.3592 1 | 타만사리 (물의 궁전)|水宫|Taman Sari Water Castle|タマンサリ | 왕실 목욕 정원 | Royal bathing garden
P yg_malioboro shop -7.7930 110.3660 1.5 | 말리오보로 거리|马里奥波罗街|Malioboro Street|マリオボロ通り | 바틱·기념품 쇼핑 | Batik and souvenirs
P yg_beringharjo food -7.7990 110.3660 1 | 베링하르조 시장|贝林哈尔乔市场|Beringharjo Market|ベリンハルジョ市場 | 바틱·전통 시장 | Batik and traditional market
P yg_gudeg food -7.8045 110.3669 0.5 | 구덱 (잭프루트 요리)|菠萝蜜炖菜|Gudeg|グドゥッ | 족자 대표 음식 | Yogyakarta signature dish
P yg_tugu palace -7.7829 110.3671 0.25 | 투구 기념탑|图古纪念碑|Tugu Monument|トゥグ記念碑 | 도시 상징 탑 | City landmark
P yg_alunalun night -7.8118 110.3632 1 | 알룬알룬 남쪽 광장 밤 놀이|南广场|Alun-Alun Kidul|アルン・アルン・キドゥル | 반얀나무 사이 걷기 놀이 | Walk between banyan trees at night
Z yg_z2 | 보로부두르 | Borobudur
P yg_borobudur palace -7.6080 110.2043 3 am | 보로부두르 사원|婆罗浮屠|Borobudur Temple|ボロブドゥール | 세계 최대 불교 유적 · 상층 예약 | World's largest Buddhist monument; book upper levels
P yg_setumbu nature -7.6108 110.1813 1.5 am | 세툼부 언덕 일출|塞顿布山日出|Punthuk Setumbu Sunrise|セトゥンブ丘 | 보로부두르 일출 전망 | Sunrise over Borobudur
P yg_mendut palace -7.6048 110.2300 0.5 | 멘둣 사원|曼杜寺|Mendut Temple|ムンドゥッ寺院 | 작은 불교 사원 | Small Buddhist temple
P yg_gerejaayam palace -7.6050 110.1800 0.75 | 닭 교회 (부킷 르마)|鸡教堂|Chicken Church (Bukit Rhema)|チキンチャーチ | 새 모양 기도원 | Bird-shaped prayer house
Z yg_z3 | 프람바난·남부 | Prambanan & south
P yg_sono fun -7.7520 110.4886 1.5 | 라마야나 발레 (프람바난)|罗摩衍那芭蕾|Ramayana Ballet|ラーマーヤナ・バレエ | 사원 배경 무용극 | Dance drama at the temple
P yg_prambanan palace -7.7520 110.4915 2 eve | 프람바난 사원|普兰巴南|Prambanan Temple|プランバナン | 힌두 사원군 · 세계유산 | Hindu temple complex, World Heritage
P yg_ratuboko palace -7.7700 110.4890 1.5 eve | 라투보코 궁터 일몰|拉图博科|Ratu Boko Sunset|ラトゥ・ボコ | 언덕 궁터 노을 | Hilltop palace ruins at sunset
P yg_merapi nature -7.6100 110.4300 3 | 므라피 화산 지프 투어|默拉皮火山吉普|Merapi Volcano Jeep Tour|ムラピ山ジープツアー | 화산 지형 지프 | Volcano jeep tour
P yg_jomblang nature -7.9300 110.6400 5 | 좀블랑 동굴|琼布朗洞|Jomblang Cave|ジョンブラン洞窟 | 빛 기둥 수직 동굴 · 예약 | Vertical cave with light beams; booking
P yg_parangtritis nature -8.0273 110.3370 2 | 파랑트리티스 해변|帕朗特里蒂斯|Parangtritis Beach|パラントリティス | 모래 언덕 해변 | Beach with dunes
C malacca my 2.1896 102.2501 0 420 | 말라카|马六甲|Malacca|マラッカ | 포르투갈·네덜란드 시대 옛 항구 | Historic Portuguese and Dutch port town
A KUL 2.7456 101.7099 120 | 쿠알라룸푸르 공항|吉隆坡机场|Kuala Lumpur Intl (KUL)|クアラルンプール空港
S ml2_stay_jonker 2.1950 102.2470 | 존커 거리 주변|鸡场街|Jonker Street|ジョンカー通り | 구시가지 중심 | Old-town centre
S ml2_stay_river 2.2000 102.2480 | 말라카강 주변|马六甲河|Malacca River|マラッカ川沿い | 강변 숙소 | Riverside stays
Z mlk_z1 | 구시가지 | Old town
P mlk_redsquare palace 2.1942 102.2493 0.75 | 네덜란드 광장 (스타더이스)|荷兰红屋|Dutch Square (Stadthuys)|オランダ広場 | 붉은 네덜란드 건물 | Red Dutch buildings
P mlk_christchurch palace 2.1945 102.2491 0.25 | 크라이스트 처치|基督教堂|Christ Church Melaka|キリスト教会 | 붉은 교회 | Red church
P mlk_stpaul palace 2.1928 102.2497 0.5 | 세인트 폴 언덕|圣保罗山|St Paul's Hill|セントポールの丘 | 폐허 교회 언덕 | Ruined church on a hill
P mlk_afamosa palace 2.1915 102.2505 0.25 | 아 파모사|葡萄牙城门|A Famosa|ア・ファモサ | 포르투갈 요새 문 | Portuguese fort gate
P mlk_jonker night 2.1967 102.2465 1.5 | 존커 거리 야시장 (주말)|鸡场街夜市|Jonker Street Night Market|ジョンカー・ウォーク夜市 | 주말 밤 먹거리 | Weekend night food market
P mlk_chickenrice food 2.1950 102.2470 0.5 | 치킨라이스볼|鸡饭粒|Chicken Rice Balls|チキンライスボール | 말라카 명물 | Malacca specialty
P mlk_cendol food 2.1950 102.2480 0.25 | 첸돌·뇨냐 락사|珍多|Cendol & Nyonya Laksa|チェンドル | 뇨냐 디저트·국수 | Nyonya dessert and noodles
P mlk_babanyonya palace 2.1960 102.2460 0.75 o=10-16.25 x=2 | 바바뇨냐 헤리티지 박물관|峇峇娘惹博物馆|Baba & Nyonya Heritage Museum|ババ・ニョニャ博物館 | 페라나칸 저택 | Peranakan townhouse
P mlk_chenghoon palace 2.1977 102.2473 0.5 | 쳉훈텡 사원|青云亭|Cheng Hoon Teng Temple|青雲亭 | 오래된 중국 사원 | Oldest Chinese temple
P mlk_kampungkling palace 2.1967 102.2475 0.25 | 캄풍 클링 모스크|甘榜吉灵清真寺|Kampung Kling Mosque|カンポン・クリン・モスク | 수마트라 양식 모스크 | Sumatran-style mosque
Z mlk_z2 | 강변·해안 | River & coast
P mlk_rivercruise fun 2.1926 102.2465 1 | 말라카 리버 크루즈|马六甲河游船|Melaka River Cruise|マラッカ・リバークルーズ | 벽화 강변 유람 | Mural-lined river boat
P mlk_shoreview nature 2.1990 102.2500 0.5 | 쇼어 스카이타워|海岸天空塔|The Shore Sky Tower|ショア・スカイタワー | 강 전망대 | River observatory
P mlk_straitsmosque palace 2.17889 102.24917 0.75 | 말라카 해협 모스크|马六甲海峡清真寺|Melaka Straits Mosque|マラッカ海峡モスク | 바다 위 모스크 일몰 | Mosque on the sea at sunset
P mlk_portugese food 2.1830 102.2650 1 | 포르투갈 정착촌 해산물|葡萄牙村海鲜|Portuguese Settlement Seafood|ポルトガル村 | 해변 바비큐 해산물 | Beach barbecue seafood
P mlk_taming nature 2.1910 102.2473 0.5 | 타밍 사리 회전 전망대|旋转塔|Menara Taming Sari|タミンサリ・タワー | 회전 전망 타워 | Revolving tower
C chengdu cn 30.5728 104.0668 1 230 | 청두|成都|Chengdu|成都 | 판다 기지와 훠궈의 도시 | Pandas and hot pot
A TFU 30.3197 104.4450 50 | 청두 톈푸 공항|成都天府机场|Chengdu Tianfu (TFU)|成都天府空港
A CTU 30.5785 103.9471 30 | 청두 솽류 공항|成都双流机场|Chengdu Shuangliu (CTU)|成都双流空港
S cd_stay_chunxi 30.6560 104.0800 | 춘시루·타이구리|春熙路太古里|Chunxi Road & Taikoo Li|春熙路 | 쇼핑 중심가 | Shopping hub
S cd_stay_kuanzhai 30.6660 104.0560 | 콴자이샹즈 주변|宽窄巷子|Kuanzhai Alley|寛窄巷子周辺 | 옛 골목 권역 | Old-lane area
Z cd_z1 | 시내 | City centre
P cd_kuanzhai shop 30.6618 104.0488 1.5 | 콴자이샹즈|宽窄巷子|Kuanzhai Alley|寛窄巷子 | 청나라 골목 거리 | Qing-era lanes
P cd_jinli food 30.6487 104.0474 1.5 | 진리 옛 거리|锦里古街|Jinli Ancient Street|錦里古街 | 간식·등불 거리 | Snacks and lanterns
P cd_wuhou palace 30.6471 104.0471 1 | 무후사|武侯祠|Wuhou Shrine|武侯祠 | 제갈량 사당 | Shrine to Zhuge Liang
P cd_chunxi shop 30.6560 104.0810 1.5 | 춘시루·타이구리|春熙路太古里|Chunxi Road & Taikoo Li|春熙路・太古里 | 쇼핑 거리 | Shopping streets
P cd_ifs palace 30.6550 104.0820 0.25 | IFS 판다 조형물|IFS熊猫|IFS Climbing Panda|IFSのパンダ | 건물 오르는 판다 | Panda climbing the mall
P cd_hotpot food 30.6560 104.0790 1.5 dinner | 쓰촨 훠궈|四川火锅|Sichuan Hot Pot|四川火鍋 | 매운 마라 전골 | Spicy mala hot pot
P cd_mapo food 30.6600 104.0600 0.75 | 마파두부·단단면|麻婆豆腐担担面|Mapo Tofu & Dan Dan Noodles|麻婆豆腐 | 쓰촨 명물 | Sichuan classics
P cd_wenshu palace 30.6779 104.0702 1 | 문수원|文殊院|Wenshu Monastery|文殊院 | 도심 선종 사원 | City Zen monastery
P cd_peoplespark nature 30.6580 104.0580 1 | 인민공원 찻집|人民公园鹤鸣茶社|People's Park Teahouse|人民公園 | 대나무 의자 찻집 | Bamboo-chair teahouse
P cd_opera fun 30.6640 104.0560 1.5 | 쓰촨 변검 공연|川剧变脸|Sichuan Opera Face-changing|川劇変面 | 얼굴 바꾸기 공연 | Face-changing show
P cd_dufu palace 30.6629 104.0262 1 | 두보초당|杜甫草堂|Du Fu Thatched Cottage|杜甫草堂 | 시인 두보 정원 | Poet Du Fu's garden
P cd_anshun night 30.6441 104.0834 0.75 | 안순랑교 야경|安顺廊桥|Anshun Bridge Night View|安順廊橋 | 강 위 누각 다리 | Covered bridge at night
Z cd_z2 | 판다 기지 | Panda base
P cd_panda nature 30.7432 104.1329 3 am | 청두 판다 번식 연구기지|大熊猫繁育研究基地|Chengdu Panda Base|パンダ基地 | 판다 관람 · 아침 추천 | See pandas; go early
P cd_dongjiao palace 30.6711 104.1206 1 | 동교기억 (예술 공장)|东郊记忆|Eastern Suburb Memory|東郊記憶 | 공장 개조 예술구 | Factory-turned arts park
Z cd_z3 | 근교 | Beyond
P cd_leshan palace 29.5469 103.7693 6 | 낙산대불|乐山大佛|Leshan Giant Buddha|楽山大仏 | 절벽 거대 석불 · 당일 | Giant cliff Buddha day trip
P cd_dujiangyan palace 31.0093 103.6044 4 | 도강언|都江堰|Dujiangyan Irrigation System|都江堰 | 고대 수리 시설 · 세계유산 | Ancient irrigation, World Heritage
P cd_qingcheng nature 30.9074 103.5625 5 | 청성산|青城山|Mount Qingcheng|青城山 | 도교 성산 | Sacred Taoist mountain
P cd_huanglongxi palace 30.3176 103.9690 3 | 황룡계 고진|黄龙溪古镇|Huanglongxi Ancient Town|黄龍渓古鎮 | 강변 옛 마을 | Riverside old town
C karuizawa jp 36.3485 138.6350 0 150 | 가루이자와|轻井泽|Karuizawa|軽井沢 | 숲속 별장 마을과 아웃렛 | Forest resort town and outlets
A NRT 35.7720 140.3929 180 | 나리타 공항|成田机场|Narita (NRT)|成田空港
A HND 35.5494 139.7798 150 | 하네다 공항|羽田机场|Haneda (HND)|羽田空港
S kr_stay_station 36.3430 138.6350 | 가루이자와역 주변|轻井泽站周边|Karuizawa Station|軽井沢駅周辺 | 신칸센·아웃렛 권역 | Shinkansen and outlets
S kr_stay_kyu 36.3580 138.6340 | 구 가루이자와|旧轻井泽|Kyu-Karuizawa|旧軽井沢 | 옛 별장 거리 | Old villa quarter
Z krz_z1 | 역·구 가루이자와 | Station & Kyu-Karuizawa
P krz_outlet shop 36.3410 138.6340 2 | 가루이자와 프린스 쇼핑 플라자|轻井泽王子购物广场|Karuizawa Prince Shopping Plaza|軽井沢・プリンスショッピングプラザ | 역 앞 대형 아웃렛 | Large outlet by the station
P krz_ginza shop 36.3590 138.6340 1 | 구 가루이자와 긴자 거리|旧轻井泽银座|Kyu-Karuizawa Ginza Street|旧軽井沢銀座通り | 잼·빵 가게 거리 | Street of jam and bakery shops
P krz_shaw palace 36.3621 138.6390 0.5 | 쇼 기념 예배당|肖纪念礼拜堂|Shaw Memorial Church|ショー記念礼拝堂 | 가루이자와 첫 교회 | Karuizawa's first church
P krz_union palace 36.3600 138.6330 0.25 | 유니언 교회|联合教会|Karuizawa Union Church|ユニオンチャーチ | 목조 교회 | Wooden church
P krz_kumoba nature 36.3521 138.6269 0.75 | 구모바 연못|云场池|Kumoba Pond|雲場池 | 단풍 비치는 연못 | Pond reflecting autumn leaves
P krz_jam food 36.3590 138.6340 0.5 | 가루이자와 잼·소시지|轻井泽果酱|Karuizawa Jams & Sausages|軽井沢ジャム | 지역 특산 | Local specialties
Z krz_z2 | 나카가루이자와·호시노 | Naka-Karuizawa & Hoshino
P krz_harunire shop 36.3594 138.5904 1 | 하루니레 테라스|春榆露台|Harunire Terrace|ハルニレテラス | 숲속 상점 산책로 | Forest boardwalk of shops
P krz_stonechurch palace 36.3563 138.5871 0.5 | 돌의 교회 (우치무라 간조 기념당)|石之教会|Stone Church|石の教会 | 돌과 유리 교회 | Stone and glass church
P krz_kogera palace 36.3582 138.5892 0.5 | 가루이자와 고원 교회|高原教会|Karuizawa Kogen Church|軽井沢高原教会 | 숲속 교회 | Forest church
P krz_tombo fun 36.3628 138.5891 1.5 | 돈보노유 온천|蜻蜓之汤|Tombo-no-Yu Onsen|トンボの湯 | 숲속 당일 온천 | Forest day onsen
P krz_soba food 36.3480 138.6000 0.75 | 신슈 소바|信州荞麦面|Shinshu Soba|信州そば | 나가노 메밀국수 | Nagano buckwheat noodles
Z krz_z3 | 근교 | Beyond
P krz_shiraito nature 36.41028 138.59222 1 | 시라이토 폭포 (가루이자와)|白丝瀑布|Shiraito Falls, Karuizawa|白糸の滝 | 커튼 모양 폭포 | Curtain-like waterfall
P krz_onioshidashi nature 36.4438 138.5325 1 | 오니오시다시엔|鬼押出园|Onioshidashi Park|鬼押出し園 | 화산 용암 정원 | Lava rock park
P krz_usui nature 36.3671 138.6563 1 | 우스이 고개 전망대|碓冰峠瞭望台|Usui Pass Lookout|碓氷峠見晴台 | 경계 고개 전망 | Border pass lookout
P krz_kusatsu fun 36.6209 138.5974 4 | 구사쓰 온천 (유바타케)|草津温泉|Kusatsu Onsen|草津温泉 | 유명 온천 마을 · 당일 | Famous onsen town day trip
C kitakyushu jp 33.8834 130.8752 1 70 | 기타큐슈|北九州|Kitakyushu|北九州 | 모지코 레트로와 고쿠라성 | Mojiko Retro and Kokura Castle
A KKJ 33.8459 131.0350 35 | 기타큐슈 공항|北九州机场|Kitakyushu Airport (KKJ)|北九州空港
A FUK 33.5859 130.4511 70 | 후쿠오카 공항|福冈机场|Fukuoka Airport (FUK)|福岡空港
S kq_stay_kokura 33.8860 130.8830 | 고쿠라역 주변|小仓站周边|Kokura Station|小倉駅周辺 | 시내 중심 | City centre
S kq_stay_mojiko 33.9450 130.9620 | 모지코|门司港|Mojiko|門司港 | 항구 레트로 | Retro port
Z kq_z1 | 고쿠라 | Kokura
P kq_castle palace 33.8844 130.8743 1 o=9-18 | 고쿠라성|小仓城|Kokura Castle|小倉城 | 시내 천수각 | Downtown castle keep
P kq_tanga food 33.8814 130.8794 1 | 단가 시장|旦过市场|Tanga Market|旦過市場 | 북쪽 부엌 시장 | 'Kitchen of Kitakyushu' market
P kq_riverwalk shop 33.8859 130.8752 1 o=10-20 | 리버워크 기타큐슈|河岸步道北九州|Riverwalk Kitakyushu|リバーウォーク北九州 | 컬러 쇼핑몰 | Colourful shopping mall
P kq_yakiudon food 33.8860 130.8800 0.5 | 고쿠라 야키우동|小仓炒乌冬|Kokura Yaki Udon|小倉焼うどん | 볶음 우동 발상지 | Birthplace of fried udon
P kq_garden nature 33.8830 130.8740 0.5 o=9-18 | 고쿠라성 정원|小仓城庭园|Kokura Castle Garden|小倉城庭園 | 무가 정원 | Samurai garden
P kq_manga palace 33.8875 130.8847 1 o=11-19 x=2 | 기타큐슈 만화 박물관|北九州漫画博物馆|Kitakyushu Manga Museum|北九州市漫画ミュージアム | 마쓰모토 레이지 만화관 | Manga museum
Z kq_z2 | 모지코 | Mojiko
P kq_mojiko_station palace 33.9451 130.9615 0.5 | 모지코역|门司港站|Mojiko Station|門司港駅 | 네오르네상스 역사 | Neo-Renaissance station
P kq_bluewing nature 33.9478 130.9627 0.25 | 블루윙 모지 (도개교)|蓝翼门司|Blue Wing Moji|ブルーウィングもじ | 연인의 성지 도개교 | Lovers' drawbridge
P kq_mojiko_tower nature 33.9470 130.9640 0.5 | 모지코 레트로 전망실|门司港怀旧展望室|Mojiko Retro Observation Room|門司港レトロ展望室 | 해협 전망 | Strait view
P kq_mekari palace 33.9607 130.9623 0.5 | 메카리 신사|和布刈神社|Mekari Shrine|和布刈神社 | 해협 바로 앞 신사 | Shrine right on the strait
Z kq_z3 | 야하타·근교 | Yahata & beyond
P kq_sarakura nature 33.8550 130.8040 1 eve | 사라쿠라산 야경|皿仓山夜景|Mt Sarakura Night View|皿倉山夜景 | 신일본 3대 야경 | One of Japan's top night views
P kq_kawachi nature 33.8322 130.7922 1 | 가와치 후지엔|河内藤园|Kawachi Fujien|河内藤園 | 등나무 꽃 터널 · 예약 | Wisteria tunnel; booking
P kq_spaceworld palace 33.8718 130.8088 1.5 | 스페이스 LABO (기타큐슈 과학관)|北九州科学馆|Space LABO|スペースLABO | 과학관 | Science museum
P kq_hiraodai nature 33.7600 130.8800 1.5 | 히라오다이 카르스트|平尾台|Hiraodai Karst Plateau|平尾台 | 석회암 고원 | Limestone plateau
C aomori jp 40.8246 140.7400 0 150 | 아오모리|青森|Aomori|青森 | 네부타와 오이라세 계류, 사과의 고장 | Nebuta, Oirase Stream and apples
A AOJ 40.7347 140.6908 40 | 아오모리 공항|青森机场|Aomori Airport (AOJ)|青森空港
S ao_stay_station 40.8280 140.7340 | 아오모리역 주변|青森站周边|Aomori Station|青森駅周辺 | 시내 중심 | City centre
S ao_stay_hirosaki 40.6030 140.4640 | 히로사키|弘前|Hirosaki|弘前 | 성하마을 | Castle town
Z ao_z1 | 아오모리 시내 | Aomori city
P ao_nebuta palace 40.8296 140.7359 1 o=9-18 | 네부타의 집 와랏세|睡魔之家|Nebuta Museum WA-RASSE|ねぶたの家ワ・ラッセ | 거대 등불 수레 전시 | Giant festival floats
P ao_furukawa food 40.8240 140.7400 1 | 노케돈 (후루카와 시장)|自选海鲜盖饭|Nokkedon at Furukawa Market|のっけ丼 | 골라 얹는 해산물 덮밥 | Build-your-own seafood bowl
P ao_asamushi palace 40.8302 140.7352 0.5 o=10-19 | A-FACTORY (사과 시드르 공방)|A-FACTORY|A-Factory|A-FACTORY | 사과 시드르 공방 | Apple cider workshop
P ao_sannai palace 40.8110 140.6976 1.5 | 산나이마루야마 유적|三内丸山遗址|Sannai-Maruyama Site|三内丸山遺跡 | 조몬 시대 유적 · 세계유산 | Jomon village, World Heritage
P ao_museum palace 40.8073 140.7010 1.5 | 아오모리 현립 미술관|青森县立美术馆|Aomori Museum of Art|青森県立美術館 | 나라 요시토모 아오모리견 | Yoshitomo Nara's Aomori Dog
Z ao_z2 | 핫코다·오이라세 | Hakkoda & Oirase
P ao_oirase nature 40.5700 140.9500 3 | 오이라세 계류|奥入濑溪流|Oirase Stream|奥入瀬渓流 | 이끼 계곡 산책 | Mossy stream walk
P ao_towada nature 40.4587 140.8711 2 | 도와다호|十和田湖|Lake Towada|十和田湖 | 칼데라 호수 유람선 | Caldera lake cruise
P ao_hakkoda nature 40.6784 140.8453 2 | 핫코다 로프웨이 (수빙)|八甲田缆车|Hakkoda Ropeway|八甲田ロープウェー | 겨울 수빙 | Winter snow monsters
P ao_sukayu fun 40.6500 140.8501 1.5 | 스카유 온천 (천인탕)|酸汤温泉|Sukayu Onsen|酸ヶ湯温泉 | 큰 노송나무 혼욕탕 | Great cypress bath
Z ao_z3 | 히로사키 | Hirosaki
P ao_hirosaki palace 40.6079 140.4637 1.5 | 히로사키성·벚꽃|弘前城|Hirosaki Castle|弘前城 | 벚꽃 명소 성 | Cherry blossom castle
P ao_apple food 40.5900 140.4500 1 | 히로사키 사과 공원|弘前苹果公园|Hirosaki Apple Park|弘前りんご公園 | 사과 따기 체험 | Apple picking
P ao_neputa palace 40.6113 140.4697 0.75 | 쓰가루 번 네푸타 마을|津轻藩睡魔村|Tsugaru-han Neputa Village|津軽藩ねぷた村 | 부채형 등불 | Fan-shaped lantern floats
C shirahama jp 33.6780 135.3480 0 120 | 시라하마|白滨|Shirahama|白浜 | 하얀 모래 해변과 판다, 온천 | White beach, pandas and onsen
A SHM 33.6622 135.3644 15 | 난키 시라하마 공항|南纪白滨机场|Nanki-Shirahama Airport (SHM)|南紀白浜空港
A KIX 34.4347 135.2440 150 | 간사이 공항|关西机场|Kansai (KIX)|関西空港
S sh2_stay_beach 33.6800 135.3400 | 시라라하마 해변 주변|白良浜周边|Shirarahama Beach|白良浜周辺 | 해변 온천 호텔 | Beachfront onsen hotels
S sh2_stay_station 33.6650 135.3800 | 시라하마역 주변|白滨站|Shirahama Station|白浜駅周辺 | 기차 이용 | Train access
Z shm_z1 | 시라하마 | Shirahama
P shm_beach nature 33.6816 135.3447 1 | 시라라하마 해변|白良浜|Shirarahama Beach|白良浜 | 하얀 모래 해변 | White-sand beach
P shm_adventure fun 33.6659 135.3724 5 | 어드벤처 월드|冒险大世界|Adventure World|アドベンチャーワールド | 동물·사파리와 놀이기구 | Animals, safari and rides
P shm_sandanbeki nature 33.6640 135.3350 1 | 산단베키|三段壁|Sandanbeki Cliffs|三段壁 | 절벽 동굴 | Sea cliffs and cave
P shm_senjojiki nature 33.6720 135.3314 0.5 | 센조지키|千叠敷|Senjojiki|千畳敷 | 넓은 바위 해안 노을 | Rock terraces at sunset
P shm_engetsu nature 33.6900 135.3364 0.5 eve | 엔게쓰토|圆月岛|Engetsu Island|円月島 | 구멍 뚫린 섬 노을 | Holed island at sunset
P shm_sakinoyu fun 33.6720 135.3370 0.75 | 사키노유 온천|崎之汤|Sakinoyu Onsen|崎の湯 | 바다 앞 노천탕 | Seaside open-air bath
P shm_toretore food 33.6650 135.3650 1 | 도레토레 시장|捕捕市场|Toretore Ichiba|とれとれ市場 | 해산물 시장 | Seafood market
Z shm_z2 | 근교 (구마노) | Kumano
P shm_kumano palace 33.8404 135.7736 3 | 구마노 혼구 다이샤|熊野本宫大社|Kumano Hongu Taisha|熊野本宮大社 | 순례길 성지 · 세계유산 | Pilgrimage shrine, World Heritage
P shm_nachi nature 33.6753 135.8876 3 | 나치 폭포|那智瀑布|Nachi Falls|那智の滝 | 일본 최대 낙차 폭포 | Japan's tallest single-drop falls
P shm_kawayu fun 33.8130 135.7709 1.5 | 가와유 온천|川汤温泉|Kawayu Onsen|川湯温泉 | 강바닥 온천 | Riverbed hot spring
C huahin th 12.5684 99.9577 0 380 | 후아힌|华欣|Hua Hin|ホアヒン | 왕실 휴양지 해변과 야시장 | Royal beach resort and night markets
A BKK 13.6900 100.7501 180 | 방콕 수완나품 공항|曼谷素万那普机场|Bangkok Suvarnabhumi (BKK)|スワンナプーム空港
S hh_stay_center 12.5700 99.9580 | 후아힌 시내 (야시장)|华欣市区|Hua Hin centre|ホアヒン中心部 | 야시장·해변 걷기 | Walk to beach and night market
S hh_stay_khaotakiab 12.5300 99.9700 | 카오따끼얍|猴子山|Khao Takiab|カオタキアップ | 조용한 남쪽 해변 | Quiet south beach
Z hh_z1 | 시내 | Town
P hh_beach nature 12.5555 99.9639 1 | 후아힌 해변|华欣海滩|Hua Hin Beach|ホアヒン・ビーチ | 긴 해변 승마 | Long beach with ponies
P hh_station palace 12.5646 99.9552 0.25 | 후아힌 기차역|华欣火车站|Hua Hin Railway Station|ホアヒン駅 | 왕실 대기실 목조 역 | Wooden station with royal pavilion
P hh_nightmarket food 12.5710 99.9552 1.5 | 후아힌 야시장|华欣夜市|Hua Hin Night Market|ホアヒン夜市 | 해산물 야시장 | Seafood night market
P hh_cicada night 12.5344 99.9662 1.5 | 시카다 마켓|知了市场|Cicada Market|シカダ・マーケット | 주말 예술 야시장 | Weekend arts market
P hh_tamarind food 12.5333 99.9661 1 | 타마린드 마켓|罗望子市场|Tamarind Market|タマリンド・マーケット | 주말 먹거리 시장 | Weekend food market
P hh_maruekhathaiyawan palace 12.6979 99.9631 1.5 | 마르까타이야완 궁전|爱与希望之宫|Mrigadayavan Palace|マルカタイヤワン宮殿 | 해변 목조 궁전 | Seaside teak palace
Z hh_z2 | 남쪽·근교 | South & beyond
P hh_takiab palace 12.5180 99.9850 1 | 카오따끼얍 (원숭이 언덕)|猴子山|Khao Takiab Temple|カオタキアップ寺 | 원숭이 사원 언덕 | Hill temple with monkeys
P hh_vana fun 12.5600 99.9200 3 | 바나나바 워터정글|华纳纳华水上乐园|Vana Nava Water Jungle|ヴァナ・ナヴァ | 워터파크 | Water park
P hh_vineyard food 12.4000 99.8400 2 | 후아힌 힐스 빈야드|华欣山葡萄园|Hua Hin Hills Vineyard|ホアヒン・ヒルズ・ヴィンヤード | 포도밭 와이너리 | Vineyard winery
P hh_santorini fun 12.8307 99.9335 2 | 산토리니 파크|圣托里尼公园|Santorini Park Cha-am|サントリーニ・パーク | 그리스풍 테마파크 | Greek-themed park
P hh_kaengkrachan nature 12.8000 99.6200 6 | 깽끄라짠 국립공원|岗卡章国家公园|Kaeng Krachan National Park|ケーンクラチャン国立公園 | 정글 국립공원 · 세계유산 | Jungle park, World Heritage
P hh_samroiyot nature 12.1976 100.0114 5 | 프라야나콘 동굴|帕雅那空洞|Phraya Nakhon Cave|プラヤーナコーン洞窟 | 동굴 속 정자 | Pavilion inside a cave
C muine vn 10.9333 108.2833 0 330 | 무이네|美奈|Mui Ne|ムイネー | 붉은·흰 모래언덕과 카이트서핑 | Red and white dunes, kitesurfing
A SGN 10.8188 106.6520 240 | 호찌민 떤선녓 공항|胡志明新山一机场|Tan Son Nhat (SGN)|タンソンニャット空港
S mn_stay_beach 10.9450 108.2550 | 무이네 해변 리조트 거리|美奈海滩|Mui Ne beach strip|ムイネー・ビーチ | 해변 리조트 | Beach resorts
S mn_stay_phanthiet 10.9280 108.1020 | 판티엣 시내|潘切|Phan Thiet|ファンティエット | 시내 숙소 | City stays
Z mn_z1 | 무이네 해변 | Mui Ne beach
P mn_beach nature 10.9450 108.2550 1 | 무이네 해변|美奈海滩|Mui Ne Beach|ムイネー・ビーチ | 카이트서핑 해변 | Kitesurfing beach
P mn_kite fun 10.9500 108.2600 2 | 카이트서핑 강습|风筝冲浪|Kitesurfing Lessons|カイトサーフィン | 바람 좋은 해변 강습 | Lessons on a windy beach
P mn_seafood food 10.9480 108.2700 1 | 무이네 해산물 바비큐|美奈海鲜|Mui Ne Seafood BBQ|ムイネー海鮮BBQ | 해변 해산물 | Beachside seafood
P mn_fishingvillage nature 10.9410 108.2794 0.5 am | 무이네 어촌 (바구니배)|美奈渔村|Mui Ne Fishing Village|ムイネー漁村 | 아침 바구니배 풍경 | Morning basket boats
Z mn_z2 | 모래언덕·계곡 | Dunes & stream
P mn_reddune nature 10.9491 108.2954 1 eve | 붉은 모래언덕|红沙丘|Red Sand Dunes|レッドサンドデューン | 노을 모래언덕 | Sunset dunes
P mn_whitedune nature 11.0664 108.4292 2 am | 흰 모래언덕 (사막)|白沙丘|White Sand Dunes|ホワイトサンドデューン | 지프 일출 사막 | Jeep to sunrise dunes
P mn_fairy nature 10.9538 108.2577 1 | 요정의 시냇물|仙女溪|Fairy Stream|フェアリー・ストリーム | 맨발로 걷는 붉은 계곡 | Barefoot walk in a red canyon
P mn_lotus nature 11.0400 108.4100 0.5 | 연꽃 호수 (바우짱)|莲花湖|Bau Trang Lotus Lake|ロータス湖 | 사막 옆 연꽃 호수 | Lotus lake by the dunes
Z mn_z3 | 판티엣 | Phan Thiet
P mn_poshanu palace 10.9370 108.1520 0.5 | 포샤누 참 탑|波沙奴占塔|Po Shanu Cham Towers|ポーシャヌ遺跡 | 언덕 위 참파 탑 | Hilltop Cham towers
P mn_waterTower palace 10.9288 108.1002 0.25 | 판티엣 급수탑|潘切水塔|Phan Thiet Water Tower|ファンティエット給水塔 | 도시 상징 탑 | City landmark
P mn_fishsauce food 10.9300 108.1500 1 | 느억맘 마을 (어장)|鱼露村|Fish Sauce Village|魚醤の村 | 전통 어장 견학 | Traditional fish-sauce making
C harbin cn 45.8038 126.5350 1 150 | 하얼빈|哈尔滨|Harbin|ハルビン | 빙설제와 러시아풍 거리 | Ice festival and Russian-style streets
A HRB 45.6234 126.2503 50 | 하얼빈 타이핑 공항|哈尔滨太平机场|Harbin Taiping (HRB)|ハルビン太平空港
S hb_stay_central 45.7750 126.6200 | 중앙대가|中央大街|Central Street|中央大街 | 러시아풍 보행가 | Russian-style pedestrian street
S hb_stay_station 45.7590 126.6340 | 하얼빈역 주변|哈尔滨站周边|Harbin Station|ハルビン駅周辺 | 기차 이용 | Train access
Z hb_z1 | 다오리 | Daoli
P hb_central shop 45.7727 126.6128 1.5 | 중앙대가|中央大街|Central Street|中央大街 | 돌길 러시아풍 거리 | Cobbled Russian-style street
P hb_sophia palace 45.7682 126.6213 0.75 | 성 소피아 성당|圣索菲亚教堂|Saint Sophia Cathedral|聖ソフィア大聖堂 | 녹색 돔 정교회 | Green-domed Orthodox church
P hb_floodcontrol nature 45.7787 126.6113 0.5 | 방홍기념탑|防洪纪念塔|Flood Control Monument|防洪記念塔 | 쑹화강 기념탑 | Songhua riverside monument
P hb_icecream food 45.7750 126.6190 0.25 | 마디얼 아이스크림|马迭尔冰棍|Modern Ice Pops|マディエル・アイス | 겨울에도 먹는 명물 아이스 | Famous ice pops, even in winter
P hb_guobaorou food 45.7700 126.6200 0.75 | 꿔바로우·하얼빈 소시지|锅包肉红肠|Guobaorou & Red Sausage|鍋包肉 | 동북 명물 | Northeastern classics
P hb_ahnjunggeun palace 45.7590 126.6330 1 | 안중근 의사 기념관|安重根义士纪念馆|An Jung-geun Memorial Hall|安重根記念館 | 하얼빈역 의거 현장 | Site of An Jung-geun's 1909 act
Z hb_z2 | 쑹화강 북쪽 | North of the Songhua
P hb_icesnow fun 45.7753 126.5564 3 eve | 하얼빈 빙설대세계 (겨울)|冰雪大世界|Harbin Ice and Snow World|氷雪大世界 | 12~2월 얼음 도시 · 날짜 확인 | Ice city Dec–Feb; check dates
P hb_sunisland nature 45.7949 126.6080 2 | 태양도 공원 (설조 박람회)|太阳岛|Sun Island|太陽島 | 겨울 눈 조각 | Winter snow sculptures
P hb_siberian nature 45.8150 126.5968 2 | 동북 호랑이 공원|东北虎林园|Siberian Tiger Park|シベリアトラ公園 | 시베리아 호랑이 사파리 | Siberian tiger safari
P hb_cableway fun 45.77913 126.60069 0.5 | 쑹화강 케이블카|松花江索道|Songhua River Cableway|松花江ロープウェイ | 강 건너는 케이블카 | Cable car over the river
Z hb_z3 | 시내 동부 | East city
P hb_jile palace 45.7756 126.6590 0.75 | 극락사|极乐寺|Jile Temple|極楽寺 | 대형 불교 사원 | Large Buddhist temple
P hb_unit731 palace 45.6070 126.6332 2 | 731부대 죄증 진열관|侵华日军第七三一部队罪证陈列馆|Unit 731 Museum|731部隊罪証陳列館 | 전쟁 범죄 기록관 | War crimes museum
P hb_tower nature 45.7461 126.6742 1 | 룽타 (헤이룽장 방송탑)|龙塔|Dragon Tower|龍塔 | 전망 타워 | Observation tower
C kunming cn 25.0389 102.7183 1 290 | 쿤밍|昆明|Kunming|昆明 | 사계절 봄 도시와 석림 | City of eternal spring and the Stone Forest
A KMG 25.1019 102.9292 40 | 쿤밍 창수이 공항|昆明长水机场|Kunming Changshui (KMG)|昆明長水空港
S km2_stay_center 25.0400 102.7100 | 진비광장 주변|金碧广场|Jinbi Square|金碧広場 | 시내 중심 | City centre
S km2_stay_cuihu 25.0500 102.7050 | 취후 공원 주변|翠湖周边|Green Lake|翠湖周辺 | 호숫가 숙소 | Lakeside stays
Z kmg_z1 | 시내 | City
P kmg_cuihu nature 25.0515 102.7025 1 | 취후 공원|翠湖公园|Green Lake Park|翠湖公園 | 겨울 붉은부리갈매기 | Winter black-headed gulls
P kmg_jinbi palace 25.0350 102.7100 0.5 | 진마비지 패방|金马碧鸡坊|Jinma Biji Archways|金馬碧鶏坊 | 시내 상징 패방 | Landmark archways
P kmg_noodle food 25.0445 102.6943 0.75 | 과교미선|过桥米线|Crossing-the-Bridge Noodles|過橋米線 | 윈난 쌀국수 | Yunnan rice noodles
P kmg_flower shop 24.9056 102.7865 1 | 더우난 꽃시장|斗南花市|Dounan Flower Market|斗南花市 | 아시아 최대 꽃시장 | Asia's largest flower market
P kmg_yuantong palace 25.0544 102.7105 0.75 | 원통사|圆通寺|Yuantong Temple|円通寺 | 도심 옛 사원 | Ancient downtown temple
P kmg_mushroom food 25.0400 102.7200 1 | 윈난 야생버섯 전골|云南野生菌火锅|Yunnan Wild Mushroom Hot Pot|雲南キノコ鍋 | 여름 버섯 요리 | Summer mushroom dishes
Z kmg_z2 | 뎬츠·서산 | Dian Lake & Western Hills
P kmg_dianchi nature 24.9500 102.6500 1.5 | 뎬츠 호수|滇池|Dian Lake|滇池 | 큰 고원 호수 | Large plateau lake
P kmg_xishan nature 24.9600 102.6300 2 | 시산 용문|西山龙门|Western Hills Dragon Gate|西山龍門 | 절벽 길 호수 전망 | Cliff path over the lake
P kmg_haigeng nature 24.9759 102.6495 0.75 | 하이겅 대제 (갈매기)|海埂大坝|Haigeng Dam|海埂大堤 | 겨울 갈매기 산책 | Winter gull promenade
P kmg_ethnic palace 24.9692 102.6581 2 | 윈난 민족촌|云南民族村|Yunnan Nationalities Village|雲南民族村 | 소수민족 문화 마을 | Ethnic minority villages
Z kmg_z3 | 근교 | Beyond
P kmg_stoneforest nature 24.8157 103.3246 4 | 석림|石林|Stone Forest|石林 | 돌기둥 숲 · 세계유산 | Karst pillar forest, World Heritage
P kmg_jiuxiang nature 25.0700 103.3900 3 | 주샹 동굴|九乡溶洞|Jiuxiang Caves|九郷洞窟 | 거대 석회 동굴 | Huge limestone caves
P kmg_dongchuan nature 25.9371 103.0789 8 | 둥촨 홍토지|东川红土地|Dongchuan Red Land|東川紅土地 | 붉은 흙 들판 · 당일 | Red-earth fields day trip
C tokushima jp 34.0703 134.5548 0 110 | 도쿠시마|德岛|Tokushima|徳島 | 아와오도리와 나루토 소용돌이 | Awa Odori dance and Naruto whirlpools
A KIX 34.4320 135.2304 100 | 간사이 공항|关西机场|Kansai (KIX)|関西空港
S tks_stay_station 34.0740 134.5510 | 도쿠시마역 주변|德岛站周边|Tokushima Station|徳島駅周辺 | 시내 중심 | City centre
S tks_stay_naruto 34.1800 134.6100 | 나루토|鸣门|Naruto|鳴門 | 소용돌이 바다 쪽 | Near the whirlpools
Z tks_z1 | 시내 | City
P tks_bizan nature 34.0688 134.5415 1.5 eve | 비잔 산 로프웨이|眉山缆车|Mt. Bizan Ropeway|眉山ロープウェイ | 시내 전망과 야경 | City view and night view
P tks_awaodori fun 34.0697 134.5430 1 o=9-17 | 아와오도리 회관|阿波舞会馆|Awa Odori Kaikan|阿波おどり会館 | 매일 아와오도리 공연 | Daily Awa Odori performances
P tks_shinmachi nature 34.0710 134.5480 0.75 | 신마치가와 수변공원|新町川水际公园|Shinmachi River Park|新町川水際公園 | 강변 산책과 유람선 | Riverside walk and boat rides
P tks_ramen food 34.0730 134.5520 0.75 | 도쿠시마 라멘|德岛拉面|Tokushima Ramen|徳島ラーメン | 날달걀을 올린 진한 라멘 | Rich ramen topped with raw egg
P tks_castle palace 34.0750 134.5550 1 o=9-17 | 도쿠시마 중앙공원 (성터)|德岛中央公园|Tokushima Castle Park|徳島中央公園 | 성터 돌담 공원 | Castle-ruin park with stone walls
Z tks_z2 | 나루토 | Naruto
P tks_uzushio nature 34.2380 134.6520 1.5 | 나루토 소용돌이 관조선|鸣门漩涡观潮船|Naruto Whirlpool Boats|鳴門の渦潮観潮船 | 배로 보는 소용돌이 | Whirlpools seen by boat
P tks_uzunomichi nature 34.2370 134.6470 1 o=9-17 | 우즈노미치|涡之道|Uzu-no-Michi|渦の道 | 다리 아래 유리 바닥 산책로 | Glass-floor walkway under the bridge
P tks_otsuka palace 34.2326 134.6375 3 o=9.5-17 x=1 | 오쓰카 국제미술관|大塚国际美术馆|Otsuka Museum of Art|大塚国際美術館 | 명화 도판 복제 미술관 | Museum of ceramic masterpiece replicas
P tks_ryozenji palace 34.1610 134.5030 0.75 | 료젠지 (시코쿠 1번 절)|灵山寺|Ryozenji Temple|霊山寺 | 시코쿠 순례 첫 번째 절 | First temple of the Shikoku pilgrimage
P tks_naruto_food food 34.2320 134.6400 0.75 | 나루토 도미·와카메|鸣门鲷鱼·裙带菜|Naruto Sea Bream & Wakame|鳴門鯛・わかめ | 바다 해산물 | Local seafood
Z tks_z3 | 근교 | Beyond
P tks_iya nature 33.8760 133.8340 2 | 이야 덩굴다리|祖谷葛藤桥|Iya Kazurabashi|祖谷のかずら橋 | 덩굴로 엮은 다리 | Bridge woven from vines
P tks_oboke nature 33.8580 133.7680 1.5 | 오보케 협곡 유람선|大步危峡游船|Oboke Gorge Boat|大歩危峡観光遊覧船 | 바위 협곡 뱃놀이 | Boat ride through a rocky gorge
P tks_udatsu palace 34.0670 134.1660 1 | 우다쓰 거리|宇陀津街道|Udatsu Townscape|うだつの町並み | 옛 상가 거리 | Old merchant street
C kochi jp 33.5597 133.5311 0 140 | 고치|高知|Kochi|高知 | 가쓰오 다타키와 사카모토 료마 | Seared bonito and Sakamoto Ryoma
A KCZ 33.5461 133.6694 30 | 고치 료마 공항|高知龙马机场|Kochi Ryoma (KCZ)|高知龍馬空港
A KIX 34.4320 135.2304 100 | 간사이 공항|关西机场|Kansai (KIX)|関西空港
S kcz_stay_harimaya 33.5600 133.5420 | 하리마야바시 주변|播磨屋桥周边|Harimayabashi|はりまや橋周辺 | 시내 중심 | City centre
S kcz_stay_station 33.5670 133.5430 | 고치역 주변|高知站周边|Kochi Station|高知駅周辺 | 역 주변 | Near the station
Z kcz_z1 | 시내 | City
P kcz_castle palace 33.5607 133.5314 1 o=9-17 | 고치성|高知城|Kochi Castle|高知城 | 원래 천수각이 남은 성 | Castle with an original keep
P kcz_hirome food 33.5612 133.5367 1 o=10-23 | 히로메 시장|弘人市场|Hirome Market|ひろめ市場 | 가쓰오 다타키 먹는 시장 | Market for seared bonito dinner
P kcz_sundaymarket shop 33.5615 133.5376 1 am | 일요시|周日市集|Sunday Market|日曜市 | 성 앞 300년 일요 노천시장 | Centuries-old Sunday street market
P kcz_harimaya palace 33.5605 133.5428 0.25 | 하리마야바시|播磨屋桥|Harimaya Bridge|はりまや橋 | 시내 작은 빨간 다리 | Small red bridge downtown
P kcz_katsuo food 33.5600 133.5400 0.75 | 가쓰오 다타키|鲣鱼半敲烧|Katsuo Tataki|鰹のたたき | 짚불에 그을린 가다랑어 | Bonito seared over straw fire
Z kcz_z2 | 가쓰라하마·고다이산 | Katsurahama & Godaisan
P kcz_katsurahama nature 33.4970 133.5750 1 | 가쓰라하마|桂滨|Katsurahama Beach|桂浜 | 료마 동상이 있는 해변 | Beach with the Ryoma statue
P kcz_ryoma palace 33.4964 133.5719 1 o=9-17 | 고치현립 사카모토 료마 기념관|坂本龙马纪念馆|Sakamoto Ryoma Memorial Museum|坂本龍馬記念館 | 료마 생애 전시 | Exhibits on Ryoma's life
P kcz_godaisan nature 33.5468 133.5740 1 | 고다이산 전망대|五台山展望台|Mt. Godai Observatory|五台山展望台 | 시내와 바다 전망 | View over city and sea
P kcz_chikurinji palace 33.5460 133.5780 0.75 | 지쿠린지|竹林寺|Chikurinji Temple|竹林寺 | 시코쿠 31번 절 | Temple 31 of the pilgrimage
P kcz_makino nature 33.5450 133.5770 1.5 o=9-17 | 마키노 식물원|牧野植物园|Makino Botanical Garden|牧野植物園 | 산 위 큰 식물원 | Large hillside botanical garden
Z kcz_z3 | 근교 | Beyond
P kcz_niyodo nature 33.5300 133.1800 2 | 니요도강|仁淀川|Niyodo River|仁淀川 | 맑은 푸른 강 | Exceptionally clear blue river
P kcz_ryugado nature 33.6050 133.7470 1.5 o=8.5-16.5 | 류가도 동굴|龙河洞|Ryugado Cave|龍河洞 | 석회 동굴 | Limestone cave
P kcz_shimanto nature 32.9900 132.9300 3 | 시만토강 침하교|四万十川沉下桥|Shimanto River|四万十川 | 난간 없는 다리와 맑은 강 | Clear river with railless bridges
C matsumoto jp 36.2380 137.9720 0 190 | 마쓰모토|松本|Matsumoto|松本 | 검은 국보 성과 북알프스 | Black national-treasure castle and the Northern Alps
A NRT 35.7720 140.3929 190 | 나리타 공항|成田机场|Narita (NRT)|成田空港
A NGO 34.8584 136.8054 150 | 주부 공항|中部机场|Chubu (NGO)|中部空港
S mtm_stay_station 36.2310 137.9640 | 마쓰모토역 주변|松本站周边|Matsumoto Station|松本駅周辺 | 시내 중심 | City centre
S mtm_stay_asama 36.2500 138.0050 | 아사마 온천|浅间温泉|Asama Onsen|浅間温泉 | 온천 숙소 | Onsen inns
Z mtm_z1 | 시내 | City
P mtm_castle palace 36.2386 137.9688 1.5 o=8.5-17 | 마쓰모토성|松本城|Matsumoto Castle|松本城 | 검은 국보 천수각 | Black national-treasure keep
P mtm_nawate shop 36.2340 137.9700 0.75 | 나와테 거리|绳手通|Nawate Street|縄手通り | 개구리 장식의 강변 상점가 | Riverside lane of frog-themed shops
P mtm_nakamachi shop 36.2320 137.9710 1 | 나카마치 거리|中町通|Nakamachi Street|中町通り | 흰 벽 창고 거리 | Street of white-walled storehouses
P mtm_kaichi palace 36.2430 137.9682 1 o=9-17 | 구 가이치 학교|旧开智学校|Former Kaichi School|旧開智学校 | 국보 서양식 옛 학교 | National-treasure Western-style school
P mtm_soba food 36.2330 137.9690 0.75 | 신슈 소바|信州荞麦面|Shinshu Soba|信州そば | 나가노 메밀국수 | Nagano buckwheat noodles
P mtm_ukiyoe palace 36.2319 137.9346 1 o=10-17 | 일본 우키요에 박물관|日本浮世绘博物馆|Japan Ukiyo-e Museum|日本浮世絵博物館 | 우키요에 판화 소장 | Woodblock print collection
Z mtm_z2 | 아즈미노 | Azumino
P mtm_daio nature 36.3388 137.9091 1.5 o=9-16 | 다이오 와사비 농장|大王山葵农场|Daio Wasabi Farm|大王わさび農場 | 맑은 물 와사비 밭 | Wasabi fields in spring water
P mtm_azumino nature 36.3040 137.9060 1 | 아즈미노 들판|安昙野|Azumino Countryside|安曇野 | 알프스 바라보는 들판 | Fields facing the Alps
Z mtm_z3 | 근교 | Beyond
P mtm_kamikochi nature 36.2462 137.6355 4 | 가미코치|上高地|Kamikochi|上高地 | 갓파바시와 알프스 계곡 · 봄~가을 | Alpine valley and Kappa Bridge, Apr–Nov
P mtm_utsukushigahara nature 36.2307 138.1403 2 | 우쓰쿠시가하라 고원|美之原高原|Utsukushigahara Plateau|美ヶ原高原 | 고원 목장 전망 | High plateau with pasture views
P mtm_narai palace 35.9670 137.8130 2 | 나라이주쿠|奈良井宿|Narai-juku|奈良井宿 | 에도 시대 역참 마을 | Edo-period post town
P mtm_alpine nature 36.5680 137.5373 6 | 다테야마 구로베 알펜루트|立山黑部阿尔卑斯山脉路线|Tateyama Kurobe Alpine Route|立山黒部アルペンルート | 설벽 산악 루트 · 봄~가을 | Mountain route with snow walls, Apr–Nov
C okayama jp 34.6551 133.9195 0 80 | 오카야마|冈山|Okayama|岡山 | 고라쿠엔 정원과 구라시키 미관지구 | Korakuen Garden and Kurashiki canal town
A OKJ 34.7569 133.8553 30 | 오카야마 공항|冈山机场|Okayama (OKJ)|岡山空港
S okj_stay_station 34.6660 133.9180 | 오카야마역 주변|冈山站周边|Okayama Station|岡山駅周辺 | 시내 중심 | City centre
S okj_stay_kurashiki 34.5960 133.7700 | 구라시키역 주변|仓敷站周边|Kurashiki Station|倉敷駅周辺 | 미관지구 가까이 | Near the canal district
Z okj_z1 | 오카야마 시내 | Okayama City
P okj_korakuen nature 34.6670 133.9350 1.5 o=8-17 | 고라쿠엔|后乐园|Korakuen Garden|後楽園 | 일본 3대 정원 | One of Japan's three great gardens
P okj_castle palace 34.6650 133.9360 1 | 오카야마성|冈山城|Okayama Castle|岡山城 | 검은 외벽의 까마귀성 | Black 'Crow Castle'
P okj_momotaro food 34.6660 133.9190 0.75 | 오카야마 과일 파르페|冈山水果芭菲|Okayama Fruit Parfait|岡山フルーツパフェ | 복숭아·포도 고장 디저트 | Desserts of a peach and grape region
P okj_kibitsu palace 34.6707 133.8508 1 | 기비쓰 신사|吉备津神社|Kibitsu Shrine|吉備津神社 | 긴 회랑의 신사 | Shrine with a long covered corridor
P okj_barazushi food 34.6650 133.9200 0.75 | 바라즈시|散寿司|Barazushi|ばら寿司 | 해산물 올린 지역 초밥 | Local scattered sushi with seafood
Z okj_z2 | 구라시키 | Kurashiki
P okj_bikan palace 34.5960 133.7720 1.5 | 구라시키 미관지구|仓敷美观地区|Kurashiki Bikan District|倉敷美観地区 | 버드나무 운하와 흰 창고 | Willow-lined canal and white storehouses
P okj_ohara palace 34.5962 133.7710 1.5 o=9-15 x=1 | 오하라 미술관|大原美术馆|Ohara Museum of Art|大原美術館 | 일본 첫 서양미술 사립 미술관 | Japan's first private Western art museum
P okj_ivy shop 34.5950 133.7740 0.75 | 구라시키 아이비 스퀘어|仓敷常春藤广场|Kurashiki Ivy Square|倉敷アイビースクエア | 담쟁이 붉은 벽돌 방적공장 | Ivy-covered red-brick mill
P okj_denim shop 34.4686 133.8031 1.5 | 고지마 진스 스트리트|儿岛牛仔街|Kojima Jeans Street|児島ジーンズストリート | 국산 청바지 거리 | Street of Japanese denim shops
P okj_boat fun 34.5960 133.7715 0.5 | 구라시키강 뱃놀이|仓敷川游船|Kurashiki River Cruise|くらしき川舟流し | 운하 작은 배 | Small boats on the canal
Z okj_z3 | 근교 | Beyond
P okj_washuzan nature 34.4355 133.8125 1 | 와슈잔 전망대|鹫羽山|Washuzan Hill|鷲羽山 | 세토 대교와 섬 전망 | Views of the Seto Bridge and islands
P okj_bizen shop 34.7350 134.1890 1.5 | 비젠 도자기 마을|备前烧之乡|Imbe Bizen Pottery Village|伊部 備前焼の里 | 유약 없는 도자기 | Unglazed pottery town
P okj_fukiya palace 34.8596 133.4711 2 | 후키야 마을|吹屋故乡村|Fukiya Village|吹屋ふるさと村 | 붉은 벵갈라 옛 마을 | Old village of red-ochre houses
C toyama jp 36.6953 137.2113 0 120 | 도야마|富山|Toyama|富山 | 알프스를 바라보는 항구 도시 | Port city facing the Alps
A TOY 36.6483 137.1875 25 | 도야마 공항|富山机场|Toyama (TOY)|富山空港
S toy_stay_station 36.7010 137.2130 | 도야마역 주변|富山站周边|Toyama Station|富山駅周辺 | 시내 중심 | City centre
S toy_stay_kanal 36.7060 137.2150 | 간스이 공원 주변|环水公园周边|Kansui Park|環水公園周辺 | 운하 공원 쪽 | By the canal park
Z toy_z1 | 시내 | City
P toy_kansui nature 36.7097 137.2123 1 | 후간 운하 간스이 공원|富岩运河环水公园|Fugan Canal Kansui Park|富岩運河環水公園 | 운하 공원과 전망 다리 | Canal park with a viewing bridge
P toy_glass palace 36.6900 137.2140 1 o=9.5-18 | 도야마 유리 미술관|富山玻璃美术馆|Toyama Glass Art Museum|富山市ガラス美術館 | 나무 결 건물 유리 예술 | Glass art in a timber-lined building
P toy_castle palace 36.6930 137.2100 0.75 | 도야마성 공원|富山城址公园|Toyama Castle Park|富山城址公園 | 시내 성터 공원 | Castle-ruin park downtown
P toy_sushi food 36.7010 137.2120 0.75 | 도야마만 초밥|富山湾寿司|Toyama Bay Sushi|富山湾鮨 | 흰새우·방어 초밥 | White shrimp and yellowtail sushi
P toy_blackramen food 36.6950 137.2150 0.75 | 도야마 블랙 라멘|富山黑拉面|Toyama Black Ramen|富山ブラック | 검은 간장 국물 라멘 | Ramen in a dark soy broth
P toy_iwase palace 36.7590 137.2280 1 | 이와세 옛 거리|岩濑街区|Iwase District|岩瀬の町並み | 옛 회선 도매상 거리 | Old shipping-merchant street
Z toy_z2 | 다카오카·히미 | Takaoka & Himi
P toy_zuiryuji palace 36.7350 137.0080 1 o=9-16 | 즈이류지|瑞龙寺|Zuiryuji Temple|瑞龍寺 | 국보 선종 사찰 | National-treasure Zen temple
P toy_amaharashi nature 36.8280 137.0187 0.75 | 아마하라시 해안|雨晴海岸|Amaharashi Coast|雨晴海岸 | 바다 너머 다테야마 연봉 | Tateyama range seen across the sea
P toy_himi food 36.8560 136.9870 1 | 히미 어항 시장|冰见渔港场外市场|Himi Fishing Port Market|氷見漁港場外市場 | 겨울 방어 고장 | Hometown of winter yellowtail
Z toy_z3 | 근교 | Beyond
P toy_unazuki nature 36.8150 137.5820 3 | 구로베 협곡 도롯코 열차|黑部峡谷小火车|Kurobe Gorge Railway|黒部峡谷トロッコ電車 | 협곡 관광 열차 · 봄~가을 | Gorge sightseeing train, spring–autumn
P toy_shomyo nature 36.5754 137.5235 1.5 | 쇼묘 폭포|称名瀑布|Shomyo Falls|称名滝 | 일본에서 가장 높은 폭포 | Japan's tallest waterfall
P toy_gokayama2 palace 36.4250 136.9330 2 | 아이노쿠라 합장촌|相仓合掌村|Ainokura Village|相倉合掌造り集落 | 세계유산 초가 마을 | World Heritage thatched village
C niigata jp 37.9162 139.0364 0 130 | 니가타|新潟|Niigata|新潟 | 쌀과 사케, 사도섬 | Rice, sake and Sado Island
A KIJ 37.9559 139.1206 20 | 니가타 공항|新潟机场|Niigata (KIJ)|新潟空港
S kij_stay_station 37.9120 139.0610 | 니가타역 주변|新潟站周边|Niigata Station|新潟駅周辺 | 시내 중심 | City centre
S kij_stay_furumachi 37.9230 139.0450 | 후루마치|古町|Furumachi|古町 | 옛 번화가 | Old downtown
Z kij_z1 | 시내 | City
P kij_ponshukan food 37.9125 139.0600 1 | 폰슈칸 사케 시음|ぽんしゅ馆日本酒体验|Ponshukan Sake Tasting|ぽんしゅ館 | 역 안 니가타 사케 시음 | Niigata sake tasting in the station
P kij_bandai nature 37.9196 139.0531 0.5 | 반다이 다리|万代桥|Bandai Bridge|萬代橋 | 시나노강 돌다리 | Stone bridge over the Shinano River
P kij_toki palace 37.9300 139.0590 1 | 도키메세 전망실|朱鹭展望室|Toki Messe Observatory|朱鷺メッセ展望室 | 무료 31층 전망 | Free 31st-floor observatory
P kij_pier food 37.9231 139.0612 1 o=9-19 | 피아 반다이|万代岛市场|Pia Bandai|ピアBandai | 해산물 시장과 식당 | Seafood market and eateries
P kij_hegisoba food 37.9230 139.0450 0.75 | 헤기 소바|片木荞麦面|Hegi Soba|へぎそば | 해초 넣은 메밀국수 | Buckwheat noodles with seaweed
P kij_hakusan palace 37.9180 139.0380 0.75 | 하쿠산 신사|白山神社|Hakusan Shrine|白山神社 | 시내 수호 신사 | City guardian shrine
Z kij_z2 | 사도섬 | Sado Island
P kij_sado_gold palace 38.0400 138.2550 2 | 사도 긴잔|佐渡金山|Sado Gold Mine|佐渡金山 | 옛 금광 갱도 · 세계유산 | Old gold mine tunnels, World Heritage
P kij_tarai fun 37.8147 138.2796 0.75 | 다라이 부네|木盆船|Tub Boats at Ogi|たらい舟 | 나무 통 배 타기 | Ride in a round wooden tub boat
P kij_senkaku nature 38.1400 138.3500 1 | 센카쿠만|尖阁湾|Senkaku Bay|尖閣湾 | 해안 절벽 유람선 | Coastal cliffs by boat
Z kij_z3 | 근교 | Beyond
P kij_yahiko palace 37.7060 138.8270 1.5 | 야히코 신사|弥彦神社|Yahiko Shrine|彌彦神社 | 산 아래 큰 신사 | Large shrine at the mountain's foot
P kij_echigo nature 37.0700 138.7800 3 | 에치고 쓰마리 대지 예술제 작품|越后妻有大地艺术祭|Echigo-Tsumari Art Field|越後妻有 大地の芸術祭 | 산골 마을 야외 미술 | Outdoor art across mountain villages
P kij_kiyotsu nature 36.9694 138.7497 1.5 | 기요쓰쿄 터널|清津峡隧道|Kiyotsu Gorge Tunnel|清津峡渓谷トンネル | 협곡 비치는 터널 전망 | Tunnel with a mirrored gorge view
C ise jp 34.4880 136.7090 0 150 | 이세|伊势|Ise|伊勢 | 이세 신궁과 해녀의 바다 | Ise Grand Shrine and the ama divers' coast
A NGO 34.8584 136.8054 100 | 주부 공항|中部机场|Chubu (NGO)|中部空港
A KIX 34.4320 135.2304 130 | 간사이 공항|关西机场|Kansai (KIX)|関西空港
S ise_stay_station 34.4930 136.7090 | 이세시역 주변|伊势市站周边|Iseshi Station|伊勢市駅周辺 | 외궁 가까이 | Near the Outer Shrine
S ise_stay_toba 34.4860 136.8430 | 도바|鸟羽|Toba|鳥羽 | 바닷가 온천 숙소 | Seaside onsen inns
Z ise_z1 | 이세 신궁 | Ise Jingu
P ise_naiku palace 34.4597 136.7221 1.5 am | 이세 신궁 내궁|伊势神宫内宫|Ise Jingu Naiku|伊勢神宮 内宮 | 일본에서 가장 중요한 신사 | Japan's most sacred shrine
P ise_geku palace 34.4870 136.7030 1 | 이세 신궁 외궁|伊势神宫外宫|Ise Jingu Geku|伊勢神宮 外宮 | 먼저 참배하는 외궁 | Outer Shrine, visited first
P ise_oharai shop 34.4600 136.7240 1 | 오하라이 마치|御祓町|Oharai-machi|おはらい町 | 내궁 앞 옛 거리 | Old street before the Inner Shrine
P ise_okage shop 34.4620 136.7250 1 o=9.5-17 | 오카게 요코초|托福横丁|Okage Yokocho|おかげ横丁 | 에도풍 먹거리 골목 | Edo-style food lane
P ise_udon food 34.4610 136.7240 0.5 | 이세 우동|伊势乌冬|Ise Udon|伊勢うどん | 굵고 부드러운 면 | Thick soft noodles in dark sauce
P ise_akafuku food 34.4615 136.7245 0.5 | 아카후쿠 떡|赤福饼|Akafuku Mochi|赤福餅 | 팥 앙금 떡 명물 | Famous red-bean mochi
Z ise_z2 | 후타미·도바 | Futami & Toba
P ise_meotoiwa nature 34.5090 136.7880 0.75 | 메오토이와|夫妇岩|Meoto Iwa (Wedded Rocks)|夫婦岩 | 줄로 묶은 부부 바위 | Two sea rocks joined by a rope
P ise_toba_aquarium fun 34.4810 136.8460 2 o=9.5-17 | 도바 수족관|鸟羽水族馆|Toba Aquarium|鳥羽水族館 | 큰 수족관 | Large aquarium
P ise_mikimoto palace 34.4820 136.8470 1.5 | 미키모토 진주섬|御木本珍珠岛|Mikimoto Pearl Island|ミキモト真珠島 | 진주 역사와 해녀 시연 | Pearl history and ama diver demos
P ise_ama food 34.4100 136.8700 1 | 해녀 오두막 해산물|海女小屋|Ama Hut Seafood|海女小屋 | 해녀가 굽는 해산물 | Seafood grilled by ama divers
Z ise_z3 | 근교 | Beyond
P ise_yokoyama nature 34.3319 136.7990 1 | 요코야마 전망대|横山展望台|Yokoyama Observatory|横山展望台 | 아고만 섬 풍경 | View over Ago Bay islands
P ise_parque fun 34.3605 136.8451 5 | 시마 스페인 마을|志摩西班牙村|Shima Spain Village|志摩スペイン村 | 스페인 테마파크 | Spanish theme park
P ise_matsusaka food 34.5780 136.5270 1 | 마쓰사카 소고기|松阪牛|Matsusaka Beef|松阪牛 | 일본 3대 와규 | One of Japan's top wagyu
C yilan tw 24.7570 121.7530 0 150 | 이란|宜兰|Yilan|宜蘭 | 온천과 바다, 타이베이 근교 | Hot springs and coast near Taipei
A TPE 25.0797 121.2342 120 | 타오위안 공항|桃园机场|Taoyuan (TPE)|桃園空港
S yl_stay_jiaoxi 24.8270 121.7730 | 자오시 온천|礁溪温泉|Jiaoxi Hot Springs|礁渓温泉 | 온천 숙소 | Onsen hotels
S yl_stay_luodong 24.6770 121.7730 | 뤄둥|罗东|Luodong|羅東 | 야시장 가까이 | Near the night market
Z yl_z1 | 자오시 | Jiaoxi
P yl_jiaoxi_park nature 24.8289 121.7736 1.5 | 자오시 온천공원|礁溪温泉公园|Jiaoxi Hot Spring Park|礁渓温泉公園 | 족욕과 공공 온천 | Foot baths and public baths
P yl_wufengqi nature 24.8337 121.7467 1.5 | 우펑치 폭포|五峰旗瀑布|Wufengqi Waterfall|五峰旗滝 | 3단 폭포 산책 | Three-tier waterfall walk
P yl_tangweigou nature 24.8270 121.7710 0.75 | 탕웨이거우 온천|汤围沟温泉公园|Tangweigou Hot Spring Park|湯圍溝公園 | 닥터피시 족욕 | Fish-nibble foot baths
Z yl_z2 | 이란·뤄둥 | Yilan & Luodong
P yl_luodong_night food 24.6780 121.7700 1.5 night | 뤄둥 야시장|罗东夜市|Luodong Night Market|羅東夜市 | 이란 대표 야시장 | Yilan's main night market
P yl_jimmy palace 24.7540 121.7580 0.5 | 지미 광장 (이란역)|几米广场|Jimmy Square|幾米広場 | 그림책 작가 조형물 | Picture-book sculptures by the station
P yl_ntcc palace 24.6870 121.8240 2 | 국립전통예술센터|国立传统艺术中心|National Center for Traditional Arts|国立伝統芸術センター | 전통 공예 거리 | Traditional craft streets
P yl_luodong_forest nature 24.6841 121.7714 1 | 뤄둥 임업문화원구|罗东林业文化园区|Luodong Forestry Culture Park|羅東林業文化園区 | 옛 목재 저수지 산책 | Old timber pond walk
P yl_scallion food 24.6520 121.6200 1 | 싼싱 파 마을|三星葱|Sanxing Scallions|三星ネギ | 파 기름떡 명물 | Famous scallion pancakes
Z yl_z3 | 해안·근교 | Coast & Beyond
P yl_turtle nature 24.8430 121.9500 3 | 구이산섬|龟山岛|Guishan Island|亀山島 | 배로 가는 거북섬과 고래 관찰 | Turtle Island by boat, whale watching
P yl_wai_ao nature 24.8779 121.8430 1 | 와이아오 해변|外澳海滩|Wai'ao Beach|外澳ビーチ | 서핑 해변 | Surf beach
P yl_nanfangao food 24.5856 121.8687 1.5 | 난팡아오 어항|南方澳渔港|Nanfang'ao Fishing Port|南方澳漁港 | 해산물 항구 | Seafood fishing port
P yl_taipingshan nature 24.4977 121.5350 5 | 타이핑산 숲|太平山|Taipingshan|太平山 | 안개 숲 산책 · 당일 | Misty forest walks, day trip
C kenting tw 21.9480 120.7800 0 180 | 컨딩|垦丁|Kenting|墾丁 | 대만 최남단 해변 국립공원 | Taiwan's southern-tip beach national park
A KHH 22.5771 120.3500 120 | 가오슝 공항|高雄机场|Kaohsiung (KHH)|高雄空港
S kt_stay_street 21.9450 120.7950 | 컨딩 거리|垦丁大街|Kenting Street|墾丁大街 | 야시장 거리 | Night-market strip
S kt_stay_nanwan 21.9600 120.7600 | 난완|南湾|Nanwan|南湾 | 해변 숙소 | Beach stays
Z kt_z1 | 컨딩 거리·해변 | Kenting Street & Beaches
P kt_street food 21.9450 120.7960 1.5 night | 컨딩 대가 야시장|垦丁大街夜市|Kenting Street Night Market|墾丁大街夜市 | 해변 마을 야시장 | Beach town night market
P kt_nanwan nature 21.9590 120.7620 1.5 | 난완 해변|南湾|Nanwan Beach|南湾ビーチ | 물놀이 해변 | Swimming beach
P kt_baisha nature 21.9340 120.7183 1 | 바이사완|白沙湾|Baishawan Beach|白砂湾 | 흰 모래 해변 | White-sand beach
P kt_dajian nature 21.9312 120.82376 0.75 | 촨판스|船帆石|Sail Rock|船帆石 | 돛 모양 바위 | Sail-shaped sea rock
Z kt_z2 | 남단 | Southern Tip
P kt_eluanbi nature 21.9020 120.8530 1.5 | 어롼비 등대|鹅銮鼻灯塔|Eluanbi Lighthouse|鵝鑾鼻灯台 | 최남단 흰 등대 공원 | White lighthouse park at the southern tip
P kt_longpan nature 21.9278 120.8470 1 | 룽판 공원|龙磐公园|Longpan Park|龍磐公園 | 초원 절벽과 별 보기 | Grassland cliffs and stargazing
P kt_forest nature 21.9594 120.8114 2 | 컨딩 국가삼림유락구|垦丁国家森林游乐区|Kenting Forest Recreation Area|墾丁森林遊楽区 | 산호초 숲 동굴 | Raised-coral forest and caves
P kt_maobitou nature 21.9222 120.7383 0.75 | 마오비터우|猫鼻头|Maobitou|猫鼻頭 | 고양이 모양 해안 바위 | Cat-shaped coastal rock
Z kt_z3 | 헝춘·근교 | Hengchun & Beyond
P kt_hengchun palace 22.0080 120.7480 1 | 헝춘 고성|恒春古城|Hengchun Old Town|恒春古城 | 청대 성문 | Qing-era town gates
P kt_aquarium fun 22.0460 120.6980 3 o=9-17 x=2 | 국립해양생물박물관|国立海洋生物博物馆|National Museum of Marine Biology|国立海洋生物博物館 | 큰 해양 수족관 | Large marine aquarium
P kt_xiaoliuqiu nature 22.3400 120.3700 5 | 샤오류추|小琉球|Xiaoliuqiu|小琉球 | 바다거북 섬 · 배로 | Sea-turtle island by ferry
P kt_onion food 22.0100 120.7450 0.5 | 헝춘 양파|恒春洋葱|Hengchun Onions|恒春タマネギ | 지역 특산 | Local specialty
C hagiang vn 22.8230 104.9840 0 300 | 하장|河江|Ha Giang|ハザン | 북부 국경의 산악 순환로 | Mountain loop on the northern border
A HAN 21.2212 105.8072 360 | 노이바이 공항|内排机场|Noi Bai (HAN)|ノイバイ空港
S hg_stay_city 22.8240 104.9830 | 하장 시내|河江市区|Ha Giang City|ハザン市内 | 순환로 출발점 | Start of the loop
S hg_stay_dongvan 23.2780 105.3610 | 동반|同文|Dong Van|ドンヴァン | 고원 옛 마을 | Plateau old town
Z hg_z1 | 하장 시내 | Ha Giang City
P hg_km0 palace 22.8220 104.9850 0.25 | 하장 0km 표지|河江零公里碑|Ha Giang Km 0 Marker|ハザン0km標識 | 순환로 출발 기념 표지 | Marker at the start of the loop
P hg_heaven nature 23.0493 104.9930 0.75 | 꽌바 하늘문|管坝天门|Quan Ba Heaven Gate|クアンバ天国の門 | 고개 위 계곡 전망 | Pass with a valley view
P hg_twin nature 22.9230 104.9930 0.5 | 꽌바 쌍둥이산|管坝双乳山|Quan Ba Twin Mountains|クアンバ双子山 | 들판의 둥근 두 봉우리 | Two rounded hills in the fields
Z hg_z2 | 동반 고원 | Dong Van Plateau
P hg_lungcu palace 23.3640 105.3170 1 | 룽꾸 국기탑|龙沽旗杆|Lung Cu Flag Tower|ルンクー国旗塔 | 최북단 국기탑 | Flag tower at Vietnam's northern tip
P hg_vuong palace 23.2400 105.2380 1 | 브엉 가문 저택|王氏府邸|Vuong Family Mansion|ヴオン家の邸宅 | 몽족 왕 옛 저택 | Former mansion of a Hmong king
P hg_dongvan_old palace 23.2780 105.3610 1 | 동반 옛 거리|同文古街|Dong Van Old Quarter|ドンヴァン旧市街 | 돌집 옛 시장 거리 | Old stone-house market street
P hg_mapileng nature 23.2406 105.4121 1.5 | 마피렝 고개|马皮冷山口|Ma Pi Leng Pass|マーピーレン峠 | 협곡 위 절벽 고갯길 | Cliff pass above a deep gorge
P hg_nhoque nature 23.2450 105.4280 2 | 뇨꿰 강 보트|侬桂河游船|Nho Que River Boat|ニョークエ川ボート | 협곡 바닥 푸른 강 | Blue river at the canyon floor
P hg_market shop 23.2790 105.3600 1 am | 동반 일요 시장|同文周日集市|Dong Van Sunday Market|ドンヴァン日曜市 | 소수민족 장터 | Ethnic minority market
P hg_meovac palace 23.1525 105.4058 0.75 | 메오박|苗旺|Meo Vac Town|メオヴァック | 산골 마을 | Mountain town
Z hg_z3 | 기타 | Beyond
P hg_hoangsu nature 22.7400 104.6800 2 | 호앙수피 계단식 논|黄树皮梯田|Hoang Su Phi Terraces|ホアンスーフィー棚田 | 가을 황금 계단식 논 | Golden rice terraces in autumn
P hg_buckwheat nature 23.1000 105.1500 1 | 메밀꽃 들판|荞麦花田|Buckwheat Flower Fields|ソバの花畑 | 10~11월 분홍 메밀꽃 | Pink buckwheat flowers Oct–Nov
P hg_thangco food 22.8240 104.9840 0.75 | 탕꼬·옥수수술|唐锅·玉米酒|Thang Co & Corn Wine|タンコー・トウモロコシ酒 | 고원 향토 음식 | Highland local food
C condao vn 8.6820 106.6080 0 300 | 꼰다오|昆岛|Con Dao|コンダオ | 조용한 섬과 바다거북 | Quiet islands and sea turtles
A VCS 8.7320 106.6330 15 | 꼰다오 공항|昆岛机场|Con Dao (VCS)|コンダオ空港
S cdo_stay_town 8.6820 106.6080 | 꼰선 마을|昆山镇|Con Son Town|コンソン町 | 해변 산책로 마을 | Seafront town
S cdo_stay_dam 8.6560 106.5700 | 다이 해변 쪽|岱湾|Dat Doc Bay|ダットドック湾 | 리조트 해변 | Resort beach
Z cdo_z1 | 꼰선 마을 | Con Son Town
P cdo_prison palace 8.6830 106.6060 1.5 | 꼰다오 감옥 유적|昆岛监狱遗址|Con Dao Prison Relics|コンダオ監獄跡 | 옛 감옥 역사 유적 | Historic prison sites
P cdo_museum palace 8.6874 106.6138 1 | 꼰다오 박물관|昆岛博物馆|Con Dao Museum|コンダオ博物館 | 섬 역사 전시 | Island history exhibits
P cdo_hangduong palace 8.6944 106.6139 0.75 | 항즈엉 묘지|杨坟墓地|Hang Duong Cemetery|ハンズオン墓地 | 역사 묘역 | Historic cemetery
P cdo_market food 8.6861 106.6094 0.75 | 꼰다오 시장|昆岛市场|Con Dao Market|コンダオ市場 | 섬 시장 해산물 | Island market seafood
P cdo_seafront nature 8.6810 106.6070 0.75 eve | 해변 산책로|海滨步道|Con Son Seafront|コンソン海岸通り | 저녁 산책 | Evening seafront walk
Z cdo_z2 | 해변 | Beaches
P cdo_damtrau nature 8.7343 106.6235 1.5 | 담 짜우 해변|担草滩|Dam Trau Beach|ダムチャウビーチ | 공항 옆 숨은 해변 | Hidden beach by the airport
P cdo_ongdung nature 8.7065 106.5904 1 | 옹둥 해변|翁栋滩|Ong Dung Beach|オンズンビーチ | 숲길 끝 조약돌 해변 | Pebble beach at the end of a forest trail
P cdo_nhatrai nature 8.6748 106.6006 0.5 | 안하이 해변|白滩|An Hai Beach|アンハイビーチ | 마을 앞 해변 | Beach by town
Z cdo_z3 | 국립공원 섬 | National Park Islands
P cdo_baycanh nature 8.6600 106.6700 6 | 바이까인섬 거북 관찰|湾景岛海龟|Bay Canh Island Turtles|バイカイン島ウミガメ | 산란기 거북 관찰 · 허가 투어 | Turtle nesting tours with permit
P cdo_snorkel nature 8.7600 106.6000 4 | 꼰다오 스노클링|昆岛浮潜|Con Dao Snorkelling|コンダオシュノーケリング | 국립공원 산호 바다 | Coral sea in the national park
C kanchanaburi th 14.0227 99.5328 0 350 | 깐짜나부리|北碧|Kanchanaburi|カンチャナブリー | 콰이강의 다리와 폭포 | Bridge on the River Kwai and waterfalls
A BKK 13.6900 100.7501 150 | 수완나품 공항|素万那普机场|Suvarnabhumi (BKK)|スワンナプーム空港
S kcb_stay_river 14.0300 99.5250 | 콰이강 강변|桂河河畔|River Kwai Riverside|クウェー川沿い | 강변 숙소 | Riverside stays
S kcb_stay_town 14.0200 99.5320 | 시내|市区|Town Centre|市内 | 시장·역 가까이 | Near market and station
Z kcb_z1 | 시내 | Town
P kcb_bridge palace 14.0408 99.5036 1 | 콰이강의 다리|桂河大桥|Bridge on the River Kwai|クウェー川鉄橋 | 2차 대전 철도 다리 | WWII railway bridge
P kcb_cemetery palace 14.0310 99.5260 0.75 | 깐짜나부리 연합군 묘지|北碧盟军墓地|Kanchanaburi War Cemetery|連合軍共同墓地 | 철도 건설 희생자 묘지 | Cemetery for railway POWs
P kcb_museum palace 14.0323 99.5248 1 o=9-16 | 태국-버마 철도 센터|泰缅铁路中心|Thailand–Burma Railway Centre|泰緬鉄道センター | 죽음의 철도 역사 | History of the Death Railway
P kcb_nightmarket food 14.0338 99.5245 1 night | 깐짜나부리 야시장|北碧夜市|Kanchanaburi Night Market|カンチャナブリー夜市 | 역 근처 저녁 먹거리 | Evening food near the station
P kcb_jeath palace 14.0170 99.5300 0.75 | JEATH 전쟁 박물관|JEATH战争博物馆|JEATH War Museum|JEATH戦争博物館 | 대나무 포로 막사 재현 | Replica bamboo POW hut
Z kcb_z2 | 죽음의 철도 | Death Railway
P kcb_tham_krasae nature 14.1030 99.3320 1 | 탐 끄라세 목조 교각|岩洞木桥|Tham Krasae Viaduct|タムクラセー桟道橋 | 절벽 옆 나무 철교 | Wooden viaduct along a cliff
P kcb_train fun 14.0400 99.5040 3 | 죽음의 철도 열차|死亡铁路火车|Death Railway Train Ride|泰緬鉄道乗車 | 남똑까지 가는 완행열차 | Slow train to Nam Tok
P kcb_hellfire palace 14.3560 98.9524 1.5 | 헬파이어 패스 기념관|地狱火通道纪念馆|Hellfire Pass Memorial|ヘルファイア・パス記念館 | 바위를 깎은 철도 구간 | Rock cutting of the railway
Z kcb_z3 | 국립공원 | National Parks
P kcb_erawan nature 14.3680 99.1440 4 | 에라완 폭포|伊拉旺瀑布|Erawan Falls|エラワンの滝 | 7단 에메랄드 폭포 | Seven-tier emerald waterfall
P kcb_saiyok nature 14.2385 99.0583 2 | 사이욕 노이 폭포|赛育诺伊瀑布|Sai Yok Noi Waterfall|サイヨークノーイ滝 | 도로 옆 폭포 | Roadside waterfall
P kcb_raft fun 14.4000 98.9000 2 | 콰이강 수상 숙소·뗏목|桂河漂流竹筏|River Kwai Rafts|クウェー川筏 | 강 위 뗏목 체험 | Raft houses on the river
C sukhothai th 17.0100 99.8230 0 380 | 수코타이|素可泰|Sukhothai|スコータイ | 타이 첫 왕국의 세계유산 유적 | World Heritage ruins of the first Thai kingdom
A THS 17.2380 99.8180 20 | 수코타이 공항|素可泰机场|Sukhothai (THS)|スコータイ空港
A BKK 13.6900 100.7501 420 | 수완나품 공항|素万那普机场|Suvarnabhumi (BKK)|スワンナプーム空港
S skt_stay_old 17.0190 99.7040 | 올드 수코타이|古城|Old Sukhothai|旧スコータイ | 유적 공원 옆 | Next to the historical park
S skt_stay_new 17.0100 99.8230 | 신시가|新城|New Sukhothai|新市街 | 버스·식당 | Buses and restaurants
Z skt_z1 | 역사공원 중앙 | Central Historical Park
P skt_mahathat palace 17.0170 99.7040 1.5 am | 왓 마하탓|玛哈泰寺|Wat Mahathat|ワット・マハタート | 연꽃 봉오리 탑과 불상 | Lotus-bud chedi and Buddha rows
P skt_srasri palace 17.0198 99.7014 0.75 | 왓 사 시|沙西寺|Wat Sa Si|ワット・サシー | 연못 섬 위 사원 | Temple on a pond island
P skt_srisawai palace 17.0138 99.7023 0.5 | 왓 시 사와이|西沙瓦寺|Wat Si Sawai|ワット・シーサワイ | 크메르풍 세 탑 | Three Khmer-style towers
P skt_bike fun 17.0190 99.7060 3 | 유적 공원 자전거|古城自行车|Historical Park by Bike|遺跡公園サイクリング | 자전거로 도는 유적 | Ruins explored by bicycle
P skt_museum palace 17.0171 99.7077 1 | 람캄행 국립박물관|兰甘亨国家博物馆|Ramkhamhaeng National Museum|ラームカムヘーン国立博物館 | 수코타이 유물 | Sukhothai artefacts
Z skt_z2 | 북부·서부 유적 | North & West Ruins
P skt_srichum palace 17.0290 99.6940 0.75 | 왓 시 춤|西春寺|Wat Si Chum|ワット・シーチュム | 거대 좌불이 보이는 건물 | Giant seated Buddha in a narrow hall
P skt_saphan palace 17.0232 99.6751 1 | 왓 사판 힌|石桥寺|Wat Saphan Hin|ワット・サパーンヒン | 언덕 위 입불 | Standing Buddha on a hilltop
P skt_noodle food 17.0180 99.7080 0.5 | 수코타이 국수|素可泰粿条|Sukhothai Noodles|スコータイラーメン | 달고 새콤한 지역 국수 | Sweet-sour local noodles
P skt_loykrathong fun 17.0170 99.7040 2 | 러이끄라통 축제|水灯节|Loy Krathong Festival|ロイクラトン祭り | 11월 등불 축제 · 날짜 확인 | November lantern festival; check dates
Z skt_z3 | 근교 | Beyond
P skt_sisatchanalai palace 17.43196 99.78699 3 | 시 사차날라이 역사공원|西萨查那莱历史公园|Si Satchanalai Historical Park|シーサッチャナーライ遺跡 | 조용한 세계유산 유적 | Quieter World Heritage ruins
P skt_kamphaeng palace 16.4840 99.5240 3 | 깜팽펫 역사공원|甘烹碧历史公园|Kamphaeng Phet Historical Park|カムペーンペット遺跡 | 숲속 라테라이트 유적 | Laterite ruins in the forest
C siargao ph 9.8480 126.0460 0 300 | 시아르가오|锡亚高|Siargao|シアルガオ | 서핑의 섬과 맑은 석호 | Surf island with clear lagoons
A IAO 9.8590 126.0140 15 | 시아르가오 공항|锡亚高机场|Siargao (IAO)|シアルガオ空港
S sgo_stay_tuazon 9.8040 126.1600 | 제너럴 루나|卢纳将军镇|General Luna|ジェネラル・ルナ | 서핑·식당 거리 | Surf and dining strip
S sgo_stay_pacifico 10.0270 126.1210 | 파시피코|太平洋湾|Pacifico|パシフィコ | 조용한 북쪽 해변 | Quiet north beach
Z sgo_z1 | 제너럴 루나 | General Luna
P sgo_cloud9 nature 9.8130 126.1630 1.5 | 클라우드 9|九号云|Cloud 9|クラウド9 | 서핑 명소와 나무 전망대 | Famous surf break and boardwalk
P sgo_tourism food 9.8000 126.1580 1 night | 투어리즘 로드 식당가|旅游路餐饮街|Tourism Road Eateries|ツーリズムロード | 저녁 식당과 바 | Evening restaurants and bars
P sgo_coconut nature 9.8600 126.0700 1 | 코코넛 전망대|椰林观景台|Coconut Tree Viewdeck|ココナッツビューデッキ | 끝없는 야자 숲 전망 | Endless palm forest view
P sgo_surflesson fun 9.8030 126.1620 2 | 서핑 강습|冲浪课程|Surf Lessons|サーフィンレッスン | 초보자 파도 | Beginner waves
Z sgo_z2 | 섬 호핑 | Island Hopping
P sgo_naked nature 9.8150 126.1890 1 | 네이키드 아일랜드|裸岛|Naked Island|ネイキッドアイランド | 나무 없는 모래섬 | Treeless sandbar island
P sgo_daku nature 9.7412 126.1630 1.5 | 다쿠섬|达库岛|Daku Island|ダク島 | 야자 해변 점심 | Palm beach for lunch
P sgo_guyam nature 9.7652 126.1679 1 | 구얌섬|古亚姆岛|Guyam Island|グヤム島 | 작은 야자 섬 | Tiny palm island
Z sgo_z3 | 섬 일주 | Island Loop
P sgo_magpupungko nature 9.9770 126.1640 1.5 | 막푸풍코 바위 수영장|马格普彭科岩池|Magpupungko Rock Pools|マグププンコ岩のプール | 썰물 때 바위 웅덩이 · 물때 확인 | Tidal rock pools; check tide
P sgo_sugba nature 9.9063 125.9003 4 | 수그바 석호|苏格巴泻湖|Sugba Lagoon|スグバ・ラグーン | 배로 가는 맹그로브 석호 | Mangrove lagoon by boat
P sgo_maasin nature 9.8860 126.1020 0.75 | 마아신 강 야자 다리|马阿辛河|Maasin River|マアシン川 | 기울어진 야자 그네 | Leaning palm swing over the river
P sgo_pacifico nature 9.9438 126.1033 1.5 | 파시피코 해변|太平洋海滩|Pacifico Beach|パシフィコビーチ | 한적한 서핑 해변 | Quiet surf beach
C puertoprincesa ph 9.7392 118.7353 0 270 | 푸에르토프린세사|公主港|Puerto Princesa|プエルトプリンセサ | 지하강과 혼다만 섬 | Underground river and Honda Bay islands
A PPS 9.7421 118.7590 10 | 푸에르토프린세사 공항|公主港机场|Puerto Princesa (PPS)|プエルト・プリンセサ空港
S pp_stay_town 9.7410 118.7350 | 시내|市区|City Centre|市内 | 식당·시장 가까이 | Near food and markets
S pp_stay_bay 9.7700 118.7300 | 해안 리조트|海湾度假村|Bayside Resorts|湾沿いリゾート | 바다 쪽 숙소 | Bayside stays
Z pp_z1 | 시내 | City
P pp_baywalk nature 9.7442 118.7320 1 eve | 푸에르토프린세사 베이워크|海湾步道|Puerto Princesa Baywalk|ベイウォーク | 저녁 바닷가 산책과 노점 | Evening bayside walk and stalls
P pp_cathedral palace 9.7404 118.7302 0.5 | 원죄 없는 잉태 대성당|无原罪始胎主教座堂|Immaculate Conception Cathedral|無原罪の御宿り大聖堂 | 시내 푸른 성당 | Blue-trimmed downtown cathedral
P pp_plaza palace 9.7397 118.7295 0.5 | 쿠아르텔 광장|夸特尔广场|Plaza Cuartel|プラサ・クアルテル | 2차 대전 역사 광장 | WWII history plaza
P pp_seafood food 9.7400 118.7360 1 | 팔라완 해산물·바비큐|巴拉望海鲜|Palawan Seafood|パラワン海鮮 | 시내 해산물 식당가 | Seafood restaurants in town
P pp_crocodile nature 9.7600 118.7000 1 | 팔라완 야생동물 구조센터|巴拉望野生动物救助中心|Palawan Wildlife Rescue Center|パラワン野生生物保護センター | 악어 보호 시설 | Crocodile conservation centre
Z pp_z2 | 혼다만 | Honda Bay
P pp_honda nature 9.8800 118.7900 5 | 혼다만 섬 호핑|本田湾跳岛|Honda Bay Island Hopping|ホンダ湾アイランドホッピング | 모래섬 스노클링 | Sandbar islands and snorkelling
P pp_luli nature 9.8715 118.7686 1 | 룰리섬|露丽岛|Luli Island|ルリ島 | 밀물에 잠기는 섬 | Island that sinks at high tide
Z pp_z3 | 사방·근교 | Sabang & Beyond
P pp_underground nature 10.1998 118.9263 4 | 푸에르토프린세사 지하강|公主港地下河|Puerto Princesa Underground River|プエルト・プリンセサ地底河川 | 세계유산 동굴 강 · 허가 필요 | World Heritage cave river; permit needed
P pp_sabang nature 10.1980 118.8920 1.5 | 사방 해변|萨邦海滩|Sabang Beach|サバンビーチ | 지하강 출발 해변 | Beach where the river tour starts
P pp_mitra palace 9.7770 118.7380 1 | 미트라 목장 전망|米特拉牧场|Mitra's Ranch|ミトラ牧場 | 언덕 목장과 만 전망 | Hilltop ranch with bay views
P pp_firefly fun 9.7334 118.6834 2 night | 이와히그 반딧불 투어|伊瓦希格萤火虫|Iwahig Firefly Watching|イワヒグ蛍観賞 | 밤 맹그로브 반딧불 배 | Night boat to see fireflies in mangroves
C lombok id -8.5640 116.1000 0 420 | 롬복|龙目岛|Lombok|ロンボク | 길리 섬과 린자니 화산 | Gili Islands and Mt Rinjani
A LOP -8.7573 116.2768 25 | 롬복 국제공항|龙目国际机场|Lombok (LOP)|ロンボク空港
S lb_stay_senggigi -8.4950 116.0440 | 셍기기|圣吉吉|Senggigi|スンギギ | 서해안 해변 리조트 | West-coast beach resorts
S lb_stay_kuta -8.8950 116.2770 | 꾸따 롬복|龙目库塔|Kuta Lombok|クタ・ロンボク | 남쪽 서핑 마을 | Southern surf town
Z lb_z1 | 셍기기·마타람 | Senggigi & Mataram
P lb_senggigi nature -8.4982 116.0454 1.5 eve | 셍기기 해변|圣吉吉海滩|Senggigi Beach|スンギギビーチ | 발리 쪽 노을 | Sunset toward Bali
P lb_malimbu nature -8.4430 116.0370 0.5 | 말림부 언덕|马林布山|Malimbu Hill|マリンブの丘 | 해안 도로 전망 | Coastal road viewpoint
P lb_batubolong palace -8.5104 116.0565 0.5 | 바투볼롱 사원|巴图博隆寺|Pura Batu Bolong|バトゥボロン寺院 | 바다 바위 위 사원 | Temple on a sea rock
P lb_ayamtaliwang food -8.5830 116.1160 0.75 | 아얌 탈리왕|辣烤鸡|Ayam Taliwang|アヤム・タリワン | 매운 숯불 닭 | Spicy grilled chicken
P lb_narmada palace -8.5960 116.2053 1 | 타만 나르마다|纳马达花园|Taman Narmada|ナルマダ庭園 | 옛 왕실 정원 | Former royal garden
Z lb_z2 | 길리 섬 | Gili Islands
P lb_gilit nature -8.3503 116.0363 4 | 길리 트라왕안|吉利特拉旺安岛|Gili Trawangan|ギリ・トラワンガン | 차 없는 섬과 바다거북 | Car-free island with sea turtles
P lb_giliair nature -8.3577 116.0812 3 | 길리 에어|吉利艾尔岛|Gili Air|ギリ・アイル | 조용한 스노클링 섬 | Quiet snorkelling island
P lb_gilimeno nature -8.3520 116.0560 3 | 길리 메노|吉利美诺岛|Gili Meno|ギリ・メノ | 가장 한적한 섬 | The quietest island
Z lb_z3 | 남부·린자니 | South & Rinjani
P lb_kuta nature -8.8958 116.2892 1.5 | 꾸따 롬복 해변|龙目库塔海滩|Kuta Beach, Lombok|クタビーチ・ロンボク | 남쪽 만 해변 | Southern bay beach
P lb_tanjungaan nature -8.9100 116.3200 1 | 탄중 안 해변|丹绒安海滩|Tanjung Aan Beach|タンジュンアンビーチ | 쌀알 모래 해변 | Pepper-grain sand beach
P lb_merese nature -8.9142 116.3191 0.75 | 메레세 언덕|梅雷塞山|Merese Hill|メレセの丘 | 노을 언덕 | Sunset hill
P lb_sade palace -8.8394 116.29219 1 | 사데 사삭 마을|萨德萨萨克村|Sade Sasak Village|サデ村 | 전통 사삭족 마을 | Traditional Sasak village
P lb_sendang nature -8.3062 116.4079 2 | 센당길레 폭포|森当吉勒瀑布|Sendang Gile Waterfall|センダンギレの滝 | 린자니 기슭 폭포 | Waterfall at Rinjani's foot
P lb_rinjani nature -8.4167 116.4667 8 | 린자니 산|林贾尼火山|Mount Rinjani|リンジャニ山 | 분화구 호수 트레킹 · 가이드 필수 | Crater-lake trek; guide required
C labuanbajo id -8.4960 119.8870 0 420 | 라부안바조|纳闽巴霍|Labuan Bajo|ラブアンバジョ | 코모도 왕도마뱀과 섬 | Komodo dragons and islands
A LBJ -8.4867 119.8890 10 | 코모도 공항|科莫多机场|Komodo (LBJ)|コモド空港
S lbj_stay_harbour -8.4960 119.8780 | 항구 주변|港口周边|Harbourfront|港周辺 | 투어 출발 항구 | Tour departure harbour
S lbj_stay_hill -8.5050 119.8800 | 언덕 호텔|山坡酒店|Hillside Hotels|丘のホテル | 노을 전망 | Sunset views
Z lbj_z1 | 마을 | Town
P lbj_sylvia nature -8.4880 119.8800 0.75 eve | 아멜리아 언덕 노을|阿米莉亚观景台日落|Amelia Sea View Sunset|アメリア・シービューの夕日 | 항구 노을 전망 | Harbour sunset viewpoint
P lbj_market food -8.4980 119.8770 1 night | 캄풍 우중 야시장|乌战村海鲜夜市|Kampung Ujung Seafood Market|カンプン・ウジュン海鮮夜市 | 저녁 해산물 노점 | Evening seafood stalls
P lbj_batucermin nature -8.4773 119.8970 1 | 바투 체르민 동굴|巴图切尔明洞|Batu Cermin Cave|バトゥ・チェルミン洞窟 | 빛이 비치는 동굴 | Cave lit by sun reflections
Z lbj_z2 | 코모도 국립공원 | Komodo National Park
P lbj_komodo nature -8.5892 119.4624 5 | 코모도섬|科莫多岛|Komodo Island|コモド島 | 레인저와 왕도마뱀 관찰 | Komodo dragons with a ranger
P lbj_rinca nature -8.7070 119.6867 4 | 린차섬|林卡岛|Rinca Island|リンチャ島 | 왕도마뱀 서식지 | Komodo dragon habitat
P lbj_padar nature -8.6564 119.5719 3 am | 파다르섬|帕达尔岛|Padar Island|パダール島 | 세 빛깔 만 전망 | Three-bay hilltop view
P lbj_pinkbeach nature -8.60137 119.51978 1.5 | 핑크 비치|粉红沙滩|Pink Beach|ピンクビーチ | 분홍빛 모래 | Pink-tinged sand
P lbj_manta nature -8.5300 119.5500 2 | 만타 포인트|魔鬼鱼点|Manta Point|マンタポイント | 만타가오리 스노클링 | Snorkelling with manta rays
P lbj_kanawa nature -8.4950 119.7600 2 | 카나와섬|卡纳瓦岛|Kanawa Island|カナワ島 | 산호 바다 섬 | Coral-ringed island
P lbj_kelor nature -8.5472 119.8147 1 | 켈로르섬|克洛尔岛|Kelor Island|ケロール島 | 짧은 등산과 해변 | Short hike and beach
Z lbj_z3 | 플로레스 내륙 | Flores Inland
P lbj_cunca nature -8.5433 119.9964 3 | 쭌짜 완각 폭포|尊卡瓦朗瀑布|Cunca Wulang Waterfall|クンチャ・ウラン滝 | 협곡 폭포 수영 | Canyon waterfall swim
P lbj_waerebo palace -8.7700 120.2830 8 | 와에레보 마을|瓦埃雷博村|Wae Rebo Village|ワエレボ村 | 원뿔 전통 가옥 산골 마을 | Mountain village of conical houses
C ipoh my 4.5975 101.0901 0 400 | 이포|怡保|Ipoh|イポー | 옛 주석 도시와 동굴 사원 | Old tin-mining town and cave temples
A KUL 2.7456 101.7099 150 | 쿠알라룸푸르 공항|吉隆坡机场|Kuala Lumpur (KUL)|クアラルンプール空港
S iph_stay_old 4.5960 101.0780 | 올드타운|旧街场|Old Town|旧市街 | 벽화 거리 가까이 | Near the mural lanes
S iph_stay_new 4.5980 101.0850 | 뉴타운|新街场|New Town|新市街 | 먹거리 가까이 | Near the food streets
Z iph_z1 | 올드타운 | Old Town
P iph_concubine shop 4.5960 101.0790 0.75 | 첩골목|二奶巷|Concubine Lane|コンキュバイン・レーン | 옛 골목 상점 | Old lane of shops
P iph_murals palace 4.5950 101.0780 1 | 이포 벽화 거리|怡保壁画街|Ipoh Mural Art Trail|イポー壁画通り | 옛 건물 벽화 | Murals on old shophouses
P iph_station palace 4.5970 101.0730 0.5 | 이포 기차역|怡保火车站|Ipoh Railway Station|イポー駅 | 영국 시대 흰 역사 | White British-era station
P iph_whitecoffee food 4.5970 101.0790 0.5 | 이포 화이트 커피|怡保白咖啡|Ipoh White Coffee|イポー・ホワイトコーヒー | 이포 원조 커피 | Ipoh's signature coffee
P iph_hanjin palace 4.5963 101.0790 0.75 | 한친 펫 소 박물관|韩谦福时光|Han Chin Pet Soo|ハンチンペッソー | 주석 광부 클럽 박물관 · 예약 | Tin miners' club museum; booking
Z iph_z2 | 뉴타운 | New Town
P iph_taugeh food 4.5980 101.0860 0.75 | 숙주 닭고기 (나가 아얌)|芽菜鸡|Bean Sprout Chicken|もやしチキン | 이포 명물 | Ipoh classic
P iph_hor food 4.5990 101.0840 0.5 | 이포 사허펀|怡保沙河粉|Ipoh Hor Fun|イポー河粉 | 부드러운 쌀국수 | Silky flat rice noodles
P iph_dimsum food 4.6000 101.0850 0.75 am | 이포 딤섬 아침|怡保点心|Ipoh Dim Sum Breakfast|イポー点心 | 아침 딤섬 문화 | Morning dim sum culture
Z iph_z3 | 동굴 사원·근교 | Cave Temples & Beyond
P iph_samphoh palace 4.5660 101.1133 1 | 삼포동 동굴 사원|三宝洞|Sam Poh Tong|三宝洞 | 석회 동굴 사원 | Limestone cave temple
P iph_kekloktong palace 4.55744 101.12931 1 | 극락동|极乐洞|Kek Lok Tong|極楽洞 | 동굴 지나 정원 | Cave temple opening onto a garden
P iph_perak palace 4.6442 101.0992 1 | 페락동|霹雳洞|Perak Tong|霹靂洞 | 동굴 벽화와 계단 전망 | Cave murals and stair viewpoint
P iph_kellie palace 4.4740 101.0880 1.5 | 켈리의 성|凯利古堡|Kellie's Castle|ケリーズ・キャッスル | 미완성 저택 유적 | Unfinished mansion ruins
P iph_gunungl nature 4.6100 101.1300 1 | 이포 거울 호수|宝湖|Mirror Lake of Ipoh|ミラーレイク | 석회 절벽 호수 | Lake ringed by limestone cliffs
P iph_cameron nature 4.4710 101.3780 5 | 캐머런 하이랜드|金马伦高原|Cameron Highlands|キャメロンハイランド | 차밭 고원 · 당일 | Tea-estate highlands, day trip
C guilin cn 25.2740 110.2900 1 240 | 구이린|桂林|Guilin|桂林 | 리강 산수와 양숴 | Li River karsts and Yangshuo
A KWL 25.2181 110.0392 40 | 구이린 공항|桂林两江机场|Guilin (KWL)|桂林空港
S gl_stay_center 25.2800 110.2950 | 정양 보행가 주변|正阳步行街|Zhengyang Street|正陽歩行街周辺 | 시내 중심 | City centre
S gl_stay_yangshuo 24.7780 110.4940 | 양숴 시가|阳朔西街|Yangshuo West Street|陽朔西街 | 양숴 숙소 | Yangshuo stays
Z gl_z1 | 구이린 시내 | Guilin City
P gl_elephant nature 25.2701 110.2915 1 | 상비산|象鼻山|Elephant Trunk Hill|象鼻山 | 코끼리 코 바위 | Rock shaped like an elephant's trunk
P gl_twinpagoda palace 25.2730 110.2950 0.75 night | 일월쌍탑|日月双塔|Sun and Moon Pagodas|日月双塔 | 호수 위 야경 탑 | Lakeside pagodas lit at night
P gl_reedflute nature 25.31125 110.26795 1.5 | 루디옌 동굴|芦笛岩|Reed Flute Cave|蘆笛岩 | 조명 비친 종유동 | Lit limestone cave
P gl_diecai nature 25.2927 110.2963 1 | 첩채산|叠彩山|Folded Brocade Hill|畳彩山 | 시내 전망 언덕 | Hill with a city view
P gl_mifen food 25.2800 110.2950 0.5 | 구이린 미펀|桂林米粉|Guilin Rice Noodles|桂林米粉 | 지역 쌀국수 | Local rice noodles
P gl_zhengyang shop 25.2766 110.2929 1 | 정양 보행가|正阳步行街|Zhengyang Pedestrian Street|正陽歩行街 | 시내 쇼핑 거리 | Downtown shopping street
Z gl_z2 | 리강 | Li River
P gl_licruise nature 25.1514 110.4262 5 | 리강 유람선|漓江游船|Li River Cruise|漓江下り | 구이린~양숴 산수 뱃길 | Karst scenery between Guilin and Yangshuo
P gl_xingping nature 24.91985 110.52784 2 | 싱핑 20위안 풍경|兴坪二十元人民币背景|Xingping (20-Yuan View)|興坪 | 20위안 지폐 풍경 | Scene on the 20-yuan note
Z gl_z3 | 양숴 | Yangshuo
P gl_weststreet shop 24.7782 110.4905 1.5 night | 양숴 시가|阳朔西街|Yangshuo West Street|陽朔西街 | 밤 거리 상점과 식당 | Night street of shops and restaurants
P gl_yulong nature 24.8000 110.4300 2 | 위룽강 대나무 뗏목|遇龙河竹筏|Yulong River Bamboo Raft|遇龍河竹筏下り | 조용한 강 뗏목 | Bamboo rafting on a quiet river
P gl_moonhill nature 24.7281 110.4677 1.5 | 월량산|月亮山|Moon Hill|月亮山 | 둥근 구멍 바위산 | Hill with a moon-shaped arch
P gl_impression fun 24.7700 110.5036 1.5 night | 인상 류싼제|印象刘三姐|Impression Liu Sanjie|印象・劉三姐 | 강 위 야외 공연 | Outdoor show on the river
P gl_beerfish food 24.7790 110.4950 0.75 | 양숴 맥주 생선찜|阳朔啤酒鱼|Yangshuo Beer Fish|陽朔ビール魚 | 지역 명물 요리 | Local signature dish
P gl_longji nature 25.7704 110.1322 6 | 룽지 계단식 논|龙脊梯田|Longji Rice Terraces|龍脊棚田 | 산비탈 계단식 논 · 당일 | Mountain rice terraces, day trip
C xiamen cn 24.4798 118.0894 1 150 | 샤먼|厦门|Xiamen|アモイ | 구랑위 섬과 바다 도시 | Gulangyu Island and seaside city
A XMN 24.5440 118.1277 25 | 샤먼 공항|厦门高崎机场|Xiamen (XMN)|厦門空港
S xm_stay_zhongshan 24.4560 118.0800 | 중산로 주변|中山路周边|Zhongshan Road|中山路周辺 | 페리·쇼핑 가까이 | Near ferries and shopping
S xm_stay_zengcuoan 24.4370 118.1250 | 쩡춰안|曾厝垵|Zengcuo'an|曽厝垵 | 해변 마을 | Seaside village
Z xm_z1 | 구랑위 | Gulangyu
P xm_gulangyu palace 24.4472 118.0619 4 | 구랑위|鼓浪屿|Gulangyu Island|鼓浪嶼 | 차 없는 세계유산 섬 · 페리 예약 | Car-free World Heritage island; book ferry
P xm_sunlight nature 24.4446 118.0623 1 | 일광암|日光岩|Sunlight Rock|日光岩 | 섬 최고 전망 바위 | Island's highest viewpoint
P xm_shuzhuang nature 24.4414 118.0645 1 | 수좡 화원|菽庄花园|Shuzhuang Garden|菽荘花園 | 바다 정원 | Seaside garden
P xm_piano palace 24.4415 118.0648 0.75 | 구랑위 피아노 박물관|钢琴博物馆|Gulangyu Piano Museum|ピアノ博物館 | 오래된 피아노 소장 | Collection of antique pianos
Z xm_z2 | 시내 | City
P xm_zhongshan shop 24.4560 118.0800 1.5 | 중산로 보행가|中山路步行街|Zhongshan Road|中山路歩行街 | 아케이드 쇼핑 거리 | Arcaded shopping street
P xm_badashi food 24.4610 118.0697 1 | 바스 해산물 시장|八市|Bashi Seafood Market|八市 | 해산물 재래시장 | Local seafood market
P xm_nanputuo palace 24.4433 118.0915 1.5 | 남보타사|南普陀寺|Nanputuo Temple|南普陀寺 | 산 아래 큰 불교 사원 | Large Buddhist temple below a hill
P xm_university nature 24.4370 118.0970 1 | 샤먼대학 캠퍼스|厦门大学|Xiamen University|厦門大学 | 바닷가 아름다운 캠퍼스 · 입장 예약 | Seaside campus; entry booking
P xm_shacha food 24.4580 118.0820 0.5 | 사차미엔|沙茶面|Shacha Noodles|沙茶麺 | 땅콩 사차 국수 | Peanut-satay noodle soup
Z xm_z3 | 해변 | Coast
P xm_zengcuoan food 24.4370 118.1250 1.5 | 쩡춰안 골목|曾厝垵|Zengcuo'an Village|曽厝垵 | 먹거리 골목 마을 | Village of snack lanes
P xm_huandao nature 24.4367 118.1143 1.5 | 환다오로 해변길|环岛路|Huandao Road|環島路 | 해변 자전거 길 | Seaside cycling road
P xm_tulou palace 24.6587 116.9750 8 | 푸젠 토루|福建土楼|Fujian Tulou|福建土楼 | 원형 흙 주택 · 세계유산 당일 | Round earthen houses, World Heritage day trip
C dalian cn 38.9140 121.6147 1 80 | 다롄|大连|Dalian|大連 | 광장과 해안 도로의 항구 도시 | Port city of squares and coastal drives
A DLC 38.9657 121.5386 20 | 다롄 공항|大连周水子机场|Dalian (DLC)|大連空港
S dl2_stay_zhongshan 38.9200 121.6400 | 중산 광장 주변|中山广场周边|Zhongshan Square|中山広場周辺 | 시내 중심 | City centre
S dl2_stay_xinghai 38.8800 121.5900 | 싱하이 광장|星海广场|Xinghai Square|星海広場 | 바닷가 숙소 | Seaside stays
Z dl2_z1 | 시내 | City
P dl2_zhongshan palace 38.9200 121.6420 0.75 | 중산 광장|中山广场|Zhongshan Square|中山広場 | 옛 건물로 둘러싸인 원형 광장 | Round square ringed by old buildings
P dl2_russian palace 38.9270 121.6307 0.75 | 러시아풍 거리|俄罗斯风情街|Russian Street|ロシア風情街 | 러시아풍 옛 건물 | Russian-style old buildings
P dl2_tianjin shop 38.9236 121.6378 1 | 톈진가 보행가|天津街|Tianjin Street|天津街 | 시내 쇼핑 거리 | Downtown shopping street
P dl2_seafood food 38.9100 121.6300 1 | 다롄 해산물|大连海鲜|Dalian Seafood|大連海鮮 | 조개·해삼 요리 | Shellfish and sea cucumber dishes
P dl2_ancient shop 38.9190 121.6176 1 | 동관가|东关街|Dongguan Street|東関街 | 옛 골목 | Old lanes
Z dl2_z2 | 해안 | Coast
P dl2_xinghai nature 38.8814 121.5830 1 | 싱하이 광장|星海广场|Xinghai Square|星海広場 | 아주 넓은 해변 광장 | Huge seaside square
P dl2_bridge nature 38.8674 121.5733 0.75 night | 싱하이만 대교 야경|星海湾大桥|Xinghai Bay Bridge|星海湾大橋 | 바다 다리 야경 | Sea bridge at night
P dl2_binhai nature 38.8914 121.6949 2 | 빈하이로 해안도로|滨海路|Binhai Road|浜海路 | 해안 절벽 드라이브 | Clifftop coastal drive
P dl2_tiger fun 38.8730 121.6734 3 | 라오후탄 해양공원|老虎滩海洋公园|Laohutan Ocean Park|老虎灘海洋公園 | 해양 동물 공원 | Marine animal park
P dl2_fujiazhuang nature 38.8654 121.6198 1 | 푸자좡 해변|付家庄海滨|Fujiazhuang Beach|傅家荘海水浴場 | 시내 해수욕장 | City beach
Z dl2_z3 | 뤼순 | Lushun
P dl2_lushun palace 38.8100 121.2600 3 | 뤼순 일아감옥 구지|旅顺日俄监狱旧址|Lushun Japanese–Russian Prison Site|旅順日露監獄旧址 | 안중근 의사 순국 장소 | Prison where An Jung-geun died
P dl2_baiyu nature 38.8106 121.2517 1 | 바이위산|白玉山|Baiyu Hill|白玉山 | 뤼순항 전망 | View over Lushun port
"""
