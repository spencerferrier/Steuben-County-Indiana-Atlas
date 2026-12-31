# Steuben by Rail

Four interactive rides across Steuben County. No build step. Serve this folder with any web server and open `index.html`.

| Ride | Line | Clock |
|---|---|---|
| 1909, Ray to Steubenville | Fort Wayne and Jackson line | Real times, timetable of November 7, 1909 |
| 1916, Orland to North Metz | St. Joseph Valley Railway | Miles only. No times have been found |
| 1913, Angola to Lake James | Lake James electric railway | Miles only. No times have been found |
| 1944, Helmer to Hamilton | Wabash Railroad, mixed train | Real times, timetable of October 29, 1944 |

| File | What it does |
|---|---|
| `rides/*.json` | All words, stops, times, and lake names, one file for each ride. Edit these first. |
| `research-list.md` | What is still to be found, with blanks to fill in. |
| `trip.js` | Turns a timetable, or an assumed speed, into a place on the line. |
| `world.js`, `train.js` | The landscape, the seasons, and the trains. |
| `main.js`, `ride.css` | The first screen, views, controls, and layout. |
| `data/` | Made by `python3 tools/build_data.py` from `../docs` and the Census rail file in `tools/`. Run it again after moving a stop. |

## Give a ride its real times

When a timetable turns up, open that ride's file in `rides/`. Set `"timed": true`, add `"start": "10:43"` for the first departure, and give each stop a `"minute"` counted from the start. The clock then replaces the miles.

The clock always says a.m. An afternoon train needs a small change in `main.js`.

## Move a depot or a building

In `rides/jackson-1909.json`, each stop has a `depot` with its `mile` on the line and `off`, the meters from the track. East is plus and west is minus. `props` holds the freight house, water tank, ice houses, and tower the same way.

## Add a photograph

Put the picture in `photos/`, then change a card from `"photo": null` to

    "photo": {"file": "photos/angola-depot.jpg", "alt": "What it shows", "credit": "Who to credit"}

## What is from records and what is drawn to suit

From records: the times on the 1909 and 1944 rides, the routes, the lakes, the roads and farmhouses, the size of five Valley Line depots, and the words on the cards. On the 1909 ride, the depots at Angola, Pleasant Lake, and Steubenville and the Steubenville tower follow photographs. The depots at Ray and Angola, the Angola freight house, and the ice houses stand where the railroad's drawings put them. The Lake James car follows a photograph of car 3. On the 1916 ride, the Inverness depot follows a photograph of October 1912, which also shows it northeast of the track. Its distance from the road is judged from the picture. Hills are today's, drawn twice as tall as life.

Drawn to suit: speeds on the 1913 and 1916 rides, stop lengths, fields, barns, trees by the track, town buildings, all colors, the other trains and cars, the bridges, and the looks and most of the exact places of the depots, hotels, and other railway buildings. About eight of the Valley Line's twenty-two miles in the county are joined by eye.

## Pictures in `photos/`

The town plans are from the 1876 state atlas and the 1912 county atlas. The Crooked Lake postcard is from the Indiana Album, Harley Sheets Collection, listed as having no known United States copyright.

The rights to four photographs have not been confirmed. They are `angola-depot.jpg` and `lake-james-car-3.jpg` from the 1955 county history, `pleasant-lake-train.jpg` from the Willennar Genealogy Center, and `steubenville-tower.jpg` from michiganrailroads.com. To take one down, delete the file and set that card's `photo` to `null`.
