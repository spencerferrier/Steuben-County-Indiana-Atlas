# County map: how it is built

The author approved this look on December 23, 2026, and asked for the county map to be built on from here. It is now one page with one year slider, 1821 to 2026, at three scales: the county, the region, and the state with the Great Lakes.

## Run it

`cd look && npm install && npm run build`, then serve `look/dist`. `?m=opening-day-at-fox-lake` opens one moment, `?y=1960` a year, `?level=region&y=1860` a wider map (`region` or `state`), `&v=lakes` a view (`county`, `lakes`, `angola`, `south`), `&gone` the lines that are gone. The page uses its own small renderer (`look/look.js`), not the Metz engine, and the Metz repository was not touched.

`sh publish.sh` puts the page in `docs/`, which GitHub Pages serves. Run it before each push that should change the live page.

On December 24, 2026, the author chose to publish the first chapter, on Potawatomi country, with its trails and Native places, to remind residents of the past. The talks with the bands are still ahead, and what they say may change it. Burial places, mounds, and cemeteries stay off the page and out of the code. `PUBLIC=1 sh build.sh` still builds a page without the chapter, if it is ever needed.

## Change the story without touching code

- Moments live in `src/cases/steuben/case.json`. Edit them there, then run `scripts/story.py` to rebuild `geo/story.json`.
- `story-views.json` says where the map goes for each place.
- `community-functions.json` says when each place held a post office, school, railroad, or government, taken from its events in the case file. `story.py` stops if a year there has no event behind it. Main highways are added from the map.
- `text.json` holds every other word on the page, and the note under the slider for each run of years.

To take "Where this comes from" off one card, add its title to `no_source_line` in `story-views.json`. The source stays in the case file.

## The layer sandbox

`sandbox.html` is a second page beside the storyboard. It is the same map with every layer on a switch, so old maps can be laid over new ones. The storyboard has a "Layer sandbox" button that opens it, and nothing else about the storyboard changes.

