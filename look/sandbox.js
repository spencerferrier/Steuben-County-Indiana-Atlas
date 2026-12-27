// The layer sandbox: the storyboard's map, with every layer on a switch. The layers and all their words are in sandbox-layers.json
import * as M from './look.js';
const { $, Q, TX, D0, Y0, Y1, LAY, lab } = M, S = await fetch('./sandbox-layers.json').then((r) => r.json()); M.curl(S);
const WS = await fetch('./geo/watersheds.json').then((r) => r.json()), PART = { ...M, divides: M.line(WS.lines, 0xffffff, 3, { dash: [.42, .16], lift: .058, order: 5 }) }; // the lines between watersheds
export { PART };
for (const w of WS.sheds) if (w.at) lab.push(M.mk({ text: w.name, at: w.at, cls: 'shed' })); M.fit();
const el = (t, p = {}, ...kids) => { const e = Object.assign(document.createElement(t), p); e.append(...kids); return e; }, say = (t, o) => t.replace(/\{(\w+)\}/g, (_, k) => o[k]);
const all = S.groups.flatMap((g) => g.layers), by = Object.fromEntries(all.map((l) => [l.id, l])), st = { ground: '1910', follow: false, year: 1880, spot: '' };
const words = (l) => l.e.className.split(' ');
for (const l of lab) { const c = words(l); l.of = c.includes('water') ? 'water' : c.includes('lost') ? 'lost' : c.includes('native') ? 'native' : c.includes('shed') ? 'shed' : 'town'; l.hide = true; }
for (const o of LAY) { for (const q of [...o.objs, o.ghost]) if (q) q.visible = false; }
for (const l of all) { l.on = false; l.s = 1; l.k = l.map ? S.colors[l.map] : l.color; if (l.lines) l.runs = LAY.filter((q) => l.lines.includes(q.id));
  if (l.cover || l.over) continue; const o = l.part && PART[l.part]; if (!o) { if (l.id === 'electric' || l.id === 'streets') for (const r of l.runs) for (const q of r.objs) q.material.userData.c.set(l.k); continue; }
  if (o.material.isLineMaterial) { o.material.userData.c.set(l.k); o.material.color.set(l.k); if (l.width) { o.material.userData.w = l.width; o.renderOrder = 2 + (4 - l.width) / 10; } } // the oldest roads are widest and lie underneath
  else if (!l.keep && o !== M.blocks) { o.material.vertexColors = false; o.material.color.set(l.k); o.material.needsUpdate = true; } }
const inYear = (l) => !st.follow || !l.years || (st.year >= l.years[0] && st.year < l.years[1]);
// a map stands in for the years around it, so say which map it is whenever the year is not its own
const covers = all.filter((l) => l.cover), only = (l) => { for (const c of covers) if (c !== l) c.on = false; }, own = (l) => l.drawn === 'today' ? Y1 : l.drawn, other = (l) => st.follow && l.drawn && !l.out && own(l) !== st.year;
const listed = (a) => a.length < 3 ? a.join(' and ') : a.slice(0, -1).join(', ') + ', and ' + a.at(-1);
const note = () => { const m = [...new Set(all.filter((l) => l.on && other(l)).sort((a, b) => own(a) - own(b)).map((l) => l.drawn))]; return say(m.length ? S.followMixed : S.followOn, { y: st.year, m: listed(m) }); };
// a picture that comes in steps shows the last step up to the year
const pic = (l) => st.follow && l.steps ? l.steps[Object.keys(l.steps).findLast((y) => +y <= st.year)] : l.over;
function draw() { const free = !st.follow, Y = free ? Y1 : st.year; M.setClock(Y); M.spotAt(place && place.kind !== 'township' && place.kind !== 'lake' ? place.at : null); document.body.classList.remove('late');
  for (const l of all) { let seen = l.on;
    if (l.labels) { let any = false; for (const q of lab) if (q.of === l.labels) { q.hide = !l.on; q.free = free && (q.of === 'lost' || q.of === 'native'); any ||= q.free || !q.years || (Y >= q.years[0] && Y <= q.years[1]); } l.out = !any; }
    else if (l.runs) { l.out = true; for (const r of l.runs) { const ok = free || (Y >= r.y0 && Y < r.y1); if (ok) l.out = false; for (const q of r.objs) { q.visible = l.on && ok; const u = q.material.userData; u.dim = l.s; u.hot = 0; q.material.color.copy(u.c); } } }
    else if (l.cover || l.over) l.out = !inYear(l);
    else { l.out = !inYear(l); seen &&= !l.out; const o = PART[l.part]; if (l.names) for (const q of lab) if (q.of === l.names) q.hide = !seen; if (o.material.isLineMaterial) { o.visible = seen; o.material.userData.dim = l.s; } else M.show(o, seen ? l.s : 0); }
    if (l.row) { l.row.classList.toggle('on', l.on); l.row.classList.toggle('out', l.out); l.box.checked = l.on; l.str.value = l.s * 100; l.when.textContent = l.out ? say(l.drawn ? S.unused : S.out, { y: Y }) : other(l) ? (l.drawn === 'today' ? S.todayMap : l.cover < 1900 ? say(S.ofYear, { m: l.drawn }) : say(S.mapOf, { m: l.drawn })) : ''; } }
  { const c = covers.find((l) => l.on && !l.out); M.cover(c ? c.cover : null, c?.s); for (const w of all) if (w.over) M.cover(w.on && !w.out ? pic(w) : null, w.s, w.slot || 1); }
  if (place) for (const q of lab) if (q.at === place.at) { q.hide = false; if (q.of === 'lost') q.free = true; }
  M.redoor();
  for (const g of S.groups) if (g.tally) { const n = g.layers.filter((l) => l.on).length; g.tally.textContent = n ? `${n} on` : ''; }
  M.skin(st.ground); for (const b of $('grounds').children) b.setAttribute('aria-pressed', b.dataset.g === st.ground);
  $('when').classList.toggle('free', free); $('pick').disabled = free; $('pick').value = st.year; $('yr').textContent = st.year; $('follow').firstChild.checked = !free; $('say').textContent = free ? S.followOff : note();
  M.size(true); link(); }
