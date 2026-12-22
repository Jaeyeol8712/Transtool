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
yangyang_jukdo nature yangyang 37.9756 128.7596 1 day | 죽도해변|竹岛海边|Jukdo Beach|チュクト海辺 | 서핑 해변 · 죽도정 | Surf beach with Jukdo pavilion | 양양군 현남면 시변리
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
boryeong_sanghwawon nature boryeong 36.2650 126.5280 1.5 day | 죽도 상화원|竹岛尚和园|Sanghwawon Garden, Jukdo|チュクト尚和園 | 섬 전체 회랑 정원 · 주말 개방 | Island garden with a covered walkway, open weekends | 보령시 남포면 남포방조제로 408-52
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
jinju_arboretum nature jinju 35.1525 128.2873 2 day | 경남수목원|庆南树木园|Gyeongnam Arboretum|慶南樹木園 | 넓은 숲과 온실 | Large forest arboretum with a greenhouse | 진주시 이반성면 수목원로 386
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
yeongwol_gossi nature yeongwol 37.1296 128.5329 1 day | 고씨굴|高氏窟|Gossigul Cave|高氏窟 | 남한강 옆 석회 동굴 | Limestone cave by the Namhangang | 영월군 김삿갓면 영월동로 1117
yeongwol_kimsatgat palace yeongwol 37.1140 128.6670 1 day | 김삿갓 유적지|金笠遗址|Kim Sakgat Historic Site|金笠遺跡地 | 방랑 시인 김삿갓 묘와 문학관 | Tomb and museum of the wandering poet | 영월군 김삿갓면 김삿갓로
yeongwol_seobu food yeongwol 37.1830 128.4640 1 day lunch | 영월 서부시장|宁越西部市场|Yeongwol Seobu Market|寧越西部市場 | 메밀전병·닭강정 먹거리 | Market for buckwheat crepes and fried chicken | 영월군 영월읍 하송리
yeongwol_seondol nature yeongwol 37.2057 128.4331 0.5 day | 선돌|仙石|Seondol Rock|仙石 | 강가에 솟은 큰 바위 전망 | Lookout over a tall rock pillar by the river | 영월군 영월읍 방절리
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
boseong_yulpo nature boseong 34.6698 127.0906 1 eve | 율포솔밭해수욕장|栗浦松林海水浴场|Yulpo Pine Beach|栗浦松林海水浴場 | 솔숲 해변 · 해수녹차탕 | Pine-lined beach with a tea seawater spa | 보성군 회천면 율포리
boseong_literature palace boseong 34.8492 127.3522 1 day | 태백산맥문학관|太白山脉文学馆|Taebaek Mountains Literature Museum|太白山脈文学館 | 소설 '태백산맥' 문학관 · 벌교 | Museum for the novel Taebaek Mountains in Beolgyo | 보성군 벌교읍 홍암로 89-19
boseong_kkomak food boseong 34.8450 127.3440 1 day lunch | 벌교 꼬막 거리|筏桥血蚶街|Beolgyo Cockle Street|筏橋ハイガイ通り | 꼬막정식 식당가 | Restaurants for cockle set meals | 보성군 벌교읍 일대
boseong_deungnyang fun boseong 34.7470 127.1620 0.75 day | 득량역 추억의 거리|得粮站回忆街|Deungnyang Station Retro Street|得粮駅思い出通り | 1970~80년대 거리 재현 | Recreated 1970s–80s street | 보성군 득량면 오봉리
boseong_market food boseong 34.7710 127.0800 1 am | 보성전통시장|宝城传统市场|Boseong Market|宝城伝統市場 | 읍내 5일장 | Town five-day market | 보성군 보성읍
yangpyeong_dumulmeori nature yangpyeong 37.5328 127.3159 1 am | 두물머리|两水头|Dumulmeori|両水頭 | 남한강과 북한강이 만나는 곳 · 물안개 | Where two rivers meet, known for morning mist | 양평군 양서면 양수리
yangpyeong_semiwon nature yangpyeong 37.5387 127.3226 1.5 day | 세미원|洗美苑|Semiwon Garden|洗美苑 | 연꽃 정원 · 배다리 | Lotus garden with a pontoon bridge | 양평군 양서면 양수로 93
yangpyeong_yongmunsa palace yangpyeong 37.5497 127.5708 1.5 day | 용문사|龙门寺|Yongmunsa Temple|龍門寺 | 천 년 넘은 은행나무가 있는 절 | Temple with a ginkgo over 1,000 years old | 양평군 용문면 용문산로 782
yangpyeong_railbike fun yangpyeong 37.4827 127.5761 1.5 day | 양평레일바이크|杨平铁路自行车|Yangpyeong Rail Bike|楊平レールバイク | 옛 중앙선 철길 레일바이크 | Rail bikes on the old Jungang Line | 양평군 용문면 경강로
yangpyeong_flower nature yangpyeong 37.5027 127.4703 1 day | 들꽃수목원|野花树木园|Deulkkot Arboretum|野花樹木園 | 강변 들꽃 정원 | Riverside wildflower garden | 양평군 양평읍 수목원길 16
yangpyeong_market food yangpyeong 37.4897 127.4918 1 am | 양평물맑은시장|杨平清水市场|Yangpyeong Market|楊平市場 | 5일장(끝자리 3·8일) | Five-day market (dates ending 3 and 8) | 양평군 양평읍 양근리
yangpyeong_okcheon food yangpyeong 37.5290 127.4900 1 day lunch | 옥천냉면 마을|玉泉冷面村|Okcheon Naengmyeon Village|玉泉冷麺村 | 냉면·완자 식당가 | Restaurants for cold noodles and meatballs | 양평군 옥천면 옥천리
donghae_chuam nature donghae 37.4791 129.1600 1 am | 추암 촛대바위|湫岩烛台岩|Chuam Candlestick Rock|湫岩ろうそく岩 | 해돋이 명소 바위 · 출렁다리 | Sunrise rock with a suspension bridge | 동해시 촛대바위길 28
donghae_mureung nature donghae 37.4620 129.0129 2 day | 무릉계곡|武陵溪谷|Mureung Valley|武陵渓谷 | 너럭바위와 폭포 계곡 · 베틀바위 | Valley of broad rocks and waterfalls | 동해시 삼화로 538
donghae_nongol palace donghae 37.5537 129.1163 1 day | 논골담길|论谷墙路|Nongol-damgil|ノンゴルダムキル | 묵호 언덕 벽화 골목 | Mural alleys on the Mukho hillside | 동해시 논골1길
donghae_dojjaebi fun donghae 37.5552 129.1191 1 day | 도째비골 스카이밸리|道째比谷天空谷|Dojjaebigol Sky Valley|トッチェビゴル スカイバレー | 바다 위 스카이워크·해랑전망대 | Skywalk and sea-view deck | 동해시 묵호진동
donghae_mukho food donghae 37.5399 129.1120 1 day lunch | 묵호항|墨湖港|Mukho Port|墨湖港 | 회·문어 어시장 항구 | Fish-market port for raw fish and octopus | 동해시 묵호진동
donghae_mangsang nature donghae 37.5923 129.0890 1 day | 망상해수욕장|望祥海水浴场|Mangsang Beach|望祥海水浴場 | 길고 넓은 모래 해변 | Long, wide sandy beach | 동해시 망상동
donghae_cheongok nature donghae 37.5248 129.1147 1 day | 천곡황금박쥐동굴|天谷黄金蝙蝠洞窟|Cheongok Cave|天谷洞窟 | 시내 한가운데 석회 동굴 | Limestone cave in the middle of town | 동해시 동굴로 50
donghae_bukpyeong food donghae 37.4870 129.1210 1 am | 북평 5일장|北坪五日集|Bukpyeong Five-day Market|北坪五日市 | 큰 5일장(끝자리 3·8일) | Big five-day market (dates ending 3 and 8) | 동해시 구미동 일대
gurye_hwaeomsa palace gurye 35.2580 127.4981 1.5 day | 화엄사|华严寺|Hwaeomsa Temple|華厳寺 | 지리산 대표 사찰 · 각황전 | Jirisan's great temple with Gakhwangjeon hall | 구례군 마산면 화엄사로 539
gurye_nogodan nature gurye 35.2937 127.5321 3 am | 노고단|老姑坛|Nogodan Peak|老姑壇 | 성삼재에서 오르는 지리산 전망 봉우리 | Jirisan viewpoint reached from Seongsamjae | 구례군 산동면 노고단로
gurye_saseongam palace gurye 35.1796 127.4797 1 day | 사성암|四圣庵|Saseongam Hermitage|四聖庵 | 절벽에 붙은 암자 · 섬진강 전망 | Cliffside hermitage over the Seomjingang | 구례군 문척면 사성암길 303
gurye_sansuyu nature gurye 35.3197 127.4702 1 day | 산수유마을|山茱萸村|Sansuyu Village|サンシュユ村 | 봄 노란 산수유꽃 마을 | Village of yellow cornelian cherry blossoms in spring | 구례군 산동면 위안리 일대
gurye_unjoru palace gurye 35.2060 127.5155 0.75 day | 운조루|云鸟楼|Unjoru House|雲鳥楼 | 조선 양반 고택 · 타인능해 쌀독 | Joseon noble house with a rice jar for the needy | 구례군 토지면 운조루길 59
gurye_piagol nature gurye 35.2699 127.5755 2 day | 피아골|稷谷|Piagol Valley|ピアゴル渓谷 | 가을 단풍 계곡 | Valley famous for autumn colours | 구례군 토지면 내동리
gurye_market food gurye 35.2103 127.4698 1 am | 구례 5일장|求礼五日集|Gurye Five-day Market|求礼五日市 | 산나물·약초 장(끝자리 3·8일) | Market of mountain greens and herbs (dates ending 3 and 8) | 구례군 구례읍 봉동리
goseong_unification palace goseong 38.5758 128.3871 1.5 day | 고성 통일전망대|高城统一瞭望台|Goseong Unification Observatory|高城統一展望台 | 금강산과 해금강이 보이는 최북단 전망대 · 출입 신고 필요 | Northernmost lookout toward Geumgangsan; entry registration required | 고성군 현내면 금강산로 481
goseong_hwajinpo nature goseong 38.4783 128.4386 1 day | 화진포|花津浦|Hwajinpo Lake & Beach|花津浦 | 호수와 바다가 붙은 석호 해변 | Lagoon lake right next to the sea | 고성군 현내면 화진포길
goseong_castle palace goseong 38.4741 128.4435 0.75 day | 화진포의 성|花津浦之城|Hwajinpo Castle|花津浦の城 | 호숫가 언덕 위 옛 별장 전시관 | Old villa exhibit on a lakeside hill | 고성군 현내면 화진포길 280
goseong_geonbongsa palace goseong 38.4030 128.3786 1 day | 건봉사|乾凤寺|Geonbongsa Temple|乾鳳寺 | 민통선 가까운 큰 옛 절 | Historic temple near the civilian control line | 고성군 거진읍 건봉사로 723
goseong_wanggok palace goseong 38.3378 128.5021 1 day | 왕곡마을|旺谷村|Wanggok Village|旺谷村 | 북방식 한옥이 모인 전통마을 | Traditional village of northern-style hanok | 고성군 죽왕면 왕곡마을길
goseong_cheonhakjeong palace goseong 38.2929 128.5471 0.5 am | 천학정|天鹤亭|Cheonhakjeong Pavilion|天鶴亭 | 바다 절벽 위 정자 · 해돋이 | Clifftop pavilion for sunrise over the sea | 고성군 토성면 교암리
goseong_ayajin nature goseong 38.2768 128.5533 1 day | 아야진해변|鹅也津海边|Ayajin Beach|アヤジン海辺 | 맑은 물과 바위가 있는 작은 해변 | Small clear-water beach with rocks | 고성군 토성면 아야진리
goseong_geojin food goseong 38.4466 128.4560 1 day lunch | 거진항|巨津港|Geojin Port|巨津港 | 회·생선 먹거리 항구 | Fishing port for raw fish and seafood | 고성군 거진읍 거진리
inje_birch nature inje 37.9830 128.2000 2 day | 원대리 자작나무숲|院垈里白桦林|Wondae-ri Birch Forest|院垈里シラカバ林 | 하얀 자작나무 숲길 · 입산 기간 확인 | White birch forest trail; check open season | 인제군 인제읍 원남로 760
inje_baekdamsa palace inje 38.1649 128.3739 1.5 day | 백담사|百潭寺|Baekdamsa Temple|百潭寺 | 설악산 계곡 안쪽 절 · 셔틀버스 | Seoraksan valley temple reached by shuttle bus | 인제군 북면 백담로 746
inje_naerincheon fun inje 37.9332 128.3086 2 day | 내린천 래프팅|内麟川漂流|Naerincheon Rafting|内麟川ラフティング | 여름 계곡 래프팅 | Summer rafting on a mountain river | 인제군 인제읍 내린천로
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
gangjin_baengnyeonsa palace gangjin 34.5877 126.7478 1 day | 백련사|白莲寺|Baengnyeonsa Temple|白蓮寺 | 동백숲과 바다 전망 절 · 다산초당과 오솔길 | Temple with camellia woods, linked to Dasan Chodang by trail | 강진군 도암면 백련사길 145
gangjin_celadon palace gangjin 34.5086 126.8009 1 day | 고려청자박물관|高丽青瓷博物馆|Goryeo Celadon Museum|高麗青磁博物館 | 청자 가마터와 전시 | Celadon kiln sites and exhibits | 강진군 대구면 청자촌길 33
gangjin_muwisa palace gangjin 34.7382 126.6870 0.75 day | 무위사|无为寺|Muwisa Temple|無為寺 | 극락보전 국보가 있는 절 | Temple with a national-treasure hall | 강진군 성전면 무위사로 308
gangjin_gaudo nature gangjin 34.5348 126.7815 1 day | 가우도|驾牛岛|Gaudo Island|駕牛島 | 출렁다리로 걸어가는 작은 섬 | Small island reached by footbridge | 강진군 도암면 신기리
gangjin_yeongnang palace gangjin 34.6421 126.7654 0.5 day | 영랑생가|永郎故居|Kim Yeongnang's Birthplace|永郎生家 | 시인 김영랑 생가 · 시문학파기념관 | Poet Kim Yeongnang's house and literature hall | 강진군 강진읍 영랑생가길 15
gangjin_market food gangjin 34.6420 126.7690 1 day lunch | 강진읍시장|康津邑市场|Gangjin Market|康津邑市場 | 한정식·해산물 읍내 시장 | Town market for set meals and seafood | 강진군 강진읍 동성리
haenam_ttangkkeut nature haenam 34.2984 126.5294 1.5 day | 땅끝마을|土末村|Ttangkkeut Village (Land's End)|地の果て村 | 한반도 최남단 땅끝 전망대 | Lookout at the southern tip of the peninsula | 해남군 송지면 땅끝마을길
haenam_daeheungsa palace haenam 34.4764 126.6160 1.5 day | 대흥사|大兴寺|Daeheungsa Temple|大興寺 | 두륜산 숲속 큰 절 · 유네스코 산사 | Large forest temple, UNESCO mountain monastery | 해남군 삼산면 대흥사길 400
haenam_mihwangsa palace haenam 34.3826 126.5775 1 eve | 미황사|美黄寺|Mihwangsa Temple|美黄寺 | 달마산 아래 노을 절 | Temple below Dalmasan known for sunsets | 해남군 송지면 미황사길 164
haenam_cablecar fun haenam 34.4841 126.6317 1.5 day | 두륜산 케이블카|头轮山缆车|Duryunsan Cable Car|頭輪山ケーブルカー | 고계봉 전망대로 오르는 케이블카 | Cable car up to a summit lookout | 해남군 삼산면 대흥사길 88-45
haenam_nogudang palace haenam 34.5512 126.6427 0.75 day | 녹우당|绿雨堂|Nogudang House|緑雨堂 | 윤선도 고택과 유물관 | Yun Seon-do's family house and museum | 해남군 해남읍 녹우당길 135
haenam_usuyeong palace haenam 34.5765 126.3096 1 day | 우수영관광지|右水营观光地|Usuyeong Tourist Site|右水営観光地 | 명량해전 울돌목 전망 | Uldolmok strait of the Myeongnyang battle | 해남군 문내면 관광지길 355
haenam_market food haenam 34.5730 126.5980 1 day lunch | 해남매일시장|海南每日市场|Haenam Maeil Market|海南毎日市場 | 읍내 상설시장 | Town daily market | 해남군 해남읍 읍내리
wando_cheongsando nature wando 34.1834 126.8811 4 day | 청산도|青山岛|Cheongsando Island|青山島 | 배로 가는 느린 섬 · 슬로길 | Slow island by ferry with walking trails | 완도군 청산면
wando_jeongdori nature wando 34.2983 126.7050 0.75 day | 정도리 구계등|正道里九阶灯|Jeongdo-ri Gugyedeung|正道里九階灯 | 몽돌 해변과 방풍림 | Pebble beach with an old windbreak forest | 완도군 완도읍 정도리
wando_tower fun wando 34.3108 126.7666 1 eve | 완도타워|莞岛塔|Wando Tower|莞島タワー | 다도해 전망 타워 | Tower overlooking the archipelago | 완도군 완도읍 장보고대로 330
wando_cheonghaejin palace wando 34.3450 126.7680 1 day | 청해진 유적(장도)|清海镇遗址|Cheonghaejin Site (Jangdo)|清海鎮遺跡 | 장보고 해상 기지 유적 섬 | Island site of Jang Bogo's maritime base | 완도군 완도읍 장좌리
wando_myeongsa nature wando 34.3283 126.8076 1 day | 신지 명사십리해수욕장|新智明沙十里海水浴场|Sinji Myeongsasimni Beach|新智明沙十里海水浴場 | 길게 이어진 모래 해변 | Long sandy beach | 완도군 신지면 신리
wando_arboretum nature wando 34.3606 126.6643 1.5 day | 완도수목원|莞岛树木园|Wando Arboretum|莞島樹木園 | 난대림 수목원 | Warm-temperate forest arboretum | 완도군 군외면 초평1길 156
wando_port food wando 34.3168 126.7598 1 day lunch | 완도항|莞岛港|Wando Port|莞島港 | 전복·해산물 먹거리 항구 | Port known for abalone and seafood | 완도군 완도읍 해변공원로
jindo_sea nature jindo 34.4272 126.3513 1.5 day | 진도 신비의 바닷길|珍岛神秘海路|Jindo Sea Parting Road|珍島神秘の海道 | 물이 갈라지는 바닷길 · 날짜 확인 | Sea-parting road; check dates | 진도군 고군면 회동리
jindo_unrim palace jindo 34.4662 126.3080 1 day | 운림산방|云林山房|Unrim Sanbang|雲林山房 | 남종화 화가 허련의 화실과 연못 | Painter Heo Ryeon's studio and pond | 진도군 의신면 운림산방로 315
jindo_uldolmok nature jindo 34.5717 126.3051 1 day | 진도대교·울돌목|珍岛大桥·鸣梁海峡|Jindo Bridge & Uldolmok|珍島大橋・鳴梁海峡 | 물살이 센 해협과 다리 | Fast-current strait under the bridge | 진도군 군내면 녹진리
jindo_sebang nature jindo 34.3820 126.1490 1 eve | 세방낙조|细方落照|Sebang Sunset Point|細方落照 | 다도해 노을 전망대 | Sunset lookout over the islands | 진도군 지산면 가학리
jindo_dog fun jindo 34.4826 126.2803 1 day | 진돗개테마파크|珍岛犬主题公园|Jindo Dog Theme Park|珍島犬テーマパーク | 진돗개 공연과 전시 | Jindo dog shows and exhibits | 진도군 진도읍 진도대로
jindo_yongjang palace jindo 34.5090 126.3363 0.75 day | 용장산성|龙藏山城|Yongjang Fortress|龍蔵山城 | 삼별초 항쟁 유적 | Site of the Sambyeolcho resistance | 진도군 군내면 용장리
jindo_market food jindo 34.4802 126.2619 1 day lunch | 진도전통시장|珍岛传统市场|Jindo Market|珍島伝統市場 | 읍내 시장 · 해산물 | Town market with seafood | 진도군 진도읍 남동리
gochang_seonunsa palace gochang 35.4970 126.5785 1.5 day | 선운사|禅云寺|Seonunsa Temple|禅雲寺 | 동백숲과 꽃무릇의 절 | Temple of camellias and red spider lilies | 고창군 아산면 선운사로 250
gochang_dolmen palace gochang 35.4494 126.6537 1 day | 고창 고인돌 유적|高敞支石墓遗址|Gochang Dolmen Site|高敞支石墓遺跡 | 유네스코 세계유산 고인돌 | UNESCO World Heritage dolmens | 고창군 고창읍 고인돌공원길 74
gochang_eupseong palace gochang 35.4296 126.7048 1 day | 고창읍성|高敞邑城|Gochang Eupseong Fortress|高敞邑城 | 성곽 위를 걷는 모양성 | Fortress wall you can walk around | 고창군 고창읍 모양성로 1
gochang_barley nature gochang 35.3738 126.5422 1 day | 학원농장 청보리밭|鹤苑农场青麦田|Hagwon Farm Barley Fields|鶴苑農場青麦畑 | 봄 청보리·가을 메밀꽃 | Green barley in spring, buckwheat in autumn | 고창군 공음면 학원농장길 154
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
muju_deogyusan fun muju 35.8905 127.7368 2 day | 덕유산 곤돌라|德裕山缆车|Deogyusan Gondola|徳裕山ゴンドラ | 설천봉으로 오르는 곤돌라 · 향적봉 | Gondola up to Seolcheonbong near Hyangjeokbong | 무주군 설천면 만선로 185
muju_gucheondong nature muju 35.8730 127.7480 2 day | 무주구천동 계곡|茂朱九千洞溪谷|Gucheondong Valley|茂朱九千洞渓谷 | 어사길 따라 걷는 계곡 | Valley walk along the Eosa-gil trail | 무주군 설천면 구천동로
muju_bandi fun muju 36.0060 127.6620 1.5 day | 반디랜드|萤火虫乐园|Bandi Land|バンディランド | 곤충박물관과 천문과학관 | Insect museum and observatory | 무주군 설천면 무설로 1324
muju_wine fun muju 36.0130 127.6510 0.75 day | 머루와인동굴|山葡萄酒洞窟|Meoru Wine Cave|山ブドウワイン洞窟 | 동굴 속 머루와인 시음 | Wild-grape wine tasting in a cave | 무주군 적상면 산성로 359
muju_taekwondo palace muju 36.0096 127.7754 1.5 day | 태권도원|跆拳道园|Taekwondowon|テコンドー院 | 태권도 시범과 체험 | Taekwondo shows and experiences | 무주군 설천면 무설로 1482
muju_jeoksang nature muju 35.9564 127.6985 1 day | 적상산 전망대|赤裳山瞭望台|Jeoksangsan Observatory|赤裳山展望台 | 산 위 호수와 전망대 · 안국사 | Mountaintop lake, lookout and Anguksa | 무주군 적상면 북창리
muju_market food muju 36.0070 127.6610 1 day lunch | 무주반딧불장터|茂朱萤火虫市场|Muju Bandibul Market|茂朱ホタル市場 | 어죽·산채 먹거리 시장 | Market for fish porridge and mountain greens | 무주군 무주읍 장터로
iksan_mireuksa palace iksan 36.0122 127.0306 1.5 day | 미륵사지|弥勒寺址|Mireuksa Temple Site|弥勒寺址 | 백제 석탑 · 유네스코 세계유산 | Baekje stone pagoda, UNESCO site | 익산시 금마면 미륵사지로 362
iksan_wanggung palace iksan 35.9725 127.0550 1 day | 왕궁리 유적|王宫里遗址|Wanggung-ri Site|王宮里遺跡 | 백제 왕궁 터와 오층석탑 | Baekje palace site with a five-story pagoda | 익산시 왕궁면 궁성로 666
iksan_jewel palace iksan 35.9894 127.0997 1 day | 익산 보석박물관|益山宝石博物馆|Iksan Jewelry Museum|益山宝石博物館 | 보석 전시와 체험 | Gem exhibits and craft | 익산시 왕궁면 호반로 8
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
mungyeong_railbike fun mungyeong 36.6553 128.1283 1.5 day | 문경 철로자전거|闻庆铁路自行车|Mungyeong Rail Bike|聞慶レールバイク | 옛 철길 레일바이크 | Rail bikes on an old line | 문경시 마성면 진남1길
mungyeong_coal palace mungyeong 36.6453 128.0664 1 day | 문경석탄박물관|闻庆煤炭博物馆|Mungyeong Coal Museum|聞慶石炭博物館 | 옛 탄광 갱도 체험 | Old coal mine tunnel experience | 문경시 가은읍 왕능길 112
mungyeong_gomo palace mungyeong 36.6615 128.1294 1 day | 고모산성·진남교반|姑母山城·镇南桥畔|Gomosanseong & Jinnamgyoban|姑母山城・鎮南橋畔 | 산성과 강 굽이 전망 | Hill fortress over a river bend | 문경시 마성면 신현리
mungyeong_market food mungyeong 36.5880 128.1930 1 day lunch | 점촌중앙시장|店村中央市场|Jeomchon Jungang Market|店村中央市場 | 시내 전통시장 | Downtown traditional market | 문경시 점촌동
yeongdeok_ganggu food yeongdeok 36.3567 129.3928 1.5 day lunch | 강구항 대게거리|江口港大蟹街|Ganggu Port Snow Crab Street|江口港ズワイガニ通り | 대게 식당이 모인 항구 거리 | Port street of snow-crab restaurants | 영덕군 강구면 강구리
yeongdeok_haemaji nature yeongdeok 36.4284 129.4343 1 am | 해맞이공원·창포말등대|迎日公园·菖蒲末灯塔|Haemaji Park & Changpomal Lighthouse|日の出公園・菖蒲末灯台 | 바다 해돋이 공원과 등대 | Sunrise park and lighthouse | 영덕군 영덕읍 창포리
yeongdeok_windfarm nature yeongdeok 36.4200 129.4000 0.75 day | 영덕풍력발전단지|盈德风力发电园|Yeongdeok Wind Farm|盈徳風力発電団地 | 언덕 위 풍차 전망 | Hilltop wind turbines with sea views | 영덕군 영덕읍 창포리
yeongdeok_goraebul nature yeongdeok 36.5972 129.4105 1 day | 고래불해수욕장|鲸火海水浴场|Goraebul Beach|コレブル海水浴場 | 길고 넓은 모래 해변 | Long, wide sandy beach | 영덕군 병곡면 병곡리
yeongdeok_goesi palace yeongdeok 36.5409 129.4179 0.75 day | 괴시리 전통마을|槐市里传统村|Goesi-ri Traditional Village|槐市里伝統村 | 고택이 모인 옛 마을 | Old village of traditional houses | 영덕군 영해면 괴시리
yeongdeok_chayu food yeongdeok 36.4899 129.4430 1 day lunch | 차유마을(대게원조마을)|遮踰村|Chayu Village|遮踰村 | 대게 원조 마을 어촌 | Fishing village known as snow crab's home | 영덕군 축산면 경정리
uljin_bulyeongsa palace uljin 36.9400 129.2730 1 day | 불영사|佛影寺|Bulyeongsa Temple|仏影寺 | 계곡 안 조용한 절 | Quiet temple in a valley | 울진군 금강송면 불영사길 48
uljin_seongnyugul nature uljin 36.9559 129.3794 1 day | 성류굴|圣留窟|Seongnyugul Cave|聖留窟 | 강가 석회 동굴 | Limestone cave by the river | 울진군 근남면 성류굴로 221
uljin_deokgu fun uljin 37.0792 129.2842 1.5 day | 덕구온천|德邱温泉|Deokgu Hot Spring|徳邱温泉 | 자연 용출 온천 · 계곡길 | Natural hot spring and valley trail | 울진군 북면 덕구온천로
uljin_mangyang palace uljin 36.9672 129.4123 0.5 day | 망양정|望洋亭|Mangyangjeong Pavilion|望洋亭 | 바다 언덕 위 정자 · 관동팔경 | Seaside hill pavilion, one of Gwandong's eight views | 울진군 근남면 산포리
uljin_hupo food uljin 36.6780 129.4520 1 day lunch | 후포항|厚浦港|Hupo Port|厚浦港 | 대게·해산물 항구 | Port for snow crab and seafood | 울진군 후포면 후포리
uljin_skywalk fun uljin 36.6818 129.4619 0.75 day | 후포 등기산 스카이워크|厚浦登绮山天空步道|Hupo Deunggisan Skywalk|厚浦登綺山スカイウォーク | 바다 위로 뻗은 유리 다리 | Glass-floored walkway over the sea | 울진군 후포면 후포리
uljin_jukbyeon food uljin 37.0558 129.4225 1 am | 죽변항|竹边港|Jukbyeon Port|竹辺港 | 어시장 항구 · 해안 스카이레일 | Fish-market port with a coastal sky rail | 울진군 죽변면 죽변리
miryang_yeongnamnu palace miryang 35.4915 128.7539 0.75 eve | 영남루|岭南楼|Yeongnamnu Pavilion|嶺南楼 | 밀양강 위 큰 누각 · 야경 | Grand pavilion over the river, lit at night | 밀양시 중앙로 324
miryang_eoreumgol nature miryang 35.5749 128.9856 1 day | 얼음골|冰谷|Eoreumgol Ice Valley|氷谷 | 여름에 얼음이 어는 계곡 | Valley where ice forms in summer | 밀양시 산내면 남명리
miryang_cablecar fun miryang 35.5688 128.9923 1.5 day | 밀양 얼음골케이블카|密阳冰谷缆车|Miryang Eoreumgol Cable Car|密陽氷谷ケーブルカー | 천황산 쪽으로 오르는 케이블카 | Cable car toward Cheonhwangsan | 밀양시 산내면 얼음골로 241
miryang_pyochungsa palace miryang 35.5328 128.9594 1 day | 표충사|表忠寺|Pyochungsa Temple|表忠寺 | 재약산 아래 계곡 절 | Valley temple below Jaeyaksan | 밀양시 단장면 표충로 1338
miryang_wiyangji nature miryang 35.5463 128.7159 0.75 day | 위양지|位良池|Wiyangji Pond|位良池 | 봄 이팝나무 연못 | Pond framed by white blossoms in spring | 밀양시 부북면 위양리
miryang_maneosa palace miryang 35.4541 128.8470 0.75 day | 만어사|万鱼寺|Maneosa Temple|万魚寺 | 소리 나는 너덜 바위 절 | Temple above a field of ringing rocks | 밀양시 삼랑진읍 만어로 776
miryang_market food miryang 35.4880 128.7510 1 day lunch | 밀양아리랑시장|密阳阿里郎市场|Miryang Arirang Market|密陽アリラン市場 | 시내 전통시장 · 돼지국밥 | Downtown market; try pork soup | 밀양시 내일동
seosan_haemi palace seosan 36.7132 126.5491 1 day | 해미읍성|海美邑城|Haemieupseong Fortress|海美邑城 | 조선 성곽 안을 걷는 읍성 | Joseon walled town you can walk inside | 서산시 해미면 남문2로 143
seosan_maae palace seosan 36.7738 126.6051 0.75 day | 서산 용현리 마애여래삼존상|瑞山磨崖三尊佛|Seosan Rock-carved Buddha Triad|瑞山磨崖三尊仏 | '백제의 미소' 바위 불상 | Rock Buddha triad called the Smile of Baekje | 서산시 운산면 용현리
seosan_gaesimsa palace seosan 36.7469 126.5902 1 day | 개심사|开心寺|Gaesimsa Temple|開心寺 | 휜 기둥 건물과 봄 왕벚꽃 절 | Temple of curved pillars and spring cherry blossoms | 서산시 운산면 개심사로 321-86
seosan_ganwolam palace seosan 36.6037 126.4112 0.75 eve | 간월암|看月庵|Ganworam Hermitage|看月庵 | 물때 따라 섬이 되는 암자 · 노을 | Tidal-island hermitage, sunset spot | 서산시 부석면 간월도리
seosan_market food seosan 36.7826 126.4558 1 day lunch | 서산동부전통시장|瑞山东部传统市场|Seosan Dongbu Market|瑞山東部市場 | 굴·해산물 시장 | Market for oysters and seafood | 서산시 동문동
seosan_samgil nature seosan 37.0043 126.4533 1 day | 삼길포항|三吉浦港|Samgilpo Port|三吉浦港 | 배 위 회 먹거리 항구 | Port known for sashimi bought off boats | 서산시 대산읍 화곡리
yeoju_yeongneung palace yeoju 37.3048 127.6133 1 day | 세종대왕릉(영릉)|世宗大王陵|Tomb of King Sejong (Yeongneung)|世宗大王陵 | 세종대왕 왕릉 · 유네스코 세계유산 | King Sejong's royal tomb, UNESCO site | 여주시 세종대왕면 영릉로 269-50
yeoju_silleuksa palace yeoju 37.3008 127.6548 1 day | 신륵사|神勒寺|Silleuksa Temple|神勒寺 | 남한강 바위 위 강변 절 | Riverside temple on rocks over the Namhangang | 여주시 신륵사길 73
yeoju_outlet shop yeoju 37.2414 127.6125 2 day | 여주 프리미엄 아울렛|骊州名牌折扣店|Yeoju Premium Outlets|驪州プレミアムアウトレット | 큰 명품 아울렛 | Large designer outlet mall | 여주시 명품로 360
yeoju_dosaseang palace yeoju 37.2986 127.6555 1 day | 여주 도자세상|骊州陶瓷世界|Yeoju Ceramics World|驪州陶磁世界 | 도자기 전시와 체험 | Pottery exhibits and workshops | 여주시 신륵사길 7
yeoju_market food yeoju 37.2997 127.6302 1 day lunch | 여주한글시장|骊州韩文市场|Yeoju Hangeul Market|驪州ハングル市場 | 5일장·먹거리 | Five-day market and street food | 여주시 하동
yeoju_gangcheon nature yeoju 37.2367 127.6932 1 day | 강천섬|江川岛|Gangcheonseom Island|江川島 | 은행나무 강섬 산책 | River island walk with ginkgo trees | 여주시 강천면 굴암리
icheon_ceramic palace icheon 37.2830 127.4700 1 day | 이천 도자예술마을|利川陶艺村|Icheon Ceramic Art Village|利川陶芸村 | 공방 골목과 도자기 | Pottery workshop lanes | 이천시 신둔면 도자예술로
icheon_seolbong nature icheon 37.2757 127.4258 1 day | 설봉공원|雪峰公园|Seolbong Park|雪峰公園 | 호수와 도자 미술관 공원 | Lake park with a ceramics museum | 이천시 경충대로 2697번길
icheon_terme fun icheon 37.1998 127.4475 2 day | 테르메덴|特尔梅登|Termeden|テルメデン | 온천 스파 리조트 | Hot spring spa resort | 이천시 모가면 사실로 988
icheon_ssalbap food icheon 37.2940 127.4193 1 day lunch | 이천 쌀밥 거리|利川米饭街|Icheon Rice Meal Street|利川ご飯通り | 돌솥 쌀밥 한정식 식당가 | Restaurants for stone-pot rice set meals | 이천시 사음동
icheon_outlet shop icheon 37.2428 127.3979 2 day | 롯데프리미엄아울렛 이천|乐天名牌折扣店|Lotte Premium Outlets Icheon|ロッテアウトレット利川 | 큰 아울렛 | Large outlet mall | 이천시 호법면 덕평로
icheon_market food icheon 37.2816 127.4298 1 am | 이천관고전통시장|利川官库传统市场|Icheon Gwango Market|利川官庫市場 | 5일장(2·7일) | Five-day market (dates ending 2 and 7) | 이천시 관고동
cheongsong_juwangsan nature cheongsong 36.3950 129.1490 2.5 day | 주왕산|周王山|Juwangsan National Park|周王山 | 바위 봉우리와 폭포 계곡 | Rock peaks and waterfall gorge | 청송군 주왕산면 공원길
cheongsong_jusanji nature cheongsong 36.3626 129.1901 1 am | 주산지|注山池|Jusanji Pond|注山池 | 물속 왕버들 호수 · 새벽 물안개 | Pond with willows growing from the water, misty at dawn | 청송군 주왕산면 주산지길
cheongsong_songso palace cheongsong 36.4362 129.0264 0.75 day | 송소고택|松韶古宅|Songso Old House|松韶古宅 | 아흔아홉 칸 고택 | Grand 99-room traditional house | 청송군 파천면 송소고택길 15-2
cheongsong_jusanji2 nature cheongsong 36.4500 128.9800 1 day | 청송 얼음골|青松冰谷|Cheongsong Eoreumgol|青松氷谷 | 여름 얼음 계곡과 인공 빙벽 | Ice valley and winter ice wall | 청송군 주왕산면 팔각산로
cheongsong_market food cheongsong 36.4356 129.0529 1 day lunch | 청송시장|青松市场|Cheongsong Market|青松市場 | 사과·달기약수 닭백숙 먹거리 | Apples and mineral-water chicken soup | 청송군 청송읍 월막리
cheongsong_museum palace cheongsong 36.5272 129.0547 0.75 day | 청송 객주문학관|青松客主文学馆|Cheongsong Gaekju Literature Museum|青松客主文学館 | 소설 '객주' 문학관 | Museum for the novel Gaekju | 청송군 진보면 경동로 4590
ulleungdo_dodong food ulleungdo 37.4809 130.9093 1 day lunch | 도동항|道洞港|Dodong Port|道洞港 | 섬 입구 항구 · 오징어·홍합밥 | Island gateway port; squid and mussel rice | 울릉군 울릉읍 도동리
ulleungdo_haean nature ulleungdo 37.4855 130.9150 1.5 day | 행남 해안산책로|杏南海岸步道|Haengnam Coastal Trail|杏南海岸遊歩道 | 바다 절벽 따라 걷는 길 | Cliffside coastal walk | 울릉군 울릉읍 도동리
ulleungdo_bongnae nature ulleungdo 37.4983 130.8833 1 day | 봉래폭포|蓬莱瀑布|Bongnae Falls|蓬莱滝 | 숲속 3단 폭포 | Three-tier forest waterfall | 울릉군 울릉읍 저동리
ulleungdo_nari nature ulleungdo 37.5205 130.8713 1.5 day | 나리분지|罗里盆地|Nari Basin|羅里盆地 | 화산 분지 마을과 너와집 | Volcanic basin village with shingle houses | 울릉군 북면 나리
ulleungdo_gwaneumdo nature ulleungdo 37.5435 130.9214 1 day | 관음도|观音岛|Gwaneumdo Island|観音島 | 다리로 건너는 작은 섬 | Islet reached by footbridge | 울릉군 북면 천부리
ulleungdo_cable fun ulleungdo 37.4815 130.9022 1 day | 독도전망대 케이블카|独岛瞭望台缆车|Dokdo Observatory Cable Car|独島展望台ケーブルカー | 맑은 날 독도가 보이는 전망대 | Lookout where Dokdo shows on clear days | 울릉군 울릉읍 도동리
ulleungdo_dokdo nature ulleungdo 37.2421 131.8647 3 day | 독도 (배편)|独岛|Dokdo (by ferry)|独島 | 울릉도에서 배로 가는 섬 · 날씨 따라 접안 | Islets by ferry from Ulleungdo; landing depends on weather | 울릉군 울릉읍 독도리
sancheong_namsa palace sancheong 35.2752 127.9355 1 day | 남사예담촌|南沙艺潭村|Namsa Yedam Village|南沙芸潭村 | 옛 담장과 고택 마을 | Village of old stone walls and houses | 산청군 단성면 남사리
sancheong_donguibogam palace sancheong 35.4393 127.8281 1.5 day | 동의보감촌|东医宝鉴村|Donguibogam Village|東医宝鑑村 | 한방 테마 공원 | Herbal medicine theme park | 산청군 금서면 동의보감로555번길 45
sancheong_daewonsa palace sancheong 35.3554 127.8068 1 day | 대원사|大源寺|Daewonsa Temple|大源寺 | 지리산 계곡 비구니 절 | Jirisan valley temple | 산청군 삼장면 대원사길 455
sancheong_jungsan nature sancheong 35.2700 127.7350 4 am | 중산리 (천왕봉 들머리)|中山里|Jungsan-ri (Cheonwangbong trailhead)|中山里 | 지리산 천왕봉 최단 등산로 | Shortest trail to Jirisan's top peak | 산청군 시천면 중산리
sancheong_namgye palace sancheong 35.2700 127.8300 1 day | 남명 조식 유적|南冥遗迹|Nammyeong Jo Sik Site|南冥遺跡 | 남명기념관·산천재 | Memorial hall of scholar Jo Sik | 산청군 시천면 남명로
sancheong_market food sancheong 35.4150 127.8762 1 day lunch | 산청시장|山清市场|Sancheong Market|山清市場 | 약초 5일장 | Five-day herb market | 산청군 산청읍 산청리
hapcheon_haeinsa palace hapcheon 35.8010 128.0980 2 day | 해인사|海印寺|Haeinsa Temple|海印寺 | 팔만대장경 장경판전 · 유네스코 | Home of the Tripitaka Koreana, UNESCO | 합천군 가야면 해인사길 122
hapcheon_sorigil nature hapcheon 35.7843 128.1124 1 day | 해인사 소리길|海印寺声音路|Haeinsa Sorigil Trail|海印寺ソリギル | 홍류동 계곡 숲길 | Forest trail along Hongnyudong valley | 합천군 가야면 소리길
hapcheon_film palace hapcheon 35.5489 128.0715 1.5 day | 합천영상테마파크|陕川影视主题公园|Hapcheon Film Theme Park|陜川映像テーマパーク | 1920~80년대 거리 촬영 세트 | Film set of 1920s–80s streets | 합천군 용주면 합천호수로 757
hapcheon_hwangmae nature hapcheon 35.4964 127.9744 2 day | 황매산|黄梅山|Hwangmaesan|黄梅山 | 봄 철쭉·가을 억새 능선 | Azaleas in spring, silver grass in autumn | 합천군 가회면 황매산공원길
hapcheon_lake nature hapcheon 35.5789 128.0191 1 eve | 합천호|陕川湖|Hapcheon Lake|陜川湖 | 호숫가 드라이브와 회양관광단지 | Lakeside drive and resort | 합천군 봉산면
hapcheon_market food hapcheon 35.5660 128.1660 1 day lunch | 합천시장|陕川市场|Hapcheon Market|陜川市場 | 돼지국밥 읍내 시장 | Town market known for pork soup | 합천군 합천읍 합천리
jinan_maisan nature jinan 35.7588 127.4120 2 day | 마이산|马耳山|Maisan|馬耳山 | 말 귀 모양 두 봉우리 | Twin peaks shaped like horse ears | 진안군 마령면 마이산남로
jinan_tapsa palace jinan 35.7586 127.4116 1 day | 탑사|塔寺|Tapsa Temple|塔寺 | 돌탑 수십 기가 선 절 | Temple of dozens of stone towers | 진안군 마령면 마이산남로 367
jinan_yongdam nature jinan 35.8938 127.4954 1 day | 용담호|龙潭湖|Yongdam Lake|龍潭湖 | 산 사이 큰 호수 드라이브 | Large mountain lake drive | 진안군 용담면
jinan_unilam nature jinan 35.9790 127.4014 1 day | 운일암반일암|云日岩半日岩|Unilam Banilam Valley|雲日岩半日岩 | 바위 계곡 · 구름다리 | Rocky gorge with a suspension bridge | 진안군 주천면 대불리
jinan_market food jinan 35.7910 127.4250 1 day lunch | 진안고원시장|镇安高原市场|Jinan Gowon Market|鎮安高原市場 | 홍삼·흑돼지 먹거리 | Red ginseng and black pork | 진안군 진안읍 진안리
jinan_museum palace jinan 35.7659 127.4150 0.75 day | 진안 가위박물관|镇安剪刀博物馆|Jinan Scissors Museum|鎮安ハサミ博物館 | 세계 가위 전시 | Museum of scissors from around the world | 진안군 진안읍 거북바위로 3길
gokseong_train fun gokseong 35.2778 127.3095 1.5 day | 섬진강기차마을|蟾津江火车村|Seomjingang Train Village|蟾津江汽車村 | 옛 곡성역과 증기기관차 | Old station and steam train rides | 곡성군 오곡면 기차마을로 232
gokseong_railbike fun gokseong 35.2590 127.3493 1 day | 섬진강 레일바이크|蟾津江铁路自行车|Seomjingang Rail Bike|蟾津江レールバイク | 강변 옛 철길 레일바이크 | Rail bikes on the old riverside line | 곡성군 오곡면 침곡리
gokseong_rose nature gokseong 35.2778 127.3095 0.75 day | 곡성 장미공원|谷城玫瑰公园|Gokseong Rose Garden|谷城バラ公園 | 5월 장미 정원 | Rose garden blooming in May | 곡성군 오곡면 기차마을로 232
gokseong_dorimsa palace gokseong 35.2670 127.2577 1 day | 도림사|道林寺|Dorimsa Temple|道林寺 | 동악산 계곡 절 | Valley temple on Dongaksan | 곡성군 곡성읍 도림로 175
gokseong_taeansa palace gokseong 35.1316 127.3865 1 day | 태안사|泰安寺|Taeansa Temple|泰安寺 | 숲길 끝 조용한 절 | Quiet temple at the end of a forest path | 곡성군 죽곡면 태안로 622-215
gokseong_market food gokseong 35.2820 127.2930 1 day lunch | 곡성기차당시장|谷城火车堂市场|Gokseong Market|谷城市場 | 읍내 5일장 | Town five-day market | 곡성군 곡성읍 읍내리
sinan_purple nature sinan 34.7158 126.1141 2 day | 퍼플섬 (반월·박지도)|紫色岛|Purple Island (Banwol & Bakji)|パープル島 | 보라색 다리와 마을 섬 | Island of purple bridges and houses | 신안군 안좌면 반월리
sinan_jeungdo nature sinan 34.9804 126.1628 2 day | 증도 태평염전|曾岛太平盐田|Taepyeong Salt Farm, Jeungdo|曽島太平塩田 | 큰 천일염전과 소금 박물관 | Huge sea-salt farm and museum | 신안군 증도면 지도증도로 1058
sinan_ujeon nature sinan 34.9586 126.1359 1 day | 우전해변|牛田海边|Ujeon Beach|牛田海辺 | 증도 솔숲 모래 해변 | Pine-lined sandy beach on Jeungdo | 신안군 증도면 우전리
sinan_jeungdo_bridge nature sinan 34.9933 126.1369 0.75 eve | 짱뚱어다리|弹涂鱼桥|Jjangttungeo Bridge|ムツゴロウ橋 | 갯벌 위 나무다리 · 노을 | Boardwalk over mudflats, sunset spot | 신안군 증도면 증동리
sinan_bridge nature sinan 34.8604 126.1943 0.5 day | 천사대교|千四大桥|Cheonsa Bridge|天使大橋 | 섬을 잇는 긴 바다 다리 | Long sea bridge linking the islands | 신안군 압해읍
sinan_amtae palace sinan 34.8425 126.1064 0.5 day | 기동삼거리 벽화|基洞三岔路壁画|Gidong Mural (Amtaedo)|基洞壁画 | 동백 머리 할머니 할아버지 벽화 | Mural of an elderly couple with camellia hair | 신안군 암태면 기동리
gimhae_suro palace gimhae 35.2354 128.8783 0.75 day | 수로왕릉|首露王陵|Tomb of King Suro|首露王陵 | 가야 시조 왕릉 | Tomb of Gaya's founding king | 김해시 가락로93번길 26
gimhae_museum palace gimhae 35.2400 128.8718 1 day | 국립김해박물관|国立金海博物馆|Gimhae National Museum|国立金海博物館 | 가야 유물 전시 | Gaya artifacts museum | 김해시 가야의길 190
gimhae_daeseong palace gimhae 35.2375 128.8739 0.75 day | 대성동 고분군|大成洞古坟群|Daeseong-dong Tumuli|大成洞古墳群 | 가야 고분 언덕 · 유네스코 | Gaya burial mounds, UNESCO | 김해시 대성동
gimhae_gaya fun gimhae 35.2503 128.8931 1.5 day | 김해가야테마파크|金海伽倻主题公园|Gimhae Gaya Theme Park|金海伽耶テーマパーク | 가야 체험 공원 | Gaya history theme park | 김해시 가야테마길 161
gimhae_bongha palace gimhae 35.3142 128.7704 1 day | 봉하마을|烽下村|Bongha Village|烽下村 | 노무현 대통령 생가·묘역 | Birthplace and grave of President Roh Moo-hyun | 김해시 진영읍 본산리
gimhae_market food gimhae 35.2433 128.8870 1 day lunch | 김해 동상시장|金海东上市场|Gimhae Dongsang Market|金海東上市場 | 외국 음식 골목이 있는 시장 | Market with an international food alley | 김해시 동상동
geochang_suseungdae nature geochang 35.7598 127.8345 1 day | 수승대|搜胜台|Suseungdae|捜勝台 | 너럭바위 계곡 명승 | Scenic gorge of broad rocks | 거창군 위천면 은하리
geochang_skywalk fun geochang 35.7378 128.0456 1 day | Y자형 출렁다리|Y字形吊桥|Y-shaped Suspension Bridge|Y字型吊り橋 | 우두산 계곡 위 Y자 다리 | Y-shaped bridge over a mountain gorge | 거창군 가조면 의상봉길
geochang_hwanggye palace geochang 35.7200 127.8050 1 day | 거창 황산마을|居昌黄山村|Hwangsan Village|居昌黄山村 | 옛 돌담 고택 마을 | Old stone-wall village | 거창군 위천면 황산리
geochang_changpo nature geochang 35.6535 127.9414 1 day | 거창 창포원|居昌菖蒲园|Geochang Changpowon|居昌菖蒲園 | 수변 꽃 정원 | Riverside flower garden | 거창군 남상면 창포원길
geochang_market food geochang 35.6861 127.9139 1 day lunch | 거창시장|居昌市场|Geochang Market|居昌市場 | 읍내 전통시장 | Town traditional market | 거창군 거창읍 중앙리
geochang_gamaksan nature geochang 35.5956 127.9281 1 eve | 감악산|绀岳山|Gamaksan|紺岳山 | 산 위 풍차와 꽃밭 · 별 보기 | Hilltop windmills and flower fields | 거창군 신원면
hamyang_sangnim nature hamyang 35.5240 127.7190 1 day | 함양 상림|咸阳上林|Hamyang Sangnim Forest|咸陽上林 | 천년 숲 산책 · 가을 꽃무릇 | Thousand-year-old forest walk | 함양군 함양읍 필봉산길 49
hamyang_gaepyeong palace hamyang 35.6170 127.7270 1 day | 개평한옥마을|介坪韩屋村|Gaepyeong Hanok Village|介坪韓屋村 | 일두 고택 한옥 마을 | Hanok village with Ildu's house | 함양군 지곡면 개평리
hamyang_hwarim nature hamyang 35.6250 127.7600 1 day | 화림동 계곡 (농월정)|花林洞溪谷|Hwarimdong Valley|花林洞渓谷 | 정자가 이어진 계곡 길 | Valley trail lined with pavilions | 함양군 서하면 육십령로
hamyang_obaek nature hamyang 35.3600 127.6600 1 day | 지리산 오도재·제일문|五道岭|Odojae Pass|五道峠 | 지리산 전망 고갯길 | Mountain pass with Jirisan views | 함양군 마천면 구양리
hamyang_market food hamyang 35.5311 127.7307 1 day lunch | 함양시장|咸阳市场|Hamyang Market|咸陽市場 | 산양삼·흑돼지 먹거리 | Wild ginseng and black pork | 함양군 함양읍 용평리
hamyang_seoam palace hamyang 35.3700 127.6400 1 day | 서암정사|瑞岩精舍|Seoamjeongsa Temple|瑞岩精舎 | 바위에 새긴 불상 석굴 절 | Rock-carved cave temple | 함양군 마천면 추성리
goryeong_jisan palace goryeong 35.7225 128.2592 1 day | 지산동 고분군|池山洞古坟群|Jisan-dong Tumuli|池山洞古墳群 | 능선 위 대가야 고분 · 유네스코 | Daegaya ridge-top tombs, UNESCO | 고령군 대가야읍 지산리
goryeong_museum palace goryeong 35.7230 128.2573 1 day | 대가야박물관|大伽倻博物馆|Daegaya Museum|大伽耶博物館 | 대가야 유물·왕릉 전시관 | Daegaya artifacts and tomb hall | 고령군 대가야읍 대가야로 1203
goryeong_experience fun goryeong 35.7233 128.2640 1.5 day | 대가야생활촌|大伽倻生活村|Daegaya Living Village|大伽耶生活村 | 옛 생활 체험 마을 | Hands-on old-life village | 고령군 대가야읍 대가야로 1216
goryeong_gaeshil palace goryeong 35.7700 128.3200 0.75 day | 개실마을|开实村|Gaesil Village|開実村 | 고택 체험 전통마을 | Traditional village with homestays | 고령군 쌍림면 개실1길
goryeong_market food goryeong 35.7331 128.2631 1 day lunch | 대가야시장|大伽倻市场|Daegaya Market|大伽耶市場 | 읍내 전통시장 | Town traditional market | 고령군 대가야읍 연조리
goryeong_ureuk palace goryeong 35.7350 128.2500 0.75 day | 우륵박물관|于勒博物馆|Ureuk Museum|于勒博物館 | 가야금 박물관 | Gayageum zither museum | 고령군 대가야읍 가야금길 98
yeongcheon_bohyeon fun yeongcheon 36.1403 128.9967 1.5 night | 보현산천문과학관|普贤山天文科学馆|Bohyeonsan Astronomy Science Center|普賢山天文科学館 | 별 보는 산 위 천문 시설 | Mountain center for stargazing | 영천시 화북면 별빛로
yeongcheon_eunhaesa palace yeongcheon 35.9920 128.7899 1 day | 은해사|银海寺|Eunhaesa Temple|銀海寺 | 팔공산 소나무숲 절 | Pine-forest temple on Palgongsan | 영천시 청통면 청통로 951
yeongcheon_imgo palace yeongcheon 36.0167 128.9735 0.75 day | 임고서원|临皋书院|Imgo Seowon|臨皐書院 | 정몽주 서원 | Confucian academy for Jeong Mong-ju | 영천시 임고면 포은로 447
yeongcheon_wine fun yeongcheon 35.9800 128.9300 1 day | 영천 와이너리|永川酒庄|Yeongcheon Wineries|永川ワイナリー | 포도 와인 시음 체험 | Grape wine tasting | 영천시 일대
yeongcheon_market food yeongcheon 35.9720 128.9400 1 day lunch | 영천공설시장|永川公设市场|Yeongcheon Market|永川公設市場 | 돔배기·곰탕 먹거리 | Shark meat and beef soup | 영천시 완산동
yeongcheon_byeolbit fun yeongcheon 36.1580 128.9690 1 night | 별별미술마을|星星美术村|Byeolbyeol Art Village|星々美術村 | 벽화와 별빛 마을 | Mural and starlight village | 영천시 화북면 별빛로
cheongdo_wine fun cheongdo 35.6750 128.7590 1 day | 청도 와인터널|清道葡萄酒隧道|Cheongdo Wine Tunnel|清道ワイントンネル | 옛 철도 터널 와인 저장고 | Old railway tunnel wine cellar | 청도군 화양읍 송금길 100
cheongdo_unmunsa palace cheongdo 35.6611 128.9603 1.5 day | 운문사|云门寺|Unmunsa Temple|雲門寺 | 소나무숲과 처진 소나무 절 | Pine-forest temple with a drooping pine | 청도군 운문면 운문사길 264
cheongdo_bull fun cheongdo 35.6874 128.7243 1.5 day | 청도 소싸움경기장|清道斗牛场|Cheongdo Bullfighting Arena|清道闘牛場 | 소싸움 경기 · 일정 확인 | Bullfighting events; check schedule | 청도군 화양읍 남성현로 348
cheongdo_provence fun cheongdo 35.6845 128.7189 1.5 eve | 청도 프로방스|清道普罗旺斯|Cheongdo Provence|清道プロヴァンス | 빛 조명 포토 마을 | Light-display photo village | 청도군 화양읍 이슬미로
cheongdo_gamnara food cheongdo 35.6480 128.7360 1 day | 청도 반시 직판장|清道柿子直销|Cheongdo Persimmon Market|清道柿直売所 | 씨 없는 감(반시)과 감 와인 | Seedless persimmons and persimmon wine | 청도군 청도읍
cheongdo_market food cheongdo 35.6432 128.7440 1 day lunch | 청도시장|清道市场|Cheongdo Market|清道市場 | 추어탕 먹거리 시장 | Market known for loach soup | 청도군 청도읍 고수리
bonghwa_buncheon fun bonghwa 36.9326 129.0586 1 day | 분천 산타마을|分川圣诞老人村|Buncheon Santa Village|汾川サンタ村 | 협곡열차가 서는 산타 마을역 | Santa-themed station village on the canyon line | 봉화군 소천면 분천리
bonghwa_cheongnyang nature bonghwa 36.7914 128.9269 2 day | 청량산|清凉山|Cheongnyangsan|清涼山 | 하늘다리와 청량사 | Sky bridge and Cheongnyangsa temple | 봉화군 명호면 북곡리
bonghwa_arboretum nature bonghwa 37.0051 128.8108 2 day | 국립백두대간수목원|国立白头大干树木园|Baekdudaegan National Arboretum|国立白頭大幹樹木園 | 백두산호랑이가 있는 큰 수목원 | Large arboretum with Siberian tigers | 봉화군 춘양면 백두대간수목원로 1501
bonghwa_dakssil palace bonghwa 36.9038 128.7441 0.75 day | 닭실마을|酉谷村|Dalsil Village|酉谷村 | 청암정이 있는 옛 마을 | Old village with Cheongamjeong pavilion | 봉화군 봉화읍 유곡리
bonghwa_market food bonghwa 36.8903 128.7354 1 day lunch | 봉화상설시장|奉化常设市场|Bonghwa Market|奉化常設市場 | 송이·한약우 먹거리 | Pine mushrooms and local beef | 봉화군 봉화읍 내성리
yecheon_hoeryongpo nature yecheon 36.5722 128.3192 1 day | 회룡포|回龙浦|Hoeryongpo|回龍浦 | 강이 마을을 휘감는 물돌이 | River wrapping around a village | 예천군 용궁면 대은리
yecheon_samgang food yecheon 36.5629 128.2981 1 day lunch | 삼강주막|三江酒幕|Samgang Jumak Tavern|三江酒幕 | 마지막 옛 주막 · 막걸리·배추전 | Last old riverside tavern | 예천군 풍양면 삼강리길 91
yecheon_sky fun yecheon 36.6500 128.4200 1.5 day | 예천천문우주센터|醴泉天文宇宙中心|Yecheon Astronomy Center|醴泉天文宇宙センター | 우주 체험과 천문대 | Space experiences and observatory | 예천군 감천면 덕율리
yecheon_seokgong palace yecheon 36.6900 128.4100 0.5 day | 석송령|石松灵|Seoksongnyeong Pine Tree|石松霊 | 땅을 가진 600년 소나무 | 600-year-old pine that owns land | 예천군 감천면 천향리
yecheon_yongmunsa palace yecheon 36.6685 128.3855 1 day | 예천 용문사|醴泉龙门寺|Yongmunsa Temple (Yecheon)|醴泉龍門寺 | 회전 경장 윤장대가 있는 절 | Temple with a rotating sutra case | 예천군 용문면 용문사길
yecheon_market food yecheon 36.6570 128.4520 1 day lunch | 예천상설시장|醴泉常设市场|Yecheon Market|醴泉常設市場 | 순대·읍내 먹거리 | Town food including sundae | 예천군 예천읍
sangju_gyeongcheon nature sangju 36.4392 128.2592 1 day | 경천섬|擎天岛|Gyeongcheonseom Island|擎天島 | 낙동강 섬 공원과 출렁다리 | Nakdonggang island park with a bridge | 상주시 중동면 회상리
sangju_bike palace sangju 36.4125 128.1178 1 day | 상주자전거박물관|尚州自行车博物馆|Sangju Bicycle Museum|尚州自転車博物館 | 자전거 역사 전시와 대여 | Bicycle history and rentals | 상주시 도남2길 119
sangju_gyeongcheondae nature sangju 36.4583 128.2438 1 day | 경천대|擎天台|Gyeongcheondae|擎天台 | 낙동강 절벽 전망대 | Cliff lookout over the Nakdonggang | 상주시 사벌국면 경천로
sangju_namjang palace sangju 36.4309 128.1058 0.75 day | 남장사|南长寺|Namjangsa Temple|南長寺 | 노악산 숲속 절 | Forest temple on Noaksan | 상주시 남장1길 259-22
sangju_gotgam food sangju 36.3757 128.1028 1 day | 상주 곶감 (외남면)|尚州柿饼|Sangju Dried Persimmons|尚州干し柿 | 겨울 곶감 덕장 | Winter persimmon drying racks | 상주시 외남면
sangju_market food sangju 36.4176 128.1611 1 day lunch | 상주중앙시장|尚州中央市场|Sangju Jungang Market|尚州中央市場 | 시내 전통시장 | Downtown traditional market | 상주시 서성동
gimcheon_jikjisa palace gimcheon 36.1166 128.0037 1.5 day | 직지사|直指寺|Jikjisa Temple|直指寺 | 황악산 큰 절 · 템플스테이 | Large Hwangaksan temple with temple stays | 김천시 대항면 북암길 95
gimcheon_buhang fun gimcheon 35.9803 128.0041 1 day | 부항댐 출렁다리·짚와이어|釜项坝吊桥|Buhang Dam Bridge & Zipwire|釜項ダム吊り橋 | 댐 호수 위 출렁다리 | Suspension bridge over a dam lake | 김천시 부항면 유촌리
gimcheon_yeonhwaji nature gimcheon 36.1373 128.0938 0.5 eve | 연화지|莲花池|Yeonhwaji Pond|蓮花池 | 봉황루 연못 · 봄 벚꽃 야경 | Pavilion pond with spring night blossoms | 김천시 교동
gimcheon_market food gimcheon 36.1125 128.1200 1 day lunch | 김천황금시장|金泉黄金市场|Gimcheon Hwanggeum Market|金泉黄金市場 | 지례 흑돼지·시장 먹거리 | Black pork and market food | 김천시 황금동
gimcheon_cheongam palace gimcheon 35.8906 128.0028 0.75 day | 청암사|青岩寺|Cheongamsa Temple|青岩寺 | 계곡 옆 고요한 절 | Quiet temple by a valley | 김천시 증산면 평촌2길 335
uiseong_gounsa palace uiseong 36.4308 128.7070 1 day | 고운사|孤云寺|Gounsa Temple|孤雲寺 | 숲길 끝 천년 고찰 | Thousand-year-old forest temple | 의성군 단촌면 고운사길 415
uiseong_sansuyu nature uiseong 36.3900 128.5500 1 day | 의성 산수유마을|义城山茱萸村|Uiseong Sansuyu Village|義城サンシュユ村 | 봄 노란 산수유꽃 마을 (사곡면) | Yellow cornelian cherry blossoms in spring | 의성군 사곡면 화전리
uiseong_tapri palace uiseong 36.2552 128.6829 0.5 day | 탑리리 오층석탑|塔里五层石塔|Tap-ri Five-story Pagoda|塔里五層石塔 | 국보 석탑 | National-treasure stone pagoda | 의성군 금성면 탑리리
uiseong_jorangdal palace uiseong 36.2747 128.6746 1 day | 조문국박물관|召文国博物馆|Jomunguk Museum|召文国博物館 | 고대 조문국 고분과 전시 | Ancient Jomunguk tombs and exhibits | 의성군 금성면 초전1길 108
uiseong_market food uiseong 36.3459 128.6990 1 day lunch | 의성전통시장|义城传统市场|Uiseong Market|義城市場 | 마늘·불고기 먹거리 | Garlic and grilled beef | 의성군 의성읍 도동리
uiseong_bingye nature uiseong 36.3800 128.8600 1 day | 빙계계곡|冰溪溪谷|Bingye Valley|氷渓渓谷 | 여름에 찬바람 나는 얼음 계곡 | Valley with icy summer breezes | 의성군 춘산면 빙계리
goesan_sanmagi nature goesan 36.7565 127.8367 2 day | 산막이옛길|山幕里古道|Sanmagi Old Trail|山幕里旧道 | 괴산호 따라 걷는 숲길 · 유람선 | Lakeside forest trail with boat rides | 괴산군 칠성면 산막이옛길 88
goesan_hwayang nature goesan 36.6645 127.8308 1.5 day | 화양구곡|华阳九曲|Hwayang Gugok Valley|華陽九曲 | 바위와 맑은 물의 계곡 | Valley of rocks and clear water | 괴산군 청천면 화양리
goesan_seonyu nature goesan 36.6830 127.8773 1 day | 선유동계곡|仙游洞溪谷|Seonyudong Valley|仙遊洞渓谷 | 너럭바위 계곡 | Valley of broad flat rocks | 괴산군 청천면 송면리
goesan_kimchi fun goesan 36.8100 127.7900 1 day | 괴산 절임배추·한지체험|槐山泡菜白菜|Goesan Salted Cabbage Farms|槐山塩漬け白菜 | 가을 김장 배추 산지 | Autumn kimchi-cabbage farms | 괴산군 일대
goesan_market food goesan 36.8089 127.8008 1 day lunch | 괴산전통시장|槐山传统市场|Goesan Market|槐山市場 | 올갱이국 먹거리 | Marsh-snail soup | 괴산군 괴산읍 동부리
goesan_chungmin nature goesan 36.7401 127.8364 1 day | 괴산 연하협구름다리|槐山烟霞峡吊桥|Yeonhahyeop Cloud Bridge|烟霞峡雲橋 | 강 위 출렁다리 | Suspension bridge over the river | 괴산군 칠성면
chungju_hwalok fun chungju 36.9611 128.0067 1.5 day | 활옥동굴|活玉洞窟|Hwalok Cave|活玉洞窟 | 옛 광산 동굴 · 보트 | Old mine cave with boat rides | 충주시 목벌안길 26
chungju_lake nature chungju 36.9978 128.0047 1.5 day | 충주호 유람선|忠州湖游船|Chungju Lake Cruise|忠州湖遊覧船 | 큰 호수 유람선 | Cruise on a big lake | 충주시 동량면 지등로
chungju_tangeumdae palace chungju 36.9880 127.8992 1 day | 탄금대|弹琴台|Tangeumdae|弾琴台 | 남한강 언덕 공원 · 우륵 | Riverside hill park | 충주시 탄금대안길 105
chungju_suanbo fun chungju 36.8417 128.0050 1.5 day | 수안보온천|水安堡温泉|Suanbo Hot Springs|水安堡温泉 | 온천 마을 | Hot spring village | 충주시 수안보면 온천리
chungju_jungang palace chungju 37.0168 127.8665 1 day | 중앙탑사적공원|中央塔史迹公园|Jungangtap Historic Park|中央塔史跡公園 | 국토 중앙 칠층석탑과 강변 | Central seven-story pagoda by the river | 충주시 중앙탑면 탑평리
chungju_market food chungju 36.9738 127.9297 1 day lunch | 충주 자유시장|忠州自由市场|Chungju Jayu Market|忠州自由市場 | 시내 시장 먹거리 | Downtown market food | 충주시 성서동
boeun_beopjusa palace boeun 36.5438 127.8350 1.5 day | 법주사|法住寺|Beopjusa Temple|法住寺 | 팔상전 목탑 · 유네스코 산사 | Wooden pagoda temple, UNESCO | 보은군 속리산면 법주사로 405
boeun_pine palace boeun 36.5173 127.8156 0.25 day | 정이품송|正二品松|Jeongipumsong Pine|正二品松 | 벼슬을 받은 600년 소나무 | 600-year-old pine given a royal rank | 보은군 속리산면 상판리
boeun_sejo nature boeun 36.5438 127.8350 2 day | 속리산 세조길|俗离山世祖路|Sejogil Trail, Songnisan|俗離山世祖道 | 저수지 옆 평탄한 숲길 | Easy forest path by a reservoir | 보은군 속리산면
boeun_samnyeon palace boeun 36.4879 127.7408 1 day | 삼년산성|三年山城|Samnyeonsanseong Fortress|三年山城 | 신라 돌 산성 | Silla stone fortress | 보은군 보은읍 성주1길
boeun_seonbyeong palace boeun 36.4686 127.7902 0.75 day | 선병국 가옥|宣炳国家屋|Seon Byeong-guk House|宣炳国家屋 | 99칸 고택 | 99-room traditional house | 보은군 장안면 개안리
boeun_market food boeun 36.4880 127.7300 1 day lunch | 보은전통시장|报恩传统市场|Boeun Market|報恩市場 | 대추 5일장 | Jujube five-day market | 보은군 보은읍 삼산리
yeongdong_wollyu nature yeongdong 36.2282 127.8876 0.75 day | 월류봉|月留峰|Wollyubong|月留峰 | 강 위 절벽 봉우리 · 둘레길 | Cliff peak above a river | 영동군 황간면 원촌리
yeongdong_wine fun yeongdong 36.1680 127.7731 1 day | 영동와인터널|永同葡萄酒隧道|Yeongdong Wine Tunnel|永同ワイントンネル | 와인 저장 동굴과 시음 | Wine cellar tunnel with tastings | 영동군 영동읍 영동황간로 662
yeongdong_gugak palace yeongdong 36.1000 127.7800 1 day | 국악체험촌|国乐体验村|Gugak Experience Village|国楽体験村 | 국악 악기 체험 | Traditional instrument experiences | 영동군 심천면 국악로
yeongdong_nogeun palace yeongdong 36.2130 127.8815 0.75 day | 노근리평화공원|老斤里和平公园|Nogeun-ri Peace Park|老斤里平和公園 | 한국전쟁 추모 공원 | Korean War memorial park | 영동군 황간면 목화실길 7
yeongdong_okgye nature yeongdong 36.2140 127.6897 0.75 day | 옥계폭포|玉溪瀑布|Okgye Falls|玉渓滝 | 높은 바위 폭포 | Tall rock waterfall | 영동군 심천면 고당리
yeongdong_market food yeongdong 36.1720 127.7800 1 day lunch | 영동전통시장|永同传统市场|Yeongdong Market|永同市場 | 올뱅이국·감 먹거리 | Snail soup and persimmons | 영동군 영동읍 계산리
okcheon_jiyong palace okcheon 36.3150 127.5816 0.75 day | 정지용 생가·문학관|郑芝溶故居|Jeong Ji-yong House & Museum|鄭芝溶生家 | 시 '향수' 시인 생가 | Home of the poet of Hyangsu | 옥천군 옥천읍 향수길 56
okcheon_busodamak nature okcheon 36.3510 127.5652 1 day | 부소담악|芙沼潭岳|Busodamak|芙沼潭岳 | 호수 위 병풍 바위 | Folding-screen cliffs in a lake | 옥천군 군북면 추소리
okcheon_yongam nature okcheon 36.2595 127.5644 0.75 eve | 용암사 일출|龙岩寺日出|Yongamsa Sunrise|龍岩寺日の出 | 운해 일출 전망 절 | Temple lookout for sunrise over clouds | 옥천군 옥천읍 삼청2길
okcheon_hyangsu nature okcheon 36.3483 127.6110 1.5 day | 향수호수길|乡愁湖畔路|Hyangsu Lake Trail|郷愁湖水道 | 대청호 숲길 | Forest trail along Daecheong Lake | 옥천군 동이면
okcheon_market food okcheon 36.3040 127.5720 1 day lunch | 옥천시장|沃川市场|Okcheon Market|沃川市場 | 생선국수 먹거리 | Fish-broth noodles | 옥천군 옥천읍
okcheon_jangnyeong palace okcheon 36.3000 127.5800 0.5 day | 옥천 구읍|沃川旧邑|Okcheon Old Town|沃川旧邑 | 옛 골목과 육영수 생가 | Old lanes and historic house | 옥천군 옥천읍 교동리
nonsan_gwanchoksa palace nonsan 36.1884 127.1130 1 day | 관촉사|灌烛寺|Gwanchoksa Temple|灌燭寺 | 큰 은진미륵 석불 | Giant Eunjin Maitreya stone Buddha | 논산시 관촉로1번길 25
nonsan_tapjeong nature nonsan 36.1772 127.1750 1 day | 탑정호 출렁다리|塔亭湖吊桥|Tapjeong Lake Bridge|塔亭湖吊り橋 | 호수 위 긴 출렁다리 | Long suspension bridge over a lake | 논산시 부적면 탑정리
nonsan_set palace nonsan 36.1024 127.1065 1 day | 선샤인랜드|阳光乐园|Sunshine Land|サンシャインランド | 드라마 촬영 세트와 체험 | Drama sets and experiences | 논산시 연무읍 봉황로 102
nonsan_myeongjae palace nonsan 36.2500 127.0700 0.75 day | 명재고택|明斋古宅|Myeongjae House|明斎古宅 | 장독대가 있는 고택 | Old house with crock terraces | 논산시 노성면 노성산성길 50
nonsan_dondam palace nonsan 36.2091 127.1805 0.75 day | 돈암서원|遯岩书院|Donam Seowon|遯岩書院 | 유네스코 세계유산 서원 | UNESCO Confucian academy | 논산시 연산면 임리
nonsan_market food nonsan 36.2075 127.0856 1 day lunch | 논산화지시장|论山花枝市场|Nonsan Hwaji Market|論山花枝市場 | 시내 전통시장 · 딸기 | Downtown market with strawberries | 논산시 화지동
seocheon_ecorium palace seocheon 36.0267 126.7206 2 day | 국립생태원|国立生态院|National Institute of Ecology|国立生態院 | 세계 기후 온실 에코리움 | Ecorium greenhouses of world climates | 서천군 마서면 금강로 1210
seocheon_marine palace seocheon 36.0175 126.6690 1.5 day | 국립해양생물자원관|国立海洋生物资源馆|Marine Biodiversity Museum|国立海洋生物資源館 | 바다 생물 전시관 | Marine life exhibition | 서천군 장항읍 장산로 101번길 75
seocheon_skywalk fun seocheon 36.0050 126.6900 0.75 day | 장항스카이워크|长项天空步道|Janghang Skywalk|長項スカイウォーク | 솔숲 위 높은 산책 다리 | High walkway over a pine forest | 서천군 장항읍 송림리
seocheon_sinseong nature seocheon 35.9952 126.6019 1 eve | 서천 갯벌 (유부도·송림)|舒川滩涂|Seocheon Mudflats|舒川干潟 | 유네스코 갯벌 · 노을 | UNESCO tidal flats at sunset | 서천군 장항읍
seocheon_dongbaek nature seocheon 36.1369 126.4939 0.75 day | 마량리 동백나무숲|马梁里山茶林|Maryang-ri Camellia Forest|馬梁里椿林 | 바다 언덕 동백숲과 정자 | Seaside camellia grove with a pavilion | 서천군 서면 마량리
seocheon_market food seocheon 36.0748 126.6869 1 day lunch | 서천특화시장|舒川特化市场|Seocheon Market|舒川特化市場 | 수산물 시장 | Seafood market | 서천군 서천읍 충절로
yesan_sudeoksa palace yesan 36.6618 126.6221 1.5 day | 수덕사|修德寺|Sudeoksa Temple|修徳寺 | 고려 목조 대웅전 | Goryeo-era wooden main hall | 예산군 덕산면 수덕사안길 79
yesan_yedang nature yesan 36.6388 126.8020 1 eve | 예당호 출렁다리|礼唐湖吊桥|Yedang Lake Bridge|礼唐湖吊り橋 | 호수 출렁다리와 음악분수 | Lake bridge with a music fountain | 예산군 응봉면 후사리
yesan_chusa palace yesan 36.7300 126.8100 0.75 day | 추사고택|秋史古宅|Chusa House|秋史古宅 | 김정희 고택 | Former home of Kim Jeong-hui | 예산군 신암면 추사고택로 261
yesan_market food yesan 36.6771 126.8496 1 day lunch | 예산상설시장|礼山常设市场|Yesan Market|礼山常設市場 | 국밥·먹거리 골목 | Soup and food alleys | 예산군 예산읍 예산리
yesan_deoksan fun yesan 36.6901 126.6597 1.5 day | 덕산온천|德山温泉|Deoksan Hot Springs|徳山温泉 | 온천 마을과 리솜 | Hot spring village | 예산군 덕산면 사동리
yesan_imjonseong palace yesan 36.5923 126.7760 0.75 day | 임존성|任存城|Imjonseong Fortress|任存城 | 백제 부흥 운동 산성 | Baekje restoration movement fortress | 예산군 대흥면 상중리
dangjin_waemok nature dangjin 37.0447 126.5271 1 am | 왜목마을|倭木村|Waemok Village|倭木村 | 서해에서 해돋이를 보는 마을 | West-coast village where you see sunrise | 당진시 석문면 교로리
dangjin_sapgyo fun dangjin 36.8651 126.8423 1.5 day | 삽교호관광지|插桥湖观光地|Sapgyoho Tourist Area|挿橋湖観光地 | 호숫가 관광지와 놀이공원 | Lakeside resort with amusement rides | 당진시 신평면 삽교천3길
dangjin_solmoe palace dangjin 36.8198 126.7849 0.75 day | 솔뫼성지|松山圣地|Solmoe Holy Site|ソルメ聖地 | 김대건 신부 생가 | Birthplace of Father Kim Dae-geon | 당진시 우강면 솔뫼로 132
dangjin_pilkyung palace dangjin 36.9522 126.7706 0.75 day | 필경사|必耕舍|Pilgyeongsa House|必耕舎 | 소설 '상록수' 심훈 집 | Home of novelist Sim Hun | 당진시 송악읍 상록수길 105
dangjin_ami palace dangjin 36.9600 126.6900 1 day | 아미미술관|阿美美术馆|Ami Art Museum|アミ美術館 | 폐교를 꾸민 미술관 | Art museum in a former school | 당진시 순성면 남부로 753-4
dangjin_market food dangjin 36.8920 126.6290 1 day lunch | 당진전통시장|唐津传统市场|Dangjin Market|唐津市場 | 꽈리고추·해산물 | Local peppers and seafood | 당진시 읍내동
hongseong_namdang food hongseong 36.5392 126.4693 1 day lunch | 남당항|南塘港|Namdang Port|南塘港 | 새조개·대하 먹거리 항구 | Port for cockles and prawns | 홍성군 서부면 남당리
hongseong_hongju palace hongseong 36.6034 126.6637 0.75 day | 홍주읍성|洪州邑城|Hongju Eupseong|洪州邑城 | 시내 옛 성곽 | Old town walls downtown | 홍성군 홍성읍 오관리
hongseong_yongbong nature hongseong 36.6437 126.6493 2 day | 용봉산|龙凤山|Yongbongsan|龍鳳山 | 바위 능선 낮은 산 | Low mountain of rocky ridges | 홍성군 홍북읍
hongseong_haneul nature hongseong 36.5766 126.4624 1 eve | 속동전망대|束洞瞭望台|Sokdong Observatory|束洞展望台 | 천수만 노을 전망 | Sunset over Cheonsuman Bay | 홍성군 서부면
hongseong_market food hongseong 36.6050 126.6631 1 day lunch | 홍성전통시장|洪城传统市场|Hongseong Market|洪城市場 | 한우·국밥 먹거리 | Beef and soup | 홍성군 홍성읍 오관리
hongseong_manhae palace hongseong 36.5629 126.5536 0.75 day | 한용운 생가|韩龙云故居|Han Yong-un's Birthplace|韓龍雲生家 | 시인·독립운동가 생가 | Birthplace of the poet-activist | 홍성군 결성면 성곡리
wanju_oseong palace wanju 35.9036 127.2440 1 day | 오성한옥마을|五星韩屋村|Oseong Hanok Village|五星韓屋村 | 산자락 한옥과 찻집 마을 | Hillside hanok and tea village | 완주군 소양면 대흥리
wanju_daedunsan nature wanju 36.1246 127.3205 2 day | 대둔산|大芚山|Daedunsan|大芚山 | 바위산 구름다리와 케이블카 | Rock peaks with a cable car and bridge | 완주군 운주면 산북리
wanju_samnye palace wanju 35.9100 127.0700 1 day | 삼례문화예술촌|参礼文化艺术村|Samnye Culture & Art Village|参礼文化芸術村 | 옛 양곡창고 문화 공간 | Old rice warehouses turned art spaces | 완주군 삼례읍 삼례역로 81-13
wanju_songgwang palace wanju 35.8856 127.2418 1 day | 송광사(완주)|松广寺|Songgwangsa (Wanju)|松広寺 | 벚꽃길과 십자각 종루 | Cherry road and cross-shaped bell pavilion | 완주군 소양면 송광수만로 255-16
wanju_gosan nature wanju 35.9631 127.2334 1 day | 고산자연휴양림|高山自然休养林|Gosan Recreational Forest|高山自然休養林 | 숲과 계곡 휴양림 | Forest and valley retreat | 완주군 고산면 오산리
wanju_market food wanju 35.9111 127.0737 1 day lunch | 삼례시장|参礼市场|Samnye Market|参礼市場 | 읍내 전통시장 | Town traditional market | 완주군 삼례읍
jeongeup_naejang nature jeongeup 35.4833 126.8833 2 day | 내장산|内藏山|Naejangsan|内蔵山 | 가을 단풍 명산 · 케이블카 | Famed autumn-color mountain with a cable car | 정읍시 내장산로 1207
jeongeup_naejangsa palace jeongeup 35.4897 126.9020 1 day | 내장사|内藏寺|Naejangsa Temple|内蔵寺 | 단풍 터널 끝 절 | Temple at the end of a maple tunnel | 정읍시 내장산로 1253
jeongeup_museong palace jeongeup 35.6020 126.9839 0.75 day | 무성서원|武城书院|Museong Seowon|武城書院 | 유네스코 세계유산 서원 | UNESCO Confucian academy | 정읍시 칠보면 원촌1길 44-12
jeongeup_donghak palace jeongeup 35.6306 126.8197 1 day | 동학농민혁명기념관|东学农民革命纪念馆|Donghak Peasant Revolution Memorial|東学農民革命記念館 | 동학 혁명 기념 공원 | Memorial park for the 1894 uprising | 정읍시 덕천면 동학로 742
jeongeup_lake nature jeongeup 35.5325 126.9173 0.75 eve | 내장호|内藏湖|Naejangho Lake|内蔵湖 | 호숫가 산책 | Lakeside walk | 정읍시 부전동
jeongeup_market food jeongeup 35.5786 126.8566 1 day lunch | 정읍 샘고을시장|井邑泉乡市场|Jeongeup Saemgoeul Market|井邑泉郷市場 | 시내 전통시장 | Downtown traditional market | 정읍시 수성동
gimje_geumsansa palace gimje 35.7230 127.0537 1.5 day | 금산사|金山寺|Geumsansa Temple|金山寺 | 3층 미륵전 큰 절 | Large temple with a three-story Maitreya hall | 김제시 금산면 모악15길 1
gimje_byeokgolje palace gimje 35.7537 126.8535 1 day | 벽골제|碧骨堤|Byeokgolje Reservoir Site|碧骨堤 | 옛 저수지 둑과 농경 전시 | Ancient reservoir dike and farming museum | 김제시 부량면 벽골제로 442
gimje_arirang palace gimje 35.7743 126.8429 0.75 day | 아리랑문학마을|阿里郎文学村|Arirang Literature Village|アリラン文学村 | 소설 '아리랑' 재현 마을 | Recreated village of the novel Arirang | 김제시 부량면 용성리
gimje_mangyeong nature gimje 35.8598 126.7158 1 eve | 망해사|望海寺|Manghaesa Temple|望海寺 | 바다를 내려다보는 작은 절 · 노을 | Small seaside temple at sunset | 김제시 진봉면 심포리
gimje_moak nature gimje 35.7300 127.0500 2 day | 모악산|母岳山|Moaksan|母岳山 | 금산사 뒤 산행 | Hike above Geumsansa | 김제시 금산면
gimje_market food gimje 35.8032 126.8889 1 day lunch | 김제전통시장|金堤传统市场|Gimje Market|金堤市場 | 읍내 시장 먹거리 | Town market food | 김제시 요촌동
imsil_cheese fun imsil 35.6332 127.3014 1.5 day | 임실치즈테마파크|任实奶酪主题公园|Imsil Cheese Theme Park|任実チーズテーマパーク | 치즈 만들기 체험 | Cheese-making experiences | 임실군 성수면 도인2길 50
imsil_okjeong nature imsil 35.5908 127.1117 1 am | 옥정호 붕어섬|玉井湖鲫鱼岛|Okjeongho Bungeoseom|玉井湖フナ島 | 물안개 호수와 출렁다리 | Misty lake with a suspension bridge | 임실군 운암면
imsil_cheesevillage food imsil 35.6363 127.2948 1 day | 임실치즈마을|任实奶酪村|Imsil Cheese Village|任実チーズ村 | 한국 치즈 시작 마을 | Village where Korean cheese began | 임실군 임실읍 치즈마을1길
imsil_sanyang nature imsil 35.6719 127.2759 1 day | 사선대|四仙台|Saseondae|四仙台 | 강가 정자 공원 | Riverside pavilion park | 임실군 관촌면 관진로
imsil_market food imsil 35.6144 127.2831 1 day lunch | 임실시장|任实市场|Imsil Market|任実市場 | 읍내 5일장 | Town five-day market | 임실군 임실읍
sunchang_gochujang food sunchang 35.3800 127.1300 1 day | 순창 고추장마을|淳昌辣椒酱村|Sunchang Gochujang Village|淳昌コチュジャン村 | 장 담그는 민속마을 | Folk village making red pepper paste | 순창군 순창읍 민속마을길
sunchang_gangcheon nature sunchang 35.4019 127.0484 2 day | 강천산|刚泉山|Gangcheonsan|剛泉山 | 맨발 산책로와 구름다리 · 단풍 | Barefoot trail and cloud bridge | 순창군 팔덕면 청계리
sunchang_chaegye fun sunchang 35.4193 127.2378 1 day | 채계산 출렁다리|钗笄山吊桥|Chaegyesan Suspension Bridge|釵笄山吊り橋 | 산과 산을 잇는 긴 다리 | Long bridge between peaks | 순창군 적성면 괴정리
sunchang_yonggung nature sunchang 35.4764 127.2030 1 day | 용궐산 하늘길|龙阙山天空路|Yonggwolsan Sky Trail|龍闕山天空道 | 바위 절벽 잔도 길 | Cliffside walkway over the river | 순창군 동계면 어치리
sunchang_market food sunchang 35.3709 127.1444 1 day lunch | 순창전통시장|淳昌传统市场|Sunchang Market|淳昌市場 | 순대·장류 시장 | Sundae and fermented paste market | 순창군 순창읍 남계리
sunchang_hunmong nature sunchang 35.3390 127.1925 0.5 day | 순창 향가오토캠핑장|淳昌乡歌露营场|Hyangga Camping Site|淳昌郷歌キャンプ場 | 섬진강 옛 터널 캠핑장 | Riverside camping with an old tunnel | 순창군 풍산면 향가리
yeonggwang_gulbi food yeonggwang 35.3644 126.4490 1 day lunch | 법성포 굴비거리|法圣浦黄鱼干街|Beopseongpo Gulbi Street|法聖浦クルビ通り | 굴비 정식 식당과 가게 | Dried croaker set meals and shops | 영광군 법성면 법성리
yeonggwang_baeksu nature yeonggwang 35.2700 126.3700 1 eve | 백수해안도로|白岫海岸道路|Baeksu Coastal Road|白岫海岸道路 | 서해 노을 해안 드라이브 | Coastal drive with sunsets | 영광군 백수읍 백수해안도로
yeonggwang_bulgapsa palace yeonggwang 35.2008 126.5498 1 day | 불갑사|佛甲寺|Bulgapsa Temple|仏甲寺 | 가을 꽃무릇 절 | Temple of red spider lilies in autumn | 영광군 불갑면 불갑사로 450
yeonggwang_buddhism palace yeonggwang 35.3669 126.4341 0.75 day | 백제불교최초도래지|百济佛教最初渡来地|Baekje Buddhism Arrival Site|百済仏教最初渡来地 | 마라난타 불교 전래지 공원 | Park marking Buddhism's arrival | 영광군 법성면 진내리
yeonggwang_garden nature yeonggwang 35.1687 126.3601 0.75 day | 칠산타워|七山塔|Chilsan Tower|七山タワー | 바다 다리 옆 전망 타워 | Lookout tower by a sea bridge | 영광군 염산면 옥실리
yeonggwang_market food yeonggwang 35.2749 126.5028 1 am | 영광터미널시장|灵光市场|Yeonggwang Market|霊光市場 | 읍내 시장 | Town market | 영광군 영광읍
naju_gomtang food naju 35.0322 126.7170 1 day lunch | 나주곰탕 거리|罗州牛骨汤街|Naju Gomtang Street|羅州コムタン通り | 맑은 소고기 국밥 식당가 | Restaurants for clear beef soup | 나주시 금계동
naju_moksa palace naju 35.0315 126.7158 0.75 day | 나주목 관아 (금성관)|罗州牧官衙|Naju Moksa Government Office|羅州牧官衙 | 조선 지방 관아 | Joseon provincial office | 나주시 금성관길 8
naju_yeongsanpo nature naju 35.0054 126.7071 1 eve | 영산포 홍어거리·등대|荣山浦|Yeongsanpo|栄山浦 | 강변 등대와 홍어 먹거리 | Riverside lighthouse and skate dishes | 나주시 영산동
naju_museum palace naju 34.9151 126.6595 1 day | 국립나주박물관|国立罗州博物馆|Naju National Museum|国立羅州博物館 | 마한 옹관 고분 전시 | Mahan jar-coffin tombs | 나주시 반남면 고분로 747
naju_bulhoesa palace naju 34.9083 126.8231 0.75 day | 불회사|佛会寺|Bulhoesa Temple|仏会寺 | 숲속 조용한 절 | Quiet forest temple | 나주시 다도면 다도로 1224-142
naju_pear food naju 35.0200 126.7200 1 day | 나주배 과수원|罗州梨园|Naju Pear Orchards|羅州梨園 | 배꽃·배 산지 | Pear blossoms and pears | 나주시 일대
yeongam_wolchul nature yeongam 34.7678 126.7044 3 day | 월출산 구름다리|月出山云桥|Wolchulsan Cloud Bridge|月出山雲橋 | 바위산 위 구름다리 | Cloud bridge on a rocky mountain | 영암군 영암읍 개신리
yeongam_wangin palace yeongam 34.7565 126.6291 1 day | 왕인박사유적지|王仁博士遗迹地|Dr. Wangin Historic Site|王仁博士遺跡地 | 일본에 학문을 전한 왕인 유적 · 봄 벚꽃 | Site of the scholar Wangin, cherry blossoms in spring | 영암군 군서면 왕인로 440
yeongam_gurim palace yeongam 34.7800 126.6200 1 day | 구림마을|鸠林村|Gurim Village|鳩林村 | 돌담 옛 마을과 도기박물관 | Stone-wall village with a pottery museum | 영암군 군서면 동구림리
yeongam_dogapsa palace yeongam 34.7522 126.6628 1 day | 도갑사|道岬寺|Dogapsa Temple|道岬寺 | 월출산 자락 절 | Temple below Wolchulsan | 영암군 군서면 도갑사로 306
yeongam_market food yeongam 34.8000 126.6990 1 day lunch | 영암 독천 낙지거리|灵岩犊川章鱼街|Dokcheon Octopus Street|独川タコ通り | 갈낙탕·낙지 식당가 | Octopus and beef-rib soup restaurants | 영암군 학산면 독천리
yeongam_fcity fun yeongam 34.7352 126.4146 1.5 day | 코리아 인터내셔널 서킷|韩国国际赛车场|Korea International Circuit|コリア国際サーキット | 자동차 경주장 · 일정 확인 | Racing circuit; check events | 영암군 삼호읍 F1로 2
jangheung_woodland nature jangheung 34.6900 126.9300 2 day | 정남진 편백숲 우드랜드|正南津扁柏林|Jeongnamjin Cypress Woodland|正南津ヒノキの森 | 편백 숲 산책과 목재 체험 | Cypress forest walks and wood crafts | 장흥군 장흥읍 우산리
jangheung_tower fun jangheung 34.5100 126.9500 1 day | 정남진 전망대|正南津瞭望台|Jeongnamjin Observatory|正南津展望台 | 서울 정남쪽 바다 전망대 | Sea lookout due south of Seoul | 장흥군 관산읍 신동리
jangheung_samhap food jangheung 34.6773 126.9032 1 day lunch | 장흥 토요시장 (한우삼합)|长兴周六市场|Jangheung Saturday Market|長興土曜市場 | 한우·키조개·표고 삼합 | Beef, scallop and mushroom trio | 장흥군 장흥읍 예양리
jangheung_borimsa palace jangheung 34.8078 126.8967 1 day | 보림사|宝林寺|Borimsa Temple|宝林寺 | 가지산 비자림 절 | Temple with a nutmeg-yew forest | 장흥군 유치면 보림사로 224
jangheung_cheonggwan nature jangheung 34.5317 126.9197 2 day | 천관산|天冠山|Cheongwansan|天冠山 | 가을 억새 바위 능선 | Rocky ridge of autumn silver grass | 장흥군 관산읍
jangheung_tamjin nature jangheung 34.6800 126.9100 0.75 eve | 탐진강 수변공원|耽津江滨水公园|Tamjingang Riverside Park|耽津江水辺公園 | 강변 산책 | Riverside walk | 장흥군 장흥읍
goheung_naro palace goheung 34.4536 127.5176 1.5 day | 나로우주센터 우주과학관|罗老宇宙中心|Naro Space Center Science Museum|羅老宇宙センター | 로켓 발사 기지 과학관 | Rocket launch base museum | 고흥군 봉래면 하반로 490
goheung_sorokdo palace goheung 34.5130 127.1094 1 day | 소록도|小鹿岛|Sorokdo Island|小鹿島 | 다리로 가는 섬 · 중앙공원 | Island reached by bridge, central park | 고흥군 도양읍 소록리
goheung_palyeongsan nature goheung 34.6320 127.4449 2 day | 팔영산|八影山|Palyeongsan|八影山 | 여덟 봉우리 바위산 | Mountain of eight rocky peaks | 고흥군 점암면 성기리
goheung_yeonhongdo nature goheung 34.4582 127.0913 2 day | 연홍도|莲洪岛|Yeonhongdo Island|蓮洪島 | 지붕 없는 미술관 섬 | Island known as a roofless art museum | 고흥군 금산면 신평리
goheung_namyeol nature goheung 34.4600 127.4800 1 am | 남열해돋이해수욕장|南列日出海水浴场|Namyeol Sunrise Beach|南列日の出海水浴場 | 해돋이 해변과 전망대 | Sunrise beach with a lookout | 고흥군 영남면 남열리
goheung_market food goheung 34.6079 127.2859 1 day lunch | 고흥전통시장|高兴传统市场|Goheung Market|高興市場 | 유자·해산물 시장 | Yuja citrus and seafood | 고흥군 고흥읍
gwangyang_maehwa nature gwangyang 35.0782 127.7175 1.5 day | 광양 매화마을|光阳梅花村|Gwangyang Maehwa Village|光陽梅花村 | 3월 매화 언덕 · 섬진강 | Hills of plum blossoms in March | 광양시 다압면 지막1길 55
gwangyang_bulgogi food gwangyang 34.9732 127.5831 1 day dinner | 광양불고기 거리|光阳烤肉街|Gwangyang Bulgogi Street|光陽プルコギ通り | 숯불 소불고기 식당가 | Charcoal-grilled beef restaurants | 광양시 광양읍 칠성리
gwangyang_baegunsan nature gwangyang 35.1064 127.6213 3 day | 백운산|白云山|Baegunsan|白雲山 | 큰 숲과 휴양림 | Large forests and a recreation forest | 광양시 옥룡면
gwangyang_wine fun gwangyang 34.9613 127.6087 0.75 day | 광양와인동굴|光阳葡萄酒洞窟|Gwangyang Wine Cave|光陽ワイン洞窟 | 옛 철도 터널 와인 동굴 | Wine cave in an old rail tunnel | 광양시 광양읍 강정길 33
gwangyang_lighthouse nature gwangyang 34.9088 127.7050 1 night | 이순신대교 야경|李舜臣大桥夜景|Yi Sun-sin Bridge Night View|李舜臣大橋夜景 | 큰 현수교 야경 | Night view of a large suspension bridge | 광양시 금호동
gwangyang_market food gwangyang 34.9382 127.6988 1 day lunch | 광양 중마시장|光阳中马市场|Gwangyang Jungma Market|光陽中馬市場 | 시내 시장 | Downtown market | 광양시 중동
hwasun_unjusa palace hwasun 34.9255 126.8801 1 day | 운주사|云住寺|Unjusa Temple|雲住寺 | 천불천탑 · 와불 | Temple of many stone Buddhas and pagodas | 화순군 도암면 천태로 91-44
hwasun_dolmen palace hwasun 34.9775 126.9316 1 day | 화순 고인돌 유적|和顺支石墓遗址|Hwasun Dolmen Site|和順支石墓遺跡 | 유네스코 세계유산 고인돌 | UNESCO World Heritage dolmens | 화순군 도곡면 효산리
hwasun_jeokbyeok nature hwasun 35.1034 127.0876 1 day | 화순적벽|和顺赤壁|Hwasun Jeokbyeok Cliffs|和順赤壁 | 호수 위 붉은 절벽 · 투어 예약 | Red cliffs over a lake; tour booking | 화순군 이서면 장학리
hwasun_ssangbong palace hwasun 34.8579 127.0303 1 day | 쌍봉사|双峰寺|Ssangbongsa Temple|双峰寺 | 3층 목탑 대웅전 | Three-story wooden pagoda hall | 화순군 이양면 쌍봉길 459
hwasun_oncheon fun hwasun 35.0244 126.9043 1.5 day | 화순 도곡온천|和顺道谷温泉|Dogok Hot Springs|道谷温泉 | 온천 마을 | Hot spring village | 화순군 도곡면 천암리
hwasun_market food hwasun 35.0596 126.9826 1 day lunch | 화순고인돌전통시장|和顺支石墓传统市场|Hwasun Market|和順市場 | 읍내 시장 | Town market | 화순군 화순읍
cheorwon_jusang nature cheorwon 38.1866 127.3018 2 day | 한탄강 주상절리길|汉滩江柱状节理路|Hantangang Basalt Cliff Trail|漢灘江柱状節理道 | 절벽 잔도 · 유네스코 지질공원 | Cliffside walkway, UNESCO geopark | 철원군 갈말읍 군탄리
cheorwon_goseok nature cheorwon 38.1849 127.2879 1 day | 고석정|孤石亭|Goseokjeong|孤石亭 | 강 가운데 바위와 정자 | Rock islet and pavilion in the river | 철원군 동송읍 태봉로 1825
cheorwon_jiktang nature cheorwon 38.2100 127.2661 0.5 day | 직탕폭포|直湯瀑布|Jiktang Falls|直湯滝 | 넓은 일자형 폭포 | Wide straight-line waterfall | 철원군 동송읍 장흥리
cheorwon_dmz palace cheorwon 38.2552 127.2019 2 day | 철원 DMZ 안보관광|铁原DMZ安保观光|Cheorwon DMZ Tour|鉄原DMZ安保観光 | 노동당사·전망대 · 신분증 필요 | Old party building and lookouts; bring ID | 철원군 동송읍
cheorwon_birds nature cheorwon 38.2200 127.2500 1 day | 철원 두루미 탐조|铁原丹顶鹤观鸟|Cheorwon Crane Watching|鉄原タンチョウ観察 | 겨울 두루미 철새 | Winter red-crowned cranes | 철원군 동송읍
cheorwon_market food cheorwon 38.1963 127.2210 1 day lunch | 동송전통시장|东松传统市场|Dongsong Market|東松市場 | 오대쌀·막국수 먹거리 | Local rice and buckwheat noodles | 철원군 동송읍 이평리
hwacheon_trout fun hwacheon 38.1060 127.7060 1 day | 화천 산천어축제장|华川山鳟鱼节|Hwacheon Sancheoneo Ice Festival|華川ヤマメ祭り | 1월 얼음낚시 축제 · 기간 확인 | January ice-fishing festival; check dates | 화천군 화천읍 산천어길
hwacheon_sanso nature hwacheon 38.0900 127.7500 2 day | 화천 산소길·숲으로다리|华川氧气路|Hwacheon Sanso-gil & Forest Bridge|華川酸素道 | 북한강 위 부교 자전거길 | Riverside bike path with a floating bridge | 화천군 하남면
hwacheon_paro nature hwacheon 38.1158 127.7783 1 day | 파로호|破虏湖|Paroho Lake|破虜湖 | 산 사이 큰 호수 | Large lake between mountains | 화천군 간동면
hwacheon_peace palace hwacheon 38.2101 127.8463 1 day | 평화의 댐|和平大坝|Peace Dam|平和のダム | 큰 댐과 평화 종 | Large dam and peace bell | 화천군 화천읍 동촌리
hwacheon_bisugumi nature hwacheon 38.1825 127.8383 1 day | 비수구미 마을|秘水九美村|Bisugumi Village|秘水九美村 | 오지 강마을 트레킹 | Remote river village trek | 화천군 화천읍 동촌리
hwacheon_market food hwacheon 38.1043 127.7051 1 day lunch | 화천시장|华川市场|Hwacheon Market|華川市場 | 읍내 시장 · 토마토 | Town market | 화천군 화천읍
taebaek_taebaeksan nature taebaek 37.0964 128.9165 3 day | 태백산|太白山|Taebaeksan|太白山 | 천제단과 겨울 눈꽃 | Summit altar and winter snow | 태백시 소도동
taebaek_geomnyongso nature taebaek 37.2270 128.9248 1 day | 검룡소|俭龙沼|Geomnyongso Spring|倹龍沼 | 한강의 발원지 | Source spring of the Hangang | 태백시 창죽동
taebaek_hwangji nature taebaek 37.1731 128.9910 0.5 day | 황지연못|黄池|Hwangji Pond|黄池 | 낙동강 발원지 · 시내 | Source of the Nakdonggang, downtown | 태백시 황지동
taebaek_coal palace taebaek 37.1174 128.9506 1 day | 태백석탄박물관|太白煤炭博物馆|Taebaek Coal Museum|太白石炭博物館 | 탄광 역사 전시 | Coal-mining history museum | 태백시 천제단길 195
taebaek_baramui nature taebaek 37.2624 128.9609 1 day | 매봉산 바람의 언덕|梅峰山风之丘|Maebongsan Windy Hill|梅峰山風の丘 | 고랭지 배추밭과 풍차 | Highland cabbage fields and windmills | 태백시 창죽동
taebaek_market food taebaek 37.1650 128.9854 1 day dinner | 태백 한우 실비 식당가|太白韩牛|Taebaek Hanwoo Restaurants|太白韓牛食堂街 | 연탄 한우구이 | Briquette-grilled beef | 태백시 황지동
sacheon_cablecar fun sacheon 34.9335 128.0529 1.5 day | 사천바다케이블카|泗川海上缆车|Sacheon Sea Cable Car|泗川海上ケーブルカー | 바다와 섬을 잇는 케이블카 | Cable car linking sea and islands | 사천시 사천대로 18
sacheon_sillan nature sacheon 34.9494 128.0476 1 eve | 실안 낙조|实安落照|Sillan Sunset|実安落照 | 죽방렴 너머 노을 | Sunset over traditional fish weirs | 사천시 실안동
sacheon_aerospace palace sacheon 35.0715 128.0634 1.5 day | 항공우주박물관|航空宇宙博物馆|Aerospace Museum|航空宇宙博物館 | 비행기 전시 | Aircraft exhibits | 사천시 사남면 공단1로 78
sacheon_bridge nature sacheon 34.9316 128.0537 0.5 night | 삼천포대교|三千浦大桥|Samcheonpo Bridge|三千浦大橋 | 섬을 잇는 다리 야경 | Island bridges at night | 사천시 대방동
sacheon_market food sacheon 34.9322 128.0700 1 day lunch | 삼천포 용궁수산시장|三千浦龙宫水产市场|Samcheonpo Yonggung Fish Market|三千浦龍宮水産市場 | 회·해산물 시장 | Raw fish and seafood market | 사천시 동동
sacheon_namilda nature sacheon 34.9308 128.0983 0.75 day | 남일대해수욕장|南一台海水浴场|Namildae Beach|南一台海水浴場 | 작은 모래 해변과 코끼리바위 | Small beach with Elephant Rock | 사천시 향촌동
changnyeong_upo nature changnyeong 35.5530 128.4148 2 am | 우포늪|牛浦湿地|Upo Wetland|牛浦湿地 | 큰 내륙 습지 · 아침 물안개 | Large inland wetland with morning mist | 창녕군 유어면 세진리
changnyeong_bugok fun changnyeong 35.5444 128.4922 1.5 day | 부곡온천|釜谷温泉|Bugok Hot Springs|釜谷温泉 | 유황 온천 마을 | Sulfur hot spring village | 창녕군 부곡면 거문리
changnyeong_hwawang nature changnyeong 35.5471 128.5317 2.5 day | 화왕산|火旺山|Hwawangsan|火旺山 | 가을 억새 산성 | Autumn silver grass in a hill fortress | 창녕군 창녕읍 옥천리
changnyeong_mangu palace changnyeong 35.5464 128.5033 0.75 day | 창녕 교동·송현동 고분군|昌宁古坟群|Changnyeong Ancient Tombs|昌寧古墳群 | 비화가야 고분 · 유네스코 | Bihwa Gaya tombs, UNESCO | 창녕군 창녕읍 교리
changnyeong_namji nature changnyeong 35.3869 128.4830 1 day | 남지 유채꽃밭|南旨油菜花田|Namji Canola Fields|南旨菜の花畑 | 봄 낙동강 유채꽃 | Spring canola by the Nakdonggang | 창녕군 남지읍 남지리
changnyeong_market food changnyeong 35.5403 128.4974 1 day lunch | 창녕시장|昌宁市场|Changnyeong Market|昌寧市場 | 수구레국밥 먹거리 | Market known for beef skin soup | 창녕군 창녕읍 술정리
seosan_haemisa palace seosan 36.7126 126.5379 0.5 day | 해미순교성지|海美殉教圣地|Haemi Martyrs' Shrine|海美殉教聖地 | 교황 방문 성지 | Catholic shrine visited by the Pope | 서산시 해미면 성지1로 13
seosan_buseoksa palace seosan 36.7039 126.4122 0.75 day | 서산 부석사|瑞山浮石寺|Buseoksa Temple (Seosan)|瑞山浮石寺 | 바다가 보이는 언덕 절 | Hillside temple with sea views | 서산시 부석면 부석사길 243
yeoju_market2 food yeoju 37.2960 127.6370 1 day dinner | 여주 천서리 막국수촌|骊州川西里荞麦面村|Cheonseo-ri Makguksu Village|驪州川西里マッククス村 | 막국수·편육 식당가 | Restaurants for buckwheat noodles | 여주시 대신면 천서리
yeoju_geumeun nature yeoju 37.2898 127.6731 0.75 eve | 금은모래강변공원|金银沙江边公园|Geumeun Morae Riverside Park|金銀砂川辺公園 | 남한강 모래 강변 산책 | Sandy riverside walk on the Namhangang | 여주시 강변유원지길
icheon_sansuyu nature icheon 37.3406 127.4687 1 day | 이천 백사 산수유마을|利川栢沙山茱萸村|Baeksa Sansuyu Village|利川栢沙サンシュユ村 | 봄 산수유꽃 마을 | Yellow cornelian cherry blossoms in spring | 이천시 백사면 도립리
icheon_yeju palace icheon 37.2796 127.4237 0.75 day | 이천시립월전미술관|利川市立月田美术馆|Woljeon Museum of Art|利川市立月田美術館 | 설봉공원 안 미술관 | Art museum in Seolbong Park | 이천시 경충대로 2709번길 185
cheongsong_dalgi food cheongsong 36.4300 129.0700 1 day lunch | 달기약수 닭백숙 거리|达基药水鸡汤街|Dalgi Mineral Spring Chicken Street|達基薬水タッペクスク通り | 약수로 끓인 닭백숙 식당가 | Chicken soup made with mineral spring water | 청송군 청송읍 부곡리
cheongsong_apple food cheongsong 36.4200 129.0500 0.5 day | 청송 사과 직판장|青松苹果直销|Cheongsong Apple Market|青松リンゴ直売所 | 가을 사과 산지 | Autumn apple farms | 청송군 청송읍
ulleungdo_taeha nature ulleungdo 37.5224 130.7949 1 day | 태하 향목 관광 모노레일|台霞香木单轨|Taeha Monorail & Lighthouse|台霞モノレール | 모노레일로 오르는 등대 전망 | Monorail up to a lighthouse lookout | 울릉군 서면 태하리
ulleungdo_jeodong food ulleungdo 37.4954 130.9101 1 day dinner | 저동항|苎洞港|Jeodong Port|苧洞港 | 오징어 배 항구 · 촛대바위 | Squid boat port with Candlestick Rock | 울릉군 울릉읍 저동리
sancheong_museum palace sancheong 35.2899 127.9579 0.75 day | 목면시배유지|木棉始培遗址|Cotton Cultivation Site|木綿始培遺址 | 문익점 목화 시배지 | Site where cotton was first grown in Korea | 산청군 단성면 사월리
sancheong_gyeongho nature sancheong 35.4000 127.8800 1 day | 경호강 래프팅|镜湖江漂流|Gyeonghogang Rafting|鏡湖江ラフティング | 여름 강 래프팅 | Summer river rafting | 산청군 산청읍
hapcheon_hwangmae2 food hapcheon 35.5700 128.1700 1 day dinner | 합천 삼가 한우 거리|陕川三嘉韩牛街|Samga Hanwoo Street|陜川三嘉韓牛通り | 한우 식당가 | Restaurants for Korean beef | 합천군 삼가면
hapcheon_gahoe palace hapcheon 35.7668 128.1353 0.75 day | 대장경테마파크|大藏经主题公园|Tripitaka Theme Park|大蔵経テーマパーク | 팔만대장경 전시 체험 | Tripitaka Koreana exhibits | 합천군 가야면 
jinan_hongsam palace jinan 35.7762 127.4175 0.75 day | 진안 홍삼스파|镇安红参水疗|Jinan Red Ginseng Spa|鎮安紅参スパ | 홍삼 스파 체험 | Red ginseng spa | 진안군 진안읍
jinan_tapyeongje nature jinan 35.9528 127.4349 0.5 day | 탑영제|塔影堤|Tapyeongje Pond|塔影堤 | 마이산 앞 호수 · 봄 벚꽃 | Lake below Maisan with spring cherry blossoms | 진안군 마령면 동촌리
gokseong_kids fun gokseong 35.2770 127.2960 1 day | 곡성 요술랜드|谷城魔法乐园|Gokseong Yosul Land|谷城ヨスルランド | 기차마을 안 어린이 체험관 | Kids' play hall inside the train village | 곡성군 오곡면 기차마을로
gokseong_amnok nature gokseong 35.2589 127.3492 0.5 day | 침곡역 (레일바이크 출발)|枕谷站|Chimgok Station|枕谷駅 | 섬진강 레일바이크 출발역 | Start station of the rail bike | 곡성군 오곡면 침곡리
sinan_jaeun nature sinan 34.8626 126.0505 1 day | 자은도 백길해수욕장|慈恩岛白吉海水浴场|Baekgil Beach, Jaeundo|慈恩島白吉海水浴場 | 넓은 모래 해변 | Wide sandy beach | 신안군 자은면 백산리
sinan_salt palace sinan 34.9963 126.1755 0.75 day | 소금박물관|盐博物馆|Salt Museum|塩博物館 | 옛 소금창고 박물관 | Museum in an old salt warehouse | 신안군 증도면 지도증도로 1058
gimhae_lotte fun gimhae 35.1803 128.8286 2 day | 김해 롯데워터파크|金海乐天水上乐园|Lotte Water Park Gimhae|ロッテウォーターパーク金海 | 큰 워터파크 | Large water park | 김해시 장유로 555
gimhae_bonghwangdong palace gimhae 35.2298 128.8785 0.5 day | 봉황동 유적|凤凰洞遗址|Bonghwang-dong Site|鳳凰洞遺跡 | 가야 생활 유적 · 봄 꽃길 | Gaya settlement site with flower paths | 김해시 봉황동
geochang_skywalk2 nature geochang 35.7400 127.8200 1 day | 거창 위천 원학동 계곡|居昌猿鹤洞溪谷|Wonhakdong Valley|居昌猿鶴洞渓谷 | 정자와 너럭바위 계곡 | Valley with pavilions and broad rocks | 거창군 위천면
geochang_sseolbaram food geochang 35.6880 127.9100 1 day dinner | 거창 한우 식당가|居昌韩牛|Geochang Hanwoo Restaurants|居昌韓牛食堂街 | 한우·사과 먹거리 | Korean beef and apples | 거창군 거창읍
hamyang_yongchu nature hamyang 35.6795 127.7690 1 day | 용추계곡|龙湫溪谷|Yongchu Valley|龍湫渓谷 | 폭포와 휴양림 계곡 | Valley with a waterfall and forest | 함양군 안의면 상원리
hamyang_sanyang food hamyang 35.5250 127.7260 0.5 day | 함양 산양삼 전시관|咸阳山养参|Hamyang Wild Ginseng Hall|咸陽山養参館 | 산양삼 전시와 판매 | Wild ginseng exhibits and shop | 함양군 함양읍
goryeong_misung nature goryeong 35.7503 128.2024 1.5 day | 미숭산자연휴양림|美崇山自然休养林|Misungsan Recreational Forest|美崇山自然休養林 | 숲속 산책 휴양림 | Forest walks | 고령군 고령읍 신리
goryeong_strawberry food goryeong 35.7300 128.2800 0.5 day | 고령 딸기 체험|高灵草莓体验|Goryeong Strawberry Picking|高霊イチゴ狩り | 겨울·봄 딸기 따기 | Winter–spring strawberry picking | 고령군 일대
yeongcheon_hwanghaesa palace yeongcheon 35.9670 128.9329 0.5 day | 영천 조양각|永川朝阳阁|Joyanggak Pavilion|永川朝陽閣 | 금호강 위 누각 | Pavilion above the Geumhogang | 영천시 창구동
yeongcheon_soup food yeongcheon 35.9730 128.9420 1 day lunch | 영천 곰탕·돔배기 거리|永川牛骨汤街|Yeongcheon Gomtang Street|永川コムタン通り | 시장 앞 곰탕 식당 | Beef soup restaurants by the market | 영천시 완산동
cheongdo_namsan nature cheongdo 35.6500 128.7400 1 day | 청도 남산계곡|清道南山溪谷|Namsan Valley|清道南山渓谷 | 맑은 계곡과 폭포 | Clear valley with waterfalls | 청도군 화양읍
cheongdo_railbike fun cheongdo 35.6800 128.7600 1 day | 청도 레일바이크|清道铁路自行车|Cheongdo Rail Bike|清道レールバイク | 강변 레일바이크 | Riverside rail bikes | 청도군 청도읍
bonghwa_canyon fun bonghwa 36.9500 128.9500 1.5 day | 백두대간 협곡열차|白头大干峡谷列车|Baekdudaegan Canyon Train|白頭大幹峡谷列車 | 분천~철암 협곡 관광열차 | Canyon sightseeing train | 봉화군 소천면 분천리
bonghwa_seungbu nature bonghwa 36.9931 129.0839 0.75 day | 승부역|承富站|Seungbu Station|承富駅 | 산골 오지 기차역 | Remote mountain train station | 봉화군 석포면 승부리
yecheon_byeolbit nature yecheon 36.5782 128.3152 0.5 day | 회룡대 전망대|回龙台瞭望台|Hoeryongdae Lookout|回龍台展望台 | 물돌이 마을 내려다보는 전망 | Lookout over the river bend | 예천군 용궁면 향석리
yecheon_sundae food yecheon 36.5900 128.3600 1 day lunch | 용궁 순대 거리|龙宫血肠街|Yonggung Sundae Street|龍宮スンデ通り | 순대·오징어불고기 식당가 | Restaurants for sundae and spicy squid | 예천군 용궁면 읍부리
sangju_cheese food sangju 36.4200 128.1500 0.5 day | 상주 곶감공원|尚州柿饼公园|Sangju Gotgam Park|尚州干し柿公園 | 곶감 체험과 전시 | Dried-persimmon park | 상주시 외남면 
sangju_sangjueupseong palace sangju 36.4100 128.1600 0.5 day | 상주 왕산역사공원|尚州王山历史公园|Wangsan History Park|尚州王山歴史公園 | 시내 옛 관아 공원 | Downtown historic park | 상주시 왕산로
gimcheon_sanggwang fun gimcheon 36.1193 128.0076 1 day | 사명대사공원|四溟大师公园|Samyeong Daesa Park|四溟大師公園 | 평화탑 전망 공원 | Park with a peace pagoda lookout | 김천시 대항면 운수리
gimcheon_jirye food gimcheon 35.9678 128.0487 1 day dinner | 지례 흑돼지 거리|知礼黑猪街|Jirye Black Pork Street|知礼黒豚通り | 흑돼지 구이 식당가 | Black pork barbecue restaurants | 김천시 지례면
uiseong_garlic food uiseong 36.3500 128.7000 0.5 day | 의성 마늘 소 불고기|义城大蒜烤牛肉|Uiseong Garlic Beef Bulgogi|義城ニンニク牛プルコギ | 마늘 먹인 소 불고기 식당 | Bulgogi from garlic-fed cattle | 의성군 의성읍
uiseong_sanuncheon palace uiseong 36.3100 128.5400 0.75 day | 산운생태공원·산운마을|山云生态公园|Sanun Village & Eco Park|山雲生態公園 | 고택 마을과 생태공원 | Old house village and eco park | 의성군 금성면 산운리
goesan_suok nature goesan 36.8069 128.0288 0.5 day | 수옥폭포|漱玉瀑布|Suok Falls|漱玉滝 | 정자 옆 3단 폭포 | Three-tier waterfall by a pavilion | 괴산군 연풍면 원풍리
goesan_sanmagi_boat food goesan 36.7700 127.8400 1 day lunch | 산막이옛길 입구 먹거리촌|山幕里古道入口美食村|Sanmagi Trail Food Village|山幕里旧道入口グルメ村 | 매운탕·버섯 요리 식당가 | Spicy fish stew and mushroom restaurants | 괴산군 칠성면 사은리
chungju_apple food chungju 36.9700 127.9400 0.5 day | 충주 사과 직판장|忠州苹果直销|Chungju Apple Market|忠州リンゴ直売所 | 가을 사과 산지 | Autumn apple farms | 충주시 일대
chungju_suanbo_food food chungju 36.8417 128.0050 1 day dinner | 수안보 꿩요리 거리|水安堡野鸡料理街|Suanbo Pheasant Dish Street|水安堡キジ料理通り | 꿩 샤브샤브 식당가 | Restaurants for pheasant hot pot | 충주시 수안보면
boeun_market2 food boeun 36.5400 127.8300 1 day lunch | 속리산 산채비빔밥 거리|俗离山山菜拌饭街|Songnisan Wild Greens Bibimbap Street|俗離山山菜ビビンバ通り | 산채 정식 식당가 | Mountain-greens set meal restaurants | 보은군 속리산면 사내리
boeun_malti nature boeun 36.5200 127.7800 0.5 day | 말티재 전망대|马峙岭瞭望台|Maltijae Lookout|マルティ峠展望台 | 굽이 고갯길 전망 | Lookout over a winding pass | 보은군 장안면
yeongdong_grape food yeongdong 36.1700 127.7700 0.5 day | 영동 포도 직판장|永同葡萄直销|Yeongdong Grape Market|永同ブドウ直売所 | 여름 포도 산지 | Summer grape farms | 영동군 일대
yeongdong_ganggwa nature yeongdong 36.2806 127.9093 1 day | 황간 반야사|黄涧般若寺|Banyasa Temple|般若寺 | 강가 절과 호랑이 모양 너덜 | Riverside temple below a tiger-shaped scree | 영동군 상촌면 
okcheon_fishnoodle food okcheon 36.3000 127.5800 1 day lunch | 옥천 생선국수 식당가|沃川鱼汤面|Okcheon Fish-broth Noodles|沃川魚スープ麺 | 민물 생선국수 | Freshwater fish noodle soup | 옥천군 청산면
okcheon_jangnyeong2 nature okcheon 36.3774 127.6366 0.5 day | 장계관광지|长溪观光地|Janggye Resort|長渓観光地 | 대청호 예술 산책 공원 | Lakeside art walk park | 옥천군 안내면 장계리
nonsan_strawberry food nonsan 36.2000 127.1000 0.5 day | 논산 딸기 체험|论山草莓体验|Nonsan Strawberry Picking|論山イチゴ狩り | 겨울·봄 딸기 따기 | Winter–spring strawberry picking | 논산시 일대
nonsan_army palace nonsan 36.1924 127.1814 0.75 day | 백제군사박물관|百济军事博物馆|Baekje Military Museum|百済軍事博物館 | 황산벌 전투 전시 | Exhibits on the Battle of Hwangsanbeol | 논산시 부적면 계백로 1376
seocheon_hansan palace seocheon 36.0797 126.7994 0.75 day | 한산모시관|韩山苎麻馆|Hansan Ramie Museum|韓山苧麻館 | 모시 짜기 전시와 체험 | Ramie weaving exhibits | 서천군 한산면 충절로 1089
seocheon_hongwon food seocheon 36.1500 126.5000 1 day lunch | 홍원항|鸿源港|Hongwon Port|鴻源港 | 주꾸미·전어 먹거리 항구 | Port for webfoot octopus and gizzard shad | 서천군 서면 도둔리
yesan_marketsquare food yesan 36.6810 126.8460 1 day dinner | 예산시장 장터광장|礼山市场广场|Yesan Market Square|礼山市場広場 | 시장 안 먹거리 광장 | Food court plaza inside the market | 예산군 예산읍
yesan_apple food yesan 36.7000 126.8200 0.5 day | 예산 사과 농장|礼山苹果农场|Yesan Apple Orchards|礼山リンゴ農園 | 가을 사과 따기 | Autumn apple picking | 예산군 일대
dangjin_sapgyo_food food dangjin 36.8900 126.8200 1 day dinner | 삽교호 조개구이촌|插桥湖烤贝村|Sapgyoho Grilled Clam Village|挿橋湖焼き貝村 | 조개구이 식당가 | Grilled clam restaurants | 당진시 신평면 운정리
dangjin_myeoncheon palace dangjin 36.8200 126.6600 0.75 day | 면천읍성|沔川邑城|Myeoncheon Eupseong|沔川邑城 | 복원 중인 옛 읍성과 골목 | Old walled town and lanes | 당진시 면천면 성상리
hongseong_daeha food hongseong 36.5392 126.4693 1 day dinner | 남당항 대하·새조개 축제장|南塘港大虾节|Namdang Prawn & Cockle Festival|南塘港大エビ祭り | 가을 대하·겨울 새조개 | Autumn prawns, winter cockles | 홍성군 서부면 남당리
hongseong_hanu food hongseong 36.5019 126.6226 1 day lunch | 광천 토굴새우젓 시장|广川土窟虾酱市场|Gwangcheon Salted Shrimp Market|広川土窟エビの塩辛市場 | 토굴 숙성 새우젓 | Cave-aged salted shrimp | 홍성군 광천읍
wanju_hwasan fun wanju 35.8900 127.1500 1 day | 완주 로컬푸드 직매장|完州本地食品直销|Wanju Local Food Market|完州ローカルフード直売所 | 지역 농산물 직매장 | Local farm produce market | 완주군 용진읍
wanju_dongsang nature wanju 36.0300 127.3000 1 day | 동상저수지·곶감마을|东上水库|Dongsang Reservoir|東上貯水池 | 산골 호수와 곶감 마을 | Mountain lake and dried-persimmon village | 완주군 동상면
jeongeup_ssanghwa food jeongeup 35.5700 126.8550 0.5 day | 정읍 쌍화차 거리|井邑双和茶街|Jeongeup Ssanghwa Tea Street|井邑双和茶通り | 한방 쌍화차 찻집 거리 | Street of herbal ssanghwa tea houses | 정읍시 장명동
jeongeup_cablecar fun jeongeup 35.4880 126.8930 1 day | 내장산 케이블카|内藏山缆车|Naejangsan Cable Car|内蔵山ケーブルカー | 단풍 능선 전망 케이블카 | Cable car with autumn ridge views | 정읍시 내장산로
gimje_horizon nature gimje 35.7900 126.8700 0.5 eve | 지평선 들녘|地平线平原|Horizon Plains|地平線の平野 | 지평선이 보이는 들판 · 노을 | Plains where the horizon shows, sunset | 김제시 부량면
gimje_gwisinsa palace gimje 35.7453 127.0470 0.5 day | 귀신사|归信寺|Gwisinsa Temple|帰信寺 | 모악산 자락 작은 옛 절 | Small old temple below Moaksan | 김제시 금산면 청도리
imsil_okjeong2 nature imsil 35.6397 127.1495 0.5 am | 국사봉 전망대|国师峰瞭望台|Guksabong Lookout|国師峰展望台 | 옥정호 물안개 전망 | Lookout over Okjeong Lake mist | 임실군 운암면 
imsil_pizza food imsil 35.5900 127.2500 1 day lunch | 임실 치즈 피자·요리 식당|任实奶酪披萨|Imsil Cheese Pizza Restaurants|任実チーズピザ | 치즈 요리 식당 | Cheese pizza and dishes | 임실군 성수면
sunchang_jang palace sunchang 35.3670 127.1095 0.75 day | 순창 장류박물관|淳昌酱类博物馆|Sunchang Fermented Paste Museum|淳昌醤類博物館 | 고추장·된장 전시 | Exhibits on gochujang and doenjang | 순창군 순창읍 민속마을길 43
sunchang_hoemun nature sunchang 35.3700 127.1500 0.5 eve | 순창 경천 벚꽃길|淳昌樱花路|Sunchang Cherry Road|淳昌桜並木 | 봄 강변 벚꽃길 | Spring riverside cherry road | 순창군 순창읍
yeonggwang_baeksu_food food yeonggwang 35.2700 126.3800 1 day dinner | 백수해안 카페·식당|白岫海岸咖啡|Baeksu Coast Cafés|白岫海岸カフェ | 노을 보는 해안 카페 거리 | Coastal café road at sunset | 영광군 백수읍
yeonggwang_sangsa palace yeonggwang 35.3000 126.5300 0.5 day | 영광 원불교 영산성지|圆佛教灵山圣地|Won Buddhism Yeongsan Holy Site|円仏教霊山聖地 | 원불교 발상지 | Birthplace of Won Buddhism | 영광군 백수읍 길룡리
naju_hongeo food naju 35.0000 126.7100 1 day dinner | 영산포 홍어 거리|荣山浦斑鳐街|Yeongsanpo Skate Street|栄山浦エイ通り | 삭힌 홍어 식당가 | Fermented skate restaurants | 나주시 영산동
naju_dreamy nature naju 35.0054 126.7071 0.5 eve | 나주 영산강 황포돛배|荣山江黄布帆船|Yeongsangang Hwangpo Sailboat|栄山江黄布帆船 | 강 유람 돛배 | River cruise on a sail boat | 나주시 영산동
yeongam_dokcheon food yeongam 34.7500 126.5700 1 day dinner | 독천 갈낙탕 거리|犊川排骨章鱼汤|Dokcheon Galnaktang Street|独川カルナクタン通り | 갈비·낙지탕 식당가 | Rib and octopus soup restaurants | 영암군 학산면 독천리
yeongam_ki palace yeongam 34.8000 126.6900 0.75 day | 영암 기찬랜드|灵岩奇灿乐园|Yeongam Gichan Land|霊岩キチャンランド | 월출산 아래 물놀이·가야금 공원 | Water play and gayageum park below Wolchulsan | 영암군 영암읍 기찬랜드로
jangheung_sumunpo food jangheung 34.5850 126.9891 1 day lunch | 수문항 키조개 거리|水门港江珧街|Sumun Port Pen Shell Street|水門港タイラギ通り | 키조개 식당가 | Pen shell restaurants | 장흥군 안양면 수문리
jangheung_literature palace jangheung 34.6000 126.9300 0.5 day | 천관문학관|天冠文学馆|Cheongwan Literature Museum|天冠文学館 | 장흥 문인 문학관 | Museum of Jangheung writers | 장흥군 관산읍
goheung_nokdong food goheung 34.5257 127.1350 1 day dinner | 녹동항 해산물 거리|鹿洞港海鲜街|Nokdong Port Seafood Street|鹿洞港海鮮通り | 장어·회 식당가 | Eel and raw fish restaurants | 고흥군 도양읍 봉암리
goheung_bridge nature goheung 34.5249 127.1230 0.5 eve | 소록대교|小鹿大桥|Sorok Bridge|小鹿大橋 | 소록도를 잇는 다리 야경 | Bridge to Sorokdo at night | 고흥군 도양읍
gwangyang_bulgogi2 food gwangyang 35.0713 127.7329 0.5 day | 광양 매실 체험|光阳梅子体验|Gwangyang Plum Products|光陽梅体験 | 매실 장아찌·청 판매 | Plum syrup and pickles | 광양시 다압면
gwangyang_lighthouse2 palace gwangyang 34.9769 127.5806 0.75 day | 광양 장도전시관|光阳刀博物馆|Gwangyang Jangdo Museum|光陽粧刀博物館 | 전통 장도 전시 | Traditional ornamental knife museum | 광양시 광양읍
hwasun_oriental palace hwasun 35.0829 126.9847 0.5 day | 화순 만연사|和顺万渊寺|Manyeonsa Temple|万淵寺 | 겨울 눈꽃 배롱나무 절 | Temple known for snowy crape myrtles | 화순군 화순읍 만연사길 
hwasun_market2 food hwasun 35.0620 126.9850 1 day dinner | 화순 흑염소 식당가|和顺黑山羊|Hwasun Black Goat Restaurants|和順黒ヤギ料理 | 흑염소 요리 | Black goat dishes | 화순군 화순읍
cheorwon_ice fun cheorwon 38.1908 127.2858 1 day | 한탄강 물윗길|汉滩江水上路|Hantangang Water Trail|漢灘江水上の道 | 겨울 강 위 부교 트레킹 | Winter floating-bridge trek on the river | 철원군 갈말읍 
cheorwon_samburyeon nature cheorwon 38.1403 127.3269 0.5 day | 삼부연폭포|三釜渊瀑布|Sambuyeon Falls|三釜淵滝 | 세 번 꺾여 떨어지는 폭포 | Waterfall falling in three steps | 철원군 갈말읍 신철원리
hwacheon_dumulmeori nature hwacheon 38.0945 127.6921 0.75 day | 화천 붕어섬|华川鲫鱼岛|Bungeoseom Island|華川フナ島 | 강 위 섬 공원 | River island park | 화천군 화천읍
hwacheon_yonghwa palace hwacheon 38.1200 127.6800 0.75 day | 이외수 문학관 (감성마을)|李外秀文学馆|Lee Oisoo Literature Hall|李外秀文学館 | 숲속 작가 문학관 | Novelist's literature hall in the forest | 화천군 상서면 
taebaek_gujamun nature taebaek 37.0931 129.0423 1 day | 구문소|求门沼|Gumunso|求門沼 | 강이 바위를 뚫은 동굴 지형 | River tunnel carved through rock | 태백시 동점동
taebaek_ski fun taebaek 37.1735 128.9383 2 day | 오투리조트|O2度假村|O2 Resort|O2リゾート | 고원 스키장 리조트 | Highland ski resort | 태백시 서학로 861
sacheon_coffee food sacheon 34.9246 128.0739 0.5 day | 삼천포 노산공원|三千浦鲁山公园|Nosan Park|三千浦魯山公園 | 바다 언덕 공원·박재삼문학관 | Seaside hill park and literature hall | 사천시 서금동
sacheon_sillan_food food sacheon 34.9700 128.0500 1 day dinner | 실안 해안 카페·장어 식당|实安海岸咖啡|Sillan Coast Cafés & Eel|実安海岸カフェ | 노을 카페와 장어구이 | Sunset cafés and grilled eel | 사천시 실안동
changnyeong_market2 food changnyeong 35.4400 128.6100 1 day dinner | 부곡 온천 식당가|釜谷温泉美食街|Bugok Hot Spring Restaurants|釜谷温泉食堂街 | 온천 마을 먹거리 | Food in the hot spring village | 창녕군 부곡면
changnyeong_gwanryong palace changnyeong 35.5319 128.5492 0.75 day | 관룡사 용선대|观龙寺龙船台|Gwallyongsa Yongseondae|観龍寺龍船台 | 바위 위 석불 전망 | Stone Buddha on a rocky lookout | 창녕군 창녕읍 옥천리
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
sp_z1 | P sp_nijo food 43.0582 141.3585 0.75 | 니조 시장|二条市场|Nijo Market|二条市場 | 해산물 덮밥 아침 시장 | Morning market for seafood rice bowls | Nijo Market Sapporo
sp_z1 | P sp_tanuki shop 43.0570 141.3506 1 | 다누키코지 상점가|狸小路商店街|Tanukikoji Shopping Street|狸小路商店街 | 지붕 덮인 긴 상점가 | Long covered shopping arcade | Tanukikoji Shopping Street
sp_z1 | P sp_beer palace 43.0714 141.3690 1 | 삿포로 맥주 박물관|札幌啤酒博物馆|Sapporo Beer Museum|サッポロビール博物館 | 붉은 벽돌 맥주 역사관 · 시음 | Red-brick beer museum with tastings | Sapporo Beer Museum
sp_z1 | P sp_jogai food 43.0700 141.3215 0.75 | 삿포로 장외시장|札幌场外市场|Sapporo Curb Market|札幌場外市場 | 게·해산물 시장 | Market for crab and seafood | Sapporo Curb Market
sp_z1 | P sp_moerenuma nature 43.1220 141.4285 1.5 | 모에레누마 공원|莫埃来沼公园|Moerenuma Park|モエレ沼公園 | 이사무 노구치가 설계한 예술 공원 | Art park designed by Isamu Noguchi | Moerenuma Park
sp_z3 | P sp_sakaimachi shop 43.1911 141.0068 1 | 오타루 사카이마치 거리|小樽堺町通|Sakaimachi Street, Otaru|堺町通り | 유리 공방·디저트 거리 | Street of glass shops and sweets | Sakaimachi Street Otaru
ok_z1 | P ok_makishi food 26.2145 127.6883 0.75 | 마키시 공설시장|牧志公设市场|Makishi Public Market|第一牧志公設市場 | 1층에서 산 해산물을 2층에서 조리 | Buy seafood downstairs, cooked upstairs | Makishi Public Market
ok_z1 | P ok_tsuboya shop 26.2132 127.6914 0.75 | 쓰보야 야치문 거리|壶屋陶器街|Tsuboya Pottery Street|壺屋やちむん通り | 오키나와 도자기 골목 | Lane of Okinawan pottery shops | Tsuboya Yachimun Street
ok_z1 | P ok_naminoue nature 26.2213 127.6722 0.5 | 나미노우에 해변|波上海滩|Naminoue Beach|波の上ビーチ | 시내 해변과 절벽 위 신사 | City beach below a cliff-top shrine | Naminoue Beach
ok_z2 | P ok_ashibinaa shop 26.1589 127.6571 1.5 | 아시비나 아울렛|芦比那奥特莱斯|Okinawa Outlet Mall Ashibinaa|あしびなー | 공항 가까운 아울렛 | Outlet mall near the airport | Okinawa Outlet Mall Ashibinaa
ok_z3 | P ok_bise nature 26.7090 127.8800 1 | 비세 후쿠기 가로수길|备濑福木林道|Bise Fukugi Tree Road|備瀬のフクギ並木 | 바닷가 마을 나무 터널 | Tree tunnels in a seaside village | Bise Fukugi Trees
ok_z3 | P ok_nago food 26.6166 127.9709 0.75 | 나고 파인애플 파크|名护菠萝园|Nago Pineapple Park|ナゴパイナップルパーク | 파인애플 농원과 시식 | Pineapple farm with tastings | Nago Pineapple Park
ng_z3 | P ng_atsuta palace 35.1254 136.9090 1 | 아쓰타 신궁|热田神宫|Atsuta Shrine|熱田神宮 | 숲속 큰 신사 | Large forest shrine | Atsuta Jingu
ng_z1 | P ng_toyota palace 35.1825 136.8765 1.5 | 도요타 산업기술기념관|丰田产业技术纪念馆|Toyota Commemorative Museum|トヨタ産業技術記念館 | 방직기와 자동차 기술 전시 | Looms and car technology exhibits | Toyota Commemorative Museum of Industry and Technology
ng_z1 | P ng_scmaglev palace 35.0489 136.8512 1.5 | 리니어·철도관|磁浮铁道馆|SCMAGLEV and Railway Park|リニア・鉄道館 | 신칸센·자기부상 열차 전시 | Shinkansen and maglev exhibits | SCMAGLEV and Railway Park
ng_z2 | P ng_osu_food food 35.1597 136.8993 1 | 오스 상점가 먹거리|大须美食|Osu Street Food|大須食べ歩き | 데바사키·미소카쓰 길거리 음식 | Chicken wings and miso cutlets | Osu Kannon
ng_z2 | P ng_oasis night 35.1711 136.9097 0.5 | 오아시스 21|绿洲21|Oasis 21|オアシス21 | 유리 지붕 '물의 우주선' 야경 | Glass 'spaceship of water' at night | Oasis 21 Nagoya
ng_z1 | P ng_legoland fun 35.0506 136.8437 3 | 레고랜드 재팬|日本乐高乐园|Legoland Japan|レゴランド・ジャパン | 어린이 레고 테마파크 | Lego theme park for kids | Legoland Japan
hd_z1 | P hd_bay shop 41.7670 140.7199 1 | 하코다테 베이 에어리어|函馆湾区|Hakodate Bay Area|函館ベイエリア | 창고 쇼핑·항구 산책 | Warehouse shops by the harbour | Hakodate Bay Area
hd_z1 | P hd_hachiman palace 41.7638 140.7118 0.5 | 하치만자카|八幡坂|Hachiman-zaka Slope|八幡坂 | 바다로 뻗은 언덕길 전망 | Slope with a straight view to the sea | Hachimanzaka
hd_z1 | P hd_trappist palace 41.7876 140.8226 1 | 트라피스틴 수도원|特拉皮斯修道院|Trappistine Convent|トラピスチヌ修道院 | 붉은 벽돌 수녀원과 정원 | Red-brick convent and gardens | Trappistine Convent Hakodate
hd_z2 | P hd_tower nature 41.7948 140.7540 0.75 | 고료카쿠 타워|五棱郭塔|Goryokaku Tower|五稜郭タワー | 별 모양 요새를 내려다보는 전망대 | Lookout over the star-shaped fort | Goryokaku Tower
hd_z1 | P hd_ramen food 41.7743 140.7262 0.75 | 하코다테 시오라멘|函馆盐味拉面|Hakodate Shio Ramen|函館塩ラーメン | 맑은 소금 라멘 식당가 | Clear salt-broth ramen | Hakodate Station
bp_z2 | P bp_takegawara fun 33.2774 131.5060 1 | 다케가와라 온천|竹瓦温泉|Takegawara Onsen|竹瓦温泉 | 1879년 개업 목조 온천·모래찜 | Wooden bathhouse with sand baths | Takegawara Onsen
bp_z2 | P bp_ropeway nature 33.2815 131.4411 1.5 | 벳푸 로프웨이|别府缆车|Beppu Ropeway|別府ロープウェイ | 쓰루미다케 정상 전망 | Cable car up Mt Tsurumi | Beppu Ropeway
bp_z2 | P bp_marine fun 33.2599 131.5341 1.5 | 우미타마고 수족관|海卵水族馆|Umitamago Aquarium|うみたまご | 바닷가 수족관 | Seaside aquarium | Umitamago Oita
bp_z1 | P bp_jigokumushi food 33.3170 131.4750 1 | 지옥찜 공방 간나와|地狱蒸工房|Jigoku Mushi Kobo Kannawa|地獄蒸し工房鉄輪 | 온천 증기로 직접 쪄 먹는 체험 | Steam your own food over hot springs | Jigoku Mushi Kobo Kannawa
bp_z2 | P bp_takasaki nature 33.2583 131.5328 1.5 | 다카사키야마 자연동물원|高崎山自然动物园|Takasakiyama Monkey Park|高崎山自然動物園 | 야생 원숭이 공원 | Wild monkey park | Takasakiyama Natural Zoological Garden
my_z1 | P my_botchan fun 33.8500 132.7860 0.25 | 봇짱 시계탑|少爷机关钟|Botchan Karakuri Clock|坊っちゃんカラクリ時計 | 정시에 움직이는 시계 | Mechanical clock that moves on the hour | Botchan Karakuri Clock
my_z1 | P my_ishiteji palace 33.8480 132.7964 0.75 | 이시테지|石手寺|Ishite-ji Temple|石手寺 | 시코쿠 순례 51번 절 | Temple 51 of the Shikoku pilgrimage | Ishiteji
my_z2 | P my_ropeway nature 33.8444 132.7699 0.5 | 마쓰야마성 로프웨이|松山城缆车|Matsuyama Castle Ropeway|松山城ロープウェイ | 성으로 오르는 리프트 | Chairlift up to the castle | Matsuyama Castle Ropeway
my_z2 | P my_bansuiso palace 33.8425 132.7682 0.5 | 반스이소|万翠庄|Bansuiso|萬翠荘 | 프랑스풍 옛 별장 | French-style former villa | Bansuiso
my_z1 | P my_tart food 33.8504 132.7851 0.5 | 도고 상점가 먹거리|道后美食|Dogo Street Food|道後食べ歩き | 미캉 주스·도미밥 | Mikan juice and sea-bream rice | Dogo Shotengai
kg_z1 | P kg_tenmonkan_food food 31.5901 130.5546 1 | 덴몬칸 시로쿠마·흑돼지|天文馆白熊刨冰|Tenmonkan Shirokuma & Kurobuta|天文館しろくま | 빙수 시로쿠마와 흑돼지 | Shirokuma shaved ice and black pork | Tenmonkan Kagoshima
kg_z1 | P kg_aquarium fun 31.5960 130.5648 1.5 | 가고시마 수족관|鹿儿岛水族馆|Kagoshima City Aquarium|いおワールドかごしま水族館 | 고래상어가 있는 항구 수족관 | Harbour aquarium with a whale shark | Kagoshima City Aquarium
kg_z1 | P kg_shiroyama_food food 31.5847 130.5435 1 | 가고시마 중앙역 주변 먹거리|鹿儿岛中央站美食|Kagoshima-Chuo Food Streets|鹿児島中央駅グルメ | 역 앞 골목 이자카야 | Izakaya lanes by the station | Kagoshima-Chuo Station
kg_z3 | P kg_yunohira nature 31.5915 130.6300 0.5 | 유노히라 전망소|汤之平展望所|Yunohira Observatory|湯之平展望所 | 사쿠라지마 분화구 가까운 전망 | Lookout closest to Sakurajima's crater | Yunohira Observatory
kg_z2 | P kg_chiran palace 31.3780 130.4470 1.5 | 지란 무가 저택|知览武家屋敷|Chiran Samurai Residences|知覧武家屋敷 | 옛 무사 저택 정원 거리 | Samurai house gardens | Chiran Samurai Residences
sz_z1 | P sz_oden food 34.9720 138.3880 0.75 | 시즈오카 오뎅 거리|静冈关东煮街|Aoba Oden Street|青葉おでん街 | 검은 국물 오뎅 골목 | Lane of black-broth oden stalls | Aoba Oden Street Shizuoka
sz_z3 | P sz_kashi food 35.0197 138.4903 1 | 시미즈 어시장 가시노이치|清水鱼市河岸之市|Kashi no Ichi Fish Market|河岸の市 | 참치 덮밥 어시장 | Fish market for tuna bowls | Kashi no Ichi Shimizu
sz_z1 | P sz_sunpu palace 34.9793 138.3830 1 | 슨푸성 공원|骏府城公园|Sunpu Castle Park|駿府城公園 | 이에야스의 성터 공원 | Castle park of Tokugawa Ieyasu | Sunpu Castle Park
sz_z3 | P sz_maruko nature 34.9600 138.3300 1 | 마루코 녹차밭|丸子茶园|Mariko Tea Fields|丸子の茶畑 | 녹차밭과 찻집 | Tea fields and tea houses | Mariko Shizuoka
tm_z1 | P tm_udon food 34.3400 134.0460 1 | 사누키 우동 가게 거리|赞岐乌冬|Sanuki Udon in Takamatsu|讃岐うどん | 셀프 우동집이 많은 시내 | Self-service udon shops downtown | Takamatsu Sanuki Udon
tm_z1 | P tm_tamamo palace 34.3501 134.0510 0.75 | 다마모 공원 (다카마쓰성)|玉藻公园|Tamamo Park (Takamatsu Castle)|玉藻公園 | 바닷물 해자의 성터 | Castle ruins with a seawater moat | Tamamo Park
tm_z1 | P tm_yashima nature 34.3604 134.1023 1.5 | 야시마|屋岛|Yashima|屋島 | 바다 전망 평평한 산 · 절 | Flat-topped hill with sea views and a temple | Yashima Takamatsu
tm_z1 | P tm_kitahama shop 34.3512 134.0569 0.75 | 기타하마 앨리|北滨巷|Kitahama Alley|北浜alley | 창고를 고친 카페·잡화 | Warehouse cafés and shops | Kitahama Alley
tm_z2 | P tm_chichu palace 34.4499 133.9859 1.5 | 지추 미술관|地中美术馆|Chichu Art Museum|地中美術館 | 땅속에 지은 미술관 · 예약 | Underground art museum; booking needed | Chichu Art Museum
kh_z1 | P kh_ruifeng food 22.6662 120.2994 1 | 루이펑 야시장|瑞丰夜市|Ruifeng Night Market|瑞豊夜市 | 현지인 많은 야시장 | Night market popular with locals | Ruifeng Night Market
kh_z2 | P kh_dream shop 22.5950 120.3070 1.5 | 드림몰|梦时代|Dream Mall|夢時代 | 관람차가 있는 대형 쇼핑몰 | Large mall with a Ferris wheel | Dream Mall Kaohsiung
kh_z1 | P kh_foguang palace 22.7560 120.4430 2 | 불광산 불타기념관|佛光山佛陀纪念馆|Fo Guang Shan Buddha Museum|佛光山仏陀記念館 | 큰 불상과 사원 단지 | Giant Buddha and temple complex | Fo Guang Shan Buddha Museum
kh_z2 | P kh_dome night 22.6314 120.3019 0.25 | 메이리다오 빛의 돔|美丽岛光之穹顶|Dome of Light|光之穹頂 | 지하철역 스테인드글라스 천장 | Stained-glass ceiling in a metro station | Formosa Boulevard Station
kh_z3 | P kh_seafood food 22.6140 120.2690 1 | 치진 해산물 거리|旗津海产街|Cijin Seafood Street|旗津海産街 | 섬 해산물 식당가 | Island seafood street | Cijin Seafood Street
kh_z1 | P kh_shinkuchan shop 22.6228 120.3026 1 | 신굴강 상권|新堀江商圈|Shinkuchan Shopping District|新堀江 | 젊은 쇼핑 거리 | Youth shopping street | Shinkuchan Kaohsiung
tc_z1 | P tc_yizhong food 24.1498 120.6852 1 | 이중가 야시장|一中街|Yizhong Street Night Market|一中街 | 학생가 야시장 | Student-area night market | Yizhong Street Taichung
tc_z1 | P tc_opera palace 24.1629 120.6405 0.75 | 국립타이중가극원|台中国家歌剧院|National Taichung Theater|台中国家歌劇院 | 곡선 동굴 같은 건축 | Curved cave-like architecture | National Taichung Theater
tc_z1 | P tc_fantasy nature 24.1450 120.6631 0.5 | 심계신촌|审计新村|Shen Ji New Village|審計新村 | 옛 관사 골목 공방·카페 | Old quarters turned craft lanes | Shen Ji New Village
tc_z4 | P tc_lavender nature 24.2444 120.8082 1 | 신사 꽃바다|新社花海|Xinshe Flower Sea|新社花海 | 가을 꽃 축제 들판 | Autumn flower fields | Xinshe Taichung
tc_z1 | P tc_sun food 24.1380 120.6830 0.5 | 태양병 거리|太阳饼街|Sun Cake Street|太陽餅 | 타이중 명물 태양병 | Taichung's famous sun cakes | Zihyou Road Taichung
mc_z1 | P mc_rua shop 22.1960 113.5410 0.75 | 육포·에그타르트 골목|手信街|Rua do Cunha & Snack Street|手信街 | 육포·쿠키 기념품 거리 | Jerky and cookie souvenir lanes | Rua da Cunha Macau
mc_z1 | P mc_monte palace 22.1980 113.5420 0.75 | 몬테 요새|大炮台|Monte Fort|モンテの砦 | 성 바울 성당 위 요새 · 박물관 | Fort above St Paul's with a museum | Monte Fort Macau
mc_z4 | P mc_ama palace 22.1861 113.5313 0.5 | 아마 사원|妈阁庙|A-Ma Temple|媽閣廟 | 마카오 이름의 유래가 된 사원 | Temple that gave Macau its name | A-Ma Temple
mc_z2 | P mc_lordstow food 22.1164 113.5513 0.5 | 콜로안 빌리지 에그타르트|路环蛋挞|Coloane Village Egg Tarts|コロアン・エッグタルト | 원조 포르투갈식 에그타르트 | Original Portuguese egg tarts | Coloane Village
mc_z1 | P mc_redmarket food 22.2054 113.5448 0.75 | 마카오 레드마켓|红街市|Red Market|紅街市 | 현지 재래시장 | Local wet market | Red Market Macau
mc_z3 | P mc_cotai_show night 22.1481 113.5714 1 | 코타이 분수·조명 쇼|路氹灯光秀|Cotai Light & Fountain Shows|コタイ・ショー | 리조트 분수 쇼 | Resort fountain shows | Wynn Palace
sh_z1 | P sh_xintiandi shop 31.2219 121.4704 1 | 신톈디|新天地|Xintiandi|新天地 | 석고문 골목 쇼핑·식당가 | Shikumen lanes of shops and restaurants | Xintiandi Shanghai
sh_z1 | P sh_tianzifang shop 31.2103 121.4641 1 | 톈쯔팡|田子坊|Tianzifang|田子坊 | 좁은 골목 공방·카페 | Narrow lanes of craft shops and cafés | Tianzifang
sh_z2 | P sh_tower nature 31.2356 121.5013 1 | 상하이 타워 전망대|上海中心大厦观光厅|Shanghai Tower Observation Deck|上海タワー | 중국 최고층 전망대 | China's tallest observation deck | Shanghai Tower
sh_z3 | P sh_xiaolongbao food 31.2270 121.4920 0.75 | 위위안 소룡포 거리|豫园小笼包|Yuyuan Xiaolongbao|豫園の小籠包 | 소룡포 먹거리 | Soup dumplings near Yu Garden | Yuyuan Bazaar
sh_z1 | P sh_frenchcon nature 31.2080 121.4346 1.5 | 우캉루 (옛 프랑스 조계)|武康路|Wukang Road (Former French Concession)|武康路 | 플라타너스 옛 양관 거리 | Plane-tree street of old villas | Wukang Road
sh_z1 | P sh_museum palace 31.2302 121.4710 1.5 | 상하이 박물관|上海博物馆|Shanghai Museum|上海博物館 | 중국 고대 미술 박물관 | Museum of ancient Chinese art | Shanghai Museum
dn_z1 | P dn_conmarket food 16.0681 108.2145 1 | 꼰 시장|昆市场|Con Market|コン市場 | 현지 먹거리 시장 | Local food market | Con Market Da Nang
dn_z1 | P dn_church palace 16.0667 108.2231 0.25 | 다낭 대성당 (핑크 성당)|岘港大教堂|Da Nang Cathedral|ダナン大聖堂 | 분홍색 성당 | Pink cathedral | Da Nang Cathedral
dn_z1 | P dn_sontra nature 16.1003 108.2779 1.5 | 선짜 반도·영응사|山茶半岛灵应寺|Son Tra Peninsula & Linh Ung Pagoda|ソンチャー半島 | 바다를 보는 큰 관음상 | Giant Lady Buddha facing the sea | Linh Ung Pagoda Son Tra
dn_z1 | P dn_nightmarket night 16.0607 108.2315 1 | 선짜 야시장|山茶夜市|Son Tra Night Market|ソンチャー夜市 | 용다리 옆 야시장 | Night market by the Dragon Bridge | Son Tra Night Market
dn_z4 | P dn_anbang nature 15.9130 108.3420 1 | 안방 해변|安邦海滩|An Bang Beach|アンバンビーチ | 호이안 근처 조용한 해변 | Quiet beach near Hoi An | An Bang Beach
dn_z4 | P dn_hoianmarket food 15.8768 108.3313 0.75 | 호이안 시장|会安市场|Hoi An Market|ホイアン市場 | 까오러우·반미 먹거리 | Cao lau and banh mi | Hoi An Market
nt_z1 | P nt_damarket food 12.2553 109.1917 1 | 담 시장|坝市场|Dam Market|ダム市場 | 해산물·건어물 시장 | Seafood and dried-fish market | Dam Market Nha Trang
nt_z1 | P nt_longson palace 12.2510 109.1810 0.75 | 롱선사|龙山寺|Long Son Pagoda|ロンソン寺 | 언덕 위 흰 좌불상 | Hilltop white seated Buddha | Long Son Pagoda
nt_z1 | P nt_cathedral palace 12.2467 109.1881 0.25 | 나트랑 대성당|芽庄大教堂|Nha Trang Cathedral|ニャチャン大聖堂 | 돌로 지은 고딕 성당 | Stone Gothic cathedral | Nha Trang Cathedral
nt_z1 | P nt_seafood food 12.2277 109.1998 1 | 나트랑 해산물 거리|芽庄海鲜街|Nha Trang Seafood Streets|ニャチャン海鮮 | 해변 해산물 식당가 | Beachside seafood restaurants | Tran Phu Nha Trang
nt_z1 | P nt_hon_chong nature 12.2728 109.2066 0.5 | 혼쫑곶|鸿冲岬|Hon Chong Promontory|ホンチョン岬 | 바닷가 바위 곶 | Rocky seaside headland | Hon Chong Nha Trang
hn_z1 | P hn_dongxuan food 21.0383 105.8497 1 | 동쑤언 시장|同春市场|Dong Xuan Market|ドンスアン市場 | 구시가지 큰 시장 | Big market in the Old Quarter | Dong Xuan Market
hn_z1 | P hn_trainstreet night 21.0296 105.8433 0.5 | 하노이 기찻길 마을|河内火车街|Hanoi Train Street|ハノイ・トレインストリート | 집 사이를 지나는 철길 · 운행 시간 확인 | Rail line between houses; check access | Hanoi Train Street
hn_z1 | P hn_pho food 21.0330 105.8500 0.75 | 구시가지 쌀국수·분짜|河粉烤肉米线|Old Quarter Pho & Bun Cha|旧市街フォー | 쌀국수·분짜 골목 | Pho and bun cha lanes | Hanoi Old Quarter
hn_z2 | P hn_westlake nature 21.0479 105.8368 1 | 서호·쩐꾸옥 사원|西湖镇国寺|West Lake & Tran Quoc Pagoda|西湖・鎮国寺 | 호수 위 오래된 탑 | Old pagoda on the lake | Tran Quoc Pagoda
hn_z1 | P hn_waterpuppet fun 21.0317 105.8535 1 | 탕롱 수상인형극|升龙水上木偶剧院|Thang Long Water Puppet Theatre|タンロン水上人形劇場 | 물 위 전통 인형극 | Traditional water puppet show | Thang Long Water Puppet Theatre
hn_z1 | P hn_hoalo palace 21.0254 105.8465 0.75 | 호아로 수용소|火炉监狱|Hoa Lo Prison|ホアロー収容所 | 옛 감옥 박물관 | Former prison museum | Hoa Lo Prison
hc_z1 | P hc_notredame palace 10.7797 106.6990 0.25 | 사이공 노트르담 성당|西贡圣母大教堂|Saigon Notre-Dame Cathedral|サイゴン大聖堂 | 붉은 벽돌 성당 · 보수 공사 확인 | Red-brick cathedral; check renovation | Notre Dame Cathedral Saigon
hc_z1 | P hc_warmuseum palace 10.7794 106.6923 1.5 | 전쟁 증적 박물관|战争遗迹博物馆|War Remnants Museum|戦争証跡博物館 | 베트남 전쟁 박물관 | Vietnam War museum | War Remnants Museum
hc_z1 | P hc_bookstreet shop 10.7810 106.6990 0.5 | 사이공 책 거리|西贡书街|Nguyen Van Binh Book Street|書籍通り | 서점·카페 거리 | Bookshop and café street | Nguyen Van Binh Book Street
hc_z1 | P hc_landmark nature 10.7950 106.7220 1 | 랜드마크 81 전망대|地标81|Landmark 81 SkyView|ランドマーク81 | 베트남 최고층 전망대 | Vietnam's tallest observation deck | Landmark 81
hc_z1 | P hc_streetfood food 10.7644 106.7011 1 | 호찌민 길거리 음식 (4군·5군)|胡志明街头小吃|Saigon Street Food|サイゴン屋台 | 반미·껌땀·해산물 노점 | Banh mi, broken rice and seafood stalls | Vinh Khanh Street
hc_z1 | P hc_cholon palace 10.7734 106.6889 1 | 쩌런 (차이나타운)·티엔허우 사원|堤岸天后宫|Cholon & Thien Hau Temple|チョロン・天后宮 | 화교 사원과 시장 | Chinese temple and markets | Thien Hau Temple Ho Chi Minh
pq_z1 | P pq_seafood food 10.2160 103.9600 1 | 즈엉동 해산물 거리|阳东海鲜|Duong Dong Seafood|ズオンドン海鮮 | 해산물 식당가 | Seafood restaurants | Duong Dong
pq_z2 | P pq_fish food 10.0448 104.0169 0.5 | 피시소스 공장|鱼露厂|Phu Quoc Fish Sauce Factory|魚醤工場 | 느억맘 숙성 통 견학 | Fish sauce barrel houses | Phu Quoc fish sauce factory
pq_z2 | P pq_prison palace 10.0432 104.0190 1 | 푸꾸옥 감옥|富国监狱|Phu Quoc Prison|フーコック刑務所 | 옛 수용소 박물관 | Former prison museum | Phu Quoc Prison
pq_z2 | P pq_kissbridge night 10.0283 104.0042 0.75 | 키스 브리지 (선셋타운)|亲吻桥|Kiss Bridge|キスブリッジ | 노을 명소 다리 | Sunset bridge | Kiss Bridge Phu Quoc
pq_z1 | P pq_dinhcau palace 10.2172 103.9564 0.25 | 딘 꺼우 바위 사원|丁桥庙|Dinh Cau Rock Temple|ディンカウ | 바위 위 등대 사원 | Rock-top lighthouse temple | Dinh Cau Phu Quoc
cm_z1 | P cm_warorot food 18.7902 99.0005 1 | 와로롯 시장|瓦洛洛市场|Warorot Market|ワロロット市場 | 현지 시장·간식 | Local market and snacks | Warorot Market
cm_z1 | P cm_nightbazaar night 18.7844 99.0004 1.5 | 치앙마이 나이트 바자|清迈夜市|Chiang Mai Night Bazaar|チェンマイナイトバザール | 매일 밤 열리는 시장 | Nightly market | Chiang Mai Night Bazaar
cm_z1 | P cm_khaosoi food 18.7881 98.9872 0.75 | 카오소이 먹거리|咖喱面|Khao Soi in Chiang Mai|カオソーイ | 북부식 카레 국수 | Northern curry noodle soup | Chiang Mai Old City
cm_z1 | P cm_tha_phae palace 18.7878 98.9933 0.25 | 타페 게이트|塔佩门|Tha Phae Gate|ターペー門 | 옛 성문 광장 | Old city gate square | Tha Phae Gate
cm_z3 | P cm_bhubing palace 18.8051 98.9011 1 | 푸핑 궁전|普平宫|Bhubing Palace|プーピン宮殿 | 왕실 여름 궁전 정원 | Royal winter palace gardens | Bhuping Palace
cm_z2 | P cm_onenimman shop 18.8001 98.9681 1 | 원 님만|One Nimman|One Nimman|ワンニマン | 쇼핑·식당 단지 | Shopping and dining complex | One Nimman
cm_z1 | P cm_elephant fun 19.2147 98.8616 4 | 코끼리 보호 공원 (자연 친화형)|大象保护营|Ethical Elephant Sanctuary|象の保護施設 | 타지 않는 코끼리 관찰 | Observe elephants without riding | Elephant Nature Park
cb_z2 | P cb_larsian food 10.3070 123.8930 1 | 라르시안 바비큐 거리|拉西安烧烤|Larsian sa Fuente|ラルシアン | 꼬치구이 야외 식당가 | Open-air grilled skewer stalls | Larsian Cebu
cb_z2 | P cb_carbon food 10.2914 123.8990 0.75 | 카본 시장|碳市场|Carbon Market|カーボン市場 | 세부 최대 재래시장 | Cebu's largest public market | Carbon Market Cebu
cb_z2 | P cb_lechon food 10.3100 123.8920 0.75 | 세부 레촌|宿务烤乳猪|Cebu Lechon|セブのレチョン | 통돼지 구이 명물 | Famous roast pig | Cebu City
cb_z1 | P cb_shrine palace 10.3110 124.0151 0.5 | 막탄 라푸라푸 기념비|拉普拉普纪念碑|Mactan Shrine (Lapu-Lapu)|マクタン・シュライン | 라푸라푸 동상 공원 | Lapu-Lapu monument park | Mactan Shrine
cb_z3 | P cb_oslob nature 9.5204 123.4335 3 | 오슬롭|奥斯洛布|Oslob|オスロブ | 고래상어 관찰 마을 · 윤리 논란 확인 | Whale shark watching village; consider ethics | Oslob Cebu
bh_z1 | P bh_virgin nature 9.5583 123.7225 2 | 버진 아일랜드 (모래톱)|处女岛|Virgin Island sandbar|バージンアイランド | 썰물 모래톱 · 호핑 코스 | Sandbar on hopping tours | Virgin Island Bohol
bh_z2 | P bh_baclayon palace 9.6230 123.9125 0.5 | 바클라욘 성당|巴克拉永教堂|Baclayon Church|バクラヨン教会 | 오래된 산호석 성당 | Old coral-stone church | Baclayon Church
bh_z3 | P bh_manmade nature 9.8400 124.0400 0.5 | 빌라르 맨메이드 숲|人造森林|Bilar Man-made Forest|人工林 | 마호가니 나무 터널 길 | Mahogany tree tunnel road | Bilar Man-Made Forest
bh_z1 | P bh_alona_food food 9.5484 123.7734 1 | 알로나 해변 식당가|阿罗纳海滩餐厅|Alona Beach Restaurants|アロナビーチ | 해변 해산물·바 | Beachfront seafood and bars | Alona Beach Panglao
bh_z1 | P bh_hinagdanan nature 9.6255 123.8009 0.5 | 히나그다난 동굴|希纳格达南洞|Hinagdanan Cave|ヒナグダナン洞窟 | 지하 호수 동굴 | Cave with an underground lagoon | Hinagdanan Cave
kl_z1 | P kl_klccpark nature 3.1556 101.7148 0.75 | KLCC 공원|KLCC公园|KLCC Park|KLCC公園 | 트윈타워 앞 분수 공원 | Fountain park below the towers | KLCC Park
kl_z1 | P kl_suria shop 3.1574 101.7124 1.5 | 수리아 KLCC|阳光广场|Suria KLCC|スリアKLCC | 트윈타워 아래 쇼핑몰 | Mall beneath the towers | Suria KLCC
kl_z2 | P kl_pavilion shop 3.1492 101.7130 1.5 | 파빌리온 KL|柏威年|Pavilion Kuala Lumpur|パビリオンKL | 대형 쇼핑몰 | Large shopping mall | Pavilion Kuala Lumpur
kl_z3 | P kl_central shop 3.1446 101.6955 1 | 센트럴 마켓|中央艺术坊|Central Market|セントラルマーケット | 공예품 시장 | Craft market | Central Market Kuala Lumpur
kl_z3 | P kl_mosque palace 3.1494 101.6965 0.75 | 마스지드 자멕|占美清真寺|Masjid Jamek|マスジッド・ジャメ | 두 강이 만나는 모스크 | Mosque at the river confluence | Masjid Jamek
kl_z1 | P kl_kltower nature 3.1529 101.7038 1 | KL 타워|吉隆坡塔|KL Tower|KLタワー | 도시 전망 타워 | City observation tower | KL Tower
kl_z4 | P kl_putrajaya palace 2.9361 101.6887 2 | 푸트라자야 핑크 모스크|布城粉红清真寺|Putra Mosque, Putrajaya|プトラモスク | 호숫가 분홍 모스크 | Pink mosque by the lake | Putra Mosque
kk_z1 | P kk_gaya food 5.9853 116.0779 1 | 가야 스트리트 선데이 마켓|加雅街星期天市集|Gaya Street Sunday Market|ガヤストリート | 일요일 아침 거리 시장 | Sunday morning street market | Gaya Street Kota Kinabalu
kk_z1 | P kk_mosque palace 5.9958 116.1077 0.5 | 사바 주립 모스크 (물 위 모스크)|城市清真寺|Kota Kinabalu City Mosque|コタキナバル市立モスク | 호수 위에 떠 있는 듯한 모스크 | Mosque that seems to float on a lake | Kota Kinabalu City Mosque
kk_z1 | P kk_signal nature 5.9856 116.0791 0.5 | 시그널 힐 전망대|信号山|Signal Hill Observatory|シグナルヒル | 시내와 섬 전망 | View over town and islands | Signal Hill Observatory Kota Kinabalu
kk_z1 | P kk_imago shop 5.9709 116.0664 1.5 | 이마고 쇼핑몰|IMAGO购物中心|Imago Shopping Mall|イマゴモール | 대형 쇼핑몰 | Large shopping mall | Imago Shopping Mall
kk_z1 | P kk_seafood food 5.9810 116.0730 1 | 필리피노 마켓 해산물|菲律宾市场海鲜|Filipino Market Seafood|フィリピーノマーケット | 해변 해산물 바비큐 | Seaside seafood barbecue | Filipino Market Kota Kinabalu
gm_z1 | P gm_gpo shop 13.4895 144.7817 1.5 | 괌 프리미어 아울렛|关岛奥特莱斯|Guam Premier Outlets|グアム・プレミア・アウトレット | 아울렛 쇼핑몰 | Outlet mall | Guam Premier Outlets
gm_z1 | P gm_micronesia shop 13.5204 144.8175 1.5 | 마이크로네시아 몰|密克罗尼西亚购物中心|Micronesia Mall|マイクロネシアモール | 괌 최대 쇼핑몰 | Guam's largest mall | Micronesia Mall
gm_z1 | P gm_ypao nature 13.5042 144.7893 1 | 이파오 비치 공원|伊帕奥海滩|Ypao Beach Park|イパオビーチ | 스노클링 해변 공원 | Snorkelling beach park | Ypao Beach
gm_z3 | P gm_plaza palace 13.4738 144.7515 0.5 | 스페인 광장·아가나 대성당|西班牙广场|Plaza de España & Cathedral|スペイン広場 | 스페인 시대 광장 | Spanish-era plaza | Plaza de Espana Hagatna
gm_z1 | P gm_fishmarket fun 13.4691 144.7050 0.75 | 괌 피시 아이 해양공원|鱼眼海洋公园|Fish Eye Marine Park|フィッシュアイ | 바다 속 전망대 | Underwater observatory | Fish Eye Marine Park Guam
sn_z1 | P sn_garapan_market food 15.2095 145.7216 1 | 가라판 스트리트 마켓|加拉班街市|Garapan Street Market|ガラパン・ストリートマーケット | 목요일 저녁 먹거리 장터 | Thursday evening food market | Garapan Street Market
sn_z1 | P sn_dfs shop 15.2102 145.7181 1 | 가라판 쇼핑 거리|加拉班购物|Garapan Shopping|ガラパン | 면세점·기념품 | Duty free and souvenirs | DFS Galleria Saipan
sn_z3 | P sn_grotto nature 15.2604 145.8237 1.5 | 그로토|蓝洞|The Grotto|グロット | 다이빙 명소 바다 동굴 | Sea cave famous for diving | The Grotto Saipan
bl_z1 | P bl_palace palace -8.5070 115.2627 0.5 | 우붓 왕궁|乌布王宫|Ubud Palace|ウブド王宮 | 저녁 전통 무용 공연 | Evening traditional dance shows | Ubud Palace
bl_z1 | P bl_campuhan nature -8.5035 115.2548 1 | 짬뿌한 능선 산책로|坎普汉山脊步道|Campuhan Ridge Walk|チャンプアン・リッジウォーク | 언덕 능선 산책 | Easy ridge walk | Campuhan Ridge Walk
bl_z2 | P bl_tanahlot palace -8.6212 115.0869 1 | 따나롯 사원|海神庙|Tanah Lot Temple|タナロット寺院 | 바다 바위 위 사원 · 노을 | Sea-rock temple at sunset | Tanah Lot
bl_z2 | P bl_jimbaran_food food -8.7834 115.1594 1.5 | 짐바란 해산물 바비큐|金巴兰海鲜|Jimbaran Seafood|ジンバラン・シーフード | 해변 노을 해산물 | Beach seafood at sunset | Jimbaran Bay
bl_z3 | P bl_kuta nature -8.7182 115.1688 1 | 꾸따 해변|库塔海滩|Kuta Beach|クタビーチ | 서핑 해변 | Surf beach | Kuta Beach
bl_z1 | P bl_tirta palace -8.4144 115.3160 1 | 띠르따 엠풀 사원|圣泉寺|Tirta Empul|ティルタ・エンプル | 성스러운 샘물 사원 | Holy spring water temple | Tirta Empul
qd_z1 | P qd_taidong food 36.0870 120.3570 1 | 타이둥 보행가 야시장|台东步行街|Taidong Pedestrian Street|台東歩行街 | 야시장·먹거리 거리 | Night market food street | Taidong Pedestrian Street Qingdao
qd_z2 | P qd_beerstreet food 36.0787 120.3424 1 | 칭다오 맥주 거리|青岛啤酒街|Qingdao Beer Street|青島ビール街 | 생맥주 식당가 | Draught beer restaurants | Qingdao Beer Street
qd_z1 | P qd_xinhaoshan nature 36.0663 120.3264 0.75 | 신호산 공원|信号山公园|Signal Hill Park|信号山公園 | 붉은 지붕 옛 시가 전망 | Views over red-roofed old town | Signal Hill Park Qingdao
qd_z3 | P qd_olympic nature 36.0571 120.3938 0.75 | 칭다오 올림픽 요트센터|奥帆中心|Olympic Sailing Center|オリンピックセーリングセンター | 요트 항구 야경 | Yacht harbour at night | Qingdao Olympic Sailing Center
qd_z1 | P qd_badaguan2 palace 36.0620 120.3500 0.5 | 독일 총독부 구관|德国总督楼|Former German Governor's Residence|ドイツ総督楼 | 독일식 옛 관저 | German-era residence | Former Qingdao German Governor's Residence
pk_z2 | P pk_sunday food 7.8840 98.3870 1 | 푸켓 올드타운 일요 야시장|普吉老城周日夜市|Phuket Sunday Walking Street|日曜ナイトマーケット | 탈랑 거리 일요 시장 | Sunday market on Thalang Road | Phuket Walking Street Thalang Road
pk_z2 | P pk_chalong palace 7.8463 98.3375 0.75 | 왓 찰롱|查龙寺|Wat Chalong|ワット・チャロン | 푸켓 대표 사원 | Phuket's main temple | Wat Chalong
pk_z1 | P pk_bangla night 7.8932 98.2981 1 | 방라 로드|邦拉路|Bangla Road|バングラ通り | 빠통 밤거리 | Patong nightlife street | Bangla Road Patong
pk_z1 | P pk_jungceylon shop 7.8911 98.2998 1.5 | 정실론 쇼핑몰|江西冷|Jungceylon|ジャンセイロン | 빠통 쇼핑몰 | Patong shopping mall | Jungceylon
pk_z1 | P pk_kata nature 7.8190 98.2985 1 | 카따 비치|卡塔海滩|Kata Beach|カタビーチ | 서핑·해수욕 해변 | Surf and swimming beach | Kata Beach
pk_z2 | P pk_chillva night 7.9073 98.3735 1 | 칠바 마켓|Chillva夜市|Chillva Market|チルバマーケット | 컨테이너 야시장 | Container night market | Chillva Market Phuket
nk_z2 | P nk_champon food 32.7415 129.8753 0.75 | 나가사키 짬뽕·사라우동|长崎什锦面|Nagasaki Champon|長崎ちゃんぽん | 중화가 짬뽕 | Champon noodles in Chinatown | Nagasaki Shinchi Chinatown
nk_z2 | P nk_meganebashi palace 32.7471 129.8785 0.25 | 메가네바시|眼镜桥|Meganebashi Bridge|眼鏡橋 | 물에 비치면 안경 모양 돌다리 | Stone bridge that looks like spectacles | Meganebashi
nk_z2 | P nk_dejima_wharf food 32.7436 129.8706 1 | 데지마 워프|出岛码头|Dejima Wharf|出島ワーフ | 항구 식당가 | Harbourside dining | Dejima Wharf
nk_z1 | P nk_oranda palace 32.7383 129.8732 0.5 | 오란다자카|荷兰坂|Dutch Slope|オランダ坂 | 서양식 집이 있는 돌길 | Stone slope with Western houses | Oranda-zaka
nk_z4 | P nk_museum palace 32.7728 129.8644 1 | 나가사키 원폭자료관|长崎原爆资料馆|Nagasaki Atomic Bomb Museum|長崎原爆資料館 | 원폭 피해 기록 | Atomic bomb records | Nagasaki Atomic Bomb Museum
hs_z2 | P hs_okonomi food 34.3913 132.4619 1 | 히로시마 오코노미야키|广岛什锦烧|Hiroshima Okonomiyaki|広島お好み焼き | 면이 들어간 히로시마식 | Layered style with noodles | Okonomimura
hs_z1 | P hs_dome palace 34.3960 132.4541 0.5 | 원폭 돔|原爆圆顶屋|Atomic Bomb Dome|原爆ドーム | 유네스코 세계유산 | UNESCO World Heritage | Atomic Bomb Dome
hs_z2 | P hs_hondori shop 34.3930 132.4594 1 | 혼도리 상점가|本通商店街|Hondori Shopping Street|本通商店街 | 지붕 덮인 상점가 | Covered shopping street | Hondori Hiroshima
hs_z3 | P hs_omotesando food 34.2996 132.3220 1 | 미야지마 오모테산도 상점가|宫岛表参道|Miyajima Omotesando|宮島表参道商店街 | 굴구이·모미지만주 | Grilled oysters and maple cakes | Miyajima Omotesando
hs_z2 | P hs_orizuru nature 34.3957 132.4547 0.5 | 오리즈루 타워|折鹤塔|Orizuru Tower|おりづるタワー | 원폭 돔 옆 전망대 | Lookout next to the Dome | Orizuru Tower
kb_z1 | P kb_beef food 34.6939 135.1924 1 | 고베규 식당가 (산노미야)|神户牛肉|Kobe Beef in Sannomiya|神戸牛 | 고베규 철판구이 | Kobe beef teppanyaki | Sannomiya Kobe
kb_z3 | P kb_tower nature 34.6826 135.1867 0.5 | 고베 포트 타워|神户港塔|Kobe Port Tower|神戸ポートタワー | 붉은 항구 타워 | Red harbour tower | Kobe Port Tower
kb_z2 | P kb_nunobiki nature 34.7151 135.1923 1.5 | 누노비키 허브원·로프웨이|布引香草园|Nunobiki Herb Gardens|布引ハーブ園 | 로프웨이로 가는 허브 정원 | Herb gardens by ropeway | Nunobiki Herb Gardens
kb_z1 | P kb_ikuta palace 34.6946 135.1906 0.5 | 이쿠타 신사|生田神社|Ikuta Shrine|生田神社 | 도심 오래된 신사 | Ancient downtown shrine | Ikuta Shrine
kb_z3 | P kb_anpanman fun 34.6784 135.1849 1.5 | 고베 호빵맨 박물관|神户面包超人博物馆|Kobe Anpanman Museum|神戸アンパンマンこどもミュージアム | 어린이 캐릭터 박물관 | Kids' character museum | Kobe Anpanman Children's Museum
br_z1 | P br_talipapa food 11.9592 121.9289 1 | 디탈리파파 시장|D'Talipapa市场|D'Talipapa Market|ディタリパパ | 산 해산물을 골라 요리 | Pick seafood and have it cooked | D'Talipapa Boracay
br_z1 | P br_station1 nature 11.9653 121.9265 1 | 스테이션 1 해변|一号站|Station 1 Beach|ステーション1 | 가장 넓은 모래 구간 | Widest stretch of sand | Station 1 Boracay
br_z1 | P br_willys palace 11.9681 121.9186 0.25 | 윌리스 록|威利岩|Willy's Rock|ウィリーズロック | 바다 위 성모상 바위 | Sea rock with a Virgin Mary statue | Willy's Rock
br_z1 | P br_sunset night 11.9679 121.9200 1 | 화이트 비치 노을 세일링|白沙滩日落帆船|White Beach Sunset Sailing|サンセットセーリング | 파라우 배 노을 투어 | Sunset sail on a paraw | White Beach Boracay
pt_z1 | P pt_terminal21 shop 12.9499 100.8898 1.5 | 터미널 21 파타야|Terminal 21芭提雅|Terminal 21 Pattaya|ターミナル21パタヤ | 공항 테마 쇼핑몰 | Airport-themed mall | Terminal 21 Pattaya
pt_z1 | P pt_floating food 12.8679 100.9048 1.5 | 파타야 수상시장|芭提雅水上市场|Pattaya Floating Market|パタヤ水上マーケット | 배 위 먹거리 시장 | Food on boats | Pattaya Floating Market
pt_z1 | P pt_thepprasit night 12.9084 100.8930 1 | 텝프라싯 야시장|帕拉西夜市|Thepprasit Night Market|テッププラシット夜市 | 주말 야시장 | Weekend night market | Thepprasit Night Market
pt_z3 | P pt_bigbuddha palace 12.9141 100.8687 0.5 | 왓 프라 야이 (빅 붓다 언덕)|大佛山|Big Buddha Hill|ビッグブッダの丘 | 언덕 위 황금 불상 | Golden Buddha on a hill | Wat Phra Yai Pattaya
pt_z1 | P pt_naklua food 12.9734 100.9064 1 | 나끄루아 해산물 시장|那库亚海鲜市场|Naklua Seafood Market|ナクルア海鮮市場 | 현지 해산물 시장 | Local seafood market | Lan Pho Naklua
dl_z1 | P dl_market food 11.9435 108.4372 1 | 달랏 중앙시장|大叻中央市场|Da Lat Central Market|ダラット市場 | 딸기·아티초크 차 | Strawberries and artichoke tea | Da Lat Market
dl_z1 | P dl_station palace 11.9416 108.4544 0.5 | 달랏 기차역|大叻火车站|Da Lat Railway Station|ダラット駅 | 프랑스풍 옛 역 | French-era station | Da Lat Railway Station
dl_z1 | P dl_baokhanh palace 11.9400 108.4300 0.5 | 바오다이 여름 궁전|保大皇宫|Bao Dai Summer Palace|バオダイ夏の宮殿 | 마지막 황제 별장 | Last emperor's villa | Bao Dai Summer Palace
dl_z1 | P dl_flower nature 11.9500 108.4480 1 | 달랏 꽃공원|大叻花园|Da Lat Flower Park|ダラット花公園 | 호숫가 꽃 정원 | Lakeside flower garden | Da Lat Flower Park
dl_z1 | P dl_banhtrang food 11.9415 108.4373 0.5 | 반짱느엉 (달랏 피자)|越式烤米纸|Banh Trang Nuong|バインチャンヌン | 구운 라이스페이퍼 간식 | Grilled rice-paper snack | Da Lat Night Market
ha_z1 | P ha_yumoto_food food 35.2330 139.1050 1 | 하코네유모토 상점가|箱根汤本商店街|Hakone-Yumoto Shopping Street|箱根湯本商店街 | 온천 만주·어묵 먹거리 | Onsen buns and fish cakes | Hakone Yumoto Shopping Street
ha_z2 | P ha_openair palace 35.2443 139.0521 2 | 하코네 조각의 숲 미술관|雕刻之森美术馆|Hakone Open-Air Museum|彫刻の森美術館 | 야외 조각 공원 | Outdoor sculpture park | Hakone Open-Air Museum
ha_z3 | P ha_onshi nature 35.1963 139.0260 1 | 온시하코네 공원|恩赐箱根公园|Onshi-Hakone Park|恩賜箱根公園 | 아시노코와 후지산 전망 | Views of Lake Ashi and Mt Fuji | Onshi Hakone Park
ha_z3 | P ha_sekisho palace 35.1922 139.0264 0.75 | 하코네 세키쇼|箱根关所|Hakone Checkpoint|箱根関所 | 에도 시대 검문소 | Edo-period checkpoint | Hakone Sekisho
ha_z2 | P ha_kuroegg food 35.2434 139.0194 0.5 | 오와쿠다니 검은 달걀|黑蛋|Owakudani Black Eggs|黒たまご | 유황 온천에 삶은 달걀 | Eggs boiled in sulphur springs | Owakudani
nr_z1 | P nr_higashimuki shop 34.6803 135.8290 0.75 | 히가시무키 상점가|东向商店街|Higashimuki Shopping Street|東向商店街 | 역 앞 상점가 | Shopping street by the station | Higashimuki Shopping Street
nr_z3 | P nr_kakinoha food 34.6780 135.8300 0.75 | 나라마치 감잎 초밥|柿叶寿司|Kakinoha Sushi in Naramachi|柿の葉寿司 | 감잎에 싼 초밥 | Sushi wrapped in persimmon leaves | Naramachi
nr_z2 | P nr_nigatsudo palace 34.6893 135.8443 0.5 | 니가쓰도|二月堂|Nigatsu-do Hall|二月堂 | 도시 전망 언덕 법당 | Hillside hall with city views | Nigatsudo
nr_z1 | P nr_yoshikien nature 34.6851 135.8372 0.5 | 요시키엔|吉城园|Yoshikien Garden|吉城園 | 이끼 정원 | Moss garden | Yoshikien Garden
nr_z1 | P nr_mochi food 34.6819 135.8289 0.25 | 나카타니도 떡 (빠른 떡치기)|中谷堂|Nakatanidou Mochi|中谷堂 | 빠른 떡치기로 유명한 쑥떡 | Famous for high-speed mochi pounding | Nakatanidou
kz_z1 | P kz_omicho_food food 36.5719 136.6558 1 | 오미초 해산물 덮밥|近江町海鲜盖饭|Omicho Kaisendon|近江町海鮮丼 | 노도구로·게 덮밥 | Blackthroat and crab bowls | Omicho Market
kz_z3 | P kz_kazue palace 36.5723 136.6636 0.5 | 가즈에마치 차야가이|主计町茶屋街|Kazuemachi Chaya District|主計町茶屋街 | 강변 찻집 거리 | Riverside teahouse lane | Kazuemachi
kz_z2 | P kz_myoryuji palace 36.5554 136.6490 1 | 묘류지 (닌자데라)|妙立寺|Myoryuji (Ninja Temple)|妙立寺 | 숨은 장치가 있는 절 · 예약 | Temple of hidden traps; booking needed | Myoryuji
kz_z3 | P kz_gold shop 36.5726 136.6667 0.5 | 금박 공예 가게|金箔工艺|Gold Leaf Crafts|金箔 | 금박 소프트아이스크림·공예 | Gold-leaf ice cream and crafts | Higashi Chaya Kanazawa
kz_z2 | P kz_nishi palace 36.5580 136.6460 0.5 | 니시 차야가이|西茶屋街|Nishi Chaya District|にし茶屋街 | 조용한 찻집 거리 | Quiet teahouse street | Nishi Chaya
km_z1 | P km_basashi food 32.8013 130.7084 1 | 구마모토 바사시·라멘|熊本马肉刺身|Kumamoto Basashi & Ramen|馬刺し・熊本ラーメン | 말고기 회와 마늘 라멘 | Horse sashimi and garlic ramen | Shimotori Kumamoto
km_z1 | P km_josaien shop 32.8020 130.7050 1 | 조사이엔 (사쿠라노바바)|城彩苑|Josaien|城彩苑 | 성 아래 먹거리·기념품 거리 | Food and souvenir lane below the castle | Josaien Kumamoto
km_z1 | P km_hosokawa palace 32.8094 130.6995 0.5 | 구 호소카와 형부 저택|旧细川刑部邸|Former Hosokawa Gyobu Residence|旧細川刑部邸 | 무가 저택과 정원 | Samurai residence and garden | Former Hosokawa Gyobu Residence
km_z3 | P km_daikanbo nature 32.9964 131.0672 0.5 | 다이칸보|大观峰|Daikanbo Lookout|大観峰 | 아소 칼데라 전망 | Lookout over the Aso caldera | Daikanbo
km_z3 | P km_nakadake nature 32.8840 131.0840 1 | 아소 나카다케 화구|阿苏中岳火口|Mt Aso Nakadake Crater|中岳火口 | 활화산 분화구 · 출입 상황 확인 | Active crater; check access | Nakadake Crater
yk_z2 | P yk_chinatown_food food 35.4427 139.6452 1 | 차이나타운 먹거리|中华街美食|Chinatown Street Food|中華街食べ歩き | 만두·딤섬 길거리 음식 | Buns and dim sum | Yokohama Chinatown
yk_z1 | P yk_cosmo fun 35.4557 139.6355 1 | 요코하마 코스모월드|横滨宇宙世界|Yokohama Cosmo World|よこはまコスモワールド | 관람차 놀이공원 | Ferris wheel amusement park | Yokohama Cosmo World
yk_z1 | P yk_ramen fun 35.5098 139.6145 1.5 | 신요코하마 라멘 박물관|新横滨拉面博物馆|Shin-Yokohama Ramen Museum|新横浜ラーメン博物館 | 지역 라멘 맛보기 | Taste regional ramen | Shin-Yokohama Ramen Museum
yk_z2 | P yk_motomachi shop 35.4384 139.6457 1 | 모토마치 쇼핑 스트리트|元町购物街|Motomachi Shopping Street|元町ショッピングストリート | 옛 양식 상점가 | Classic shopping street | Motomachi Yokohama
yk_z2 | P yk_harbor nature 35.4402 139.6547 0.5 | 항구가 보이는 언덕 공원|港见丘公园|Harbor View Park|港の見える丘公園 | 항구 전망 정원 | Garden overlooking the port | Harbor View Park Yokohama
mk_z3 | P mk_hirara food 24.8032 125.3030 1 | 히라라 시내 미야코 소바|宫古荞麦面|Miyako Soba in Hirara|宮古そば | 섬 국수 식당가 | Island noodle restaurants | Hirara Miyakojima
mk_z2 | P mk_aragusuku nature 24.7613 125.4223 1 | 아라구스쿠 해변|新城海岸|Aragusuku Beach|新城海岸 | 스노클링 해변 | Snorkelling beach | Aragusuku Beach
mk_z3 | P mk_island shop 24.8000 125.2850 1 | 미야코 섬 시장 (미야코마루)|宫古岛市场|Miyako Island Market|島の駅みやこ | 망고·특산물 시장 | Mango and local produce market | Shima no Eki Miyako
zj_z1 | P zj_guihe food 29.1200 110.4800 1 | 장가계 시내 먹거리 거리|张家界美食街|Zhangjiajie Food Street|張家界グルメ街 | 토가족 요리 | Tujia dishes | Xibu Street Zhangjiajie
zj_z1 | P zj_glass nature 29.4279 110.6891 1.5 | 장가계 대협곡 유리다리|张家界大峡谷玻璃桥|Zhangjiajie Glass Bridge|張家界グラスブリッジ | 협곡 위 유리 다리 | Glass bridge over the canyon | Zhangjiajie Grand Canyon Glass Bridge
zj_z2 | P zj_baofeng nature 29.3258 110.5469 1 | 보봉호|宝峰湖|Baofeng Lake|宝峰湖 | 산속 호수 유람선 | Mountain lake boat ride | Baofeng Lake
zj_z1 | P zj_tujia palace 29.1275 110.4582 1 | 토가풍정원|土家风情园|Tujia Folk Customs Park|土家風情園 | 토가족 전통 건축 | Tujia traditional buildings | Tujia Folk Customs Park
sd_z1 | P sd_gyutan food 38.2604 140.8824 1 | 센다이 규탄 거리|仙台牛舌|Sendai Gyutan|牛たん | 소혀 구이 | Grilled beef tongue | Sendai Station
sd_z1 | P sd_ichibancho shop 38.2589 140.8731 1 | 이치반초 상점가|一番町商店街|Ichibancho Shopping Arcade|一番町 | 지붕 덮인 상점가 | Covered shopping arcade | Ichibancho Sendai
sd_z1 | P sd_morning food 38.2586 140.8785 0.75 | 센다이 아침시장|仙台朝市|Sendai Morning Market|仙台朝市 | 역 근처 재래시장 | Market near the station | Sendai Asaichi
sd_z1 | P sd_osaki palace 38.2696 140.8454 0.5 | 오사키 하치만궁|大崎八幡宫|Osaki Hachimangu|大崎八幡宮 | 국보 검은 옻칠 신사 | National-treasure lacquered shrine | Osaki Hachimangu
ml_z4 | P ml_greenbelt shop 14.5530 121.0214 1.5 | 그린벨트 몰|绿带购物中心|Greenbelt Mall|グリーンベルト | 공원 속 쇼핑몰 | Mall around a garden | Greenbelt Makati
ml_z3 | P ml_binondo_food food 14.6002 120.9751 1 | 비논도 먹거리 투어|岷伦洛美食|Binondo Food Crawl|ビノンド食べ歩き | 세계에서 가장 오래된 차이나타운 간식 | Snacks in the world's oldest Chinatown | Ongpin Street Binondo
ml_z2 | P ml_moa shop 14.5352 120.9816 2 | SM 몰 오브 아시아|亚洲购物中心|SM Mall of Asia|SMモール・オブ・アジア | 바닷가 대형 쇼핑몰 · 노을 | Huge bayside mall at sunset | SM Mall of Asia
ml_z1 | P ml_casa palace 14.5897 120.9751 0.75 | 카사 마닐라|马尼拉之家|Casa Manila|カーサ・マニラ | 스페인 시대 저택 박물관 | Spanish-colonial house museum | Casa Manila
ml_z2 | P ml_museum palace 14.5869 120.9813 1.5 | 필리핀 국립박물관|菲律宾国家博物馆|National Museum of the Philippines|フィリピン国立博物館 | 무료 국립박물관 | Free national museum | National Museum of Fine Arts Manila
yf_z1 | P yf_floral shop 33.2675 131.3656 0.5 | 유후인 플로럴 빌리지|汤布院花卉村|Yufuin Floral Village|湯布院フローラルヴィレッジ | 동화풍 소품 마을 | Storybook craft village | Yufuin Floral Village
yf_z1 | P yf_bspeak food 33.2671 131.3639 0.5 | 유노쓰보 롤케이크·고로케|汤之坪美食|Yunotsubo Street Snacks|湯の坪食べ歩き | 롤케이크·금상 고로케 | Roll cakes and croquettes | Yunotsubo Kaido
yf_z1 | P yf_museum palace 33.2620 131.3640 0.5 | 유후인 스테인드글라스 미술관|汤布院彩绘玻璃美术馆|Yufuin Stained Glass Museum|湯布院ステンドグラス美術館 | 영국 앤티크 스테인드글라스 | Antique English stained glass | Yufuin Stained Glass Museum
yf_z1 | P yf_onsen fun 33.2660 131.3580 1 | 유후인 당일 온천|汤布院温泉|Yufuin Day Onsen|湯布院日帰り温泉 | 노천탕 당일 입욕 | Day-use open-air baths | Yufuin Onsen
sm_z1 | P sm_fishermans food 9.5587 100.0315 1.5 | 피셔맨스 빌리지 워킹 스트리트|渔人村夜市|Fisherman's Village Walking Street|フィッシャーマンズ・ビレッジ | 금요일 밤 시장 | Friday night market | Fisherman's Village Bophut
sm_z1 | P sm_chaweng nature 9.5300 100.0610 1 | 차웽 비치|查汶海滩|Chaweng Beach|チャウエンビーチ | 가장 번화한 해변 | Busiest beach | Chaweng Beach
sm_z1 | P sm_central shop 9.5302 100.0608 1 | 센트럴 사무이|中央购物中心|Central Samui|セントラル・サムイ | 차웽 쇼핑몰 | Chaweng shopping mall | Central Samui
sm_z2 | P sm_lamai nature 9.4625 100.0450 1 | 라마이 비치|拉迈海滩|Lamai Beach|ラマイビーチ | 조용한 해변 | Quieter beach | Lamai Beach
sm_z1 | P sm_wat_plai palace 9.5711 100.0670 0.5 | 왓 플라이 램|普莱兰寺|Wat Plai Laem|ワット・プライレーム | 호수 위 18팔 관음상 | 18-armed Guanyin on a lake | Wat Plai Laem
bj_z1 | P bj_wangfujing food 39.9069 116.4053 1 | 왕푸징|王府井|Wangfujing|王府井 | 쇼핑·먹거리 거리 | Shopping and snack street | Wangfujing
bj_z1 | P bj_duck food 39.8937 116.3919 1 | 첸먼 베이징 카오야 거리|前门烤鸭|Qianmen Peking Duck|前門北京ダック | 오리구이 노포 거리 | Roast duck restaurants | Qianmen Street
bj_z1 | P bj_hutong palace 39.9358 116.3969 1 | 난뤄구샹 후퉁|南锣鼓巷|Nanluoguxiang Hutong|南鑼鼓巷 | 옛 골목 상점가 | Old alley shops | Nanluoguxiang
bj_z1 | P bj_jingshan nature 39.9245 116.3904 0.75 | 징산 공원|景山公园|Jingshan Park|景山公園 | 자금성 전경 언덕 | Hill overlooking the Forbidden City | Jingshan Park
bj_z1 | P bj_lama palace 39.9456 116.4110 1 | 옹화궁|雍和宫|Lama Temple|雍和宮 | 티베트 불교 사원 | Tibetan Buddhist temple | Yonghe Temple
bj_z1 | P bj_798 shop 39.9828 116.4905 1.5 | 798 예술구|798艺术区|798 Art District|798芸術区 | 공장 개조 갤러리 지구 | Factory-turned gallery district | 798 Art Zone
sa_z1 | P sa_market food 22.3360 103.8410 1 | 사파 시장|沙坝市场|Sa Pa Market|サパ市場 | 소수민족 시장·먹거리 | Ethnic market and food | Sa Pa Market
sa_z1 | P sa_lake nature 22.3350 103.8430 0.5 | 사파 호수|沙坝湖|Sa Pa Lake|サパ湖 | 시내 호수 산책 | Town lake walk | Sa Pa Lake
sa_z1 | P sa_bbq food 22.3370 103.8420 0.75 | 사파 꼬치구이 거리|沙坝烧烤|Sa Pa Grilled Skewers|サパの串焼き | 저녁 숯불 꼬치 | Evening charcoal skewers | Sa Pa town
sa_z2 | P sa_fansipan_train fun 22.3346 103.8405 0.5 | 무엉호아 산악열차|孟花山地列车|Muong Hoa Mountain Railway|ムオンホア登山鉄道 | 판시판 케이블카 역까지 열차 | Train to the Fansipan cable car | Sun Plaza Sapa
tky_z1 | P tky_hidabeef food 36.1415 137.2596 1 | 히다규 꼬치·초밥|飞驒牛|Hida Beef Snacks|飛騨牛 | 히다규 꼬치·스시 | Hida beef skewers and sushi | Sanmachi Takayama
tky_z1 | P tky_jinya_market food 36.1390 137.2580 0.75 | 진야마에 아침시장|阵屋前朝市|Jinya-mae Morning Market|陣屋前朝市 | 진야 앞 아침 시장 | Morning market in front of the Jinya | Jinya-mae Asaichi
tky_z1 | P tky_festival palace 36.1484 137.2601 0.75 | 다카야마 마쓰리 야타이 회관|高山祭屋台会馆|Takayama Festival Floats Exhibition Hall|高山祭屋台会館 | 축제 수레 전시 | Festival float exhibits | Takayama Matsuri Yatai Kaikan
tky_z1 | P tky_sake shop 36.1415 137.2599 0.5 | 산마치 사케 양조장|三町酒藏|Sanmachi Sake Breweries|酒蔵 | 사케 시음 양조장 | Sake tasting breweries | Sanmachi Suji
mz_z1 | P mz_chicken food 31.9160 131.4200 1 | 미야자키 치킨 난반·지토리|宫崎南蛮鸡|Miyazaki Chicken Nanban|チキン南蛮 | 지역 닭 요리 | Local chicken dishes | Miyazaki Nishitachibana
mz_z1 | P mz_heiwadai palace 31.9478 131.4140 0.75 | 헤이와다이 공원|平和台公园|Heiwadai Park|平和台公園 | 탑과 하니와 정원 | Tower and clay-figure garden | Heiwadai Park
mz_z2 | P mz_washboard nature 31.8051 131.4785 0.5 | 도깨비 빨래판|鬼之洗衣板|Devil's Washboard|鬼の洗濯板 | 빨래판 모양 해안 암반 | Washboard-shaped rock shelf | Oni no Sentakuita
mz_z1 | P mz_market food 31.9158 131.4320 0.75 | 미야자키 망고·특산 시장|宫崎芒果|Miyazaki Mango & Local Produce|宮崎マンゴー | 망고·휴가나쓰 특산 | Mangoes and local citrus | Miyazaki Station
smn_z1 | P smn_karato_food food 33.9566 130.9458 1 | 가라토 시장 복어 초밥|唐户市场河豚寿司|Karato Market Fugu Sushi|唐戸市場ふぐ寿司 | 주말 초밥 노점 | Weekend sushi stalls | Karato Market
smn_z2 | P smn_mojiko palace 33.9437 130.9635 1 | 모지코 레트로|门司港怀旧区|Mojiko Retro|門司港レトロ | 해협 건너 옛 항구 거리 | Retro port district across the strait | Mojiko Retro
smn_z2 | P smn_yakicurry food 33.9451 130.9615 0.5 | 모지코 야키카레|门司港焗咖喱|Mojiko Baked Curry|焼きカレー | 모지코 명물 구운 카레 | Mojiko's baked curry | Mojiko
tk_z1 | P tk_ueno_museum palace 35.7190 139.7760 1.5 | 도쿄 국립박물관|东京国立博物馆|Tokyo National Museum|東京国立博物館 | 일본 최대 미술·유물 박물관 | Japan's largest art and history museum | Tokyo National Museum
tk_z1 | P tk_yanaka palace 35.7275 139.7652 1 | 야나카 긴자|谷中银座|Yanaka Ginza|谷中銀座 | 옛 동네 상점가와 골목 | Old-town shopping street and lanes | Yanaka Ginza
tk_z1 | P tk_sumida nature 35.7155 139.8031 1 | 스미다 공원|隅田公园|Sumida Park|隅田公園 | 강변 벚꽃 산책 | Riverside cherry blossom walk | Sumida Park
tk_z2 | P tk_shibuya_sky nature 35.6583 139.7023 1 | 시부야 스카이|涩谷SKY|Shibuya Sky|SHIBUYA SKY | 옥상 전망대 · 예약 | Rooftop observatory; booking advised | Shibuya Sky
tk_z2 | P tk_yoyogi nature 35.6714 139.6952 1 | 요요기 공원|代代木公园|Yoyogi Park|代々木公園 | 넓은 도심 공원 | Large city park | Yoyogi Park
tk_z2 | P tk_shimokita shop 35.6616 139.6671 1.5 | 시모키타자와|下北泽|Shimokitazawa|下北沢 | 빈티지 옷·카페 동네 | Vintage clothing and café district | Shimokitazawa
tk_z3 | P tk_gyoen nature 35.6851 139.7095 1.5 | 신주쿠 교엔|新宿御苑|Shinjuku Gyoen|新宿御苑 | 큰 정원 · 봄 벚꽃 | Large garden, cherry blossoms in spring | Shinjuku Gyoen
tk_z3 | P tk_kabukicho night 35.6940 139.7030 1 | 가부키초·골든가이|歌舞伎町黄金街|Kabukicho & Golden Gai|歌舞伎町・ゴールデン街 | 작은 바 골목 밤거리 | Night lanes of tiny bars | Golden Gai
tk_z6 | P tk_imperial palace 35.6867 139.7574 1 | 고쿄 히가시교엔|皇居东御苑|Imperial Palace East Gardens|皇居東御苑 | 옛 에도성 터 정원 | Gardens on the old Edo Castle site | Imperial Palace East Gardens
tk_z6 | P tk_teamlab fun 35.6494 139.7897 2 | 팀랩 플래닛 도쿄|teamLab Planets|teamLab Planets Tokyo|チームラボプラネッツ | 물속을 걷는 디지털 아트 · 예약 | Walk-through digital art; booking needed | teamLab Planets
tk_z1 | P tk_skytree_town shop 35.7102 139.8111 1.5 | 도쿄 소라마치|东京晴空街道|Tokyo Solamachi|東京ソラマチ | 스카이트리 아래 쇼핑몰 | Mall beneath the Skytree | Tokyo Solamachi
tk_z6 | P tk_tokyotower nature 35.6584 139.7455 1 | 도쿄 타워|东京塔|Tokyo Tower|東京タワー | 붉은 전망 타워 | Red observation tower | Tokyo Tower
tk_z2 | P tk_nakameguro nature 35.6441 139.6990 1 | 나카메구로 강변|中目黑|Nakameguro Canal|中目黒 | 벚꽃 강변과 카페 | Cherry-lined canal and cafés | Nakameguro
os_z2 | P os_umeda_sky nature 34.7053 135.4905 1 | 우메다 스카이 빌딩 공중정원|梅田蓝天大厦|Umeda Sky Building|梅田スカイビル | 공중 정원 전망대 | Floating Garden Observatory | Umeda Sky Building
os_z2 | P os_tenjin palace 34.6961 135.5128 0.5 | 오사카 텐만구|大阪天满宫|Osaka Tenmangu|大阪天満宮 | 학문의 신 신사 | Shrine of learning | Osaka Tenmangu
os_z1 | P os_harukas nature 34.6458 135.5140 1 | 아베노 하루카스 300|阿倍野HARUKAS|Abeno Harukas 300|あべのハルカス | 초고층 전망대 | Skyscraper observatory | Abeno Harukas
os_z1 | P os_shitennoji palace 34.6545 135.5150 1 | 시텐노지|四天王寺|Shitennoji Temple|四天王寺 | 일본에서 가장 오래된 절 중 하나 | One of Japan's oldest temples | Shitennoji
os_z2 | P os_nakanoshima nature 34.6924 135.5078 1 | 나카노시마 공원|中之岛公园|Nakanoshima Park|中之島公園 | 강 사이 장미 정원 | Rose garden between rivers | Nakanoshima Park
os_z2 | P os_grandfront shop 34.7040 135.4947 1.5 | 그랜드 프런트 오사카|大阪站前|Grand Front Osaka|グランフロント大阪 | 우메다 쇼핑몰 | Umeda shopping complex | Grand Front Osaka
os_z1 | P os_sumiyoshi palace 34.6130 135.4931 1 | 스미요시 타이샤|住吉大社|Sumiyoshi Taisha|住吉大社 | 붉은 아치 다리 신사 | Shrine with an arched red bridge | Sumiyoshi Taisha
os_z3 | P os_tempozan nature 34.6562 135.4310 0.5 | 덴포잔 대관람차|天保山摩天轮|Tempozan Ferris Wheel|天保山大観覧車 | 항구 관람차 | Harbour Ferris wheel | Tempozan Ferris Wheel
os_z2 | P os_expo nature 34.8120 135.5302 2 | 엑스포 기념공원·태양의 탑|万博纪念公园|Expo '70 Commemorative Park|万博記念公園 | 태양의 탑과 큰 공원 | Tower of the Sun and large park | Expo 70 Commemorative Park
os_z2 | P os_mintmuseum nature 34.6952 135.5210 0.5 | 조폐국 벚꽃길|造币局樱花通道|Japan Mint Cherry Path|造幣局桜の通り抜け | 봄 한정 벚꽃길 | Cherry path open only in spring | Japan Mint Osaka
os_z1 | P os_namba_yasaka palace 34.6615 135.4967 0.25 | 난바 야사카 신사|难波八阪神社|Namba Yasaka Shrine|難波八阪神社 | 사자 머리 무대 신사 | Shrine with a giant lion head | Namba Yasaka Shrine
ky_z1 | P ky_kodaiji palace 35.0003 135.7806 1 | 고다이지|高台寺|Kodaiji Temple|高台寺 | 대나무숲 정원 절 | Temple with bamboo garden | Kodaiji
ky_z1 | P ky_yasaka palace 35.0036 135.7783 0.5 | 야사카 신사|八坂神社|Yasaka Shrine|八坂神社 | 기온 입구 신사 | Shrine at the head of Gion | Yasaka Shrine
ky_z1 | P ky_philosopher nature 35.0251 135.7962 1 | 철학의 길|哲学之道|Philosopher's Path|哲学の道 | 수로 따라 벚꽃 산책로 | Canal-side cherry walk | Philosopher's Path
ky_z1 | P ky_ginkakuji palace 35.0269 135.7984 1 | 은각사|银阁寺|Ginkaku-ji|銀閣寺 | 모래 정원 절 | Temple with a sand garden | Ginkakuji
ky_z1 | P ky_nanzenji palace 35.0111 135.7921 1 | 난젠지|南禅寺|Nanzen-ji|南禅寺 | 붉은 벽돌 수로각 절 | Temple with a brick aqueduct | Nanzenji
ky_z5 | P ky_nijo palace 35.0140 135.7485 1.5 | 니조성|二条城|Nijo Castle|二条城 | 쇼군의 성 · 꾀꼬리 마루 | Shogun's castle with nightingale floors | Nijo Castle
ky_z5 | P ky_sanjusangendo palace 34.9891 135.7717 0.75 | 산주산겐도|三十三间堂|Sanjusangen-do|三十三間堂 | 천 개의 관음상 | Hall of 1,001 Kannon statues | Sanjusangendo
ky_z5 | P ky_toji palace 34.9819 135.7498 0.75 | 도지|东寺|To-ji Temple|東寺 | 일본 최고 목조 오층탑 | Japan's tallest wooden pagoda | Toji Temple
ky_z3 | P ky_tenryuji palace 35.0158 135.6736 1 | 덴류지|天龙寺|Tenryu-ji|天龍寺 | 아라시야마 세계유산 정원 | World Heritage garden in Arashiyama | Tenryuji
ky_z3 | P ky_monkeypark nature 35.0114 135.6767 1 | 아라시야마 몽키파크|岚山猴子公园|Arashiyama Monkey Park|嵐山モンキーパーク | 원숭이와 시내 전망 | Monkeys and city views | Monkey Park Iwatayama
ky_z4 | P ky_kamigamo palace 35.0605 135.7523 0.75 | 가미가모 신사|上贺茂神社|Kamigamo Shrine|上賀茂神社 | 교토에서 가장 오래된 신사 중 하나 | One of Kyoto's oldest shrines | Kamigamo Shrine
ky_z4 | P ky_kurama nature 35.1226 135.7643 3 | 구라마·기부네|鞍马贵船|Kurama & Kibune|鞍馬・貴船 | 산속 절과 계곡 신사 | Mountain temple and valley shrine | Kibune Shrine
fk_z2 | P fk_ohori nature 33.5861 130.3763 1 | 오호리 공원|大濠公园|Ohori Park|大濠公園 | 호수 공원 산책 | Lakeside park walk | Ohori Park
fk_z2 | P fk_fukuokatower nature 33.5933 130.3515 1 | 후쿠오카 타워|福冈塔|Fukuoka Tower|福岡タワー | 해변 전망 타워 | Seaside observation tower | Fukuoka Tower
fk_z2 | P fk_momochi nature 33.5949 130.3508 1 | 모모치 해변|百道海滨|Momochi Seaside Park|シーサイドももち | 인공 해변과 야경 | Artificial beach and night views | Momochi Seaside Park
fk_z1 | P fk_kushida palace 33.5931 130.4107 0.5 | 구시다 신사|栉田神社|Kushida Shrine|櫛田神社 | 하카타 수호 신사 | Guardian shrine of Hakata | Kushida Shrine
fk_z1 | P fk_tochoji palace 33.5960 130.4140 0.5 | 도초지|东长寺|Tochoji Temple|東長寺 | 큰 목조 좌불 | Large wooden seated Buddha | Tochoji
fk_z2 | P fk_maizuru palace 33.5858 130.3842 0.75 | 후쿠오카성터 (마이즈루 공원)|舞鹤公园|Fukuoka Castle Ruins|福岡城跡 | 성터 공원 · 벚꽃 | Castle ruins park | Maizuru Park
fk_z1 | P fk_nokonoshima nature 33.6300 130.3030 3 | 노코노시마 아일랜드 파크|能古岛|Nokonoshima Island Park|のこのしまアイランドパーク | 배로 가는 꽃 섬 | Flower island by ferry | Nokonoshima Island Park
fk_z1 | P fk_marinoa shop 33.5944 130.3228 1.5 | 마리노아 시티 아울렛|玛利诺亚城|Marinoa City Fukuoka|マリノアシティ福岡 | 바닷가 아울렛 | Seaside outlet mall | Marinoa City Fukuoka
fk_z1 | P fk_itoshima nature 33.6402 130.1967 3 | 이토시마 해안|糸岛|Itoshima Coast|糸島 | 부부바위와 해안 카페 | Wedded rocks and seaside cafés | Sakurai Futamigaura
tp_z1 | P tp_cks palace 25.0346 121.5218 1 | 중정기념당|中正纪念堂|Chiang Kai-shek Memorial Hall|中正紀念堂 | 위병 교대식 기념관 | Memorial with guard change | Chiang Kai-shek Memorial Hall
tp_z1 | P tp_longshan palace 25.0372 121.4999 0.75 | 룽산사|龙山寺|Longshan Temple|龍山寺 | 타이베이 대표 사원 | Taipei's best-known temple | Longshan Temple
tp_z1 | P tp_sunyatsen palace 25.0400 121.5603 0.75 | 국부기념관|国父纪念馆|Sun Yat-sen Memorial Hall|国父紀念館 | 101 전망 기념관 | Memorial with Taipei 101 views | Sun Yat-sen Memorial Hall
tp_z2 | P tp_maokong nature 24.9686 121.5880 2 | 마오쿵 곤돌라|猫空缆车|Maokong Gondola|猫空ゴンドラ | 차밭 언덕 곤돌라 | Gondola up to tea hills | Maokong Gondola
tp_z2 | P tp_beitou fun 25.1366 121.5072 2 | 베이터우 온천|北投温泉|Beitou Hot Springs|北投温泉 | 도심 온천 마을 | Hot spring district in the city | Beitou Hot Spring
tp_z2 | P tp_yangmingshan nature 25.1775 121.5475 3 | 양명산 국가공원|阳明山|Yangmingshan National Park|陽明山 | 화산 지형 산 공원 | Volcanic mountain park | Yangmingshan National Park
tp_z1 | P tp_elephant nature 25.0270 121.5710 1 | 샹산 (코끼리산) 등산로|象山步道|Elephant Mountain Trail|象山歩道 | 101 야경 명소 | Classic Taipei 101 viewpoint | Xiangshan Hiking Trail
tp_z3 | P tp_ximen_redhouse palace 25.0421 121.5063 0.5 | 시먼홍러우|西门红楼|Red House Ximending|西門紅楼 | 붉은 벽돌 문화 공간 | Red-brick culture house | Red House Theater
tp_z1 | P tp_dadaocheng nature 25.0566 121.5078 1 | 다다오청 부두 노을|大稻埕码头|Dadaocheng Wharf|大稲埕埠頭 | 강변 노을과 컨테이너 상점 | Riverside sunset and container stalls | Dadaocheng Wharf
tp_z5 | P tp_shifen_falls nature 25.0490 121.7873 1 | 스펀 폭포|十分瀑布|Shifen Waterfall|十分瀑布 | 대만판 나이아가라 | Wide curtain waterfall | Shifen Waterfall
tp_z5 | P tp_houtong nature 25.0868 121.8269 1 | 허우통 고양이 마을|猴硐猫村|Houtong Cat Village|猴硐猫村 | 고양이가 많은 옛 탄광 마을 | Old mining village full of cats | Houtong Cat Village
tp_z1 | P tp_huashan_nightview night 25.0338 121.5645 0.5 | 신이 101 야경|101夜景|Taipei 101 Night View|台北101夜景 | 빛나는 101 주변 야경 | Night lights around Taipei 101 | Taipei 101
hk_z2 | P hk_manmo palace 22.2840 114.1501 0.5 | 만모 사원|文武庙|Man Mo Temple|文武廟 | 나선형 향 사원 | Temple of spiral incense | Man Mo Temple
hk_z2 | P hk_escalator fun 22.2799 114.1508 0.5 | 미드레벨 에스컬레이터|半山扶手电梯|Mid-Levels Escalator|ミッドレベル・エスカレーター | 세계 최장 옥외 에스컬레이터 | World's longest outdoor escalator | Central Mid-Levels Escalator
hk_z2 | P hk_taikwun palace 22.2812 114.1540 1 | 타이퀀|大馆|Tai Kwun|大館 | 옛 경찰서 문화 공간 | Former police station arts hub | Tai Kwun
hk_z1 | P hk_symphony night 22.2878 114.1736 0.5 | 심포니 오브 라이트|幻彩咏香江|A Symphony of Lights|シンフォニー・オブ・ライツ | 매일 밤 8시 레이저 쇼 | Nightly 8pm light show | Avenue of Stars Hong Kong
hk_z1 | P hk_m_plus palace 22.3020 114.1600 1.5 | M+ 박물관|M+博物馆|M+ Museum|M+ | 시각 문화 박물관 | Museum of visual culture | M+ Museum
hk_z3 | P hk_wongtaisin palace 22.3428 114.1936 0.75 | 웡타이신 사원|黄大仙祠|Wong Tai Sin Temple|黄大仙祠 | 소원 비는 도교 사원 | Taoist wishing temple | Wong Tai Sin Temple
hk_z3 | P hk_chilin palace 22.3401 114.2043 1 | 치린 수도원·난리안 가든|志莲净苑南莲园池|Chi Lin Nunnery & Nan Lian Garden|志蓮浄苑 | 목조 사원과 정원 | Wooden temple and garden | Chi Lin Nunnery
hk_z2 | P hk_repulse nature 22.2381 114.1963 1 | 리펄스 베이|浅水湾|Repulse Bay|レパルスベイ | 초승달 모양 해변 | Crescent beach | Repulse Bay
hk_z2 | P hk_stanley shop 22.2183 114.2125 1.5 | 스탠리 마켓|赤柱市集|Stanley Market|スタンレー・マーケット | 바닷가 시장 | Seaside market | Stanley Market
hk_z4 | P hk_disney fun 22.3131 114.0410 6 | 홍콩 디즈니랜드|香港迪士尼乐园|Hong Kong Disneyland|香港ディズニーランド | 테마파크 | Theme park | Hong Kong Disneyland
hk_z2 | P hk_oceanpark fun 22.2348 114.1708 5 | 오션파크|海洋公园|Ocean Park|オーシャンパーク | 바다 테마파크 | Marine theme park | Ocean Park Hong Kong
hk_z3 | P hk_ladies shop 22.3177 114.1709 1 | 레이디스 마켓|女人街|Ladies' Market|女人街 | 몽콕 노점 거리 | Street market in Mong Kok | Ladies Market Hong Kong
bk_z1 | P bk_goldenmount palace 13.7538 100.5067 1 | 왓 사켓 (골든 마운트)|金山寺|Wat Saket (Golden Mount)|ワット・サケット | 언덕 위 황금 탑 전망 | Hilltop golden stupa with views | Wat Saket
bk_z1 | P bk_marble palace 13.7662 100.5138 0.75 | 왓 벤차마보핏 (대리석 사원)|大理石寺|Wat Benchamabophit|ワット・ベンチャマボピット | 대리석 사원 | Marble temple | Wat Benchamabophit
bk_z1 | P bk_museum palace 13.7582 100.4915 1.5 | 방콕 국립박물관|曼谷国家博物馆|Bangkok National Museum|バンコク国立博物館 | 태국 역사 박물관 | Thai history museum | Bangkok National Museum
bk_z3 | P bk_jimthompson palace 13.7492 100.5283 1 | 짐 톰슨의 집|金汤普森之家|Jim Thompson House|ジム・トンプソンの家 | 태국 전통 목조 가옥 박물관 | Traditional teak house museum | Jim Thompson House
bk_z3 | P bk_lumpini nature 13.7306 100.5415 1 | 룸피니 공원|伦披尼公园|Lumphini Park|ルンピニー公園 | 도심 공원 · 왕도마뱀 | Central park with monitor lizards | Lumphini Park
bk_z3 | P bk_mahanakhon nature 13.7235 100.5283 1 | 마하나콘 스카이워크|大京都大厦|King Power Mahanakhon SkyWalk|マハナコン・スカイウォーク | 유리 바닥 전망대 | Glass-floor observation deck | King Power Mahanakhon
bk_z1 | P bk_flowermarket food 13.7417 100.4963 0.5 | 빡크롱 꽃시장|帕空花市|Pak Khlong Talat Flower Market|パーククローン市場 | 24시간 꽃·채소 시장 | 24-hour flower and produce market | Pak Khlong Talat
bk_z3 | P bk_erawan palace 13.7443 100.5404 0.25 | 에라완 사당|四面佛|Erawan Shrine|エラワン廟 | 도심 사면불 | Four-faced Brahma shrine | Erawan Shrine
bk_z3 | P bk_benjakitti nature 13.7291 100.5548 1 | 벤자키띠 숲 공원|班哲希利森林公园|Benjakitti Forest Park|ベンジャキティ公園 | 습지 산책로 공원 | Wetland boardwalk park | Benjakitti Forest Park
bk_z2 | P bk_phraathit night 13.7640 100.4958 0.5 | 프라 아팃 거리·프라 수멘 요새|帕阿提路|Phra Athit Road & Phra Sumen Fort|プラアーティット通り | 강변 요새와 바 거리 | Riverside fort and bar street | Phra Sumen Fort
bk_z3 | P bk_icon_river food 13.7263 100.5100 1 | 쑥시암 실내 수상시장|室内水上市场|SookSiam Indoor Floating Market|スックサイアム | 실내 지방 음식 시장 | Indoor regional food market | SookSiam
bk_z1 | P bk_chinatown_night night 13.7412 100.5083 1 | 야왈랏 밤 노점|唐人街夜市|Yaowarat Night Stalls|ヤワラート夜市 | 밤 해산물 노점 | Night seafood stalls | Yaowarat Road
sg_z1 | P sg_helix palace 1.2875 103.8606 0.5 | 헬릭스 다리|双螺旋桥|Helix Bridge|ヘリックス橋 | DNA 모양 보행교 | DNA-shaped footbridge | Helix Bridge
sg_z1 | P sg_esplanade palace 1.2896 103.8560 1 | 에스플러네이드|滨海艺术中心|Esplanade|エスプラネード | 두리안 모양 공연장 | Durian-shaped arts centre | Esplanade Theatres on the Bay
sg_z1 | P sg_nationalgallery palace 1.2903 103.8515 1.5 | 내셔널 갤러리 싱가포르|新加坡国家美术馆|National Gallery Singapore|ナショナル・ギャラリー | 동남아 미술관 | Southeast Asian art museum | National Gallery Singapore
sg_z1 | P sg_clarkequay night 1.2888 103.8466 1 | 클락 키|克拉码头|Clarke Quay|クラーク・キー | 강변 밤 식당·바 | Riverside dining and bars | Clarke Quay
sg_z2 | P sg_buddha palace 1.2815 103.8442 0.75 | 불아사|佛牙寺|Buddha Tooth Relic Temple|仏牙寺 | 차이나타운 큰 사원 | Large Chinatown temple | Buddha Tooth Relic Temple
sg_z2 | P sg_sriveeramakali palace 1.3075 103.8524 0.5 | 스리 비라마칼리아만 사원|维拉玛卡里雅曼兴都庙|Sri Veeramakaliamman Temple|スリ・ヴィラマカリアマン寺院 | 리틀인디아 힌두 사원 | Hindu temple in Little India | Sri Veeramakaliamman Temple
sg_z2 | P sg_sultan palace 1.3022 103.8590 0.5 | 술탄 모스크|苏丹回教堂|Sultan Mosque|サルタン・モスク | 황금 돔 모스크 | Golden-domed mosque | Sultan Mosque
sg_z3 | P sg_botanic nature 1.3146 103.8156 2 | 싱가포르 보타닉 가든|新加坡植物园|Singapore Botanic Gardens|シンガポール植物園 | 유네스코 정원 · 난 정원 | UNESCO garden with orchids | Singapore Botanic Gardens
sg_z4 | P sg_uss fun 1.2542 103.8227 6 | 유니버설 스튜디오 싱가포르|新加坡环球影城|Universal Studios Singapore|ユニバーサル・スタジオ・シンガポール | 센토사 테마파크 | Sentosa theme park | Universal Studios Singapore
sg_z4 | P sg_sea fun 1.2582 103.8204 2 | S.E.A. 아쿠아리움|SEA海洋馆|S.E.A. Aquarium|S.E.A.アクアリウム | 대형 수족관 | Large aquarium | SEA Aquarium
sg_z3 | P sg_zoo fun 1.4037 103.7940 4 | 싱가포르 동물원·나이트 사파리|新加坡动物园|Singapore Zoo & Night Safari|シンガポール動物園 | 열대 동물원과 밤 사파리 | Rainforest zoo and night safari | Singapore Zoo
sg_z1 | P sg_jewel shop 1.3602 103.9897 1.5 | 주얼 창이|星耀樟宜|Jewel Changi Airport|ジュエル・チャンギ | 공항 실내 폭포 | Indoor waterfall at the airport | Jewel Changi Airport
sp_z1 | P sp_hokudai nature 43.0796 141.3373 1 | 홋카이도 대학 은행나무길|北海道大学|Hokkaido University Campus|北海道大学 | 가을 은행나무 캠퍼스 | Ginkgo avenue in autumn | Hokkaido University
sp_z1 | P sp_shiroi fun 43.0887 141.2717 1.5 | 시로이 코이비토 파크|白色恋人公园|Shiroi Koibito Park|白い恋人パーク | 과자 공장 견학 | Sweet factory tour | Shiroi Koibito Park
sp_z1 | P sp_jozankei fun 42.9652 141.1652 3 | 조잔케이 온천|定山溪温泉|Jozankei Onsen|定山渓温泉 | 계곡 온천 마을 | Valley hot spring town | Jozankei Onsen
ok_z1 | P ok_shikinaen nature 26.2054 127.7148 1 | 시키나엔|识名园|Shikinaen Garden|識名園 | 류큐 왕가 정원 | Ryukyu royal garden | Shikinaen
ok_z2 | P ok_zakimi palace 26.4085 127.7416 0.75 | 자키미 성터|座喜味城迹|Zakimi Castle Ruins|座喜味城跡 | 곡선 성벽 세계유산 | Curved-walled World Heritage castle | Zakimi Castle
ok_z3 | P ok_nakijin palace 26.6909 127.9297 1 | 나키진 성터|今归仁城迹|Nakijin Castle Ruins|今帰仁城跡 | 바다 보이는 성벽 | Castle walls with sea views | Nakijin Castle
ng_z2 | P ng_tokugawa palace 35.1837 136.9331 1.5 | 도쿠가와 미술관|德川美术馆|Tokugawa Art Museum|徳川美術館 | 무사 가문 보물 | Samurai family treasures | Tokugawa Art Museum
ng_z2 | P ng_hitsumabushi food 35.1694 136.9086 1 | 히쓰마부시·미소니코미|鳗鱼饭三吃|Hitsumabushi & Miso Nikomi|ひつまぶし | 나고야 장어덮밥 | Nagoya's eel rice | Sakae Nagoya
ng_z2 | P ng_tower nature 35.1723 136.9083 0.5 | 추부전력 미라이 타워|中部电力MIRAI塔|Chubu Electric Power Mirai Tower|中部電力MIRAI TOWER | 사카에 전망 타워 | Sakae observation tower | Mirai Tower Nagoya
hd_z2 | P hd_ikaramen food 41.7722 140.7248 0.75 | 하코다테 오징어 요리|函馆鱿鱼|Hakodate Squid Dishes|函館イカ | 활오징어회 | Live squid sashimi | Hakodate Morning Market
hd_z1 | P hd_luckypierrot food 41.7670 140.7199 0.5 | 하코다테 햄버거 명물 (지역 체인)|函馆汉堡|Hakodate Local Burger|函館バーガー | 지역 명물 버거 | Local burger specialty | Bay Area Hakodate
hd_z1 | P hd_church palace 41.7628 140.7122 0.5 | 하리스토스 정교회|函馆东正教堂|Hakodate Orthodox Church|ハリストス正教会 | 흰 러시아 정교회 | White Russian Orthodox church | Hakodate Orthodox Church
bp_z1 | P bp_umijigoku nature 33.3168 131.4687 0.5 | 우미지고쿠|海地狱|Umi Jigoku|海地獄 | 코발트빛 온천 연못 | Cobalt-blue hot spring pond | Umi Jigoku
bp_z1 | P bp_chinoike nature 33.3275 131.4784 0.5 | 지노이케 지고쿠|血池地狱|Chinoike Jigoku|血の池地獄 | 붉은 온천 연못 | Red hot spring pond | Chinoike Jigoku
bp_z2 | P bp_toriten food 33.2796 131.5003 0.75 | 벳푸 도리텐·냉면|别府鸡肉天妇罗|Beppu Toriten & Reimen|とり天 | 닭튀김·냉면 명물 | Chicken tempura and cold noodles | Beppu Station
my_z2 | P my_taimeshi food 33.8412 132.7699 0.75 | 마쓰야마 도미밥|松山鲷鱼饭|Matsuyama Taimeshi|鯛めし | 도미 날밥·솥밥 | Sea-bream rice | Okaido Matsuyama
my_z1 | P my_asuka fun 33.8523 132.7847 1 | 도고온천 별관 아스카노유|道后温泉别馆飞鸟乃汤|Dogo Onsen Asuka-no-Yu|飛鳥乃湯泉 | 아스카 양식 별관 온천 | Asuka-style annex bath | Asuka no Yu Dogo
my_z3 | P my_uchiko palace 33.5496 132.6500 1.5 | 우치코 옛 거리|内子|Uchiko Old Town|内子町 | 목랍 상인 옛 거리 | Old wax-merchant town | Uchiko
kg_z1 | P kg_reimeikan palace 31.5986 130.5545 1 | 레이메이칸 (가고시마 역사박물관)|黎明馆|Reimeikan Museum|黎明館 | 성터 역사 박물관 | History museum on castle grounds | Reimeikan
kg_z3 | P kg_ferry fun 31.5965 130.5628 0.5 | 사쿠라지마 페리|樱岛渡轮|Sakurajima Ferry|桜島フェリー | 24시간 15분 페리 · 우동 | 15-min ferry with famous udon | Sakurajima Ferry Terminal
kg_z4 | P kg_kaimondake nature 31.1800 130.5284 2 | 가이몬다케|开闻岳|Mt Kaimon|開聞岳 | 사쓰마 후지 | The Satsuma Fuji | Mount Kaimon
sz_z3 | P sz_miho_museum palace 34.9973 138.5216 0.75 | 미호 노마쓰바라 소나무길|三保松原|Miho no Matsubara Pine Path|三保松原 神の道 | 소나무 길과 후지산 | Pine path with Mt Fuji views | Miho no Matsubara Kami no Michi
sz_z1 | P sz_sakuraebi food 34.9715 138.3883 0.75 | 시즈오카 벚꽃새우·시라스|樱花虾|Sakura Shrimp & Shirasu|桜えび | 지역 해산물 덮밥 | Local seafood bowls | Shizuoka Station
sz_z1 | P sz_gotemba shop 35.3078 138.9651 2 | 고텐바 프리미엄 아울렛|御殿场奥特莱斯|Gotemba Premium Outlets|御殿場プレミアム・アウトレット | 후지산 보이는 아울렛 | Outlet with Fuji views | Gotemba Premium Outlets
tm_z1 | P tm_marugame palace 34.2860 133.8001 1 | 마루가메성|丸龟城|Marugame Castle|丸亀城 | 높은 돌담 성 | Castle on tall stone walls | Marugame Castle
tm_z1 | P tm_shikoku_mura palace 34.3451 134.1096 1.5 | 시코쿠무라|四国村|Shikoku Mura|四国村 | 옛 민가 야외 박물관 | Open-air museum of old houses | Shikoku Mura
tm_z2 | P tm_pumpkin nature 34.4540 133.9960 0.5 | 노란 호박 (나오시마)|黄色南瓜|Yellow Pumpkin, Naoshima|黄色いかぼちゃ | 바닷가 쿠사마 작품 | Kusama artwork by the sea | Yellow Pumpkin Naoshima
kh_z1 | P kh_pier2_art palace 22.6203 120.2783 1 | 보얼예술특구 창고 거리|驳二艺术特区|Pier-2 Art Center|駁二芸術特区 | 창고 예술 거리 | Warehouse art district | Pier 2 Art Center
kh_z1 | P kh_cultural palace 22.6567 120.2881 1 | 가오슝 시립미술관|高雄市立美术馆|Kaohsiung Museum of Fine Arts|高雄市立美術館 | 호숫가 미술관 공원 | Lakeside art museum | Kaohsiung Museum of Fine Arts
kh_z4 | P kh_sanfeng palace 22.6358 120.2942 0.5 | 삼봉궁|三凤宫|Sanfeng Temple|三鳳宮 | 화려한 도교 사원 | Ornate Taoist temple | Sanfeng Temple
tc_z4 | P tc_sunmoon_boat fun 23.8669 120.9149 1 | 일월담 유람선|日月潭游艇|Sun Moon Lake Boat|日月潭遊覧船 | 호수 선착장 순환 | Lake pier boat loop | Shuishe Pier
tc_z1 | P tc_fengchia_food food 24.1750 120.6460 1 | 펑자 야시장 길거리 음식|逢甲夜市小吃|Fengchia Street Food|逢甲夜市グルメ | 대왕 오징어·두부 | Giant squid and stinky tofu | Fengchia Night Market
tc_z1 | P tc_park nature 24.1441 120.6841 0.5 | 타이중 공원|台中公园|Taichung Park|台中公園 | 호숫가 정자 공원 | Lake pavilion park | Taichung Park
mc_z1 | P mc_lou palace 22.1942 113.5412 0.5 | 노가옥|卢家大屋|Lou Kau Mansion|盧家大屋 | 중국·포르투갈 혼합 저택 | Chinese-Portuguese mansion | Lou Kau Mansion
mc_z1 | P mc_guia palace 22.1965 113.5497 0.75 | 기아 요새·등대|东望洋炮台|Guia Fortress & Lighthouse|ギア要塞 | 언덕 위 등대 | Hilltop lighthouse | Guia Fortress
mc_z3 | P mc_venetian shop 22.1467 113.5602 2 | 베네시안 마카오 쇼핑몰|威尼斯人购物中心|The Venetian Macao Shoppes|ベネチアン・マカオ | 운하 곤돌라 쇼핑몰 | Mall with canal gondolas | The Venetian Macao
sh_z1 | P sh_nanjing_food food 31.2350 121.4780 1 | 난징루 길거리 음식|南京路小吃|Nanjing Road Snacks|南京路グルメ | 생지엔·고기 월병 | Pan-fried buns and pastries | Nanjing Road
sh_z3 | P sh_citygod palace 31.2279 121.4882 0.5 | 성황묘|城隍庙|City God Temple|城隍廟 | 위위안 옆 사원 | Temple next to Yu Garden | City God Temple Shanghai
sh_z1 | P sh_jingan palace 31.2253 121.4422 0.5 | 징안사|静安寺|Jing'an Temple|静安寺 | 도심 속 황금 사원 | Golden temple downtown | Jing'an Temple
dn_z1 | P dn_museum palace 16.0601 108.2231 1 | 참 조각 박물관|占婆雕刻博物馆|Museum of Cham Sculpture|チャム彫刻博物館 | 참파 왕국 조각 | Champa kingdom sculptures | Museum of Cham Sculpture
dn_z4 | P dn_coconut fun 15.8750 108.3742 1 | 바구니배 코코넛 마을|椰子林竹篮船|Bay Mau Coconut Forest|ココナッツ村 | 둥근 바구니배 체험 | Round basket boat ride | Bay Mau Coconut Forest
dn_z4 | P dn_lantern night 15.8758 108.3259 1 | 호이안 등불 강변|会安灯笼|Hoi An Lanterns by the River|ホイアンのランタン | 강 위 소원 등 | Wish lanterns on the river | Hoi An Night Market
nt_z1 | P nt_beachclub nature 12.2390 109.1960 0.5 | 나트랑 해변 공원|芽庄海滨公园|Nha Trang Beach Park|ニャチャン海辺公園 | 해변 산책로 | Beach promenade | Tran Phu Beach Park
nt_z2 | P nt_banhcan food 12.2485 109.1843 0.5 | 반깐·반쎄오 먹거리|越南小煎饼|Banh Can & Banh Xeo|バインカン | 작은 쌀부침 명물 | Mini rice pancakes | Nha Trang
nt_z3 | P nt_yangbay nature 12.1885 108.9106 3 | 양베이 폭포|扬湾瀑布|Yang Bay Waterfall|ヤンベイ滝 | 숲속 폭포 공원 | Forest waterfall park | Yang Bay
hn_z2 | P hn_opera palace 21.0242 105.8578 0.75 | 하노이 오페라하우스|河内歌剧院|Hanoi Opera House|ハノイ大劇場 | 프랑스풍 극장 | French-style opera house | Hanoi Opera House
hn_z2 | P hn_ethnology palace 21.0401 105.7988 1.5 | 베트남 민족학 박물관|越南民族学博物馆|Vietnam Museum of Ethnology|ベトナム民族学博物館 | 소수민족 가옥 전시 | Ethnic minority houses | Vietnam Museum of Ethnology
hn_z1 | P hn_egg food 21.0340 105.8520 0.5 | 하노이 에그커피|河内鸡蛋咖啡|Hanoi Egg Coffee|エッグコーヒー | 달걀 크림 커피 | Coffee topped with egg cream | Hanoi Old Quarter
hc_z1 | P hc_nguyenhue nature 10.7737 106.7040 0.5 | 응우옌후에 보행자 거리|阮惠步行街|Nguyen Hue Walking Street|グエンフエ通り | 시청 앞 광장 거리 | Plaza street before City Hall | Nguyen Hue Walking Street
hc_z1 | P hc_saigonsky nature 10.7719 106.7045 1 | 비텍스코 사이공 스카이덱|西贡天际观景台|Saigon Skydeck|サイゴン・スカイデッキ | 고층 전망대 | High-rise observatory | Bitexco Financial Tower
hc_z1 | P hc_operahouse palace 10.7767 106.7032 0.5 | 사이공 오페라하우스|西贡歌剧院|Saigon Opera House|サイゴン市民劇場 | 프랑스풍 극장 | French-era theatre | Saigon Opera House
pq_z4 | P pq_grandworld fun 10.3249 103.8581 2 | 그랜드 월드|大世界|Grand World Phu Quoc|グランドワールド | 운하 테마 거리 | Canal-themed entertainment town | Grand World Phu Quoc
cm_z1 | P cm_saturday night 18.7749 98.9809 1.5 | 토요 워킹스트리트 (우알라이)|周六夜市|Saturday Walking Street|土曜ナイトマーケット | 은세공 거리 토요 시장 | Saturday market on the silver street | Wua Lai Walking Street
cm_z3 | P cm_doi_inthanon nature 18.5885 98.4875 6 | 도이 인타논|茵他侬山|Doi Inthanon|ドイ・インタノン | 태국 최고봉 국립공원 | Thailand's highest peak | Doi Inthanon
cm_z1 | P cm_jingjai shop 18.8081 98.9949 1 | 찡짜이 마켓|真心市场|Jing Jai Market|ジンジャイ・マーケット | 주말 수공예 시장 | Weekend craft market | Jing Jai Market
cb_z2 | P cb_temple_leah palace 10.3689 123.8733 1 | 템플 오브 리아|莉亚神殿|Temple of Leah|テンプル・オブ・リア | 로마풍 기념 신전 | Roman-style memorial temple | Temple of Leah
cb_z2 | P cb_sirao nature 10.4070 123.8850 1 | 시라오 꽃농장|西奥花园|Sirao Flower Garden|シラオ花畑 | 언덕 꽃밭 | Hillside flower farm | Sirao Flower Garden
cb_z1 | P cb_mactan_food food 10.3112 124.0147 1 | 막탄 해산물 식당가|麦克坦海鲜|Mactan Seafood|マクタン・シーフード | 골라 먹는 해산물 | Pick-and-cook seafood | Lapu-Lapu City
kl_z3 | P kl_petaling night 3.1435 101.6977 1 | 페탈링 스트리트 야시장|茨厂街|Petaling Street|プタリン通り | 차이나타운 밤 시장 | Chinatown night market | Petaling Street
kl_z2 | P kl_jalanalor_food food 3.1457 101.7086 1 | 잘란 알로 사테·해산물|亚罗街美食|Jalan Alor Satay|アロー通りグルメ | 사테·볶음면 노점 | Satay and noodle stalls | Jalan Alor
kl_z4 | P kl_genting fun 3.4237 101.7934 4 | 겐팅 하일랜드|云顶高原|Genting Highlands|ゲンティン・ハイランド | 고원 리조트·케이블카 | Hill resort with cable car | Genting Highlands
kk_z3 | P kk_island_hop nature 5.9667 116.0000 4 | 툰쿠 압둘 라만 해양공원|东姑阿都拉曼海洋公园|Tunku Abdul Rahman Park|トゥンク・アブドゥル・ラーマン公園 | 섬 호핑 · 스노클링 | Island hopping and snorkelling | Tunku Abdul Rahman Park
kk_z1 | P kk_nightmarket food 5.9816 116.0720 1 | 코타키나발루 야시장|亚庇夜市|Kota Kinabalu Night Market|コタキナバル夜市 | 해변 야시장 | Seaside night market | Kota Kinabalu Night Market
kk_z4 | P kk_poring nature 6.0480 116.7023 2 | 포링 온천|波令温泉|Poring Hot Springs|ポーリン温泉 | 정글 온천·캐노피 | Jungle hot springs and canopy walk | Poring Hot Springs
gm_z2 | P gm_ritidian nature 13.6505 144.8623 2 | 리티디안 포인트|里蒂迪安角|Ritidian Point|リティディアン・ポイント | 북쪽 끝 야생 해변 | Wild beach at the northern tip | Ritidian Point
gm_z3 | P gm_latte palace 13.4723 144.7513 0.25 | 라테 스톤 공원|拿铁石公园|Latte Stone Park|ラッテ・ストーン公園 | 차모로 돌기둥 | Ancient Chamorro stone pillars | Latte Stone Park
gm_z4 | P gm_umatac palace 13.2947 144.6610 0.5 | 우마탁 마을·솔레다드 요새|乌马塔克|Umatac & Fort Soledad|ウマタック | 스페인 요새 언덕 | Spanish fort on a hill | Fort Nuestra Senora de la Soledad
sn_z1 | P sn_paupau nature 15.2526 145.7766 1 | 파우파우 비치|帕乌帕乌海滩|Pau Pau Beach|パウパウビーチ | 조용한 스노클링 해변 | Quiet snorkelling beach | Pau Pau Beach
bl_z1 | P bl_saraswati palace -8.5059 115.2615 0.5 | 사라스와티 사원|萨拉斯瓦蒂神庙|Saraswati Temple|サラスワティ寺院 | 연꽃 연못 사원 | Lotus pond temple | Pura Taman Saraswati
bl_z1 | P bl_goagajah palace -8.5234 115.2870 0.75 | 고아 가자|象窟|Goa Gajah|ゴア・ガジャ | 코끼리 동굴 유적 | Elephant Cave ruins | Goa Gajah
bl_z2 | P bl_kecak night -8.8290 115.0850 1 | 울루와투 께짝 댄스|情人崖火舞|Uluwatu Kecak Dance|ケチャックダンス | 절벽 노을 공연 | Clifftop sunset dance | Uluwatu Kecak Fire Dance
qd_z3 | P qd_seafood food 36.0640 120.3800 1 | 칭다오 해산물 시장|青岛海鲜市场|Qingdao Seafood Market|青島海鮮市場 | 조개·꼬치 먹거리 | Clams and skewers | Yingkou Road Market Qingdao
qd_z1 | P qd_church2 palace 36.0670 120.3200 0.5 | 기독교당|基督教堂|Qingdao Protestant Church|基督教堂 | 독일식 시계탑 교회 | German-style church with clock tower | Qingdao Protestant Church
qd_z4 | P qd_jimo fun 36.3885 120.4630 1.5 | 지모 고성|即墨古城|Jimo Ancient Town|即墨古城 | 복원 옛 성읍 | Restored old walled town | Jimo Ancient City
pk_z3 | P pk_karon_view nature 7.7973 98.3022 0.5 | 카론 뷰포인트|卡伦观景点|Karon Viewpoint|カロン・ビューポイント | 세 해변 전망 | View over three bays | Karon Viewpoint
pk_z1 | P pk_freedom nature 7.8748 98.2756 3 | 프리덤 비치|自由海滩|Freedom Beach|フリーダムビーチ | 배로 가는 맑은 해변 | Clear beach reached by boat | Freedom Beach Phuket
pk_z2 | P pk_mookhaimarket food 7.8848 98.3892 1 | 푸켓 올드타운 먹거리|普吉老城美食|Phuket Old Town Food|プーケット旧市街グルメ | 미 홋켄·딤섬 아침 | Hokkien noodles and dim sum | Phuket Old Town
nk_z3 | P nk_ropeway fun 32.7587 129.8597 0.5 | 나가사키 로프웨이|长崎缆车|Nagasaki Ropeway|長崎ロープウェイ | 야경 전망대로 | Ropeway to the night view | Nagasaki Ropeway
nk_z2 | P nk_kasutera food 32.7450 129.8780 0.5 | 나가사키 카스텔라|长崎蛋糕|Nagasaki Castella|長崎カステラ | 카스텔라 노포 거리 | Castella bakeries | Hamanomachi Nagasaki
nk_z1 | P nk_huis fun 33.0862 129.7883 5 | 하우스텐보스|豪斯登堡|Huis Ten Bosch|ハウステンボス | 네덜란드 테마파크 | Dutch theme park | Huis Ten Bosch
hs_z1 | P hs_museum2 palace 34.3918 132.4521 1.5 | 히로시마 평화기념자료관|广岛和平纪念资料馆|Hiroshima Peace Memorial Museum|広島平和記念資料館 | 원폭 기록 박물관 | Atomic bomb museum | Hiroshima Peace Memorial Museum
hs_z3 | P hs_daishoin palace 34.2902 132.3193 1 | 다이쇼인|大圣院|Daisho-in Temple|大聖院 | 미센산 아래 절 | Temple below Mt Misen | Daishoin
hs_z2 | P hs_kure palace 34.2412 132.5559 2 | 구레 야마토 박물관|吴市大和博物馆|Yamato Museum, Kure|大和ミュージアム | 전함 모형 박물관 | Battleship model museum | Yamato Museum
kb_z4 | P kb_arima_food food 34.7993 135.2463 0.75 | 아리마 온천 거리 먹거리|有马温泉美食|Arima Onsen Street Food|有馬温泉食べ歩き | 탄산 센베이·고로케 | Carbonated crackers and croquettes | Arima Onsen
kb_z1 | P kb_sake palace 34.7086 135.2679 1.5 | 나다 사케 양조장 (기쿠마사무네)|滩五乡酒藏|Nada Sake Breweries|灘五郷 | 사케 양조 박물관·시음 | Sake brewery museum and tasting | Kiku-Masamune Sake Brewery Museum
kb_z3 | P kb_akashi nature 34.6166 135.0209 1 | 아카시 해협 대교|明石海峡大桥|Akashi Kaikyo Bridge|明石海峡大橋 | 세계 최장급 현수교 | One of the world's longest suspension bridges | Akashi Kaikyo Bridge
pt_z1 | P pt_artinparadise fun 12.9483 100.8898 1 | 아트 인 파라다이스|天堂艺术馆|Art in Paradise Pattaya|アート・イン・パラダイス | 착시 3D 미술관 | 3D illusion art museum | Art in Paradise Pattaya
pt_z3 | P pt_cartoon fun 12.7853 100.9143 4 | 콜롬비아 픽처스 아쿠아버스|哥伦比亚影业水上乐园|Columbia Pictures Aquaverse|コロンビア・ピクチャーズ・アクアバース | 영화 테마 워터파크 (옛 카툰 네트워크 아마존) | Film-themed water park (formerly Cartoon Network Amazone) | Columbia Pictures Aquaverse
pt_z1 | P pt_central shop 12.9347 100.8835 1.5 | 센트럴 파타야|中央芭提雅|Central Pattaya|セントラル・パタヤ | 해변 쇼핑몰 | Beachfront mall | Central Pattaya
dl_z2 | P dl_cable fun 11.9230 108.4434 1 | 달랏 케이블카|大叻缆车|Da Lat Cable Car|ダラット・ケーブルカー | 소나무숲 위 케이블카 | Cable car over pine forest | Robin Hill Cable Car
dl_z1 | P dl_domaine palace 11.9497 108.4301 1 | 도멘 드 마리 성당|玛丽修道院|Domaine de Marie Church|ドメーヌ・ド・マリー | 분홍 수도원 성당 | Pink convent church | Domaine de Marie
dl_z1 | P dl_clay fun 11.8829 108.4112 1 | 진흙 터널 (뚜옌럼)|泥巴隧道|Clay Tunnel|クレイトンネル | 진흙 조각 공원 | Clay sculpture park | Clay Tunnel Da Lat
ha_z2 | P ha_pola palace 35.2567 139.0212 1.5 | 폴라 미술관|宝丽来美术馆|Pola Museum of Art|ポーラ美術館 | 숲속 인상파 미술관 | Impressionist museum in the woods | Pola Museum of Art
ha_z1 | P ha_tenzan fun 35.2250 139.0920 1.5 | 하코네 당일 온천|箱根当日温泉|Hakone Day Onsen|箱根日帰り温泉 | 계곡 노천탕 | Valley open-air baths | Tenzan Onsen
ha_z3 | P ha_cedar nature 35.1967 139.0290 0.5 | 삼나무 가로수길|杉树林荫道|Old Cedar Avenue|箱根旧街道杉並木 | 옛 도카이도 삼나무길 | Old Tokaido cedar path | Hakone Cedar Avenue
nr_z1 | P nr_kofukuji_food food 34.6820 135.8084 0.5 | 나라 명물 먹거리|奈良名物|Nara Local Treats|奈良名物 | 감잎초밥·나라즈케 | Persimmon-leaf sushi and pickles | Sanjo Dori Nara
nr_z2 | P nr_horyuji palace 34.6140 135.7360 2 | 호류지|法隆寺|Horyu-ji|法隆寺 | 세계에서 가장 오래된 목조 건축 | World's oldest wooden buildings | Horyuji
nr_z2 | P nr_yakushiji palace 34.6686 135.7846 1 | 야쿠시지|药师寺|Yakushi-ji|薬師寺 | 붉은 회랑과 탑 | Red corridors and pagodas | Yakushiji
kz_z1 | P kz_museum2 palace 36.5577 136.6614 1 | 스즈키 다이세쓰관|铃木大拙馆|D.T. Suzuki Museum|鈴木大拙館 | 물거울 명상 건축 | Water-mirror architecture | DT Suzuki Museum
kz_z2 | P kz_oyama palace 36.5660 136.6530 0.5 | 오야마 신사|尾山神社|Oyama Shrine|尾山神社 | 스테인드글라스 신문 | Shrine gate with stained glass | Oyama Shrine
kz_z1 | P kz_curry food 36.5616 136.6569 0.5 | 가나자와 카레|金泽咖喱|Kanazawa Curry|金沢カレー | 진한 소스 카레 | Thick-sauce curry | Kanazawa
km_z1 | P km_museum2 palace 32.8055 130.7064 1 | 구마모토 성 혼마루 고텐|本丸御殿|Kumamoto Castle Honmaru Goten|本丸御殿 | 복원 궁전 | Restored palace hall | Kumamoto Castle Honmaru Palace
km_z2 | P km_amakusa nature 32.4585 130.1930 4 | 아마쿠사|天草|Amakusa Islands|天草 | 섬과 성당 · 돌고래 | Islands, churches and dolphins | Amakusa
yk_z1 | P yk_landmark nature 35.4546 139.6315 1 | 랜드마크 타워 스카이가든|地标塔空中花园|Landmark Tower Sky Garden|スカイガーデン | 69층 전망대 | 69th-floor observatory | Yokohama Landmark Tower
yk_z2 | P yk_marine palace 35.4467 139.6513 0.5 | 히카와마루|冰川丸|Hikawa Maru|氷川丸 | 옛 여객선 박물관 | Historic ocean liner | Hikawa Maru
mk_z1 | P mk_watsu nature 24.8405 125.1600 1 | 와이와이 해변 (사와다)|佐和田海滨|Sawada Beach|佐和田の浜 | 바위가 흩어진 얕은 바다 | Shallow sea dotted with rocks | Sawada no Hama
mk_z2 | P mk_imgya nature 24.7248 125.3583 1 | 임갸 마린가든|因加海洋花园|Imgya Marine Garden|イムギャーマリンガーデン | 스노클링 만 | Snorkelling cove | Imgya Marine Garden
zj_z1 | P zj_tianmen_cave nature 29.0507 110.4830 1 | 천문동|天门洞|Tianmen Cave|天門洞 | 산에 뚫린 큰 구멍 | Natural arch in the mountain | Tianmen Cave
zj_z2 | P zj_avatar nature 29.3452 110.4372 1 | 아바타 할렐루야산 (건곤주)|乾坤柱|Avatar Hallelujah Mountain|乾坤柱 | 영화 배경 바위 기둥 | Rock pillar of film fame | Qiankun Column
sd_z2 | P sd_oyster food 38.3684 141.0588 1 | 마쓰시마 굴구이|松岛烤牡蛎|Matsushima Grilled Oysters|松島焼き牡蠣 | 겨울 굴 오두막 | Winter oyster huts | Matsushima Kaigan
sd_z1 | P sd_mediatheque palace 38.2655 140.8655 0.5 | 센다이 미디어테크|仙台媒体中心|Sendai Mediatheque|せんだいメディアテーク | 이토 도요 건축 | Toyo Ito's landmark building | Sendai Mediatheque
sd_z3 | P sd_yamadera palace 38.3107 140.4355 3 | 야마데라|山寺|Yamadera|山寺 | 천 개 계단 절벽 절 | Cliffside temple of 1,000 steps | Yamadera
ml_z2 | P ml_bay_sunset night 14.5658 120.9840 1 | 마닐라 베이 노을 산책로|马尼拉湾日落|Manila Bay Sunset Walk|マニラ湾サンセット | 바다 노을 산책 | Bayside sunset walk | Manila Baywalk
ml_z4 | P ml_bgc_food food 14.5511 121.0501 1 | BGC 먹거리 (하이 스트리트)|BGC美食|BGC Dining|BGCグルメ | 신도시 식당가 | New-town dining | Bonifacio High Street
yf_z1 | P yf_kinrin_mist nature 33.2672 131.3678 0.5 | 유후인 마을 산책 (긴린코 아침 안개)|金鳞湖晨雾|Kinrinko Morning Mist|金鱗湖の朝霧 | 겨울 아침 물안개 | Winter morning mist | Kinrinko
yf_z1 | P yf_toyo fun 33.2629 131.3553 1 | 유후인 소바·디저트 거리|汤布院荞麦面|Yufuin Soba & Desserts|湯布院そば | 소바·푸딩 | Soba and puddings | Yufuin
sm_z2 | P sm_secret nature 9.4827 99.9948 1 | 시크릿 부다 가든|秘密佛园|Secret Buddha Garden|シークレット・ブッダ・ガーデン | 산속 조각 정원 | Hilltop sculpture garden | Secret Buddha Garden
sm_z1 | P sm_bophut night 9.5646 100.0213 1 | 보풋 해변 식당가|波普海滩|Bophut Beach Dining|ボプット | 해변 저녁 식당 | Beachfront dinners | Bophut Beach
bj_z1 | P bj_beihai nature 39.9264 116.3825 1.5 | 북해 공원|北海公园|Beihai Park|北海公園 | 흰 탑 호수 공원 | Lake park with White Dagoba | Beihai Park
bj_z4 | P bj_mutianyu nature 40.4345 116.5606 5 | 만리장성 무톈위|慕田峪长城|Mutianyu Great Wall|慕田峪長城 | 덜 붐비는 장성 · 케이블카 | Less crowded section with cable car | Mutianyu Great Wall
sa_z2 | P sa_lao_chai nature 22.3100 103.8700 3 | 라오짜이·따반 계단식 논|老寨|Lao Chai & Ta Van Rice Terraces|ラオチャイ | 계단식 논 트레킹 | Rice terrace trek | Lao Chai Sapa
sa_z4 | P sa_love nature 22.3500 103.7800 1 | 러브 폭포|爱情瀑布|Love Waterfall|ラブ滝 | 숲속 폭포 | Forest waterfall | Love Waterfall Sapa
tky_z1 | P tky_kusakabe palace 36.1462 137.2583 0.5 | 구사카베 민예관|日下部民艺馆|Kusakabe Folk Museum|日下部民藝館 | 상인 저택 | Merchant house museum | Kusakabe Folk Museum
tky_z3 | P tky_shiroyama nature 36.2603 136.9070 0.5 | 시라카와고 전망대|白川乡展望台|Shirakawa-go Viewpoint|白川郷展望台 | 합장촌 전경 | View over the thatched village | Shiroyama Viewpoint
mz_z4 | P mz_takachiho_boat fun 32.7018 131.3009 1 | 다카치호 협곡 보트|高千穗峡游船|Takachiho Gorge Boat|高千穂峡ボート | 폭포 아래 보트 · 예약 | Rowboat under the falls; booking | Takachiho Gorge
mz_z1 | P mz_aeon shop 31.9150 131.4300 1.5 | 미야자키 시내 쇼핑 (다치바나 거리)|宫崎橘通|Tachibana-dori Shopping|橘通り | 시내 쇼핑 거리 | Downtown shopping street | Tachibana Dori Miyazaki
smn_z2 | P smn_kanmon_walk fun 33.9655 130.9561 1 | 간몬 해저 보행 터널|关门海底人行隧道|Kanmon Pedestrian Tunnel|関門トンネル人道 | 걸어서 혼슈-규슈 | Walk under the strait between islands | Kanmon Tunnel Pedestrian
smn_z4 | P smn_kozanji palace 33.9961 130.9820 0.5 | 고잔지|功山寺|Kozanji Temple|功山寺 | 국보 불전 | National-treasure Buddha hall | Kozanji
smn_z1 | P smn_fugu food 33.9566 130.9458 1 | 시모노세키 복어 요리|下关河豚|Shimonoseki Fugu|下関ふぐ | 복어 회·전골 | Fugu sashimi and hot pot | Karato Shimonoseki
cl_z1 | P cl_sisig food 15.1800 120.5500 1 | 클락 먹거리 (앙헬레스 시시그)|安吉利斯西西格|Angeles Sisig|アンヘレス・シシグ | 시시그 원조 도시 | Birthplace of sisig | Angeles City
bh_z2 | P bh_bloodcompact palace 9.6275 123.8792 0.25 | 혈맹 기념비|血盟纪念碑|Blood Compact Shrine|血盟記念碑 | 스페인-보홀 맹약 기념 | Spanish-Boholano pact monument | Blood Compact Shrine
tk_z1 | P tk_kanda palace 35.7019 139.7677 0.5 | 간다 묘진|神田明神|Kanda Myojin|神田明神 | 아키하바라 옆 신사 | Shrine next to Akihabara | Kanda Myojin
tk_z1 | P tk_nezu palace 35.7200 139.7607 0.75 | 네즈 신사|根津神社|Nezu Shrine|根津神社 | 붉은 도리이 터널 · 봄 철쭉 | Torii tunnel and spring azaleas | Nezu Shrine
tk_z1 | P tk_rikugien nature 35.7334 139.7463 1 | 리쿠기엔|六义园|Rikugien Garden|六義園 | 에도 시대 회유식 정원 | Edo-period stroll garden | Rikugien
tk_z6 | P tk_hamarikyu nature 35.6602 139.7638 1 | 하마리큐 정원|滨离宫恩赐庭园|Hama-rikyu Gardens|浜離宮恩賜庭園 | 바닷물 연못 정원·찻집 | Tidal-pond garden with teahouse | Hamarikyu Gardens
tk_z2 | P tk_roppongi nature 35.6604 139.7291 1 | 롯폰기 힐스 전망대|六本木新城展望台|Roppongi Hills Tokyo City View|東京シティビュー | 도시 전망대·미술관 | City view and art museum | Tokyo City View Roppongi Hills
tk_z3 | P tk_ghibli palace 35.6963 139.5705 2 | 지브리 미술관|吉卜力美术馆|Ghibli Museum|三鷹の森ジブリ美術館 | 예약제 애니메이션 미술관 | Animation museum, tickets in advance | Ghibli Museum Mitaka
tk_z2 | P tk_gotokuji palace 35.6485 139.6473 0.5 | 고토쿠지 (마네키네코 절)|豪德寺|Gotokuji Temple|豪徳寺 | 복고양이 인형 절 | Temple of beckoning cats | Gotokuji
os_z2 | P os_castle_park nature 34.6865 135.5272 1 | 오사카성 공원 매화숲|大阪城公园梅林|Osaka Castle Park Plum Grove|大阪城梅林 | 2~3월 매화 | Plum blossoms in Feb–Mar | Osaka Castle Park
os_z2 | P os_nakazakicho shop 34.7072 135.5056 1 | 나카자키초|中崎町|Nakazakicho|中崎町 | 옛 골목 카페·잡화 | Old lanes of cafés and shops | Nakazakicho
os_z1 | P os_takoyaki food 34.6690 135.5016 0.5 | 도톤보리 다코야키·구시카쓰|道顿堀章鱼烧|Dotonbori Takoyaki & Kushikatsu|たこ焼き・串カツ | 오사카 명물 길거리 음식 | Osaka street food classics | Dotonbori
os_z3 | P os_cupnoodle palace 34.8181 135.4267 1 | 컵누들 뮤지엄 오사카 이케다|方便面博物馆大阪|Cupnoodles Museum Osaka Ikeda|カップヌードルミュージアム大阪池田 | 라면 만들기 체험 | Make your own noodles | Cupnoodles Museum Osaka Ikeda
ky_z3 | P ky_sagano fun 35.0185 135.6808 1 | 사가노 토롯코 열차|嵯峨野观光小火车|Sagano Romantic Train|嵯峨野トロッコ列車 | 계곡 따라 관광열차 | Scenic train along the gorge | Sagano Romantic Train
ky_z3 | P ky_hozugawa fun 35.0172 135.5869 2 | 호즈강 뱃놀이|保津川漂流|Hozugawa River Boat Ride|保津川下り | 계곡 나룻배 | Traditional boat down the gorge | Hozugawa River Boat Ride
ky_z1 | P ky_kenninji palace 35.0003 135.7737 0.75 | 겐닌지|建仁寺|Kennin-ji|建仁寺 | 풍신뇌신도·쌍룡 천장 | Wind and thunder gods screen | Kenninji
ky_z1 | P ky_heian palace 35.0161 135.7829 0.75 | 헤이안 신궁|平安神宫|Heian Shrine|平安神宮 | 큰 붉은 도리이 | Giant red torii gate | Heian Jingu
ky_z4 | P ky_daitokuji palace 35.0422 135.7442 1 | 다이토쿠지|大德寺|Daitoku-ji|大徳寺 | 선종 탑두 사원 정원 | Zen sub-temple gardens | Daitokuji
ky_z5 | P ky_aquarium fun 34.9876 135.7479 1.5 | 교토 수족관|京都水族馆|Kyoto Aquarium|京都水族館 | 장수도롱뇽 수족관 | Aquarium with giant salamanders | Kyoto Aquarium
fk_z1 | P fk_hakata_ramen food 33.5900 130.4199 0.75 | 하카타 돈코쓰 라멘|博多豚骨拉面|Hakata Tonkotsu Ramen|博多豚骨ラーメン | 진한 돼지뼈 라멘 | Rich pork-bone ramen | Hakata Station
fk_z2 | P fk_motsunabe food 33.5903 130.3998 1 | 모쓰나베·미즈타키|内脏火锅|Motsunabe & Mizutaki|もつ鍋・水炊き | 후쿠오카 전골 요리 | Fukuoka hot pots | Tenjin Fukuoka
fk_z2 | P fk_shofukuji palace 33.5960 130.4120 0.5 | 쇼후쿠지|圣福寺|Shofukuji Temple|聖福寺 | 일본 최초 선종 사원 | Japan's first Zen temple | Shofukuji
fk_z1 | P fk_umi palace 33.6175 130.4153 1 | 하코자키구|筥崎宫|Hakozaki Shrine|筥崎宮 | 큰 하치만 신사 | Major Hachiman shrine | Hakozakigu
fk_z1 | P fk_uminonakamichi nature 33.6626 130.3557 3 | 우미노나카미치 해변공원|海之中道海滨公园|Uminonakamichi Seaside Park|海の中道海浜公園 | 꽃밭·동물 해변공원 | Seaside park with flowers and animals | Uminonakamichi Seaside Park
tp_z1 | P tp_jianguo food 25.0360 121.5370 0.75 | 젠궈 주말 꽃·옥 시장|建国假日花市|Jianguo Holiday Flower & Jade Market|建国假日花市 | 주말 고가 아래 시장 | Weekend market under the overpass | Jianguo Holiday Flower Market
tp_z1 | P tp_beef food 25.0300 121.5300 0.75 | 우육면 (타이베이 명물)|牛肉面|Taiwanese Beef Noodles|牛肉麺 | 대만 대표 국수 | Taiwan's signature noodle soup | Yongkang Street Beef Noodles
tp_z1 | P tp_xiaolongbao food 25.0325 121.5297 0.75 | 융캉제 소룡포·망고빙수|永康街小笼包|Yongkang Street Dumplings & Mango Ice|永康街小籠包 | 소룡포와 망고빙수 | Soup dumplings and mango shaved ice | Yongkang Street
tp_z4 | P tp_fishermans nature 25.1836 121.4083 1 | 단수이 위런마터우 (어인부두)|渔人码头|Tamsui Fisherman's Wharf|淡水漁人碼頭 | 연인교 노을 | Lover's Bridge at sunset | Tamsui Fisherman's Wharf
tp_z4 | P tp_fortsantodomingo palace 25.1750 121.4330 0.75 | 홍마오청 (산토도밍고 요새)|红毛城|Fort San Domingo|紅毛城 | 붉은 옛 요새 | Red colonial fort | Fort San Domingo
hk_z1 | P hk_skyline nature 22.3033 114.1604 1 | 스카이 100 전망대|天际100|Sky100 Observation Deck|スカイ100 | ICC 100층 전망대 | 100th-floor observatory | Sky100
hk_z1 | P hk_kowloonpark nature 22.3005 114.1701 0.75 | 구룡 공원|九龙公园|Kowloon Park|九龍公園 | 도심 공원 | City park | Kowloon Park
hk_z2 | P hk_dimsum food 22.2847 114.1580 1 | 홍콩 딤섬 (얌차)|港式饮茶|Hong Kong Dim Sum|飲茶 | 아침 딤섬 문화 | Morning dim sum culture | Central Hong Kong
hk_z2 | P hk_eggwaffle food 22.2794 114.1829 0.5 | 에그와플·밀크티|鸡蛋仔奶茶|Egg Waffles & Milk Tea|鶏蛋仔とミルクティー | 홍콩 길거리 간식 | Street snacks | Causeway Bay
hk_z3 | P hk_flower nature 22.3250 114.1714 0.5 | 꽃시장·새 공원|花墟雀鸟花园|Flower Market & Bird Garden|フラワーマーケット | 꽃 거리와 새 정원 | Flower street and bird garden | Flower Market Road
bk_z1 | P bk_suthat palace 13.7502 100.5003 0.75 | 왓 수탓·대형 그네|苏泰寺大秋千|Wat Suthat & Giant Swing|ワット・スタット | 붉은 대형 그네 | Giant red swing | Wat Suthat
bk_z3 | P bk_padthai food 13.7507 100.5041 0.5 | 팟타이·똠얌꿍 (태국 명물)|泰式炒河粉|Pad Thai & Tom Yum|パッタイ | 태국 대표 음식 | Thai classics | Maha Chai Road Bangkok
bk_z1 | P bk_rattanakosin palace 13.7561 100.5038 1 | 라따나꼬신 전시관|拉达那哥欣展览馆|Rattanakosin Exhibition Hall|ラタナコーシン展示館 | 방콕 역사 전시 | Bangkok history exhibits | Nitasrattanakosin
bk_z3 | P bk_sky night 13.7215 100.5169 0.75 | 시로코 루프탑 (르부아)|天空酒吧|Sky Bar at Lebua|スカイバー | 고층 루프탑 야경 | High-rise rooftop night view | Lebua State Tower
sg_z2 | P sg_kampong nature 1.3023 103.8597 0.5 | 캄퐁 글람|甘榜格南|Kampong Glam|カンポン・グラム | 아랍 거리 벽화 골목 | Arab Street murals | Kampong Glam
sg_z2 | P sg_chili food 1.2800 103.8437 1 | 칠리크랩·치킨라이스|辣椒螃蟹鸡饭|Chilli Crab & Chicken Rice|チリクラブ | 싱가포르 대표 음식 | Singapore classics | Chinatown Singapore
sg_z1 | P sg_fortcanning nature 1.2940 103.8460 1 | 포트 캐닝 공원|福康宁公园|Fort Canning Park|フォート・カニング公園 | 언덕 역사 공원 · 나선 계단 | Hilltop history park | Fort Canning Park
sg_z1 | P sg_southern nature 1.2761 103.8154 2 | 서던 리지스·헨더슨 웨이브|亨德森波浪桥|Southern Ridges & Henderson Waves|ヘンダーソン・ウェーブ | 나무 물결 다리 산책 | Wavy wooden bridge trail | Henderson Waves
sp_z1 | P sp_soupcurry food 43.0581 141.3551 0.75 | 삿포로 수프카레|札幌汤咖喱|Sapporo Soup Curry|スープカレー | 채소 듬뿍 수프카레 | Soup curry with vegetables | Sapporo Soup Curry
sp_z1 | P sp_jingisukan food 43.0560 141.3530 1 | 징기스칸 (양고기 구이)|成吉思汗烤羊肉|Jingisukan Lamb BBQ|ジンギスカン | 홋카이도 양고기 구이 | Hokkaido grilled lamb | Susukino Jingisukan
sp_z1 | P sp_okurayama nature 43.0508 141.2859 1 | 오쿠라야마 전망대|大仓山展望台|Okurayama Ski Jump Stadium|大倉山ジャンプ競技場 | 스키점프대 위 전망 | View from the ski jump | Okurayama Observatory
sp_z3 | P sp_tenguyama nature 43.1779 140.9752 1 | 덴구야마 로프웨이|天狗山缆车|Mt Tengu Ropeway|天狗山ロープウェイ | 오타루 야경 | Otaru night view | Tenguyama Ropeway
ok_z1 | P ok_shuri_soba food 26.2127 127.6900 0.75 | 오키나와 소바|冲绳荞麦面|Okinawa Soba|沖縄そば | 돼지고기 얹은 국수 | Noodles topped with pork | Naha Okinawa Soba
ok_z2 | P ok_sefa palace 26.1734 127.8274 1 | 세화우타키|斋场御岳|Sefa-utaki|斎場御嶽 | 류큐 성지 · 세계유산 | Sacred Ryukyu site, World Heritage | Sefa Utaki
ok_z2 | P ok_okinawaworld fun 26.1398 127.7490 2 | 오키나와 월드 (교쿠센도)|冲绳世界玉泉洞|Okinawa World Gyokusendo Cave|おきなわワールド | 종유굴과 민속 마을 | Limestone cave and folk village | Okinawa World
ok_z3 | P ok_kourijima nature 26.7000 128.0230 1 | 고우리섬 하트록|古宇利岛心形石|Kouri Island Heart Rock|ハートロック | 하트 모양 바위 해변 | Heart-shaped rock beach | Heart Rock Kouri
ng_z2 | P ng_tebasaki food 35.1694 136.9086 0.75 | 데바사키 (나고야 닭날개)|名古屋鸡翅|Tebasaki Chicken Wings|手羽先 | 나고야 명물 닭날개 | Nagoya chicken wings | Sakae Nagoya
ng_z3 | P ng_shirotori nature 35.1259 136.9008 0.5 | 시라토리 정원|白鸟庭园|Shirotori Garden|白鳥庭園 | 일본식 회유 정원 | Japanese stroll garden | Shirotori Garden
ng_z1 | P ng_inuyama palace 35.3883 136.9393 2 | 이누야마성|犬山城|Inuyama Castle|犬山城 | 국보 천수각 · 옛 거리 | National-treasure keep and old town | Inuyama Castle
ng_z1 | P ng_ghibli fun 35.1751 137.0888 3 | 지브리 파크|吉卜力公园|Ghibli Park|ジブリパーク | 예약제 지브리 테마 공원 | Ghibli park, tickets in advance | Ghibli Park
hd_z1 | P hd_kaisendon food 41.7722 140.7248 0.75 | 하코다테 해산물 덮밥|函馆海鲜盖饭|Hakodate Seafood Bowls|函館海鮮丼 | 성게·연어알 덮밥 | Sea urchin and salmon roe bowls | Hakodate Morning Market
hd_z2 | P hd_onuma nature 41.9854 140.6570 3 | 오누마 국정공원|大沼国定公园|Onuma Quasi-National Park|大沼国定公園 | 호수와 고마가타케 | Lakes and Mt Komagatake | Onuma Park
bp_z1 | P bp_kannawa_steam nature 33.3157 131.4741 0.5 | 간나와 김 오르는 거리|铁轮蒸汽街|Kannawa Steam Streets|鉄輪の湯けむり | 온천 증기 골목 | Steam-filled lanes | Kannawa Onsen
bp_z1 | P bp_tatsumaki nature 33.3270 131.4794 0.25 | 다쓰마키 지고쿠|龙卷地狱|Tatsumaki Jigoku|龍巻地獄 | 간헐천 | Geyser | Tatsumaki Jigoku
bp_z2 | P bp_suginoi fun 33.2841 131.4729 2 | 스기노이 호텔 아쿠아가든|杉乃井|Suginoi Aqua Garden|杉乃井ホテル | 분수 쇼 온천 | Hot spring with fountain show | Suginoi Hotel
my_z2 | P my_shiki palace 33.8497 132.7870 0.5 | 시키 기념 박물관|子规纪念博物馆|Shiki Memorial Museum|子規記念博物館 | 하이쿠 시인 박물관 | Haiku poet museum | Shiki Memorial Museum
my_z2 | P my_iyo food 33.8398 132.7508 0.5 | 에히메 귤 주스 가게|爱媛橘子汁|Ehime Mikan Juice|愛媛みかんジュース | 귤 주스 수도꼭지 | Mikan juice taps | Matsuyama Station
my_z3 | P my_shimanami nature 34.1000 133.0000 4 | 시마나미 해도 자전거길|岛波海道|Shimanami Kaido|しまなみ海道 | 섬 다리 자전거 길 | Island-hopping bike route | Shimanami Kaido Imabari
kg_z1 | P kg_kurobuta food 31.5901 130.5546 1 | 가고시마 흑돼지 샤브샤브|黑猪涮锅|Kagoshima Kurobuta Shabu|黒豚しゃぶしゃぶ | 흑돼지 전골 | Black pork hot pot | Tenmonkan Kagoshima
kg_z2 | P kg_shoko palace 31.6173 130.5763 0.5 | 쇼코슈세이칸|尚古集成馆|Shoko Shuseikan|尚古集成館 | 근대 산업 유산 | Industrial heritage museum | Shoko Shuseikan
kg_z4 | P kg_ikeda nature 31.2349 130.5638 1 | 이케다호|池田湖|Lake Ikeda|池田湖 | 칼데라 호수와 가이몬다케 | Caldera lake with Kaimondake | Lake Ikeda
sz_z1 | P sz_hamamatsu food 34.7036 137.7349 1 | 하마마쓰 장어·교자|滨松鳗鱼饺子|Hamamatsu Unagi & Gyoza|浜松うなぎ・餃子 | 장어덮밥과 교자 | Eel rice and gyoza | Hamamatsu Station
sz_z3 | P sz_shiraito nature 35.3130 138.5872 1 | 시라이토 폭포|白丝瀑布|Shiraito Falls|白糸の滝 | 실처럼 퍼지는 폭포 | Silky curtain waterfall | Shiraito Falls
sz_z1 | P sz_mishima nature 35.1501 138.9827 1 | 미시마 스카이워크|三岛天空步道|Mishima Skywalk|三島スカイウォーク | 후지산 보이는 현수교 | Suspension bridge with Fuji views | Mishima Skywalk
tm_z4 | P tm_angel nature 34.4776 134.1886 1 | 엔젤로드 (쇼도시마)|天使之路|Angel Road, Shodoshima|エンジェルロード | 썰물 때 열리는 모래길 | Sandbar path at low tide | Angel Road Shodoshima
tm_z2 | P tm_benesse palace 34.4452 133.9907 1.5 | 베네세 하우스 뮤지엄|倍乐生之家|Benesse House Museum|ベネッセハウス | 바다 위 미술관 | Seaside art museum | Benesse House Museum
tm_z1 | P tm_bukkake food 34.3426 134.0465 0.5 | 붓카케 우동|拌乌冬|Bukkake Udon|ぶっかけうどん | 차가운 국물 우동 | Udon with cold broth | Takamatsu
kh_z1 | P kh_shoushan nature 22.6420 120.2656 1 | 서우산 원숭이 산|寿山|Shoushan|寿山 | 원숭이와 항구 전망 | Monkeys and harbour views | Shoushan National Nature Park
kh_z2 | P kh_british palace 22.6185 120.2660 0.75 | 옛 영국 영사관|打狗英国领事馆|Former British Consulate at Takow|打狗英国領事館 | 바다 보이는 붉은 벽돌 건물 | Red-brick consulate with sea views | British Consulate at Takow
kh_z2 | P kh_music palace 22.6184 120.2921 0.5 | 가오슝 뮤직센터|高雄流行音乐中心|Kaohsiung Music Center|高雄流行音楽センター | 항구 공연장 건축 | Harbour music venue | Kaohsiung Music Center
tc_z1 | P tc_bubbletea food 24.1498 120.6643 0.5 | 버블티 원조 도시|珍珠奶茶发源地|Birthplace of Bubble Tea|タピオカミルクティー発祥 | 버블티 발상지 찻집 | Original bubble tea houses | Chun Shui Tang Taichung
tc_z4 | P tc_lukang palace 24.0563 120.4326 2 | 루강 옛 거리|鹿港老街|Lukang Old Street|鹿港老街 | 옛 항구 마을 · 사원 | Old port town and temples | Lukang Old Street
mc_z1 | P mc_porkchop food 22.1550 113.5560 0.5 | 쭈빠빠오 (포크촙 번)|猪扒包|Pork Chop Bun|ポークチョップバーガー | 마카오 명물 빵 | Macau pork chop bun | Taipa Village
mc_z1 | P mc_stdominic palace 22.1948 113.5404 0.5 | 성 도미니크 성당|玫瑰堂|St Dominic's Church|聖ドミニコ教会 | 노란 바로크 성당 | Yellow baroque church | St Dominic's Church Macau
mc_z2 | P mc_houses palace 22.1539 113.5597 0.5 | 타이파 주택 박물관|龙环葡韵|Taipa Houses Museum|タイパ・ハウス博物館 | 민트색 포르투갈 주택 | Mint-green Portuguese houses | Taipa Houses Museum
sh_z1 | P sh_bundnight night 31.2353 121.4876 1 | 와이탄 야경 (푸둥 쪽 전망)|外滩夜景|The Bund Night View|外灘夜景 | 강 건너 마천루 야경 | Skyline across the river at night | The Bund
sh_z2 | P sh_aquarium fun 31.2426 121.4973 1.5 | 상하이 해양수족관|上海海洋水族馆|Shanghai Ocean Aquarium|上海海洋水族館 | 해저 터널 수족관 | Aquarium with underwater tunnel | Shanghai Ocean Aquarium
sh_z1 | P sh_disney fun 31.1463 121.6563 6 | 상하이 디즈니랜드|上海迪士尼乐园|Shanghai Disneyland|上海ディズニーランド | 테마파크 | Theme park | Shanghai Disneyland
dn_z4 | P dn_japanbridge palace 15.8770 108.3260 0.25 | 내원교 (일본교)|来远桥|Japanese Covered Bridge|来遠橋 | 호이안 상징 다리 | Hoi An's symbol bridge | Japanese Covered Bridge Hoi An
dn_z1 | P dn_miquang food 16.0716 108.2093 0.5 | 미꽝 (다낭 국수)|广南面|Mi Quang Noodles|ミークアン | 중부 비빔 국수 | Central Vietnam noodles | Da Nang
dn_z1 | P dn_asia fun 16.0412 108.2264 2 | 아시아 파크 (선월드)|亚洲公园|Asia Park (Sun World Danang Wonders)|アジアパーク | 관람차 놀이공원 | Ferris wheel amusement park | Asia Park Da Nang
nt_z1 | P nt_tower palace 12.2406 109.1969 0.5 | 나트랑 탑 땀 (침향탑)|沉香塔|Tram Huong Tower|沈香タワー | 해변 연꽃 모양 탑 | Lotus-shaped beach tower | Tram Huong Tower
nt_z1 | P nt_oceanography palace 12.2070 109.2150 1 | 국립 해양학 박물관|海洋博物馆|National Oceanographic Museum|国立海洋学博物館 | 바다 생물 표본 | Marine specimens | National Oceanographic Museum Nha Trang
hn_z1 | P hn_bunbo food 21.0300 105.8490 0.5 | 분짜 (하노이 명물)|烤肉米线|Bun Cha|ブンチャー | 숯불 고기 쌀국수 | Grilled pork with noodles | Hanoi Old Quarter
hn_z1 | P hn_longbien nature 21.0432 105.8584 0.5 | 롱비엔 다리|龙编桥|Long Bien Bridge|ロンビエン橋 | 프랑스 시대 철교 | French-era iron bridge | Long Bien Bridge
hc_z1 | P hc_comtam food 10.7720 106.6980 0.5 | 껌땀 (쌀밥 정식)|碎米饭|Com Tam|コムタム | 부서진 쌀 돼지갈비 밥 | Broken rice with grilled pork | Ho Chi Minh City
hc_z1 | P hc_tao_dan nature 10.7745 106.6928 0.5 | 따오단 공원|苏丹公园|Tao Dan Park|タオダン公園 | 아침 새 시장 공원 | Park with a morning bird market | Tao Dan Park
pq_z2 | P pq_pepper food 10.2494 104.0202 0.5 | 후추 농장|胡椒园|Pepper Farm|胡椒農園 | 푸꾸옥 후추 | Phu Quoc pepper | Phu Quoc Pepper Farm
pq_z1 | P pq_starfish nature 10.3661 103.9323 1 | 불가사리 해변 (람박)|海星海滩|Rach Vem Starfish Beach|スターフィッシュビーチ | 얕은 바다 불가사리 · 만지지 않기 | Starfish shallows; please don't touch | Rach Vem
cm_z2 | P cm_maya shop 18.8024 98.9673 1.5 | 마야 쇼핑센터|MAYA购物中心|Maya Lifestyle Shopping Center|マヤ・ショッピングセンター | 님만 쇼핑몰 | Nimman mall | Maya Chiang Mai
cm_z1 | P cm_watumong palace 18.7831 98.9526 1 | 왓 우몽 (동굴 사원)|乌蒙寺|Wat Umong|ワット・ウモーン | 숲속 터널 사원 | Forest tunnel temple | Wat Umong
cm_z1 | P cm_baansan shop 18.7767 98.9483 1 | 반캉왓 예술 마을|班康瓦艺术村|Baan Kang Wat|バーン・カーン・ワット | 공방 마을 | Artisan village | Baan Kang Wat
cb_z2 | P cb_colon shop 10.2964 123.8985 0.5 | 콜론 스트리트|科隆街|Colon Street|コロン通り | 필리핀에서 가장 오래된 거리 | Oldest street in the Philippines | Colon Street Cebu
cb_z2 | P cb_casa palace 10.2998 123.9050 0.5 | 카사 고로르도 박물관|戈罗多之家|Casa Gorordo Museum|カーサ・ゴロルド博物館 | 스페인 시대 저택 | Spanish-era house | Casa Gorordo Museum
bh_z2 | P bh_loboc_cruise food 9.6357 124.0303 1.5 | 로복강 런치 크루즈|罗博克河午餐游船|Loboc River Lunch Cruise|ロボック川ランチクルーズ | 배 위 뷔페 | Buffet on a river boat | Loboc River Cruise
bh_z3 | P bh_hanging fun 9.6500 124.0600 0.25 | 대나무 흔들다리|竹吊桥|Hanging Bamboo Bridge|竹の吊り橋 | 강 위 대나무 다리 | Bamboo bridge over the river | Sevilla Hanging Bridge
kl_z1 | P kl_aquaria fun 3.1533 101.7131 1.5 | 아쿠아리아 KLCC|吉隆坡水族馆|Aquaria KLCC|アクアリアKLCC | 도심 수족관 | City aquarium | Aquaria KLCC
kl_z3 | P kl_islamic palace 3.1415 101.6899 1.5 | 이슬람 미술관|伊斯兰艺术馆|Islamic Arts Museum|イスラム美術館 | 이슬람 공예 박물관 | Islamic arts museum | Islamic Arts Museum Malaysia
kl_z2 | P kl_nasilemak food 3.1461 101.7115 0.5 | 나시르막·로티차나이|椰浆饭|Nasi Lemak & Roti Canai|ナシレマ | 말레이시아 대표 아침 | Malaysian breakfast classics | Bukit Bintang
kk_z1 | P kk_jesselton palace 5.9899 116.0792 0.5 | 제셀턴 포인트|杰斯顿码头|Jesselton Point|ジェッセルトン・ポイント | 섬 배 터미널 | Island ferry terminal | Jesselton Point
kk_z4 | P kk_mari palace 5.9737 116.2038 2 | 마리마리 문화 마을|马里马里文化村|Mari Mari Cultural Village|マリマリ文化村 | 보르네오 부족 문화 | Borneo tribal culture | Mari Mari Cultural Village
gm_z3 | P gm_chamorro_food food 13.4750 144.7530 1 | 차모로 빌리지 수요 야시장|查莫罗夜市|Chamorro Village Wednesday Night Market|チャモロ・ナイトマーケット | 수요일 밤 바비큐 | Wednesday night BBQ market | Chamorro Village
gm_z1 | P gm_tumon_food food 13.5149 144.8044 1 | 괌 바비큐 (레드라이스)|关岛烧烤|Guam BBQ & Red Rice|グアムBBQ | 차모로식 바비큐 | Chamorro-style barbecue | Tumon Guam
sn_z1 | P sn_food food 15.2110 145.7180 1 | 사이판 바비큐·해산물|塞班烧烤|Saipan BBQ & Seafood|サイパンBBQ | 해변 바비큐 | Beach barbecue | Garapan Saipan
bl_z1 | P bl_babiguling food -8.5070 115.2620 0.75 | 바비굴링 (돼지 통구이)|烤乳猪|Babi Guling|バビグリン | 발리 명물 | Bali specialty | Ubud
bl_z3 | P bl_canggu nature -8.6600 115.1307 1.5 | 짱구 해변|仓古海滩|Canggu Beach|チャングービーチ | 서핑·카페 마을 | Surf and café village | Canggu Beach
bl_z2 | P bl_gwk palace -8.8104 115.1668 1.5 | GWK 문화공원|GWK文化公园|Garuda Wisnu Kencana Park|GWK文化公園 | 거대 가루다 동상 | Giant Garuda statue | Garuda Wisnu Kencana
qd_z2 | P qd_beerfest fun 36.0790 120.3426 1 | 칭다오 맥주 박물관 시음|青岛啤酒博物馆|Tsingtao Beer Tasting|青島ビール試飲 | 생맥주 시음 | Fresh beer tasting | Tsingtao Beer Museum
qd_z3 | P qd_shilaoren nature 36.0930 120.4599 1 | 스라오런 해수욕장|石老人海水浴场|Shilaoren Beach|石老人海水浴場 | 바다 바위 해변 | Beach with a sea stack | Shilaoren Beach
pk_z3 | P pk_naiharn nature 7.7757 98.3058 1 | 나이한 비치|奈汉海滩|Nai Harn Beach|ナイハーンビーチ | 조용한 남쪽 해변 | Quiet southern beach | Nai Harn Beach
pk_z1 | P pk_seafood food 7.8914 98.3015 1 | 빠통 해산물 시장 (반잔)|班赞海鲜市场|Banzaan Fresh Market Seafood|バンザン市場 | 해산물 골라 요리 | Pick-and-cook seafood | Banzaan Market
nk_z4 | P nk_urakami palace 32.7762 129.8684 0.5 | 우라카미 천주당|浦上天主堂|Urakami Cathedral|浦上天主堂 | 붉은 벽돌 성당 | Red-brick cathedral | Urakami Cathedral
nk_z2 | P nk_sofukuji palace 32.7430 129.8840 0.5 | 소후쿠지|崇福寺|Sofukuji Temple|崇福寺 | 중국풍 붉은 절 | Chinese-style red temple | Sofukuji
hs_z2 | P hs_tsukemen food 34.3972 132.4760 0.5 | 히로시마 쓰케멘·굴|广岛蘸面|Hiroshima Tsukemen & Oysters|広島つけ麺・牡蠣 | 매운 쓰케멘과 굴 | Spicy dipping noodles and oysters | Hiroshima
hs_z3 | P hs_momiji nature 34.2938 132.3250 1 | 모미지다니 공원|红叶谷公园|Momijidani Park|紅葉谷公園 | 단풍 계곡 | Maple valley | Momijidani Park
kb_z2 | P kb_weathercock palace 34.7014 135.1895 0.5 | 풍향계의 집|风见鸡馆|Weathercock House|風見鶏の館 | 기타노 대표 이진칸 | Signature western house | Kazamidori no Yakata
kb_z1 | P kb_sobameshi food 34.6900 135.1900 0.5 | 소바메시·아카시야키|炒面饭|Sobameshi & Akashiyaki|そばめし・明石焼き | 고베 명물 | Kobe local dishes | Nagata Kobe
br_z1 | P br_bulalo food 11.9611 121.9252 1 | 보라카이 망고 셰이크·해산물|长滩芒果冰沙|Boracay Mango Shakes & Seafood|ボラカイ・マンゴーシェイク | 해변 간식 | Beach snacks | D'Mall Boracay
br_z3 | P br_ilig nature 11.9943 121.9253 1 | 일리그 일리간 해변|伊利格伊利甘海滩|Ilig-Iligan Beach|イリグイリガン・ビーチ | 조용한 동쪽 해변 | Quiet east beach | Ilig Iligan Beach
pt_z2 | P pt_khaokheow fun 13.2135 101.0612 4 | 카오키여우 오픈 주|绿山动物园|Khao Kheow Open Zoo|カオキアオ動物園 | 넓은 개방형 동물원 | Large open zoo | Khao Kheow Open Zoo
pt_z1 | P pt_mimosa fun 12.8398 100.9124 1 | 미모사 파타야|米莫萨|Mimosa Pattaya|ミモザ・パタヤ | 유럽풍 테마 거리 | European-style theme village | Mimosa Pattaya
dl_z1 | P dl_avocado food 11.9435 108.4372 0.5 | 아보카도 아이스크림·두유|牛油果冰淇淋|Avocado Ice Cream & Soy Milk|アボカドアイス | 달랏 야시장 간식 | Night market treats | Da Lat Market
dl_z3 | P dl_valley nature 11.9782 108.4499 1 | 사랑의 계곡|爱情谷|Valley of Love|愛の谷 | 호수 공원 | Lakeside park | Valley of Love Da Lat
ha_z1 | P ha_kowakien fun 35.2394 139.0452 2 | 고와키엔 유넷산|小涌园|Hakone Kowakien Yunessun|箱根小涌園ユネッサン | 수영복 온천 테마파크 | Swimsuit hot spring park | Yunessun
nr_z1 | P nr_deer food 34.6829 135.8546 0.25 | 사슴 센베이|鹿仙贝|Deer Crackers|鹿せんべい | 사슴 먹이 과자 | Crackers for the deer | Nara Park
kz_z2 | P kz_samurai palace 36.5641 136.6500 0.5 | 노무라 가문 무사 저택|野村家|Nomura Samurai House|武家屋敷跡野村家 | 정원 있는 무사 집 | Samurai house with garden | Nomura Samurai House
km_z1 | P km_kamitori shop 32.8045 130.7109 1 | 가미토리 상점가|上通商店街|Kamitori Arcade|上通 | 지붕 상점가 | Covered arcade | Kamitori Kumamoto
yk_z2 | P yk_gaikoku palace 35.4379 139.6509 0.75 | 야마테 서양관|山手西洋馆|Yamate Western Houses|山手西洋館 | 언덕 위 서양 주택 | Western houses on the bluff | Yamate Bluff
yk_z1 | P yk_kishamichi nature 35.4529 139.6347 0.5 | 기샤미치 산책로|汽车道|Kishamichi Promenade|汽車道 | 옛 철길 산책로 | Old railway promenade | Kishamichi
mk_z2 | P mk_shigira nature 24.7199 125.3348 1 | 시기라 황금 온천|西吉拉黄金温泉|Shigira Ogon Onsen|シギラ黄金温泉 | 바다 보이는 온천 | Ocean-view hot spring | Shigira Ogon Onsen
zj_z1 | P zj_xibu food 29.1200 110.4800 1 | 장가계 시부제|溪布街|Xibu Street|渓布街 | 토가족 풍 거리 | Tujia-style street | Xibu Street
sd_z1 | P sd_zundamochi food 38.2604 140.8824 0.5 | 즌다모치|毛豆麻糬|Zunda Mochi|ずんだ餅 | 풋콩 떡 | Edamame paste mochi | Sendai Station
sd_z2 | P sd_entsuin palace 38.3720 141.0610 0.5 | 엔쓰인|圆通院|Entsuin Temple|円通院 | 이끼 정원 절 | Moss garden temple | Entsuin
ml_z1 | P ml_jeepney fun 14.5900 120.9750 0.5 | 지프니·칼레사 투어|吉普尼|Jeepney & Kalesa Ride|ジープニー | 인트라무로스 마차 | Horse-cart ride in Intramuros | Intramuros Kalesa
ml_z2 | P ml_okada fun 14.5142 120.9804 2 | 오카다 마닐라 분수|奥卡达马尼拉|Okada Manila Fountain|オカダ・マニラ | 리조트 분수 쇼 | Resort fountain show | Okada Manila
sm_z3 | P sm_lipanoi nature 9.4840 99.9262 1 | 리파 노이 해변|利帕诺伊海滩|Lipa Noi Beach|リパノイビーチ | 노을 해변 | Sunset beach | Lipa Noi Beach
bj_z1 | P bj_jianbing food 39.9300 116.4000 0.5 | 젠빙·자장면 (베이징 명물)|煎饼炸酱面|Jianbing & Zhajiangmian|煎餅・炸醤麺 | 베이징 길거리 음식 | Beijing street food | Beijing
bj_z3 | P bj_oldsummer palace 40.0050 116.2948 2 | 원명원|圆明园|Old Summer Palace|円明園 | 옛 궁전 유적 | Ruins of the old palace | Yuanmingyuan
sa_z1 | P sa_thangco food 22.3334 103.8427 0.5 | 탕꼬 (말고기 전골)|马肉锅|Thang Co Hot Pot|タンコー鍋 | 소수민족 전골 | Ethnic hot pot | Sa Pa
tky_z1 | P tky_mitarashi food 36.1415 137.2596 0.25 | 미타라시 당고|酱油团子|Mitarashi Dango|みだらし団子 | 간장 경단 | Soy-glazed rice dumplings | Sanmachi Takayama
mz_z2 | P mz_aoshima_beach nature 31.8050 131.4740 1 | 아오시마 해변|青岛海滩|Aoshima Beach|青島ビーチ | 서핑 해변 | Surf beach | Aoshima Beach
smn_z1 | P smn_kaikyo nature 33.9617 130.9588 0.5 | 간몬 해협 야경|关门海峡夜景|Kanmon Straits Night View|関門海峡夜景 | 해협 다리 야경 | Strait bridge at night | Kanmon Bridge
cl_z1 | P cl_puning fun 15.1704 120.4726 2 | 푸닝 온천|普宁温泉|Puning Hot Spring|プーニン温泉 | 화산 모래찜 온천 | Volcanic sand-bath spring | Puning Hot Spring
tk_z5 | P tk_enoshima nature 35.3001 139.4806 3 | 에노시마|江之岛|Enoshima|江の島 | 바다 섬 신사·전망대 | Island shrine and lighthouse | Enoshima
tk_z5 | P tk_nikko palace 36.7578 139.6004 5 | 닛코 도쇼구|日光东照宫|Nikko Toshogu|日光東照宮 | 화려한 세계유산 신사 | Ornate World Heritage shrine | Nikko Toshogu
tk_z5 | P tk_kawagoe palace 35.9225 139.4829 3 | 가와고에 구라즈쿠리 거리|川越藏造老街|Kawagoe Kurazukuri Street|川越蔵造りの町並み | 작은 에도 옛 거리 | 'Little Edo' old street | Kawagoe Kurazukuri
tk_z5 | P tk_kawaguchiko nature 35.5131 138.7448 5 | 가와구치코|河口湖|Lake Kawaguchi|河口湖 | 후지산 호수 | Lake with Mt Fuji views | Lake Kawaguchiko
os_z4 | P os_himeji palace 34.8393 134.6940 3 | 히메지성|姬路城|Himeji Castle|姫路城 | 흰 백로성 · 세계유산 | White Heron Castle, World Heritage | Himeji Castle
os_z4 | P os_minoo nature 34.8530 135.4710 3 | 미노오 폭포|箕面大瀑布|Minoo Falls|箕面大滝 | 단풍 숲길 폭포 | Waterfall on a maple trail | Minoo Falls
ky_z2 | P ky_uji palace 34.8885 135.8079 3 | 우지 뵤도인|宇治平等院|Byodoin, Uji|平等院 | 10엔 동전의 봉황당 · 녹차 | Phoenix Hall on the 10-yen coin | Byodoin
ky_z2 | P ky_tofukuji palace 34.9811 135.7722 1 | 도후쿠지|东福寺|Tofuku-ji|東福寺 | 단풍 다리 절 | Temple with a maple bridge | Tofukuji
fk_z3 | P fk_yanagawa fun 33.1631 130.4058 3 | 야나가와 뱃놀이|柳川游船|Yanagawa River Cruise|柳川川下り | 수로 나룻배 | Punt boats on canals | Yanagawa
fk_z3 | P fk_kyuhaku palace 33.5182 130.5385 1.5 | 규슈 국립박물관|九州国立博物馆|Kyushu National Museum|九州国立博物館 | 아시아 교류 박물관 | Museum of Asian exchange | Kyushu National Museum
tp_z5 | P tp_pingxi fun 25.0258 121.7386 1 | 핑시 천등 날리기|平溪天灯|Pingxi Sky Lanterns|平渓ランタン | 소원 천등 | Wish lanterns | Pingxi Old Street
tp_z5 | P tp_keelung food 25.1290 121.7440 1.5 | 지룽 먀오커우 야시장|基隆庙口夜市|Keelung Miaokou Night Market|基隆廟口夜市 | 항구 해산물 야시장 | Harbour seafood night market | Keelung Miaokou Night Market
hk_z4 | P hk_bigbuddha palace 22.2540 113.9050 1 | 천단대불|天坛大佛|Tian Tan Buddha|天壇大仏 | 거대 청동 좌불 | Giant bronze Buddha | Tian Tan Buddha
hk_z2 | P hk_tram fun 22.2845 114.1558 1 | 홍콩 트램 (딩딩)|叮叮电车|Hong Kong Tramways|香港トラム | 2층 전차 | Double-decker trams | Hong Kong Tramways
bk_z5 | P bk_ancient palace 13.5405 100.6240 3 | 무앙 보란 (고대 도시)|暹罗古城|Ancient City (Muang Boran)|ムアンボーラン | 태국 축소 유적 공원 | Park of Thai landmark replicas | Ancient City Samut Prakan
bk_z5 | P bk_erawanmuseum palace 13.6285 100.5895 1.5 | 에라완 박물관|三头象神博物馆|Erawan Museum|エラワン博物館 | 머리 셋 코끼리 조형 | Three-headed elephant museum | Erawan Museum
sg_z4 | P sg_siloso nature 1.2544 103.8133 1 | 실로소 비치|西乐索海滩|Siloso Beach|シロソビーチ | 센토사 해변 | Sentosa beach | Siloso Beach
sg_z1 | P sg_satay food 1.2803 103.8500 1 | 사테 스트리트 (라우파삿 밤)|沙爹街|Satay Street|サテー・ストリート | 밤 사테 노점 | Night satay stalls | Boon Tat Street
sp_z1 | P sp_hitsujigaoka nature 42.9986 141.3950 1 | 히쓰지가오카 전망대|羊之丘展望台|Hitsujigaoka Observation Hill|羊ヶ丘展望台 | 클라크 박사 동상 | Statue of Dr Clark | Hitsujigaoka
ok_z1 | P ok_tamaudun palace 26.2181 127.7147 0.5 | 다마우둔|玉陵|Tamaudun|玉陵 | 류큐 왕릉 | Ryukyu royal tomb | Tamaudun
ng_z1 | P ng_meijimura palace 35.3441 136.9905 3 | 메이지무라|明治村|Meiji Mura|博物館明治村 | 메이지 건축 야외 박물관 | Open-air museum of Meiji buildings | Museum Meiji-mura
kg_z1 | P kg_tenmonkan_arcade shop 31.5900 130.5550 1 | 덴몬칸 아케이드|天文馆商店街|Tenmonkan Arcade|天文館アーケード | 지붕 상점가 | Covered shopping arcade | Tenmonkan Arcade
sz_z1 | P sz_hamanako nature 34.7391 137.5661 2 | 하마나호|滨名湖|Lake Hamana|浜名湖 | 장어 양식 호수 | Lake famous for eel | Lake Hamana
tm_z3 | P tm_iya nature 33.8800 133.8300 4 | 이야 계곡 덩굴다리|祖谷葛藤桥|Iya Valley Vine Bridge|祖谷のかずら橋 | 덩굴로 만든 다리 | Bridge made of vines | Iya Kazurabashi
kh_z3 | P kh_cijin_lighthouse palace 22.6142 120.2672 0.5 | 치진 등대·포대|旗津灯塔|Cihou Lighthouse & Fort|旗後灯台 | 항구 입구 등대 | Lighthouse at the harbour mouth | Cihou Lighthouse
tc_z1 | P tc_cultural palace 24.1380 120.6650 1 | 타이중 문화창의산업원구|台中文创园区|Taichung Cultural & Creative Park|台中文創園区 | 옛 양조장 문화 공간 | Old brewery arts park | Taichung Cultural and Creative Industries Park
mc_z4 | P mc_hacsa nature 22.1183 113.5693 1 | 학사 해변|黑沙海滩|Hac Sa Beach|黒沙海灘 | 검은 모래 해변 | Black-sand beach | Hac Sa Beach
sh_z4 | P sh_qibao palace 31.1562 121.3533 1.5 | 치바오 고진|七宝古镇|Qibao Ancient Town|七宝古鎮 | 지하철로 가는 수향 마을 | Canal town by metro | Qibao Ancient Town
dn_z2 | P dn_nonnuoc shop 16.0030 108.2620 0.5 | 논느억 돌 조각 마을|五行山石雕村|Non Nuoc Stone Village|ノンヌオック石彫村 | 대리석 공예 | Marble carving village | Non Nuoc Stone Carving Village
nt_z3 | P nt_hontam nature 12.1747 109.2447 3 | 혼땀섬|红淡岛|Hon Tam Island|ホンタム島 | 섬 리조트 해변 | Island resort beach | Hon Tam
hn_z3 | P hn_tamcoc nature 20.2151 105.9350 4 | 땀꼭|三谷|Tam Coc|タムコック | 논 사이 동굴 뱃놀이 | Boat ride through caves and rice fields | Tam Coc
hn_z3 | P hn_mua nature 20.2287 105.9352 1.5 | 무아 동굴 전망대|舞洞|Hang Mua Viewpoint|ムア洞窟 | 계단 위 용 전망대 | Dragon viewpoint up the steps | Hang Mua
hc_z3 | P hc_cantho food 10.0024 105.7444 5 | 까이랑 수상시장|丐冷水上市场|Cai Rang Floating Market|カイラン水上市場 | 새벽 배 위 시장 | Dawn market on boats | Cai Rang Floating Market
cm_z3 | P cm_mon_jam nature 18.9358 98.8227 3 | 몬쨈|蒙占|Mon Cham|モンチャム | 산 위 꽃밭 전망 | Mountain flower fields | Mon Cham
kl_z4 | P kl_thean palace 3.1218 101.6876 0.75 | 천후궁|天后宫|Thean Hou Temple|天后宮 | 언덕 위 중국 사원 | Hilltop Chinese temple | Thean Hou Temple
sn_z4 | P sn_birdisland nature 15.2554 145.8104 0.5 | 버드 아일랜드 전망대|鸟岛|Bird Island Lookout|バードアイランド | 바다 새 섬 전망 | Lookout over a seabird islet | Bird Island Saipan
bl_z4 | P bl_crystalbay nature -8.7155 115.4575 2 | 크리스탈 베이 (누사페니다)|水晶湾|Crystal Bay, Nusa Penida|クリスタルベイ | 스노클링 만 | Snorkelling bay | Crystal Bay Nusa Penida
pk_z4 | P pk_jamesbond nature 8.2754 98.5006 5 | 제임스 본드 섬|詹姆斯邦德岛|James Bond Island|ジェームズボンド島 | 팡아만 바위섬 | Limestone islet in Phang Nga Bay | James Bond Island
hs_z1 | P hs_children palace 34.3941 132.4528 0.25 | 원폭 어린이상|原爆之子像|Children's Peace Monument|原爆の子の像 | 종이학 기념비 | Paper crane monument | Childrens Peace Monument
kb_z4 | P kb_rokko_garden nature 34.7636 135.2460 1 | 롯코 가든 테라스|六甲花园台|Rokko Garden Terrace|六甲ガーデンテラス | 산 위 야경 전망 | Mountain-top night view | Rokko Garden Terrace
pt_z4 | P pt_tawaen nature 12.9254 100.7798 3 | 따웬 비치 (꼬란)|塔湾海滩|Tawaen Beach, Koh Larn|タウェンビーチ | 섬 대표 해변 | Main island beach | Tawaen Beach
dl_z2 | P dl_elephantfalls nature 11.8235 108.3349 1.5 | 코끼리 폭포|大象瀑布|Elephant Falls|エレファント滝 | 바위 사이 큰 폭포 | Powerful waterfall among rocks | Elephant Falls Da Lat
ha_z3 | P ha_moto palace 35.2027 139.0257 0.5 | 하코네 평화의 도리이|和平鸟居|Hakone Torii of Peace|平和の鳥居 | 호수 위 도리이 | Torii gate in the lake | Hakone Shrine Torii
nr_z2 | P nr_kasuga_lanterns palace 34.6808 135.8471 0.5 | 가스가타이샤 등롱길|春日大社灯笼|Kasuga Lantern Path|春日大社の灯籠 | 수천 개 석등 | Thousands of stone lanterns | Kasuga Taisha
kz_z3 | P kz_utatsuyama nature 36.5732 136.6777 1 | 우타쓰야마|卯辰山|Mt Utatsu|卯辰山 | 시내 전망 언덕 | Hill with city views | Utatsuyama
km_z3 | P km_aso_jinja palace 32.9477 131.1161 0.75 | 아소 신사|阿苏神社|Aso Shrine|阿蘇神社 | 오래된 큰 신사 | Ancient major shrine | Aso Shrine
yk_z3 | P yk_hakkeijima fun 35.3365 139.6458 4 | 요코하마 핫케이지마 시파라다이스|八景岛海岛乐园|Hakkeijima Sea Paradise|八景島シーパラダイス | 섬 수족관 놀이공원 | Island aquarium and rides | Hakkeijima Sea Paradise
mk_z1 | P mk_nakanoshima nature 24.7900 125.1700 1 | 나카노시마 해변 (시모지)|中之岛海滩|Nakanoshima Beach|中の島ビーチ | 스노클링 명소 | Snorkelling spot | Nakanoshima Beach Shimoji
sd_z3 | P sd_zao nature 38.1519 140.4100 6 | 자오 수빙·온천|藏王树冰|Zao Snow Monsters & Onsen|蔵王樹氷 | 겨울 수빙 | Winter rime-ice 'snow monsters' | Zao Onsen
ml_z4 | P ml_tagaytay nature 14.0993 120.9392 6 | 타가이타이 (따알 화산 전망)|大雅台|Tagaytay (Taal Volcano View)|タガイタイ | 화산 호수 전망 마을 | Ridge town overlooking Taal Volcano | Tagaytay
bj_z4 | P bj_mingtombs palace 40.2386 116.2018 3 | 명십삼릉|明十三陵|Ming Tombs|明の十三陵 | 명나라 황제릉 | Ming dynasty imperial tombs | Ming Tombs
tky_z3 | P tky_gokayama palace 36.4256 136.9357 3 | 고카야마 합장촌|五箇山|Gokayama|五箇山 | 한적한 합장 마을 | Quieter thatched village | Gokayama Ainokura
mz_z3 | P mz_kushima nature 31.3670 131.3418 3 | 도이 곶 야생마|都井岬|Cape Toi Wild Horses|都井岬 | 야생 말 곶 | Cape with wild horses | Cape Toi
tk_z1 | P tk_kiyosumi nature 35.6800 139.7978 1 | 기요스미 정원|清澄庭园|Kiyosumi Gardens|清澄庭園 | 돌다리 연못 정원 | Pond garden with stepping stones | Kiyosumi Gardens
tk_z2 | P tk_daikanyama shop 35.6498 139.7001 1 | 다이칸야마 쓰타야·거리|代官山|Daikanyama|代官山 | 서점과 편집숍 거리 | Bookstore and boutique streets | Daikanyama T-Site
tk_z3 | P tk_nakano shop 35.7092 139.6657 1 | 나카노 브로드웨이|中野百老汇|Nakano Broadway|中野ブロードウェイ | 애니·피규어 상가 | Anime and figure arcade | Nakano Broadway
tk_z4 | P tk_gundam fun 35.6244 139.7755 0.5 | 오다이바 실물 크기 건담|台场高达|Unicorn Gundam Statue|ユニコーンガンダム立像 | 실물 크기 로봇 상 | Life-size robot statue | Unicorn Gundam Statue Odaiba
tk_z4 | P tk_rainbow nature 35.6370 139.7630 0.5 | 레인보우 브리지 산책로|彩虹桥|Rainbow Bridge Walk|レインボーブリッジ遊歩道 | 다리 위 바다 산책 | Walk across the bay bridge | Rainbow Bridge Promenade
tk_z6 | P tk_marunouchi nature 35.6799 139.7648 0.5 | 마루노우치 KITTE 옥상정원|丸之内KITTE屋顶|KITTE Garden, Marunouchi|KITTEガーデン | 도쿄역 전망 옥상 | Rooftop view of Tokyo Station | KITTE Marunouchi
tk_z2 | P tk_harajuku_crepe food 35.6712 139.7050 0.5 | 하라주쿠 크레페|原宿可丽饼|Harajuku Crepes|原宿クレープ | 길거리 크레페 | Street crepes | Takeshita Street
os_z1 | P os_okonomi food 34.6687 135.4982 0.75 | 오코노미야키 (오사카식)|大阪烧|Osaka Okonomiyaki|お好み焼き | 철판 부침 명물 | Savory griddle pancake | Dotonbori Okonomiyaki
os_z2 | P os_hep nature 34.7041 135.5004 0.5 | 헵 파이브 관람차|HEP FIVE摩天轮|HEP FIVE Ferris Wheel|HEP FIVE観覧車 | 빌딩 위 빨간 관람차 | Red Ferris wheel on a mall | HEP FIVE
os_z3 | P os_ussgate shop 34.6683 135.4376 1.5 | 유니버설 시티워크|环球城市大道|Universal CityWalk Osaka|ユニバーサル・シティウォーク | 테마파크 앞 식당가 | Dining street by the park | Universal CityWalk Osaka
os_z2 | P os_keitaku nature 34.6497 135.5114 0.75 | 덴노지 공원·게이타쿠엔|天王寺公园庆泽园|Tennoji Park & Keitakuen|天王寺公園・慶沢園 | 정원과 동물원 | Garden and zoo | Keitakuen Garden
ky_z5 | P ky_tower nature 34.9876 135.7593 0.5 | 교토 타워|京都塔|Kyoto Tower|京都タワー | 역 앞 전망 타워 | Observation tower by the station | Kyoto Tower
ky_z5 | P ky_railway palace 34.9865 135.7427 2 | 교토 철도박물관|京都铁道博物馆|Kyoto Railway Museum|京都鉄道博物館 | 증기기관차 전시 | Steam locomotives | Kyoto Railway Museum
ky_z4 | P ky_kitano palace 35.0282 135.7360 0.75 | 기타노 텐만구|北野天满宫|Kitano Tenmangu|北野天満宮 | 매화 신사 | Plum blossom shrine | Kitano Tenmangu
ky_z1 | P ky_matcha food 35.0047 135.7784 0.5 | 말차 디저트 (기온)|抹茶甜品|Matcha Sweets in Gion|抹茶スイーツ | 말차 파르페 | Matcha parfaits | Gion Kyoto
ky_z3 | P ky_okochi palace 35.0166 135.6696 1 | 오코치 산소|大河内山庄|Okochi Sanso Villa|大河内山荘 | 산책 정원 별장 | Villa with stroll garden | Okochi Sanso
fk_z2 | P fk_akasaka nature 33.5876 130.3996 0.5 | 케고 신사·텐진 중앙공원|警固神社|Kego Shrine & Tenjin Central Park|警固神社 | 도심 신사 공원 | Downtown shrine and park | Kego Shrine
fk_z1 | P fk_hakata_machiya palace 33.5937 130.4115 0.75 | 하카타 마치야 향토관|博多町家故乡馆|Hakata Machiya Folk Museum|博多町家ふるさと館 | 하카타 옛 생활 전시 | Old Hakata life exhibits | Hakata Machiya Folk Museum
fk_z2 | P fk_mentaiko food 33.5903 130.3998 0.5 | 멘타이코 (명란)|明太子|Mentaiko|明太子 | 후쿠오카 명란 | Fukuoka spicy cod roe | Tenjin Fukuoka
tp_z1 | P tp_shida food 25.0242 121.5291 1 | 스다 야시장|师大夜市|Shida Night Market|師大夜市 | 학생가 야시장 | Student-area night market | Shida Night Market
tp_z3 | P tp_bopiliao palace 25.0369 121.5016 0.5 | 보피랴오 옛 거리|剥皮寮|Bopiliao Historic Block|剝皮寮 | 청나라 시대 거리 | Qing-era street | Bopiliao
tp_z2 | P tp_zoo fun 24.9975 121.5786 3 | 타이베이 동물원|台北市立动物园|Taipei Zoo|台北市立動物園 | 판다가 있는 동물원 | Zoo with pandas | Taipei Zoo
tp_z1 | P tp_rainbow nature 25.0425 121.5075 0.25 | 시먼딩 무지개 횡단보도|西门町彩虹|Ximending Rainbow Crossing|西門町レインボー | 포토 스폿 | Photo spot | Ximending Rainbow Six
hk_z2 | P hk_pmq shop 22.2833 114.1518 1 | PMQ (원창)|元创方|PMQ|PMQ | 옛 경찰 숙소 디자인 숍 | Design shops in former police quarters | PMQ Hong Kong
hk_z3 | P hk_sneaker shop 22.3191 114.1712 1 | 스니커즈 거리 (파윤가)|波鞋街|Sneakers Street|スニーカー・ストリート | 운동화 가게 거리 | Street of sneaker shops | Fa Yuen Street
hk_z2 | P hk_dragonback nature 22.2393 114.2420 3 | 드래곤스 백 트레일|龙脊|Dragon's Back Trail|ドラゴンズバック | 바다 능선 하이킹 | Ridge hike above the sea | Dragon's Back
hk_z4 | P hk_cheungchau nature 22.2096 114.0296 4 | 청차우섬|长洲|Cheung Chau|長洲島 | 배로 가는 어촌 섬 | Fishing island by ferry | Cheung Chau
bk_z3 | P bk_talad_rotfai night 13.7650 100.5690 1.5 | 쩟페어 야시장 2호 (랏차다)|拉差达火车夜市|Talad Rot Fai Ratchada|ラチャダー鉄道市場 | 컬러 텐트 야시장 | Colourful tent night market | Talad Rot Fai Ratchada
bk_z3 | P bk_platinum shop 13.7500 100.5394 1.5 | 플래티넘 패션몰|水门批发中心|Platinum Fashion Mall|プラチナム・ファッションモール | 도매 의류 상가 | Wholesale clothing mall | Platinum Fashion Mall
bk_z1 | P bk_chaophraya fun 13.7184 100.5126 1 | 짜오프라야 수상버스|湄南河游船|Chao Phraya Express Boat|チャオプラヤー・エクスプレス | 강 따라 사원 이동 | River boat to temples | Sathorn Pier
bk_z3 | P bk_mango food 13.7450 100.5320 0.5 | 망고 찰밥 (카오니아오 마무앙)|芒果糯米饭|Mango Sticky Rice|マンゴー・スティッキーライス | 태국 디저트 | Thai dessert | Siam Bangkok
sg_z1 | P sg_spectra night 1.2830 103.8590 0.5 | 스펙트라 레이저 쇼|光影水舞秀|Spectra Light & Water Show|スペクトラ | 매일 밤 무료 쇼 | Free nightly show | Event Plaza Marina Bay Sands
sg_z2 | P sg_peranakan palace 1.2943 103.8491 1 | 페라나칸 박물관|土生华人博物馆|Peranakan Museum|プラナカン博物館 | 페라나칸 문화 | Peranakan culture | Peranakan Museum
sg_z3 | P sg_dempsey food 1.3045 103.8101 1 | 뎀시 힐|登布西山|Dempsey Hill|デンプシーヒル | 숲속 식당·카페 | Restaurants in the greenery | Dempsey Hill
sg_z2 | P sg_joochiat palace 1.3107 103.9031 1 | 주치앗·카통 숍하우스|如切加东|Joo Chiat & Katong Shophouses|ジョーチアット | 파스텔 숍하우스 | Pastel shophouses | Koon Seng Road
sp_z1 | P sp_mitsui shop 43.0682 141.3526 1 | 삿포로역 쇼핑 (JR 타워·스텔라)|札幌站购物|Sapporo Station Shopping|札幌駅ショッピング | 역 직결 쇼핑몰 | Malls connected to the station | JR Tower Sapporo
sp_z1 | P sp_snowfest fun 43.0599 141.3475 1 | 삿포로 눈 축제 (2월)|札幌冰雪节|Sapporo Snow Festival (Feb)|さっぽろ雪まつり | 2월 눈 조각 축제 · 날짜 확인 | February snow sculptures; check dates | Odori Park
sp_z3 | P sp_otaru_sushi food 43.1944 140.9984 1 | 오타루 스시 거리|小樽寿司街|Otaru Sushi Street|小樽寿司屋通り | 초밥 식당 거리 | Street of sushi restaurants | Otaru Sushiyadori
ok_z1 | P ok_kokusai_food food 26.2150 127.6850 0.5 | 블루씰 아이스크림·사타안다기|冲绳甜点|Okinawan Ice Cream & Sata Andagi|ブルーシール・サーターアンダギー | 오키나와 간식 | Okinawan snacks | Kokusai Street
ok_z2 | P ok_kaichu nature 26.3319 127.9326 1 | 가이추 도로|海中道路|Kaichu Road|海中道路 | 바다 위 드라이브 길 | Drive across the sea | Kaichu Doro
ok_z3 | P ok_cape nature 26.8720 128.2656 1 | 헤도 곶|边户岬|Cape Hedo|辺戸岬 | 섬 북쪽 끝 절벽 | Northern-tip cliffs | Cape Hedo
ng_z2 | P ng_osu_kannon palace 35.1597 136.8993 0.5 | 오스 관음|大须观音|Osu Kannon|大須観音 | 상점가 옆 절 | Temple by the shopping streets | Osu Kannon
ng_z2 | P ng_misokatsu food 35.1680 136.9070 0.5 | 미소카쓰|味噌猪排|Miso Katsu|味噌カツ | 된장 소스 돈가스 | Pork cutlet in miso sauce | Nagoya
ng_z1 | P ng_science palace 35.1650 136.8990 1.5 | 나고야시 과학관|名古屋市科学馆|Nagoya City Science Museum|名古屋市科学館 | 대형 플라네타리움 | Giant planetarium | Nagoya City Science Museum
hd_z1 | P hd_motomachi_park nature 41.7656 140.7095 0.5 | 모토마치 공원|元町公园|Motomachi Park|元町公園 | 항구 보이는 언덕 공원 | Hill park over the harbour | Motomachi Park
bp_z2 | P bp_beppu_tower nature 33.2817 131.5059 0.5 | 벳푸 타워|别府塔|Beppu Tower|別府タワー | 레트로 전망 타워 | Retro observation tower | Beppu Tower
bp_z1 | P bp_hyotan fun 33.3144 131.4794 1.5 | 효탄 온천|瓢箪温泉|Hyotan Onsen|ひょうたん温泉 | 폭포탕·모래탕 | Waterfall and sand baths | Hyotan Onsen
my_z2 | P my_dogo_park nature 33.8483 132.7849 0.5 | 도고 공원|道后公园|Dogo Park|道後公園 | 성터 공원 | Castle-ruin park | Dogo Park
my_z1 | P my_bocchan_train fun 33.8450 132.7700 0.5 | 봇짱 열차|少爷列车|Botchan Train|坊っちゃん列車 | 증기기관차 모양 노면전차 | Steam-style tram | Botchan Ressha
kg_z1 | P kg_terukuni palace 31.5945 130.5506 0.5 | 데루쿠니 신사|照国神社|Terukuni Shrine|照国神社 | 시내 큰 신사 | Downtown shrine | Terukuni Shrine
kg_z3 | P kg_kurokami palace 31.5846 130.7062 0.5 | 구로카미 매몰 도리이|黑神埋没鸟居|Buried Torii at Kurokami|黒神埋没鳥居 | 화산재에 묻힌 도리이 | Torii buried by volcanic ash | Kurokami Buried Torii
sz_z1 | P sz_hamamatsu_castle palace 34.7116 137.7257 0.75 | 하마마쓰성|滨松城|Hamamatsu Castle|浜松城 | 이에야스의 성 | Ieyasu's castle | Hamamatsu Castle
sz_z1 | P sz_atami fun 35.0965 139.0718 3 | 아타미 온천|热海温泉|Atami Onsen|熱海温泉 | 바닷가 온천 마을 | Seaside hot spring town | Atami
tm_z1 | P tm_ritsurin_boat fun 34.3295 134.0439 0.5 | 리쓰린 공원 뱃놀이|栗林公园游船|Ritsurin Garden Boat|栗林公園和船 | 정원 연못 나룻배 | Boat ride in the garden pond | Ritsurin Garden
tm_z2 | P tm_teshima palace 34.4900 134.0913 2 | 데시마 미술관|丰岛美术馆|Teshima Art Museum|豊島美術館 | 물방울 같은 미술관 | Droplet-shaped art museum | Teshima Art Museum
kh_z1 | P kh_papaya food 22.6323 120.2998 0.5 | 파파야 우유·가오슝 간식|木瓜牛奶|Papaya Milk|パパイヤミルク | 가오슝 명물 음료 | Kaohsiung's signature drink | Liuhe Night Market
kh_z2 | P kh_sizihwan nature 22.6276 120.2618 1 | 시쯔완 노을|西子湾|Sizihwan Sunset|西子湾 | 바다 노을 명소 | Sunset by the sea | Sizihwan
tc_z1 | P tc_artstreet shop 24.1448 120.6648 1 | 근명 예술 거리 (진밍이제)|勤美诚品绿园道|Calligraphy Greenway|草悟道 | 녹지 길 쇼핑 | Greenway shopping | Calligraphy Greenway Taichung
tc_z1 | P tc_dongfeng nature 24.2500 120.7200 2 | 둥펑 자전거길|东丰自行车道|Dongfeng Bikeway|東豊自転車道 | 옛 철길 자전거길 | Old railway bike path | Dongfeng Bikeway
mc_z1 | P mc_almonds food 22.1938 113.5400 0.5 | 아몬드 쿠키·육포 맛보기|杏仁饼|Almond Cookies & Jerky Tasting|アーモンドクッキー | 기념품 시식 | Souvenir tasting | Senado Square
mc_z3 | P mc_gallaxy fun 22.1474 113.5546 2 | 갤럭시 마카오|银河澳门|Galaxy Macau|ギャラクシー・マカオ | 리조트·파도 수영장 | Resort with wave pool | Galaxy Macau
sh_z1 | P sh_peoplespark nature 31.2339 121.4710 0.75 | 인민광장·인민공원|人民广场|People's Square|人民広場 | 도심 광장 공원 | Central square and park | People's Square Shanghai
sh_z2 | P sh_jinmao nature 31.2373 121.5014 1 | 진마오 타워|金茂大厦|Jin Mao Tower|金茂タワー | 탑 모양 마천루 전망 | Pagoda-style skyscraper | Jin Mao Tower
sh_z4 | P sh_xujiahui palace 31.1930 121.4315 0.5 | 쉬자후이 성당|徐家汇天主堂|Xujiahui Cathedral|徐家匯天主堂 | 고딕 쌍탑 성당 | Twin-spired Gothic cathedral | Xujiahui Cathedral
dn_z1 | P dn_banhxeo food 16.0685 108.2240 0.5 | 반쎄오·넴루이|越南煎饼|Banh Xeo & Nem Lui|バインセオ | 중부 명물 | Central Vietnam specialties | Da Nang
dn_z4 | P dn_tra_que nature 15.9022 108.3377 1 | 짜께 채소 마을|茶桂菜村|Tra Que Vegetable Village|チャークエ村 | 허브 농장 체험 | Herb farm village | Tra Que Village
nt_z1 | P nt_coffee food 12.2485 109.1843 0.5 | 베트남 커피 (카페 쓰어다)|越南滴漏咖啡|Vietnamese Iced Coffee|ベトナムコーヒー | 연유 아이스커피 | Iced coffee with condensed milk | Nha Trang
nt_z2 | P nt_iresort fun 12.2718 109.1748 2 | 아이리조트 머드 온천|I-Resort泥浴|I-Resort Mud Bath|アイリゾート | 머드·온천 리조트 | Mud and hot spring resort | I-Resort Nha Trang
hn_z1 | P hn_ngocson palace 21.0307 105.8524 0.5 | 응옥썬 사원·더후크 다리|玉山祠|Ngoc Son Temple|玉山祠 | 붉은 다리 호수 사원 | Lake temple with red bridge | Ngoc Son Temple
hn_z1 | P hn_weekend night 21.0320 105.8520 1 | 호안끼엠 주말 보행자 거리|还剑湖步行街|Hoan Kiem Weekend Walking Street|ホアンキエム歩行者天国 | 주말 밤 보행자 거리 | Weekend night pedestrian zone | Hoan Kiem Walking Street
hc_z1 | P hc_saigonsquare shop 10.7728 106.7002 1 | 사이공 스퀘어|西贡广场|Saigon Square|サイゴンスクエア | 의류 잡화 시장 | Clothes and goods market | Saigon Square
hc_z1 | P hc_pink palace 10.7884 106.6906 0.25 | 떤딘 성당 (분홍 성당)|新定教堂|Tan Dinh Church|タンディン教会 | 분홍 성당 | Pink church | Tan Dinh Church
pq_z2 | P pq_chua_ho palace 10.1300 104.0300 0.75 | 호국사|护国寺|Ho Quoc Pagoda|護国寺 | 바다 보이는 사원 | Seaside pagoda | Ho Quoc Pagoda Phu Quoc
cm_z1 | P cm_wat_chiang_man palace 18.7936 98.9894 0.5 | 왓 치앙만|清曼寺|Wat Chiang Man|ワット・チェンマン | 가장 오래된 사원 | Oldest temple in town | Wat Chiang Man
cm_z1 | P cm_cooking fun 18.7841 98.9949 4 | 태국 요리 교실|泰式料理课|Thai Cooking Class|タイ料理教室 | 시장 투어와 요리 | Market tour and cooking | Chiang Mai Thai Cookery School
cb_z2 | P cb_sky fun 10.3078 123.8941 1 | 크라운 리젠시 스카이 익스피리언스|皇冠摄政天空体验|Sky Experience Adventure|スカイ・エクスペリエンス | 고층 엣지 코스터 | High-rise edge coaster | Crown Regency Sky Experience
cb_z1 | P cb_nalusuan nature 10.1878 124.0015 3 | 날루수안 섬|纳卢苏安岛|Nalusuan Island|ナルスアン島 | 해양 보호구역 스노클링 | Marine sanctuary snorkelling | Nalusuan Island
bh_z1 | P bh_dumaluan nature 9.5594 123.8077 1 | 두말루안 해변|杜马鲁安海滩|Dumaluan Beach|ドゥマルアンビーチ | 넓은 흰 모래 해변 | Wide white-sand beach | Dumaluan Beach
kl_z2 | P kl_changkat night 3.1467 101.7094 1 | 창캇 부킷빈탕|章卡武吉免登|Changkat Bukit Bintang|チャンカット | 바·식당 거리 | Bar and dining street | Changkat Bukit Bintang
kl_z4 | P kl_fireflies nature 3.3513 101.2493 3 | 쿠알라 셀랑고르 반딧불|瓜拉雪兰莪萤火虫|Kuala Selangor Fireflies|クアラセランゴールの蛍 | 밤 배 반딧불 투어 | Night boat firefly tour | Kampung Kuantan Fireflies
kk_z1 | P kk_handicraft shop 5.9820 116.0740 1 | 수공예 시장|手工艺市场|Handicraft Market|ハンディクラフト・マーケット | 진주·기념품 시장 | Pearls and souvenirs | Handicraft Market Kota Kinabalu
kk_z2 | P kk_aru_food food 5.9357 116.0467 1 | 탄중아루 노을 먹거리|丹绒亚路|Tanjung Aru Sunset Food|タンジュンアル | 해변 노점 | Beach food stalls | Tanjung Aru Beach
gm_z1 | P gm_tumon_night night 13.5130 144.8060 1 | 투몬 밤거리 (플레저 아일랜드)|杜梦夜生活|Pleasure Island, Tumon|プレジャーアイランド | 쇼·식당 거리 | Shows and restaurants | Pleasure Island Guam
sn_z3 | P sn_bonzai nature 15.2773 145.7991 0.5 | 반자이 절벽|万岁崖|Banzai Cliff|バンザイクリフ | 북쪽 끝 바다 절벽 | Northern sea cliff | Banzai Cliff
bl_z1 | P bl_ubud_art palace -8.5229 115.2648 1 | 우붓 미술관 (아궁 라이)|阿贡莱艺术博物馆|ARMA Museum|ARMA美術館 | 발리 회화 미술관 | Balinese painting museum | ARMA Museum Ubud
bl_z2 | P bl_padang nature -8.8112 115.1036 1 | 빠당빠당 해변|帕当帕当海滩|Padang Padang Beach|パダンパダン・ビーチ | 바위 사이 작은 해변 | Cove beach between rocks | Padang Padang Beach
qd_z1 | P qd_dumpling food 36.0663 120.3778 0.75 | 칭다오 해산물 만두|海鲜饺子|Qingdao Seafood Dumplings|海鮮餃子 | 바지락·새우 만두 | Clam and shrimp dumplings | Qingdao
qd_z3 | P qd_aquarium fun 36.0569 120.3308 1.5 | 칭다오 해저세계|青岛海底世界|Qingdao Underwater World|青島海底世界 | 해저 터널 수족관 | Underwater tunnel aquarium | Qingdao Underwater World
pk_z2 | P pk_trickeye fun 7.8834 98.3926 1 | 푸켓 트릭아이 뮤지엄|普吉3D博物馆|Phuket Trickeye Museum|プーケット・トリックアイ | 착시 미술관 | Illusion art museum | Phuket Trickeye Museum
pk_z2 | P pk_rang nature 7.8924 98.3802 0.5 | 랑 힐 전망대|朗山观景台|Rang Hill Viewpoint|ラン・ヒル | 올드타운 전망 | View over Old Town | Khao Rang Viewpoint
nk_z1 | P nk_tram fun 32.7507 129.8781 0.5 | 나가사키 노면전차|长崎路面电车|Nagasaki Streetcar|長崎電気軌道 | 시내 노면전차 | City tram | Nagasaki Electric Tramway
nk_z3 | P nk_nightview night 32.7570 129.8560 1 | 나가사키 1,000만 불 야경|长崎千万夜景|Nagasaki Night View|長崎夜景 | 세계 신3대 야경 | One of the 'new' top night views | Mount Inasa Observatory
hs_z2 | P hs_mazda palace 34.3608 132.4831 1.5 | 마쓰다 뮤지엄|马自达博物馆|Mazda Museum|マツダミュージアム | 자동차 공장 박물관 | Car factory museum | Mazda Museum
hs_z3 | P hs_oyster food 34.2996 132.3220 0.5 | 미야지마 굴구이|宫岛烤牡蛎|Miyajima Grilled Oysters|宮島焼き牡蠣 | 굴구이 노점 | Grilled oyster stalls | Miyajima Omotesando
kb_z3 | P kb_mosaic shop 34.6796 135.1846 1 | 우미에 모자이크|umie MOSAIC|umie MOSAIC|umieモザイク | 항구 쇼핑몰 | Harbour mall | umie MOSAIC
kb_z1 | P kb_chinatown_food food 34.6881 135.1884 0.5 | 난킨마치 돼지만두|南京町猪肉包|Nankinmachi Pork Buns|南京町豚まん | 차이나타운 만두 | Chinatown buns | Nankinmachi
br_z1 | P br_massage fun 11.9679 121.9200 1 | 보라카이 비치 마사지|长滩按摩|Boracay Beach Massage|ボラカイ・ビーチマッサージ | 해변 마사지 | Beach massage | White Beach Boracay
pt_z1 | P pt_alcazar fun 12.9430 100.8890 1.5 | 알카자 쇼|蒂芬妮人妖秀|Alcazar Cabaret Show|アルカサールショー | 카바레 공연 | Cabaret show | Alcazar Show Pattaya
dl_z1 | P dl_xqmarket food 11.9402 108.4376 0.5 | 달랏 밤 꼬치·라우 (전골)|大叻火锅|Da Lat Hot Pot & Skewers|ダラット鍋 | 서늘한 밤 전골 | Hot pot on cool nights | Da Lat
dl_z2 | P dl_linhphuoc palace 11.9440 108.4980 1 | 린프억 사원 (유리 조각 사원)|灵福寺|Linh Phuoc Pagoda|リンフック寺 | 깨진 그릇 모자이크 사원 | Pagoda of broken-pottery mosaics | Linh Phuoc Pagoda
ha_z2 | P ha_gora nature 35.2486 139.0452 1 | 고라 공원|强罗公园|Gora Park|強羅公園 | 프랑스식 정원 | French-style garden | Gora Park
nr_z1 | P nr_sarusawa nature 34.6814 135.8309 0.25 | 사루사와 연못|猿泽池|Sarusawa Pond|猿沢池 | 고후쿠지 탑 반영 | Pond reflecting the pagoda | Sarusawa Pond
kz_z1 | P kz_station_gate palace 36.5778 136.6491 0.25 | 쓰즈미몬 (가나자와역)|鼓门|Tsuzumi Gate|鼓門 | 북 모양 나무 문 | Drum-shaped wooden gate | Tsuzumimon
kz_z2 | P kz_ishikawa palace 36.5601 136.6611 0.75 | 이시카와 현립 미술관|石川县立美术馆|Ishikawa Prefectural Museum of Art|石川県立美術館 | 공예 미술관 | Craft art museum | Ishikawa Prefectural Museum of Art
km_z2 | P km_ezuko nature 32.7676 130.7569 1 | 에즈코 공원|江津湖|Ezuko Lake Park|江津湖公園 | 맑은 호수 공원 | Clear lake park | Ezuko Park
km_z1 | P km_ikinari food 32.8034 130.7083 0.25 | 이키나리 당고|突然团子|Ikinari Dango|いきなり団子 | 고구마 찹쌀 간식 | Sweet potato rice cake | Kumamoto
yk_z1 | P yk_queens shop 35.4560 139.6320 1 | 퀸즈 스퀘어·마크이즈|皇后广场|Queen's Square & MARK IS|クイーンズスクエア | 미나토미라이 쇼핑 | Minato Mirai shopping | Queens Square Yokohama
yk_z2 | P yk_kanteibyo palace 35.4425 139.6452 0.25 | 관제묘|关帝庙|Kanteibyo Temple|関帝廟 | 차이나타운 사원 | Chinatown temple | Yokohama Kanteibyo
mk_z1 | P mk_nagamahama nature 24.8100 125.1600 1 | 나가마하마 해변|长间滨|Nagamahama Beach|長間浜 | 한적한 노을 해변 | Quiet sunset beach | Nagamahama Beach
zj_z2 | P zj_bailong fun 29.3519 110.4626 0.5 | 백룡 엘리베이터|百龙天梯|Bailong Elevator|百龍エレベーター | 절벽 유리 엘리베이터 | Glass cliff elevator | Bailong Elevator
sd_z1 | P sd_jozenji_light night 38.2645 140.8650 1 | 센다이 빛의 페이전트 (12월)|仙台光之盛宴|Sendai Pageant of Starlight (Dec)|光のページェント | 12월 조명 축제 · 날짜 확인 | December illuminations; check dates | Jozenji Dori
sd_z1 | P sd_aoba nature 38.2536 140.8581 0.5 | 아오바산 공원 (다테 마사무네 동상)|青叶山|Aobayama Park|青葉山公園 | 기마상 전망 | Equestrian statue lookout | Aobayama Park
ml_z1 | P ml_manila_cathedral palace 14.5915 120.9736 0.5 | 마닐라 대성당|马尼拉大教堂|Manila Cathedral|マニラ大聖堂 | 인트라무로스 성당 | Intramuros cathedral | Manila Cathedral
ml_z4 | P ml_poblacion night 14.5662 121.0314 1 | 포블라시온 (마카티 밤거리)|波布拉西翁|Poblacion, Makati|ポブラシオン | 바·식당 거리 | Bar and dining district | Poblacion Makati
yf_z1 | P yf_snoopy shop 33.2671 131.3639 0.5 | 유후인 캐릭터 숍 거리|汤布院角色商店|Yufuin Character Shops|湯布院キャラクターショップ | 캐릭터 잡화 | Character goods | Yunotsubo Kaido
sm_z1 | P sm_chaweng_night night 9.5275 100.0593 1 | 차웽 밤거리|查汶夜生活|Chaweng Nightlife|チャウエン・ナイトライフ | 바·쇼 거리 | Bars and shows | Chaweng Walking Street
bj_z1 | P bj_qianmen shop 39.8937 116.3919 1 | 첸먼 거리|前门大街|Qianmen Street|前門大街 | 옛 상점가 | Old shopping street | Qianmen Street
bj_z1 | P bj_houhai night 39.9410 116.3870 1 | 허우하이 호숫가 바|后海|Houhai Lake Bars|后海 | 호수 밤 산책 | Lakeside night walk | Houhai
sa_z1 | P sa_sunplaza shop 22.3346 103.8405 1 | 선플라자 사파|太阳广场|Sun Plaza Sa Pa|サンプラザ・サパ | 역 겸 쇼핑센터 | Station and shopping centre | Sun Plaza Sapa
tky_z1 | P tky_yatai palace 36.1482 137.2604 0.5 | 사쿠라야마 하치만구|樱山八幡宫|Sakurayama Hachimangu|桜山八幡宮 | 가을 축제 신사 | Autumn festival shrine | Sakurayama Hachimangu
mz_z3 | P mz_obi_food food 31.5900 131.3500 0.5 | 오비 덴 (어묵) 먹기 걷기|饫肥天|Obi-ten Fish Cakes|おび天 | 성하마을 어묵 | Fish cakes in the castle town | Obi Castle Town
tk_z1 | P tk_ryogoku palace 35.6969 139.7935 1.5 | 료고쿠 국기관·에도도쿄박물관|两国国技馆|Ryogoku Kokugikan|両国国技館 | 스모 경기장 · 일정 확인 | Sumo arena; check tournament dates | Ryogoku Kokugikan
tk_z1 | P tk_ikebukuro shop 35.7290 139.7190 2 | 이케부쿠로 선샤인시티|池袋阳光城|Ikebukuro Sunshine City|サンシャインシティ | 수족관·쇼핑 단지 | Aquarium and shopping complex | Sunshine City
tk_z6 | P tk_nihonbashi palace 35.6841 139.7745 0.5 | 니혼바시|日本桥|Nihonbashi Bridge|日本橋 | 도로 원표 다리 | Zero-mile bridge of Japan | Nihonbashi
tk_z4 | P tk_disney fun 35.6297 139.8828 8 | 도쿄 디즈니리조트|东京迪士尼度假区|Tokyo Disney Resort|東京ディズニーリゾート | 테마파크 | Theme parks | Tokyo Disneyland
os_z1 | P os_nipponbashi food 34.6521 135.5062 0.5 | 구시카쓰 (신세카이)|新世界炸串|Kushikatsu in Shinsekai|串カツ | 튀김 꼬치 | Fried skewers | Shinsekai
os_z2 | P os_sakuranomiya nature 34.7177 135.5208 1 | 오카와 강변 (사쿠라노미야)|樱之宫公园|Sakuranomiya Park|桜之宮公園 | 강변 벚꽃길 | Riverside cherry path | Sakuranomiya Park
os_z3 | P os_santamaria fun 34.6550 135.4290 1 | 산타마리아 유람선|圣玛利亚号|Santa Maria Cruise|サンタマリア | 오사카항 유람선 | Osaka Bay cruise | Santa Maria Osaka
ky_z1 | P ky_hanamikoji palace 35.0054 135.7753 0.5 | 하나미코지|花见小路|Hanamikoji Street|花見小路 | 기온 찻집 거리 | Gion teahouse street | Hanamikoji
ky_z2 | P ky_fushimi_boat fun 34.9285 135.7615 0.75 | 짓코쿠부네 뱃놀이|十石舟|Jukkokubune Boat Ride|十石舟 | 사케 양조장 수로 배 | Canal boat past sake breweries | Jukkokubune
ky_z4 | P ky_shimogamo palace 35.0370 135.7725 0.75 | 시모가모 신사|下鸭神社|Shimogamo Shrine|下鴨神社 | 다다스 숲 신사 | Shrine in Tadasu Forest | Shimogamo Shrine
tp_z1 | P tp_dinghao shop 25.0417 121.5437 1 | 중샤오푸싱 백화점 거리|忠孝复兴|Zhongxiao Fuxing Shopping|忠孝復興 | 백화점·골목 숍 | Department stores and lanes | Zhongxiao Fuxing
tp_z2 | P tp_guandu palace 25.1179 121.4651 0.5 | 관두궁|关渡宫|Guandu Temple|関渡宮 | 강가 큰 사원 | Large riverside temple | Guandu Temple
tp_z5 | P tp_jinguashi palace 25.1074 121.8577 1.5 | 진과스 황금박물관|金瓜石黄金博物馆|Jinguashi Gold Museum|金瓜石黄金博物館 | 금광 마을 박물관 | Gold-mining town museum | Gold Museum Jinguashi
hk_z1 | P hk_nathan shop 22.2966 114.1723 1 | 네이선 로드|弥敦道|Nathan Road|ネイザン・ロード | 간판 가득한 쇼핑 거리 | Neon shopping road | Nathan Road
hk_z2 | P hk_lankwaifong night 22.2807 114.1556 1 | 란콰이퐁|兰桂坊|Lan Kwai Fong|蘭桂坊 | 바 거리 | Bar district | Lan Kwai Fong
bk_z5 | P bk_amphawa food 13.4249 99.9555 3 | 암파와 수상시장|安帕瓦水上市场|Amphawa Floating Market|アムパワー水上マーケット | 주말 저녁 수상시장 · 반딧불 배 | Weekend evening market with firefly boats | Amphawa Floating Market
bk_z3 | P bk_terminal21 shop 13.7379 100.5593 1.5 | 터미널 21 아속|Terminal 21阿索克|Terminal 21 Asok|ターミナル21アソーク | 공항 테마 쇼핑몰 | Airport-themed mall | Terminal 21 Asok
bk_z3 | P bk_muay fun 13.7610 100.5088 2 | 라차담넌 무에타이 경기장|拉差达慕泰拳场|Rajadamnern Muay Thai Stadium|ラジャダムナン・スタジアム | 무에타이 경기 · 일정 확인 | Muay Thai fights; check schedule | Rajadamnern Stadium
sg_z4 | P sg_skyline fun 1.2550 103.8173 1 | 스카이라인 루지 센토사|斜坡滑车|Skyline Luge Sentosa|スカイライン・リュージュ | 언덕 루지 | Hillside luge | Skyline Luge Sentosa
sg_z2 | P sg_haw_par palace 1.2825 103.7818 1 | 하우파빌라|虎豹别墅|Haw Par Villa|ハウ・パー・ヴィラ | 중국 신화 조각 공원 | Chinese mythology sculpture park | Haw Par Villa
sg_z3 | P sg_macritchie nature 1.3440 103.8330 3 | 맥리치 저수지 트리톱 워크|麦里芝蓄水池|MacRitchie TreeTop Walk|マクリッチ貯水池 | 열대숲 현수교 | Rainforest suspension bridge | MacRitchie TreeTop Walk
fk_z1 | P fk_rakusuien nature 33.5866 130.4133 0.5 | 라쿠스이엔|乐水园|Rakusuien Garden|楽水園 | 찻집 있는 작은 정원 | Small garden with teahouse | Rakusuien
dn_z3 | P dn_fantasy fun 15.9950 107.9960 3 | 바나힐 판타지 파크|巴拿山梦幻乐园|Ba Na Hills Fantasy Park|バーナーヒルズ・ファンタジーパーク | 실내 놀이공원 | Indoor amusement park | Fantasy Park Ba Na Hills
dn_z1 | P dn_helio food 16.0362 108.2247 1 | 헬리오 야시장|Helio夜市|Helio Night Market|ヘリオ夜市 | 먹거리 야시장 | Food night market | Helio Center Da Nang
dn_z4 | P dn_cuadai nature 15.8981 108.3662 1 | 끄어다이 해변|岱港海滩|Cua Dai Beach|クアダイビーチ | 호이안 해변 | Hoi An beach | Cua Dai Beach
cb_z2 | P cb_fuente palace 10.3103 123.8937 0.25 | 푸엔테 오스메냐 서클|奥斯梅尼亚环岛|Fuente Osmeña Circle|フエンテ・オスメニャ | 시내 분수 광장 | Fountain rotary | Fuente Osmena Circle
cb_z2 | P cb_heritage palace 10.2989 123.9036 0.5 | 세부 헤리티지 기념비|宿务遗产纪念碑|Heritage of Cebu Monument|セブ遺産記念碑 | 역사 조각상 | Historic sculpture | Heritage of Cebu Monument
hn_z2 | P hn_lotte nature 21.0323 105.8126 1 | 롯데센터 하노이 전망대|乐天中心观景台|Lotte Center Observation Deck|ロッテセンター展望台 | 고층 전망대 | High-rise observatory | Lotte Center Hanoi
hn_z2 | P hn_onepillar palace 21.0359 105.8336 0.25 | 한기둥 사원|独柱寺|One Pillar Pagoda|一柱寺 | 연못 위 한 기둥 사원 | Pagoda on a single pillar | One Pillar Pagoda
hc_z1 | P hc_fineart palace 10.7696 106.6993 1 | 호찌민 미술관|胡志明美术馆|Ho Chi Minh City Fine Arts Museum|ホーチミン美術館 | 콜로니얼 저택 미술관 | Colonial mansion art museum | Fine Arts Museum Ho Chi Minh City
hc_z1 | P hc_apartment shop 10.7741 106.7041 0.5 | 응우옌후에 42번지 카페 아파트|咖啡公寓|The Cafe Apartments|カフェ・アパートメント | 층마다 카페 | Cafés on every floor | 42 Nguyen Hue
nt_z1 | P nt_xomoi food 12.2560 109.1880 0.5 | 쏨모이 시장|Xom Moi市场|Xom Moi Market|ソムモイ市場 | 현지 시장 | Local market | Xom Moi Market
cm_z2 | P cm_artmuseum palace 18.7880 98.9870 1 | 치앙마이 시티 아트 & 컬처 센터|清迈艺术文化中心|Chiang Mai City Arts & Cultural Centre|チェンマイ芸術文化センター | 도시 역사 전시 | City history exhibits | Chiang Mai City Arts and Cultural Centre
cm_z3 | P cm_grandcanyon fun 18.6974 98.8919 2 | 치앙마이 그랜드캐니언|清迈大峡谷|Grand Canyon Chiang Mai|グランドキャニオン・チェンマイ | 채석장 호수 워터파크 | Quarry lake water park | Grand Canyon Water Park
kl_z1 | P kl_saloma nature 3.1609 101.7090 0.25 | 살로마 다리|萨洛马桥|Saloma Link|サロマ・リンク | 빛나는 보행교 | Glowing footbridge | Saloma Link
kl_z3 | P kl_railstation palace 3.1390 101.6940 0.5 | 옛 쿠알라룸푸르 역|吉隆坡旧火车站|Old Kuala Lumpur Railway Station|旧クアラルンプール駅 | 무어 양식 역사 | Moorish-style station | Old KL Railway Station
pk_z2 | P pk_simon fun 7.8789 98.2921 1.5 | 사이먼 카바레|西蒙人妖秀|Simon Cabaret|サイモン・キャバレー | 카바레 공연 | Cabaret show | Simon Cabaret Phuket
pk_z4 | P pk_khai nature 7.8913 98.5152 4 | 카이섬|开岛|Khai Islands|カイ島 | 가까운 섬 스노클링 | Nearby snorkelling islands | Koh Khai Nok
bl_z1 | P bl_ubud_food food -8.5100 115.2630 0.75 | 나시짬뿌르·커피 루왁|印尼杂饭|Nasi Campur & Bali Coffee|ナシチャンプル | 발리 가정식 | Balinese mixed rice | Ubud
bl_z1 | P bl_swing fun -8.4905 115.2401 1 | 발리 스윙 (정글 그네)|巴厘岛秋千|Bali Swing|バリ・スウィング | 계곡 위 그네 | Jungle swing over a valley | Bali Swing
qd_z1 | P qd_coffee shop 36.0604 120.3255 0.5 | 다쉐루 옛 거리 카페|大学路|Daxue Road Cafés|大学路 | 붉은 담 카페 거리 | Red-wall café street | Daxue Road Qingdao
gm_z1 | P gm_sandcastle fun 13.5149 144.8044 1.5 | 괌 디너쇼|关岛晚餐秀|Guam Dinner Shows|ディナーショー | 폴리네시안 디너쇼 | Polynesian dinner show | Tumon Guam
nk_z2 | P nk_chinatown_lantern night 32.7415 129.8753 1 | 나가사키 랜턴 페스티벌 (음력설)|长崎灯会|Nagasaki Lantern Festival|長崎ランタンフェスティバル | 음력설 등불 축제 · 날짜 확인 | Lunar New Year lanterns; check dates | Nagasaki Shinchi Chinatown
kb_z1 | P kb_sannomiya_shop shop 34.6920 135.1949 1 | 산노미야 센터가|三宫中心街|Sannomiya Center Street|三宮センター街 | 지붕 상점가 | Covered shopping street | Sannomiya Center Gai
mc_z4 | P mc_bungee fun 22.1798 113.5368 0.5 | 마카오 타워 번지점프|澳门塔笨猪跳|Macau Tower Bungee|マカオタワー・バンジー | 233m 번지점프 | 233m bungee jump | Macau Tower
sh_z3 | P sh_shikumen palace 31.2200 121.4730 0.75 | 석고문 옛집 (우리샹 박물관)|石库门屋里厢|Shikumen Open House Museum|石庫門博物館 | 옛 상하이 주택 | Old Shanghai house | Shikumen Open House Museum
sh_z1 | P sh_fuxing nature 31.2187 121.4646 0.5 | 푸싱 공원|复兴公园|Fuxing Park|復興公園 | 아침 태극권 공원 | Morning tai chi park | Fuxing Park
ok_z1 | P ok_dfs shop 26.2190 127.6970 1.5 | T 갤러리아 오키나와 면세점|T广场冲绳|T Galleria Okinawa|Tギャラリア沖縄 | 시내 면세점 | Downtown duty free | T Galleria Okinawa
ok_z3 | P ok_emerald nature 26.6995 127.8784 0.5 | 에메랄드 비치|翡翠海滩|Emerald Beach|エメラルドビーチ | 수족관 옆 해변 | Beach next to the aquarium | Emerald Beach Okinawa
ng_z4 | P ng_nagashima fun 35.0307 136.7333 5 | 나가시마 스파랜드|长岛温泉乐园|Nagashima Spa Land|ナガシマスパーランド | 놀이공원·아울렛 | Amusement park and outlets | Nagashima Spa Land
"""
NEW_ZONES = {"sn_z4": ("sn_z3", "남부 | South"), "tk_z6": ("tk_z5", "긴자·도쿄역 | Ginza & Tokyo Stn"), "ky_z5": ("ky_z4", "교토역·가와라마치 | Kyoto Stn & Kawaramachi")}   # 새 구역: 이 구역 뒤에 만든다
