# Steuben County, Indiana

An interactive map of Steuben County, Indiana, and how it changed. Move through the years to watch towns, railways, lakes, farms, and highways come and go, at the scale of the county, the region, and the state with the Great Lakes.

**Open the map:** https://spencerferrier.github.io/Steuben-County-Indiana-Atlas/

**Open the layer sandbox:** https://spencerferrier.github.io/Steuben-County-Indiana-Atlas/sandbox.html

**Ride the trains:** https://spencerferrier.github.io/Steuben-County-Indiana-Atlas/ride/

The map tells the story in order. The sandbox puts every layer of the same map on a switch, so you can lay old roads, houses, and railways over new ones. The rides cross the county on four of its railways, in 1909, 1913, 1916, and 1944.

Drag to turn the map. Pinch or scroll to move in. Slide through the years, or step from moment to moment.

## What is here

| Folder | What it holds |
|---|---|
| `docs/` | The finished page that the link above opens. It is built, so do not edit it by hand |
| `look/` | The page's source. `HANDOFF.md` explains how it is built |
| `ride/` | The train rides, copied into `docs/ride/` by the same build. Its own `README.md` explains it |
| `src/cases/steuben/case.json` | Every fact, moment, and source on the page |
| `research/` | Research notes, the research list, and the weakest eras |

To rebuild the page, run `cd look && npm install && sh publish.sh`.

Created by Spencer Ferrier
