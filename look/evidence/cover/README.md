# Land cover in five periods

Each picture is 4175 by 3357 cells of 8 m, on the frame in `HANDOFF.md`. `scripts/cover/fetch.py` downloads the soils and the crop map, and `scripts/cover/build.py` makes the pictures.

**One key for all five.** 0 not known, 1 woods, 2 marsh and wet prairie, 3 lake, 4 corn, 5 other crop, 6 hay, 7 grass and pasture, 8 built, roads, and yards, 9 open land, use not known, 10 oak opening, 11 dry prairie. The pictures in `evidence/1940` and `evidence/1960` keep their own older key.

| Picture | Kind | Made from |
|---|---|---|
| `1854.png` | Reconstructed | Amounts from the census of 1850 and 1860. Places set by rule |
| `1880.png` | Reconstructed | Amounts from the census of 1880. Places set by rule |
| `1940.png`, `1960.png` | Mapped | The federal maps, as already read, with the new key |
| `2025.png` | Mapped | USDA Cropland Data Layer, 2025, 30 m, public domain |
| `wet-soils-8m.png` | Mapped | USDA soil survey, area IN151, version of August 28, 2026, public domain. Percent of each soil that is hydric, 255 where none is given |

## Acres

| | 1854 | 1880 | 1940 | 1960 | 2025 |
|---|---|---|---|---|---|
| Woods | 87,718 | 49,029 | 22,467 | 27,011 | 45,853 |
| Oak openings | 40,875 | | | | |
| Marsh and wet prairie | 20,343 | 18,103 | 5,040 | 1,377 | 6,141 |
| Not on the maps | | | 8,773 | 2,774 | 222 |

Do not read this row by row as growth or loss. The five sources define woods and marsh in different ways. The 2025 map counts wooded wetland and small groves that the older maps leave out, and the maps of 1940 and 1960 miss a strip along Michigan. In 1880 oak openings are not told apart from woods.

## How 1880 was made

- Woods come to 49,034 acres, the woodland on farms in the census. Every wood on the maps of 1940 or 1960 is kept, unless it lies on muck or within 60 m of a farmhouse of 1880. The rest is filled in by squares of 10 acres on the lines of the federal survey. Land far from the farmhouses and roads of the 1880 atlas, and steep or wet land, fills first.
- Marsh is the muck and the wettest sand. Its edges are drained first, until the open land reaches the 126,875 acres improved in the census. A little more is open, because towns and roads are in it.

## How 1854 was made

- The improved land is 45,821 acres, between the 32,125 of 1850 and the 66,365 of 1860. It is shared among the townships by their people outside the towns.
- In each township it goes first to the prairie, the oak openings, the towns of the time, the early roads and trails, and the farmsteads of 1880. Only land that is open in 1880 can be open in 1854.
- Oak openings cover a third of the land before clearing, as the gazetteer of 1849 says. They are put on the driest and sandiest soils.
- Lakes follow the 1880 atlas. Center, Cedar, Hogback, Silver, and Loon keep their larger shapes of 1831, because ditches lowered them later.

## Tests

- **Position.** The soils and the crop map were compared with the lakes, the woods of 1960, and the muck of 1933 at offsets up to 120 m. The best fit was always within 16 m, and within 8 m except for the muck.
- **Soils as evidence.** Of the 417 acres that the surveyors of 1831 drew as Jackson Prairie, 331 lie on Carmi soil, the only dry prairie soil in the county. No such test was found for the oak openings.
- **The rules for woods.** Before any mapped wood was kept, the rules were asked to find the woods of 1940 and 1960. They ranked a later wood above open ground 70 times in 100, where chance gives 50.
- **Against the Metz walk.** In the 4.6 km around Metz this has 62 percent under trees in 1854 and 22 percent in 1880. The walk has 70 and 25. The walk used county averages, and this uses township counts.

## Wet soils on the page

The layer shows the soils that are at least half hydric, 44,209 acres. Every soil in the county is under 10 percent or over 85, so another cutoff would change nothing. Hydric means that the soil formed under wet conditions. It does not say marsh or wet woods, or when the ground was drained.

## Limits

- No single wood, field, or clearing of 1854 or 1880 is evidence. Never measure from one.
- Clearing changes along some township lines, because the amounts were set by township.
- The gazetteer gives a sixth of the county as prairie. Here marsh and dry prairie come to about a tenth. Wet mineral soils are drawn as woods, and some of them may have been wet prairie.
- The page says this in a plain sentence with no status word. Keep one if the notes are reworded, such as "The amount follows the farm census. The places are imagined."

## References

- Rose, Gregory Steven. 1977. "Frontier Perception and Settlement in Northeastern Indiana, 1820-1850." Master's thesis, Michigan State University, 21, 94, 102-4.
- US Census Office. 1853. *The Seventh Census of the United States: 1850*, 791.
- US Census Office. 1864. *Agriculture of the United States in 1860*, 42.
- The 1849 gazetteer, the 1880 census, and the survey plats are cited in the case file.
