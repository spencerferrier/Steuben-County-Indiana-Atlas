#!/bin/sh
# Bundle the look test into look/dist. Run npm install in this folder first.
set -e; cd "$(dirname "$0")"; rm -rf dist; mkdir -p dist/fonts dist/geo
node_modules/.bin/esbuild look.js --bundle --format=esm --minify --target=es2022 --outfile=dist/look.js --log-level=warning
node_modules/.bin/esbuild sandbox.js --minify --format=esm --target=es2022 --outfile=dist/sandbox.js --log-level=warning # shares look.js, so the two pages load one map
cp index.html look.css text.json sandbox.html sandbox.css sandbox-layers.json dist/; cp geo/county.json geo/trees-1940.json geo/trees-1960.json geo/map1933.json geo/map1960.json geo/buildings-now.json geo/story.json geo/roads-2024.json geo/plates.json geo/ground-*.jpg dist/geo/; F=node_modules/@fontsource
cp $F/alfa-slab-one/files/alfa-slab-one-latin-400-normal.woff2 dist/fonts/alfa.woff2; for w in 400 600; do cp $F/ibm-plex-sans-condensed/files/ibm-plex-sans-condensed-latin-$w-normal.woff2 dist/fonts/plex-$w.woff2; done
cp $F/source-serif-4/files/source-serif-4-latin-400-normal.woff2 dist/fonts/serif-400.woff2; cp $F/source-serif-4/files/source-serif-4-latin-400-italic.woff2 dist/fonts/serif-400i.woff2
# PUBLIC=1 leaves out the first chapter. The live page includes it, by the author's choice of December 24, 2026
if [ "$PUBLIC" = 1 ]; then node -e 'const f="dist/geo/story.json",s=require("fs"),d=JSON.parse(s.readFileSync(f));const h=new Set(d.held);d.moments=d.moments.filter(m=>!h.has(m.era));d.eras=d.eras.filter(e=>!h.has(e.k));d.range[0]=d.eras[0].a;d.lines=d.lines.filter(l=>l.kind!=="treaty"&&l.kind!=="path");delete d.native;s.writeFileSync(f,JSON.stringify(d));const g="dist/geo/plates.json",p=JSON.parse(s.readFileSync(g)),Y=d.range[0];for(const l of Object.values(p.levels)){l.lines=l.lines.filter(q=>q.kind!=="treaty"&&q.y1>Y);l.ties=l.ties.filter(q=>q.y1>Y);l.beats=l.beats.filter(q=>q.y>=Y);const k=l.key.filter(q=>q.y<=Y).at(-1);l.key=[{...k,y:Y},...l.key.filter(q=>q.y>Y)]}s.writeFileSync(g,JSON.stringify(p))'; fi