// the address keeps the layers, the ground, the year, the place, and where the reader has dragged the map: &v= x, z, turn, tilt, width, and height, in km and degrees
function link() { clearTimeout(link.t); link.t = setTimeout(() => { if (M.touched) { const w = M.where(); if (w) st.spot = [w.t[0], w.t[2], w.az, w.el, w.w, w.h].map((n) => +n.toFixed(2)).join(','); }
  const u = new URL(location); u.search = '?on=' + all.filter((l) => l.on).map((l) => l.id + (l.s < 1 ? ':' + Math.round(l.s * 100) : '')).join(',') + '&g=' + st.ground + (st.follow ? '&y=' + st.year : '') + (place ? '&at=' + place.id : '') + (st.spot ? '&v=' + st.spot : ''); history.replaceState(null, '', u); }, 300); }
M.ctl.addEventListener('change', link);
// the ground follows the year too, until another one is picked
const groundOf = (y) => TX.bands.findLast((b) => b.from <= y).ground;
function start(p) { for (const l of all) { l.on = p.on.includes(l.id); l.s = 1; } st.ground = p.ground; st.follow = false; go(p.at || null); }
// the places: the whole county, then each kind, then each place
const W = S.places, PL = {}, slug = (t) => t.toLowerCase().replace(/[^a-z]+/g, '-'), inside = (p, E) => { let c = false; E.forEach(([x1, y1], i) => { const [x2, y2] = E[(i + 1) % E.length]; if ((y1 > p[1]) !== (y2 > p[1]) && p[0] < (x2 - x1) * (p[1] - y1) / (y2 - y1) + x1) c = !c; }); return c; };
const put = (id, q) => { PL[id] = { id, ...q }; };
for (const t of D0.townships) put(t.id, { kind: 'township', name: t.name, short: t.name.replace(' Township', ''), at: t.at, w: t.w, t });
for (const t of D0.towns) { const kind = W.towns.includes(t.id) ? 'town' : /Villages/.test(t.group) ? 'cross' : 'shore'; put(t.id, { kind, name: t.name, at: t.at, w: kind === 'town' ? 4 : 3, t }); }
for (const q of TX.labels) if (!W.skip.includes(q.text)) put('lake-' + slug(q.text), { kind: 'lake', name: q.text, at: q.at, w: W.wide[q.text] || 3.6 });
for (const v of D0.vanished) put('lost-' + slug(v.name), { kind: 'lost', name: v.name, at: v.at, w: 3.4, y0: v.y0 });
const places = Object.values(PL), rank = (q) => (q.kind === 'town' ? W.towns.indexOf(q.id) : 0); places.sort((a, b) => rank(a) - rank(b) || a.name.localeCompare(b.name)); const home = (q) => (q.kind === 'township' ? [] : places.filter((t) => t.kind === 'township' && (inside(q.at, t.t.edge) || W.also[q.id]?.includes(t.id)))); // a town on the line belongs to both
const veil = M.sheet((x, F, E) => { if (!E) return false; x.fillStyle = 'rgba(232,226,208,.74)'; x.beginPath(); x.rect(F.x0, F.z0, F.w, F.d); E.forEach((p, i) => (i ? x.lineTo(...p) : x.moveTo(...p))); x.closePath(); x.fill('evenodd'); return true; });
let kind = null, place = null;
const chip = (q, cur) => { const b = el('button', { textContent: q.short || q.name, onclick: () => go(q.id) }); b.dataset.at = q.id; b.setAttribute('aria-pressed', q === cur); return b; };
function go(id, now) { st.spot = ''; place = PL[id] || null; if (place) kind = place.kind; else kind = null; const q = place, tw = q?.kind === 'township'; M.outline(tw ? q.t : null); veil(tw ? q.t.edge : null); draw(); card();
  if (!q) M.move(M.VIEWS.county, 'county', now); else M.move(W.frames[q.id] || M.frame(q.at, q.w, q.w * .72, tw ? 52 : 42), 'moment', now); }
