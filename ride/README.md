# The Morning Train, 1909

An interactive ride across Steuben County on train 456, Ray to Steubenville, Monday, November 8, 1909. No build step. Serve this folder with any web server and open `index.html`.

| File | What it does |
|---|---|
| `content.json` | All words, stops, times, and lake names. Edit this first. |
| `research-list.md` | What is still to be found, with blanks to fill in. |
| `trip.js` | Turns the timetable into a place, a speed, and a clock. |
| `world.js`, `train.js` | The landscape and the train. |
| `main.js`, `ride.css` | Views, controls, and layout. |
| `data/` | Made by `python3 tools/build_data.py` from `../docs` and the Census rail file in `tools/`. |

## Add a photograph

Put the picture in `photos/`, then change a card in `content.json` from `"photo": null` to

    "photo": {"file": "photos/angola-depot.jpg", "alt": "What it shows", "credit": "Who to credit"}

## What is from records and what is drawn to suit

From records: the leaving times, the route, the lakes, the 1880 roads and farmhouses, and the words on the cards. Hills are today's, drawn twice as tall as life.

Drawn to suit: stop lengths, fields, trees, barns, town buildings, the train, the street car, and the shapes and exact places of the depots and ice houses. Fremont's depot is placed by the railroad's mileage.

The Valley Line is drawn only as far east as Angola Junction, because the line beyond it was not open to passengers in November 1909. No Valley Line times are shown, because none for 1909 have been found.
