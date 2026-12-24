// The layer sandbox: the storyboard's map, with every layer on a switch. The layers and all their words are in sandbox-layers.json
import * as M from './look.js';
const { $, Q, TX, D0, Y0, Y1, LAY, lab } = M, S = await fetch('./sandbox-layers.json').then((r) => r.json()); M.curl(S);
const el = (t, p = {}, ...kids) => { const e = Object.assign(document.createElement(t), p); e.append(...kids); return e; }, say = (t, o) => t.replace(/\{(\w+)\}/g, (_, k) => o[k]);
const all = S.groups.flatMap((g) => g.layers), by = Object.fromEntries(all.map((l) => [l.id, l])), st = { ground: '1910', follow: false, year: 1880 };
const words = (l) => l.e.className.split(' ');
for (const l of lab) { const c = words(l); l.of = c.includes('water') ? 'water' : c.includes('lost') ? 'lost' : c.includes('native') ? 'native' : 'town'; l.hide = true; }
for (const o of LAY) { for (const q of [...o.objs, o.ghost]) if (q) q.visible = false; }
for (const l of all) { l.on = false; l.s = 1; l.k = l.map ? S.colors[l.map] : l.color; if (l.lines) l.runs = LAY.filter((q) => l.lines.includes(q.id));
  const o = l.part && M[l.part]; if (!o) { if (l.id === 'electric' || l.id === 'streets') for (const r of l.runs) for (const q of r.objs) q.material.userData.c.set(l.k); continue; }
  if (o.material.isLineMaterial) { o.material.userData.c.set(l.k); o.material.color.set(l.k); if (l.width) { o.material.userData.w = l.width; o.renderOrder = 2 + (4 - l.width) / 10; } } // the oldest roads are widest and lie underneath
  else if (!l.keep && o !== M.blocks) { o.material.vertexColors = false; o.material.color.set(l.k); o.material.needsUpdate = true; } }
const inYear = (l) => !st.follow || !l.years || (st.year >= l.years[0] && st.year < l.years[1]);
function draw() { const free = !st.follow, Y = free ? Y1 : st.year; M.setClock(Y); M.pin.on = false; document.body.classList.remove('late');
  for (const l of all) { let seen = l.on;
    if (l.labels) { let any = false; for (const q of lab) if (q.of === l.labels) { q.hide = !l.on; q.free = free && (q.of === 'lost' || q.of === 'native'); any ||= q.free || !q.years || (Y >= q.years[0] && Y <= q.years[1]); } l.out = !any; }
    else if (l.runs) { l.out = true; for (const r of l.runs) { const ok = free || (Y >= r.y0 && Y < r.y1); if (ok) l.out = false; for (const q of r.objs) { q.visible = l.on && ok; const u = q.material.userData; u.dim = l.s; u.hot = 0; q.material.color.copy(u.c); } } }
    else { l.out = !inYear(l); seen &&= !l.out; const o = M[l.part]; if (o.material.isLineMaterial) { o.visible = seen; o.material.userData.dim = l.s; } else M.show(o, seen ? l.s : 0); }
    if (l.row) { l.row.classList.toggle('on', l.on); l.row.classList.toggle('out', l.out); l.box.checked = l.on; l.str.value = l.s * 100; l.when.textContent = l.out ? say(S.out, { y: Y }) : ''; } }
  for (const g of S.groups) if (g.tally) { const n = g.layers.filter((l) => l.on).length; g.tally.textContent = n ? `${n} on` : ''; }
  M.skin(st.ground); for (const b of $('grounds').children) b.setAttribute('aria-pressed', b.dataset.g === st.ground);
  $('when').classList.toggle('free', free); $('pick').disabled = free; $('pick').value = st.year; $('yr').textContent = st.year; $('follow').firstChild.checked = !free; $('say').textContent = free ? S.followOff : say(S.followOn, { y: st.year });
  M.size(true); const u = new URL(location); u.search = '?on=' + all.filter((l) => l.on).map((l) => l.id + (l.s < 1 ? ':' + Math.round(l.s * 100) : '')).join(',') + '&g=' + st.ground + (free ? '' : '&y=' + st.year); clearTimeout(draw.t); draw.t = setTimeout(() => history.replaceState(null, '', u), 250); }
