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
