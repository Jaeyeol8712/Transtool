"""Build compact map geometry for the app from KOSTAT 2013 boundaries.
usage: python3 -I build_geo.py <kostat_json_dir> <places.json> <out.json>
"""
import json, math, sys
from shapely.geometry import shape, Point, Polygon, MultiPolygon, LineString, box, mapping
from shapely.ops import unary_union, transform
import warnings; warnings.filterwarnings('ignore')

KDIR, PLACES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
places = json.load(open(PLACES, encoding='utf-8'))
prov = json.load(open(KDIR + '/skorea_provinces_geo_simple.json', encoding='utf-8'))
muni = json.load(open(KDIR + '/skorea_municipalities_geo_simple.json', encoding='utf-8'))

def rnd(v, n): return round(v, n)
def rings_of(geom, nd):
    polys = [geom] if geom.geom_type == 'Polygon' else list(getattr(geom, 'geoms', []))
    out = []
    for p in polys:
        if p.is_empty or p.geom_type != 'Polygon': continue
        rs = [p.exterior] + list(p.interiors)
        out.append([[[rnd(x, nd), rnd(y, nd)] for x, y in r.coords] for r in rs])
    return out

# ---------- 1. Korea (provinces) ----------
korea = []
for f in prov['features']:
    g = shape(f['geometry']).buffer(0)
    g = g.simplify(0.01, preserve_topology=True)
    polys = [g] if g.geom_type == 'Polygon' else list(g.geoms)
    polys = [p for p in polys if p.area > 0.004]
    for p in polys:
        korea.append([[rnd(x, 3), rnd(y, 3)] for x, y in p.exterior.coords])

# ---------- 2. Regions & municipalities ----------
def region_of_code(code, name):
    if code.startswith('11'): return 'seoul'
    if code.startswith('21'): return 'busan'
    if code.startswith('39'): return 'jeju'
    if code == '37020': return 'gyeongju'
    if code == '32030': return 'gangneung'
    if code == '36020': return 'yeosu'
    if code in ('35011', '35012'): return 'jeonju'
    if code == '35020': return 'gunsan'
    if code == '36010': return 'mokpo'
    if code == '33380': return 'danyang'
    if code in ('37011', '37012'): return 'pohang'
    if code == '32060': return 'sokcho'  # 2026-11-21(2차)
    if code == '32010': return 'chuncheon'  # 2026-11-25
    if code == '38050': return 'tongyeong'  # 2026-11-25
    if code.startswith('26'): return 'ulsan'  # 2026-11-26 (KOSTAT 2013 울산 26xxx)
    if code == '36310': return 'damyang'  # 2026-11-26
    if code == '31370': return 'gapyeong'  # 2026-11-27
    if code == '37040': return 'andong'  # 2026-11-28
    if code == '38350': return 'namhae'  # 2026-11-28
    if code.startswith('24'): return 'gwangju'  # 2026-12-24 (광주 5개 구, 구역도 구 경계: tools/add_gwangju.py)
    if code.startswith('25'): return 'daejeon'  # 2026-11-29 (대전 5개 구)
    if code == '32020': return 'wonju'  # 2026-11-29
    if code in ('33011', '33012', '33310'): return 'cheongju'  # 2026-11-30 (KOSTAT 2013 청주시 상당구·흥덕구 + 청원군)
    if code == '31200': return 'paju'  # 2026-11-30
    if code == '36030': return 'suncheon'  # 2026-12-02 (KOSTAT 2013 순천시)
    if code in ('31011', '31012', '31013', '31014'): return 'suwon'  # 2026-12-02 (수원시 4개 구)
    if code == '35050': return 'namwon'  # 2026-12-07 (KOSTAT 2013 남원시, 코드 확인 필요)
    if code == '34040': return 'asan'  # 2026-12-05 (KOSTAT 2013 아산시)
    if code == '34330': return 'buyeo'  # 2026-12-04 (KOSTAT 2013 부여군, 코드 확인 필요)
    if code == '33030': return 'jecheon'  # 2026-12-03 (KOSTAT 2013 제천시, 코드 확인 필요)
    if code == '31270': return 'pocheon'  # 2026-12-03 (KOSTAT 2013 포천시, 코드 확인 필요)
    if code.startswith('23') and code not in ('23310', '23320'): return 'incheon'  # 2026-11-27 (강화·옹진 제외)
    if code.startswith('22') and code != '22310': return 'daegu'  # 달성군 제외
    return None
MF = [(f['properties']['code'], f['properties']['name'].replace('전주시', ''), shape(f['geometry']).buffer(0)) for f in muni['features']]
full = json.load(open(KDIR + '/skorea_municipalities_geo.json', encoding='utf-8'))
FULL = {f['properties']['code']: shape(f['geometry']).buffer(0) for f in full['features'] if region_of_code(f['properties']['code'], '')}
del full
REG = {}
for code, name, g in MF:
    r = region_of_code(code, name)
    if r: REG.setdefault(r, []).append((code, name, g))