// one place: its name, a line or two, its dated events, and what lies inside it or around it
function card() { for (const b of $('kinds').children) b.setAttribute('aria-pressed', b.dataset.k === (kind || 'all')); $('names').hidden = !kind; $('names').replaceChildren(...places.filter((q) => q.kind === kind).map((q) => chip(q, place)));
  const q = place, C = $('place'); C.hidden = !q; if (!q) return; const out = [el('h2', { textContent: q.name })], P = (t) => t && out.push(el('p', { textContent: t })), n = (v) => v.toLocaleString('en-US');
  if (q.kind === 'township') { const z = q.t.people.at(-1), top = q.t.people.reduce((a, c) => (c[1] > a[1] ? c : a)); P(say(top[0] === z[0] ? TX.rows.twpTop : TX.rows.twp, { p: n(z[1]), h: n(q.t.homes.at(-1)[1]), y: z[0], m: n(top[1]), my: top[0] }) + ' ' + W.edge); }
  else if (q.kind === 'lost') P(say(W.lost, { y: q.y0 })); else if (q.t?.was.length) P(say(W.was, { n: q.t.was.join(', ') })); else if (q.kind === 'lake') P(W.notes[q.name]);
  if (q.t?.ev.length) out.push(el('details', {}, el('summary', {}, el('b', { textContent: W.events }), el('i', { textContent: q.t.ev.length })), el('ul', {}, ...q.t.ev.map(([y, w]) => el('li', {}, el('button', { textContent: y, onclick: () => { const fresh = !st.follow; st.follow = true; toYear(y); if (fresh) swap(true); draw(); } }), ' ' + w)))));
  const row = (t, L) => L.length && out.push(el('h3', { textContent: t }), el('div', { className: 'chips' }, ...L.map((o) => chip(o)))), h = home(q);
  if (q.kind === 'township') { const L = places.filter((o) => home(o).includes(q)); row(W.inside, L.filter((o) => ['town', 'cross', 'shore'].includes(o.kind))); row(W.lakes, L.filter((o) => o.kind === 'lake')); row(W.vanished, L.filter((o) => o.kind === 'lost')); } else row(W.in, h);
  const door = el('p', { className: 'doors' }); door.dataset.door = q.id; out.splice(1, 0, door);
  C.replaceChildren(...out); M.redoor(); }
