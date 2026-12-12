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
gunsan_hirotsu palace gunsan 35.9875 126.7090 0.5 day | 히로쓰 가옥|广津家屋|Hirotsu House|広津家屋 | 일제강점기 일본식 2층 목조 가옥 | Japanese-style wooden house from the colonial era | 군산시 구영1길 17
gunsan_customs palace gunsan 35.9893 126.7139 0.5 day | 옛 군산세관|旧群山海关|Old Gunsan Customs House|旧群山税関 | 1908년 지은 붉은 벽돌 세관 건물 | Red-brick customs house built in 1908 | 군산시 해망로 244-7
gunsan_wolmyeong nature gunsan 35.9935 126.7110 1 day | 월명공원|月明公园|Wolmyeong Park|月明公園 | 시내와 금강 하구가 보이는 산책 공원 | Hill park with views of the city and Geumgang estuary | 군산시 월명동 일대
mokpo_samhakdo nature mokpo 34.7820 126.3960 1 day | 삼학도|三鹤岛|Samhakdo|三鶴島 | 유달산 건너편 섬 공원 · 산책길 | Island park across from Yudalsan with walking paths | 목포시 산정동 삼학도
mokpo_sihwa fun mokpo 34.7810 126.3770 0.75 day | 서산동 시화골목|西山洞诗画胡同|Seosan-dong Poetry Alley|西山洞詩画路地 | 언덕 골목을 채운 시와 그림 · 영화 촬영지 | Hillside alley of poems and murals, a film location | 목포시 서산동 일대
mokpo_nojeok nature mokpo 34.7880 126.3800 0.5 day | 노적봉|露积峰|Nojeokbong Peak|露積峰 | 유달산 아래 바위 봉우리 · 이순신 전설 | Rock peak below Yudalsan tied to an Admiral Yi legend | 목포시 유달로 일대
danyang_gudambong nature danyang 36.9380 128.2720 1 day | 구담봉|龟潭峰|Gudambong Peak|亀潭峰 | 충주호 위로 솟은 바위 봉우리 · 유람선 전망 | Rocky peak over Chungjuho Lake, seen from cruise boats | 단양군 단성면 장회리
danyang_paragliding fun danyang 36.9890 128.3530 1.5 day | 양방산 패러글라이딩|阳方山滑翔伞|Yangbangsan Paragliding|陽方山パラグライダー | 양방산 활공장 · 단양 시내와 남한강 전망 | Paragliding launch over Danyang town and the Namhangang | 단양군 단양읍 양방산
danyang_seokmun nature danyang 36.9880 128.3830 0.75 day | 석문|石门|Seokmun Stone Gate|石門 | 남한강변 무지개 모양 돌문 · 단양팔경 | Arch-shaped stone gate by the river, one of Danyang's eight views | 단양군 매포읍 하괴리
pohang_bogyeongsa palace pohang 36.2457 129.3237 1.5 day | 보경사|宝镜寺|Bogyeongsa Temple|宝鏡寺 | 내연산 계곡 입구의 절 · 폭포 산책길 | Temple at the mouth of Naeyeonsan's waterfall valley | 포항시 북구 송라면 보경로 523
pohang_yeono palace pohang 36.0453 129.4895 1 day | 연오랑세오녀 테마공원|延乌郎细乌女主题公园|Yeonorang Seonyeo Theme Park|延烏郎細烏女テーマ公園 | 신라 설화를 주제로 한 바닷가 공원 | Seaside park based on a Silla legend | 포항시 남구 호미곶면 일대
pohang_songdo nature pohang 36.0340 129.3780 1 eve | 송도해수욕장|松岛海水浴场|Songdo Beach (Pohang)|松島海水浴場 | 시내 가까운 해변 · 바다 위 조형물 | Beach near downtown with a sea sculpture | 포항시 남구 송도동
sokcho_cheongcho nature sokcho 38.1950 128.5850 1 eve | 청초호|青草湖|Cheongchoho Lake|青草湖 | 시내 호수 · 호수 둘레 산책 | Lake in the city with a lakeside walk | 속초시 청초호반로 일대
sokcho_oeongchi nature sokcho 38.1720 128.6050 1 am | 외옹치 바다향기로|外瓮峙海香路|Oeongchi Seaside Trail|外瓮峙海の香り路 | 바다 위 데크 산책길 · 속초해수욕장에서 이어짐 | Seaside boardwalk linked to Sokcho Beach | 속초시 대포동 외옹치항 일대
sokcho_sinheungsa palace sokcho 38.1695 128.4900 1 day | 신흥사|新兴寺|Sinheungsa Temple|新興寺 | 설악산 입구의 절 · 큰 청동 불상 | Temple at the entrance to Seoraksan with a large bronze Buddha | 속초시 설악산로 1137
chuncheon_legoland fun chuncheon 37.8890 127.7020 4 day | 레고랜드 코리아|乐高乐园韩国|Legoland Korea|レゴランド・コリア | 하중도의 레고 테마파크 · 아이와 | Lego theme park on Hajungdo island, for families | 춘천시 하중도길 128
chuncheon_cheongpyeongsa palace chuncheon 37.9850 127.8100 2 day | 청평사|清平寺|Cheongpyeongsa Temple|清平寺 | 소양호에서 배로 건너가는 산속 절 | Mountain temple reached by boat across Soyangho | 춘천시 북산면 청평리
chuncheon_gubongsan cafe chuncheon 37.8945 127.7713 1.5 eve | 구봉산 카페거리|九峰山咖啡街|Gubongsan Café Street|九峰山カフェ通り | 춘천 시내가 내려다보이는 언덕 카페 거리 | Hillside café street overlooking Chuncheon | 춘천시 동면 순환대로 일대
damyang_myeongokheon palace damyang 35.2273 127.0405 0.75 day | 명옥헌원림|鸣玉轩园林|Myeongokheon Garden|鳴玉軒園林 | 연못과 배롱나무가 있는 옛 정원 · 여름 꽃 | Old garden with a pond and crape myrtles, best in summer | 담양군 고서면 후산길 103
damyang_sigyeongjeong palace damyang 35.1830 127.0110 0.5 day | 식영정|息影亭|Sigyeongjeong Pavilion|息影亭 | 가사문학의 무대가 된 언덕 위 정자 | Hilltop pavilion tied to Korean gasa poetry | 담양군 남면 지곡리
damyang_gamagol nature damyang 35.4167 127.0000 1.5 day | 가마골 생태공원|釜谷生态公园|Gamagol Eco Park|釜谷生態公園 | 영산강이 시작되는 계곡 공원 | Valley park at the source of the Yeongsangang | 담양군 용면 용연리
gapyeong_homyeong nature gapyeong 37.7417 127.4378 1.5 day | 호명호수|虎鸣湖|Homyeong Lake|虎鳴湖 | 산 위 호수 · 청평 쪽 버스로 올라감 | Hilltop lake reached by bus from Cheongpyeong | 가평군 청평면 호명리
gapyeong_yongchu nature gapyeong 37.8600 127.5100 1.5 day | 용추계곡|龙湫溪谷|Yongchu Valley|龍湫渓谷 | 맑은 물이 흐르는 계곡 산책길 · 여름 물놀이 | Clear-water valley trail, popular in summer | 가평군 가평읍 승안리
gapyeong_cheongpyeong nature gapyeong 37.7270 127.4400 1 eve | 청평호|清平湖|Cheongpyeong Lake|清平湖 | 수상레저와 호숫가 카페 · 북한강 | Lake on the Bukhangang for water sports and lakeside cafés | 가평군 청평면 일대
wonju_parkkyongni palace wonju 37.3270 127.9330 1 day | 박경리문학공원|朴景利文学公园|Park Kyong-ni Literature Park|朴景利文学公園 | 소설 '토지' 작가의 옛집과 정원 | Former home and garden of the author of Toji | 원주시 토지길 1
wonju_yongsomak palace wonju 37.3270 128.1200 0.5 day | 용소막성당|龙沼幕圣堂|Yongsomak Catholic Church|龍沼幕聖堂 | 1915년 지은 붉은 벽돌 성당 | Red-brick church built in 1915 | 원주시 신림면 구학산로 1857
wonju_railbike fun wonju 37.3240 127.8550 1.5 day | 원주 레일바이크|原州铁路自行车|Wonju Rail Bike|原州レールバイク | 옛 중앙선 철길을 달리는 레일바이크 · 간현 | Rail bikes on the old Jungang Line tracks near Ganhyeon | 원주시 지정면 판대리
paju_byeokchoji nature paju 37.7860 126.9110 2 day | 벽초지수목원|碧草池树木园|Byeokchoji Arboretum|碧草池樹木園 | 연못과 정원이 있는 수목원 | Arboretum with ponds and themed gardens | 파주시 광탄면 부흥로 242
paju_provence shop paju 37.7270 126.7180 1.5 eve | 프로방스마을|普罗旺斯村|Provence Village|プロヴァンス村 | 알록달록한 건물의 쇼핑·식당 마을 | Colourful village of shops and restaurants | 파주시 탄현면 새오리로 69
paju_odusan palace paju 37.7740 126.6770 1 day | 오두산 통일전망대|乌头山统一展望台|Odusan Unification Observatory|烏頭山統一展望台 | 한강 건너 북한 땅을 보는 전망대 | Observatory looking across the river to North Korea | 파주시 탄현면 필승로 369
suwon_banghwa palace suwon 37.2880 127.0190 0.5 eve | 방화수류정|访花随柳亭|Banghwasuryujeong Pavilion|訪花随柳亭 | 수원화성 동북쪽 정자 · 용연 연못 야경 | Pavilion on Hwaseong's north-east corner by Yongyeon pond | 수원시 팔달구 수원천로392번길
suwon_janganmun palace suwon 37.2895 127.0140 0.3 eve | 장안문|长安门|Janganmun Gate|長安門 | 수원화성의 북쪽 정문 | North main gate of Hwaseong Fortress | 수원시 팔달구 정조로 911
suwon_gwanggyo nature suwon 37.2840 127.0650 1 eve | 광교호수공원|光教湖水公园|Gwanggyo Lake Park|光教湖水公園 | 두 호수를 잇는 큰 공원 · 야경 | Large park joining two lakes, lit at night | 수원시 영통구 광교호수로 57
jecheon_bakdaljae nature jecheon 37.0817 128.0480 0.5 day | 박달재|朴达岭|Bakdaljae Pass|朴達峠 | 노래로 알려진 고개 · 목각 공원 | Mountain pass known from a folk song, with wood carvings | 제천시 백운면 평동리
jecheon_monorail fun jecheon 36.9960 128.1650 1.5 day | 청풍호 관광모노레일|清风湖观光单轨|Cheongpungho Monorail|清風湖観光モノレール | 비봉산 정상까지 오르는 모노레일 · 호수 전망 | Monorail up Bibongsan for lake views | 제천시 청풍면 문화재길 166
jecheon_jeongbangsa palace jecheon 36.9920 128.1210 1 day | 정방사|净芳寺|Jeongbangsa Temple|浄芳寺 | 절벽에 붙은 작은 절 · 청풍호 전망 | Small cliffside temple with lake views | 제천시 수산면 옥순봉로12길
buyeo_nakhwaam palace buyeo 36.2860 126.9120 0.75 day | 낙화암·고란사|落花岩·皋兰寺|Nakhwaam Rock & Goransa|落花岩・皐蘭寺 | 부소산 끝 백마강 절벽과 작은 절 | Cliff over the Baengmagang and a small temple at Busosan's end | 부여군 부여읍 쌍북리
buyeo_gudeurae fun buyeo 36.2850 126.9070 1 day | 구드래나루터|九德来渡口|Gudeurae Ferry Pier|クドゥレ渡し場 | 백마강 황포돛배 타는 곳 | Pier for sailboat rides on the Baengmagang | 부여군 부여읍 나루터로 72
buyeo_seongheung nature buyeo 36.2214 126.8669 1 eve | 성흥산성 사랑나무|圣兴山城爱情树|Seongheungsanseong Love Tree|聖興山城の愛の木 | 백제 산성 위 큰 느티나무 · 노을 | Big zelkova on a Baekje fortress, known for sunsets | 부여군 임천면 군사리
namwon_baemsagol nature namwon 35.3980 127.5760 2 day | 지리산 뱀사골|智异山蛇谷|Baemsagol Valley, Jirisan|智異山ペムサゴル | 지리산 계곡 산책길 · 가을 단풍 | Jirisan valley trail, best in autumn | 남원시 산내면 부운리
namwon_baraebong nature namwon 35.4334 127.5378 3 am | 지리산 바래봉|智异山钵来峰|Baraebong Peak, Jirisan|智異山パレボン | 봄 철쭉으로 알려진 봉우리 | Peak known for spring azaleas | 남원시 운봉읍 용산리
namwon_gyoryong palace namwon 35.4280 127.3720 1 day | 교룡산성|蛟龙山城|Gyoryongsanseong Fortress|蛟龍山城 | 남원 시내 뒤 옛 산성 · 선국사 | Old mountain fortress behind Namwon with Seonguksa | 남원시 산곡동
gyeongju_yangdong palace gyeongju 36.0010 129.2560 1.5 day | 양동마을|良洞村|Yangdong Village|良洞村 | 유네스코 세계유산 양반 마을 | UNESCO-listed village of noble clan houses | 경주시 강동면 양동마을길 134
gyeongju_woljeonggyo night gyeongju 35.8290 129.2160 0.5 night | 월정교|月精桥|Woljeonggyo Bridge|月精橋 | 복원한 신라 다리 · 밤 조명 | Restored Silla bridge, lit up at night | 경주시 교동 274
daegu_donghwasa palace daegu 35.9950 128.6930 1.5 day | 동화사|桐华寺|Donghwasa Temple|桐華寺 | 팔공산 기슭의 큰 절 · 대형 석불 | Large temple on Palgongsan with a giant stone Buddha | 대구시 동구 동화사1길 1
daegu_arboretum nature daegu 35.8000 128.5240 1.5 day | 대구수목원|大邱树木园|Daegu Arboretum|大邱樹木園 | 옛 쓰레기 매립장을 바꾼 수목원 | Arboretum built on a former landfill | 대구시 달서구 화암로 342
tongyeong_parkkyongni palace tongyeong 34.7900 128.3880 1 day | 박경리기념관|朴景利纪念馆|Park Kyong-ni Memorial Hall|朴景利記念館 | 통영 출신 작가 박경리 기념관 | Memorial hall for Tongyeong-born author Park Kyong-ni | 통영시 산양읍 산양중앙로 173
tongyeong_ganguan night tongyeong 34.8440 128.4250 1 night | 강구안|江口岸|Gangguan Harbour|江口岸 | 중앙시장 앞 항구 산책 · 거북선 모형 | Harbour walk by the central market with a turtle-ship model | 통영시 중앙동 강구안
ulsan_bangucheon palace ulsan 35.6100 129.1740 1.5 day | 반구천 암각화|盘龟川岩刻画|Bangucheon Petroglyphs|盤亀川岩刻画 | 선사시대 고래 그림 바위 · 유네스코 세계유산 | Prehistoric rock carvings of whales, a UNESCO World Heritage Site | 울산시 울주군 언양읍 대곡리
ulsan_seuldo nature ulsan 35.4970 129.4370 0.75 eve | 슬도|瑟岛|Seuldo Island|瑟島 | 방어진 끝 작은 섬 · 등대와 바다 산책 | Small island at Bangeojin's tip with a lighthouse walk | 울산시 동구 방어동
incheon_wolmi nature incheon 37.4740 126.6050 1.5 day | 월미공원|月尾公园|Wolmi Park|月尾公園 | 월미산 둘레 숲길 · 전망대 | Forest paths and lookout on Wolmisan | 인천시 중구 월미로 131-22
incheon_grandpark nature incheon 37.4580 126.7520 2 day | 인천대공원|仁川大公园|Incheon Grand Park|仁川大公園 | 수목원과 호수가 있는 큰 공원 | Large park with an arboretum and lake | 인천시 남동구 무네미로 236
andong_buyongdae nature andong 36.5420 128.5170 0.75 day | 부용대|芙蓉台|Buyongdae Cliff|芙蓉台 | 하회마을이 내려다보이는 강 건너 절벽 | Cliff across the river overlooking Hahoe Village | 안동시 풍천면 광덕리
andong_imcheonggak palace andong 36.5770 128.7400 0.5 day | 임청각|临清阁|Imcheonggak House|臨清閣 | 독립운동가 이상룡의 옛집 | Historic home of independence activist Yi Sang-ryong | 안동시 임청각길 63
namhae_mijo nature namhae 34.7140 128.0450 1 day | 미조항|弥助港|Mijo Port|弥助港 | 멸치·갈치 어항 · 남해 남쪽 끝 | Anchovy and hairtail fishing port at Namhae's southern tip | 남해군 미조면 미조리
namhae_songjeong nature namhae 34.7450 128.0050 1 day | 송정솔바람해변|松亭松风海边|Songjeong Solbaram Beach|松亭ソルバラム海辺 | 소나무 숲이 감싼 해변 | Beach framed by a pine grove | 남해군 미조면 송정리
daejeon_daedong nature daejeon 36.3330 127.4500 1 eve | 대동하늘공원|大东天空公园|Daedong Sky Park|大東空公園 | 벽화 마을 언덕 위 풍차와 시내 야경 | Windmill on a mural-village hill with city night views | 대전시 동구 동대전로110번길 182
daejeon_oworld fun daejeon 36.2860 127.3980 3 day | 대전 오월드|大田O世界|Daejeon O-World|大田Oワールド | 동물원과 놀이공원 · 아이와 | Zoo and amusement park for families | 대전시 중구 사정공원로 70
cheongju_goinswae palace cheongju 36.6430 127.4720 1 day | 청주고인쇄박물관|清州古印刷博物馆|Cheongju Early Printing Museum|清州古印刷博物館 | 직지와 금속활자 인쇄 박물관 | Museum of Jikji and early metal-type printing | 청주시 흥덕구 직지대로 713
cheongju_jeongbuk nature cheongju 36.6770 127.4560 0.75 eve | 정북동 토성|井北洞土城|Jeongbuk-dong Earthen Fortress|井北洞土城 | 들판 위 옛 흙성 · 노을 명소 | Ancient earthen fortress in the fields, known for sunsets | 청주시 청원구 정북동
pocheon_hwajeokyeon nature pocheon 38.0760 127.2520 0.75 day | 화적연|禾积渊|Hwajeokyeon Pool|禾積淵 | 한탄강 위 볏가리 모양 바위 | Rock shaped like a rice stack over the Hantangang | 포천시 영북면 자일리
pocheon_baegun nature pocheon 38.0670 127.4100 1.5 day | 백운계곡|白云溪谷|Baegun Valley|白雲渓谷 | 여름 물놀이 계곡 · 이동갈비마을 근처 | Summer swimming valley near Idong galbi village | 포천시 이동면 도평리
asan_jijunghae shop asan 36.7900 127.0750 1 eve | 지중해마을|地中海村|Jijunghae Village|地中海村 | 흰 벽 건물의 카페·상점 거리 | White-walled café and shop street | 아산시 탕정면 탕정면로8번길
asan_pinnacle nature asan 36.9010 126.9330 1.5 day | 피나클랜드|皮纳克乐园|Pinnacle Land|ピナクルランド | 옛 채석장을 꾸민 정원 | Gardens built on a former quarry | 아산시 영인면 월선길 20-42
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
"""
NEW_ZONES = {"sn_z4": ("sn_z3", "남부 | South")}   # 새 구역: 이 구역 뒤에 만든다
