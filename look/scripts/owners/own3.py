import json,collections as C,re
H=json.load(open('beacon/homes.json')); R=json.load(open('beacon/real_noname.json'))
LOC={'46703','46737','46742','46747','46776','46779','46705'}
print('zip check',C.Counter((r['zip'],r['city']) for r in R if r['zip'] in LOC).most_common(12)); print('blank/odd zip',sum(not re.match(r'\d{5}$',r['zip']) for r in H))
ALLEN={'46774','46748','46765','46741','46743','46745','46773','46788','46797','46798','46783','46814','46818'}
def area(r):
    z=r['zip']
    if z in LOC: return 'county'
    if z[:3]=='468': return 'Fort Wayne'
    if z in ALLEN: return 'Allen, other'
    s=r['st']
    if s in('IN','INDIANA') or z[:2] in('46','47'): return 'Indiana, other'
    return {'OH':'Ohio','MI':'Michigan','IL':'Illinois','FL':'Florida'}.get(s,'other')
def show(n,X):
    c=C.Counter(map(area,X)); t=len(X); print(f"{n:22}{t:6} out {100*(1-c['county']/t):5.1f}% |",' '.join(f"{k} {100*v/t:.1f}" for k,v in c.most_common()))
show('all homes',H)
for d in(5,15,30,60,100): show(f'shore {d} m',[h for h in H if h['d'] is not None and h['d']<=d])
sh=[h for h in H if h['d'] is not None and h['d']<=30]; no=[h for h in H if not(h['d'] is not None and h['d']<=30)]
show('not shore',no); show('not within 300 m',[h for h in H if h['d'] is None or h['d']>300])
N={28:'Lake James chain',105:'Hamilton',26:'Crooked',91:'Clear',72:'George',123:'Big Turkey',65:'Gage',77:'Golden',106:'Lake Pleasant',110:'Otter',98:'Ball',36:'Fox Lake',80:'Long, Pleasant L.',79:'Pleasant Lake',45:'Silver',87:'Long, Clear L.'}
for w,n in N.items(): show(n,[h for h in sh if h['w']==w])
v=lambda X:sum(h['imp']+h['land'] for h in X); print('value shore',v(sh),'all homes',v(H),round(v(sh)/v(H),3),'county total',sum(r['imp']+r['land'] for r in R)); import statistics as s; print('median shore',s.median(h['imp']+h['land'] for h in sh),'inland',s.median(h['imp']+h['land'] for h in no))
out=[h for h in sh if area(h)!='county']; print('value held outside',v(out),v(out)/v(sh))
print(C.Counter(h['city'] for h in sh).most_common(14))
F=[r for r in R if r['cls'][:1]=='1']; ac=lambda X:sum(int(r['ac'])/10000 for r in X); print('farm parcels',len(F),'acres',ac(F),'out acres',ac([r for r in F if area(r)!='county']),C.Counter({k:round(ac([r for r in F if area(r)==k])) for k in set(map(area,F))}))
print('county acres',ac(R))
