"""Download the two sources of the land cover pictures: the USDA soil survey and the USDA crop map. Both are public domain.
Usage: python fetch.py RAW_DIR"""
import sys,os,re,json,time,requests
from concurrent.futures import ThreadPoolExecutor
RAW=sys.argv[1]; os.makedirs(RAW,exist_ok=True); API='https://sdmdataaccess.sc.egov.usda.gov/Tabular/post.rest'; YEAR=2025
def sda(q):
    for k in range(4):
        try:
            r=requests.post(API,json=dict(format='JSON+COLUMNNAME',query=q),timeout=80)
            if r.ok: t=r.json().get('Table',[]); return [dict(zip(t[0],x)) for x in t[1:]]
        except requests.RequestException: pass
        time.sleep(2**k)
    raise SystemExit('The soil survey did not answer: '+q[:80])
info=sda("SELECT m.mukey,m.musym,m.muname,a.drclassdcd,a.hydclprs,a.slopegraddcp FROM legend l JOIN mapunit m ON m.lkey=l.lkey JOIN muaggatt a ON a.mukey=m.mukey WHERE l.areasymbol='IN151'")
with ThreadPoolExecutor(5) as ex: rows=[r for p in ex.map(lambda i:sda(f"SELECT mukey,mupolygongeo.STAsText() AS g FROM mupolygon WHERE mukey='{i['mukey']}'"),info) for r in p]
json.dump(dict(info=info,rows=rows,ver=sda("SELECT areasymbol,saverest FROM sacatalog WHERE areasymbol='IN151'")),open(RAW+'/soils.json','w')); print(len(info),'kinds of soil,',len(rows),'areas')
u=re.search(r'<returnURL>(.*?)<',requests.get(f'https://nassgeodata.gmu.edu/axis2/services/CDLService/GetCDLFile?year={YEAR}&fips=18151',timeout=90).text); assert u,'no crop map'; open(f'{RAW}/cdl{YEAR}.tif','wb').write(requests.get(u[1],timeout=120).content); print('crop map',YEAR)
