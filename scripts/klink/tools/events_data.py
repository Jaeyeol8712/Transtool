# -*- coding: utf-8 -*-
"""지역 행사 자료 한 벌 (2026-12-24 대표 승인). K링크가 먼저 쓰고, 나중에 사이트 행사 달력·상세 글도 이 자료를 쓴다.
고치는 곳은 여기 하나: 고친 뒤 `python3 scripts/klink/tools/events_data.py` → build/events.json → K링크 묶기.
규칙
- s·e 는 주최 쪽·관광 기관이 발표한 날짜만. 아직이면 비우고 prev 에 지난 날짜를 적는다(화면: '발표 전', 담기 없음).
- 해마다 날짜가 같은 행사는 every=1. 끝난 행사는 화면에서 저절로 사라진다 → 다음 해 날짜로 고친다.
- 자리를 모르면 lat·lng 를 비운다(핀·담기 없음, 정보만). 확인 못 한 값은 비워 두면 '확인 필요'로 보인다.
- K팝 공연은 아래 kc() 로 적는다(kp=1): 화면 'K팝' 칸에 모이고, 사이트 여행 글에는 나가지 않는다(build.py klink_event_line). 예매처 주소는 넣지 않는다.
- old=1: places.json 에도 있는 장소(저장한 기록이 사라지지 않게 id 를 그대로 쓴다)."""
import json, os, re, datetime
MC = ('문화체육관광부 지역축제', 'https://www.mcst.go.kr/site/s_culture/festival/festivalList.jsp')
CHK = '2026-12-24'
def ev(id, r, c, n, d, venue, s=None, e=None, prev=None, at=None, o=(10, 18), best='any', h=2.0, cost=None, fee=None, hours=None, src=None, old=0, every=0, tel=None, pk=None):   # pk: 여러 날 가운데 가장 볼 만한 날(여행을 이 날에 맞춘다)
    x = {'id': id, 'r': r, 'c': c, 'n': dict(zip(('ko', 'en', 'zh', 'ja'), n)), 'd': dict(zip(('ko', 'en', 'zh', 'ja'), d)), 'o': list(o), 'best': best, 'h': h, 'st': venue,
         'ev': {k: v for k, v in dict(s=s, e=e, prev=prev, fee=fee, hours=hours, src=src, every=every, tel=tel, pk=pk, chk=CHK).items() if v}}
    if at: x['lat'], x['lng'] = at
    else: x['na'] = 1
    if cost: x['cost'] = cost
    elif fee and fee[0] == '무료': x['cost'] = 0
    else: x['est'] = 1
    if old: x['old'] = 1
    return x
