# County map: handoff to the atlas build

Spencer approved this look on 23 December 2026 and asked for the county map to be built on from here. The branch is `look-test`. It adds only the `look/` folder. Nothing in `research/` or `src/` changed.

## Run it

`cd look && npm install && npm run build`, then serve `look/dist`. `?y=1883` or `?y=1940` picks the moment, `&v=county`, `lakes`, `angola` or `south` picks the view. All wording is in `look/text.json`. The page uses its own small renderer (`look/look.js`), not the Metz engine, and the Metz repository was not touched.

## What is here

| File | Holds |
|---|---|
| `geo/county.json` | Outline, terrain grid, 1880 and 1940 roads, about 2,500 farmhouses (1880), about 6,200 buildings (about 1940), 1880 town blocks, railroads, highways, creeks, places |
| `geo/ground-1883.jpg`, `ground-1940.jpg` | The painted ground for each moment |
| `geo/trees-1940.json` | Points for the drawn trees |
| `evidence/1880/` | For each atlas township map: `houses` and `roads` in `NAME.json`, traced dark areas (lakes, plats, and many false ones) in `NAME-areas.json`. `lakes-and-plats-8m.png` has 1 for lake, 2 for plat, 3 for both |
| `evidence/1940/` | For each sheet, every mark before filtering, `[east, north, length m, width m, angle]`, and road scores. `cover-8m.png` has 0 open, 1 woods, 2 marsh, 3 lake (today's shape), 4 not on these sheets |
| `scripts/` | How the ground and `county.json` were made |
| `scripts/readers/` | How the old maps were read. They need the source PDFs and hold paths from the session that wrote them, so treat them as a record of method |

**Frame.** UTM zone 16N, EPSG:26916, centre 666524.92, 4612124.58. In `geo/`, x is metres east of the centre and z is metres south. In `evidence/`, positions are plain UTM. The two 8 m pictures start at x -16702.5, z -13430.9 and are 4175 by 3357 pixels.

**Road scores** run from 0 to about 0.9 for each 200 m of today's road. Above about 0.3 the old map clearly draws a double line there. A row holds score, offset, points, name and class in 1880, and road number, piece, score, points and name in 1940.

## Limits to keep on the page or in the notes

- Positions were read by computer and checked by eye in samples only. Expect some false and some missing marks. The 1880 maps fit the survey grid within 9 to 39 m, by township.
- Seven lakes take their 1880 shape from the atlas: Cedar, Golden, Long, Hogback, Pigeon, Center and the pond at Flint. The rest use today's shoreline. Loon and Silver were also lowered by 1889 and still need their 1880 shapes.
- The 1870 railroad and all creeks follow today's lines. A siding or two near Fremont may be later than 1883.
- The strip along Michigan is blank on the 1940 sheets.
- On the 1940 sheets, dashes within 16 m of a township line and isolated groups of heavy lettering were removed by rule (151 and 215 marks). A few real buildings may have gone with them.
- Town houses in 1880 are drawn as blocks, not as single houses.

## Started, not finished: 1960 and about 1981

The later Angola East and Angola West sheets hold two dates. Black is what stood about 1960. **Purple is what was added by about 1981.** So both can be mapped from the same sheets by color. Check the other sheets for purple too. The purple marks must never count as 1960 evidence.

`scripts/readers/sheet60.py` is retuned for the smaller marks and splits the two colors. Its first run on those two sheets found 1,607 and 1,806 purple marks. **Those counts have not been checked by eye**, so do not use them yet. No 1960 or 1981 data is in this branch.

## Suggested next steps

1. Run one year slider over the 78 moments already in `src/cases/steuben/case.json`, with the camera moving to each place.
2. Turn the dated lines on and off by year, using the routes already in the case file: treaty line, survey grid, 1870 railroad, the unfinished 1873 line, Wabash, electric line, Valley Line and its old bed, Toll Road, I-69.
3. Draw years without a county map honestly. Before 1880, no farmhouses. From 1900 to 1935, the 1880 farmhouses pale.
4. Finish 1960 and 1981, then add today's roads and woods.