GU_T = {
 '종로구':['钟路区','Jongno-gu','鍾路区'],'중구':['中区','Jung-gu','中区'],'용산구':['龙山区','Yongsan-gu','龍山区'],'성동구':['城东区','Seongdong-gu','城東区'],
 '광진구':['广津区','Gwangjin-gu','広津区'],'동대문구':['东大门区','Dongdaemun-gu','東大門区'],'중랑구':['中浪区','Jungnang-gu','中浪区'],'성북구':['城北区','Seongbuk-gu','城北区'],
 '강북구':['江北区','Gangbuk-gu','江北区'],'도봉구':['道峰区','Dobong-gu','道峰区'],'노원구':['芦原区','Nowon-gu','蘆原区'],'은평구':['恩平区','Eunpyeong-gu','恩平区'],
 '서대문구':['西大门区','Seodaemun-gu','西大門区'],'마포구':['麻浦区','Mapo-gu','麻浦区'],'양천구':['阳川区','Yangcheon-gu','陽川区'],'강서구':['江西区','Gangseo-gu','江西区'],
 '구로구':['九老区','Guro-gu','九老区'],'금천구':['衿川区','Geumcheon-gu','衿川区'],'영등포구':['永登浦区','Yeongdeungpo-gu','永登浦区'],'동작구':['铜雀区','Dongjak-gu','銅雀区'],
 '관악구':['冠岳区','Gwanak-gu','冠岳区'],'서초구':['瑞草区','Seocho-gu','瑞草区'],'강남구':['江南区','Gangnam-gu','江南区'],'송파구':['松坡区','Songpa-gu','松坡区'],
 '강동구':['江东区','Gangdong-gu','江東区'],'서구':['西区','Seo-gu','西区'],'동구':['东区','Dong-gu','東区'],'영도구':['影岛区','Yeongdo-gu','影島区'],
 '부산진구':['釜山镇区','Busanjin-gu','釜山鎮区'],'동래구':['东莱区','Dongnae-gu','東萊区'],'남구':['南区','Nam-gu','南区'],'북구':['北区','Buk-gu','北区'],
 '해운대구':['海云台区','Haeundae-gu','海雲台区'],'사하구':['沙下区','Saha-gu','沙下区'],'금정구':['金井区','Geumjeong-gu','金井区'],'연제구':['莲堤区','Yeonje-gu','蓮堤区'],
 '수영구':['水营区','Suyeong-gu','水営区'],'사상구':['沙上区','Sasang-gu','沙上区'],'기장군':['机张郡','Gijang-gun','機張郡'],'제주시':['济州市','Jeju-si','済州市'],
 '서귀포시':['西归浦市','Seogwipo-si','西帰浦市'],'경주시':['庆州市','Gyeongju-si','慶州市'],'강릉시':['江陵市','Gangneung-si','江陵市'],'여수시':['丽水市','Yeosu-si','麗水市'],
 '안동시':['安东市', 'Andong-si', '安東市'],'원주시':['原州市', 'Wonju-si', '原州市'],'청주시상당구':['清州市上党区', 'Sangdang-gu, Cheongju', '清州市上党区'],'청주시흥덕구':['清州市兴德区', 'Heungdeok-gu, Cheongju', '清州市興徳区'],'청원군':['清原郡', 'Cheongwon-gun', '清原郡'],'파주시':['坡州市', 'Paju-si', '坡州市'],'제천시':['堤川市', 'Jecheon-si', '堤川市'],'포천시':['抱川市', 'Pocheon-si', '抱川市'],'순천시':['顺天市', 'Suncheon-si', '順天市'],'수원시장안구':['水原市长安区', 'Jangan-gu, Suwon', '水原市長安区'],'수원시권선구':['水原市劝善区', 'Gwonseon-gu, Suwon', '水原市勧善区'],'수원시팔달구':['水原市八达区', 'Paldal-gu, Suwon', '水原市八達区'],'수원시영통구':['水原市灵通区', 'Yeongtong-gu, Suwon', '水原市霊通区'],'유성구':['儒城区', 'Yuseong-gu', '儒城区'],'대덕구':['大德区', 'Daedeok-gu', '大徳区'],'남해군':['南海郡', 'Namhae-gun', '南海郡'],
 '완산구':['完山区','Wansan-gu','完山区'],'군산시':['群山市','Gunsan-si','群山市'],'목포시':['木浦市','Mokpo-si','木浦市'],'단양군':['丹阳郡','Danyang-gun','丹陽郡'],'포항시남구':['浦项市南区','Nam-gu, Pohang','浦項市南区'],'포항시북구':['浦项市北区','Buk-gu, Pohang','浦項市北区'],'속초시':['束草市','Sokcho-si','束草市'],'춘천시':['春川市','Chuncheon-si','春川市'],'통영시':['统营市','Tongyeong-si','統営市'],'울주군':['蔚州郡','Ulju-gun','蔚州郡'],'담양군':['潭阳郡','Damyang-gun','潭陽郡'],'가평군':['加平郡','Gapyeong-gun','加平郡'],'연수구':['延寿区','Yeonsu-gu','延寿区'],'남동구':['南洞区','Namdong-gu','南洞区'],'남구':['南区','Nam-gu','南区'],'부평구':['富平区','Bupyeong-gu','富平区'],'계양구':['桂阳区','Gyeyang-gu','桂陽区'],'수성구':['寿城区','Suseong-gu','寿城区'],'달서구':['达西区','Dalseo-gu','達西区'],'덕진구':['德津区','Deokjin-gu','徳津区'],
}
ZONES = {
 'seosan': [
           ('seosan_z', ['seosan_haemi', 'seosan_maae', 'seosan_gaesimsa', 'seosan_ganwolam', 'seosan_market', 'seosan_samgil', 'seosan_haemisa', 'seosan_buseoksa'], ['서산 전역', '瑞山全域', 'All of Seosan', '瑞山全域']),
],
 'yeoju': [
           ('yeoju_z', ['yeoju_yeongneung', 'yeoju_silleuksa', 'yeoju_outlet', 'yeoju_dosaseang', 'yeoju_market', 'yeoju_gangcheon', 'yeoju_market2', 'yeoju_geumeun'], ['여주 전역', '骊州全域', 'All of Yeoju', '驪州全域']),
],
 'icheon': [
           ('icheon_z', ['icheon_ceramic', 'icheon_seolbong', 'icheon_terme', 'icheon_ssalbap', 'icheon_outlet', 'icheon_market', 'icheon_sansuyu', 'icheon_yeju'], ['이천 전역', '利川全域', 'All of Icheon', '利川全域']),
],
 'cheongsong': [
           ('cheongsong_z', ['cheongsong_juwangsan', 'cheongsong_jusanji', 'cheongsong_songso', 'cheongsong_jusanji2', 'cheongsong_market', 'cheongsong_museum', 'cheongsong_dalgi', 'cheongsong_apple'], ['청송 전역', '青松全域', 'All of Cheongsong', '青松全域']),
],
 'ulleungdo': [
           ('ulleungdo_z', ['ulleungdo_dodong', 'ulleungdo_haean', 'ulleungdo_bongnae', 'ulleungdo_nari', 'ulleungdo_gwaneumdo', 'ulleungdo_cable', 'ulleungdo_dokdo', 'ulleungdo_taeha', 'ulleungdo_jeodong'], ['울릉도 전역', '郁陵岛全域', 'All of Ulleungdo', '鬱陵島全域']),
],
 'sancheong': [
           ('sancheong_z', ['sancheong_namsa', 'sancheong_donguibogam', 'sancheong_daewonsa', 'sancheong_jungsan', 'sancheong_namgye', 'sancheong_market', 'sancheong_museum', 'sancheong_gyeongho'], ['산청 전역', '山清全域', 'All of Sancheong', '山清全域']),
],
 'hapcheon': [
           ('hapcheon_z1', ['hapcheon_haeinsa', 'hapcheon_sorigil', 'hapcheon_gahoe'], ['가야면 (해인사)', '伽倻面（海印寺）', 'Gaya (Haeinsa)', '伽耶面（海印寺）']),
           ('hapcheon_z2', ['hapcheon_film', 'hapcheon_hwangmae', 'hapcheon_lake', 'hapcheon_market', 'hapcheon_hwangmae2'], ['합천읍·합천호', '陕川邑·陕川湖', 'Town & lake', '陜川邑・陜川湖']),
],
 'jinan': [
           ('jinan_z', ['jinan_maisan', 'jinan_tapsa', 'jinan_yongdam', 'jinan_unilam', 'jinan_market', 'jinan_museum', 'jinan_hongsam', 'jinan_tapyeongje'], ['진안 전역', '镇安全域', 'All of Jinan', '鎮安全域']),
],
 'gokseong': [
           ('gokseong_z', ['gokseong_train', 'gokseong_railbike', 'gokseong_rose', 'gokseong_dorimsa', 'gokseong_taeansa', 'gokseong_market', 'gokseong_kids', 'gokseong_amnok'], ['곡성 전역', '谷城全域', 'All of Gokseong', '谷城全域']),
],
 'sinan': [
           ('sinan_z', ['sinan_purple', 'sinan_jeungdo', 'sinan_ujeon', 'sinan_jeungdo_bridge', 'sinan_bridge', 'sinan_amtae', 'sinan_jaeun', 'sinan_salt'], ['신안 섬들', '新安全域', 'All of Sinan', '新安全域']),
],
 'gimhae': [
           ('gimhae_z1', ['gimhae_suro', 'gimhae_museum', 'gimhae_daeseong', 'gimhae_gaya', 'gimhae_market', 'gimhae_lotte', 'gimhae_bonghwangdong'], ['김해 시내 (가야 유적)', '金海市区（伽倻遗址）', 'Downtown (Gaya sites)', '金海市内（伽耶遺跡）']),
           ('gimhae_z2', ['gimhae_bongha'], ['진영 (봉하마을)', '进永（烽下村）', 'Jinyeong (Bongha)', '進永（烽下村）']),
],
 'geochang': [
           ('geochang_z', ['geochang_suseungdae', 'geochang_skywalk', 'geochang_hwanggye', 'geochang_changpo', 'geochang_market', 'geochang_gamaksan', 'geochang_skywalk2', 'geochang_sseolbaram'], ['거창 전역', '居昌全域', 'All of Geochang', '居昌全域']),
],
 'hamyang': [
           ('hamyang_z', ['hamyang_sangnim', 'hamyang_gaepyeong', 'hamyang_hwarim', 'hamyang_obaek', 'hamyang_market', 'hamyang_seoam', 'hamyang_yongchu', 'hamyang_sanyang'], ['함양 전역', '咸阳全域', 'All of Hamyang', '咸陽全域']),
],
 'goryeong': [
           ('goryeong_z', ['goryeong_jisan', 'goryeong_museum', 'goryeong_experience', 'goryeong_gaeshil', 'goryeong_market', 'goryeong_ureuk', 'goryeong_misung', 'goryeong_strawberry'], ['고령 전역', '高灵全域', 'All of Goryeong', '高霊全域']),
],
 'yeongcheon': [
           ('yeongcheon_z1', ['yeongcheon_bohyeon'], ['북쪽 (보현산·별빛)', '北部（普贤山）', 'North (Bohyeonsan)', '北部（普賢山）']),
           ('yeongcheon_z2', ['yeongcheon_eunhaesa', 'yeongcheon_imgo', 'yeongcheon_wine', 'yeongcheon_market', 'yeongcheon_hwanghaesa', 'yeongcheon_soup', 'yeongcheon_byeolbit'], ['시내·은해사', '市区·银海寺', 'Town & Eunhaesa', '市内・銀海寺']),
],
 'cheongdo': [
           ('cheongdo_z1', ['cheongdo_wine', 'cheongdo_bull', 'cheongdo_provence', 'cheongdo_gamnara', 'cheongdo_market', 'cheongdo_namsan', 'cheongdo_railbike'], ['청도·화양읍', '清道·华阳邑', 'Cheongdo & Hwayang', '清道・華陽邑']),
           ('cheongdo_z2', ['cheongdo_unmunsa'], ['운문면 (운문사)', '云门面（云门寺）', 'Unmun (Unmunsa)', '雲門面（雲門寺）']),
],
 'bonghwa': [
           ('bonghwa_z', ['bonghwa_buncheon', 'bonghwa_cheongnyang', 'bonghwa_arboretum', 'bonghwa_dakssil', 'bonghwa_market', 'bonghwa_canyon', 'bonghwa_seungbu'], ['봉화 전역', '奉化全域', 'All of Bonghwa', '奉化全域']),
],
 'yecheon': [
           ('yecheon_z', ['yecheon_hoeryongpo', 'yecheon_samgang', 'yecheon_sky', 'yecheon_seokgong', 'yecheon_yongmunsa', 'yecheon_market', 'yecheon_byeolbit', 'yecheon_sundae'], ['예천 전역', '醴泉全域', 'All of Yecheon', '醴泉全域']),
],
 'sangju': [
           ('sangju_z', ['sangju_gyeongcheon', 'sangju_bike', 'sangju_gyeongcheondae', 'sangju_namjang', 'sangju_gotgam', 'sangju_market', 'sangju_cheese', 'sangju_sangjueupseong'], ['상주 전역', '尚州全域', 'All of Sangju', '尚州全域']),
],
 'gimcheon': [
           ('gimcheon_z', ['gimcheon_jikjisa', 'gimcheon_buhang', 'gimcheon_yeonhwaji', 'gimcheon_market', 'gimcheon_cheongam', 'gimcheon_sanggwang', 'gimcheon_jirye'], ['김천 전역', '金泉全域', 'All of Gimcheon', '金泉全域']),
],
 'uiseong': [
           ('uiseong_z', ['uiseong_gounsa', 'uiseong_sansuyu', 'uiseong_tapri', 'uiseong_jorangdal', 'uiseong_market', 'uiseong_bingye', 'uiseong_garlic', 'uiseong_sanuncheon'], ['의성 전역', '义城全域', 'All of Uiseong', '義城全域']),
],
 'goesan': [
           ('goesan_z', ['goesan_sanmagi', 'goesan_hwayang', 'goesan_seonyu', 'goesan_kimchi', 'goesan_market', 'goesan_chungmin', 'goesan_suok', 'goesan_sanmagi_boat'], ['괴산 전역', '槐山全域', 'All of Goesan', '槐山全域']),
],
 'chungju': [
           ('chungju_z1', ['chungju_hwalok', 'chungju_lake', 'chungju_tangeumdae', 'chungju_jungang', 'chungju_market', 'chungju_apple'], ['충주 시내·호수', '忠州市区·湖', 'Town & lake', '忠州市内・湖']),
           ('chungju_z2', ['chungju_suanbo', 'chungju_suanbo_food'], ['수안보', '水安堡', 'Suanbo', '水安堡']),
],
 'boeun': [
           ('boeun_z', ['boeun_beopjusa', 'boeun_pine', 'boeun_sejo', 'boeun_samnyeon', 'boeun_seonbyeong', 'boeun_market', 'boeun_market2', 'boeun_malti'], ['보은 전역', '报恩全域', 'All of Boeun', '報恩全域']),
],
 'yeongdong': [
           ('yeongdong_z', ['yeongdong_wollyu', 'yeongdong_wine', 'yeongdong_gugak', 'yeongdong_nogeun', 'yeongdong_okgye', 'yeongdong_market', 'yeongdong_grape', 'yeongdong_ganggwa'], ['영동 전역', '永同全域', 'All of Yeongdong', '永同全域']),
],
 'okcheon': [
           ('okcheon_z', ['okcheon_jiyong', 'okcheon_busodamak', 'okcheon_yongam', 'okcheon_hyangsu', 'okcheon_market', 'okcheon_jangnyeong', 'okcheon_fishnoodle', 'okcheon_jangnyeong2'], ['옥천 전역', '沃川全域', 'All of Okcheon', '沃川全域']),
],
 'nonsan': [
           ('nonsan_z', ['nonsan_gwanchoksa', 'nonsan_tapjeong', 'nonsan_set', 'nonsan_myeongjae', 'nonsan_dondam', 'nonsan_market', 'nonsan_strawberry', 'nonsan_army'], ['논산 전역', '论山全域', 'All of Nonsan', '論山全域']),
],
 'seocheon': [
           ('seocheon_z', ['seocheon_ecorium', 'seocheon_marine', 'seocheon_skywalk', 'seocheon_sinseong', 'seocheon_dongbaek', 'seocheon_market', 'seocheon_hansan', 'seocheon_hongwon'], ['서천 전역', '舒川全域', 'All of Seocheon', '舒川全域']),
],
 'yesan': [
           ('yesan_z', ['yesan_sudeoksa', 'yesan_yedang', 'yesan_chusa', 'yesan_market', 'yesan_deoksan', 'yesan_imjonseong', 'yesan_marketsquare', 'yesan_apple'], ['예산 전역', '礼山全域', 'All of Yesan', '礼山全域']),
],
 'dangjin': [
           ('dangjin_z', ['dangjin_waemok', 'dangjin_sapgyo', 'dangjin_solmoe', 'dangjin_pilkyung', 'dangjin_ami', 'dangjin_market', 'dangjin_sapgyo_food', 'dangjin_myeoncheon'], ['당진 전역', '唐津全域', 'All of Dangjin', '唐津全域']),
],
 'hongseong': [
           ('hongseong_z', ['hongseong_namdang', 'hongseong_hongju', 'hongseong_yongbong', 'hongseong_haneul', 'hongseong_market', 'hongseong_manhae', 'hongseong_daeha', 'hongseong_hanu'], ['홍성 전역', '洪城全域', 'All of Hongseong', '洪城全域']),
],
 'wanju': [
           ('wanju_z', ['wanju_oseong', 'wanju_daedunsan', 'wanju_samnye', 'wanju_songgwang', 'wanju_gosan', 'wanju_market', 'wanju_hwasan', 'wanju_dongsang'], ['완주 전역', '完州全域', 'All of Wanju', '完州全域']),
],
 'jeongeup': [
           ('jeongeup_z', ['jeongeup_naejang', 'jeongeup_naejangsa', 'jeongeup_museong', 'jeongeup_donghak', 'jeongeup_lake', 'jeongeup_market', 'jeongeup_ssanghwa', 'jeongeup_cablecar'], ['정읍 전역', '井邑全域', 'All of Jeongeup', '井邑全域']),
],
 'gimje': [
           ('gimje_z', ['gimje_geumsansa', 'gimje_byeokgolje', 'gimje_arirang', 'gimje_mangyeong', 'gimje_moak', 'gimje_market', 'gimje_horizon', 'gimje_gwisinsa'], ['김제 전역', '金堤全域', 'All of Gimje', '金堤全域']),
],
 'imsil': [
           ('imsil_z', ['imsil_cheese', 'imsil_okjeong', 'imsil_cheesevillage', 'imsil_sanyang', 'imsil_market', 'imsil_okjeong2', 'imsil_pizza'], ['임실 전역', '任实全域', 'All of Imsil', '任実全域']),
],
 'sunchang': [
           ('sunchang_z', ['sunchang_gochujang', 'sunchang_gangcheon', 'sunchang_chaegye', 'sunchang_yonggung', 'sunchang_market', 'sunchang_hunmong', 'sunchang_jang', 'sunchang_hoemun'], ['순창 전역', '淳昌全域', 'All of Sunchang', '淳昌全域']),
],
 'yeonggwang': [
           ('yeonggwang_z', ['yeonggwang_gulbi', 'yeonggwang_baeksu', 'yeonggwang_bulgapsa', 'yeonggwang_buddhism', 'yeonggwang_garden', 'yeonggwang_market', 'yeonggwang_baeksu_food', 'yeonggwang_sangsa'], ['영광 전역', '灵光全域', 'All of Yeonggwang', '霊光全域']),
],
 'naju': [
           ('naju_z', ['naju_gomtang', 'naju_moksa', 'naju_yeongsanpo', 'naju_museum', 'naju_bulhoesa', 'naju_pear', 'naju_hongeo', 'naju_dreamy'], ['나주 전역', '罗州全域', 'All of Naju', '羅州全域']),
],
 'yeongam': [
           ('yeongam_z', ['yeongam_wolchul', 'yeongam_wangin', 'yeongam_gurim', 'yeongam_dogapsa', 'yeongam_market', 'yeongam_fcity', 'yeongam_dokcheon', 'yeongam_ki'], ['영암 전역', '灵岩全域', 'All of Yeongam', '霊岩全域']),
],
 'jangheung': [
           ('jangheung_z', ['jangheung_woodland', 'jangheung_tower', 'jangheung_samhap', 'jangheung_borimsa', 'jangheung_cheonggwan', 'jangheung_tamjin', 'jangheung_sumunpo', 'jangheung_literature'], ['장흥 전역', '长兴全域', 'All of Jangheung', '長興全域']),
],
 'goheung': [
           ('goheung_z', ['goheung_naro', 'goheung_sorokdo', 'goheung_palyeongsan', 'goheung_yeonhongdo', 'goheung_namyeol', 'goheung_market', 'goheung_nokdong', 'goheung_bridge'], ['고흥 전역', '高兴全域', 'All of Goheung', '高興全域']),
],
 'gwangyang': [
           ('gwangyang_z', ['gwangyang_maehwa', 'gwangyang_bulgogi', 'gwangyang_baegunsan', 'gwangyang_wine', 'gwangyang_lighthouse', 'gwangyang_market', 'gwangyang_bulgogi2', 'gwangyang_lighthouse2'], ['광양 전역', '光阳全域', 'All of Gwangyang', '光陽全域']),
],
 'hwasun': [
           ('hwasun_z', ['hwasun_unjusa', 'hwasun_dolmen', 'hwasun_jeokbyeok', 'hwasun_ssangbong', 'hwasun_oncheon', 'hwasun_market', 'hwasun_oriental', 'hwasun_market2'], ['화순 전역', '和顺全域', 'All of Hwasun', '和順全域']),
],
 'cheorwon': [
           ('cheorwon_z', ['cheorwon_jusang', 'cheorwon_goseok', 'cheorwon_jiktang', 'cheorwon_dmz', 'cheorwon_birds', 'cheorwon_market', 'cheorwon_ice', 'cheorwon_samburyeon'], ['철원 전역', '铁原全域', 'All of Cheorwon', '鉄原全域']),
],
 'hwacheon': [
           ('hwacheon_z', ['hwacheon_trout', 'hwacheon_sanso', 'hwacheon_paro', 'hwacheon_peace', 'hwacheon_bisugumi', 'hwacheon_market', 'hwacheon_dumulmeori', 'hwacheon_yonghwa'], ['화천 전역', '华川全域', 'All of Hwacheon', '華川全域']),
],
 'taebaek': [
           ('taebaek_z', ['taebaek_taebaeksan', 'taebaek_geomnyongso', 'taebaek_hwangji', 'taebaek_coal', 'taebaek_baramui', 'taebaek_market', 'taebaek_gujamun', 'taebaek_ski'], ['태백 전역', '太白全域', 'All of Taebaek', '太白全域']),
],
 'sacheon': [
           ('sacheon_z', ['sacheon_cablecar', 'sacheon_sillan', 'sacheon_aerospace', 'sacheon_bridge', 'sacheon_market', 'sacheon_namilda', 'sacheon_coffee', 'sacheon_sillan_food'], ['사천 전역', '泗川全域', 'All of Sacheon', '泗川全域']),
],
 'changnyeong': [
           ('changnyeong_z', ['changnyeong_upo', 'changnyeong_bugok', 'changnyeong_hwawang', 'changnyeong_mangu', 'changnyeong_namji', 'changnyeong_market', 'changnyeong_market2', 'changnyeong_gwanryong'], ['창녕 전역', '昌宁全域', 'All of Changnyeong', '昌寧全域']),
],
 'goseong': [
           ('goseong_z_north', ['goseong_unification', 'goseong_hwajinpo', 'goseong_castle', 'goseong_geonbongsa', 'goseong_geojin'], ['북쪽 (전망대·화진포·거진)', '北部', 'North (observatory, Hwajinpo)', '北部']),
           ('goseong_z_south', ['goseong_wanggok', 'goseong_cheonhakjeong', 'goseong_ayajin'], ['남쪽 해안 (왕곡마을·천학정)', '南部海岸', 'South coast', '南の海岸']),
],
 'inje': [
           ('inje_z_town', ['inje_birch', 'inje_museum', 'inje_market', 'inje_naerincheon', 'inje_bangtae'], ['인제읍·기린면', '麟蹄邑', 'Inje town & Girin', '麟蹄邑']),
           ('inje_z_north', ['inje_baekdamsa', 'inje_yongdae'], ['북면 (백담사·용대리)', '北面', 'Buk-myeon (Baekdamsa)', '北面']),
],
 'hongcheon': [
           ('hongcheon_z_west', ['hongcheon_vivaldi', 'hongcheon_alpaca'], ['서쪽 (비발디파크·알파카월드)', '西部', 'West (Vivaldi, Alpaca World)', '西部']),
           ('hongcheon_z_town', ['hongcheon_sutasa', 'hongcheon_market', 'hongcheon_garisan'], ['홍천읍·수타사', '洪川邑', 'Hongcheon town & Sutasa', '洪川邑']),
           ('hongcheon_z_east', ['hongcheon_ginkgo', 'hongcheon_sambong'], ['내면 (은행나무숲·삼봉)', '内面', 'Nae-myeon (ginkgo forest)', '内面']),
],
 'gangjin': [
           ('gangjin_z_town', ['gangjin_yeongnang', 'gangjin_market', 'gangjin_muwisa'], ['강진읍·성전면', '康津邑', 'Gangjin town', '康津邑']),
           ('gangjin_z_doam', ['gangjin_dasan', 'gangjin_baengnyeonsa', 'gangjin_gaudo', 'gangjin_celadon'], ['도암·대구면 (다산초당·청자)', '道岩·大口面', 'Doam & Daegu (Dasan, celadon)', '道岩・大口面']),
],
 'haenam': [
           ('haenam_z_town', ['haenam_nogudang', 'haenam_market', 'haenam_daeheungsa', 'haenam_cablecar'], ['해남읍·두륜산', '海南邑·头轮山', 'Haenam town & Duryunsan', '海南邑・頭輪山']),
           ('haenam_z_south', ['haenam_ttangkkeut', 'haenam_mihwangsa'], ['송지면 (땅끝·미황사)', '松旨面', "Songji (Land's End)", '松旨面']),
           ('haenam_z_west', ['haenam_usuyeong'], ['문내면 (우수영)', '门内面', 'Munnae (Usuyeong)', '門内面']),
],
 'wando': [
           ('wando_z_town', ['wando_tower', 'wando_port', 'wando_cheonghaejin', 'wando_myeongsa'], ['완도읍·신지 (항구·타워·해변)', '莞岛邑·新智', 'Wando town & Sinji', '莞島邑・新智']),
           ('wando_z_west', ['wando_jeongdori', 'wando_arboretum'], ['서쪽 (구계등·수목원)', '西部', 'West (Gugyedeung, arboretum)', '西部']),
           ('wando_z_cheongsan', ['wando_cheongsando'], ['청산도', '青山岛', 'Cheongsando', '青山島']),
],
 'jindo': [
           ('jindo_z_north', ['jindo_uldolmok', 'jindo_yongjang'], ['북쪽 (울돌목·용장산성)', '北部', 'North (Uldolmok)', '北部']),
           ('jindo_z_town', ['jindo_dog', 'jindo_market', 'jindo_unrim'], ['진도읍·의신면', '珍岛邑', 'Jindo town', '珍島邑']),
           ('jindo_z_coast', ['jindo_sea', 'jindo_sebang'], ['해안 (바닷길·세방낙조)', '海岸', 'Coast (sea road, sunset)', '海岸']),
],
 'gochang': [
           ('gochang_z_town', ['gochang_eupseong', 'gochang_market', 'gochang_dolmen'], ['고창읍 (읍성·고인돌)', '高敞邑', 'Gochang town', '高敞邑']),
           ('gochang_z_seonun', ['gochang_seonunsa', 'gochang_eel'], ['아산면 (선운사)', '雅山面', 'Asan (Seonunsa)', '雅山面']),
           ('gochang_z_west', ['gochang_barley', 'gochang_gusipo'], ['서쪽 (청보리밭·구시포)', '西部', 'West (barley, beach)', '西部']),
],
 'buan': [
           ('buan_z_west', ['buan_chaeseokgang', 'buan_jeokbyeok', 'buan_byeonsan'], ['변산 해안 (채석강·적벽강)', '边山海岸', 'Byeonsan coast', '辺山海岸']),
           ('buan_z_south', ['buan_naesosa', 'buan_gomso', 'buan_jikso'], ['진서면·내변산 (내소사·곰소)', '镇西面', 'Jinseo & inner Byeonsan', '鎮西面']),
           ('buan_z_town', ['buan_market'], ['부안읍', '扶安邑', 'Buan town', '扶安邑']),
],
 'muju': [
           ('muju_z_town', ['muju_wine', 'muju_market', 'muju_jeoksang'], ['무주읍·적상면', '茂朱邑', 'Muju town & Jeoksang', '茂朱邑']),
           ('muju_z_seolcheon', ['muju_bandi', 'muju_deogyusan', 'muju_gucheondong', 'muju_taekwondo'], ['설천면 (덕유산·구천동·태권도원)', '雪川面', 'Seolcheon (Deogyusan)', '雪川面']),
],
 'iksan': [
           ('iksan_z_city', ['iksan_market'], ['익산역 시내', '益山站市区', 'Downtown by the station', '益山駅市内']),
           ('iksan_z_baekje', ['iksan_mireuksa', 'iksan_wanggung', 'iksan_jewel', 'iksan_seodong'], ['금마·왕궁 (백제 유적)', '金马·王宫', 'Geumma & Wanggung (Baekje)', '金馬・王宮']),
           ('iksan_z_north', ['iksan_nabawi', 'iksan_set'], ['북쪽 (나바위성당·세트장)', '北部', 'North (church, film set)', '北部']),
],
 'yeongju': [
           ('yeongju_z_city', ['yeongju_modern', 'yeongju_insam'], ['시내·풍기', '市区·丰基', 'Downtown & Punggi', '市内・豊基']),
           ('yeongju_z_north', ['yeongju_sosu', 'yeongju_seonbi', 'yeongju_buseoksa', 'yeongju_huibang'], ['북쪽 (소수서원·부석사·소백산)', '北部', 'North (Sosu, Buseoksa)', '北部']),
           ('yeongju_z_south', ['yeongju_museom'], ['문수면 (무섬마을)', '文殊面', 'Munsu (Museom)', '文殊面']),
],
 'mungyeong': [
           ('mungyeong_z_saejae', ['mungyeong_saejae', 'mungyeong_set'], ['문경읍 (새재·세트장)', '闻庆邑', 'Mungyeong-eup (Saejae)', '聞慶邑']),
           ('mungyeong_z_center', ['mungyeong_railbike', 'mungyeong_gomo', 'mungyeong_coal'], ['마성·가은 (철로자전거·석탄박물관)', '麻城·加恩', 'Maseong & Gaeun', '麻城・加恩']),
           ('mungyeong_z_city', ['mungyeong_market'], ['점촌 시내', '店村市区', 'Jeomchon', '店村']),
],
 'yeongdeok': [
           ('yeongdeok_z_south', ['yeongdeok_ganggu'], ['강구항', '江口港', 'Ganggu Port', '江口港']),
           ('yeongdeok_z_mid', ['yeongdeok_haemaji', 'yeongdeok_windfarm', 'yeongdeok_chayu'], ['해맞이공원·축산', '迎日公园·丑山', 'Haemaji Park & Chuksan', '日の出公園・丑山']),
           ('yeongdeok_z_north', ['yeongdeok_goesi', 'yeongdeok_goraebul'], ['영해·병곡 (괴시리·고래불)', '宁海·柄谷', 'Yeonghae & Byeonggok', '寧海・柄谷']),
],
 'uljin': [
           ('uljin_z_north', ['uljin_deokgu', 'uljin_jukbyeon'], ['북쪽 (덕구온천·죽변)', '北部', 'North (hot spring, Jukbyeon)', '北部']),
           ('uljin_z_mid', ['uljin_bulyeongsa', 'uljin_seongnyugul', 'uljin_mangyang'], ['울진읍·근남 (불영사·성류굴)', '蔚珍邑·近南', 'Uljin town & Geunnam', '蔚珍邑・近南']),
           ('uljin_z_south', ['uljin_hupo', 'uljin_skywalk'], ['후포', '厚浦', 'Hupo', '厚浦']),
],
 'miryang': [
           ('miryang_z_town', ['miryang_yeongnamnu', 'miryang_market', 'miryang_wiyangji'], ['시내·부북면 (영남루·위양지)', '市区', 'Downtown & Bubuk', '市内']),
           ('miryang_z_east', ['miryang_eoreumgol', 'miryang_cablecar', 'miryang_pyochungsa'], ['산내·단장면 (얼음골·표충사)', '山内·丹场面', 'Sannae & Danjang', '山内・丹場面']),
           ('miryang_z_south', ['miryang_maneosa'], ['삼랑진 (만어사)', '三浪津', 'Samnangjin', '三浪津']),
],
 'jinju': [
           ('jinju_z_city', ['jinju_fortress', 'jinju_chokseoknu', 'jinju_museum', 'jinju_jungang', 'jinju_nongae', 'jinju_namgang'], ['진주성·시내', '晋州城·市区', 'Jinjuseong & downtown', '晋州城・市内']),
           ('jinju_z_lake', ['jinju_jinyangho'], ['진양호', '晋阳湖', 'Jinyangho', '晋陽湖']),
           ('jinju_z_east', ['jinju_arboretum'], ['이반성면 (수목원)', '二班城面（树木园）', 'Ibanseong (arboretum)', '二班城面（樹木園）']),
],
 'samcheok': [
           ('samcheok_z_town', ['samcheok_jukseoru', 'samcheok_beach', 'samcheok_market', 'samcheok_jeongna'], ['시내 (죽서루·해수욕장·시장)', '市区（竹西楼·海滩·市场）', 'Downtown (Jukseoru, beach, market)', '市内（竹西楼・海辺・市場）']),
           ('samcheok_z_south', ['samcheok_jangho', 'samcheok_cablecar', 'samcheok_haesindang'], ['남쪽 해안 (장호항·케이블카·해신당)', '南部海岸', 'South coast', '南の海岸']),
           ('samcheok_z_cave', ['samcheok_hwanseon', 'samcheok_daegeum'], ['신기면 (환선굴·대금굴)', '新基面（洞窟）', 'Singi (caves)', '新基面（洞窟）']),
],
 'yeongwol': [
           ('yeongwol_z_town', ['yeongwol_cheongnyeongpo', 'yeongwol_jangneung', 'yeongwol_seobu', 'yeongwol_byeolmaro'], ['영월읍 (청령포·장릉·시장·천문대)', '宁越邑', 'Yeongwol town', '寧越邑']),
           ('yeongwol_z_west', ['yeongwol_peninsula', 'yeongwol_seondol'], ['서쪽 (한반도지형·선돌)', '西部', 'West (river views)', '西部']),
           ('yeongwol_z_east', ['yeongwol_gossi', 'yeongwol_kimsatgat'], ['김삿갓면 (고씨굴·유적지)', '金笠面', 'Gimsatgat-myeon', '金笠面']),
],
 'hadong': [
           ('hadong_z_hwagae', ['hadong_ssanggyesa', 'hadong_hwagae', 'hadong_cherry', 'hadong_tea'], ['화개면 (쌍계사·장터·차)', '花开面', 'Hwagae (temple, market, tea)', '花開面']),
           ('hadong_z_akyang', ['hadong_choi'], ['악양면 (최참판댁)', '岳阳面', 'Agyang (Choi house)', '岳陽面']),
           ('hadong_z_town', ['hadong_songrim', 'hadong_market'], ['하동읍 (송림·시장)', '河东邑', 'Hadong town', '河東邑']),
           ('hadong_z_cheongam', ['hadong_samsung'], ['청암면 (삼성궁)', '青岩面', 'Cheongam (Samseonggung)', '青岩面']),
],
 'boseong': [
           ('boseong_z_tea', ['boseong_daehan', 'boseong_botjae', 'boseong_yulpo'], ['차밭·율포', '茶园·栗浦', 'Tea fields & Yulpo', '茶畑・栗浦']),
           ('boseong_z_beolgyo', ['boseong_literature', 'boseong_kkomak'], ['벌교 (문학관·꼬막)', '筏桥', 'Beolgyo', '筏橋']),
           ('boseong_z_deungnyang', ['boseong_deungnyang'], ['득량면', '得粮面', 'Deungnyang', '得粮面']),
           ('boseong_z_town', ['boseong_market'], ['보성읍 (시장)', '宝城邑', 'Boseong town', '宝城邑']),
],
 'yangpyeong': [
           ('yangpyeong_z_west', ['yangpyeong_dumulmeori', 'yangpyeong_semiwon'], ['양서면 (두물머리·세미원)', '杨西面', 'Yangseo (Dumulmeori, Semiwon)', '楊西面']),
           ('yangpyeong_z_town', ['yangpyeong_market', 'yangpyeong_flower', 'yangpyeong_okcheon'], ['양평읍·옥천 (시장·수목원·냉면)', '杨平邑·玉泉', 'Yangpyeong town & Okcheon', '楊平邑・玉泉']),
           ('yangpyeong_z_yongmun', ['yangpyeong_yongmunsa', 'yangpyeong_railbike'], ['용문면 (용문사·레일바이크)', '龙门面', 'Yongmun (temple, rail bike)', '龍門面']),
],
 'donghae': [
           ('donghae_z_mukho', ['donghae_nongol', 'donghae_dojjaebi', 'donghae_mukho'], ['묵호 (논골담길·스카이밸리·항구)', '墨湖', 'Mukho', '墨湖']),
           ('donghae_z_city', ['donghae_cheongok', 'donghae_mangsang'], ['시내·망상 (동굴·해변)', '市区·望祥', 'Downtown & Mangsang', '市内・望祥']),
           ('donghae_z_south', ['donghae_chuam', 'donghae_bukpyeong'], ['남쪽 (추암·북평장)', '南部', 'South (Chuam, market)', '南部']),
           ('donghae_z_mureung', ['donghae_mureung'], ['무릉계곡', '武陵溪谷', 'Mureung Valley', '武陵渓谷']),
],
 'gurye': [
           ('gurye_z_town', ['gurye_market', 'gurye_saseongam'], ['구례읍 (5일장·사성암)', '求礼邑', 'Gurye town', '求礼邑']),
           ('gurye_z_hwaeom', ['gurye_hwaeomsa', 'gurye_nogodan'], ['화엄사·노고단', '华严寺·老姑坛', 'Hwaeomsa & Nogodan', '華厳寺・老姑壇']),
           ('gurye_z_sandong', ['gurye_sansuyu'], ['산동면 (산수유마을)', '山洞面', 'Sandong (cornelian cherry village)', '山洞面']),
           ('gurye_z_toji', ['gurye_unjoru', 'gurye_piagol'], ['토지면 (운조루·피아골)', '土旨面', 'Toji (Unjoru, Piagol)', '土旨面']),
],
 'geoje': [
           ('geoje_z_south', ['geoje_windhill', 'geoje_sinseondae', 'geoje_haegeumgang', 'geoje_hakdong', 'geoje_oedo'], ['남부 해안 (바람의 언덕·해금강·학동)', '南部海岸（风之丘·海金刚·鹤洞）', 'South coast (Windy Hill, Haegeumgang, Hakdong)', '南部海岸（風の丘・海金剛・鶴洞）']),
           ('geoje_z_city', ['geoje_pow', 'geoje_gohyeon'], ['고현 시내 (포로수용소·시장)', '古县市区（战俘营·市场）', 'Gohyeon (POW camp, market)', '古県市内（捕虜収容所・市場）']),
           ('geoje_z_east', ['geoje_jangseungpo', 'geoje_oepo', 'geoje_maemi'], ['동부 항구 (장승포·외포·매미성)', '东部港口（长承浦·外浦·蝉城）', 'East ports (Jangseungpo, Oepo, Maemi Castle)', '東部の港（長承浦・外浦・メミ城）']),
],
 'yangyang': [
           ('yangyang_z_naksan', ['yangyang_naksansa', 'yangyang_naksanbeach', 'yangyang_naksanport', 'yangyang_mulchi'], ['낙산 (낙산사·해변·항구)', '洛山（洛山寺·海滩·港口）', 'Naksan (temple, beach, ports)', '洛山（洛山寺・海辺・港）']),
           ('yangyang_z_town', ['yangyang_market'], ['양양읍 (전통시장)', '襄阳邑（传统市场）', 'Yangyang town (market)', '襄陽邑（伝統市場）']),
           ('yangyang_z_south', ['yangyang_hajodae', 'yangyang_surfy', 'yangyang_jukdo', 'yangyang_hyuhyuam', 'yangyang_yangridan'], ['남쪽 해변 (하조대·서핑 해변·휴휴암)', '南部海滩（河赵台·冲浪海滩·休休庵）', 'South beaches (Hajodae, surf beaches, Hyuhyuam)', '南の海辺（河趙台・サーフビーチ・休休庵）']),
],
 'pyeongchang': [
           ('pyeongchang_z_odae', ['pyeongchang_woljeongsa', 'pyeongchang_sangwonsa'], ['오대산 (월정사·상원사)', '五台山（月精寺·上院寺）', 'Odaesan (Woljeongsa, Sangwonsa)', '五台山（月精寺・上院寺）']),
           ('pyeongchang_z_daegwallyeong', ['pyeongchang_sheep', 'pyeongchang_samyang', 'pyeongchang_balwang'], ['대관령 (목장·발왕산)', '大关岭（牧场·发旺山）', 'Daegwallyeong (ranches, Balwangsan)', '大関嶺（牧場・発旺山）']),
           ('pyeongchang_z_bongpyeong', ['pyeongchang_hyoseok', 'pyeongchang_bongmarket'], ['봉평 (이효석문화마을·시장)', '蓬坪（李孝石文化村·市场）', 'Bongpyeong (culture village, market)', '蓬坪（李孝石文化村・市場）']),
           ('pyeongchang_z_jinbu', ['pyeongchang_jinbumarket'], ['진부 (전통시장)', '珍富（传统市场）', 'Jinbu (market)', '珍富（伝統市場）']),
],
 'jeongseon': [
           ('jeongseon_z_town', ['jeongseon_arirang', 'jeongseon_byeongbangchi'], ['정선읍 (아리랑시장·병방치)', '旌善邑（阿里郎市场·丙放峙）', 'Jeongseon town (market, skywalk)', '旌善邑（アリラン市場・丙放峙）']),
           ('jeongseon_z_north', ['jeongseon_auraji', 'jeongseon_railbike'], ['북부 (아우라지·레일바이크)', '北部（阿乌拉吉·铁路自行车）', 'North (Auraji, rail bike)', '北部（アウラジ・レールバイク）']),
           ('jeongseon_z_hwaam', ['jeongseon_hwaam'], ['화암면 (화암동굴)', '画岩面（画岩洞窟）', 'Hwaam (cave)', '画岩面（画岩洞窟）']),
           ('jeongseon_z_south', ['jeongseon_mindungsan', 'jeongseon_high1', 'jeongseon_samtan'], ['남부 (민둥산·하이원·삼탄)', '南部（民屯山·High1·三炭）', 'South (Mindungsan, High1, Samtan)', '南部（民屯山・ハイワン・三炭）']),
],
 'taean': [
           ('taean_z_anmyeon', ['taean_kkotji', 'taean_anmyeonam', 'taean_baeksajang'], ['안면도 (꽃지·안면암·백사장항)', '安眠岛（花地·安眠庵·白沙场港）', 'Anmyeondo (Kkotji, Anmyeonam, Baeksajang)', '安眠島（コッチ・安眠庵・白沙場港）']),
           ('taean_z_mallipo', ['taean_mallipo', 'taean_chollipo', 'taean_moha'], ['만리포 (해변·수목원·모항항)', '万里浦（海滩·树木园·茅项港）', 'Mallipo (beach, arboretum, Mohang)', '万里浦（海辺・樹木園・茅項港）']),
           ('taean_z_north', ['taean_sinduri'], ['원북면 (신두리 사구)', '原北面（新斗里沙丘）', 'Wonbuk (Sinduri dunes)', '原北面（新斗里砂丘）']),
           ('taean_z_town', ['taean_seobu', 'taean_sinjin'], ['태안읍·근흥 (시장·신진도항)', '泰安邑·近兴（市场·新津岛港）', 'Taean town & Geunheung (market, Sinjindo)', '泰安邑・近興（市場・新津島港）']),
],
 'boryeong': [
           ('boryeong_z_beach', ['boryeong_daecheon', 'boryeong_skybike', 'boryeong_port'], ['대천해수욕장·대천항', '大川海水浴场·大川港', 'Daecheon Beach & Port', '大川海水浴場・大川港']),
           ('boryeong_z_south', ['boryeong_muchangpo', 'boryeong_sanghwawon'], ['남쪽 해안 (무창포·상화원)', '南部海岸（务昌浦·尚和园）', 'South coast (Muchangpo, Sanghwawon)', '南の海岸（務昌浦・尚和園）']),
           ('boryeong_z_inland', ['boryeong_seongjusa', 'boryeong_coal', 'boryeong_jungang'], ['시내·성주산 (시장·성주사지·석탄박물관)', '市区·圣住山（市场·圣住寺址·煤炭博物馆）', 'Downtown & Seongjusan', '市内・聖住山']),
],
 'gongju': [
           ('gongju_z_city', ['gongju_gongsanseong', 'gongju_royaltombs', 'gongju_museum', 'gongju_sanseong', 'gongju_jeminchon'], ['원도심 (공산성·왕릉원·시장)', '老城区（公山城·王陵园·市场）', 'Old town (fortress, royal tombs, market)', '旧市街（公山城・王陵園・市場）']),
           ('gongju_z_magok', ['gongju_magoksa'], ['사곡면 (마곡사)', '寺谷面（麻谷寺）', 'Sagok (Magoksa)', '寺谷面（麻谷寺）']),
           ('gongju_z_gyeryong', ['gongju_gapsa'], ['계룡면 (갑사)', '鸡龙面（甲寺）', 'Gyeryong (Gapsa)', '鶏龍面（甲寺）']),
           ('gongju_z_seokjang', ['gongju_seokjangni'], ['석장리 (박물관)', '石壮里（博物馆）', 'Seokjang-ri (museum)', '石壮里（博物館）']),
],
 'ganghwa': [
           ('ganghwa_z_town', ['ganghwa_dolmen', 'ganghwa_pungmul', 'ganghwa_joyang', 'ganghwa_peace'], ['강화읍·북부 (고인돌·시장·조양방직)', '江华邑·北部（支石墓·市场·朝阳纺织）', 'Ganghwa town & north', '江華邑・北部']),
           ('ganghwa_z_south', ['ganghwa_jeondeungsa', 'ganghwa_manisan', 'ganghwa_dongmak', 'ganghwa_gwangseongbo'], ['남부 (전등사·마니산·동막해변)', '南部（传灯寺·摩尼山·东幕海边）', 'South (Jeondeungsa, Manisan, Dongmak)', '南部（伝灯寺・摩尼山・東幕海辺）']),
           ('ganghwa_z_seokmo', ['ganghwa_bomunsa', 'ganghwa_oepo'], ['석모도·외포리', '席毛岛·外浦里', 'Seongmodo & Oepo-ri', '席毛島・外浦里']),
],
 'jecheon': [
           ('jc_zone_city', ['jc_uirimji', 'jc_museum', 'jc_jungang'], ['시내 (의림지·박물관·중앙시장)', '市区（义林池·博物馆·中央市场）', 'Downtown (Uirimji, Museum, Jungang Market)', '市内（義林池・博物館・中央市場）']),
           ('jc_zone_lake', ['jc_cablecar', 'jc_cheongpung', 'jc_oksunbong'], ['청풍호 (케이블카·문화유산단지·출렁다리)', '清风湖（缆车·文化遗产园区·吊桥）', 'Cheongpung Lake (Cable Car, Heritage, Bridge)', '清風湖（ケーブルカー・文化遺産・つり橋）']),
           ('jc_zone_bongyang', ['jc_baeron'], ['봉양읍 (배론성지)', '凤阳邑（舟论圣地）', 'Bongyang (Baeron Holy Site)', '鳳陽邑（舟論聖地）']),
],
 'namwon': [
           ('nw_zone_city', ['nw_gwanghanlu', 'nw_chueo', 'nw_manin'], ['시내 (광한루원·추어탕거리·만인의총)', '市区（广寒楼苑·泥鳅汤街·万人义冢）', 'Downtown (Gwanghalluwon, Chueotang Street, Manin Cemetery)', '市内（広寒楼苑・チュオタン通り・万人義塚）']),
           ('nw_zone_resort', ['nw_themepark', 'nw_museum'], ['관광단지 (춘향테마파크·미술관)', '旅游区（春香主题公园·美术馆）', 'Tourist Complex (Theme Park, Art Museum)', '観光団地（春香テーマパーク・美術館）']),
           ('nw_zone_samae', ['nw_honbul'], ['사매면 (혼불문학관)', '巳梅面（魂火文学馆）', 'Samae (Honbul Museum)', '巳梅面（ホンブル文学館）']),
           ('nw_zone_jirisan', ['nw_silsang'], ['산내면 (실상사)', '山内面（实相寺）', 'Sannae (Silsangsa Temple)', '山内面（実相寺）']),
],
 'asan': [
           ('as_zone_onyang', ['as_oncheon', 'as_market', 'as_sinjeong'], ['온양 시내 (족욕장·시장·신정호)', '温阳市区（足浴场·市场·神井湖）', 'Onyang (Footbath, Market, Sinjeongho)', '温陽市内（足湯・市場・神井湖）']),
           ('as_zone_yeomchi', ['as_hyeonchungsa', 'as_ginkgo', 'as_museum'], ['현충사 방면 (현충사·은행나무길·박물관)', '显忠祠方向（显忠祠·银杏树路·博物馆）', 'Toward Hyeonchungsa (Shrine, Ginkgo Road, Museum)', '顕忠祠方面（顕忠祠・並木道・博物館）']),
           ('as_zone_songak', ['as_oeam'], ['송악면 (외암민속마을)', '松岳面（外岩民俗村）', 'Songak (Oeam Folk Village)', '松岳面（外岩民俗村）']),
           ('as_zone_inju', ['as_gongseri'], ['인주면 (공세리성당)', '仁州面（贡税里圣堂）', 'Inju (Gongseri Church)', '仁州面（貢税里聖堂）']),
],
 'buyeo': [
           ('by_zone_town', ['by_busosan', 'by_jeongnimsa', 'by_gungnamji', 'by_museum'], ['부여읍 (부소산성·정림사지·궁남지·박물관)', '扶余邑（扶苏山城·定林寺址·宫南池·博物馆）', 'Buyeo town (Fortress, Jeongnimsa, Pond, Museum)', '扶余邑（扶蘇山城・定林寺址・宮南池・博物館）']),
           ('by_zone_tombs', ['by_tombs'], ['동쪽 능산리 (부여 왕릉원)', '东部陵山里（扶余王陵园）', 'East, Neungsan-ri (Royal Tombs)', '東部・陵山里（扶余王陵園）']),
           ('by_zone_gyuam', ['by_land'], ['규암면 (백제문화단지)', '窥岩面（百济文化园区）', 'Gyuam (Baekje Cultural Land)', '窺岩面（百済文化団地）']),
           ('by_zone_jangam', ['by_giwa'], ['장암면 (백제기와문화관)', '场岩面（百济瓦当文化馆）', 'Jangam (Roof Tile Culture Center)', '場岩面（百済瓦文化館）']),
],
 'pocheon': [
           ('pc_lake', ['pc_sanjeong', 'pc_bidulgi', 'pc_skybridge'], ['영북면 (산정호수·비둘기낭·하늘다리)', '永北面（山井湖·鸽子囊瀑布·天空桥）', 'Yeongbuk (Sanjeong Lake, Falls, Sky Bridge)', '永北面（山井湖・滝・ハヌル橋）']),
           ('pc_east', ['pc_galbi', 'pc_sansawon'], ['동쪽 (이동갈비마을·산사원)', '东部（二东排骨村·山楂园）', 'East (Idong Galbi Village, Sansawon)', '東部（二東カルビ村・山査園）']),
           ('pc_central', ['pc_artvalley', 'pc_herbisland'], ['신북면 (아트밸리·허브아일랜드)', '新北面（艺术谷·香草岛）', 'Sinbuk (Art Valley, Herb Island)', '新北面（アートバレー・ハーブアイランド）']),
           ('pc_south', ['pc_arboretum'], ['남쪽 소흘읍 (국립수목원)', '南部苏屹邑（国立树木园）', 'South, Soheul (National Arboretum)', '南部・蘇屹邑（国立樹木園）']),
],
 'jeju': [('jj_city', ['jj_pork','jj_dongmun','jj_dutyfree'], ['제주 시내','济州市区','Jeju City','済州市内']),
          ('jj_aewol', ['jj_aewol','jj_sunset'], ['애월','涯月','Aewol','涯月']),
          ('jj_hallim', ['jj_hyeopjae'], ['한림·협재','翰林·挟才','Hallim & Hyeopjae','翰林・挟才']),
          ('jj_andeok', ['jj_osulloc'], ['안덕·오설록','安德·O\'sulloc','Andeok & O\'sulloc','安徳・オソルロク']),
          ('jj_halla', ['jj_halla'], ['한라산','汉拿山','Hallasan','漢拏山']),
          ('jj_jungmun', ['jj_jusang'], ['중문','中文','Jungmun','中文']),
          ('jj_seogwipo', ['jj_cheonjiyeon'], ['서귀포 시내','西归浦市区','Seogwipo City','西帰浦市内']),
          ('jj_seongsan', ['jj_seongsan','jj_seopji','jj_udo'], ['성산·우도','城山·牛岛','Seongsan & Udo','城山・牛島'])],
 'gyeongju': [('gj_down', ['gj_daereung','gj_hwangni','gj_wolji','gj_ssambap','gj_gyochon'], ['경주 시내·황리단길','庆州市区·皇理团路','Downtown & Hwangnidan-gil','慶州市内・皇理団通り']),
              ('gj_bomun', ['gj_bomun'], ['보문관광단지','普门旅游区','Bomun Resort','普門観光団地']),
              ('gj_bulguk', ['gj_bulguksa','gj_seokguram'], ['불국사·석굴암','佛国寺·石窟庵','Bulguksa & Seokguram','仏国寺・石窟庵'])],
 'gangneung': [('gn_down', ['gn_ojukheon','gn_jungang'], ['강릉 시내','江陵市区','Downtown Gangneung','江陵市内']),
               ('gn_gyeongpo', ['gn_gyeongpo','gn_sundubu'], ['경포·초당','镜浦·草堂','Gyeongpo & Chodang','鏡浦・草堂']),
               ('gn_anmok', ['gn_anmok'], ['안목해변','安木海边','Anmok Beach','安木ビーチ']),
               ('gn_jumunjin', ['gn_jumunjin','gn_bts'], ['주문진','注文津','Jumunjin','注文津'])],
 'jeonju': [('jn_hanok', ['jn_hanok','jn_bibim','jn_night','jn_gyeonggi','jn_tea','jn_jeondong'], ['한옥마을 일대','韩屋村一带','Hanok Village area','韓屋村一帯'])],
 'yeosu': [('ys_down', ['ys_night','ys_gejang','ys_odong','ys_aqua','ys_cable','ys_dolsanpark'], ['여수 시내·오동도','丽水市区·梧桐岛','Downtown & Odongdo','麗水市内・梧桐島']),
           ('ys_hyangil', ['ys_hyangil'], ['향일암','向日庵','Hyangiram','向日庵'])],
 'gunsan': [('gs_down', ['gs_museum','gs_chowon','gs_dongguksa','gs_market'], ['군산 원도심','群山旧城','Old Town Gunsan','群山旧市街']),
            ('gs_east', ['gs_rail','gs_eunpa'], ['철길마을·은파','铁路村·银波湖','Railroad Village & Eunpa','線路村・銀波湖']),
            ('gs_island', ['gs_seonyudo'], ['고군산군도','古群山群岛','Gogunsan Islands','古群山群島'])],
 'mokpo': [('mp_old', ['mp_modern','mp_yudal','mp_market','mp_cable'], ['원도심·유달산','旧城·儒达山','Old Town & Yudalsan','旧市街・儒達山']),
           ('mp_gohado', ['mp_gohado'], ['고하도','高下岛','Gohado','高下島']),
           ('mp_hadang', ['mp_gatbawi','mp_peace'], ['하당·평화광장','下塘·和平广场','Hadang & Peace Plaza','下塘・平和広場'])],
 'danyang': [('dy_town', ['dy_manchunha','dy_jando','dy_gosu','dy_market'], ['단양읍·남한강','丹阳邑·南汉江','Danyang Town & River','丹陽邑・南漢江']),
             ('dy_dodam', ['dy_dodam'], ['도담삼봉','岛潭三峰','Dodamsambong','島潭三峰']),
             ('dy_sainam', ['dy_sainam'], ['사인암','舍人岩','Sainam','舎人岩']),
             ('dy_ondal', ['dy_ondal'], ['영춘·온달','永春·温达','Yeongchun & Ondal','永春・温達'])],
 'pohang': [('ph_city', ['ph_spacewalk','ph_yeongildae','ph_jukdo','ph_canal'], ['포항 시내','浦项市区','Pohang City','浦項市内']),
            ('ph_east', ['ph_homigot','ph_guryongpo'], ['호미곶·구룡포','虎尾串·九龙浦','Homigot & Guryongpo','虎尾串・九龍浦']),
            ('ph_north', ['ph_igari'], ['이가리','二佳里','Igari','イガリ'])],
 'sokcho': [('sc_north', ['sc_youngkeum', 'sc_yeongnang'], ['북쪽 (영금정·영랑호)', '北部（灵琴亭·永郎湖）', 'North (Yeonggeumjeong & Yeongnangho)', '北部（霊琴亭・永郎湖）']),
           ('sc_downtown', ['sc_abai', 'sc_market'], ['시내 (갯배·수산시장)', '市区（渡船·水产市场）', 'Downtown (Gaetbae & Market)', '市街地（渡し船・水産市場）']),
           ('sc_south', ['sc_beach', 'sc_daepo'], ['남쪽 (해수욕장·대포항)', '南部（海水浴场·大浦港）', 'South (Beach & Daepo Port)', '南部（海水浴場・大浦港）']),
           ('sc_seorak', ['sc_seorak_cable'], ['설악동 (케이블카)', '雪岳洞（缆车）', 'Seorak-dong (Cable Car)', '雪岳洞（ケーブルカー）'])],
 'daegu': [('dg_old', ['dg_modern', 'dg_seomun', 'dg_dongseongno', 'dg_kimkwangseok'], ['원도심 (중구)', '老城区(中区)', 'Old Downtown (Jung-gu)', '旧市街(中区)']),
           ('dg_south', ['dg_apsan', 'dg_suseong'], ['앞산·수성못 (남구·수성구)', '前山·寿城池', 'Apsan & Suseongmot', '前山・寿城池']),
           ('dg_west', ['dg_eworld'], ['두류공원 (달서구)', '头流公园(达西区)', 'Duryu Park (Dalseo-gu)', '頭流公園(達西区)']),
           ('dg_palgongsan', ['dg_palgong'], ['팔공산 (동구)', '八公山(东区)', 'Palgongsan (Dong-gu)', '八公山(東区)'])],
 'chuncheon': [('cc_downtown', ['cc_skywalk', 'cc_dakgalbi'], ['시내 (스카이워크·닭갈비골목)', '市区（天空步道·鸡排街）', 'Downtown (Skywalk & Dakgalbi Street)', '市街地（スカイウォーク・タッカルビ通り）']),
           ('cc_uiamho', ['cc_gongjicheon', 'cc_samak_cable'], ['의암호 (공지천·케이블카)', '衣岩湖（孔之川·缆车）', 'Uiamho Lake (Gongjicheon & Cable Car)', '衣岩湖（孔之川・ケーブルカー）']),
           ('cc_sinbuk', ['cc_soyang_dam', 'cc_makguksu'], ['신북읍 (소양강댐·막국수박물관)', '新北邑（昭阳江大坝·荞麦面博物馆）', 'Sinbuk-eup (Dam & Makguksu Museum)', '新北邑（ダム・マックッス博物館）']),
           ('cc_sindong', ['cc_kimyujeong'], ['신동면 (김유정문학촌)', '新东面（金裕贞文学村）', 'Sindong-myeon (Kim Yu-jeong Village)', '新東面（金裕貞文学村）'])],
 'tongyeong': [('ty_donam', ['ty_cablecar', 'ty_luge'], ['도남동 (케이블카·루지)', '道南洞（缆车·滑车）', 'Donam-dong (Cable Car & Luge)', '道南洞（ケーブルカー・リュージュ）']),
           ('ty_ganguan', ['ty_dongpirang', 'ty_jungang', 'ty_tongjeyoung', 'ty_dipirang'], ['강구안 원도심', '江口岸老城区', 'Gangguan Old Town', '江口岸旧市街']),
           ('ty_east', ['ty_yisunsin'], ['정량동 (이순신공원)', '鼎梁洞（李舜臣公园）', 'Jeongnyang-dong (Yi Sun-sin Park)', '鼎梁洞（李舜臣公園）']),
           ('ty_sanyang', ['ty_dala'], ['산양읍 (달아공원)', '山阳邑（达牙公园）', 'Sanyang-eup (Dala Park)', '山陽邑（ダラ公園）'])],
 'ulsan': [
           ('ul_downtown', ['ul_taehwagang'], ['도심 (태화강 국가정원)', '市中心（太和江国家庭园）', 'Downtown (Taehwagang Garden)', '市中心（太和江国家庭園）']),
           ('ul_donggu', ['ul_bridge_view', 'ul_daewangam', 'ul_bangeojin'], ['동구 (대왕암공원·방어진)', '东区（大王岩公园·方鱼津）', 'Dong-gu (Daewangam & Bangeojin)', '東区（大王岩公園・方魚津）']),
           ('ul_namgu', ['ul_jangsaengpo'], ['남구 (장생포)', '南区（长生浦）', 'Nam-gu (Jangsaengpo)', '南区（長生浦）']),
           ('ul_ulju_west', ['ul_eonyang_bulgogi', 'ul_alps'], ['울주 서부 (언양·영남알프스)', '蔚州西部（彦阳·岭南阿尔卑斯）', 'West Ulju (Eonyang & Yeongnam Alps)', '蔚州西部（彦陽・嶺南アルプス）']),
           ('ul_ulju_coast', ['ul_ganjeolgot'], ['울주 해안 (간절곶)', '蔚州海岸（艮绝串）', 'Ulju Coast (Ganjeolgot)', '蔚州海岸（艮絶串）'])],
 'damyang': [
           ('dm_eup', ['dm_juknokwon', 'dm_gwanbang', 'dm_noodle'], ['담양읍 (죽녹원·관방제림·국수거리)', '潭阳邑（竹绿苑·官防堤林·面条街）', 'Damyang-eup (Juknokwon, Gwanbangjerim, Noodle Street)', '潭陽邑（竹緑苑・官防堤林・ククス通り）']),
           ('dm_hakdong', ['dm_metasequoia', 'dm_metaprovence'], ['학동리 (메타세쿼이아길·메타프로방스)', '鹤洞里（水杉林荫路·Meta Provence）', 'Hakdong-ri (Metasequoia Road & Meta Provence)', '鶴洞里（メタセコイア並木道・メタプロバンス）']),
           ('dm_gasa_zone', ['dm_soswaewon', 'dm_gasa'], ['가사문학면 (소쇄원·가사문학관)', '歌辞文学面（潇洒园·歌辞文学馆）', 'Gasamunhak-myeon (Soswaewon & Gasa Museum)', '歌辞文学面（瀟灑園・歌辞文学館）'])],
 'gapyeong': [
           ('gp_eup', ['gp_nami', 'gp_jarasum', 'gp_railbike', 'gp_jat_market'], ['가평읍 (남이섬·자라섬·레일바이크)', '加平邑（南怡岛·紫鳞岛·铁路自行车）', 'Gapyeong-eup (Nami, Jarasum & Rail Bike)', '加平邑（南怡島・チャラ島・レールバイク）']),
           ('gp_sangmyeon', ['gp_morningcalm', 'gp_jat_forest'], ['상면 (아침고요수목원·잣향기푸른숲)', '上面（晨静树木园·松子香绿林）', 'Sang-myeon (Morning Calm & Pine-nut Forest)', '上面（朝の静かな樹木園・チャッヒャンギ・プルンスプ）']),
           ('gp_cheongpyeong', ['gp_petitefrance'], ['청평 (쁘띠프랑스)', '清平（小法国村）', 'Cheongpyeong (Petite France)', '清平（プチフランス）']),
],
 'incheon': [
           ('ic_openport', ['ic_chinatown', 'ic_jjajang_museum', 'ic_fairytale', 'ic_gaehangjang', 'ic_sinpo_market'], ['개항장 (차이나타운·신포시장)', '开港场（中华街·新浦市场）', 'Open Port Area (Chinatown & Sinpo)', '開港場（チャイナタウン・新浦市場）']),
           ('ic_wolmido', ['ic_wolmi_train'], ['월미도 (월미바다열차)', '月尾岛（月尾海洋列车）', 'Wolmido (Wolmi Sea Train)', '月尾島（月尾海列車）']),
           ('ic_songdo', ['ic_songdo_park'], ['송도 (센트럴파크)', '松岛（中央公园）', 'Songdo (Central Park)', '松島（セントラルパーク）']),
           ('ic_sorae', ['ic_sorae'], ['소래 (소래포구)', '苏莱（苏莱浦口）', 'Sorae (Sorae Port)', '蘇莱（蘇莱浦口）']),
],
 'andong': [
           ('ad_pungcheon', ['ad_hahoe', 'ad_byeongsan'], ['풍천면 (하회마을·병산서원)', '丰川面（河回村·屏山书院）', 'Pungcheon (Hahoe Village & Byeongsanseowon)', '豊川面（河回村・屏山書院）']),
           ('ad_city', ['ad_woryeong', 'ad_folk', 'ad_jjimdak'], ['시내·안동댐 (월영교·민속촌·찜닭골목)', '市区·安东坝（月映桥·民俗村·炖鸡巷）', 'Downtown & Andong Dam (Woryeonggyo, Folk Village, Jjimdak Alley)', '市内・安東ダム（月映橋・民俗村・チムダク通り）']),
           ('ad_north', ['ad_dosan', 'ad_bongjeong'], ['북쪽 (도산서원·봉정사)', '北部（陶山书院·凤停寺）', 'North (Dosanseowon & Bongjeongsa)', '北部（陶山書院・鳳停寺）']),
           ('ad_gilan', ['ad_manhyu'], ['길안면 (만휴정)', '吉安面（晚休亭）', 'Gilan (Manhyujeong)', '吉安面（晩休亭）']),
],
 'namhae': [
           ('nh_samdong', ['nh_german', 'nh_garden', 'nh_jukbang'], ['삼동면 (독일마을·원예예술촌·죽방렴)', '三东面（德国村·园艺艺术村·竹防帘）', 'Samdong-myeon (German Village, Garden & Weirs)', '三東面（ドイツ村・園芸芸術村・竹防簾）']),
           ('nh_sangju', ['nh_boriam', 'nh_sangju', 'nh_seolli'], ['상주·미조 (보리암·은모래비치·스카이워크)', '尚州·弥助（菩提庵·银沙海滩·天空步道）', 'Sangju & Mijo (Boriam, Beach & Skywalk)', '尚州・弥助（菩提庵・銀砂ビーチ・スカイウォーク）']),
           ('nh_nammyeon', ['nh_darangi'], ['남면 (다랭이마을)', '南面（梯田村）', 'Nam-myeon (Darangi Village)', '南面（ダレンイ村）']),
           ('nh_eup', ['nh_market'], ['남해읍 (전통시장)', '南海邑（传统市场）', 'Namhae-eup (Traditional Market)', '南海邑（伝統市場）']),
],
 'daejeon': [
           ('dj_expo', ['dj_hanbat', 'dj_hanbit', 'dj_science'], ['엑스포·둔산 (한밭수목원·한빛탑·국립중앙과학관)', '世博·屯山（树木园·韩光塔·中央科学馆）', 'Expo & Dunsan (Arboretum, Hanbit Tower, Science Museum)', 'エキスポ・屯山（樹木園・ハンビッ塔・中央科学館）']),
           ('dj_old', ['dj_jungang'], ['원도심 (대전역·중앙시장)', '旧城区（大田站·中央市场）', 'Old downtown (Daejeon Station & Jungang Market)', '旧市街（大田駅・中央市場）']),
           ('dj_east', ['dj_gyejok', 'dj_daecheong'], ['동쪽 대덕구 (계족산 황톳길·대청댐)', '东部大德区（鸡足山黄土路·大清坝）', 'East Daedeok (Gyejoksan Trail & Daecheong Dam)', '東部大徳区（鶏足山黄土の道・大清ダム）']),
           ('dj_west', ['dj_jangtae', 'dj_footbath'], ['서쪽 (장태산·유성온천)', '西部（长泰山·儒城温泉）', 'West (Jangtaesan & Yuseong Hot Spring)', '西部（長泰山・儒城温泉）']),
],
 'wonju': [
           ('wj_west', ['wj_sogeumsan', 'wj_museumsan', 'wj_bangye'], ['지정·문막 (소금산·뮤지엄 산·반계리)', '地正·文幕（小金山·山博物馆·盘溪里）', 'Jijeong & Munmak (Sogeumsan, Museum SAN, Bangye-ri)', '地正・文幕（小金山・ミュージアムSAN・盤渓里）']),
           ('wj_downtown', ['wj_gamyeong', 'wj_market'], ['원도심 (강원감영·중앙시장)', '老城区（江原监营·中央市场）', 'Downtown (Gamyeong & Jungang Market)', '旧市街（江原監営・中央市場）']),
           ('wj_musil', ['wj_hanji'], ['무실동 (한지테마파크)', '武实洞（韩纸主题公园）', 'Musil-dong (Hanji Theme Park)', '武実洞（韓紙テーマパーク）']),
           ('wj_chiak', ['wj_guryongsa'], ['치악산 (구룡사)', '雉岳山（龟龙寺）', 'Chiaksan (Guryongsa)', '雉岳山（亀龍寺）']),
],
 'cheongju': [
           ('cj_lake', ['cj_cheongnamdae', 'cj_munui'], ['대청호·문의면 (청남대·문의문화재단지)', '大清湖·文义面（青南台·文义文化遗产园区）', 'Daecheongho Lake & Munui (Cheongnamdae, Heritage Complex)', '大清湖・文義面（青南台・文義文化財団地）']),
           ('cj_east', ['cj_sangdang', 'cj_suamgol'], ['동쪽 상당구 (상당산성·수암골)', '东部上党区（上党山城·寿岩谷）', 'East Sangdang-gu (Sangdangsanseong, Suamgol)', '東部上党区（上党山城・寿岩谷）']),
           ('cj_center', ['cj_seongan', 'cj_seomun', 'cj_yukgeori'], ['도심 (성안길·서문시장·육거리시장)', '市中心（城内街·西门市场·六岔路市场）', 'Downtown (Seongan-gil, Seomun & Yukgeori markets)', '都心（城内通り・西門市場・六叉路市場）']),
           ('cj_north', ['cj_mmca'], ['북쪽 내덕동 (국립현대미술관 청주)', '北部内德洞（国立现代美术馆清州馆）', 'North Naedeok-dong (MMCA Cheongju)', '北部内徳洞（国立現代美術館 清州）']),
],
 'paju': [
           ('pj_north', ['pj_imjingak', 'pj_gondola', 'pj_dmz'], ['임진각·DMZ (평화누리·곤돌라·제3땅굴)', '临津阁·DMZ（和平世界·缆车·第三地道）', 'Imjingak & DMZ (Peace Nuri, Gondola, 3rd Tunnel)', '臨津閣・DMZ（平和ヌリ・ゴンドラ・第3トンネル）']),
           ('pj_west', ['pj_heyri', 'pj_wisdom'], ['헤이리·출판도시 (예술마을·지혜의숲)', 'Heyri·出版城（艺术村·智慧之林）', 'Heyri & Book City (Art Valley, Forest of Wisdom)', 'ヘイリ・出版都市（芸術村・知恵の森）']),
           ('pj_majang', ['pj_majang'], ['마장호수 (광탄면 출렁다리)', '马场湖（广滩面吊桥）', 'Majang Lake (Gwangtan suspension bridge)', '馬場湖（広灘面の吊り橋）']),
           ('pj_gamak', ['pj_gamak'], ['감악산 (적성면 출렁다리)', '绀岳山（积城面吊桥）', 'Gamaksan (Jeokseong suspension bridge)', '紺岳山（積城面の吊り橋）']),
],
 'suncheon': [
           ('sc_bay', ['sc_garden', 'sc_wetland'], ['순천만 (국가정원·순천만습지)', '顺天湾（国家庭园·顺天湾湿地）', 'Suncheonman Bay (National Garden, Wetland)', '順天湾（国家庭園・順天湾湿地）']),
           ('sc_city', ['sc_utjang', 'sc_openset'], ['시내 (웃장·오픈세트장)', '市区（上场·露天拍摄场）', 'Downtown (Utjang Market, Open Set)', '市内（ウッチャン市場・オープンセット）']),
           ('sc_naganeup', ['sc_naganeupseong'], ['낙안면 (낙안읍성)', '乐安面（乐安邑城）', 'Nagan-myeon (Naganeupseong)', '楽安面（楽安邑城）']),
           ('sc_seungju', ['sc_seonamsa'], ['승주읍 (선암사)', '升州邑（仙岩寺）', 'Seungju-eup (Seonamsa)', '昇州邑（仙巖寺）']),
],
 'suwon': [
           ('sw_castle', ['sw_haenggung', 'sw_hwaryeong', 'sw_haenggungdong'], ['화성행궁 (행궁·화령전·행궁동 벽화마을)', '华城行宫（行宫·华宁殿·行宫洞壁画村）', 'Hwaseong Haenggung (Palace, Hwaryeongjeon, Mural Village)', '華城行宮（行宮・華寧殿・行宮洞壁画村）']),
           ('sw_wall', ['sw_hwaseong'], ['성곽길 (수원화성 장안문 일대)', '城郭路（华城长安门一带）', 'Fortress wall walk (Janganmun area)', '城郭道（華城・長安門一帯）']),
           ('sw_market', ['sw_tongdak', 'sw_paldal', 'sw_jidong'], ['팔달문 먹거리 (통닭거리·팔달문시장·지동시장)', '八达门美食（炸鸡街·八达门市场·池洞市场）', 'Paldalmun eats (Chicken Street, Paldalmun & Jidong markets)', '八達門グルメ（チキン通り・八達門市場・池洞市場）']),
]
}