FREE = ['무료', 'Free', '免费', '無料']
E = [
 # ── 국내: 날짜 확정 ──
 ev('hwacheon_trout', 'hwacheon', 'fun', ['화천 산천어축제', 'Hwacheon Sancheoneo Ice Festival', '华川山鳟鱼庆典', '華川ヤマメ祭り'], ['얼음 위에서 산천어를 낚는 겨울 축제', 'Ice fishing for mountain trout', '在冰面上钓山鳟鱼的冬季庆典', '氷の上でヤマメを釣る冬祭り'], '화천군 화천읍 산천어길 137 일원',
    '2027-01-09', '2027-01-31', at=(38.106, 127.706), o=(9, 18), best='am', h=3.0, cost=25000, fee=['성인 25,000원 (15,000원은 상품권 등으로 환원)', 'Adult ₩25,000 (₩15,000 returned as vouchers)', '成人 25,000韩元（返还 15,000韩元代金券）', '大人 25,000ウォン（15,000ウォン分を還元）'], hours='09:00~18:00 · 밤낚시 18:00~21:00', src=MC, old=1, tel='1688-3005'),
 ev('ev_pyeongchang_trout', 'pyeongchang', 'fun', ['평창송어축제', 'Pyeongchang Trout Festival', '平昌鳟鱼庆典', '平昌マス祭り'], ['꽁꽁 언 강에서 즐기는 송어 얼음낚시', 'Ice fishing for trout on a frozen river', '在冰封河面上体验钓鳟鱼', '凍った川でマスの氷上釣り'], '평창군 진부면 오대천 일원',
    '2027-01-08', '2027-02-09', at=(37.6365, 128.5575), o=(9, 17), best='am', h=3.0, hours='09:00~17:00', src=MC, tel='033-336-4000'),
 ev('ev_cheorwon_ice', 'cheorwon', 'nature', ['철원 한탄강 얼음트레킹 축제', 'Cheorwon Hantangang Ice Trekking', '铁原汉滩江冰上徒步庆典', '鉄原・漢灘江 氷上トレッキング祭り'], ['언 강 위와 물윗길을 걷는 겨울 트레킹', 'Walk along the frozen Hantangang gorge', '沿冰封的汉滩江峡谷徒步', '凍った漢灘江の峡谷を歩く'], '철원군 한탄강 물윗길 일원',
    '2027-01-16', '2027-02-14', at=(38.20658, 127.27022), o=(10, 17), h=2.5, hours='10:00~17:00', src=MC, tel='033-455-7072'),
 ev('ev_pocheon_dongjanggun', 'pocheon', 'fun', ['포천 백운계곡 동장군축제', 'Pocheon Baegun Valley Winter Festival', '抱川白云溪谷冬将军庆典', '抱川・白雲渓谷 冬将軍祭り'], ['얼음기둥과 눈썰매, 얼음낚시', 'Ice pillars, sledding and ice fishing', '冰柱、雪橇与冰钓', '氷柱、そり、氷上釣り'], '포천시 이동면 백운계곡 일원',
    '2026-12-24', '2027-02-09', at=(38.0708, 127.4062), o=(9, 17), h=2.5, hours='09:00~17:00', src=MC, tel='031-536-9917'),
 ev('ev_seoul_lantern', 'seoul', 'night', ['서울빛초롱축제', 'Seoul Lantern Festival', '首尔灯笼节', 'ソウルランタンフェスティバル'], ['밤 물길을 밝히는 등불 조형물', 'Glowing lantern art along the stream', '点亮夜晚水岸的灯笼艺术', '夜の水辺を照らすランタンアート'], '서울 종로구 청계천 일원',
    '2026-12-11', '2027-01-31', at=(37.5692, 126.9779), o=(18, 23), best='night', h=1.0, hours='18:00~23:00', src=MC, tel='02-3788-8168'),
 ev('ev_seoul_light_gwanghwamun', 'seoul', 'night', ['서울라이트 광화문', 'Seoul Light Gwanghwamun', '首尔之光·光化门', 'ソウルライト光化門'], ['광화문에 펼쳐지는 빛 공연', 'Light show on Gwanghwamun Gate', '在光化门上演的灯光秀', '光化門に映し出される光のショー'], '서울 종로구 광화문광장 일원',
    '2026-12-11', '2027-01-10', at=(37.5757, 126.9769), o=(18, 23), best='night', h=0.75, hours='18:00~23:00', src=MC, tel='02-2133-1936'),
 ev('ev_haeundae_light', 'busan', 'night', ['해운대 빛축제', 'Haeundae Lighting Festival', '海云台灯光节', '海雲台光祭り'], ['해변과 거리를 수놓는 겨울 불빛', 'Winter lights by the beach', '点缀海滩与街道的冬日灯光', '海辺と通りを彩る冬の灯り'], '부산 해운대구 해운대해수욕장 일원',
    '2026-11-28', '2027-01-10', at=(35.1592, 129.1601), o=(18, 23), best='night', h=1.0, hours='18:00~23:00', src=MC, tel='051-749-4062'),
 ev('ev_gwangbok_tree', 'busan', 'night', ['광복로 겨울빛 트리축제', 'Gwangbok-ro Winter Tree Festival', '光复路冬日圣诞树庆典', '光復路 冬のツリー祭り'], ['원도심 거리를 채우는 대형 트리와 조명', 'Giant trees and lights downtown', '老城街道上的巨型圣诞树与灯饰', '旧市街を彩る大きなツリーと灯り'], '부산 중구 광복로 일원',
    '2026-12-04', '2027-01-31', at=(35.0995, 129.0305), o=(17.5, 22.5), best='night', h=1.0, hours='17:30~22:30', src=MC, tel='051-600-4085'),
 ev('ev_gongju_chestnut', 'gongju', 'food', ['겨울공주 군밤축제', 'Gongju Roasted Chestnut Festival', '公州烤栗子庆典', '公州 焼き栗祭り'], ['공주 알밤을 불에 구워 먹는 겨울 축제', 'Roast local chestnuts over the fire', '围炉烤公州栗子的冬季庆典', '名産の栗を焼いて味わう冬祭り'], '충남 공주시',
    '2027-01-20', '2027-01-24', hours='11:00~20:00', src=MC, tel='041-840-8401'),
 ev('ev_sangju_gotgam', 'sangju', 'food', ['상주곶감축제', 'Sangju Dried Persimmon Festival', '尚州柿饼庆典', '尚州 干し柿祭り'], ['설 앞두고 열리는 상주 곶감 장터', 'Dried persimmon market before Lunar New Year', '春节前的尚州柿饼集市', '旧正月前の干し柿市'], '경북 상주시',
    '2027-01-22', '2027-01-24', hours='10:00~18:00', src=MC, tel='054-537-7529'),
 ev('ev_yeongdong_gotgam', 'yeongdong', 'food', ['영동곶감축제', 'Yeongdong Dried Persimmon Festival', '永同柿饼庆典', '永同 干し柿祭り'], ['영동 곶감과 겨울 먹거리 장터', 'Dried persimmons and winter treats', '永同柿饼与冬季美食集市', '干し柿と冬の味の市'], '충북 영동군',
    '2027-01-22', '2027-01-24', hours='10:00~18:00', src=MC, tel='043-745-8922'),
 ev('ev_seoul_jazz', 'seoul', 'fun', ['서울재즈페스티벌', 'Seoul Jazz Festival', '首尔爵士音乐节', 'ソウルジャズフェスティバル'], ['올림픽공원에서 사흘 동안 열리는 봄 음악 축제', 'Three days of music at Olympic Park', '在奥林匹克公园举办的三天春季音乐节', 'オリンピック公園で3日間の春の音楽祭'], '서울 송파구 올림픽공원',
    '2027-05-21', '2027-05-23', at=(37.5207, 127.1215), o=(12, 22), best='eve', h=5.0, fee=['유료 (가격·예매일 발표 전)', 'Ticketed (prices not announced)', '收费（票价未公布）', '有料（料金は未発表）']),
 # ── 국내: 2027년 날짜 발표 전 ──
 ev('ev_taebaek_snow', 'taebaek', 'nature', ['태백산 눈축제', 'Taebaeksan Snow Festival', '太白山雪节', '太白山雪祭り'], ['큰 눈 조각과 눈썰매장', 'Giant snow sculptures and sledding', '大型雪雕与雪橇场', '大きな雪像とそり遊び'], '태백시 태백산국립공원 일원', prev=['2026-01-31', '2026-02-08']),
 ev('ev_daegwallyeong_snow', 'pyeongchang', 'nature', ['대관령눈꽃축제', 'Daegwallyeong Snow Festival', '大关岭雪花庆典', '大関嶺雪花祭り'], ['대관령에서 열리는 눈 조각 축제', 'Snow sculptures in the Daegwallyeong highlands', '在大关岭举行的雪雕庆典', '大関嶺で開かれる雪像の祭り'], '평창군 대관령면 일원', prev=['2026-02-13', '2026-02-22']),
 ev('ev_jeju_fire', 'jeju', 'fun', ['제주들불축제', 'Jeju Fire Festival', '济州野火节', '済州野焼き祭り'], ['새별오름에서 봄을 맞는 축제', 'Welcoming spring at Saebyeol Oreum', '在晓星岳迎接春天的庆典', 'セビョルオルムで春を迎える祭り'], '제주시 애월읍 새별오름 일원', prev=['2026-03-09', '2026-03-14']),
 ev('ev_gwangyang_maehwa', 'gwangyang', 'nature', ['광양매화축제', 'Gwangyang Maehwa Festival', '光阳梅花节', '光陽梅祭り'], ['섬진강 언덕을 덮는 매화', 'Plum blossoms above the Seomjin River', '覆满蟾津江畔山坡的梅花', '蟾津江の丘を覆う梅の花'], '광양시 다압면 매화마을 일원', prev=['2026-03-13', '2026-03-22']),
 ev('ev_gurye_sansuyu', 'gurye', 'nature', ['구례산수유꽃축제', 'Gurye Sansuyu Festival', '求礼山茱萸花节', '求礼サンシュユ祭り'], ['지리산 아래를 물들이는 노란 산수유꽃', 'Yellow cornelian blossoms below Jirisan', '染黄智异山脚的山茱萸花', '智異山の麓を黄色く染める花'], '구례군 산동면 지리산온천관광지 일원', prev=['2026-03-14', '2026-03-22']),
 ev('ev_gangneung_danoje', 'gangneung', 'palace', ['강릉단오제', 'Gangneung Danoje Festival', '江陵端午祭', '江陵端午祭'], ['유네스코 인류무형문화유산에 오른 단오 축제', 'UNESCO-listed Dano festival', '列入联合国教科文组织非遗的端午庆典', 'ユネスコ無形文化遺産の端午祭'], '강릉시 남대천 일원', prev=['2026-06-15', '2026-06-22']),
 ev('ev_boryeong_mud', 'boryeong', 'fun', ['보령머드축제', 'Boryeong Mud Festival', '保宁泥浆节', '保寧マッドフェスティバル'], ['대천해수욕장에서 즐기는 여름 머드 체험', 'Summer mud fun at Daecheon Beach', '在大川海水浴场体验夏日泥浆', '大川ビーチで楽しむ夏の泥遊び'], '보령시 대천해수욕장 일원', prev=['2026-07-24', '2026-08-09']),
 # ── 해외 ──
 ev('ev_cebu_sinulog', 'cebu', 'fun', ['세부 시눌로그 축제', 'Sinulog Festival', '宿务圣婴节', 'シヌログ祭り'], ['북소리와 춤으로 거리를 채우는 대행진', 'Grand parade of drums and dance', '鼓声与舞蹈的盛大游行', '太鼓と踊りの大パレード'], '세부 시티 스포츠 센터 일원',
    '2027-01-17', '2027-01-17', at=(10.3006, 123.8956), o=(8.5, 19), best='am', h=4.0, hours='대행진 08:30 무렵 시작 (바뀔 수 있음)'),
 ev('ev_kobe_luminarie', 'kobe', 'night', ['고베 루미나리에', 'Kobe Luminarie', '神户光之祭典', '神戸ルミナリエ'], ['지진 희생자를 기리는 빛의 축제', 'Festival of light in memory of the 1995 quake', '悼念地震遇难者的灯光祭典', '震災の記憶をつなぐ光の祭典'], '고베 메리켄파크·히가시유엔치·옛 외국인 거류지',
    '2027-01-29', '2027-02-07', at=(34.6826, 135.1867), o=(17, 21.5), best='night', h=1.5, fee=['메리켄파크 일부만 유료 (500~1,500엔)', 'Free except part of Meriken Park (¥500–1,500)', '仅美利坚公园部分区域收费（500~1,500日元）', 'メリケンパークの一部のみ有料（500~1,500円）'], hours='해 질 무렵~21:30', src=('고베시', 'https://www.city.kobe.lg.jp/a64051/284690987078.html')),
 ev('sp_snowfest', 'sapporo', 'nature', ['삿포로 눈축제', 'Sapporo Snow Festival', '札幌雪祭', 'さっぽろ雪まつり'], ['오도리 공원을 채우는 큰 눈 조각과 얼음 조각', 'Giant snow and ice sculptures at Odori Park', '大通公园里的巨型雪雕与冰雕', '大通公園に並ぶ大雪像と氷像'], '삿포로 오도리·스스키노·쓰도무',
    '2027-02-04', '2027-02-11', at=(43.0599, 141.3475), o=(10, 22), best='eve', h=2.0, fee=FREE, src=('삿포로 관광 누리집', 'https://www.sapporo.travel/'), old=1),
 ev('ev_otaru_snowlight', 'sapporo', 'night', ['오타루 눈빛거리', 'Otaru Snow Light Path', '小樽雪灯之路', '小樽雪あかりの路'], ['운하와 옛 철길에 켜는 촛불', 'Candles along the canal and old railway', '点亮运河与旧铁道的烛光', '運河と旧線路にともるキャンドル'], '오타루 운하 일원', prev=['2026-02-07', '2026-02-14'], src=('홋카이도 관광기구', 'https://www.visit-hokkaido.jp/event/detail_11004.html')),
 ev('nk_chinatown_lantern', 'nagasaki', 'night', ['나가사키 랜턴 페스티벌', 'Nagasaki Lantern Festival', '长崎灯会', '長崎ランタンフェスティバル'], ['차이나타운과 시내를 밝히는 등불 약 1만 5천 개', 'About 15,000 lanterns across the city', '约1.5万盏灯笼点亮唐人街与市区', '約1万5千個のランタンが街を彩る'], '나가사키 신치 중화가·주오 공원 일원',
    '2027-02-05', '2027-02-21', at=(32.7415, 129.8753), o=(12, 22), best='night', h=1.5, fee=FREE, old=1),
 ev('ev_tokyo_marathon', 'tokyo', 'fun', ['도쿄마라톤', 'Tokyo Marathon', '东京马拉松', '東京マラソン'], ['도청에서 도쿄역까지 달리는 도심 대회 · 참가 신청은 끝남', 'City race to Tokyo Station; entries closed', '从都厅跑到东京站的城市赛事，报名已截止', '都庁から東京駅まで走る大会・エントリーは終了'], '도쿄역 앞 결승점',
    '2027-03-07', '2027-03-07', at=(35.6815, 139.7645), o=(9, 16), best='am', h=1.5, hours='출발 09:10', src=('도쿄마라톤 공식', 'https://www.marathon.tokyo/en/about/outline/')),
 ev('ev_bangkok_songkran', 'bangkok', 'fun', ['방콕 송끄란', 'Songkran in Bangkok', '曼谷泼水节', 'バンコクのソンクラーン'], ['태국 새해에 벌어지는 거리 물놀이', 'Street water fights for Thai New Year', '泰国新年的街头泼水', 'タイ正月の水かけ祭り'], '방콕 카오산 로드·실롬 로드 일원',
    '2027-04-13', '2027-04-15', at=(13.7589, 100.4974), o=(11, 22), h=3.0, fee=FREE, src=('태국관광청 소식', 'https://www.tatnews.org/songkran-festival/'), every=1),
 ev('ev_chiangmai_songkran', 'chiangmai', 'fun', ['치앙마이 송끄란', 'Songkran in Chiang Mai', '清迈泼水节', 'チェンマイのソンクラーン'], ['옛 성 둘레 해자에서 즐기는 물놀이와 불상 행렬', 'Water fights by the old moat, Buddha procession', '古城护城河畔的泼水与佛像游行', '旧市街の堀での水かけと仏像行列'], '치앙마이 구시가 해자·타페 게이트 일원',
    '2027-04-13', '2027-04-15', at=(18.7878, 98.9933), o=(9, 21), h=3.0, fee=FREE, src=('태국관광청 소식', 'https://www.tatnews.org/songkran-festival/'), every=1),
 ev('ev_takayama_spring', 'takayama', 'palace', ['봄 다카야마 마쓰리', 'Takayama Spring Festival', '春季高山祭', '春の高山祭'], ['화려한 수레와 꼭두각시 공연', 'Ornate floats and puppet shows', '华丽花车与人偶表演', '豪華な屋台とからくり奉納'], '다카야마 히에 신사·옛 거리 일원',
    '2027-04-14', '2027-04-15', at=(36.1387, 137.2597), o=(9.5, 20.5), h=2.5, fee=FREE, hours='수레 09:30~ · 밤 축제 첫날 18:00~20:30 (2026년 기준)', src=('기후현 관광연맹', 'https://www.kankou-gifu.jp/event/detail_8488.html'), every=1),
 ev('ev_hakata_yamakasa', 'fukuoka', 'palace', ['하카타 기온 야마카사', 'Hakata Gion Yamakasa', '博多祇园山笠', '博多祇園山笠'], ['장식 가마 전시와 15일 새벽 가마 달리기', 'Decorated floats; the dawn race is on July 15', '装饰山笠展出，15日凌晨奔跑', '飾り山笠と15日早朝の追い山笠'], '후쿠오카 구시다 신사 일원',
    '2027-07-01', '2027-07-15', at=(33.5931, 130.4107), o=(9, 21), h=1.5, fee=['무료 (지정석은 유료)', 'Free (reserved seats extra)', '免费（指定席收费）', '無料（桟敷席は有料）'], hours='가마 달리기 7월 15일 04:59', pk='2027-07-15', src=('후쿠오카현 관광', 'https://www.crossroadfukuoka.jp/event/11429'), every=1),
 ev('ev_gion_matsuri', 'kyoto', 'palace', ['교토 기온마쓰리', 'Gion Matsuri', '京都祇园祭', '祇園祭'], ['7월 17일과 24일에 큰 수레가 시내를 도는 축제', 'Float processions on July 17 and 24', '7月17日与24日山鉾巡游', '7月17日と24日の山鉾巡行'], '교토 야사카 신사·시조 거리 일원',
    '2027-07-01', '2027-07-31', at=(35.0036, 135.7783), o=(9, 21), h=2.0, hours='수레 행진 7월 17일·24일 오전', pk='2027-07-17', src=('교토 관광 누리집', 'https://ja.kyoto.travel/event/major/gion/'), every=1),
 ev('ev_tenjin_matsuri', 'osaka', 'palace', ['오사카 덴진마쓰리', 'Tenjin Matsuri', '大阪天神祭', '天神祭'], ['25일 밤 배 행렬과 불꽃놀이', 'Boat procession and fireworks on July 25', '25日夜的船队巡游与烟花', '25日夜の船渡御と奉納花火'], '오사카 텐만구·오카와강 일원',
    '2027-07-24', '2027-07-25', at=(34.6961, 135.5128), o=(8, 22), best='eve', h=3.0, hours='24일 전야 · 25일 배 행렬과 불꽃놀이', pk='2027-07-25', src=('오사카 관광국', 'https://osaka-info.jp/event/osakatenmangu-tenjinsai/'), every=1),
]
# ── K팝 공연 (2026-12-24 대표 지시). 소속사·공연 발표를 옮긴 보도와 공연 일정 모음에서 확인한 날짜만. 시간·요금은 확인한 것만 적는다 ──
SO = ('Soompi 공연 일정 모음', 'https://www.soompi.com/article/1880039wpp/2027-k-pop-tour-masterlist-concerts-fan-meetings-and-more')
KT = ('코리아타임스', 'https://www.koreatimes.co.kr/entertainment/k-pop/20261220/k-pop-acts-fill-seouls-biggest-venues-to-open-2027')
V = {  # 공연장: 지역, 한국어(주소 대신), 영문 이름, 좌표(OpenStreetMap·위키데이터 확인 2026-12-24)
 'gocheok': ('seoul', '서울 구로구 고척스카이돔', 'Gocheok Sky Dome', (37.49833, 126.86667)), 'kspo': ('seoul', '서울 송파구 올림픽공원 KSPO DOME', 'KSPO DOME, Olympic Park', (37.51916, 127.12751)),
 'ticketlink': ('seoul', '서울 송파구 올림픽공원 티켓링크 라이브 아레나', 'ticketLINK Live Arena, Olympic Park', (37.51735, 127.1264)), 'hwajeong': ('seoul', '서울 성북구 고려대학교 화정체육관', 'Korea University Hwajeong Gymnasium', (37.59254, 127.0249)),
 'kbsarena': ('seoul', '서울 강서구 KBS아레나', 'KBS Arena', (37.5568, 126.84792)), 'inspire': ('incheon', '인천 영종도 인스파이어 네이버 아레나', 'NAVER ARENA at INSPIRE', (37.46676, 126.39059)),
 'munhak': ('incheon', '인천문학경기장 주경기장', 'Incheon Munhak Stadium', (37.43498, 126.6907)), 'kbsbusan': ('busan', '부산 수영구 KBS부산홀', 'KBS Busan Hall', (35.14513, 129.10884)),
 'tokyodome': ('tokyo', '도쿄돔', 'Tokyo Dome', (35.70556, 139.75194)), 'mufg': ('tokyo', '도쿄 MUFG 스타디움(국립경기장)', 'MUFG Stadium (National Stadium)', (35.6778, 139.7145)), 'kyocera': ('osaka', '교세라돔 오사카', 'Kyocera Dome Osaka', (34.6693, 135.4761)),
 'nagai': ('osaka', '오사카 얀마 스타디움 나가이', 'Yanmar Stadium Nagai', (34.61389, 135.51833)), 'paypay': ('fukuoka', '후쿠오카 미즈호 PayPay돔', 'Mizuho PayPay Dome Fukuoka', (33.59528, 130.36222)), 'nagoya': ('nagoya', '나고야 반테린돔', 'Vantelin Dome Nagoya', (35.18598, 136.94731)),
 'premist': ('sapporo', '삿포로 다이와하우스 프레미스트 돔', 'Daiwa House Premist Dome', (43.01517, 141.40977)), 'nissan': ('yokohama', '요코하마 닛산 스타디움', 'Nissan Stadium', (35.51004, 139.60625)), 'yokoarena': ('yokohama', '요코하마 아레나', 'Yokohama Arena', (35.51239, 139.62006)),
 'tpedome': ('taipei', '타이베이돔', 'Taipei Dome', (25.04233, 121.5601)), 'khstadium': ('kaohsiung', '가오슝 국가체육장', 'Kaohsiung National Stadium', (22.70278, 120.295)), 'kharena': ('kaohsiung', '가오슝 아레나', 'Kaohsiung Arena', (22.66861, 120.30191)),
 'kaitak': ('hongkong', '홍콩 카이탁 스타디움', 'Kai Tak Stadium', (22.32214, 114.19736)), 'awe': ('hongkong', '홍콩 아시아월드 아레나', 'AsiaWorld-Arena', (22.32144, 113.94325)), 'hkc': ('hongkong', '홍콩 콜리세움', 'Hong Kong Coliseum', (22.3015, 114.182)),
 'rajama': ('bangkok', '방콕 라차망칼라 국립경기장', 'Rajamangala National Stadium', (13.75541, 100.62213)), 'impact': ('bangkok', '방콕 임팩트 아레나', 'IMPACT Arena', (13.91327, 100.54795)),
 'sgnat': ('singapore', '싱가포르 국립경기장', 'Singapore National Stadium', (1.30441, 103.87426)), 'sgin': ('singapore', '싱가포르 실내경기장', 'Singapore Indoor Stadium', (1.30084, 103.87442)), 'bukit': ('kualalumpur', '쿠알라룸푸르 부킷잘릴 국립경기장', 'Bukit Jalil National Stadium', (3.05467, 101.69117)),
 'moa': ('manila', '마닐라 SM 몰 오브 아시아 아레나', 'SM Mall of Asia Arena', (14.53194, 120.98361)), 'vec': ('hanoi', '하노이 VEC 야외 무대', 'VEC outdoor stage, Hanoi', (21.08649, 105.86266)),
}
TK = ['유료 (예매처에서 확인)', 'Ticketed (check the official seller)', '收费（请在官方售票处确认）', '有料（公式販売元で確認）']
def kc(key, who, v, s, e, t=None, src=SO, enc=0, days=None, fee=None, hours=None, pk=None, r=None, st=None, at=None, name=None, ko=None, o=(17, 21.5)):
    """o: 도착~끝(일정이 공연 시작 뒤에 도착하지 않게 좁게 잡는다), who: 화면 이름(문자 하나면 네 언어 같음, 아니면 [ko, en, zh, ja]), t: 공연 제목, enc: 앙코르, days: 이어지지 않는 날 [ko, en, zh, ja]"""
    w = [who] * 4 if isinstance(who, str) else who
    r_, st_, en_, at_ = V[v] if v else (r, st, None, at)
    n = name or [w[0] + ' 콘서트', w[1] + ' Concert', w[2] + ' 演唱会', w[3] + ' コンサート']
    d = [f'‘{t}’' + (' 앙코르' if enc else '') + ' 공연', f'“{t}”' + (' encore' if enc else ''), f'“{t}”' + ('安可场' if enc else ''), f'「{t}」' + ('アンコール公演' if enc else '')] if t else [ko or 'K팝 공연', '', '', '']
    if days: d = [d[i] + ' · ' + days[i] for i in range(4)]
    if en_: d = [d[0]] + [(x + ' · ' if x else '') + en_ for x in d[1:]]
    x = ev('kp_' + key, r_, 'fun', n, d, st_, s, e, at=at_, o=o, best='eve', h=3.0, fee=fee or TK, hours=hours, src=src, pk=pk)
    x['ev']['kp'] = 1; return x
