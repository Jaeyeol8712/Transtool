import json,sys,re,importlib.util
spec=importlib.util.spec_from_file_location('m',sys.argv[1]);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);R=m.R
J=lambda x: json.dumps(x,ensure_ascii=False)
def edit(p,f):
    s=open(p,encoding='utf-8').read();t=f(s);assert t!=s,p;open(p,'w',encoding='utf-8').write(t)
# core.js
def core(s):
    reg=''.join(f",\n  {k}: {{ lat: {v['lat']}, lng: {v['lng']}, sub: false, air: 'ICN', fromSeoul: {v['fs']}, t: {J(v['t'])} }}" for k,v in R.items() if f"\n  {k}: {{ lat" not in s and f"\n  {k}:" not in s.split('const KR_IDS')[0])
    i=s.index('\n};\nconst KR_IDS'); s=s[:i]+reg+s[i:]
    st=''.join(f"  [{J(sid)}, {J(k)}, {la}, {lo}, {J(n)}, {J(d)}],\n" for k,v in R.items() for sid,la,lo,n,d in v['stays'] if sid not in s)
    i=s.index('].concat(OVD.stays)'); s=s[:i]+st+s[i:]
    tg=''.join(f"  {k}: {J(v['tag'])},\n" for k,v in R.items() if f"\n  {k}: [" not in s.split('const REGION_TAG = {')[1][:200000])
    s=s.replace('const REGION_TAG = {\n','const REGION_TAG = {\n'+tg,1)
    return s
edit('scripts/klink/src/core.js',core)
def ui(s):
    add=''.join(f"{k}: {J(v['main'])}, " for k,v in R.items() if f" {k}: '" not in s.split('const MAIN = {')[1].split('};')[0])
    s=s.replace('const MAIN = { ','const MAIN = { '+add.replace('"',"'"),1)
    addr=''.join(f"{k}: {J(v['rail'])}, ".replace('"',"'") for k,v in R.items() if v['rail'])
    if addr: s=s.replace('const RAIL = { ','const RAIL = { '+addr,1)
    return s
edit('scripts/klink/src/ui_views.js',ui)
def bg(s):
    add=''.join(f" {J(k)}: [\n"+''.join(f"           ({J(z)}, {J(ids)}, {J(n)}),\n" for z,ids,n in v['zones'])+"],\n" for k,v in R.items())
    return s.replace('ZONES = {\n','ZONES = {\n'+add.replace('"',"'"),1)
edit('scripts/klink/tools/build_geo.py',bg)
def bo(s):
    s=re.sub(r"(KR = \[[^\]]*)\]",lambda mm: mm.group(1)+''.join(f", '{k}'" for k in R)+']',s,1)
    s=re.sub(r"(KR_NAME = \{[^}]*)\}",lambda mm: mm.group(1)+''.join(f", '{k}': '{v['t'][0]}'" for k,v in R.items())+'}',s,1)
    return s
edit('scripts/klink/tools/build_overseas.py',bo)
def b(s):
    add=''.join(f'    "{k}": ("{v["t"][0]}", None, []),  # 2026-12-13 대표: 국내 지역 늘리기\n' for k,v in R.items())
    i=s.index('}\n\n\ndef klink_index'); return s[:i]+add+s[i:]
edit('scripts/build.py',b)
print('ok')