// keeping to one year: a road map that is on gives way to the road map of that year, and so do houses, schools, and woods
const fam = {}; for (const l of all) if (l.years && /^(roads|houses|schools|woods|large|cover)-/.test(l.id)) (fam[l.id.split('-')[0].replace('large', 'houses')] ??= []).push(l);
function toYear(y) { const was = groundOf(st.year); st.year = y; if (st.ground === was) st.ground = groundOf(y); swap(); }
function swap(fresh) { if (!st.follow) return; for (const L of Object.values(fam)) { const now = L.filter(inYear), k = now.map((l) => l.id).join(); if (!fresh && k === L.k) continue; L.k = k; if (now.length && L.some((l) => l.on)) for (const l of L) l.on = now.includes(l); } } // only when the maps for the year change, so a switch turned off by hand stays off
// the panel
$('name').textContent = S.title; $('intro').textContent = S.deck;
{ const P = $('sheet'), chips = (id, kids) => el('div', { className: 'chips', id }, ...kids);
  P.append(el('h2', { textContent: W.title }), el('div', { id: 'kinds' }, ...[['all', W.all], ...W.kinds].map(([k, t]) => { const b = el('button', { textContent: t, onclick: () => { if (k === 'all') return go(null); kind = k; card(); } }); b.dataset.k = k; return b; })), chips('names', []), el('div', { id: 'place', hidden: true }));
  P.append(el('h2', { textContent: S.start }), chips('presets', [...S.presets.map((p) => el('button', { textContent: p.name, onclick: () => start(p) })), el('button', { textContent: S.clear, id: 'clear', onclick: () => { for (const l of all) l.on = false; draw(); } })]));
  P.append(el('h2', { textContent: S.ground }), chips('grounds', S.grounds.map(([g, t]) => { const b = el('button', { textContent: t, onclick: () => { st.ground = g; draw(); } }); b.dataset.g = g; return b; })));
  for (const g of S.groups) { g.tally = el('i'); const d = el('details', { open: !M.phone() }, el('summary', {}, el('b', { textContent: g.name }), g.tally));
    for (const l of g.layers) { l.box = el('input', { type: 'checkbox', onchange: () => { l.on = l.box.checked; if (l.on && l.cover) only(l); draw(); } }); l.when = el('em'); l.str = el('input', { type: 'range', min: 10, max: 100, step: 5, value: 100, className: 'str', oninput: () => { l.s = l.str.value / 100; draw(); } }); l.str.setAttribute('aria-label', say(S.strength, { n: l.name })); if (l.labels) l.str.hidden = true;
      const sw = el('span', { className: 'sw' + (l.cover ? ' four' : l.labels || l.over || (l.part && !PART[l.part].material.isLineMaterial) ? ' dot' : '') }); l.row = el('div', { className: 'lay' }, el('label', {}, l.box, sw, el('span', { textContent: l.name }), l.when), ...(l.key ? [el('ul', { className: 'key' }, ...l.key.map((k) => { const i = el('i'); i.style.background = S.cover[k].color; return el('li', {}, i, l.words?.[k] || S.cover[k].name); }))] : []), ...(l.note ? [el('p', { textContent: l.note })] : []), l.str); l.row.style.setProperty('--k', l.k); l.row.dataset.id = l.id; d.append(l.row); }
    P.append(d); }
  P.append(el('details', {}, el('summary', {}, el('b', { textContent: S.more })), el('div', { id: 'credits' }, ...[...S.about, TX.data, TX.credit].map((t) => el('p', { textContent: t })))), el('a', { href: './', textContent: S.story })); P.hidden = false; }
$('follow').lastChild.textContent = S.follow; $('follow').firstChild.onchange = (e) => { st.follow = e.target.checked; if (st.follow) { st.ground = groundOf(st.year); swap(true); } draw(); };
Object.assign($('pick'), { min: Y0, max: Y1 }); $('pick').oninput = (e) => { toYear(+e.target.value); draw(); };
// upright on a phone the panel sits under the map. Otherwise it is beside it
const seat = () => { const at = document.querySelector(M.phone() ? 'footer' : 'header'); if ($('sheet').parentNode !== at) at.append($('sheet')); };
seat(); addEventListener('resize', seat);
// a link remembers the layers, how strong each is, the ground, the year, the place, and the view
function arrive() { const v = Q.get('v') || '', n = v.split(',').map(Number), near = (x, a, b) => Math.max(a, Math.min(b, x)); go(Q.get('at') || { lakes: 'lake-lake-james', angola: 'angola' }[v], true); if (v === 'south') return M.move(M.VIEWS.south, 'free', true);
  if (n.length === 6 && n.every(Number.isFinite)) { M.move({ t: [near(n[0], -17, 17), 0, near(n[1], -14, 14)], az: n[2], el: near(n[3], 12, 89), w: near(n[4], 1, 60), h: near(n[5], 1, 60) }, 'free', true); st.spot = v; } }
{ const on = Q.get('on'); if (on !== null) { for (const t of on.split(',')) { const [id, s] = t.split(':'); if (by[id]) { by[id].on = true; if (s) by[id].s = Math.max(.1, Math.min(1, s / 100 || 1)); if (by[id].cover) only(by[id]); } } if (S.grounds.some(([g]) => g === Q.get('g'))) st.ground = Q.get('g'); if (+Q.get('y')) { st.follow = true; st.year = Math.max(Y0, Math.min(Y1, Math.round(+Q.get('y')))); } arrive(); } else { for (const l of all) l.on = S.presets[0].on.includes(l.id); st.ground = S.presets[0].ground; arrive(); } }
window.__sandbox = true;
