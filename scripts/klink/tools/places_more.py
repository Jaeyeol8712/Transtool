# -*- coding: utf-8 -*-
"""K링크 장소 늘리기 (2026-12-12 대표 지시: 지역은 그대로, 지역마다 최소 10곳).

- 국내(KR): build/places.json 에 그대로 붙는다(add_more.py). 해외(OV): overseas_data.py 의 해당 구역(Z) 끝에 P 줄로 넣는다.
- 원칙: 어라운드툴 여행 가이드에 나온 곳 → 공식 관광 안내(지자체·관광공사·관광청)로 확인되는 이름난 장소만.
  운영 시간·요금은 확인 전이라 est=1('현지 확인', 비용 합계 제외). 좌표는 klink-geo 워크플로(OSM)로 점검한 뒤 넣는다.
- 국내 줄: id cat region lat lng h best | 이름 ko|zh|en|ja | 설명 ko | 설명 en | 주소·가는 길
- 해외 줄: zone | P 줄(overseas_data 형식) | 검색어
"""
KR = r"""
jn_omokdae palace jeonju 35.8149 127.1565 0.5 day | 오목대|梧木台|Omokdae Pavilion|梧木台 | 한옥마을 지붕이 내려다보이는 언덕 정자 | Hillside pavilion overlooking the hanok roofs | 전주시 완산구 기린대로 55 일대
jn_jaman nature jeonju 35.8168 127.1592 0.75 day | 자만벽화마을|滋满壁画村|Jaman Mural Village|ジャマン壁画村 | 오목대 건너편 언덕의 벽화 골목 | Hillside alleys of murals across from Omokdae | 전주시 완산구 교동 자만동 일대
jn_hyanggyo palace jeonju 35.8117 127.1567 0.75 day | 전주향교|全州乡校|Jeonju Hyanggyo|全州郷校 | 조선 시대 지방 교육기관 · 가을 은행나무 | Joseon-era local school with ginkgo trees | 전주시 완산구 향교길 139
jn_pungnam palace jeonju 35.8126 127.1476 0.3 day | 풍남문|丰南门|Pungnammun Gate|豊南門 | 옛 전주성의 남문 · 남부시장 바로 옆 | South gate of old Jeonju fortress by Nambu Market | 전주시 완산구 풍남문3길 1
jn_gaekri cafe jeonju 35.8187 127.1436 1.5 eve | 객리단길|客里团街|Gaekridan-gil|客里団キル | 카페·식당이 모인 골목 · 한옥마을에서 걸어서 약 15분 | Café and restaurant lanes, about 15 min walk from the hanok village | 전주시 완산구 중앙동 객사 일대
jn_deokjin nature jeonju 35.8476 127.1219 1 day | 덕진공원|德津公园|Deokjin Park|徳津公園 | 연꽃 호수 공원 · 여름 연꽃 | Lake park known for summer lotus flowers | 전주시 덕진구 권삼득로 390
ys_yisunsin palace yeosu 34.7383 127.7366 0.5 eve | 이순신광장|李舜臣广场|Yi Sun-sin Square|李舜臣広場 | 구도심 광장 · 거북선 모형, 낭만포차 거리와 가까움 | Old-town square with a turtle-ship model near the night food street | 여수시 중앙동
ys_jinnamgwan palace yeosu 34.7397 127.7369 0.5 day | 진남관|镇南馆|Jinnamgwan Hall|鎮南館 | 조선 수군 전라좌수영의 객사 건물 · 국보 | Joseon naval headquarters guest hall, a national treasure | 여수시 동문로 11
ys_market food yeosu 34.7373 127.7330 1 day | 여수 수산시장|丽水水产市场|Yeosu Fish Market|麗水水産市場 | 회·해산물을 사고 먹는 시장 | Market for fresh seafood and raw fish | 여수시 교동 일대
ys_hamel night yeosu 34.7404 127.7452 0.5 night | 하멜등대|哈梅尔灯塔|Hamel Lighthouse|ハメル灯台 | 빨간 등대 · 밤바다 산책길 | Red lighthouse on the night seaside walk | 여수시 종화동
ys_expo nature yeosu 34.7489 127.7480 1 day | 여수세계박람회장|丽水世博会场|Yeosu Expo Park|麗水博覧会場 | 2012 박람회장 바닷가 공원 · 엑스포역 바로 앞 | 2012 Expo seaside park right by Expo Station | 여수시 박람회길 1
sc_yongsan nature suncheon 34.8610 127.5165 1 eve | 용산전망대|龙山展望台|Yongsan Observatory|龍山展望台 | 순천만 S자 물길과 갈대밭 일몰 전망 | Sunset view of Suncheon Bay's S-shaped channel and reeds | 순천만습지 안 (습지에서 걸어서 약 40분)
sc_songgwang palace suncheon 35.0026 127.2747 1.5 day | 송광사|松广寺|Songgwangsa Temple|松広寺 | 삼보사찰 중 승보사찰 | One of Korea's Three Jewel Temples | 순천시 송광면 송광사안길 100
sc_hwapo nature suncheon 34.8428 127.4851 0.5 am | 화포해변|花浦海边|Hwapo Beach|花浦海辺 | 순천만 갯벌 위로 뜨는 해돋이 | Sunrise over the Suncheon Bay mudflats | 순천시 별량면 화포길
sc_aret food suncheon 34.9454 127.4953 1 am | 순천 아랫장|顺天下场|Suncheon Araetjang Market|順天アレッチャン | 순천 대표 5일장 · 끝자리 2·7일 | Suncheon's main five-day market (dates ending 2 and 7) | 순천시 풍덕동 일대
gn_seongyojang palace gangneung 37.7870 128.8846 1 day | 선교장|船桥庄|Seongyojang House|船橋荘 | 조선 후기 사대부 고택 · 경포호 근처 | Late-Joseon noble family house near Gyeongpo Lake | 강릉시 운정길 63
gn_jeongdongjin nature gangneung 37.6906 129.0336 1 am | 정동진|正东津|Jeongdongjin|正東津 | 기차역 바로 앞 해변 · 해돋이 명소 | Beach right by the station, famous for sunrise | 강릉시 강동면 정동역길 17 (정동진역)
gn_gyeongpoho nature gangneung 37.7972 128.9028 1 day | 경포호|镜浦湖|Gyeongpo Lake|鏡浦湖 | 호수 둘레 산책·자전거길 | Walking and cycling loop around the lake | 강릉시 저동 경포호 일대
gunsan_customs palace gunsan 35.9911 126.7113 0.5 day | 옛 군산세관|旧群山海关|Old Gunsan Customs House|旧群山税関 | 1908년 지은 붉은 벽돌 세관 건물 | Red-brick customs house built in 1908 | 군산시 해망로 244-7
gunsan_wolmyeong nature gunsan 35.9935 126.7110 1 day | 월명공원|月明公园|Wolmyeong Park|月明公園 | 시내와 금강 하구가 보이는 산책 공원 | Hill park with views of the city and Geumgang estuary | 군산시 월명동 일대
mokpo_samhakdo nature mokpo 34.7848 126.3973 1 day | 삼학도|三鹤岛|Samhakdo|三鶴島 | 유달산 건너편 섬 공원 · 산책길 | Island park across from Yudalsan with walking paths | 목포시 산정동 삼학도
danyang_gudambong nature danyang 36.9377 128.2470 1 day | 구담봉|龟潭峰|Gudambong Peak|亀潭峰 | 충주호 위로 솟은 바위 봉우리 · 유람선 전망 | Rocky peak over Chungjuho Lake, seen from cruise boats | 단양군 단성면 장회리
danyang_paragliding fun danyang 36.9674 128.3839 1.5 day | 양방산 패러글라이딩|阳方山滑翔伞|Yangbangsan Paragliding|陽方山パラグライダー | 양방산 활공장 · 단양 시내와 남한강 전망 | Paragliding launch over Danyang town and the Namhangang | 단양군 단양읍 양방산
danyang_seokmun nature danyang 37.0027 128.3433 0.75 day | 석문|石门|Seokmun Stone Gate|石門 | 남한강변 무지개 모양 돌문 · 단양팔경 | Arch-shaped stone gate by the river, one of Danyang's eight views | 단양군 매포읍 하괴리
pohang_bogyeongsa palace pohang 36.2448 129.3206 1.5 day | 보경사|宝镜寺|Bogyeongsa Temple|宝鏡寺 | 내연산 계곡 입구의 절 · 폭포 산책길 | Temple at the mouth of Naeyeonsan's waterfall valley | 포항시 북구 송라면 보경로 523
pohang_songdo nature pohang 36.0356 129.3799 1 eve | 송도해수욕장|松岛海水浴场|Songdo Beach (Pohang)|松島海水浴場 | 시내 가까운 해변 · 바다 위 조형물 | Beach near downtown with a sea sculpture | 포항시 남구 송도동
sokcho_cheongcho nature sokcho 38.1967 128.5882 1 eve | 청초호|青草湖|Cheongchoho Lake|青草湖 | 시내 호수 · 호수 둘레 산책 | Lake in the city with a lakeside walk | 속초시 청초호반로 일대
sokcho_oeongchi nature sokcho 38.1835 128.6091 1 am | 외옹치 바다향기로|外瓮峙海香路|Oeongchi Seaside Trail|外瓮峙海の香り路 | 바다 위 데크 산책길 · 속초해수욕장에서 이어짐 | Seaside boardwalk linked to Sokcho Beach | 속초시 대포동 외옹치항 일대
sokcho_sinheungsa palace sokcho 38.1754 128.4847 1 day | 신흥사|新兴寺|Sinheungsa Temple|新興寺 | 설악산 입구의 절 · 큰 청동 불상 | Temple at the entrance to Seoraksan with a large bronze Buddha | 속초시 설악산로 1137
chuncheon_legoland fun chuncheon 37.8854 127.6973 4 day | 레고랜드 코리아|乐高乐园韩国|Legoland Korea|レゴランド・コリア | 하중도의 레고 테마파크 · 아이와 | Lego theme park on Hajungdo island, for families | 춘천시 하중도길 128
chuncheon_cheongpyeongsa palace chuncheon 37.9862 127.8084 2 day | 청평사|清平寺|Cheongpyeongsa Temple|清平寺 | 소양호에서 배로 건너가는 산속 절 | Mountain temple reached by boat across Soyangho | 춘천시 북산면 청평리
damyang_myeongokheon palace damyang 35.2195 126.9964 0.75 day | 명옥헌원림|鸣玉轩园林|Myeongokheon Garden|鳴玉軒園林 | 연못과 배롱나무가 있는 옛 정원 · 여름 꽃 | Old garden with a pond and crape myrtles, best in summer | 담양군 고서면 후산길 103
gapyeong_homyeong nature gapyeong 37.7489 127.4756 1.5 day | 호명호수|虎鸣湖|Homyeong Lake|虎鳴湖 | 산 위 호수 · 청평 쪽 버스로 올라감 | Hilltop lake reached by bus from Cheongpyeong | 가평군 청평면 호명리
gapyeong_yongchu nature gapyeong 37.8621 127.4669 1.5 day | 용추계곡|龙湫溪谷|Yongchu Valley|龍湫渓谷 | 맑은 물이 흐르는 계곡 산책길 · 여름 물놀이 | Clear-water valley trail, popular in summer | 가평군 가평읍 승안리
gapyeong_cheongpyeong nature gapyeong 37.7270 127.4400 1 eve | 청평호|清平湖|Cheongpyeong Lake|清平湖 | 수상레저와 호숫가 카페 · 북한강 | Lake on the Bukhangang for water sports and lakeside cafés | 가평군 청평면 일대
wonju_parkkyongni palace wonju 37.3223 127.9596 1 day | 박경리문학공원|朴景利文学公园|Park Kyong-ni Literature Park|朴景利文学公園 | 소설 '토지' 작가의 옛집과 정원 | Former home and garden of the author of Toji | 원주시 토지길 1
paju_byeokchoji nature paju 37.8008 126.8752 2 day | 벽초지수목원|碧草池树木园|Byeokchoji Arboretum|碧草池樹木園 | 연못과 정원이 있는 수목원 | Arboretum with ponds and themed gardens | 파주시 광탄면 부흥로 242
paju_provence shop paju 37.7914 126.6846 1.5 eve | 프로방스마을|普罗旺斯村|Provence Village|プロヴァンス村 | 알록달록한 건물의 쇼핑·식당 마을 | Colourful village of shops and restaurants | 파주시 탄현면 새오리로 69
paju_odusan palace paju 37.7728 126.6776 1 day | 오두산 통일전망대|乌头山统一展望台|Odusan Unification Observatory|烏頭山統一展望台 | 한강 건너 북한 땅을 보는 전망대 | Observatory looking across the river to North Korea | 파주시 탄현면 필승로 369
suwon_banghwa palace suwon 37.2880 127.0190 0.5 eve | 방화수류정|访花随柳亭|Banghwasuryujeong Pavilion|訪花随柳亭 | 수원화성 동북쪽 정자 · 용연 연못 야경 | Pavilion on Hwaseong's north-east corner by Yongyeon pond | 수원시 팔달구 수원천로392번길
suwon_janganmun palace suwon 37.2888 127.0142 0.3 eve | 장안문|长安门|Janganmun Gate|長安門 | 수원화성의 북쪽 정문 | North main gate of Hwaseong Fortress | 수원시 팔달구 정조로 911
suwon_gwanggyo nature suwon 37.2834 127.0665 1 eve | 광교호수공원|光教湖水公园|Gwanggyo Lake Park|光教湖水公園 | 두 호수를 잇는 큰 공원 · 야경 | Large park joining two lakes, lit at night | 수원시 영통구 광교호수로 57
jecheon_bakdaljae nature jecheon 37.1437 128.0374 0.5 day | 박달재|朴达岭|Bakdaljae Pass|朴達峠 | 노래로 알려진 고개 · 목각 공원 | Mountain pass known from a folk song, with wood carvings | 제천시 백운면 평동리
jecheon_monorail fun jecheon 37.0049 128.1388 1.5 day | 청풍호 관광모노레일|清风湖观光单轨|Cheongpungho Monorail|清風湖観光モノレール | 비봉산 정상까지 오르는 모노레일 · 호수 전망 | Monorail up Bibongsan for lake views | 제천시 청풍면 문화재길 166
jecheon_jeongbangsa palace jecheon 36.9989 128.2077 1 day | 정방사|净芳寺|Jeongbangsa Temple|浄芳寺 | 절벽에 붙은 작은 절 · 청풍호 전망 | Small cliffside temple with lake views | 제천시 수산면 옥순봉로12길
buyeo_nakhwaam palace buyeo 36.2924 126.9122 0.75 day | 낙화암·고란사|落花岩·皋兰寺|Nakhwaam Rock & Goransa|落花岩・皐蘭寺 | 부소산 끝 백마강 절벽과 작은 절 | Cliff over the Baengmagang and a small temple at Busosan's end | 부여군 부여읍 쌍북리
buyeo_gudeurae fun buyeo 36.2899 126.9072 1 day | 구드래나루터|九德来渡口|Gudeurae Ferry Pier|クドゥレ渡し場 | 백마강 황포돛배 타는 곳 | Pier for sailboat rides on the Baengmagang | 부여군 부여읍 나루터로 72
namwon_baemsagol nature namwon 35.3980 127.5760 2 day | 지리산 뱀사골|智异山蛇谷|Baemsagol Valley, Jirisan|智異山ペムサゴル | 지리산 계곡 산책길 · 가을 단풍 | Jirisan valley trail, best in autumn | 남원시 산내면 부운리
namwon_baraebong nature namwon 35.4216 127.5761 3 am | 지리산 바래봉|智异山钵来峰|Baraebong Peak, Jirisan|智異山パレボン | 봄 철쭉으로 알려진 봉우리 | Peak known for spring azaleas | 남원시 운봉읍 용산리
namwon_gyoryong palace namwon 35.4283 127.3641 1 day | 교룡산성|蛟龙山城|Gyoryongsanseong Fortress|蛟龍山城 | 남원 시내 뒤 옛 산성 · 선국사 | Old mountain fortress behind Namwon with Seonguksa | 남원시 산곡동
gyeongju_yangdong palace gyeongju 35.9958 129.2541 1.5 day | 양동마을|良洞村|Yangdong Village|良洞村 | 유네스코 세계유산 양반 마을 | UNESCO-listed village of noble clan houses | 경주시 강동면 양동마을길 134
gyeongju_woljeonggyo night gyeongju 35.8293 129.2181 0.5 night | 월정교|月精桥|Woljeonggyo Bridge|月精橋 | 복원한 신라 다리 · 밤 조명 | Restored Silla bridge, lit up at night | 경주시 교동 274
daegu_donghwasa palace daegu 35.9927 128.7047 1.5 day | 동화사|桐华寺|Donghwasa Temple|桐華寺 | 팔공산 기슭의 큰 절 · 대형 석불 | Large temple on Palgongsan with a giant stone Buddha | 대구시 동구 동화사1길 1
daegu_arboretum nature daegu 35.7987 128.5243 1.5 day | 대구수목원|大邱树木园|Daegu Arboretum|大邱樹木園 | 옛 쓰레기 매립장을 바꾼 수목원 | Arboretum built on a former landfill | 대구시 달서구 화암로 342
tongyeong_parkkyongni palace tongyeong 34.8021 128.4039 1 day | 박경리기념관|朴景利纪念馆|Park Kyong-ni Memorial Hall|朴景利記念館 | 통영 출신 작가 박경리 기념관 | Memorial hall for Tongyeong-born author Park Kyong-ni | 통영시 산양읍 산양중앙로 173
tongyeong_ganguan night tongyeong 34.8437 128.4239 1 night | 강구안|江口岸|Gangguan Harbour|江口岸 | 중앙시장 앞 항구 산책 · 거북선 모형 | Harbour walk by the central market with a turtle-ship model | 통영시 중앙동 강구안
ulsan_bangucheon palace ulsan 35.6084 129.1739 1.5 day | 반구천 암각화|盘龟川岩刻画|Bangucheon Petroglyphs|盤亀川岩刻画 | 선사시대 고래 그림 바위 · 유네스코 세계유산 | Prehistoric rock carvings of whales, a UNESCO World Heritage Site | 울산시 울주군 언양읍 대곡리
ulsan_seuldo nature ulsan 35.4780 129.4312 0.75 eve | 슬도|瑟岛|Seuldo Island|瑟島 | 방어진 끝 작은 섬 · 등대와 바다 산책 | Small island at Bangeojin's tip with a lighthouse walk | 울산시 동구 방어동
incheon_wolmi nature incheon 37.4723 126.6072 1.5 day | 월미공원|月尾公园|Wolmi Park|月尾公園 | 월미산 둘레 숲길 · 전망대 | Forest paths and lookout on Wolmisan | 인천시 중구 월미로 131-22
incheon_grandpark nature incheon 37.4553 126.7589 2 day | 인천대공원|仁川大公园|Incheon Grand Park|仁川大公園 | 수목원과 호수가 있는 큰 공원 | Large park with an arboretum and lake | 인천시 남동구 무네미로 236
andong_buyongdae nature andong 36.5428 128.5164 0.75 day | 부용대|芙蓉台|Buyongdae Cliff|芙蓉台 | 하회마을이 내려다보이는 강 건너 절벽 | Cliff across the river overlooking Hahoe Village | 안동시 풍천면 광덕리
andong_imcheonggak palace andong 36.5652 128.7449 0.5 day | 임청각|临清阁|Imcheonggak House|臨清閣 | 독립운동가 이상룡의 옛집 | Historic home of independence activist Yi Sang-ryong | 안동시 임청각길 63
namhae_mijo nature namhae 34.7119 128.0463 1 day | 미조항|弥助港|Mijo Port|弥助港 | 멸치·갈치 어항 · 남해 남쪽 끝 | Anchovy and hairtail fishing port at Namhae's southern tip | 남해군 미조면 미조리
daejeon_daedong nature daejeon 36.3322 127.4516 1 eve | 대동하늘공원|大东天空公园|Daedong Sky Park|大東空公園 | 벽화 마을 언덕 위 풍차와 시내 야경 | Windmill on a mural-village hill with city night views | 대전시 동구 동대전로110번길 182
daejeon_oworld fun daejeon 36.2900 127.3950 3 day | 대전 오월드|大田O世界|Daejeon O-World|大田Oワールド | 동물원과 놀이공원 · 아이와 | Zoo and amusement park for families | 대전시 중구 사정공원로 70
cheongju_goinswae palace cheongju 36.6441 127.4715 1 day | 청주고인쇄박물관|清州古印刷博物馆|Cheongju Early Printing Museum|清州古印刷博物館 | 직지와 금속활자 인쇄 박물관 | Museum of Jikji and early metal-type printing | 청주시 흥덕구 직지대로 713
cheongju_jeongbuk nature cheongju 36.6885 127.4554 0.75 eve | 정북동 토성|井北洞土城|Jeongbuk-dong Earthen Fortress|井北洞土城 | 들판 위 옛 흙성 · 노을 명소 | Ancient earthen fortress in the fields, known for sunsets | 청주시 청원구 정북동
pocheon_baegun nature pocheon 38.0708 127.4062 1.5 day | 백운계곡|白云溪谷|Baegun Valley|白雲渓谷 | 여름 물놀이 계곡 · 이동갈비마을 근처 | Summer swimming valley near Idong galbi village | 포천시 이동면 도평리
asan_jijunghae shop asan 36.7966 127.0617 1 eve | 지중해마을|地中海村|Jijunghae Village|地中海村 | 흰 벽 건물의 카페·상점 거리 | White-walled café and shop street | 아산시 탕정면 탕정면로8번길
asan_pinnacle nature asan 36.8738 126.9275 1.5 day | 피나클랜드|皮纳克乐园|Pinnacle Land|ピナクルランド | 옛 채석장을 꾸민 정원 | Gardens built on a former quarry | 아산시 영인면 월선길 20-42
busan_kkangtong food busan 35.1016 129.0263 1 night | 부평깡통시장 야시장|富平罐头市场夜市|Bupyeong Kkangtong Night Market|富平カントン市場夜市 | 저녁에 열리는 길거리 음식 야시장 | Evening street-food night market | 부산시 중구 부평1길 48
busan_haeundaemarket food busan 35.1623 129.1632 1 eve | 해운대시장|海云台市场|Haeundae Market|海雲台市場 | 해수욕장 가까운 먹자 시장 · 떡볶이·회 | Food market near the beach: tteokbokki and raw fish | 부산시 해운대구 구남로41번길
busan_millak food busan 35.1530 129.1330 1.5 dinner | 민락 회센터|民乐生鱼片中心|Millak Raw Fish Center|民楽刺身センター | 광안대교가 보이는 회·해산물 시장 | Raw-fish market facing Gwangan Bridge | 부산시 수영구 민락수변로
busan_gijang food busan 35.2435 129.2152 1 day | 기장시장|机张市场|Gijang Market|機張市場 | 대게·해산물 시장 | Market for snow crab and seafood | 부산시 기장군 기장읍 읍내로104번길
busan_daebyeon food busan 35.2270 129.2290 1 day | 대변항|大边港|Daebyeon Port|大辺港 | 멸치 항구 · 멸치회·멸치쌈밥 | Anchovy port known for anchovy dishes | 부산시 기장군 기장읍 대변리
busan_gupo food busan 35.2096 129.0029 1 day | 구포시장|龟浦市场|Gupo Market|亀浦市場 | 부산 북쪽의 큰 전통시장 · 국수 | Big traditional market in north Busan | 부산시 북구 구포시장1길
busan_seomyeonug shop busan 35.1570 129.0590 1.5 eve | 서면 지하상가|西面地下商街|Seomyeon Underground Shopping Center|西面地下街 | 서면역에 이어진 지하 쇼핑가 | Underground shopping arcade linked to Seomyeon Station | 부산시 부산진구 중앙대로 지하
busan_gwangbok shop busan 35.0990 129.0313 1.5 day | 광복로 패션거리|光复路时尚街|Gwangbok-ro Fashion Street|光復路ファッション通り | 남포동 쇼핑 거리 · 국제시장 옆 | Nampo-dong shopping street next to Gukje Market | 부산시 중구 광복로
busan_outlet shop busan 35.1923 129.2126 2 day | 롯데프리미엄아울렛 동부산점|乐天名品奥特莱斯东釜山店|Lotte Premium Outlets Dongbusan|ロッテプレミアムアウトレット東釜山 | 기장 바닷가의 대형 아울렛 | Large outlet mall near the Gijang coast | 부산시 기장군 기장읍 기장해안로 147
jeju_olle food jeju 33.2502 126.5636 1 day | 서귀포매일올레시장|西归浦每日偶来市场|Seogwipo Maeil Olle Market|西帰浦毎日オルレ市場 | 서귀포 시내 상설시장 · 회·간식 | Seogwipo's daily market for seafood and snacks | 제주 서귀포시 중앙로62번길 18
jeju_noodle food jeju 33.5070 126.5290 1 lunch | 국수문화거리|面条文化街|Noodle Culture Street|麺文化通り | 고기국수 가게가 모인 거리 | Street of pork-noodle-soup restaurants | 제주시 삼성로 일대
jeju_minsok food jeju 33.4932 126.4753 1 am | 제주민속오일시장|济州民俗五日市场|Jeju Folk Five-day Market|済州民俗五日市場 | 끝자리 2·7일에 열리는 큰 5일장 | Big five-day market on dates ending 2 and 7 | 제주시 오일장서길 26
jeju_hallim food jeju 33.4120 126.2640 1 am | 한림민속오일시장|翰林民俗五日市场|Hallim Five-day Market|翰林五日市場 | 서쪽 해안 마을의 5일장 · 끝자리 4·9일 | West-coast five-day market on dates ending 4 and 9 | 제주시 한림읍 한림상로 4
jeju_moseulpo food jeju 33.2164 126.2503 1 day | 모슬포항|摹瑟浦港|Moseulpo Port|摹瑟浦港 | 겨울 방어로 알려진 항구 | Port known for winter yellowtail | 서귀포시 대정읍 하모리
jeju_chilseong shop jeju 33.5130 126.5260 1 eve | 칠성로 쇼핑거리|七星路购物街|Chilseong-ro Shopping Street|七星路ショッピング通り | 제주 구도심 쇼핑 거리 | Shopping street in Jeju's old town | 제주시 칠성로길
jeju_nuwe shop jeju 33.4889 126.4909 1 eve | 누웨마루거리|努维玛鲁街|Nuwemaru Street|ヌウェマル通り | 신제주의 식당·상점 거리 | Street of shops and restaurants in New Jeju | 제주시 연동 일대
jeju_underground shop jeju 33.5110 126.5240 1 day | 중앙로 지하상가|中央路地下商街|Jungang-ro Underground Shopping Center|中央路地下街 | 구도심 지하 쇼핑가 | Underground shopping arcade in the old town | 제주시 중앙로 지하
jeju_ijungseop shop jeju 33.2470 126.5640 1 day | 이중섭거리|李仲燮街|Lee Jung-seop Street|李仲燮通り | 화가 이중섭 거처 · 공방·소품 가게 거리 | Street of craft shops by painter Lee Jung-seop's home | 서귀포시 이중섭로
seoul_tongin food seoul 37.5808 126.9700 1 lunch | 통인시장|通仁市场|Tongin Market|通仁市場 | 엽전 도시락으로 반찬을 골라 먹는 시장 | Market where you buy side dishes with brass coins | 서울시 종로구 자하문로15길 18
seoul_sindang food seoul 37.5640 127.0170 1 dinner | 신당동 떡볶이 타운|新堂洞炒年糕街|Sindang-dong Tteokbokki Town|新堂洞トッポッキタウン | 즉석 떡볶이 가게가 모인 골목 | Alley of tteokbokki restaurants | 서울시 중구 마장로35길
seoul_nogari food seoul 37.5660 126.9910 1 night | 을지로 노가리 골목|乙支路明太鱼干胡同|Euljiro Nogari Alley|乙支路ノガリ横丁 | 노가리와 맥주를 파는 노천 골목 | Open-air alley of dried pollack and beer | 서울시 중구 을지로13길
gyeongju_jungang food gyeongju 35.8426 129.2085 1 night dinner | 경주 중앙시장 야시장|庆州中央市场夜市|Gyeongju Jungang Night Market|慶州中央市場夜市 | 저녁에 열리는 시장 먹거리 야시장 | Evening food stalls in the central market | 경주시 금성로 295
gyeongju_seongdong food gyeongju 35.8441 129.2195 1 day lunch | 경주 성동시장|庆州城东市场|Gyeongju Seongdong Market|慶州城東市場 | 경주역 앞 시장 · 한식 뷔페 골목 | Market by old Gyeongju Station with buffet stalls | 경주시 원화로 281
gyeongju_gampo food gyeongju 35.8060 129.5040 1 day | 감포항|甘浦港|Gampo Port|甘浦港 | 동해안 항구 · 회·해산물 | East-coast port for raw fish and seafood | 경주시 감포읍 감포로
gangneung_sacheon food gangneung 37.8430 128.8733 1 day lunch | 사천진항 물회 거리|沙川津港水拌生鱼片街|Sacheonjin Port Mulhoe Street|沙川津港ムルフェ通り | 물회 식당이 모인 바닷가 | Seaside street of cold raw-fish soup restaurants | 강릉시 사천면 사천진리
gangneung_gangmun cafe gangneung 37.7958 128.9183 1 day | 강문해변 카페거리|江门海边咖啡街|Gangmun Beach Café Street|江門海辺カフェ通り | 바다 앞 카페가 늘어선 해변 | Beach lined with seaside cafés | 강릉시 창해로 일대
jeonju_nambu food jeonju 35.8136 127.1460 1.5 night dinner | 남부시장 야시장|南部市场夜市|Nambu Night Market|南部市場夜市 | 금·토 저녁 길거리 음식 야시장 · 콩나물국밥 | Friday–Saturday night market; bean-sprout soup by day | 전주시 완산구 풍남문1길 19-3
jeonju_makgeolli food jeonju 35.8030 127.1180 1.5 day dinner | 삼천동 막걸리골목|三川洞米酒胡同|Samcheon-dong Makgeolli Alley|三川洞マッコリ横丁 | 막걸리 주전자에 안주가 깔리는 골목 | Alley where makgeolli kettles come with many side dishes | 전주시 완산구 삼천동
jeonju_taejoro food jeonju 35.8150 127.1516 1 day | 한옥마을 태조로 먹거리|韩屋村太祖路小吃|Taejo-ro Street Food, Hanok Village|韓屋村太祖路の食べ歩き | 한옥마을 큰길의 간식·길거리 음식 | Snacks along the hanok village main street | 전주시 완산구 태조로
jeonju_jungang food jeonju 35.8244 127.1415 1 day lunch | 전주 중앙시장|全州中央市场|Jeonju Jungang Market|全州中央市場 | 시내 전통시장 · 국밥·분식 | Downtown market for soups and snacks | 전주시 완산구 태평동
yeosu_pocha food yeosu 34.7380 127.7400 1.5 night dinner | 여수 낭만포차 거리|丽水浪漫大排档街|Yeosu Romantic Pocha Street|麗水ロマン屋台通り | 바다 앞 포장마차 · 해물삼합 | Seaside tent bars known for seafood platters | 여수시 하멜로 일대
yeosu_seosi food yeosu 34.7410 127.7310 1 am | 여수 서시장|丽水西市场|Yeosu Seo Market|麗水西市場 | 구도심 전통시장 · 갓김치·해산물 | Old-town market for mustard-leaf kimchi and seafood | 여수시 서교동
yeosu_gejang food yeosu 34.7370 127.7260 1 day lunch | 봉산동 게장골목|凤山洞酱蟹胡同|Bongsan-dong Gejang Alley|鳳山洞ケジャン横丁 | 게장 백반 식당이 모인 골목 | Alley of soy-marinated crab set-meal restaurants | 여수시 봉산동
gunsan_susan food gunsan 35.9941 126.7053 1 day lunch | 군산 수산물종합센터|群山水产品综合中心|Gunsan Seafood Center|群山水産物総合センター | 꽃게·회를 사고 먹는 수산시장 | Fish market for crab and raw fish | 군산시 금암동
gunsan_sinyeong food gunsan 35.9870 126.7140 0.75 am | 군산 신영시장|群山新荣市场|Gunsan Sinyeong Market|群山新栄市場 | 근대거리 가까운 아침 시장 | Morning market near the modern-history streets | 군산시 중앙로
mokpo_jungang food mokpo 34.8043 126.3929 1 am | 목포 동부시장|木浦东部市场|Mokpo Dongbu Market|木浦東部市場 | 구도심 상설시장 | Daily market in the old town | 목포시 산정동
danyang_maneul food danyang 36.9840 128.3660 1 day lunch | 단양 마늘 음식 거리|丹阳大蒜美食街|Danyang Garlic Food Street|丹陽ニンニク料理通り | 마늘떡갈비·마늘순대 식당가 | Restaurants serving garlic galbi and garlic sundae | 단양군 단양읍 도전리
danyang_ssogari food danyang 36.9806 128.3704 1 day dinner | 단양 쏘가리 매운탕 거리|丹阳鳜鱼辣汤街|Danyang Mandarin-fish Stew Street|丹陽ソガリ鍋通り | 남한강 민물매운탕 식당가 | Riverside restaurants for spicy freshwater-fish stew | 단양군 단양읍 수변로
pohang_guryongpo food pohang 35.9872 129.5556 1 day lunch | 구룡포항 과메기 거리|九龙浦港鲱鱼干街|Guryongpo Gwamegi Street|九龍浦クァメギ通り | 겨울 과메기·대게 항구 | Port known for winter half-dried herring and snow crab | 포항시 남구 구룡포읍
pohang_yeongildae cafe pohang 36.0560 129.3778 1 eve | 영일대 해변 카페거리|迎日台海边咖啡街|Yeongildae Beach Café Street|迎日台海辺カフェ通り | 바다 앞 카페·식당 거리 | Seafront strip of cafés and restaurants | 포항시 북구 두호동
sokcho_abai food sokcho 38.2019 128.5935 1 day lunch | 아바이마을 순대 거리|阿爸伊村米肠街|Abai Village Sundae Street|アバイ村スンデ通り | 오징어순대·아바이순대 식당 | Restaurants for squid sundae and Abai sundae | 속초시 청호동
sokcho_dongmyeong food sokcho 38.2110 128.6000 1 am | 동명항|东明港|Dongmyeong Port|東明港 | 활어·회센터가 있는 작은 항구 | Small port with a raw-fish market | 속초시 동명동
daegu_makchang food daegu 35.8392 128.5738 1.5 day dinner | 대구 막창 골목(안지랑)|大邱烤猪大肠胡同|Anjirang Makchang Alley|大邱マクチャン横丁 | 막창구이 식당이 모인 골목 | Alley of grilled pork intestine restaurants | 대구시 남구 대명동 안지랑골목
daegu_ttangttang food daegu 35.8835 128.6196 1 day dinner | 평화시장 닭똥집 골목|平和市场鸡胗胡同|Pyeonghwa Market Chicken Gizzard Alley|平和市場砂肝横丁 | 닭똥집 튀김 골목 | Alley of fried chicken gizzards | 대구시 동구 신암동
daegu_seomun food daegu 35.8694 128.5807 1 night | 서문시장 야시장|西门市场夜市|Seomun Night Market|西門市場夜市 | 저녁 길거리 음식 야시장 | Evening street-food night market | 대구시 중구 큰장로26길
daegu_bongridan cafe daegu 35.8632 128.5976 1 day | 봉리단길|凤里团街|Bongridan-gil|鳳里団キル | 카페·식당 골목 | Lanes of cafés and eateries | 대구시 중구 봉산동
daegu_samdeok cafe daegu 35.8650 128.6044 1 day | 삼덕동 카페 골목|三德洞咖啡胡同|Samdeok-dong Café Lanes|三徳洞カフェ横丁 | 동성로 옆 주택가 카페 | Café lanes in old houses near Dongseong-ro | 대구시 중구 삼덕동
chuncheon_makguksu food chuncheon 37.9150 127.7680 1 day lunch | 샘밭 막국수 거리|泉田荞麦冷面街|Saembat Makguksu Street|セムバッ・マックッス通り | 막국수 식당이 모인 동네 | Area known for buckwheat noodle restaurants | 춘천시 신북읍 천전리
chuncheon_jungang food chuncheon 37.8800 127.7270 1 am | 춘천 중앙시장|春川中央市场|Chuncheon Jungang Market|春川中央市場 | 명동 옆 전통시장 | Traditional market next to Myeong-dong | 춘천시 중앙로
tongyeong_seoho food tongyeong 34.8430 128.4200 1 am | 서호시장|西湖市场|Seoho Market|西湖市場 | 아침 시락국·충무김밥 시장 | Morning market for fish soup and Chungmu gimbap | 통영시 새터길
tongyeong_jungangdocks food tongyeong 34.8440 128.4250 1 day dinner | 통영 다찌 거리|统营多吉酒馆街|Tongyeong Dachi Bars|統営ダチ酒場 | 술을 시키면 해산물 안주가 나오는 다찌집 동네 | Bars where seafood dishes come with each drink order | 통영시 항남동 일대
tongyeong_dongpirang cafe tongyeong 34.8460 128.4270 1 day | 동피랑 카페|东皮朗咖啡|Dongpirang Cafés|東ピラン カフェ | 벽화마을 언덕의 작은 카페 | Small cafés on the mural village hill | 통영시 동피랑1길
ulsan_jangsaengpo food ulsan 35.5022 129.3687 1 day dinner | 장생포 고래고기 거리|长生浦鲸鱼肉街|Jangsaengpo Whale Meat Street|長生浦鯨肉通り | 고래문화특구의 고래고기 식당 | Whale-meat restaurants in the whale culture district | 울산시 남구 장생포고래로
ulsan_seongnam food ulsan 35.5547 129.3249 1 night | 울산 중앙시장 큰애기야시장|蔚山中央市场夜市|Ulsan Jungang Night Market|蔚山中央市場夜市 | 구도심 야시장 | Night market in the old town | 울산시 중구 성남동
damyang_market food damyang 35.3226 126.9805 0.75 am | 담양 죽물시장(전통시장)|潭阳竹物市场|Damyang Market|潭陽市場 | 대나무 공예와 시장 | Traditional market with bamboo crafts | 담양군 담양읍 객사리
incheon_yeonan food incheon 37.4630 126.6000 1 day lunch | 연안부두 어시장|沿岸码头鱼市|Yeonan Pier Fish Market|沿岸埠頭魚市場 | 회·해산물 시장 | Market for raw fish and seafood | 인천시 중구 연안부두로
incheon_dongincheon cafe incheon 37.4720 126.6273 1 day | 개항로 카페 거리|开港路咖啡街|Gaehang-ro Cafés|開港路カフェ | 옛 건물을 고친 카페 거리 | Cafés in restored old buildings | 인천시 중구 개항로
andong_gangod food andong 36.5766 128.7609 1 day dinner | 안동 간고등어·헛제삿밥 거리|安东腌青花鱼街|Andong Salted Mackerel Street|安東塩サバ通り | 간고등어·헛제삿밥 식당 | Restaurants for salted mackerel and heotjesatbap | 안동시 상아동 월영교 일대
andong_singsi food andong 36.5641 128.7240 1 am | 안동 신시장|安东新市场|Andong Sin Market|安東新市場 | 시내 전통시장 | Downtown traditional market | 안동시 경동로
namhae_myeolchi food namhae 34.7119 128.0463 1 day lunch | 미조 멸치쌈밥 거리|弥助凤尾鱼包饭街|Mijo Anchovy Ssambap Street|弥助イワシサムパプ通り | 멸치쌈밥·갈치 식당가 | Restaurants for anchovy wraps and hairtail | 남해군 미조면
namhae_german cafe namhae 34.7992 128.0401 1 day | 독일마을 카페|德国村咖啡|German Village Cafés|ドイツ村カフェ | 바다 전망 카페·소시지 가게 | Sea-view cafés and sausage shops | 남해군 삼동면 독일로
daejeon_bread shop daejeon 36.3285 127.4282 1 day | 대전 은행동 으능정이 거리|大田银杏洞街|Eunhaeng-dong Euneungjeongi Street|大田銀杏洞ストリート | 빵집·상점이 모인 원도심 거리 | Old-downtown street of bakeries and shops | 대전시 중구 은행동
daejeon_soje cafe daejeon 36.3351 127.4387 1 day | 소제동 카페 거리|苏堤洞咖啡街|Soje-dong Café Street|蘇堤洞カフェ通り | 옛 철도관사촌을 고친 카페 | Cafés in old railway officials' houses | 대전시 동구 소제동
daejeon_dunsan food daejeon 36.3543 127.3890 1 day dinner | 둔산동 먹자골목|屯山洞美食胡同|Dunsan-dong Food Alley|屯山洞グルメ横丁 | 신도심 식당·술집 거리 | Restaurant and bar streets in the new downtown | 대전시 서구 둔산동
wonju_mandu food wonju 37.3501 127.9499 1 day lunch | 원주 만두골목|原州饺子胡同|Wonju Mandu Alley|原州マンドゥ横丁 | 중앙시장 옆 만두 가게 골목 | Dumpling alley next to the central market | 원주시 중앙시장 일대
cheongju_suamgol cafe cheongju 36.6459 127.4955 1 day | 수암골 카페 거리|水岩谷咖啡街|Suamgol Café Street|水岩谷カフェ通り | 벽화마을 언덕의 전망 카페 | View cafés on a mural-village hill | 청주시 상당구 수동
cheongju_yukgeori food cheongju 36.6276 127.4893 1 am | 육거리 시장 먹자골목|六岔路市场小吃|Yukgeori Market Food Alley|六叉路市場グルメ横丁 | 순대·전·국밥 먹거리 | Market alley for sundae, pancakes and soup | 청주시 상당구 남주동
paju_imjingak food paju 37.8894 126.7435 1 day lunch | 임진각 장어 거리|临津阁鳗鱼街|Imjingak Eel Street|臨津閣ウナギ通り | 장어구이 식당이 모인 곳 | Grilled-eel restaurants near Imjingak | 파주시 문산읍 마정리
paju_cafe cafe paju 37.6994 126.6840 1 day | 출판도시 카페|出版城咖啡|Paju Book City Cafés|出版都市カフェ | 책방·카페가 있는 출판도시 | Book-filled cafés in Paju Book City | 파주시 회동길
suncheon_gukbap food suncheon 34.9588 127.4852 1 day lunch | 웃장 국밥 거리|上场汤饭街|Utjang Gukbap Street|ウッチャン クッパ通り | 국밥집이 모인 웃장 | Gukbap restaurants around Utjang market | 순천시 북문길
suwon_galbi food suwon 37.2700 127.0370 1.5 day dinner | 수원 왕갈비 거리|水原排骨街|Suwon Galbi Street|水原カルビ通り | 수원 왕갈비 식당가 | Restaurants for Suwon's big marinated ribs | 수원시 팔달구 인계동 일대
suwon_haenggung cafe suwon 37.2840 127.0126 1 day | 행리단길 카페|行理团街咖啡|Haengridan-gil Cafés|行理団キル カフェ | 화성 성곽 안 카페 골목 | Café lanes inside the fortress walls | 수원시 팔달구 신풍동·장안동
jecheon_market food jecheon 37.1367 128.2113 1 day dinner | 제천 빨간오뎅·중앙시장 먹거리|堤川红鱼糕|Jecheon Red Fishcake & Market Food|堤川赤おでん | 매운 빨간오뎅으로 알려진 시장 먹거리 | Market food known for spicy red fishcakes | 제천시 중앙로
pocheon_sanjeong food pocheon 38.0710 127.3210 1 day lunch | 산정호수 먹거리촌|山井湖美食村|Sanjeong Lake Food Village|山井湖グルメ村 | 호수 입구 식당가 · 손두부 | Restaurant village at the lake entrance | 포천시 영북면 산정리
buyeo_market food buyeo 36.2780 126.9100 0.75 am | 부여 중앙시장|扶余中央市场|Buyeo Jungang Market|扶余中央市場 | 읍내 전통시장 | Town traditional market | 부여군 부여읍 중앙로
buyeo_cafe cafe buyeo 36.2745 126.8875 1 day | 규암 자온길 카페|窥岩紫温街咖啡|Gyuam Jaon-gil Cafés|窺岩チャオンキル カフェ | 옛 마을을 고친 책방·카페 | Bookshop and cafés in a restored village | 부여군 규암면 규암리
namwon_market food namwon 35.4100 127.3880 1 am | 남원 공설시장|南原公设市场|Namwon Market|南原公設市場 | 시내 5일장(끝자리 4·9일) | Town five-day market (dates ending 4 and 9) | 남원시 용성로
geoje_windhill nature geoje 34.7433 128.6633 1 day | 바람의 언덕|风之丘|Windy Hill|風の丘 | 풍차가 선 바닷가 언덕 · 도장포 | Seaside hill with a windmill at Dojangpo | 거제시 남부면 갈곶리
geoje_oedo nature geoje 34.7693 128.7119 3 day | 외도 보타니아|外岛植物园|Oedo Botania|外島ボタニア | 배로 가는 섬 정원 · 유람선 | Island garden reached by cruise boat | 거제시 일운면 외도길 17
geoje_hakdong nature geoje 34.7750 128.6390 1 day | 학동흑진주몽돌해변|鹤洞黑珍珠卵石海滩|Hakdong Black Pearl Pebble Beach|鶴洞黒真珠モンドル海辺 | 검은 몽돌이 깔린 해변 | Beach of smooth black pebbles | 거제시 동부면 학동리
geoje_sinseondae nature geoje 34.7360 128.6650 0.5 eve | 신선대|神仙台|Sinseondae|神仙台 | 바다 위 바위 전망대 · 바람의 언덕 옆 | Seaside rock lookout next to Windy Hill | 거제시 남부면 갈곶리
geoje_haegeumgang nature geoje 34.7327 128.6840 1 day | 해금강|海金刚|Haegeumgang|海金剛 | 바다 위 바위섬 절경 · 유람선 | Sea-rock islets seen from boats | 거제시 남부면 갈곶리
geoje_pow palace geoje 34.8810 128.6250 1.5 day | 거제도 포로수용소 유적공원|巨济岛战俘营遗址公园|Geoje POW Camp Historic Park|巨済島捕虜収容所遺跡公園 | 6·25 전쟁 포로수용소를 재현한 공원 | Park recreating the Korean War prisoner camp | 거제시 계룡로 61
geoje_maemi palace geoje 34.9682 128.7051 0.75 day | 매미성|蝉城|Maemi Castle|メミ城 | 한 사람이 쌓은 바닷가 돌성 | Seaside stone wall built by one man | 거제시 장목면 복항길
geoje_gohyeon food geoje 34.8864 128.6226 1 am | 고현시장|古县市场|Gohyeon Market|古県市場 | 거제 시내 큰 전통시장 | Main traditional market in Geoje | 거제시 고현동
geoje_jangseungpo food geoje 34.8680 128.7290 1 lunch | 장승포항|长承浦港|Jangseungpo Port|長承浦港 | 해산물 식당이 모인 항구 | Port with seafood restaurants | 거제시 장승포동
geoje_oepo food geoje 34.9440 128.7230 1 lunch | 외포항|外浦港|Oepo Port|外浦港 | 겨울 대구로 알려진 항구 | Port known for winter cod | 거제시 장목면 외포리
yangyang_naksansa palace yangyang 38.1245 128.6291 1.5 am | 낙산사|洛山寺|Naksansa Temple|洛山寺 | 바닷가 절벽 위 절 · 홍련암 | Clifftop seaside temple with Hongnyeonam | 양양군 강현면 낙산사로 100
yangyang_naksanbeach nature yangyang 38.1156 128.6360 1 day | 낙산해수욕장|洛山海水浴场|Naksan Beach|洛山海水浴場 | 넓은 모래 해변 | Wide sandy beach | 양양군 강현면 주청리
yangyang_hajodae nature yangyang 38.0231 128.7252 0.75 day | 하조대|河赵台|Hajodae|河趙台 | 바다 위 바위 절벽과 정자 | Rocky sea cliff with a pavilion | 양양군 현북면 하광정리
yangyang_surfy fun yangyang 38.0300 128.7140 2 day | 서피비치|冲浪海滩|Surfyy Beach|サーフィービーチ | 서핑 강습과 해변 바 | Surf lessons and beach bars | 양양군 현북면 하광정리
yangyang_jukdo nature yangyang 37.9756 128.7596 1 day | 죽도해변|竹岛海边|Jukdo Beach|竹島海辺 | 서핑 해변 · 죽도정 | Surf beach with Jukdo pavilion | 양양군 현남면 시변리
yangyang_hyuhyuam palace yangyang 37.9629 128.7653 0.75 am | 휴휴암|休休庵|Hyuhyuam Hermitage|休休庵 | 바닷가 바위 위 작은 절 | Small temple on seaside rocks | 양양군 현남면 광진리
yangyang_market food yangyang 38.0750 128.6190 1 am | 양양전통시장|襄阳传统市场|Yangyang Market|襄陽伝統市場 | 5일장(끝자리 4·9일) | Five-day market (dates ending 4 and 9) | 양양군 양양읍 남문리
yangyang_naksanport food yangyang 38.1230 128.6330 1 lunch | 낙산항|洛山港|Naksan Port|洛山港 | 회·해산물 항구 | Port for raw fish and seafood | 양양군 강현면 전진리
yangyang_mulchi food yangyang 38.1450 128.6150 1 lunch | 물치항|勿淄港|Mulchi Port|勿淄港 | 회센터가 있는 작은 항구 | Small port with a fish market | 양양군 강현면 물치리
yangyang_yangridan cafe yangyang 37.9700 128.7610 1.5 eve | 양리단길(인구해변)|襄理团街|Yangridan-gil (Ingu Beach)|ヤンリダンキル | 서핑 해변 앞 카페·식당 거리 | Café and restaurant street by the surf beach | 양양군 현남면 인구리
pyeongchang_woljeongsa palace pyeongchang 37.7319 128.5920 1.5 am | 월정사|月精寺|Woljeongsa Temple|月精寺 | 전나무 숲길이 있는 오대산 절 | Odaesan temple with a fir-tree forest path | 평창군 진부면 오대산로 374-8
pyeongchang_sangwonsa palace pyeongchang 37.7864 128.5640 1 am | 상원사|上院寺|Sangwonsa Temple|上院寺 | 오대산 깊은 곳의 절 | Temple deep in Odaesan | 평창군 진부면 오대산로 1211-14
pyeongchang_sheep nature pyeongchang 37.6895 128.7533 1.5 day | 대관령 양떼목장|大关岭羊群牧场|Daegwallyeong Sheep Farm|大関嶺羊牧場 | 언덕 초원과 양 | Hillside pasture with sheep | 평창군 대관령면 대관령마루길 483-32
pyeongchang_samyang nature pyeongchang 37.6890 128.7140 2 day | 대관령 삼양목장|大关岭三养牧场|Daegwallyeong Samyang Ranch|大関嶺三養牧場 | 풍차가 선 넓은 초원 목장 | Vast hilltop ranch with wind turbines | 평창군 대관령면 꽃밭양지길 708-9
pyeongchang_hyoseok palace pyeongchang 37.6170 128.3660 1 day | 이효석문화마을|李孝石文化村|Lee Hyo-seok Culture Village|李孝石文化村 | '메밀꽃 필 무렵'의 봉평 · 가을 메밀꽃 | Bongpyeong, setting of a famous story; buckwheat flowers in autumn | 평창군 봉평면 효석문학길
pyeongchang_balwang fun pyeongchang 37.6450 128.6810 2 day | 발왕산 케이블카|发旺山缆车|Balwangsan Cable Car|発旺山ケーブルカー | 정상 스카이워크까지 가는 케이블카 | Cable car to a summit skywalk | 평창군 대관령면 올림픽로 715
pyeongchang_bongmarket food pyeongchang 37.6200 128.3610 1 lunch | 봉평전통시장|蓬坪传统市场|Bongpyeong Market|蓬坪伝統市場 | 메밀 음식 5일장(끝자리 2·7일) | Five-day market of buckwheat food (dates ending 2 and 7) | 평창군 봉평면 동이장터길
pyeongchang_jinbumarket food pyeongchang 37.6382 128.5580 1 lunch | 진부전통시장|珍富传统市场|Jinbu Market|珍富伝統市場 | 산채·감자 먹거리 5일장 | Five-day market with mountain greens and potato snacks | 평창군 진부면 진부리
jeongseon_arirang food jeongseon 37.3803 128.6647 1.5 lunch | 정선아리랑시장|旌善阿里郎市场|Jeongseon Arirang Market|旌善アリラン市場 | 곤드레밥·메밀전 5일장(끝자리 2·7일) | Five-day market for gondre rice and buckwheat pancakes | 정선군 정선읍 5일장길 37
jeongseon_byeongbangchi nature jeongseon 37.3830 128.6320 1 day | 병방치 스카이워크|丙放峙天空步道|Byeongbangchi Skywalk|丙放峙スカイウォーク | 한반도 지형이 보이는 유리 전망대 | Glass lookout over a Korea-shaped river bend | 정선군 정선읍 병방치길 225
jeongseon_auraji nature jeongseon 37.4729 128.7221 1 day | 아우라지|阿乌拉吉|Auraji|アウラジ | 두 물줄기가 만나는 나루 · 정선아리랑 발상지 | River confluence, home of Jeongseon Arirang | 정선군 여량면 여량리
jeongseon_railbike fun jeongseon 37.4885 128.7376 1.5 day | 정선레일바이크(구절리)|旌善铁路自行车|Jeongseon Rail Bike|旌善レールバイク | 옛 철길을 달리는 레일바이크 | Rail bikes on an old railway line | 정선군 여량면 노추산로 745
jeongseon_hwaam nature jeongseon 37.3491 128.7942 1.5 day | 화암동굴|画岩洞窟|Hwaam Cave|画岩洞窟 | 옛 금광과 석회 동굴 | Old gold mine and limestone cave | 정선군 화암면 화암동굴길 12
jeongseon_mindungsan nature jeongseon 37.2453 128.7730 3 day | 민둥산|民屯山|Mindungsan|民屯山 | 가을 억새로 알려진 산 | Mountain famous for autumn silver grass | 정선군 남면 무릉리
jeongseon_high1 fun jeongseon 37.2117 128.8213 3 day | 하이원리조트|High1度假村|High1 Resort|ハイワンリゾート | 스키장·곤돌라·리조트 | Ski resort with a gondola | 정선군 고한읍 하이원길 424
jeongseon_samtan fun jeongseon 37.1854 128.8819 1.5 day | 삼탄아트마인|三炭艺术矿山|Samtan Art Mine|三炭アートマイン | 옛 탄광을 바꾼 예술 공간 | Former coal mine turned art space | 정선군 고한읍 함백산로 1445-44
taean_kkotji nature taean 36.5022 126.3361 1 eve | 꽃지해수욕장|花地海水浴场|Kkotji Beach|コッチ海水浴場 | 할미·할아비 바위 노을 | Sunset over the Halmi and Halabi rocks | 태안군 안면읍 승언리
taean_anmyeonam palace taean 36.5595 126.3744 0.75 day | 안면암|安眠庵|Anmyeonam Temple|安眠庵 | 바다 위 부교와 부상탑 | Temple with a floating bridge and pagoda | 태안군 안면읍 정당리
taean_sinduri nature taean 36.8330 126.1950 1 day | 신두리 해안사구|新斗里海岸沙丘|Sinduri Coastal Dunes|新斗里海岸砂丘 | 국내 최대 해안 모래언덕 | Korea's largest coastal sand dunes | 태안군 원북면 신두리
taean_mallipo nature taean 36.7879 126.1440 1 eve | 만리포해수욕장|万里浦海水浴场|Mallipo Beach|万里浦海水浴場 | 넓은 해변 · 서핑 | Wide beach for surfing | 태안군 소원면 모항리
taean_chollipo nature taean 36.7989 126.1495 1.5 day | 천리포수목원|千里浦树木园|Chollipo Arboretum|千里浦樹木園 | 바닷가 수목원 | Seaside arboretum | 태안군 소원면 천리포1길 187
taean_baeksajang food taean 36.5870 126.3200 1 lunch | 백사장항|白沙场港|Baeksajang Port|白沙場港 | 가을 대하·꽃게 항구 | Port for autumn prawns and crab | 태안군 안면읍 창기리
taean_moha food taean 36.7740 126.1360 1 lunch | 모항항|茅项港|Mohang Port|茅項港 | 회·해산물 작은 항구 | Small port for raw fish and seafood | 태안군 소원면 모항리
taean_seobu food taean 36.7550 126.2950 1 am | 태안 서부시장|泰安西部市场|Taean Seobu Market|泰安西部市場 | 읍내 수산·전통시장 | Town seafood and traditional market | 태안군 태안읍 동문리
taean_sinjin food taean 36.6770 126.1320 1 lunch | 신진도항|新津岛港|Sinjindo Port|新津島港 | 우럭·꽃게 항구 · 안흥 | Port for rockfish and crab at Anheung | 태안군 근흥면 신진도리
boryeong_daecheon nature boryeong 36.3113 126.5127 1.5 eve | 대천해수욕장|大川海水浴场|Daecheon Beach|大川海水浴場 | 머드축제의 넓은 해변 | Wide beach of the Mud Festival | 보령시 신흑동
boryeong_skybike fun boryeong 36.3060 126.5150 1 day | 대천 스카이바이크|大川空中自行车|Daecheon Sky Bike|大川スカイバイク | 해변 위 레일바이크 | Rail bikes above the beach | 보령시 신흑동
boryeong_muchangpo nature boryeong 36.2448 126.5361 1 day | 무창포해수욕장|务昌浦海水浴场|Muchangpo Beach|務昌浦海水浴場 | 바닷길이 열리는 해변 | Beach where a sea path appears at low tide | 보령시 웅천읍 열린바다1길
boryeong_sanghwawon nature boryeong 36.2650 126.5280 1.5 day | 죽도 상화원|竹岛尚和园|Sanghwawon Garden, Jukdo|竹島尚和園 | 섬 전체 회랑 정원 · 주말 개방 | Island garden with a covered walkway, open weekends | 보령시 남포면 남포방조제로 408-52
boryeong_seongjusa palace boryeong 36.3540 126.6550 0.75 day | 성주사지|圣住寺址|Seongjusa Temple Site|聖住寺址 | 신라 큰 절터와 석탑 | Silla temple ruins with stone pagodas | 보령시 성주면 성주리
boryeong_coal palace boryeong 36.3261 126.6527 1 day | 보령석탄박물관|保宁煤炭博物馆|Boryeong Coal Museum|保寧石炭博物館 | 옛 탄광 이야기 박물관 | Museum of the old coal mines | 보령시 성주면 성주리
boryeong_port food boryeong 36.3290 126.5080 1 lunch | 대천항 수산시장|大川港水产市场|Daecheon Port Fish Market|大川港水産市場 | 회·조개구이 수산시장 | Fish market for raw fish and grilled shellfish | 보령시 신흑동
boryeong_jungang food boryeong 36.3509 126.5930 1 am | 보령 중앙시장|保宁中央市场|Boryeong Jungang Market|保寧中央市場 | 대천 시내 전통시장 | Traditional market in Daecheon town | 보령시 대천동
gongju_gongsanseong palace gongju 36.4627 127.1272 1.5 day | 공산성|公山城|Gongsanseong Fortress|公山城 | 금강 옆 백제 산성 · 유네스코 세계유산 | Baekje fortress by the Geumgang, UNESCO site | 공주시 웅진로 280
gongju_royaltombs palace gongju 36.4610 127.1120 1 day | 무령왕릉과 왕릉원|武宁王陵与王陵园|Royal Tombs of King Muryeong|武寧王陵と王陵園 | 백제 왕릉 · 유네스코 세계유산 | Baekje royal tombs, UNESCO site | 공주시 왕릉로 37
gongju_museum palace gongju 36.4655 127.1123 1.5 day | 국립공주박물관|国立公州博物馆|Gongju National Museum|国立公州博物館 | 무령왕릉 출토 유물 전시 | Treasures from King Muryeong's tomb | 공주시 관광단지길 34
gongju_magoksa palace gongju 36.5471 127.0154 1.5 day | 마곡사|麻谷寺|Magoksa Temple|麻谷寺 | 계곡 속 산사 · 유네스코 세계유산 | Valley mountain temple, UNESCO site | 공주시 사곡면 마곡사로 966
gongju_gapsa palace gongju 36.3654 127.1877 1.5 day | 갑사|甲寺|Gapsa Temple|甲寺 | 계룡산 서쪽 절 · 가을 단풍 | Temple on Gyeryongsan known for autumn leaves | 공주시 계룡면 갑사로 567-3
gongju_seokjangni palace gongju 36.4476 127.1895 1 day | 석장리박물관|石壮里博物馆|Seokjang-ri Museum|石壮里博物館 | 구석기 유적 박물관 | Paleolithic site museum | 공주시 금벽로 990
gongju_sanseong food gongju 36.4577 127.1233 1 lunch | 공주 산성시장|公州山城市场|Gongju Sanseong Market|公州山城市場 | 국밥·알밤 먹거리 시장 | Market for gukbap and chestnut snacks | 공주시 산성동
gongju_jeminchon cafe gongju 36.4540 127.1220 1 day | 제민천 카페 거리|济民川咖啡街|Jeminchon Café Street|済民川カフェ通り | 원도심 개천 옆 카페·책방 | Cafés and bookshops along a downtown stream | 공주시 반죽동·봉황동
ganghwa_dolmen palace ganghwa 37.7739 126.4372 0.75 day | 강화 고인돌 유적|江华支石墓遗址|Ganghwa Dolmen Site|江華支石墓遺跡 | 큰 탁자식 고인돌 · 유네스코 세계유산 | Large table dolmen, UNESCO site | 인천시 강화군 하점면 부근리
ganghwa_jeondeungsa palace ganghwa 37.6630 126.5370 1.5 day | 전등사|传灯寺|Jeondeungsa Temple|伝灯寺 | 삼랑성 안의 오래된 절 | Old temple inside Samnangseong fortress | 인천시 강화군 길상면 전등사로 37-41
ganghwa_manisan nature ganghwa 37.6155 126.4297 3 am | 마니산|摩尼山|Manisan|摩尼山 | 참성단이 있는 산 · 바다 전망 | Mountain with the Chamseongdan altar and sea views | 인천시 강화군 화도면 마니산로
ganghwa_bomunsa palace ganghwa 37.7110 126.3070 1.5 day | 석모도 보문사|席毛岛普门寺|Bomunsa Temple, Seongmodo|席毛島普門寺 | 바다가 보이는 마애불 절 | Temple with a rock-carved Buddha facing the sea | 인천시 강화군 삼산면 삼산남로 828번길 44
ganghwa_dongmak nature ganghwa 37.5921 126.4590 1 eve | 동막해변|东幕海边|Dongmak Beach|東幕海辺 | 갯벌과 노을 해변 | Mudflat beach for sunsets | 인천시 강화군 화도면 동막리
ganghwa_gwangseongbo palace ganghwa 37.6639 126.5278 0.75 day | 광성보|广城堡|Gwangseongbo Fortress|広城堡 | 바닷가 옛 요새 | Old seaside fortification | 인천시 강화군 불은면 덕성리
ganghwa_joyang cafe ganghwa 37.7480 126.4840 1.5 day | 조양방직|朝阳纺织|Joyang Bangjik|朝陽紡織 | 옛 방직공장을 고친 카페 | Café in a converted old textile mill | 인천시 강화군 강화읍 향나무길5번길 12
ganghwa_pungmul food ganghwa 37.7414 126.4928 1 lunch | 강화풍물시장|江华风物市场|Ganghwa Pungmul Market|江華風物市場 | 순무김치·밴댕이 먹거리 시장 | Market for turnip kimchi and small herring dishes | 인천시 강화군 강화읍 중앙로 17-9
ganghwa_oepo food ganghwa 37.7000 126.3720 1 lunch | 외포리 젓갈시장|外浦里鱼酱市场|Oepo-ri Salted Seafood Market|外浦里塩辛市場 | 젓갈과 해산물 항구 시장 | Port market for salted seafood | 인천시 강화군 내가면 외포리
ganghwa_peace palace ganghwa 37.8264 126.4329 1 day | 강화 평화전망대|江华和平展望台|Ganghwa Peace Observatory|江華平和展望台 | 바다 건너 북한이 보이는 전망대 | Observatory looking across the water to North Korea | 인천시 강화군 양사면 전망대로 797
jinju_fortress palace jinju 35.1888 128.0776 1.5 day | 진주성|晋州城|Jinjuseong Fortress|晋州城 | 남강 위 성곽과 임진왜란 유적 | Riverside fortress tied to the Imjin War | 진주시 남강로 626
jinju_chokseoknu palace jinju 35.1894 128.0818 0.5 eve | 촉석루|矗石楼|Chokseongnu Pavilion|矗石楼 | 남강 절벽 위 큰 누각 | Grand pavilion on a cliff over the Namgang | 진주시 남강로 626 진주성 안
jinju_museum palace jinju 35.1891 128.0768 1 day | 국립진주박물관|国立晋州博物馆|Jinju National Museum|国立晋州博物館 | 임진왜란 전시 박물관 · 진주성 안 | Imjin War museum inside the fortress | 진주시 남강로 626-35
jinju_jinyangho nature jinju 35.1740 128.0295 1 eve | 진양호|晋阳湖|Jinyangho Lake|晋陽湖 | 호수 전망대와 노을 | Lake lookout known for sunsets | 진주시 판문동
jinju_arboretum nature jinju 35.1640 128.2550 2 day | 경남수목원|庆南树木园|Gyeongnam Arboretum|慶南樹木園 | 넓은 숲과 온실 | Large forest arboretum with a greenhouse | 진주시 이반성면 수목원로 386
jinju_jungang food jinju 35.1935 128.0855 1 day lunch | 진주 중앙시장|晋州中央市场|Jinju Jungang Market|晋州中央市場 | 육회비빔밥·국밥 먹거리 시장 | Market known for raw-beef bibimbap and soups | 진주시 중앙시장길
jinju_nongae food jinju 35.1937 128.0867 1 day dinner | 논개시장|论介市场|Nongae Market|論介市場 | 시내 전통시장 · 저녁 먹거리 | Downtown market with evening food | 진주시 진양호로
jinju_namgang night jinju 35.1880 128.0860 1 night | 남강 야경 산책길|南江夜景步道|Namgang Riverside Night Walk|南江夜景散歩道 | 진주성 조명이 비치는 강변 산책 | Riverside walk with the lit fortress | 진주시 남강로 일대
samcheok_hwanseon nature samcheok 37.3237 129.0083 2 day | 환선굴|幻仙窟|Hwanseongul Cave|幻仙窟 | 큰 석회 동굴 · 모노레일 | Large limestone cave with a monorail | 삼척시 신기면 환선로 800
samcheok_daegeum nature samcheok 37.3264 129.0213 1.5 day | 대금굴|大金窟|Daegeumgul Cave|大金窟 | 모노레일로 들어가는 동굴 · 예약제 | Cave entered by monorail, booking required | 삼척시 신기면 환선로 800
samcheok_haesindang palace samcheok 37.2670 129.3278 1 day | 해신당공원|海神堂公园|Haesindang Park|海神堂公園 | 바닷가 언덕 공원과 어촌 민속관 | Seaside hill park with a fishing-village museum | 삼척시 원덕읍 삼척로 1861-17
samcheok_jangho nature samcheok 37.2884 129.3160 1 day | 장호항|庄湖港|Jangho Port|荘湖港 | 맑은 물 작은 항구 · 스노클링 | Clear-water little port for snorkelling | 삼척시 근덕면 장호리
samcheok_cablecar fun samcheok 37.2886 129.3136 1 day | 삼척해상케이블카|三陟海上缆车|Samcheok Sea Cable Car|三陟海上ケーブルカー | 장호항과 용화를 잇는 바다 케이블카 | Sea cable car linking Jangho and Yonghwa | 삼척시 근덕면 장호리
samcheok_jukseoru palace samcheok 37.4412 129.1609 0.5 day | 죽서루|竹西楼|Jukseoru Pavilion|竹西楼 | 오십천 절벽 위 누각 · 국보 | Cliffside pavilion over the Osipcheon, a national treasure | 삼척시 죽서루길 37
samcheok_beach nature samcheok 37.4681 129.1692 1 eve | 삼척해수욕장|三陟海水浴场|Samcheok Beach|三陟海水浴場 | 이사부길 따라 이어진 해변 | Beach along the Isabu-gil coast road | 삼척시 테마타운길
samcheok_market food samcheok 37.4420 129.1660 1 am | 삼척 중앙시장|三陟中央市场|Samcheok Jungang Market|三陟中央市場 | 시내 전통시장 · 곰치국 | Town market; try gomchi fish soup | 삼척시 중앙로
samcheok_jeongna food samcheok 37.4370 129.1880 1 day lunch | 정라진항|汀罗津港|Jeongnajin Port|汀羅津港 | 회·해산물 작은 항구 | Small port for raw fish and seafood | 삼척시 정상동
yeongwol_cheongnyeongpo palace yeongwol 37.1752 128.4446 1 day | 청령포|清泠浦|Cheongnyeongpo|清泠浦 | 단종 유배지 · 배로 건너는 솔숲 | Pine-forest exile site of King Danjong, reached by boat | 영월군 남면 광천리
yeongwol_jangneung palace yeongwol 37.1952 128.4546 1 day | 장릉|庄陵|Jangneung Royal Tomb|荘陵 | 단종 왕릉 · 유네스코 세계유산 | Tomb of King Danjong, UNESCO site | 영월군 영월읍 단종로 190
yeongwol_peninsula nature yeongwol 37.2195 128.3510 1 day | 한반도지형|韩半岛地形|Korean Peninsula-shaped Cliff|朝鮮半島地形 | 한반도 모양 강물 지형 전망 | Lookout over a Korea-shaped river bend | 영월군 한반도면 옹정리
yeongwol_byeolmaro fun yeongwol 37.1934 128.4955 1.5 night | 별마로천문대|星光天文台|Byeolmaro Observatory|ピョルマロ天文台 | 봉래산 정상 천문대 · 야경 | Mountaintop observatory with night views | 영월군 영월읍 천문대길 397
yeongwol_gossi nature yeongwol 37.1040 128.6050 1 day | 고씨굴|高氏窟|Gossigul Cave|高氏窟 | 남한강 옆 석회 동굴 | Limestone cave by the Namhangang | 영월군 김삿갓면 영월동로 1117
yeongwol_kimsatgat palace yeongwol 37.1140 128.6670 1 day | 김삿갓 유적지|金笠遗址|Kim Sakgat Historic Site|金笠遺跡地 | 방랑 시인 김삿갓 묘와 문학관 | Tomb and museum of the wandering poet | 영월군 김삿갓면 김삿갓로
yeongwol_seobu food yeongwol 37.1830 128.4640 1 day lunch | 영월 서부시장|宁越西部市场|Yeongwol Seobu Market|寧越西部市場 | 메밀전병·닭강정 먹거리 | Market for buckwheat crepes and fried chicken | 영월군 영월읍 하송리
yeongwol_seondol nature yeongwol 37.2120 128.4320 0.5 day | 선돌|仙石|Seondol Rock|仙石 | 강가에 솟은 큰 바위 전망 | Lookout over a tall rock pillar by the river | 영월군 영월읍 방절리
hadong_ssanggyesa palace hadong 35.2326 127.6501 1.5 day | 쌍계사|双溪寺|Ssanggyesa Temple|双渓寺 | 지리산 자락 절 · 차 시배지 | Jirisan temple near Korea's first tea field | 하동군 화개면 쌍계사길 59
hadong_hwagae food hadong 35.1884 127.6243 1 day lunch | 화개장터|花开集市|Hwagae Market|花開市場 | 영호남이 만나는 장터 · 재첩·산채 | Market where two provinces meet; clams and mountain greens | 하동군 화개면 탑리
hadong_choi palace hadong 35.1556 127.6881 1 day | 최참판댁|崔参判宅|Choi Champan House|崔参判宅 | 소설 '토지'의 무대 한옥 | Hanok setting of the novel Toji | 하동군 악양면 평사리길 66-7
hadong_cherry nature hadong 35.2100 127.6350 1 day | 십리벚꽃길|十里樱花路|Simni Cherry Blossom Road|十里桜並木 | 봄 벚꽃 터널 길 | Spring cherry-blossom tunnel road | 하동군 화개면 쌍계로
hadong_tea palace hadong 35.2277 127.6427 1 day | 하동야생차박물관|河东野生茶博物馆|Hadong Wild Tea Museum|河東野生茶博物館 | 녹차 체험과 전시 | Green-tea exhibits and tastings | 하동군 화개면 쌍계로 571-25
hadong_songrim nature hadong 35.0622 127.7445 0.75 day | 하동송림공원|河东松林公园|Hadong Songnim Park|河東松林公園 | 섬진강변 소나무 숲 | Pine grove on the Seomjingang | 하동군 하동읍 섬진강대로
hadong_samsung palace hadong 35.2397 127.7027 1.5 day | 삼성궁|三圣宫|Samseonggung Shrine|三聖宮 | 청학동 돌탑 성지 | Stone-tower shrine in Cheonghak-dong | 하동군 청암면 삼성궁길 86-15
hadong_market food hadong 35.0691 127.7485 1 am | 하동공설시장|河东公设市场|Hadong Market|河東公設市場 | 재첩·섬진강 먹거리 5일장 | Five-day market with Seomjingang clams | 하동군 하동읍 시장1길
boseong_daehan nature boseong 34.7158 127.0780 1.5 day | 대한다원(보성녹차밭)|大韩茶园|Daehan Dawon Tea Plantation|大韓茶園 | 산비탈을 덮은 녹차밭 | Green-tea terraces on a hillside | 보성군 보성읍 녹차로 763-67
boseong_botjae palace boseong 34.7135 127.0876 0.75 day | 봇재|鳳峙|Botjae Tea Center|ボッチェ | 차밭 전망과 녹차 홍보관 | Tea-field lookout and tea center | 보성군 보성읍 녹차로 775
boseong_yulpo nature boseong 34.6780 127.0920 1 eve | 율포솔밭해수욕장|栗浦松林海水浴场|Yulpo Pine Beach|栗浦松林海水浴場 | 솔숲 해변 · 해수녹차탕 | Pine-lined beach with a tea seawater spa | 보성군 회천면 율포리
boseong_literature palace boseong 34.8492 127.3522 1 day | 태백산맥문학관|太白山脉文学馆|Taebaek Mountains Literature Museum|太白山脈文学館 | 소설 '태백산맥' 문학관 · 벌교 | Museum for the novel Taebaek Mountains in Beolgyo | 보성군 벌교읍 홍암로 89-19
boseong_kkomak food boseong 34.8450 127.3440 1 day lunch | 벌교 꼬막 거리|筏桥血蚶街|Beolgyo Cockle Street|筏橋ハイガイ通り | 꼬막정식 식당가 | Restaurants for cockle set meals | 보성군 벌교읍 일대
boseong_deungnyang fun boseong 34.7470 127.1620 0.75 day | 득량역 추억의 거리|得粮站回忆街|Deungnyang Station Retro Street|得粮駅思い出通り | 1970~80년대 거리 재현 | Recreated 1970s–80s street | 보성군 득량면 오봉리
boseong_market food boseong 34.7710 127.0800 1 am | 보성전통시장|宝城传统市场|Boseong Market|宝城伝統市場 | 읍내 5일장 | Town five-day market | 보성군 보성읍
yangpyeong_dumulmeori nature yangpyeong 37.5330 127.3180 1 am | 두물머리|两水头|Dumulmeori|両水頭 | 남한강과 북한강이 만나는 곳 · 물안개 | Where two rivers meet, known for morning mist | 양평군 양서면 양수리
yangpyeong_semiwon nature yangpyeong 37.5387 127.3226 1.5 day | 세미원|洗美苑|Semiwon Garden|洗美苑 | 연꽃 정원 · 배다리 | Lotus garden with a pontoon bridge | 양평군 양서면 양수로 93
yangpyeong_yongmunsa palace yangpyeong 37.5430 127.5850 1.5 day | 용문사|龙门寺|Yongmunsa Temple|龍門寺 | 천 년 넘은 은행나무가 있는 절 | Temple with a ginkgo over 1,000 years old | 양평군 용문면 용문산로 782
yangpyeong_railbike fun yangpyeong 37.4827 127.5761 1.5 day | 양평레일바이크|杨平铁路自行车|Yangpyeong Rail Bike|楊平レールバイク | 옛 중앙선 철길 레일바이크 | Rail bikes on the old Jungang Line | 양평군 용문면 경강로
yangpyeong_flower nature yangpyeong 37.5027 127.4703 1 day | 들꽃수목원|野花树木园|Deulkkot Arboretum|野花樹木園 | 강변 들꽃 정원 | Riverside wildflower garden | 양평군 양평읍 수목원길 16
yangpyeong_market food yangpyeong 37.4897 127.4918 1 am | 양평물맑은시장|杨平清水市场|Yangpyeong Market|楊平市場 | 5일장(끝자리 3·8일) | Five-day market (dates ending 3 and 8) | 양평군 양평읍 양근리
yangpyeong_okcheon food yangpyeong 37.5290 127.4900 1 day lunch | 옥천냉면 마을|玉泉冷面村|Okcheon Naengmyeon Village|玉泉冷麺村 | 냉면·완자 식당가 | Restaurants for cold noodles and meatballs | 양평군 옥천면 옥천리
donghae_chuam nature donghae 37.4791 129.1600 1 am | 추암 촛대바위|湫岩烛台岩|Chuam Candlestick Rock|湫岩ろうそく岩 | 해돋이 명소 바위 · 출렁다리 | Sunrise rock with a suspension bridge | 동해시 촛대바위길 28
donghae_mureung nature donghae 37.4620 129.0129 2 day | 무릉계곡|武陵溪谷|Mureung Valley|武陵渓谷 | 너럭바위와 폭포 계곡 · 베틀바위 | Valley of broad rocks and waterfalls | 동해시 삼화로 538
donghae_nongol palace donghae 37.5537 129.1163 1 day | 논골담길|论谷墙路|Nongol-damgil|ノンゴルダムキル | 묵호 언덕 벽화 골목 | Mural alleys on the Mukho hillside | 동해시 논골1길
donghae_dojjaebi fun donghae 37.5470 129.1170 1 day | 도째비골 스카이밸리|道째比谷天空谷|Dojjaebigol Sky Valley|トッチェビゴル スカイバレー | 바다 위 스카이워크·해랑전망대 | Skywalk and sea-view deck | 동해시 묵호진동
donghae_mukho food donghae 37.5399 129.1120 1 day lunch | 묵호항|墨湖港|Mukho Port|墨湖港 | 회·문어 어시장 항구 | Fish-market port for raw fish and octopus | 동해시 묵호진동
donghae_mangsang nature donghae 37.5923 129.0890 1 day | 망상해수욕장|望祥海水浴场|Mangsang Beach|望祥海水浴場 | 길고 넓은 모래 해변 | Long, wide sandy beach | 동해시 망상동
donghae_cheongok nature donghae 37.5248 129.1147 1 day | 천곡황금박쥐동굴|天谷黄金蝙蝠洞窟|Cheongok Cave|天谷洞窟 | 시내 한가운데 석회 동굴 | Limestone cave in the middle of town | 동해시 동굴로 50
donghae_bukpyeong food donghae 37.4870 129.1210 1 am | 북평 5일장|北坪五日集|Bukpyeong Five-day Market|北坪五日市 | 큰 5일장(끝자리 3·8일) | Big five-day market (dates ending 3 and 8) | 동해시 구미동 일대
gurye_hwaeomsa palace gurye 35.2580 127.4981 1.5 day | 화엄사|华严寺|Hwaeomsa Temple|華厳寺 | 지리산 대표 사찰 · 각황전 | Jirisan's great temple with Gakhwangjeon hall | 구례군 마산면 화엄사로 539
gurye_nogodan nature gurye 35.2937 127.5321 3 am | 노고단|老姑坛|Nogodan Peak|老姑壇 | 성삼재에서 오르는 지리산 전망 봉우리 | Jirisan viewpoint reached from Seongsamjae | 구례군 산동면 노고단로
gurye_saseongam palace gurye 35.1796 127.4797 1 day | 사성암|四圣庵|Saseongam Hermitage|四聖庵 | 절벽에 붙은 암자 · 섬진강 전망 | Cliffside hermitage over the Seomjingang | 구례군 문척면 사성암길 303
gurye_sansuyu nature gurye 35.3150 127.4630 1 day | 산수유마을|山茱萸村|Sansuyu Village|サンシュユ村 | 봄 노란 산수유꽃 마을 | Village of yellow cornelian cherry blossoms in spring | 구례군 산동면 위안리 일대
gurye_unjoru palace gurye 35.2060 127.5155 0.75 day | 운조루|云鸟楼|Unjoru House|雲鳥楼 | 조선 양반 고택 · 타인능해 쌀독 | Joseon noble house with a rice jar for the needy | 구례군 토지면 운조루길 59
gurye_piagol nature gurye 35.2699 127.5755 2 day | 피아골|稷谷|Piagol Valley|ピアゴル渓谷 | 가을 단풍 계곡 | Valley famous for autumn colours | 구례군 토지면 내동리
gurye_market food gurye 35.2060 127.4630 1 am | 구례 5일장|求礼五日集|Gurye Five-day Market|求礼五日市 | 산나물·약초 장(끝자리 3·8일) | Market of mountain greens and herbs (dates ending 3 and 8) | 구례군 구례읍 봉동리
goseong_unification palace goseong 38.5758 128.3871 1.5 day | 고성 통일전망대|高城统一瞭望台|Goseong Unification Observatory|高城統一展望台 | 금강산과 해금강이 보이는 최북단 전망대 · 출입 신고 필요 | Northernmost lookout toward Geumgangsan; entry registration required | 고성군 현내면 금강산로 481
goseong_hwajinpo nature goseong 38.4783 128.4386 1 day | 화진포|花津浦|Hwajinpo Lake & Beach|花津浦 | 호수와 바다가 붙은 석호 해변 | Lagoon lake right next to the sea | 고성군 현내면 화진포길
goseong_castle palace goseong 38.4741 128.4435 0.75 day | 화진포의 성|花津浦之城|Hwajinpo Castle|花津浦の城 | 호숫가 언덕 위 옛 별장 전시관 | Old villa exhibit on a lakeside hill | 고성군 현내면 화진포길 280
goseong_geonbongsa palace goseong 38.4030 128.3786 1 day | 건봉사|乾凤寺|Geonbongsa Temple|乾鳳寺 | 민통선 가까운 큰 옛 절 | Historic temple near the civilian control line | 고성군 거진읍 건봉사로 723
goseong_wanggok palace goseong 38.3330 128.5100 1 day | 왕곡마을|旺谷村|Wanggok Village|旺谷村 | 북방식 한옥이 모인 전통마을 | Traditional village of northern-style hanok | 고성군 죽왕면 왕곡마을길
goseong_cheonhakjeong palace goseong 38.3700 128.5130 0.5 am | 천학정|天鹤亭|Cheonhakjeong Pavilion|天鶴亭 | 바다 절벽 위 정자 · 해돋이 | Clifftop pavilion for sunrise over the sea | 고성군 토성면 교암리
goseong_ayajin nature goseong 38.2768 128.5533 1 day | 아야진해변|鹅也津海边|Ayajin Beach|アヤジン海辺 | 맑은 물과 바위가 있는 작은 해변 | Small clear-water beach with rocks | 고성군 토성면 아야진리
goseong_geojin food goseong 38.4466 128.4560 1 day lunch | 거진항|巨津港|Geojin Port|巨津港 | 회·생선 먹거리 항구 | Fishing port for raw fish and seafood | 고성군 거진읍 거진리
inje_birch nature inje 37.9830 128.2000 2 day | 원대리 자작나무숲|院垈里白桦林|Wondae-ri Birch Forest|院垈里シラカバ林 | 하얀 자작나무 숲길 · 입산 기간 확인 | White birch forest trail; check open season | 인제군 인제읍 원남로 760
inje_baekdamsa palace inje 38.1649 128.3739 1.5 day | 백담사|百潭寺|Baekdamsa Temple|百潭寺 | 설악산 계곡 안쪽 절 · 셔틀버스 | Seoraksan valley temple reached by shuttle bus | 인제군 북면 백담로 746
inje_naerincheon fun inje 37.9600 128.3200 2 day | 내린천 래프팅|内麟川漂流|Naerincheon Rafting|内麟川ラフティング | 여름 계곡 래프팅 | Summer rafting on a mountain river | 인제군 인제읍 내린천로
inje_bangtae nature inje 37.9211 128.3922 2 day | 방태산자연휴양림|芳台山自然休养林|Bangtaesan Recreational Forest|芳台山自然休養林 | 폭포가 있는 깊은 숲 | Deep forest with waterfalls | 인제군 기린면 방태산길 241
inje_museum palace inje 38.0626 128.1715 0.75 day | 인제산촌민속박물관|麟蹄山村民俗博物馆|Inje Mountain Village Folk Museum|麟蹄山村民俗博物館 | 산골 생활 민속 전시 | Folk exhibits on mountain village life | 인제군 인제읍 인제로 156번길 50
inje_yongdae food inje 38.2100 128.3500 1 day lunch | 용대리 황태마을|龙垈里黄太村|Yongdae-ri Dried Pollack Village|龍垈里ファンテ村 | 황태 덕장과 황태 요리 식당가 | Dried pollack racks and pollack restaurants | 인제군 북면 용대리
inje_market food inje 38.0670 128.1700 1 am | 인제전통시장|麟蹄传统市场|Inje Market|麟蹄伝統市場 | 읍내 전통시장 | Town traditional market | 인제군 인제읍 비봉로
hongcheon_sutasa palace hongcheon 37.6985 127.9591 1.5 day | 수타사|寿陀寺|Sutasa Temple|寿陀寺 | 계곡 산소길이 이어진 절 | Temple with a valley walking trail | 홍천군 동면 수타사로 473
hongcheon_ginkgo nature hongcheon 37.8292 128.4665 1 day | 홍천 은행나무숲|洪川银杏林|Hongcheon Ginkgo Forest|洪川イチョウ林 | 10월에만 여는 노란 은행나무숲 | Golden ginkgo grove open only in October | 홍천군 내면 광원리
hongcheon_vivaldi fun hongcheon 37.6418 127.6875 3 day | 비발디파크|维瓦尔第公园|Vivaldi Park|ヴィヴァルディパーク | 스키장·워터파크 리조트 | Ski and water park resort | 홍천군 서면 한치골길 262
hongcheon_alpaca fun hongcheon 37.8267 127.8820 2 day | 알파카월드|羊驼世界|Alpaca World|アルパカワールド | 알파카와 산책하는 동물 체험 숲 | Forest park where you walk with alpacas | 홍천군 화촌면 덕밭재길 146-155
hongcheon_garisan nature hongcheon 37.8653 127.9823 2 day | 가리산자연휴양림|加里山自然休养林|Garisan Recreational Forest|加里山自然休養林 | 숲속 산책과 계곡 | Forest walks and valley streams | 홍천군 두촌면 가리산길 426
hongcheon_sambong nature hongcheon 37.8546 128.4626 1.5 day | 삼봉자연휴양림|三峰自然休养林|Sambong Recreational Forest|三峰自然休養林 | 약수터가 있는 깊은 숲 | Deep forest with a mineral spring | 홍천군 내면 삼봉휴양길 276
hongcheon_market food hongcheon 37.6960 127.8870 1 day lunch | 홍천중앙시장|洪川中央市场|Hongcheon Jungang Market|洪川中央市場 | 읍내 전통시장 먹거리 | Town market with local food | 홍천군 홍천읍 신장대리
gangjin_dasan palace gangjin 34.5808 126.7450 1 day | 다산초당|茶山草堂|Dasan Chodang|茶山草堂 | 정약용 유배 시절 머문 초당 | Thatched house where Jeong Yak-yong lived in exile | 강진군 도암면 다산초당길 68-35
gangjin_baengnyeonsa palace gangjin 34.5910 126.7790 1 day | 백련사|白莲寺|Baengnyeonsa Temple|白蓮寺 | 동백숲과 바다 전망 절 · 다산초당과 오솔길 | Temple with camellia woods, linked to Dasan Chodang by trail | 강진군 도암면 백련사길 145
gangjin_celadon palace gangjin 34.5086 126.8009 1 day | 고려청자박물관|高丽青瓷博物馆|Goryeo Celadon Museum|高麗青磁博物館 | 청자 가마터와 전시 | Celadon kiln sites and exhibits | 강진군 대구면 청자촌길 33
gangjin_muwisa palace gangjin 34.7382 126.6870 0.75 day | 무위사|无为寺|Muwisa Temple|無為寺 | 극락보전 국보가 있는 절 | Temple with a national-treasure hall | 강진군 성전면 무위사로 308
gangjin_gaudo nature gangjin 34.5348 126.7815 1 day | 가우도|驾牛岛|Gaudo Island|駕牛島 | 출렁다리로 걸어가는 작은 섬 | Small island reached by footbridge | 강진군 도암면 신기리
gangjin_yeongnang palace gangjin 34.6421 126.7654 0.5 day | 영랑생가|永郎故居|Kim Yeongnang's Birthplace|永郎生家 | 시인 김영랑 생가 · 시문학파기념관 | Poet Kim Yeongnang's house and literature hall | 강진군 강진읍 영랑생가길 15
gangjin_market food gangjin 34.6420 126.7690 1 day lunch | 강진읍시장|康津邑市场|Gangjin Market|康津邑市場 | 한정식·해산물 읍내 시장 | Town market for set meals and seafood | 강진군 강진읍 동성리
haenam_ttangkkeut nature haenam 34.2984 126.5294 1.5 day | 땅끝마을|土末村|Ttangkkeut Village (Land's End)|地の果て村 | 한반도 최남단 땅끝 전망대 | Lookout at the southern tip of the peninsula | 해남군 송지면 땅끝마을길
haenam_daeheungsa palace haenam 34.4764 126.6160 1.5 day | 대흥사|大兴寺|Daeheungsa Temple|大興寺 | 두륜산 숲속 큰 절 · 유네스코 산사 | Large forest temple, UNESCO mountain monastery | 해남군 삼산면 대흥사길 400
haenam_mihwangsa palace haenam 34.3826 126.5775 1 eve | 미황사|美黄寺|Mihwangsa Temple|美黄寺 | 달마산 아래 노을 절 | Temple below Dalmasan known for sunsets | 해남군 송지면 미황사길 164
haenam_cablecar fun haenam 34.4841 126.6317 1.5 day | 두륜산 케이블카|头轮山缆车|Duryunsan Cable Car|頭輪山ケーブルカー | 고계봉 전망대로 오르는 케이블카 | Cable car up to a summit lookout | 해남군 삼산면 대흥사길 88-45
haenam_nogudang palace haenam 34.5530 126.5890 0.75 day | 녹우당|绿雨堂|Nogudang House|緑雨堂 | 윤선도 고택과 유물관 | Yun Seon-do's family house and museum | 해남군 해남읍 녹우당길 135
haenam_usuyeong palace haenam 34.5760 126.3080 1 day | 우수영관광지|右水营观光地|Usuyeong Tourist Site|右水営観光地 | 명량해전 울돌목 전망 | Uldolmok strait of the Myeongnyang battle | 해남군 문내면 관광지길 355
haenam_market food haenam 34.5730 126.5980 1 day lunch | 해남매일시장|海南每日市场|Haenam Maeil Market|海南毎日市場 | 읍내 상설시장 | Town daily market | 해남군 해남읍 읍내리
wando_cheongsando nature wando 34.1834 126.8811 4 day | 청산도|青山岛|Cheongsando Island|青山島 | 배로 가는 느린 섬 · 슬로길 | Slow island by ferry with walking trails | 완도군 청산면
wando_jeongdori nature wando 34.3100 126.6830 0.75 day | 정도리 구계등|正道里九阶灯|Jeongdo-ri Gugyedeung|正道里九階灯 | 몽돌 해변과 방풍림 | Pebble beach with an old windbreak forest | 완도군 완도읍 정도리
wando_tower fun wando 34.3108 126.7666 1 eve | 완도타워|莞岛塔|Wando Tower|莞島タワー | 다도해 전망 타워 | Tower overlooking the archipelago | 완도군 완도읍 장보고대로 330
wando_cheonghaejin palace wando 34.3450 126.7680 1 day | 청해진 유적(장도)|清海镇遗址|Cheonghaejin Site (Jangdo)|清海鎮遺跡 | 장보고 해상 기지 유적 섬 | Island site of Jang Bogo's maritime base | 완도군 완도읍 장좌리
wando_myeongsa nature wando 34.3283 126.8076 1 day | 신지 명사십리해수욕장|新智明沙十里海水浴场|Sinji Myeongsasimni Beach|新智明沙十里海水浴場 | 길게 이어진 모래 해변 | Long sandy beach | 완도군 신지면 신리
wando_arboretum nature wando 34.3606 126.6643 1.5 day | 완도수목원|莞岛树木园|Wando Arboretum|莞島樹木園 | 난대림 수목원 | Warm-temperate forest arboretum | 완도군 군외면 초평1길 156
wando_port food wando 34.3168 126.7598 1 day lunch | 완도항|莞岛港|Wando Port|莞島港 | 전복·해산물 먹거리 항구 | Port known for abalone and seafood | 완도군 완도읍 해변공원로
jindo_sea nature jindo 34.4272 126.3513 1.5 day | 진도 신비의 바닷길|珍岛神秘海路|Jindo Sea Parting Road|珍島神秘の海道 | 물이 갈라지는 바닷길 · 날짜 확인 | Sea-parting road; check dates | 진도군 고군면 회동리
jindo_unrim palace jindo 34.4662 126.3080 1 day | 운림산방|云林山房|Unrim Sanbang|雲林山房 | 남종화 화가 허련의 화실과 연못 | Painter Heo Ryeon's studio and pond | 진도군 의신면 운림산방로 315
jindo_uldolmok nature jindo 34.5717 126.3051 1 day | 진도대교·울돌목|珍岛大桥·鸣梁海峡|Jindo Bridge & Uldolmok|珍島大橋・鳴梁海峡 | 물살이 센 해협과 다리 | Fast-current strait under the bridge | 진도군 군내면 녹진리
jindo_sebang nature jindo 34.3820 126.1490 1 eve | 세방낙조|细方落照|Sebang Sunset Point|細方落照 | 다도해 노을 전망대 | Sunset lookout over the islands | 진도군 지산면 가학리
jindo_dog fun jindo 34.4850 126.2600 1 day | 진돗개테마파크|珍岛犬主题公园|Jindo Dog Theme Park|珍島犬テーマパーク | 진돗개 공연과 전시 | Jindo dog shows and exhibits | 진도군 진도읍 진도대로
jindo_yongjang palace jindo 34.5090 126.3363 0.75 day | 용장산성|龙藏山城|Yongjang Fortress|龍蔵山城 | 삼별초 항쟁 유적 | Site of the Sambyeolcho resistance | 진도군 군내면 용장리
jindo_market food jindo 34.4802 126.2619 1 day lunch | 진도전통시장|珍岛传统市场|Jindo Market|珍島伝統市場 | 읍내 시장 · 해산물 | Town market with seafood | 진도군 진도읍 남동리
gochang_seonunsa palace gochang 35.4970 126.5785 1.5 day | 선운사|禅云寺|Seonunsa Temple|禅雲寺 | 동백숲과 꽃무릇의 절 | Temple of camellias and red spider lilies | 고창군 아산면 선운사로 250
gochang_dolmen palace gochang 35.4494 126.6537 1 day | 고창 고인돌 유적|高敞支石墓遗址|Gochang Dolmen Site|高敞支石墓遺跡 | 유네스코 세계유산 고인돌 | UNESCO World Heritage dolmens | 고창군 고창읍 고인돌공원길 74
gochang_eupseong palace gochang 35.4296 126.7048 1 day | 고창읍성|高敞邑城|Gochang Eupseong Fortress|高敞邑城 | 성곽 위를 걷는 모양성 | Fortress wall you can walk around | 고창군 고창읍 모양성로 1
gochang_barley nature gochang 35.3940 126.6000 1 day | 학원농장 청보리밭|鹤苑农场青麦田|Hagwon Farm Barley Fields|鶴苑農場青麦畑 | 봄 청보리·가을 메밀꽃 | Green barley in spring, buckwheat in autumn | 고창군 공음면 학원농장길 154
gochang_gusipo nature gochang 35.4438 126.4346 1 eve | 구시포해수욕장|九市浦海水浴场|Gusipo Beach|九市浦海水浴場 | 서해 노을 해변 | West-coast sunset beach | 고창군 상하면 자룡리
gochang_eel food gochang 35.5050 126.5960 1 day lunch | 선운사 풍천장어 거리|禅云寺风川鳗鱼街|Pungcheon Eel Street|風川ウナギ通り | 장어구이 식당가 | Restaurants for grilled eel | 고창군 아산면 삼인리
gochang_market food gochang 35.4324 126.6984 1 am | 고창전통시장|高敞传统市场|Gochang Market|高敞伝統市場 | 읍내 전통시장 | Town traditional market | 고창군 고창읍 읍내리
buan_chaeseokgang nature buan 35.6270 126.4682 1 eve | 채석강|采石江|Chaeseokgang Cliffs|采石江 | 책을 쌓은 듯한 해안 절벽 · 썰물 때 | Layered sea cliffs; go at low tide | 부안군 변산면 격포리
buan_naesosa palace buan 35.6175 126.5873 1 day | 내소사|来苏寺|Naesosa Temple|来蘇寺 | 전나무숲길이 있는 절 | Temple with a fir-tree avenue | 부안군 진서면 내소사로 243
buan_jeokbyeok nature buan 35.6383 126.4642 0.5 eve | 적벽강|赤壁江|Jeokbyeokgang Cliffs|赤壁江 | 붉은 바위 해안 | Red-rock coastline | 부안군 변산면 격포리
buan_byeonsan nature buan 35.6803 126.5311 1 day | 변산해수욕장|边山海水浴场|Byeonsan Beach|辺山海水浴場 | 솔숲 모래 해변 | Pine-lined sandy beach | 부안군 변산면 대항리
buan_jikso nature buan 35.6272 126.5705 1.5 day | 직소폭포|直沼瀑布|Jikso Falls|直沼滝 | 내변산 숲속 폭포 | Forest waterfall in inner Byeonsan | 부안군 변산면 중계리
buan_gomso food buan 35.5861 126.6096 1 day lunch | 곰소항·젓갈단지|茅所港·腌海鲜街|Gomso Port & Salted Seafood Market|コムソ港・塩辛団地 | 염전과 젓갈 가게 거리 | Salt pans and salted-seafood shops | 부안군 진서면 곰소리
buan_market food buan 35.7270 126.7330 1 am | 부안상설시장|扶安常设市场|Buan Market|扶安常設市場 | 읍내 전통시장 | Town traditional market | 부안군 부안읍 봉덕리
muju_deogyusan fun muju 35.8900 127.7390 2 day | 덕유산 곤돌라|德裕山缆车|Deogyusan Gondola|徳裕山ゴンドラ | 설천봉으로 오르는 곤돌라 · 향적봉 | Gondola up to Seolcheonbong near Hyangjeokbong | 무주군 설천면 만선로 185
muju_gucheondong nature muju 35.8730 127.7480 2 day | 무주구천동 계곡|茂朱九千洞溪谷|Gucheondong Valley|茂朱九千洞渓谷 | 어사길 따라 걷는 계곡 | Valley walk along the Eosa-gil trail | 무주군 설천면 구천동로
muju_bandi fun muju 36.0060 127.6620 1.5 day | 반디랜드|萤火虫乐园|Bandi Land|バンディランド | 곤충박물관과 천문과학관 | Insect museum and observatory | 무주군 설천면 무설로 1324
muju_wine fun muju 36.0130 127.6510 0.75 day | 머루와인동굴|山葡萄酒洞窟|Meoru Wine Cave|山ブドウワイン洞窟 | 동굴 속 머루와인 시음 | Wild-grape wine tasting in a cave | 무주군 적상면 산성로 359
muju_taekwondo palace muju 36.0096 127.7754 1.5 day | 태권도원|跆拳道园|Taekwondowon|テコンドー院 | 태권도 시범과 체험 | Taekwondo shows and experiences | 무주군 설천면 무설로 1482
muju_jeoksang nature muju 35.9564 127.6985 1 day | 적상산 전망대|赤裳山瞭望台|Jeoksangsan Observatory|赤裳山展望台 | 산 위 호수와 전망대 · 안국사 | Mountaintop lake, lookout and Anguksa | 무주군 적상면 북창리
muju_market food muju 36.0070 127.6610 1 day lunch | 무주반딧불장터|茂朱萤火虫市场|Muju Bandibul Market|茂朱ホタル市場 | 어죽·산채 먹거리 시장 | Market for fish porridge and mountain greens | 무주군 무주읍 장터로
iksan_mireuksa palace iksan 36.0122 127.0306 1.5 day | 미륵사지|弥勒寺址|Mireuksa Temple Site|弥勒寺址 | 백제 석탑 · 유네스코 세계유산 | Baekje stone pagoda, UNESCO site | 익산시 금마면 미륵사지로 362
iksan_wanggung palace iksan 35.9730 127.0550 1 day | 왕궁리 유적|王宫里遗址|Wanggung-ri Site|王宮里遺跡 | 백제 왕궁 터와 오층석탑 | Baekje palace site with a five-story pagoda | 익산시 왕궁면 궁성로 666
iksan_jewel palace iksan 36.0110 127.0180 1 day | 익산 보석박물관|益山宝石博物馆|Iksan Jewelry Museum|益山宝石博物館 | 보석 전시와 체험 | Gem exhibits and craft | 익산시 왕궁면 호반로 8
iksan_nabawi palace iksan 36.1377 127.0003 0.75 day | 나바위성당|罗巴威圣堂|Nabawi Catholic Church|ナバウィ聖堂 | 한옥과 서양식이 섞인 옛 성당 | Old church mixing hanok and Western styles | 익산시 망성면 나바위1길 146
iksan_seodong nature iksan 36.0016 127.0599 0.75 day | 서동공원|薯童公园|Seodong Park|薯童公園 | 호숫가 공원 · 마한박물관 | Lakeside park with the Mahan Museum | 익산시 금마면 고도9길
iksan_set fun iksan 36.1100 127.0400 0.75 day | 익산 교도소세트장|益山监狱拍摄地|Iksan Prison Film Set|益山刑務所セット場 | 드라마·영화 촬영지 | Film and drama shooting location | 익산시 성당면 와초리
iksan_market food iksan 35.9410 126.9480 1 day lunch | 익산 중앙시장|益山中央市场|Iksan Jungang Market|益山中央市場 | 익산역 앞 시장 먹거리 | Market by Iksan Station | 익산시 중앙로
yeongju_buseoksa palace yeongju 36.9974 128.6866 1.5 eve | 부석사|浮石寺|Buseoksa Temple|浮石寺 | 무량수전 · 유네스코 산사 · 노을 | Muryangsujeon hall, UNESCO temple, sunset views | 영주시 부석면 부석사로 345
yeongju_sosu palace yeongju 36.9252 128.5801 1 day | 소수서원|绍修书院|Sosu Seowon|紹修書院 | 첫 사액서원 · 유네스코 세계유산 | Korea's first royal-chartered academy, UNESCO | 영주시 순흥면 소백로 2740
yeongju_seonbi palace yeongju 36.9270 128.5798 1 day | 선비촌|士人村|Seonbichon Village|ソンビ村 | 조선 선비 마을 재현 한옥 | Recreated Joseon scholars' hanok village | 영주시 순흥면 소백로 2796
yeongju_museom palace yeongju 36.7308 128.6233 1 day | 무섬마을|水岛村|Museom Village|ムソム村 | 외나무다리가 있는 강마을 | River village with a single-log bridge | 영주시 문수면 무섬로
yeongju_huibang nature yeongju 36.9181 128.4581 1.5 day | 희방폭포|喜方瀑布|Huibang Falls|喜方滝 | 소백산 큰 폭포와 희방사 | Large Sobaeksan waterfall near Huibangsa | 영주시 풍기읍 수철리
yeongju_insam food yeongju 36.8731 128.5241 1 day | 풍기인삼시장|丰基人参市场|Punggi Ginseng Market|豊基高麗人参市場 | 인삼 시장 | Ginseng market | 영주시 풍기읍 동부리
yeongju_modern palace yeongju 36.8240 128.6250 0.75 day | 영주 근대역사문화거리|荣州近代历史文化街|Yeongju Modern History Street|栄州近代歴史文化通り | 옛 건물이 남은 골목 | Lanes with early-modern buildings | 영주시 관사골
mungyeong_saejae palace mungyeong 36.7710 128.0737 2 day | 문경새재|闻庆鸟岭|Mungyeong Saejae|聞慶セジェ | 옛 과거길 관문 숲길 | Old scholars' pass with forest gate trail | 문경시 문경읍 새재로 932
mungyeong_set palace mungyeong 36.7718 128.0746 1 day | 문경새재 오픈세트장|闻庆鸟岭影视城|Mungyeong Saejae Open Set|聞慶セジェオープンセット | 사극 촬영 세트장 | Historical drama film set | 문경시 문경읍 새재로 932
mungyeong_railbike fun mungyeong 36.6960 128.1390 1.5 day | 문경 철로자전거|闻庆铁路自行车|Mungyeong Rail Bike|聞慶レールバイク | 옛 철길 레일바이크 | Rail bikes on an old line | 문경시 마성면 진남1길
mungyeong_coal palace mungyeong 36.6453 128.0664 1 day | 문경석탄박물관|闻庆煤炭博物馆|Mungyeong Coal Museum|聞慶石炭博物館 | 옛 탄광 갱도 체험 | Old coal mine tunnel experience | 문경시 가은읍 왕능길 112
mungyeong_gomo palace mungyeong 36.6615 128.1294 1 day | 고모산성·진남교반|姑母山城·镇南桥畔|Gomosanseong & Jinnamgyoban|姑母山城・鎮南橋畔 | 산성과 강 굽이 전망 | Hill fortress over a river bend | 문경시 마성면 신현리
mungyeong_market food mungyeong 36.5880 128.1930 1 day lunch | 점촌중앙시장|店村中央市场|Jeomchon Jungang Market|店村中央市場 | 시내 전통시장 | Downtown traditional market | 문경시 점촌동
yeongdeok_ganggu food yeongdeok 36.3590 129.3880 1.5 day lunch | 강구항 대게거리|江口港大蟹街|Ganggu Port Snow Crab Street|江口港ズワイガニ通り | 대게 식당이 모인 항구 거리 | Port street of snow-crab restaurants | 영덕군 강구면 강구리
yeongdeok_haemaji nature yeongdeok 36.4284 129.4343 1 am | 해맞이공원·창포말등대|迎日公园·菖蒲末灯塔|Haemaji Park & Changpomal Lighthouse|日の出公園・菖蒲末灯台 | 바다 해돋이 공원과 등대 | Sunrise park and lighthouse | 영덕군 영덕읍 창포리
yeongdeok_windfarm nature yeongdeok 36.4200 129.4000 0.75 day | 영덕풍력발전단지|盈德风力发电园|Yeongdeok Wind Farm|盈徳風力発電団地 | 언덕 위 풍차 전망 | Hilltop wind turbines with sea views | 영덕군 영덕읍 창포리
yeongdeok_goraebul nature yeongdeok 36.5972 129.4105 1 day | 고래불해수욕장|鲸火海水浴场|Goraebul Beach|コレブル海水浴場 | 길고 넓은 모래 해변 | Long, wide sandy beach | 영덕군 병곡면 병곡리
yeongdeok_goesi palace yeongdeok 36.5240 129.4040 0.75 day | 괴시리 전통마을|槐市里传统村|Goesi-ri Traditional Village|槐市里伝統村 | 고택이 모인 옛 마을 | Old village of traditional houses | 영덕군 영해면 괴시리
yeongdeok_chayu food yeongdeok 36.4899 129.4430 1 day lunch | 차유마을(대게원조마을)|遮踰村|Chayu Village|遮踰村 | 대게 원조 마을 어촌 | Fishing village known as snow crab's home | 영덕군 축산면 경정리
uljin_bulyeongsa palace uljin 36.9400 129.2730 1 day | 불영사|佛影寺|Bulyeongsa Temple|仏影寺 | 계곡 안 조용한 절 | Quiet temple in a valley | 울진군 금강송면 불영사길 48
uljin_seongnyugul nature uljin 36.9559 129.3794 1 day | 성류굴|圣留窟|Seongnyugul Cave|聖留窟 | 강가 석회 동굴 | Limestone cave by the river | 울진군 근남면 성류굴로 221
uljin_deokgu fun uljin 37.0792 129.2842 1.5 day | 덕구온천|德邱温泉|Deokgu Hot Spring|徳邱温泉 | 자연 용출 온천 · 계곡길 | Natural hot spring and valley trail | 울진군 북면 덕구온천로
uljin_mangyang palace uljin 36.9672 129.4123 0.5 day | 망양정|望洋亭|Mangyangjeong Pavilion|望洋亭 | 바다 언덕 위 정자 · 관동팔경 | Seaside hill pavilion, one of Gwandong's eight views | 울진군 근남면 산포리
uljin_hupo food uljin 36.6780 129.4520 1 day lunch | 후포항|厚浦港|Hupo Port|厚浦港 | 대게·해산물 항구 | Port for snow crab and seafood | 울진군 후포면 후포리
uljin_skywalk fun uljin 36.6800 129.4600 0.75 day | 후포 등기산 스카이워크|厚浦登绮山天空步道|Hupo Deunggisan Skywalk|厚浦登綺山スカイウォーク | 바다 위로 뻗은 유리 다리 | Glass-floored walkway over the sea | 울진군 후포면 후포리
uljin_jukbyeon food uljin 37.0560 129.4230 1 am | 죽변항|竹边港|Jukbyeon Port|竹辺港 | 어시장 항구 · 해안 스카이레일 | Fish-market port with a coastal sky rail | 울진군 죽변면 죽변리
miryang_yeongnamnu palace miryang 35.4915 128.7539 0.75 eve | 영남루|岭南楼|Yeongnamnu Pavilion|嶺南楼 | 밀양강 위 큰 누각 · 야경 | Grand pavilion over the river, lit at night | 밀양시 중앙로 324
miryang_eoreumgol nature miryang 35.5749 128.9856 1 day | 얼음골|冰谷|Eoreumgol Ice Valley|氷谷 | 여름에 얼음이 어는 계곡 | Valley where ice forms in summer | 밀양시 산내면 남명리
miryang_cablecar fun miryang 35.5688 128.9923 1.5 day | 밀양 얼음골케이블카|密阳冰谷缆车|Miryang Eoreumgol Cable Car|密陽氷谷ケーブルカー | 천황산 쪽으로 오르는 케이블카 | Cable car toward Cheonhwangsan | 밀양시 산내면 얼음골로 241
miryang_pyochungsa palace miryang 35.5328 128.9594 1 day | 표충사|表忠寺|Pyochungsa Temple|表忠寺 | 재약산 아래 계곡 절 | Valley temple below Jaeyaksan | 밀양시 단장면 표충로 1338
miryang_wiyangji nature miryang 35.5463 128.7159 0.75 day | 위양지|位良池|Wiyangji Pond|位良池 | 봄 이팝나무 연못 | Pond framed by white blossoms in spring | 밀양시 부북면 위양리
miryang_maneosa palace miryang 35.4541 128.8470 0.75 day | 만어사|万鱼寺|Maneosa Temple|万魚寺 | 소리 나는 너덜 바위 절 | Temple above a field of ringing rocks | 밀양시 삼랑진읍 만어로 776
miryang_market food miryang 35.4880 128.7510 1 day lunch | 밀양아리랑시장|密阳阿里郎市场|Miryang Arirang Market|密陽アリラン市場 | 시내 전통시장 · 돼지국밥 | Downtown market; try pork soup | 밀양시 내일동
"""
OV = r"""
cb_z2 | P cb_magellan palace 10.2936 123.9020 0.3 | 마젤란 십자가||Magellan's Cross| | 산토니뇨 성당 옆 십자가 정자 | Cross kiosk beside the Basilica del Santo Niño | Magellan's Cross Cebu
cb_z2 | P cb_sanpedro palace 10.2925 123.9060 0.75 | 산 페드로 요새||Fort San Pedro| | 스페인 시대 삼각형 요새 | Spanish-era triangular fort | Fort San Pedro Cebu
cb_z2 | P cb_taoist palace 10.3343 123.8880 0.75 | 세부 도교 사원||Cebu Taoist Temple| | 언덕 위 중국 사원 · 시내 전망 | Hillside Chinese temple with city views | Cebu Taoist Temple
cb_z2 | P cb_tops night 10.3683 123.8710 1 night | 탑스 전망대||Tops Lookout| | 세부 시내 야경 전망대 · 차 약 40분 | Night-view lookout over Cebu, about 40 min by car | Tops Lookout Cebu
cb_z2 | P cb_ayala shop 10.3180 123.9050 2 | 아얄라 센터 세부||Ayala Center Cebu| | 시내 대형 쇼핑몰 | Large downtown shopping mall | Ayala Center Cebu
cb_z2 | P cb_sm shop 10.3115 123.9180 2 | SM 시티 세부||SM City Cebu| | 항구 근처 대형 쇼핑몰 | Large mall near the port | SM City Cebu
cb_z3 | P cb_kawasan nature 9.8020 123.3739 3 am | 카와산 폭포||Kawasan Falls| | 계단식 폭포 · 캐녀닝 · 차 약 3시간 | Tiered falls and canyoneering, about 3 h by car | Kawasan Falls Badian
sz_z1 | P sz_toro palace 34.9580 138.4060 1 | 도로 유적||Toro Ruins|登呂遺跡 | 야요이 시대 논·집터 유적과 박물관 | Yayoi-period rice-field village site and museum | Toro Ruins Shizuoka
sz_z2 | P sz_kunozan palace 34.9648 138.4676 1.5 am | 구노잔 도쇼구||Kunozan Toshogu Shrine|久能山東照宮 | 도쿠가와 이에야스를 모신 신사 · 니혼다이라에서 로프웨이 | Shrine to Tokugawa Ieyasu, by ropeway from Nihondaira | Kunozan Toshogu
sz_z3 | P sz_dream shop 35.0110 138.4890 1.5 | 에스펄스 드림플라자||S-Pulse Dream Plaza|エスパルスドリームプラザ | 시미즈항 쇼핑몰 · 스시 거리 | Shimizu port mall with a sushi street | S-Pulse Dream Plaza
sz_z3 | P sz_satta nature 35.0720 138.5409 1 am | 사쓰타토게 고개||Satta Pass|薩埵峠 | 바다와 후지산이 함께 보이는 고개 · 차 약 30분 | Pass with views of the sea and Mt. Fuji, about 30 min by car | Satta Pass
sz_z1 | P sz_tea fun 34.8144 138.1342 1.5 | 후지노쿠니 차의 도시 뮤지엄||Fujinokuni Tea City Museum|ふじのくに茶の都ミュージアム | 녹차밭 언덕의 차 박물관 · 차 약 1시간 | Tea museum among tea fields, about 1 h by car | Fujinokuni Tea City Museum
sz_z1 | P sz_sengen palace 35.2229 138.6106 1 | 후지산 혼구 센겐타이샤||Fujisan Hongu Sengen Taisha|富士山本宮浅間大社 | 후지산 신앙의 중심 신사 · 차 약 1시간 | Head shrine of Mt. Fuji worship, about 1 h by car | Fujisan Hongu Sengen Taisha
cl_z1 | P cl_smclark shop 15.1676 120.5806 2 | SM 시티 클락||SM City Clark| | 공항 근처 대형 쇼핑몰 | Large mall near the airport | SM City Clark
cl_z1 | P cl_rosary palace 15.1385 120.5900 0.5 | 앙헬레스 홀리 로사리 성당||Holy Rosary Parish Church, Angeles| | 앙헬레스 시내의 옛 석조 성당 | Old stone church in Angeles | Holy Rosary Parish Church Angeles City
cl_z1 | P cl_museum palace 15.1822 120.5269 1 | 클락 박물관||Clark Museum| | 클락 지역 역사 전시관 | Museum of Clark's local history | Clark Museum
cl_z1 | P cl_parade nature 15.1806 120.5233 1 eve | 클락 퍼레이드 그라운드||Clark Parade Grounds| | 넓은 잔디 광장 · 산책 | Broad lawn for an evening walk | Clark Parade Grounds
cl_z1 | P cl_museoangeles palace 15.1347 120.5910 0.75 | 앙헬레스 시 박물관||Museum of Angeles City| | 앙헬레스 지역 역사 박물관 · 성당 근처 | Local history museum near the church | Museum of Angeles City
cl_z1 | P cl_aqua fun 15.1878 120.5000 3 | 아쿠아 플래닛||Aqua Planet| | 대형 워터파크 · 아이와 | Large water park for families | Aqua Planet Clark
cl_z1 | P cl_dino fun 15.2075 120.5450 1.5 | 다이노서 아일랜드||Dinosaurs Island| | 공룡 모형 테마파크 · 아이와 | Dinosaur-model theme park for kids | Dinosaurs Island Clark
sn_z1 | P sn_memorial palace 15.2205 145.7215 1 | 아메리칸 메모리얼 파크||American Memorial Park| | 2차 대전 기념 공원 · 가라판 바로 옆 | WWII memorial park next to Garapan | American Memorial Park Saipan
sn_z1 | P sn_sugar palace 15.2016 145.7216 0.5 | 슈가킹 공원||Sugar King Park| | 옛 사탕수수 산업 기념 공원 | Park remembering the old sugar industry | Sugar King Park Saipan
sn_z3 | P sn_lastcmd palace 15.2808 145.8057 0.5 | 라스트 커맨드 포스트||Last Command Post| | 2차 대전 일본군 마지막 사령부 터 | Site of the last Japanese command post in WWII | Last Command Post Saipan
sn_z3 | P sn_tapochau nature 15.1820 145.7430 1 am | 타포차우산||Mount Tapochau| | 섬 가장 높은 곳 · 섬 전체 전망 · 차 | Island's highest point with a full view, by car | Mount Tapochau
sn_z4 | P sn_ladder nature 15.1050 145.7140 1 | 래더 비치||Ladder Beach| | 절벽 아래 작은 해변 · 공항 가까움 | Small cove beach under cliffs near the airport | Ladder Beach Saipan
sn_z4 | P sn_obyan nature 15.1080 145.7350 1.5 am | 오비안 비치||Obyan Beach| | 남부의 맑은 해변 · 스노클링 | Clear southern beach for snorkelling | Obyan Beach Saipan
tk_z6 | P tk_tsukiji food 35.6654 139.7705 1.5 am lunch | 츠키지 장외시장||Tsukiji Outer Market|築地場外市場 | 해산물·초밥·계란말이 가게가 모인 시장 | Market streets of seafood, sushi and tamagoyaki | Tsukiji Outer Market
tk_z6 | P tk_ramenst food 35.6802 139.7679 1 lunch | 도쿄역 라멘 스트리트||Tokyo Ramen Street|東京ラーメンストリート | 도쿄역 지하의 라멘 가게 모음 | Row of ramen shops under Tokyo Station | Tokyo Ramen Street
tk_z6 | P tk_monja food 35.6643 139.7825 1.5 dinner | 쓰키시마 몬자 거리||Tsukishima Monja Street|月島もんじゃストリート | 몬자야키 가게가 늘어선 거리 | Street lined with monjayaki restaurants | Tsukishima Monja Street
tk_z1 | P tk_ameyoko food 35.7100 139.7745 1 | 아메요코 시장||Ameyoko Market|アメ横 | 우에노역 옆 시장 골목 · 간식·건어물 | Market street by Ueno Station for snacks and dried goods | Ameyoko
tk_z3 | P tk_harmonica food 35.7038 139.5793 1 eve dinner | 기치조지 하모니카 요코초||Kichijoji Harmonica Yokocho|吉祥寺ハモニカ横丁 | 좁은 골목의 작은 식당·술집 | Narrow alleys of tiny eateries and bars | Harmonica Yokocho
tk_z2 | P tk_ebisu food 35.6482 139.7107 1.5 eve dinner | 에비스 요코초||Ebisu Yokocho|恵比寿横丁 | 작은 이자카야가 모인 골목 | Covered alley of small izakaya | Ebisu Yokocho
tk_z4 | P tk_toyosu food 35.6450 139.7846 1.5 am | 도요스 시장||Toyosu Market|豊洲市場 | 수산 도매시장 · 견학과 초밥 | Wholesale fish market with sushi and viewing decks | Toyosu Market
tk_z6 | P tk_ginza shop 35.6721 139.7639 2 | 긴자||Ginza|銀座 | 백화점과 명품 거리 | Department stores and luxury streets | Ginza
tk_z1 | P tk_akiba shop 35.6984 139.7730 1.5 | 아키하바라||Akihabara|秋葉原 | 전자제품·애니메이션 상점가 | Electronics and anime shopping district | Akihabara
tk_z2 | P tk_omotesando shop 35.6652 139.7124 1.5 | 오모테산도||Omotesando|表参道 | 가로수길 브랜드 매장 거리 | Tree-lined avenue of brand stores | Omotesando
tk_z1 | P tk_skytree shop 35.7102 139.8111 2 | 도쿄 스카이트리 타운·솔라마치||Tokyo Skytree Town & Solamachi|東京スカイツリータウン・ソラマチ | 전망대 아래 쇼핑몰 | Shopping mall below the Skytree observation tower | Tokyo Solamachi
tk_z1 | P tk_kappabashi shop 35.7143 139.7889 1 | 갓파바시 도구 거리||Kappabashi Kitchen Town|かっぱ橋道具街 | 주방용품·음식 모형 가게 거리 | Street of kitchenware and food-model shops | Kappabashi
os_z1 | P os_uranamba food 34.6640 135.5030 1.5 eve dinner | 우라난바||Ura-Namba|裏なんば | 난바 뒷골목의 작은 술집·식당 | Back alleys of small bars and eateries in Namba | Ura Namba
os_z1 | P os_hozenji food 34.6680 135.5033 0.75 eve | 호젠지 요코초||Hozenji Yokocho|法善寺横丁 | 돌길 골목의 오래된 식당가 | Stone-paved alley of old restaurants | Hozenji Yokocho
os_z2 | P os_tenma food 34.7049 135.5123 1.5 eve dinner | 덴마 이자카야 거리||Tenma|天満 | 저렴한 이자카야가 모인 동네 | Neighbourhood packed with cheap izakaya | Tenma Osaka
os_z2 | P os_ohatsu food 34.7010 135.5010 1 eve | 오하쓰텐진 우라산도||Ohatsu Tenjin Urasando|お初天神裏参道 | 우메다의 작은 식당 골목 | Alley of small eateries in Umeda | Ohatsu Tenjin Urasando
os_z1 | P os_kizu food 34.6573 135.5000 1 am lunch | 기즈 시장||Kizu Market|木津市場 | 아침 도매시장 · 해산물 식당 | Morning wholesale market with seafood eateries | Kizu Market
os_z1 | P os_tsuruhashi food 34.6650 135.5310 1 lunch | 쓰루하시 시장||Tsuruhashi Market|鶴橋市場 | 야키니쿠와 시장 골목 | Market alleys famous for yakiniku | Tsuruhashi Market
os_z2 | P os_tenjinbashi shop 34.6990 135.5120 1.5 | 덴진바시스지 상점가||Tenjinbashisuji Shopping Street|天神橋筋商店街 | 일본에서 가장 긴 아케이드 상점가 | Japan's longest covered shopping street | Tenjinbashisuji
os_z2 | P os_umeda shop 34.7034 135.4976 2 | 우메다 쇼핑가||Umeda|梅田 | 백화점과 대형 쇼핑몰이 모인 오사카역 주변 | Department stores and malls around Osaka Station | Umeda
os_z1 | P os_parks shop 34.6617 135.5021 1.5 | 난바 파크스||Namba Parks|なんばパークス | 옥상 정원이 있는 쇼핑몰 | Shopping mall with a rooftop garden | Namba Parks
os_z1 | P os_amemura shop 34.6721 135.4979 1 | 아메리카무라||Amerikamura|アメリカ村 | 젊은 패션·잡화 거리 | Youth fashion and vintage shopping area | Amerikamura
os_z1 | P os_denden shop 34.6592 135.5058 1 | 덴덴타운||Den Den Town|でんでんタウン | 전자제품·애니메이션 거리 | Electronics and anime street | Den Den Town
ky_z5 | P ky_nishiki food 35.0050 135.7656 1 lunch | 니시키 시장||Nishiki Market|錦市場 | 교토의 부엌으로 불리는 시장 골목 | Covered market street called Kyoto's kitchen | Nishiki Market
ky_z5 | P ky_pontocho food 35.0060 135.7711 1 eve dinner | 폰토초||Pontocho|先斗町 | 강변 좁은 골목의 식당가 | Narrow riverside alley of restaurants | Pontocho
ky_z5 | P ky_kiyamachi food 35.0100 135.7705 1 eve | 기야마치 거리||Kiyamachi|木屋町 | 운하를 따라 늘어선 식당·술집 | Restaurants and bars along a small canal | Kiyamachi
ky_z5 | P ky_ramenkoji food 34.9850 135.7590 1 lunch | 교토 라멘 고지||Kyoto Ramen Koji|京都拉麺小路 | 교토역 빌딩 10층 라멘 가게 모음 | Ramen shops on the 10th floor of Kyoto Station | Kyoto Ramen Koji
ky_z2 | P ky_sake food 34.9289 135.7616 1.5 | 후시미 사케 양조 거리||Fushimi Sake District|伏見酒蔵 | 사케 양조장과 시음 · 운하 | Sake breweries and tastings by the canal | Gekkeikan Okura Sake Museum
ky_z3 | P ky_arashiyamast food 35.0103 135.6816 1 | 아라시야마 상점가||Arashiyama Main Street|嵐山商店街 | 간식·기념품 가게 거리 | Street of snacks and souvenir shops | Arashiyama
ky_z4 | P ky_demachi food 35.0303 135.7692 1 | 데마치 마스가타 상점가||Demachi Masugata Shopping Street|出町桝形商店街 | 동네 시장 분위기의 아케이드 | Local covered market street | Demachi Masugata Shotengai
ky_z4 | P ky_ichijoji food 35.0442 135.7874 1 lunch dinner | 이치조지 라멘 거리||Ichijoji Ramen Street|一乗寺ラーメン街道 | 라멘 가게가 모인 거리 | Street known for many ramen shops | Ichijoji
ky_z1 | P ky_sannenzaka shop 34.9960 135.7810 1 | 산넨자카·니넨자카||Sannenzaka & Ninenzaka|三年坂・二年坂 | 기요미즈데라로 오르는 기념품 돌길 | Stone-paved slopes of shops leading to Kiyomizu-dera | Sannenzaka
ky_z5 | P ky_kawaramachi shop 35.0037 135.7682 1.5 | 시조 가와라마치||Shijo Kawaramachi|四条河原町 | 백화점이 모인 교토 번화가 | Kyoto's main shopping crossroads | Shijo Kawaramachi
ky_z5 | P ky_teramachi shop 35.0050 135.7677 1 | 데라마치·신쿄고쿠 상점가||Teramachi & Shinkyogoku|寺町・新京極 | 지붕 덮인 상점가 | Covered shopping arcades | Shinkyogoku
ky_z5 | P ky_station shop 34.9867 135.7585 1.5 | 교토역 빌딩||Kyoto Station Building|京都駅ビル | 역과 백화점·식당가가 한 건물 | Station building with department store and restaurants | Kyoto Station
ky_z4 | P ky_handicraft shop 35.0176 135.7803 1 | 교토 핸디크래프트 센터||Kyoto Handicraft Center|京都ハンディクラフトセンター | 전통 공예품 상점 | Store for traditional crafts | Kyoto Handicraft Center
fk_z2 | P fk_yanagibashi food 33.5850 130.4040 1 am lunch | 야나기바시 연합시장||Yanagibashi Rengo Market|柳橋連合市場 | 해산물 가게와 식당이 있는 시장 | Market of seafood stalls and eateries | Yanagibashi Rengo Market
fk_z2 | P fk_nagahama food 33.5946 130.3896 1 lunch dinner | 나가하마 라멘 거리||Nagahama|長浜 | 하카타 라멘으로 알려진 시장 동네 | Fish-market area known for Hakata ramen | Nagahama Fish Market
fk_z2 | P fk_tenjinyatai food 33.5903 130.3998 1.5 night dinner | 텐진 야타이||Tenjin yatai|天神屋台 | 텐진 거리의 포장마차 | Open-air food stalls in Tenjin | Tenjin Fukuoka
fk_z1 | P fk_menkaido food 33.5900 130.4200 1 lunch | 하카타 멘카이도||Hakata Menkaido|博多めん街道 | 하카타역 라멘 가게 모음 | Row of ramen shops in Hakata Station | Hakata Menkaido
fk_z3 | P fk_dazaifust food 33.5200 130.5320 1 | 다자이후 오모테산도||Dazaifu Omotesando|太宰府表参道 | 우메가에모치 가게가 늘어선 참배길 | Approach lined with umegae-mochi shops | Dazaifu Tenmangu Omotesando
fk_z2 | P fk_nishijin food 33.5830 130.3600 1 | 니시진 상점가||Nishijin Shopping Street|西新商店街 | 동네 시장과 리어카 노점 | Local shopping street with cart stalls | Nishijin Shotengai
fk_z1 | P fk_hakata1 food 33.5900 130.4210 1 | 하카타 1번가||Hakata 1st Street|博多1番街 | 하카타역 지하 식당가 | Restaurant arcade under Hakata Station | Hakata 1bangai
fk_z2 | P fk_daimyo shop 33.5893 130.3932 1.5 | 다이묘 거리||Daimyo|大名 | 편집숍·카페가 모인 동네 | Area of select shops and cafés | Daimyo Fukuoka
fk_z1 | P fk_kawabata shop 33.5940 130.4060 1 | 가와바타 상점가||Kawabata Shopping Arcade|川端通商店街 | 하카타의 오래된 아케이드 | Old covered shopping arcade in Hakata | Kawabata Shotengai
tp_z1 | P tp_raohe food 25.0507 121.5760 1.5 night dinner | 라오허제 야시장||Raohe Night Market|饒河街夜市 | 후추빵으로 알려진 야시장 | Night market known for pepper buns | Raohe Night Market
tp_z3 | P tp_ningxia food 25.0562 121.5152 1.5 night dinner | 닝샤 야시장||Ningxia Night Market|寧夏夜市 | 대만 길거리 음식이 모인 야시장 | Night market packed with Taiwanese street food | Ningxia Night Market
tp_z1 | P tp_yongkang food 25.0325 121.5297 1.5 lunch | 융캉제||Yongkang Street|永康街 | 우육면·소룡포 식당이 모인 거리 | Street of beef-noodle and soup-dumpling restaurants | Yongkang Street
tp_z1 | P tp_linjiang food 25.0298 121.5557 1 night dinner | 린장제(통화) 야시장||Linjiang Street Night Market|臨江街夜市 | 101 근처 동네 야시장 | Neighbourhood night market near Taipei 101 | Linjiang Street Night Market
tp_z3 | P tp_dihua food 25.0560 121.5100 1 | 디화제||Dihua Street|迪化街 | 건어물·차·한약재 옛 거리 | Old street of dried goods, tea and herbs | Dihua Street
tp_z1 | P tp_gongguan food 25.0133 121.5347 1 night | 공관 야시장||Gongguan Night Market|公館夜市 | 대학가 야시장 · 버블티 | University-area night market, bubble tea | Gongguan Night Market
tp_z1 | P tp_dongmen food 25.0340 121.5290 1 am | 동먼 시장||Dongmen Market|東門市場 | 아침 시장과 간식 | Morning market with snacks | Dongmen Market
tp_z1 | P tp_xinyi shop 25.0360 121.5669 2 | 신이 쇼핑구||Xinyi Shopping District|信義商圈 | 101 주변 백화점 거리 | Department stores around Taipei 101 | Xinyi Shopping District
tp_z1 | P tp_eastdistrict shop 25.0416 121.5493 1.5 | 둥취(중샤오둔화)||East District|東區 | 브랜드 매장과 골목 상점 | Brand stores and side-street shops | Zhongxiao Dunhua
tp_z3 | P tp_huashan shop 25.0440 121.5290 1 | 화산1914 문창원구||Huashan 1914 Creative Park|華山1914文化創意產業園區 | 옛 양조장을 바꾼 디자인 상점·전시 공간 | Former winery turned design shops and galleries | Huashan 1914
tp_z1 | P tp_songshan shop 25.0450 121.5595 1 | 송산 문창원구||Songshan Cultural and Creative Park|松山文創園區 | 옛 담배공장을 바꾼 디자인 공간 | Former tobacco factory turned design space | Songshan Cultural and Creative Park
hk_z3 | P hk_temple food 22.3064 114.1700 1.5 night dinner | 템플 스트리트 야시장||Temple Street Night Market|廟街夜市 | 노점과 해산물 대排档이 있는 야시장 | Night market with stalls and open-air seafood | Temple Street Night Market
hk_z2 | P hk_graham food 22.2832 114.1538 0.75 am | 그레이엄 스트리트 시장||Graham Street Market|嘉咸街街市 | 센트럴의 오래된 노천 시장 | Old open-air market in Central | Graham Street Market
hk_z1 | P hk_knutsford food 22.3010 114.1731 1 eve dinner | 너츠포드 테라스||Knutsford Terrace|諾士佛臺 | 침사추이 식당·바 골목 | Tsim Sha Tsui terrace of restaurants and bars | Knutsford Terrace
hk_z2 | P hk_soho food 22.2823 114.1529 1.5 eve dinner | 소호·할리우드 로드||SoHo & Hollywood Road|蘇豪 | 언덕 골목의 식당가 | Hillside lanes of restaurants | SoHo Hong Kong
hk_z3 | P hk_leiyuemun food 22.2850 114.2385 1.5 dinner | 레이유문 해산물 거리||Lei Yue Mun Seafood Bazaar|鯉魚門 | 직접 고른 해산물을 요리해 주는 어촌 | Fishing village where seafood is cooked to order | Lei Yue Mun
hk_z3 | P hk_mkfood food 22.3191 114.1712 1 eve | 몽콕 길거리 음식 거리||Mong Kok street food|旺角小食 | 어묵·와플 등 노점 간식 | Stalls of fish balls, egg waffles and snacks | Fa Yuen Street
hk_z2 | P hk_dried shop 22.2879 114.1477 1 | 성완 건어물 거리||Sheung Wan Dried Seafood Street|上環海味街 | 건어물·약재 가게 거리 | Street of dried seafood and herbal shops | Des Voeux Road West
hk_z4 | P hk_taio food 22.2542 113.8636 2 | 타이오 어촌||Tai O Fishing Village|大澳 | 수상가옥과 건어물 어촌 | Stilt-house fishing village with dried seafood | Tai O
hk_z1 | P hk_harbourcity shop 22.2970 114.1684 2 | 하버시티||Harbour City|海港城 | 침사추이 바닷가 대형 쇼핑몰 | Huge harbourfront mall in Tsim Sha Tsui | Harbour City
hk_z2 | P hk_causeway shop 22.2794 114.1829 2 | 코즈웨이베이||Causeway Bay|銅鑼灣 | 백화점과 쇼핑몰이 모인 번화가 | Busy district of department stores and malls | Causeway Bay
hk_z4 | P hk_citygate shop 22.2895 113.9415 2 | 시티게이트 아울렛||Citygate Outlets|東薈城名店倉 | 공항 가까운 퉁청 아울렛 | Outlet mall in Tung Chung near the airport | Citygate Outlets
bk_z1 | P bk_yaowarat food 13.7412 100.5083 1.5 night dinner | 야왈랏(차이나타운)||Yaowarat|เยาวราช | 저녁 길거리 음식 거리 | Chinatown street of evening street food | Yaowarat Road
bk_z4 | P bk_otk food 13.7971 100.5476 1 lunch | 오또꼬 시장||Or Tor Kor Market|ตลาด อ.ต.ก. | 과일과 반찬이 좋은 실내 시장 | Covered market of fruit and prepared food | Or Tor Kor Market
bk_z3 | P bk_jodd food 13.7570 100.5660 1.5 night dinner | 쩟페어 야시장||Jodd Fairs|จ๊อดแฟร์ | 길거리 음식 야시장 | Street-food night market | Jodd Fairs
bk_z1 | P bk_thatien food 13.7465 100.4906 0.75 am | 타 티안 시장||Tha Tien Market|ท่าเตียน | 왓 포 옆 강변 시장 | Riverside market next to Wat Pho | Tha Tien
bk_z2 | P bk_banglamphu food 13.7629 100.4969 1 | 방람푸 시장||Bang Lamphu Market|ตลาดบางลำพู | 카오산 옆 시장 · 간식 | Market by Khao San for snacks | Bang Lamphu
bk_z3 | P bk_sooksiam food 13.7268 100.5103 1.5 lunch dinner | 쑥시암(아이콘시암)||SookSiam (ICONSIAM)| | 태국 각 지방 음식을 모은 실내 수상시장 | Indoor floating-market food hall in ICONSIAM | ICONSIAM
bk_z5 | P bk_damnoen food 13.5198 99.9594 3 am | 담넌 사두악 수상시장||Damnoen Saduak Floating Market|ตลาดน้ำดำเนินสะดวก | 배 위 시장 · 차 약 2시간 | Boat market, about 2 h by car | Damnoen Saduak Floating Market
bk_z5 | P bk_maeklong food 13.4077 100.0009 1.5 | 매끌롱 기찻길 시장||Maeklong Railway Market|ตลาดร่มหุบ | 기차가 지나가는 시장 · 차 약 1시간 30분 | Market on the railway tracks, about 1.5 h by car | Maeklong Railway Market
bk_z3 | P bk_iconsiam shop 13.7268 100.5103 2 | 아이콘시암||ICONSIAM| | 짜오프라야 강변 대형 쇼핑몰 | Huge riverside shopping mall | ICONSIAM
bk_z3 | P bk_emporium shop 13.7309 100.5692 2 | 엠포리움·엠쿼티어||EmQuartier & Emporium| | 프롬퐁역 쇼핑몰 | Shopping malls at Phrom Phong | EmQuartier
bk_z3 | P bk_centralworld shop 13.7466 100.5391 2 | 센트럴월드||CentralWorld| | 시암 근처 대형 쇼핑몰 | Huge mall near Siam | CentralWorld
bk_z3 | P bk_asiatique night 13.7040 100.5030 1.5 night | 아시아티크||Asiatique The Riverfront| | 강변 야시장 쇼핑몰 · 대관람차 | Riverside night-market mall with a Ferris wheel | Asiatique
sg_z1 | P sg_laupasat food 1.2806 103.8505 1 lunch dinner | 라우파삿||Lau Pa Sat| | 금융가 호커센터 · 밤엔 사테 거리 | Hawker centre in the CBD, satay street at night | Lau Pa Sat
sg_z2 | P sg_maxwell food 1.2794 103.8467 1 lunch | 맥스웰 푸드센터||Maxwell Food Centre| | 치킨라이스로 알려진 호커센터 | Hawker centre known for chicken rice | Maxwell Food Centre
sg_z3 | P sg_newton food 1.3121 103.8393 1 dinner | 뉴턴 푸드센터||Newton Food Centre| | 해산물·사테 호커센터 | Hawker centre for seafood and satay | Newton Food Centre
sg_z2 | P sg_tiongbahru food 1.2852 103.8323 1 am | 티옹바루 시장||Tiong Bahru Market| | 동네 시장과 호커센터 | Neighbourhood market and hawker centre | Tiong Bahru Market
sg_z2 | P sg_tekka food 1.3062 103.8506 1 lunch | 테카 센터||Tekka Centre| | 리틀인디아의 시장·호커센터 | Market and hawker centre in Little India | Tekka Centre
sg_z1 | P sg_gluttons food 1.2895 103.8569 1 dinner | 글루턴스 베이||Makansutra Gluttons Bay| | 마리나 바닷가 노천 호커 | Open-air hawker stalls by Marina Bay | Gluttons Bay
sg_z2 | P sg_chinatownfood food 1.2830 103.8440 1 dinner | 차이나타운 푸드 스트리트||Chinatown Food Street| | 스미스 스트리트 노천 식당가 | Open-air food street on Smith Street | Chinatown Food Street
sg_z1 | P sg_mbsshops shop 1.2840 103.8589 2 | 마리나베이샌즈 숍스||The Shoppes at Marina Bay Sands| | 명품 쇼핑몰 · 실내 운하 | Luxury mall with an indoor canal | The Shoppes at Marina Bay Sands
sg_z2 | P sg_bugis shop 1.3006 103.8549 1.5 | 부기스 스트리트||Bugis Street| | 저렴한 잡화·기념품 시장 | Market for cheap goods and souvenirs | Bugis Street
sg_z2 | P sg_haji shop 1.3012 103.8587 1 | 하지 레인·캄퐁글람||Haji Lane & Kampong Glam| | 벽화 골목의 편집숍·카페 | Mural lane of boutiques and cafés | Haji Lane
sg_z4 | P sg_vivo shop 1.2644 103.8230 2 | 비보시티||VivoCity| | 센토사 가는 길의 대형 쇼핑몰 | Large mall on the way to Sentosa | VivoCity
"""
NEW_ZONES = {"sn_z4": ("sn_z3", "남부 | South"), "tk_z6": ("tk_z5", "긴자·도쿄역 | Ginza & Tokyo Stn"), "ky_z5": ("ky_z4", "교토역·가와라마치 | Kyoto Stn & Kawaramachi")}   # 새 구역: 이 구역 뒤에 만든다
