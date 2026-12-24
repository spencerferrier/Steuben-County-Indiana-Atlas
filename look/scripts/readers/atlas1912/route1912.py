"""The electric line as the 1912 atlas draws it: city plate in town, the bank in the ground at Center Lake, the township plate beyond. Writes lost_lines.json and patches look/geo/county.json."""
import sys,json,numpy as np,pyproj; sys.path.insert(0,'/tmp/claude-0/s/753154322642/scratchpad')
from city import loop,wye,wayne
CX,CY=666524.92,4612124.58; T=pyproj.Transformer.from_crs(26916,4326,always_xy=True).transform
A='/home/user/steuben-county-indiana-atlas/look/geo/county.json'; g=json.load(open(A)); L=json.load(open('lost_lines.json'))
old=json.load(open('/tmp/claude-0/s/753154322642/scratchpad/lost_lines.before1912.json'))['electric']; iv=pyproj.Transformer.from_crs(4326,26916,always_xy=True).transform
o=np.array([p for r in old for p in r['line']]); x,y=iv(*o.T); o=np.c_[x-CX,y-CY]; k=int(np.argmin(np.hypot(*(o-[-1109.6,-199.9]).T))); 
while np.hypot(*(o[k+1]-o[k]))<1: k+=1
rest=[o[k]]; 
for p in o[k+1:]:
    if np.hypot(*(p-rest[-1]))>1: rest.append(p)
town=[(119,-956),(76,-956),(-283,-965),(-474,-945),(-491,-939),(-507,-924),(-517,-878),(-529,-774),(-532,-700),(-544,-628),(-571,-604),(-631,-601)]; join=[(-631,-601),(-700,-575),(-835,-457)]; bank=[(-835,-457),(-884,-399),(-927,-351),(-969,-306),(-1025,-247),tuple(rest[0])]
ll=lambda P:[[round(float(a),5),round(float(b),5)] for a,b in zip(*T(np.array(P,float)[:,0]+CX,np.array(P,float)[:,1]+CY))]; mi=lambda P:round(float(np.hypot(*np.diff(np.array(P,float),axis=0).T).sum())/1609.344,2)
R=[('drawn on the Angola plate of the 1912 atlas',town),('drawn on the 1912 atlas, joined to the bank by eye',join),('drawn on the 1912 atlas, placed on the bank and shelf in the ground',bank),('drawn on the Pleasant Township plate of the 1912 atlas, placed by the ground and the crossing',rest)]
L['electric']=[dict(status='documented',basis=b,miles=mi(P),line=ll(P)) for b,P in R]
ST=[('Maumee to Wayne Street, and the loop northeast of the square',loop),('from Maumee into Wayne Street',wye),('up Wayne Street to the railroad',wayne)]
L['angola_streets']=[dict(status='documented',basis='drawn on the Angola plates of the 1912 atlas: '+b,miles=mi(P),line=ll(P)) for b,P in ST]
json.dump(L,open('lost_lines.json','w'))
z=lambda P:[[round(float(a),1),round(-float(b),1)] for a,b in P]
g['electric']=[dict(line=z(P),st='documented') for _,P in R]; g['streetcar']=[dict(line=z(P),st='documented') for _,P in ST]; json.dump(g,open(A,'w'),separators=(',',':'))
print([r['miles'] for r in L['electric']],round(sum(r['miles'] for r in L['electric']),2),[r['miles'] for r in L['angola_streets']],z(wayne),z(loop),z(wye))