- `sandbox-layers.json` holds every layer, its name, note, color, and years, and the sets under "Start from". Add a set or reword a layer there. No code is needed.
- `sandbox.js` borrows the map from `look.js`, which hands its layers over in the `export` on its last line. A layer drawn there reaches both pages once it has an entry in `sandbox-layers.json`.
- "Go to a place" lists townships, towns, crossroads, lakes, lakeshore places, and vanished towns, all from `geo/story.json`. `places` in the same file says which communities count as towns, how wide the map opens on a lake, and which places sit on a township line (`also`). Picking a township dims the rest of the county. `&at=steuben_township` opens on a place.
- When the map keeps to one year, roads, houses, schools, and woods that are on switch to the map of that year.
- The address remembers the choices: `sandbox.html?on=roads-1880,roads-2024:50&g=1910` is two road maps, the second at half strength, on the plain ground. `&y=1940` keeps to one year.
- `drawn` on a layer is the year of its map, and `years` is how long it stands in for the years around it. In one-year mode a layer shown outside its own year is marked "1880 map", and the line under the slider lists those years. Give every new map layer a `drawn`.
- A view the reader dragged to is `&v=x,z,turn,tilt,width,height`, in km from the middle of the map and degrees, so it opens on the same ground on a phone or a desktop. `frames` under `places` sets the view for one place, such as Lake James.
- Each map year has one color for its roads and houses. The colors were checked for color-blind readers.
- Land cover has five years, one picture at a time, and the wet soils, which lie over any of them (`over` in the layer's entry). `cover` on a layer names the picture, `key` lists what is in it, and `words` rewords the key for that year. The colors are in `cover` at the top level of `sandbox-layers.json`. After changing a color, or `evidence/cover/`, run `scripts/cover/paint.py` so the pictures match the key. 1854 and 1880 are reconstructed, and their notes must keep the words "The places are imagined."
- Streams are today's, with no date, so they show in every year.
- "Watersheds" is the one layer the storyboard does not carry. `sandbox.js` draws it from `geo/watersheds.json`, which `scripts/watersheds/fetch.py` and `build.py` make from the US Geological Survey's Watershed Boundary Dataset.

## The train rides

`../ride/` is a third page, with its own three.js and no bundling. `build.sh` copies it to `ride/` in the built page, and the storyboard's "Ride the trains" button opens it. The ride links back to the map only for readers who came from it, because the ride is shared first, on its own. Edit it in `../ride/`, never in `docs/ride/`, and read its `README.md` first. Its research list and tools are not copied.

## Buttons to Metz and Fish Creek

`doors` in `text.json` holds the addresses and the words. `doors(id, y)` in `look.js` picks the ones that suit a place and a year, for the story card, the community rows, and the sandbox's place cards. Metz opens at the same year from 1849, and its street walk from 1851. Fish Creek has four times, not every year, so its button names the time it opens. In years with no match there is no button. Nothing was changed in the Metz or Watersheds 3D projects, so they have no button back yet.

## Town profiles

`../research/places/` holds one profile, one building table, and one fit report for each town, in the format Metz uses. Hamilton is the first. It is research only, and nothing on either page reads it.

## Compare and Communities

- **Compare** takes two years (`?from=1880&y=1920`) and lists what was added, lost, renamed, or came and went. It leaves houses out, because each old map draws them by its own rules.
- **Communities** (`&places`) gives each place a row on the slider's time scale. A thicker bar means more functions at once. Pale means no end date, or no start date, has been found. In `community-functions.json` a 1 in fourth place means a source shows it is still there today, so the bar stays solid. Tapping a town on the map opens its row.
- **Townships** close the same list. Each shape is the people of every census since 1850, drawn to that township's own highest count. "Show on the map" outlines today's boundary until the map moves on. Dates come from `townships` in the case file, and counts from `township_population` and `township_homes`.
- People and farms sit on separate strips above the slider, because they are different scales.

## Region and State

- **Why they are there.** The county's economy was tied to other places: who bought its wheat, who owned its plants and lake homes, where people worked, and what Indiana decided. The same year shows at every scale. The arcs are those ties, colored by goods, owners and money, people, and government.
- **The words, dates, statuses, and sources** are in `plates` in the case file. `beats` are the cards, `ties` the arcs, `acts` what the State of Indiana did, `routes` the lines, and `key_lines` the small map in the corner. Then run `scripts/plates/plates.py` to rebuild `geo/plates.json`. It joins them to paths, city counts, and relief.
- A moment with the scale `region` or `state` in the case file opens on that map.
- **Paths.** Rail lines follow today's track where it is still down. Where it is gone they are straight pieces from town to town, drawn pale. The canals follow the rivers they ran beside. US 20 and US 27 are joined from town to town. The toll roads and interstates are today's.
- **What is left out.** Only closings inside the county are dated, so rail lines elsewhere stay on the map after they were gone. Lines that touch neither the county nor its markets are not drawn. Other interstates appear from 2000, because their opening years are not on file.
- **City circles** use area for population, at the last census before the year shown. The two maps use different scales.
- **The line in the corner map** is a reading of what mattered most to the county, not a measurement.

## How years are drawn

- An old map is solid in the years it records and pale on either side: 1880 to 1899, 1930 to 1935, 1936 to 1944, 1957 to 1965, 1978 to 1985. No county map means no houses.
- Lines turn on and off by their dates. Solid is documented, see-through is reported, pale is inferred. The page never prints those words. The author asked for a clean page, so the status of each fact stays in the case file. They glow red for ten years after they are built.
- From 2000 the roads, woods, and lakes are today's. So are the buildings, traced from air photographs, most of October 2019; they are pale before 2011.

## What is here

| File | Holds |
|---|---|
| `geo/county.json` | Outline, terrain grid, 1880 and 1940 roads, about 2,500 farmhouses (1880), about 6,200 buildings (about 1940), 1880 town blocks, railroads, highways, creeks, places |
| `geo/ground-1883.jpg`, `ground-1940.jpg` | The painted ground for each moment |
| `geo/map1933.json`, `ground-1933.jpg` | About 2,250 building marks and 760 miles of road read from the soil map of 1933, and a ground with its muck and peat |
| `geo/trees-1940.json` | Points for the drawn trees |
| `geo/story.json` | Moments, dated lines, towns, population, and farms, made by `scripts/story.py` from the case file |
| `geo/map1960.json` | About 8,100 houses and other buildings and the roads of 1959 to 1961, and about 2,000 buildings added by about 1981, made by `scripts/year1960.py` |
| `geo/buildings-now.json` | 26,130 buildings, `[x, z, length, width, angle]`, made by `scripts/today.py` from Microsoft's US Building Footprints, version 2, Open Database License. Barns and sheds are in it, so never set the count beside 1940 or 1960 |
| `geo/ground-1831.jpg`, `ground-1910.jpg`, `ground-1960.jpg`, `ground-2026.jpg`, `trees-1960.json`, `roads-2024.json` | More grounds, made by `scripts/grounds_more.py` and `scripts/year1960.py`; today's roads from the Census |
| `geo/plates.json`, `ground-region.jpg`, `ground-state.jpg` | The region and state maps: relief, lines, cities, ties, and cards, made by the scripts in `scripts/plates/` from the case file, Census shapefiles, Natural Earth, and public elevation tiles |
| `evidence/1831/` | From the twelve survey plats: `trails-and-prairie.json` (trails, Jackson Prairie, and the four Native places the surveyors marked, in the map's own frame), `plat-fits.json` (how each sheet was placed), `lakes-8m.png` |
| `evidence/1933/` | `muck-8m.png`, the muck and peat on the 8 m grid, and `marks.json`, the building marks |
| `evidence/1960/` | For each sheet, the marks kept as houses, the marks added by 1981, and road scores. `cover-8m.png` uses the 1940 key |
| `evidence/1880/` | For each atlas township map: `houses` and `roads` in `NAME.json`, traced dark areas (lakes, plats, and many false ones) in `NAME-areas.json`. `lakes-and-plats-8m.png` has 1 for lake, 2 for plat, 3 for both |
| `evidence/1940/` | For each sheet, every mark before filtering, `[east, north, length m, width m, angle]`, and road scores. `cover-8m.png` has 0 open, 1 woods, 2 marsh, 3 lake (today's shape), 4 not on these sheets |
| `evidence/cover/` | Land cover of 1854, 1880, 1940, 1960, and 2025 in one key, and the wet soils. The first two are reconstructed. Read its `README.md` first. In the sandbox, not in the storyboard. Made by `scripts/cover/` |
| `scripts/` | How the ground and `county.json` were made |
| `scripts/readers/` | How the old maps were read. They need the source PDFs and hold paths from the session that wrote them, so treat them as a record of method |

**Frame.** UTM zone 16N, EPSG:26916, centre 666524.92, 4612124.58. In `geo/`, x is metres east of the centre and z is metres south. In `evidence/`, positions are plain UTM. The two 8 m pictures start at x -16702.5, z -13430.9, and are 4175 by 3357 pixels.

**Road scores** run from 0 to about 0.9 for each 200 m of today's road. Above about 0.3 the old map clearly draws a double line there. A row holds score, offset, points, name, and class in 1880, and road number, piece, score, points, and name in 1940.

**Style.** The Chicago Manual of Style: month before day, the serial comma, and author-date references. `look.js` turns plain quotation marks into curly ones on the page.

## Data that needs permission

- **County property maps (Beacon and the county GIS).** The county claims copyright and asks for written authorization before any part is reproduced. Do not download, trace, or publish anything from them until the county has said yes in writing. Then keep the answer with the research files, and follow its limits and its credit line. The GIS page on the county's website is less strict: it says a recipient of the county's digital data may prepare derivative works, and that a user agrees to cover the county's legal costs. The two differ, so the letter asks which applies. Until then, keep to the stricter one. The request is in `research/county-data-request.md`.
- **State files are separate.** The 2025 shore totals use the state's assessment file and its statewide parcel layer. Read a layer's terms before using it, and credit it. Keep totals only: no owner names, addresses, or parcel outlines on the page.
- **Any new source.** Check its terms first, and write down the license with the source.

## Limits to keep on the page or in the notes

- Positions were read by computer and checked by eye in samples only. Expect some false and some missing marks. The 1880 maps fit the survey grid within 9 to 39 m, by township.
- Seven lakes take their 1880 shape from the atlas: Cedar, Golden, Long, Hogback, Pigeon, Center, and the pond at Flint. The rest use today's shoreline. Loon and Silver were also lowered by 1889 and still need their 1880 shapes.
- The 1831 trails were traced by eye and are good to about 100 meters. When people stopped using them is not found, so they leave the map in 1841, when a road map takes over, and the village marks leave with the removal of 1840. Compare does not count that as a loss.
- Burial places, mounds, and earthworks named in the old books are never placed or listed.
- The 1831 marshes are not drawn. The plats scatter their marks too loosely to outline.
- The roads of 1841 are straight lines between towns, drawn pale, because the source is a small state map.
- The 1870 railroad and all creeks follow today's lines. A siding or two near Fremont may be later than 1883.
- The electric line follows the 1912 atlas. In Angola it is set by the street plates, within about 17 m. Beside Center Lake the atlas is 50 to 120 m off, so the line sits on the bank that still shows in the ground. The crossing with the Valley Line stays where a railway history puts it, about 0.4 mile south of where the atlas draws it.
- The street tracks in Angola start in 1912 because that is the map's date. They do not glow, because they may be older.
- The 1933 marks miss buildings that touch lettering, lines, or dark colors, and nearly all of the business blocks. Of the marks kept, 85 percent stand within 60 m of a 1940 building. Never print the 2,250 as a count of houses.
- The 1933 muck reads as 18,098 acres, against 19,776 in the survey's own table. Print the survey's figure.
- The red schoolhouses are read by eye: 78 outside the towns from the 1912 atlas, shown 1905 to 1924, and 13 school signs from the 1933 soil map, shown 1925 to 1935. They are in `evidence/schools-1912-1933.json`, and the scripts are in `scripts/readers/schools`. Five of the 1933 signs touch other marks and are less certain. The atlas draws schoolhouses that had already closed, and the soil map leaves out schools that were open. So never read a missing mark as a closing. The closing count, about 60 of 78 by fall 1934, comes from the state directories.
- The green roofs are lake buildings from the state surveys of 1923, on Lake James and Snow Lake (338), the Indiana side of Lake George (100), and Lake Gage (86). They show pale from 1912, solid from 1920 to 1927, and pale to 1935. They are in `evidence/cottages-1923.json`, and the scripts are in `scripts/readers/lakes1923`. The surveys were fitted to today's shoreline, within about 14 m on Lake James and 4 m on the other two. Squares touch in the tight rows, so round the counts. Hotels and stores are among them. Crooked Lake is fitted but not counted, because the copy is too small, so its bare shore on the page is a gap in the reading.
- The 1933 roads are the 1940 roads that the soil map also draws, about 77 percent by length. A gap may be a road the reader missed.
- The strip along Michigan is blank on the 1940 sheets.
- On the 1940 sheets, dashes within 16 m of a township line and isolated groups of heavy lettering were removed by rule (151 and 215 marks). A few real buildings may have gone with them.
- Town houses in 1880 are drawn as blocks, not as single houses.

## About 1960 and about 1981

- The 1960 houses come from the first printings of 1959 to 1961, eight Indiana sheets and three Michigan ones, which carry no purple. Barns are open squares on these maps and were left out. A strip of 11 square kilometres along Michigan is on no sheet read so far.
- Strokes of place names and dashes of boundary lines were removed by rule. In the samples checked by eye, nearly every kept mark was a building. A few letters remain, and a few houses and large buildings are missing.
- The 1981 marks come only from the revised Angola East, Angola West, and Ashley sheets. The first count, 1,607 and 1,806, was too high: it took in the edges of new ponds, roads, and shaded areas. The checked count is 2,052 in the county. It misses some, so read it as "about 2,000", and never as a county total.
- The woods read 109 square kilometres on the 1960 sheets and 91 on the 1940 ones. The 1940 sheets leave out more ground, so do not state this as growth.

## Suggested next steps

1. The ledger and its charts.
2. Print pictures and a recorded time lapse.

## Lakes that changed

The sandbox layer "Lakes that changed" comes in steps (1837, 1889, 1904) and lies over any land cover. `steps` in `sandbox-layers.json` names a picture for each year, and `slot` keeps it apart from the wet soils. How it is made is in `look/scripts/lakes/README.md`, and the evidence is in `research/steuben-lakes.md`.
