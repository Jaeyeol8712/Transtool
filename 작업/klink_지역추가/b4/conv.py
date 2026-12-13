import json,re
R={};P=[];cur=None
for line in open('/tmp/b4/data.txt',encoding='utf-8'):
    line=line.rstrip('\n')
    if not line.strip(): continue
    if line.startswith('@ '):
        h,names,main,rail,tko,ten=[x.strip() for x in line[2:].split(' | ')]
        rid,sig,la,lo,fs=h.split(); t=names.split('|')
        cur=rid; R[rid]=dict(sig=sig,lat=float(la),lng=float(lo),fs=int(fs),t=t,main=main,rail=None if rail=='-' else rail.split(','),tag=[tko,ten,ten,ten],stays=[],zones=[])
    elif line.startswith('= '):
        zid,lab,ids=[x.strip() for x in line[2:].split(' | ')]
        ko,en=lab.split('|'); t=R[cur]['t']
        n=[ko,t[1]+'全域',f'All of {t[2]}',t[3]+'全域'] if ko.endswith('전역') or ko.endswith('섬들') else [ko,en,en,en]
        R[cur]['zones'].append((zid,ids.split(),n))
    elif line.startswith('S '):
        h,ko,en,dko,den=[x.strip() for x in line[2:].split(' | ')]
        sid,la,lo=h.split(); R[cur]['stays'].append((sid,float(la),float(lo),[ko,en,en,en],[dko,den,den,den]))
    else:
        assert len(line.split('|'))==8, line; t=line.split(' ',2); assert t[0].startswith(cur+'_'), line; line=f'{t[0]} {t[1]} {cur} {t[2]}'; P.append(line)
ids=[l.split()[0] for l in P]; assert len(ids)==len(set(ids))
z=set(i for v in R.values() for _,zz,_ in v['zones'] for i in zz)
print(len(R),len(P),set(ids)-z,z-set(ids))
open('/tmp/b4/b4.py','w',encoding='utf-8').write('P = '+repr('\n'.join(P))+'\nR = '+repr(R)+'\n')
