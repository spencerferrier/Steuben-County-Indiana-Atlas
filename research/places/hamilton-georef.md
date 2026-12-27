# Hamilton georeferencing: control points, fit, and checks

December 27, 2026. Research only. Nothing here is drawn on the atlas. The numbers come from `hamilton-fit.py`, and the building table is `hamilton-buildings.csv`.

## 1. Frame and base layers

| Item | Value |
|---|---|
| Working grid | NAD83 Indiana East state plane, US survey feet (EPSG:2965), the grid Metz uses |
| Local origin | The main corner, South Wayne Street (State Road 427) and Bellefontaine Street. E 534,434.63, N 2,290,254.75 ft. UTM 16N 674,103.9 m E, 4,600,076.9 m N. 41.53341 N, 84.91298 W |
| Local coordinates | Feet east (E) and north (N) of the origin. West and south are negative |
| Atlas grid | x = UTM easting minus 666,524.92 m. z = 4,612,124.58 minus UTM northing. The main corner is x 7,579.0, z 12,047.7 |
| Roads | US Census TIGER/Line 2024, Steuben and DeKalb Counties |
| Ground | USGS 3DEP 1 m elevation, read December 27, 2026. The main corner is at 912.8 ft and the lake surface about 898 ft |
| 1880 plan | J. H. Beers & Co., 1880, p. 23, "Hamilton," 400 feet to one inch. The southwest corner of the page is torn away, so the south edge of the plan is lost |
| 1912 plan | H. W. Morley, 1912, p. 33, "Hamilton," 600 feet to one inch |

## 2. The 1880 plan

| # | Street crossing | Ground E, N (ft) | Miss (ft) |
|---|---|---|---|
| 1 | Wayne and Bellefontaine | 0, 0 | 11 |
| 2 | Wayne and Church | -97, -304 | 7 |
| 3 | Wayne and Beecher | -194, -614 | 9 |
| 4 | Water and Bellefontaine | 399, -118 | 3 |
| 5 | Water and Church | 295, -431 | 3 |
| 6 | Water and Beecher | 190, -723 | 21 |
| 7 | Renner and Bellefontaine | 807, -252 | 15 |
| 8 | Lake and Bellefontaine | -407, 132 | 15 |
| 9 | Lake and Church | -501, -178 | 8 |
| 10 | Lake and Beecher | -597, -497 | 10 |

| Result | Value |
|---|---|
| Scale | 2.384 ft per page pixel, about 399 ft per printed inch. The plan says 400 |
| Rotation | 1.33 degrees |
| Error of the fit | 11.4 ft |
| Error with each point left out in turn | 13 ft on average, 26 ft at most |

Metz came out at 13 ft, so the two plans are equally good.

**A trap to avoid.** The street names can be matched one block too far north, and the fit still looks fair, at 18.6 ft. That version puts the mill road in the lake. The scale and the outlet below settle it: the plan's State Road is today's Bellefontaine Street.

## 3. The 1912 plan

Seven of the same crossings were used: Wayne and Lake Streets at Bellefontaine, Church, and Beecher, and Water at Church.

| Result | Value |
|---|---|
| Scale | 2.977 ft per page pixel |
| Rotation | -0.67 degrees |
| Error of the fit | 16.1 ft |
| Error with each point left out in turn | 22 ft on average, 28 ft at most |

The plan calls Bellefontaine Street "Defiance Road" and Wayne Street "Fort Wayne Road."

## 4. Checks, not used in either fit

| Check | Plan says (E, N) | Ground shows (E, N) | Difference |
|---|---|---|---|
| 1880: the road over the lake outlet | 81, 205 | Road centerline at 66, 205 | 15 ft |
| 1912: the mill, against the head of the outlet channel in the laser survey | 83, 183 | 98, 159 | 28 ft |
| 1912: the creek at Bellefontaine Street | 367, -107 | 371, -80 | 27 ft |
| 1912: the railroad at Wayne Street | -570, -1,742 | -565, -1,781 | 39 ft |
| 1880: the creek at Bellefontaine Street | 274, -89 | 371, -80 | **97 ft** |

The creek is the one real miss. Either the channel was moved east between 1880 and 1912, or the 1880 draftsman sketched it. Do not draw the 1880 creek from this plan without saying so.

The south end of the 1912 plan, by the railroad, is off by about 40 ft, so the depot and the elevator are less certain than the shops.

## 5. The two dated maps

| Map | Building marks read in town, Steuben side |
|---|---|
| 1933 soil map | 10. The marks run together in town and the reader missed most of them. Use the 1940 sheet instead |
| USGS, 1940 | 67. Rows of shops and houses merge here too, so this is a low count |
| USGS, 1960 | 134 |

Of the 67 marks in 1940, 76 percent have a 1960 mark within 60 ft. So the two maps agree on most buildings, which is the test for a town that is ready to draw. The rise from 67 to 134 is partly better reading of a clearer map. It is not a count of growth.

## 6. Left out

One block of both plans is left out of these files under the project's rules on places that are not mapped. The names of landowners on the plans are left out too.
