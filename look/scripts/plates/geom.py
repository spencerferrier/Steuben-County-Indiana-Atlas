# geometry for the region and state plates, in kilometres on an equal-area projection centred on the county
import json,sys,math,numpy as np,shapefile,pyproj,shapely
from shapely.geometry import shape,box,LineString
from shapely.ops import transform,unary_union,linemerge
D='/home/user/steuben/work/plates/d/'
P={'region':dict(c=(-84.95,41.50),w=300,h=216),'state':dict(c=(-85.2,42.0),w=1160,h=835)}
def T(p): 
    lo,la=P[p]['c']; return pyproj.Transformer.from_crs(4326,f'+proj=laea +lat_0={la} +lon_0={lo} +units=km +ellps=GRS80',always_xy=True)
if __name__=='__main__':
    lk=json.load(open(D+'lakes.json'))['features']; ct=json.load(open(D+'countries.json'))['features']; rv=json.load(open(D+'rivers.json'))['features']
    st=[(s.record['STUSPS'],shape(s.shape.__geo_interface__)) for s in shapefile.Reader(D+'state/cb_2023_us_state_500k.shp').iterShapeRecords()]
    co=[(s.record['STUSPS'],s.record['NAME'],s.record['GEOID'],shape(s.shape.__geo_interface__)) for s in shapefile.Reader(D+'county/cb_2023_us_county_500k.shp').iterShapeRecords()]
    rail=[(s.record['FULLNAME'],shape(s.shape.__geo_interface__)) for s in shapefile.Reader(D+'rails/tl_2024_us_rails.shp').iterShapeRecords(bbox=[-93,37,-77,47])]
    road=[(s.record['FULLNAME'],s.record['RTTYP'],shape(s.shape.__geo_interface__)) for s in shapefile.Reader(D+'roads/tl_2024_us_primaryroads.shp').iterShapeRecords(bbox=[-93,37,-77,47])]
    import pickle; out={}
    for p in P:
        t=T(p).transform; hw,hh=P[p]['w']/2,P[p]['h']/2; B=box(-hw,-hh,hw,hh); inv=T(p); 
        g=[inv.transform(x,y,direction='INVERSE') for x in np.linspace(-hw,hw,9) for y in np.linspace(-hh,hh,9)]; g=np.array(g); bb=box(g[:,0].min()-.3,g[:,1].min()-.3,g[:,0].max()+.3,g[:,1].max()+.3)
        pr=lambda q:transform(t,q.intersection(bb)).intersection(B)
        L=[(f['properties'].get('name'),pr(shape(f['geometry']).buffer(0))) for f in lk if shape(f['geometry']).intersects(bb)]
        out[p]=dict(lakes=[(n,q) for n,q in L if q.area>(40 if p=='state' else 3)],states=[(n,pr(q)) for n,q in st if q.intersects(bb)],counties=[(a,n,i,pr(q)) for a,n,i,q in co if q.intersects(bb)],
          rail=[(n,pr(q)) for n,q in rail if q.intersects(bb)],road=[(n,k,pr(q)) for n,k,q in road if q.intersects(bb)],rivers=[(f['properties'].get('name'),pr(shape(f['geometry']))) for f in rv if f['geometry'] and shape(f['geometry']).intersects(bb)],canada=[pr(shape(f['geometry'])) for f in ct if f['properties']['ADM0_A3']=='CAN'])
        print(p,{k:len(v) for k,v in out[p].items()},[n for n,q in out[p]['lakes']][:40],sorted({n for n,q in out[p]['rivers'] if n}))
        ext=bb.bounds; print(ext)
    pickle.dump(out,open('/home/user/steuben/work/plates/geom.pkl','wb'))