IUN = ['아이유', 'IU', 'IU', 'IU']; TYN = ['태연', 'TAEYEON', '泰妍', 'テヨン']; TXT = ['투모로우바이투게더', 'TXT', 'TXT', 'TXT']; BMN = ['베이비몬스터', 'BABYMONSTER', 'BABYMONSTER', 'BABYMONSTER']; BND = 'BOYNEXTDOOR'
YH = ('빅히트 뮤직 발표(연합뉴스)', 'https://www.koreancenter.or.kr/news/articleView.html?idxno=1453565')
KP = [
 # 국내
 kc('skz_seoul', 'Stray Kids', 'gocheok', '2027-01-01', '2027-01-02', 'RUN IT SEOUL SPECIAL', ('JYP 발표 보도', 'https://news.jkn.co.kr/post/1121192')),
 kc('mamamoo_seoul', ['마마무', 'MAMAMOO', 'MAMAMOO', 'MAMAMOO'], 'ticketlink', '2027-01-02', '2027-01-03', '4WARD', KT),
 kc('exokase_seoul', 'EXO-KASE', 'hwajeong', '2027-01-09', '2027-01-10', 'SILENT CITY'),
 kc('sjde_incheon', ['슈퍼주니어-D&E', 'Super Junior-D&E', 'Super Junior-D&E', 'Super Junior-D&E'], 'inspire', '2027-01-09', '2027-01-10', 'D&ESTIVAL: THE 15/15'),
 kc('wish_seoul', 'NCT WISH', 'gocheok', '2027-01-14', '2027-01-16', 'INTO THE WISH : Face Our WISH', ('NCT WISH 공식 공지', 'https://weverse.io/nctwish/notice/40039'), fee=['일반석 165,000원 · VIP 220,000원', 'Standard ₩165,000 · VIP ₩220,000', '普通席 165,000韩元 · VIP 220,000韩元', '一般席 165,000ウォン · VIP 220,000ウォン'], hours='14일 19:00 · 15일 18:00 · 16일 17:00', o=(16.5, 20.5)),
 kc('taeyeon_seoul', TYN, 'kspo', '2027-01-15', '2027-01-17', 'F.L.Y.', ('헤럴드뮤즈', 'https://heraldmuse.com/article/10941678')),
 kc('ateez_incheon', ['에이티즈', 'ATEEZ', 'ATEEZ', 'ATEEZ'], 'inspire', '2027-01-22', '2027-01-24', 'ZERO TO ALL'),
 kc('plave_seoul', ['플레이브', 'PLAVE', 'PLAVE', 'PLAVE'], 'gocheok', '2027-01-22', '2027-01-24', 'KEEP IT MANIC', KT, enc=1),
 kc('epikhigh_seoul', ['에픽하이', 'Epik High', 'Epik High', 'Epik High'], 'kspo', '2027-01-22', '2027-01-24', None, KT),
 kc('sj83z_busan', ['슈퍼주니어-83z', 'Super Junior-83z', 'Super Junior-83z', 'Super Junior-83z'], 'kbsbusan', '2027-01-23', '2027-01-24', '1983'),
 kc('ive_seoul', ['아이브', 'IVE', 'IVE', 'IVE'], 'kspo', '2027-01-29', '2027-01-31', 'SHOW WHAT I AM', ('스타쉽 발표(iMBC연예)', 'https://enews.imbc.com/M/Detail/525509'), enc=1),
 kc('kickflip_seoul', ['킥플립', 'KickFlip', 'KickFlip', 'KickFlip'], 'kbsarena', '2027-01-29', '2027-01-31', 'KICK OFF THE WALL'),
 kc('evan_incheon', 'EVAN', 'inspire', '2027-01-30', '2027-01-31', 'EVERLASTING'),
 kc('katseye_seoul', ['캣츠아이', 'KATSEYE', 'KATSEYE', 'KATSEYE'], 'kspo', '2027-02-04', '2027-02-04', 'THE WILDWORLD TOUR'),
 kc('zb1_seoul', ['제로베이스원', 'ZEROBASEONE', 'ZEROBASEONE', 'ZEROBASEONE'], 'hwajeong', '2027-02-05', '2027-02-07', 'INTO THE V'),
 kc('taeyong_seoul', ['태용', 'TAEYONG', 'TAEYONG', 'TAEYONG'], 'ticketlink', '2027-02-20', '2027-02-21', 'TY TRACK II – PA:JANG'),
 kc('cnblue_seoul', ['씨엔블루', 'CNBLUE', 'CNBLUE', 'CNBLUE'], 'kspo', '2027-02-20', '2027-02-21', None, ('스포츠월드', 'https://www.sportsworldi.com/newsView/20261029514591')),
 kc('onew_seoul', ['온유', 'ONEW', 'ONEW', 'ONEW'], None, '2027-03-05', '2027-03-07', 'ONEW THE LIVE : SOAR', r='seoul', st='서울'),
 kc('babymonster_seoul', BMN, 'kspo', '2027-05-07', '2027-05-09', 'CHOOM'),
 kc('bnd_incheon', BND, 'munhak', '2027-05-29', '2027-05-30', 'KNOCK ON Vol.2', enc=1),
 # 해외
 kc('txt_tokyo', TXT, 'tokyodome', '2027-01-07', '2027-01-08', 'STEAL THE WIND'),
 kc('gda_hanoi', '', 'vec', '2027-01-09', '2027-01-10', None, ('뉴스핌', 'https://www.newspim.com/news/view/20260904000453'), name=['골든디스크어워즈', 'Golden Disc Awards', '金唱片奖', 'ゴールデンディスクアワード'], ko='K팝 시상식'),
 kc('bigbang_kl', ['빅뱅', 'BIGBANG', 'BIGBANG', 'BIGBANG'], 'bukit', '2027-01-09', '2027-01-09', 'XX : COSMOS'),
 kc('bnd_hk', BND, 'awe', '2027-01-16', '2027-01-16', 'KNOCK ON Vol.2'),
 kc('skz_bangkok', 'Stray Kids', 'impact', '2027-01-16', '2027-01-17', 'RUN IT'),
 kc('iu_bangkok', IUN, 'rajama', '2027-01-16', '2027-01-17', 'A Known Person'),
 kc('bnd_singapore', BND, 'sgin', '2027-01-23', '2027-01-23', 'KNOCK ON Vol.2'),
 kc('katseye_yokohama', ['캣츠아이', 'KATSEYE', 'KATSEYE', 'KATSEYE'], 'yokoarena', '2027-01-27', '2027-01-27', 'THE WILDWORLD TOUR'),
 kc('katseye_manila', ['캣츠아이', 'KATSEYE', 'KATSEYE', 'KATSEYE'], 'moa', '2027-01-29', '2027-01-30', 'THE WILDWORLD TOUR'),
 kc('txt_osaka', TXT, 'kyocera', '2027-01-30', '2027-01-31', 'STEAL THE WIND'),
 kc('bnd_bangkok', BND, 'impact', '2027-01-30', '2027-01-30', 'KNOCK ON Vol.2'),
 kc('katseye_hk', ['캣츠아이', 'KATSEYE', 'KATSEYE', 'KATSEYE'], 'awe', '2027-02-01', '2027-02-01', 'THE WILDWORLD TOUR'),
 kc('enhypen_fukuoka', ['엔하이픈', 'ENHYPEN', 'ENHYPEN', 'ENHYPEN'], 'paypay', '2027-02-06', '2027-02-07', 'BLOOD SAGA'),
 kc('katseye_singapore', ['캣츠아이', 'KATSEYE', 'KATSEYE', 'KATSEYE'], 'sgin', '2027-02-10', '2027-02-10', 'THE WILDWORLD TOUR'),
 kc('katseye_bangkok', ['캣츠아이', 'KATSEYE', 'KATSEYE', 'KATSEYE'], 'impact', '2027-02-12', '2027-02-12', 'THE WILDWORLD TOUR'),
 kc('iu_kaohsiung', IUN, 'khstadium', '2027-02-13', '2027-02-14', 'A Known Person'),
 kc('enhypen_osaka', ['엔하이픈', 'ENHYPEN', 'ENHYPEN', 'ENHYPEN'], 'kyocera', '2027-02-19', '2027-02-20', 'BLOOD SAGA'),
 kc('txt_nagoya', TXT, 'nagoya', '2027-02-20', '2027-02-21', 'STEAL THE WIND'),
 kc('bigbang_kaohsiung', ['빅뱅', 'BIGBANG', 'BIGBANG', 'BIGBANG'], 'khstadium', '2027-02-26', '2027-02-28', 'XX : COSMOS'),
 kc('taeyeon_bangkok', TYN, 'impact', '2027-02-27', '2027-02-27', 'F.L.Y.'),
 kc('bts_hk', ['방탄소년단', 'BTS', 'BTS', 'BTS'], 'kaitak', '2027-03-04', '2027-03-07', 'ARIRANG', days=['3월 4·6·7일', 'Mar 4, 6, 7', '3月4·6·7日', '3月4·6·7日'], pk='2027-03-06', hours='19:30', o=(18.5, 22.5)),
 kc('txt_kaohsiung', TXT, 'kharena', '2027-03-05', '2027-03-07', 'STEAL THE WIND'),
 kc('iu_singapore', IUN, 'sgnat', '2027-03-06', '2027-03-07', 'A Known Person'),
 kc('skz_singapore', 'Stray Kids', 'sgin', '2027-03-06', '2027-03-07', 'RUN IT'),
 kc('enhypen_singapore', ['엔하이픈', 'ENHYPEN', 'ENHYPEN', 'ENHYPEN'], 'sgnat', '2027-03-14', '2027-03-14', 'BLOOD SAGA'),
 kc('taeyeon_hk', TYN, 'hkc', '2027-03-27', '2027-03-28', 'F.L.Y.'),
 kc('iu_kl', IUN, 'bukit', '2027-03-27', '2027-03-28', 'A Known Person'),
 kc('bts_sapporo', ['방탄소년단', 'BTS', 'BTS', 'BTS'], 'premist', '2027-03-27', '2027-03-28', 'ARIRANG', YH),
 kc('taeyeon_taipei', TYN, 'tpedome', '2027-04-03', '2027-04-03', 'F.L.Y.'),
 kc('iu_tokyo', IUN, 'tokyodome', '2027-04-07', '2027-04-08', 'A Known Person'),
 kc('bts_tokyo1', ['방탄소년단', 'BTS', 'BTS', 'BTS'], 'mufg', '2027-04-08', '2027-04-11', 'ARIRANG', YH, days=['4월 8·10·11일', 'Apr 8, 10, 11', '4月8·10·11日', '4月8·10·11日'], pk='2027-04-10'),
 kc('iu_taipei', IUN, 'tpedome', '2027-04-17', '2027-04-18', 'A Known Person'),
 kc('skz_yokohama', 'Stray Kids', 'nissan', '2027-04-24', '2027-04-25', 'RUN IT'),
 kc('iu_hk', IUN, 'kaitak', '2027-04-24', '2027-04-25', 'A Known Person'),
 kc('bts_tokyo2', ['방탄소년단', 'BTS', 'BTS', 'BTS'], 'mufg', '2027-04-24', '2027-04-28', 'ARIRANG', YH, days=['4월 24·25·27·28일', 'Apr 24, 25, 27, 28', '4月24·25·27·28日', '4月24·25·27·28日'], pk='2027-04-24'),
 kc('skz_osaka', 'Stray Kids', 'nagai', '2027-05-04', '2027-05-05', 'RUN IT'),
]
E += KP
def main():
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build'); bad = []
    P = {p['id']: p for p in json.load(open(os.path.join(root, 'places.json'), encoding='utf-8'))}
    rs = {p['r'] for p in P.values()}; ids = [x['id'] for x in E]
    for x in E:
        v = x['ev']
        if x['r'] not in rs: bad.append(x['id'] + ' 지역 없음')
        if (x['id'] in P) != bool(x.get('old')): bad.append(x['id'] + ' old 표시 확인')
        if bool(v.get('s')) == bool(v.get('prev')): bad.append(x['id'] + ' 날짜')
        for k in [v.get('s'), v.get('e')] + (v.get('prev') or []):
            if k: datetime.date.fromisoformat(k)
        if v.get('s') and v['s'] > v['e']: bad.append(x['id'] + ' 시작>끝')
        if x.get('lat'):
            near = [p for p in P.values() if p['r'] == x['r']]; d = min(abs(p['lat'] - x['lat']) + abs(p['lng'] - x['lng']) for p in near)
            if d > .2: bad.append(f"{x['id']} 자리가 지역에서 멂 {d:.2f}")
        if v.get('pk') and not v['s'] <= v['pk'] <= v['e']: bad.append(x['id'] + ' pk')
        for l in ('en', 'zh', 'ja'):
            if re.search('[가-힣]', x['n'][l] + x['d'][l]): bad.append(x['id'] + ' ' + l + ' 한글')
    if len(ids) != len(set(ids)): bad.append('id 겹침')
    if bad: raise SystemExit('행사 자료 확인: ' + ' / '.join(bad))
    json.dump(E, open(os.path.join(root, 'events.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('events', len(E), '날짜 확정', sum(1 for x in E if x['ev'].get('s')), '담을 수 있음', sum(1 for x in E if x['ev'].get('s') and x.get('lat')))
if __name__ == '__main__': main()