// the ground follows the year too, until another one is picked
const groundOf = (y) => TX.bands.findLast((b) => b.from <= y).ground;
function start(p) { for (const l of all) { l.on = p.on.includes(l.id); l.s = 1; } st.ground = p.ground; st.follow = false; draw(); M.move(M.VIEWS[p.view], p.view); }
// the panel
$('name').textContent = S.title; $('intro').textContent = S.deck;
{ const P = $('sheet'), chips = (id, kids) => el('div', { className: 'chips', id }, ...kids);
  P.append(el('h2', { textContent: S.start }), chips('presets', [...S.presets.map((p) => el('button', { textContent: p.name, onclick: () => start(p) })), el('button', { textContent: S.clear, id: 'clear', onclick: () => { for (const l of all) l.on = false; draw(); } })]));
  P.append(el('h2', { textContent: S.ground }), chips('grounds', S.grounds.map(([g, t]) => { const b = el('button', { textContent: t, onclick: () => { st.ground = g; draw(); } }); b.dataset.g = g; return b; })));
  for (const g of S.groups) { g.tally = el('i'); const d = el('details', { open: !M.phone() }, el('summary', {}, el('b', { textContent: g.name }), g.tally));
    for (const l of g.layers) { l.box = el('input', { type: 'checkbox', onchange: () => { l.on = l.box.checked; draw(); } }); l.when = el('em'); l.str = el('input', { type: 'range', min: 10, max: 100, step: 5, value: 100, className: 'str', oninput: () => { l.s = l.str.value / 100; draw(); } }); l.str.setAttribute('aria-label', say(S.strength, { n: l.name })); if (l.labels) l.str.hidden = true;
      const sw = el('span', { className: 'sw' + (l.labels || (l.part && !M[l.part].material.isLineMaterial) ? ' dot' : '') }); l.row = el('div', { className: 'lay' }, el('label', {}, l.box, sw, el('span', { textContent: l.name }), l.when), ...(l.note ? [el('p', { textContent: l.note })] : []), l.str); l.row.style.setProperty('--k', l.k); l.row.dataset.id = l.id; d.append(l.row); }
    P.append(d); }
  P.append(el('details', {}, el('summary', {}, el('b', { textContent: S.more })), el('div', { id: 'credits' }, ...[...S.about, TX.data, TX.credit].map((t) => el('p', { textContent: t })))), el('a', { href: './', textContent: S.story })); P.hidden = false; }
$('follow').lastChild.textContent = S.follow; $('follow').firstChild.onchange = (e) => { st.follow = e.target.checked; if (st.follow) st.ground = groundOf(st.year); draw(); };
Object.assign($('pick'), { min: Y0, max: Y1 }); $('pick').oninput = (e) => { const was = groundOf(st.year); st.year = +e.target.value; if (st.ground === was) st.ground = groundOf(st.year); draw(); };
// upright on a phone the panel sits under the map. Otherwise it is beside it
const seat = () => { const up = M.phone(), home = document.querySelector(up ? 'footer' : 'header'); if ($('sheet').parentNode !== home) home.append($('sheet')); if (up !== ($('views').parentNode === $('sheet'))) up ? $('sheet').prepend($('views')) : home.after($('views')); };
seat(); addEventListener('resize', seat);
// a link remembers the layers, how strong each is, the ground, and the year
{ const on = Q.get('on'); if (on !== null) { for (const t of on.split(',')) { const [id, s] = t.split(':'); if (by[id]) { by[id].on = true; if (s) by[id].s = Math.max(.1, Math.min(1, s / 100 || 1)); } } if (S.grounds.some(([g]) => g === Q.get('g'))) st.ground = Q.get('g'); if (+Q.get('y')) { st.follow = true; st.year = Math.max(Y0, Math.min(Y1, Math.round(+Q.get('y')))); } draw(); M.move(M.VIEWS.county, 'county', true); } else { for (const l of all) l.on = S.presets[0].on.includes(l.id); st.ground = S.presets[0].ground; draw(); M.move(M.VIEWS.county, 'county', true); } }
window.__sandbox = true;
