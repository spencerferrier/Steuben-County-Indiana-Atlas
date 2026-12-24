"""Paint three more grounds in the style of surfaces.py: before the railroad, between the two old maps, and today.
Usage: python scripts/grounds_more.py LAYERS_DIR   (terrain-30m.tif, water-areas.geojson, woods.geojson)"""
from ground import *
# before the railroad: ground, lakes and Jackson Prairie as the federal surveyors drew them in 1831
img=base([238,230,206]); w31=(np.array(Image.open(HERE+'evidence/1831/lakes-8m.png'))>127).astype(np.uint8); assert w31.shape==(nz,nx)
m=np.zeros((nz,nx),np.uint8); cv2.fillPoly(m,[px(json.load(open(HERE+'evidence/1831/trails-and-prairie.json'))['prairie'])],1,shift=3); img=mix(img,(226,204,128),cv2.GaussianBlur(m.astype(np.float32),(0,0),4)*.7)
img*=(light*(1+grain))[...,None]; save(water(img,w31,(178,199,196),(142,170,172),(62,86,96),True),'ground-1831.jpg')
# between the two old maps: the same paper, with the lakes after the 1903 dredging
img=base([241,233,210]); img*=(light*(1+grain))[...,None]; save(water(img,w40,(168,199,203),(134,174,182),(54,92,112),False),'ground-1910.jpg')
# today: woods and water from the federal map layers
W=[r for f in json.load(open(LAY+'woods.geojson'))['features'] for r in rings(f)]; L=[r for f in json.load(open(LAY+'water-areas.geojson'))['features'] if f['properties']['kind']=='lake or pond' for r in rings(f)]
wm,lm=fill(W),fill(L); wm[lm>0]=0; print('woods km2',round(wm.sum()*64/1e6,1),'lakes km2',round(lm.sum()*64/1e6,1))
img=base([238,234,220]); img=mix(img,(150,180,128),wm*.92); img*=(light*(1+grain*.4))[...,None]; save(water(img,lm,(140,194,212),(112,174,198),(38,98,134),False),'ground-2026.jpg')