HAN = [(37.598,126.808),(37.582,126.826),(37.570,126.860),(37.553,126.893),(37.5435,126.905),(37.536,126.925),(37.534,126.940),(37.527,126.950),
       (37.517,126.959),(37.510,126.980),(37.513,126.996),(37.527,127.012),(37.536,127.018),(37.537,127.035),(37.534,127.059),(37.525,127.065),
       (37.524,127.092),(37.534,127.105),(37.542,127.120),(37.555,127.140),(37.565,127.165)]

def proj_fn(lat0, lng0):
    kx = math.cos(math.radians(lat0)) * 111320.0; ky = 110574.0
    fwd = lambda x, y, z=None: ((x - lng0) * kx, (y - lat0) * ky)
    inv = lambda x, y, z=None: (x / kx + lng0, y / ky + lat0)
    return fwd, inv

pbyid = {p['id']: p for p in places}
regions_out = {}
diorama = {}
place_district = {}
for r, items in REG.items():
    land_r = unary_union([g for _, _, g in items])
    minx, miny, maxx, maxy = land_r.bounds
    ex = max(maxx - minx, maxy - miny) * 0.35
    ctx = box(minx - ex, miny - ex, maxx + ex, maxy + ex)
    neigh = [g for code, name, g in MF if g.intersects(ctx) and (code, name) not in {(c, n) for c, n, _ in items}]
    reg = {'munis': [], 'neigh': [], 'districts': [], 'water': []}
    for code, name, g in items:
        reg['munis'].append({'code': code, 'n': [name] + GU_T.get(name, [name] * 3), 'g': rings_of(g.simplify(0.0012, preserve_topology=True), 4)})
    for g in neigh:
        gg = g.intersection(ctx).simplify(0.003, preserve_topology=True)
        if not gg.is_empty: reg['neigh'] += rings_of(gg, 3)
    # river
    river = None
    if r == 'seoul':
        lat0, lng0 = 37.55, 126.98
        fwd, inv = proj_fn(lat0, lng0)
        line = transform(fwd, LineString([(lo, la) for la, lo in HAN]))
        river_m = line.buffer(430, cap_style=1, join_style=1)
        river = transform(inv, river_m)
        reg['water'] = rings_of(river.simplify(0.0008), 4)
    # districts
    rp = [p for p in places if p['r'] == r]
    if r in ('seoul', 'busan', 'gwangju'):
        for p in rp:
            pt = Point(p['lng'], p['lat'])
            best = min(items, key=lambda it: FULL[it[0]].distance(pt))
            place_district[p['id']] = best[0]
        dist_codes = sorted({place_district[p['id']] for p in rp})
        for code in dist_codes:
            code_, name, g = next(it for it in items if it[0] == code)
            ids = [p['id'] for p in rp if place_district[p['id']] == code]
            reg['districts'].append({'id': code, 'n': [name] + GU_T.get(name, [name] * 3), 'ids': ids, 'g': rings_of(g.simplify(0.0008, preserve_topology=True), 4), 'kind': 'gu'})
    else:
        for zid, ids, names in ZONES[r]:
            ids = [i for i in ids if i in pbyid]  # 지운 장소는 건너뜀
            pts = [pbyid[i] for i in ids]
            lat0 = sum(p['lat'] for p in pts) / len(pts); lng0 = sum(p['lng'] for p in pts) / len(pts)
            fwd, inv = proj_fn(lat0, lng0)
            blob = unary_union([Point(fwd(p['lng'], p['lat'])).buffer(850) for p in pts]).convex_hull.buffer(250)
            blob_ll = transform(inv, blob).intersection(land_r.buffer(0.0005))
            if blob_ll.is_empty: blob_ll = transform(inv, blob)
            for i in ids: place_district[i] = zid
            reg['districts'].append({'id': zid, 'n': names, 'ids': ids, 'g': rings_of(blob_ll.simplify(0.0006), 4), 'kind': 'zone'})
    regions_out[r] = reg
    # dioramas
    land_all = unary_union([g for _, _, g in items] + neigh)
    for d in reg['districts']:
        pts = [pbyid[i] for i in d['ids']]
        la = [p['lat'] for p in pts]; lo = [p['lng'] for p in pts]
        lat0 = (min(la) + max(la)) / 2; lng0 = (min(lo) + max(lo)) / 2
        fwd, inv = proj_fn(lat0, lng0)
        xy = [fwd(p['lng'], p['lat']) for p in pts]
        w = max(x for x, _ in xy) - min(x for x, _ in xy); h = max(y for _, y in xy) - min(y for _, y in xy)
        side = min(max(max(w, h) + 2200, 2400), 9000)
        sq = box(-side / 2, -side / 2, side / 2, side / 2)
        land_m = transform(fwd, land_all.intersection(transform(inv, sq).buffer(0.01))).intersection(sq)
        if d['kind'] == 'gu':
            focus_src = next(g for c, n, g in items if c == d['id'])
        else:
            focus_src = transform(inv, unary_union([Point(x, y).buffer(700) for x, y in xy]).convex_hull.buffer(300))
        focus_m = transform(fwd, focus_src).intersection(sq).intersection(land_m.buffer(1))
        water_m = transform(fwd, river).intersection(sq) if river is not None else Polygon()
        tol = side / 900
        diorama[d['id']] = {
            'c': [rnd(lat0, 5), rnd(lng0, 5)], 's': round(side),
            'land': rings_of(land_m.simplify(tol), 0), 'focus': rings_of(focus_m.simplify(tol), 0), 'water': rings_of(water_m.simplify(tol), 0),
        }

# integer-ize dioramas
for d in diorama.values():
    for k in ('land', 'focus', 'water'):
        d[k] = [[[[int(x), int(y)] for x, y in ring] for ring in poly] for poly in d[k]]

out = {'korea': korea, 'regions': regions_out, 'diorama': diorama, 'pd': place_district}
s = json.dumps(out, ensure_ascii=False, separators=(',', ':'))
open(OUT, 'w', encoding='utf-8').write(s)
print('bytes', len(s), 'korea rings', len(korea))
for r, reg in regions_out.items():
    print(r, 'munis', len(reg['munis']), 'districts', [(d['id'], d['n'][0], len(d['ids'])) for d in reg['districts']])
print('diorama sizes', {k: (v['s'], len(json.dumps(v))) for k, v in list(diorama.items())[:6]})
