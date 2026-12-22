import json
KR='''seoul 서울|국립민속박물관;남산골한옥마을;봉은사;서대문형무소역사관;창경궁;전쟁기념관;하늘공원;서울식물원;종묘;국립현대미술관 서울;석촌호수;서울역사박물관;여의도한강공원;북서울꿈의숲
busan 부산|송정해수욕장;다대포해수욕장;이기대;오륙도 스카이워크;범어사;절영해안산책로;황령산;부산시민공원;보수동 책방골목;용두산공원;청사포 다릿돌전망대;금정산성;씨라이프 부산아쿠아리움;국립해양박물관;송도해수욕장;아미산전망대;부산영화체험박물관
jeju 제주|사려니숲길;용두암;정방폭포;천제연폭포;산방산;용머리해안;송악산;새별오름;카멜리아힐;에코랜드;제주돌문화공원;만장굴;한라수목원;쇠소깍;이호테우해수욕장;광치기해변;금능해수욕장;휴애리자연생활공원;아쿠아플라넷 제주;스누피가든;절물자연휴양림;김녕해수욕장;표선해수욕장;성읍민속마을;아부오름;다랑쉬오름;가파도;마라도;곽지해수욕장;외돌개;중문색달해수욕장;성이시돌목장;제주4·3평화공원
gyeongju 경주|국립경주박물관;분황사;황룡사지;경주월드;경주엑스포대공원;문무대왕릉;양남 주상절리;감은사지;포석정;경주 동궁원;오릉;골굴사;삼릉숲
gangneung 강릉|하슬라아트월드;안반데기;정동심곡바다부채길;소금강;허균·허난설헌 기념공원;모래시계공원;강릉솔향수목원;경포아쿠아리움;강릉대도호부관아;아르떼뮤지엄 강릉;순긋해변
sokcho 속초|속초아이;비선대;척산족욕공원;국립산악박물관;속초등대;울산바위;설악산국립공원;속초시립박물관;상도문 돌담마을;권금성
yeosu 여수|금오도 비렁길;여수예술랜드;고소동 천사벽화마을;장도;무슬목;만성리검은모래해변;거문도;여수 선소유적;모사금해수욕장;방죽포해수욕장;흥국사
jeonju 전주|한벽당;전주동물원;국립전주박물관;팔복예술공장;한국도로공사 전주수목원;아중호수;전주난장;국립무형유산원;전라감영
daegu 대구|디아크;국립대구박물관;비슬산;사문진주막촌;대구미술관;도동서원;국립대구과학관;달성공원;송해공원;마비정 벽화마을;대구근대역사관;아르떼수성랜드
gunsan 군산|신흥동 일본식가옥;장자도;무녀도;비응항;군산근대미술관;진포해양테마공원;새만금방조제;이영춘 가옥;채만식문학관;선유도해수욕장;구불길
pohang 포항|환호공원;연오랑세오녀 테마공원;곤륜산;사방기념공원;내연산;기청산식물원;월포해수욕장;칠포해수욕장;장기읍성;오어사;포항시립미술관;호미반도 해안둘레길
namhae 남해|남해편백자연휴양림;이순신순국공원;남해양모리학교;섬이정원;송정솔바람해변;물건리 방조어부림;남해보물섬전망대;용문사;남해충렬사;남해유배문학관;사촌해수욕장
tongyeong 통영|욕지도;소매물도;비진도;한산도 제승당;미륵산;윤이상기념관;전혁림미술관;서피랑;연화도;장사도;충렬사;한려수도;통영수산과학관;통영시립박물관;통영RCE세자트라숲;사량도
geoje 거제|거제식물원;공곶이;구조라해수욕장;지심도;와현모래숲해변;거제관광모노레일;근포;여차홍포;거제맹종죽테마파크;칠천도;명사해수욕장;옥포대첩기념공원;거제조선해양문화관;거제자연예술랜드
andong 안동|낙강물길공원;선성수상길;유교랜드;이육사문학관;하회세계탈박물관;체화정;고산정;국립경국대학교 박물관;안동시립박물관;이천동 마애여래입상;묵계서원;안동포타운;주토피움;농암종택;월영교 문보트
chuncheon 춘천|제이드가든;구곡폭포;강촌레일파크;국립춘천박물관;애니메이션박물관;육림고개;해피초원목장;강원특별자치도립화목원;등선폭포;춘천물레길;의암호;춘천인형극장;권진규미술관;삼악산;책과인쇄박물관
mokpo 목포|국립해양유산연구소;목포자연사박물관;서산동 시화골목;목포스카이워크;춤추는 바다분수;김대중노벨평화상기념관;외달도;목포문학관;노적봉;목포근대역사문화공간;목포생활도자박물관;달리도
incheon 인천|인천상륙작전기념관;을왕리해수욕장;씨사이드파크;국립세계문자박물관;한국이민사박물관;자유공원;월미문화의거리;하나개해수욕장;두무진;국립인천해양박물관;배다리 헌책방골목;소무의도;인천개항박물관;왕산해수욕장;인천도시역사관;한국근대문학관;영흥도;덕적도
danyang 단양|다누리아쿠아리움;소백산국립공원;이끼터널;구인사;도담정원;하선암;수양개빛터널;상선암;중선암;소금정공원;옥순봉;수양개선사유물전시관;단양 다리안관광지;단양 온달동굴
gapyeong 가평|이화원;에델바이스 스위스테마파크;연인산도립공원;명지산;가평베고니아새정원;운악산;설악면 어비계곡;자라섬 남도;음악역1939;가평 유명산자연휴양림;조무락골;청평자연휴양림
suncheon 순천|와온해변;뿌리깊은나무박물관;순천드라마촬영장;조계산;순천시립기독교역사박물관;순천왜성;순천문학관;순천 매곡동 탐매마을
damyang 담양|가마골생태공원;용마루길;식영정;금성산성;담빛예술창고;한국대나무박물관;죽화경;담양온천;면앙정;송강정
ulsan 울산|울산대공원;일산해수욕장;신화마을;주전몽돌해변;외고산 옹기마을;장생포고래박물관;울산박물관;울산암각화박물관;간월재;진하해수욕장;명선도;작천정
taean 태안|안면도자연휴양림;청산수목원;몽산포해수욕장;팜카밀레;파도리해수욕장;삼봉해수욕장;안면도수목원;태안빛축제;꾸지나무골해수욕장;신진도;운여해변;백화산
yangyang 양양|오색약수;주전골;죽도정;남애항;미천골자연휴양림;오산리선사유적박물관;송이밸리자연휴양림;설해원;남애해수욕장;의상대
pyeongchang 평창|허브나라농원;월정사 전나무숲;백룡동굴;육백마지기;하늘목장;알펜시아;무이예술관;평창올림픽기념관;국립한국자생식물원;선자령;오대산국립공원
daejeon 대전|뿌리공원;이응노미술관;대전시립미술관;식장산;동춘당;대전근현대사전시관;국립대전현충원;상소동 산림욕장;지질박물관;화폐박물관;보문산
suwon 수원|수원시립미술관;월화원;수원화성박물관;화성어차;일월수목원;영흥수목원;서호공원;수원박물관;해우재;칠보산
pocheon 포천|어메이징파크;화적연;명성산;평강랜드;한탄강지질공원센터;국망봉;포천 한탄강 생태경관단지;교동가마소;운악산자연휴양림
paju 파주|퍼스트가든;율곡수목원;파주장릉;반구정;공릉관광지;임진강 황포돛배;국립민속박물관 파주;파주삼릉;율곡이이유적;장단콩웰빙마루
buyeo 부여|서동요테마파크;무량사;성흥산성;대조사;부여 백마강 황포돛배;장하리 삼층석탑;신동엽문학관;송국리 유적
gongju 공주|공주한옥마을;연미산자연미술공원;공주 중동성당;황새바위;동학사;유구색동수국정원;풀꽃문학관;계룡산도예촌;신원사
boryeong 보령|개화예술공원;원산도;보령 충청수영성;보령해저터널;삽시도;오천항;보령무궁화수목원;외연도;우유창고
samcheok 삼척|초곡용굴촛대바위길;이사부사자공원;덕봉산;맹방해수욕장;삼척그림책나라;도계유리나라;용화해수욕장;장미공원;준경묘;미인폭포
donghae 동해|한섬해변;동해러시아대게마을;망상오토캠핑리조트;무릉별유천지;묵호등대;대진해변;삼화사;어달해변
yeongwol 영월|젊은달와이파크;동강사진박물관;법흥사;요선암;어라연;보덕사;영월 관풍헌
jeongseon 정선|가리왕산 케이블카;만항재;정암사;몰운대;삼척탄좌;나전역;타임캡슐공원;정선아리랑센터
hadong 하동|스타웨이하동;하동케이블카;칠불사;평사리공원;북천역;섬진강;금오산;하동레일바이크
gapo 거창|'''.split('\n')
# 해외: id|위키 제목(en) 또는 검색어|한국어 이름|K링크 지역
OV='''nhatrang:Ba Ho Waterfalls=바호 폭포;Alexandre Yersin Museum=예르생 박물관;Dốc Lết=닥렛 해변;Dien Khanh Citadel=디엔칸 고성;Cam Ranh Bay=깜라인만;Bai Dai Beach Cam Ranh=바이다이 해변;Hon Ba Nature Reserve=혼바 자연보호구역
fukuoka:Fukuoka City Museum=후쿠오카시 박물관;Fukuoka Art Museum=후쿠오카시 미술관;Fukuoka Asian Art Museum=후쿠오카 아시아 미술관;Nanzoin=난조인;Sumiyoshi Shrine (Fukuoka)=스미요시 신사;Fukuoka PayPay Dome=후쿠오카 PayPay돔;Hakozaki Shrine=하코자키궁;Sakurai Futamigaura=사쿠라이 후타미가우라;Marine World Uminonakamichi=마린월드 우미노나카미치;Kamado Shrine=호만구 가마도 신사;Hakata Port Tower=하카타 포트타워;Ohori Park Japanese Garden=오호리 공원 일본정원;Atago Shrine Fukuoka=아타고 신사;Yusentei Park=유센테이 공원;LaLaport Fukuoka=라라포트 후쿠오카
okinawa:Cape Zanpa=잔파곶;Ryukyu Mura=류큐무라;Bios no Oka=비오스의 언덕;Nakagusuku Castle=나카구스쿠 성터;Katsuren Castle=가쓰렌 성터;Tokashiki, Okinawa=도카시키섬;Zamami, Okinawa=자마미섬;Senaga Island=세나가지마 우미카지 테라스;Cape Maeda=마에다곶 (푸른 동굴);Okinawa Prefectural Museum=오키나와 현립박물관·미술관;Okinawa Peace Memorial Park=평화기념공원;Himeyuri Monument=히메유리 탑;Naminoue Shrine=나미노우에 궁;Cape Chinen=치넨미사키 공원;Okinawa Zoo and Museum=오키나와 어린이나라;Sesoko Island=세소코섬;Nago Castle=나고성 공원;Fukushūen=후쿠슈엔;Kudaka Island=구다카섬;DMM Kariyushi Aquarium=DMM 가리유시 수족관;Daisekirinzan=다이세키린잔
sapporo:Hokkaido Shrine=홋카이도 신궁;Nakajima Park=나카지마 공원;Maruyama Zoo=마루야마 동물원;Maruyama Park=마루야마 공원;Former Hokkaido Government Office Building=홋카이도청 구 본청사 (아카렌가);Historical Village of Hokkaido=홋카이도 개척촌;Hokkaido Museum=홋카이도 박물관;Lake Shikotsu=시코쓰호;Takino Suzuran Hillside National Government Park=다키노스즈란 구릉공원;Hokkaido Museum of Modern Art=홋카이도 도립 근대미술관;Hill of the Buddha=붓다의 언덕 (마코마나이 다키노 공원묘지);Otaru Aquarium=오타루 수족관;Yoichi distillery=요이치 증류소;Sapporo Art Park=삿포로 예술의 숲;Jozankei Farm=조잔케이 농원;Hoheikyō Dam=호헤이쿄 댐;Toyohira River=도요히라강;Shukutsu Panorama=슈쿠쓰 파노라마 전망대
phuquoc:Phu Quoc National Park=푸꾸옥 국립공원;Suoi Tranh Phu Quoc=수오이짜인 폭포;Bai Truong Beach Phu Quoc=롱비치 (바이쯔엉);Ham Ninh Phu Quoc=함닌 어촌마을;Ganh Dau Phu Quoc=간더우곶;Ong Lang Beach Phu Quoc=옹랑 해변;Hon Thom=혼텀섬 해변;Rach Vem Phu Quoc=락벰 어촌마을;Vung Bau Beach Phu Quoc=붕바우 해변;Coi Nguon Museum Phu Quoc=꼬이응우온 박물관
danang:Hải Vân Pass=하이반 고개;Mỹ Sơn=미선 유적;Son Tra Mountain=선짜산 (원숭이산);Museum of Da Nang=다낭 박물관;Cham Islands=참섬 (꾸라오참);DHC Marina Da Nang=사랑의 다리·용잉어상;Cao Dai Temple Da Nang=다낭 까오다이교 사원;Phuoc Kien Assembly Hall Hoi An=푸젠 회관;Tan Ky House=떤끼 고가;Cau Mong Dragon Da Nang 3D Museum=3D 뮤지엄 다낭
taipei:Lin Family Mansion and Garden=린자 화원 (임본원원저);National Revolutionary Martyrs' Shrine=충렬사;Wulai District=우라이 온천마을;National Taiwan Museum=국립타이완박물관;Taipei Fine Arts Museum=타이베이 시립미술관;Dalongdong Baoan Temple=바오안궁;Taipei Confucius Temple=타이베이 공자묘;Xingtian Temple=싱톈궁;Yingge Ceramics Museum=잉거 도자기 박물관;Yingge Old Street=잉거 옛 거리;Sanxia Old Street=싼샤 옛 거리;Fort Santo Domingo=;Keelung Zhongzheng Park=지룽 중정공원;Shifen=;Daan Forest Park=다안 삼림공원;Bitan (Xindian)=비탄 풍경구;Ximending=
bangkok:Wat Traimit=왓 뜨라이밋;Wat Paknam Bhasicharoen=왓 빡남;Talat Noi=딸랏 너이;Vimanmek Mansion=;Safari World=사파리 월드;Sea Life Bangkok Ocean World=시라이프 방콕 오션월드;Bangkok Art and Culture Centre=방콕 아트앤컬처센터;Bang Krachao=방끄라짜오;Siam Park City=시암 어메이징 파크;MOCA Bangkok=방콕 현대미술관 (MOCA);Wat Ratchanatdaram=왓 랏차낫다람 (로하 쁘라삿);Ko Kret=꼬끄렛;King Power Mahanakhon=;Democracy Monument=민주기념탑;Wat Benchamabophit=
hanoi:Imperial Citadel of Thăng Long=탕롱 황성;Hoa Lư=호아루 고도;Bái Đính Temple=바이딘 사원;Ba Đình Square=바딘 광장;St. Joseph's Cathedral, Hanoi=성 요셉 성당;Vietnam Museum of Fine Arts=베트남 미술관;Bát Tràng porcelain=밧짱 도자기 마을;Perfume Temple=흐엉사원 (퍼퓸 파고다);Vietnamese Women's Museum=베트남 여성 박물관;Vietnam Military History Museum=베트남 군사역사박물관;Quán Thánh Temple=꽌탄 사원;Duong Lam Ancient Village=드엉럼 고촌
bali:Nusa Lembongan=누사렘봉안;Tegenungan Waterfall=뜨그눙안 폭포;Besakih Temple=베사끼 사원;Pura Ulun Danu Bratan=울룬다누 브라탄 사원;Lempuyang Temple=렘푸양 사원;Jatiluwih=자띨루위 계단식 논;Mount Batur=바투르 화산;Tirta Gangga=띠르따 강가;Sanur, Bali=사누르 해변;Nusa Dua=누사두아 해변;Goa Lawah=고아라와 사원;Bali Safari and Marine Park=발리 사파리;Taman Ayun Temple=따만 아윤 사원;Melasti Beach=멜라스티 해변;Garuda Wisnu Kencana=;Sekumpul Waterfall=스꿈뿔 폭포;Penglipuran=뻥리뿌란 전통마을
cebu:Malapascua Island=말라파스쿠아섬;Bantayan Island=반타얀섬;Sumilon Island=수밀론섬;Cebu Ocean Park=세부 오션파크;Osmeña Peak=오스메냐 피크;Tumalog Falls=투말로그 폭포;Kawasan Falls=;Olango Island Group=올랑고섬;Mactan Shrine=;Museo Sugbo=무세오 수그보;Yap-Sandiego Ancestral House=얍산디에고 고가;Boljoon=볼호온 성당
osaka:Katsuō-ji=가쓰오지;Mozu Tombs=모즈 고분군 (닌토쿠 천황릉);Osaka Museum of History=오사카 역사박물관;Nakanoshima Museum of Art, Osaka=나카노시마 미술관;National Museum of Art, Osaka=국립국제미술관;Osaka Museum of Housing and Living=오사카 주택박물관;Rinku Town=린쿠타운;Tennoji Zoo=덴노지 동물원;Hōzen-ji=;Isshin-ji=잇신지;Expocity=엑스포시티;Cosmo Tower=사키시마 청사 전망대;Imamiya Ebisu Shrine=이마미야에비스 신사;Osaka Science Museum=오사카 과학관
hongkong:West Kowloon Cultural District=서구룡 문화지구;Hong Kong Palace Museum=홍콩 고궁박물관;Hong Kong Museum of History=홍콩 역사박물관;Cheung Chau=;Lamma Island=라마섬;Sai Kung Town=사이쿵;Lantau Peak=란타우 피크;Hong Kong Wetland Park=홍콩 습지공원;Ten Thousand Buddhas Monastery=만불사;Hong Kong Museum of Art=홍콩 예술관;Repulse Bay=;Hong Kong Park=홍콩 공원;Central Market, Hong Kong=센트럴 마켓;Avenue of Stars, Hong Kong=;Aberdeen, Hong Kong=애버딘;Shek O=섹오 해변;Tai O=
tokyo:Koishikawa Kōrakuen Garden=고이시카와 고라쿠엔;Rikugi-en=리쿠기엔;Nezu Shrine=네즈 신사;Shinjuku Gyo-en=;Mount Takao=다카오산;Ghibli Museum=지브리 미술관;Inokashira Park=이노카시라 공원;Gōtoku-ji=고토쿠지;Hie Shrine=히에 신사;Zōjō-ji=조조지;Kawagoe, Saitama=가와고에;Edo-Tokyo Museum=에도도쿄박물관;Kasai Rinkai Park=가사이 린카이 공원;National Museum of Western Art=국립서양미술관;Tokyo National Museum=;Imperial Palace=;Sanrio Puroland=산리오 퓨로랜드;The Making of Harry Potter Tokyo=해리포터 스튜디오 도쿄;Yomiuriland=요미우리랜드;Kiyosumi Garden=기요스미 정원;National Art Center, Tokyo=국립신미술관;Kanda Shrine=간다 신사
kyoto:Tōfuku-ji=;Nishi Hongan-ji=니시혼간지;Higashi Hongan-ji=히가시혼간지;Kyoto Imperial Palace=교토고쇼;Kyoto International Manga Museum=교토 국제만화박물관;Daigo-ji=다이고지;Eikan-dō Zenrin-ji=에이칸도;Sanzen-in=산젠인 (오하라);Saihō-ji (Kyoto)=사이호지 (이끼 절);Kyoto National Museum=교토 국립박물관;Shōren-in=쇼렌인;Chion-in=지온인;Ninna-ji=닌나지;Nanzen-ji=;Katsura Imperial Villa=가쓰라 이궁;Daikaku-ji=다이카쿠지;Toei Kyoto Studio Park=도에이 우즈마사 영화촌;Tenryū-ji=;Maruyama Park=마루야마 공원;Amanohashidate=아마노하시다테'''
P=json.load(open('/home/claude/transtool/scripts/klink/build/places.json'))
N=lambda s:s.replace(' ','').replace('·','')
have={}
for p in P: have.setdefault(p['r'],[]).append(N(p['n']['ko']))
q={'kr':[],'ov':[]}
for l in KR:
    if '|' not in l: continue
    a,b=l.split('|');
    if not b: continue
    r,city=a.split()
    for n in b.split(';'):
        q['kr'].append([r,city,n])
for l in OV.split('\n'):
    r,b=l.split(':',1)
    for x in b.split(';'):
        w,k=x.rsplit('=',1)
        if k: q['ov'].append([r,w,k])
print(len(q['kr']),len(q['ov']))
print('겹칠 수 있음',[(r,n,h) for r,c,n in q['kr'] for h in have[r] if N(n) in h or h in N(n)],[(r,k,h) for r,w,k in q['ov'] for h in have[r] if N(k) in h or h in N(k)])
C={c['id']:[c.get('lat'),c.get('lng')] for c in json.load(open('/home/claude/transtool/scripts/klink/build/regions.json'))}
cen={}
for p in P: cen.setdefault(p['r'],[]).append((p['lat'],p['lng']))
q['c']={r:[sum(x)/len(x) for x in zip(*v)] for r,v in cen.items()}
json.dump(q,open('queue.json','w'),ensure_ascii=False)
