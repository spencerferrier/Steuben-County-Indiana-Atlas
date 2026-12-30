// The county in 1909 as one 3D landscape. Units are meters. x is east, z is south, y is up.
import * as T from './vendor/three.min.js';
T.ColorManagement.enabled = false;
export const EX = 2; // hills are drawn twice as tall as life
const D = Math.PI / 180, clamp = (v, a, b) => Math.min(Math.max(v, a), b);
export const rand = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const LIT = `uniform vec3 uSun,uL,uA,uFog;uniform float uFar;vec3 fog(vec3 c,float d){return mix(c,uFog,1.-exp(-pow(d/uFar,1.6)));}vec3 lit(vec3 c,vec3 n){return c*(uL*max(dot(n,uSun),0.)+uA*(.8+.2*n.y));}`;

/** Joins simple shapes into one mesh. Each part is [geometry, x, y, z, sx, sy, sz, color, turn, axis]. */
export function shape(parts) {
  const P = [], N = [], C = [], I = [], c = new T.Color(), m = new T.Matrix4(), q = new T.Quaternion(), ax = { x: new T.Vector3(1, 0, 0), y: new T.Vector3(0, 1, 0), z: new T.Vector3(0, 0, 1) }; let o = 0;
  for (const [g, x, y, z, sx, sy, sz, col, turn = 0, axis = 'y'] of parts) {
    const k = (g.index ? g.clone() : g.clone()).applyMatrix4(m.compose(new T.Vector3(x, y, z), q.setFromAxisAngle(ax[axis], turn), new T.Vector3(sx, sy, sz))), n = k.attributes.position.count; c.set(col);
    P.push(...k.attributes.position.array); N.push(...k.attributes.normal.array); for (let i = 0; i < n; i++) C.push(c.r, c.g, c.b);
    if (k.index) for (const i of k.index.array) I.push(i + o); else for (let i = 0; i < n; i++) I.push(i + o); o += n;
  }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(N, 3)); g.setAttribute('color', new T.Float32BufferAttribute(C, 3)); g.setIndex(I); return g;
}
const stem = new T.CylinderGeometry(.5, .5, 1, 5, 1, true);
export const box = new T.BoxGeometry(1, 1, 1), cyl = new T.CylinderGeometry(.5, .5, 1, 14), cone = new T.CylinderGeometry(.5, .3, 1, 12), ball = new T.IcosahedronGeometry(.5, 0);
export const gable = (() => { const v = [[-.5, 0, -.5], [.5, 0, -.5], [0, 1, -.5], [-.5, 0, .5], [.5, 0, .5], [0, 1, .5]], f = [[0, 2, 1], [3, 4, 5], [0, 3, 5], [0, 5, 2], [1, 2, 5], [1, 5, 4]], p = []; for (const t of f) for (const i of t) p.push(...v[i]); const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.computeVertexNormals(); return g; })();

export class World {
  constructor(canvas, data, ground, trip) {
    this.canvas = canvas; this.d = data; this.trip = trip; const gl = this.gl = new T.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' }); gl.outputColorSpace = T.LinearSRGBColorSpace;
    this.scene = new T.Scene(); this.cam = new T.PerspectiveCamera(50, 1, 2, 60000);
    // The sun at nine in the morning here on November 8 stands about 20 degrees up in the southeast.
    const al = 21 * D, az = 139 * D; this.u = { uSun: { value: new T.Vector3(Math.sin(az) * Math.cos(al), Math.sin(al), -Math.cos(az) * Math.cos(al)) }, uL: { value: new T.Vector3(.98, .90, .77) }, uA: { value: new T.Vector3(.63, .65, .69) }, uFog: { value: new T.Vector3(.89, .87, .81) }, uTop: { value: new T.Vector3(.55, .68, .75) }, uFar: { value: 9000 }, uPx: { value: 1 } };
    this.frame = data.frame; const m = data.dem; this.nx = m.nx; this.nz = m.nz; this.z = Float32Array.from(m.dm, v => v / 10 + m.min); this.base = m.min;
    const [cx, cz] = data.valleyCross.at; this.X = { x: cx, z: cz, c: Math.cos(data.valleyCross.dir), s: Math.sin(data.valleyCross.dir) };
    this.mat = this.#solid(); this.leaf = this.#solid(); this.leaf.uniforms = { ...this.u, uClip: { value: 0 } }; this.leaf.fragmentShader = this.leaf.fragmentShader.replace('void main(){', 'uniform float uClip;void main(){if(vZ<uClip)discard;'); this.#sky(); this.#terrain(ground); this.#lines(); this.#things(); this.resize(); addEventListener('resize', () => this.resize());
  }
  /** Drawn height of the ground at a map point. */
  y(x, z) {
    const f = this.frame, u = clamp((x - f.x0) / f.w * (this.nx - 1), 0, this.nx - 1.001), v = clamp((z - f.z0) / f.d * (this.nz - 1), 0, this.nz - 1.001), i = u | 0, j = v | 0, a = u - i, b = v - j, k = j * this.nx + i, h = this.z;
    return ((h[k] * (1 - a) + h[k + 1] * a) * (1 - b) + (h[k + this.nx] * (1 - a) + h[k + this.nx + 1] * a) * b - this.base) * EX;
  }
  /** Drawn height of the rails at s meters. */
  rail(s) { return (this.trip.high(s) - this.base) * EX + 1.5; }
  #solid() {
    return new T.ShaderMaterial({ uniforms: this.u, side: T.DoubleSide, vertexShader: `attribute vec3 color;varying vec3 vC,vN;varying float vZ;void main(){vec4 p=vec4(position,1.);vec3 n=normal;vC=color;
      #ifdef USE_INSTANCING
      p=instanceMatrix*p;n=mat3(instanceMatrix)*n;
      #endif
      #ifdef USE_INSTANCING_COLOR
      vC*=instanceColor;
      #endif
      vN=normalize(mat3(modelMatrix)*n);vec4 v=viewMatrix*modelMatrix*p;vZ=-v.z;gl_Position=projectionMatrix*v;}`, fragmentShader: `varying vec3 vC,vN;varying float vZ;${LIT}void main(){vec3 n=normalize(vN);if(!gl_FrontFacing)n=-n;gl_FragColor=vec4(fog(lit(vC,n),vZ),1.);}` });
  }
  #sky() {
    this.inv = { value: new T.Matrix4() }; const m = new T.ShaderMaterial({ uniforms: { ...this.u, uInv: this.inv }, depthWrite: false, depthTest: false, vertexShader: `varying vec3 vD;uniform mat4 uInv;void main(){vec4 w=uInv*vec4(position.xy,1.,1.);vD=w.xyz/w.w-cameraPosition;gl_Position=vec4(position.xy,1.,1.);}`,
      fragmentShader: `varying vec3 vD;uniform vec3 uFog,uTop,uSun;float h(vec2 p){return fract(sin(dot(p,vec2(12.99,78.23)))*43758.5453);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1.,0.)),f.x),mix(h(i+vec2(0.,1.)),h(i+1.),f.x),f.y);}
      void main(){vec3 d=normalize(vD);float e=max(d.y,0.);vec3 c=mix(uFog,uTop,1.-exp(-e*3.6));vec2 q=d.xz/(e+.12)*1.3;float k=n(q)*.5+n(q*2.1)*.28+n(q*4.3)*.16;c=mix(c,vec3(.97,.95,.90),smoothstep(.48,.78,k)*smoothstep(.02,.2,e)*.6);float s=max(dot(d,uSun),0.);c+=vec3(1.,.86,.62)*(pow(s,700.)*.9+pow(s,14.)*.13);gl_FragColor=vec4(c,1.);}` });
    const q = new T.Mesh(new T.PlaneGeometry(2, 2), m); q.frustumCulled = false; q.renderOrder = -10; this.scene.add(q);
  }
  #terrain(im) {
    const { nx, nz, frame: f } = this, A = 40000, xs = [-A], zs = [-A]; for (let i = 0; i < nx; i++) xs.push(f.x0 + f.w * i / (nx - 1)); for (let j = 0; j < nz; j++) zs.push(f.z0 + f.d * j / (nz - 1)); xs.push(A); zs.push(A);
    const w = xs.length, h = zs.length, P = new Float32Array(w * h * 3), N = new Float32Array(w * h * 3), I = new Uint32Array((w - 1) * (h - 1) * 6); let k = 0;
    for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const q = (j * w + i) * 3, x = xs[i], z = zs[j], e = 64; P[q] = x; P[q + 1] = this.y(x, z); P[q + 2] = z; const a = this.y(x - e, z) - this.y(x + e, z), b = this.y(x, z - e) - this.y(x, z + e), l = Math.hypot(a, 2 * e, b); N[q] = a / l; N[q + 1] = 2 * e / l; N[q + 2] = b / l; }
    for (let j = 0; j < h - 1; j++) for (let i = 0; i < w - 1; i++) { const a = j * w + i; I[k++] = a; I[k++] = a + w; I[k++] = a + 1; I[k++] = a + 1; I[k++] = a + w; I[k++] = a + w + 1; }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(P, 3)); g.setAttribute('normal', new T.BufferAttribute(N, 3)); g.setIndex(new T.BufferAttribute(I, 1));
    const t = new T.Texture(im); t.flipY = false; t.anisotropy = 8; t.minFilter = T.LinearMipmapLinearFilter; t.needsUpdate = true;
    const X = this.X, m = new T.ShaderMaterial({ uniforms: { ...this.u, uG: { value: t }, uF: { value: new T.Vector4(f.x0, f.z0, f.w, f.d) }, uX: { value: new T.Vector4(X.x, X.z, X.c, X.s) } },
      vertexShader: `varying vec2 vP;varying vec3 vN;varying float vZ;void main(){vP=position.xz;vN=normal;vec4 v=viewMatrix*vec4(position,1.);vZ=-v.z;gl_Position=projectionMatrix*v;}`,
      fragmentShader: `varying vec2 vP;varying vec3 vN;varying float vZ;uniform sampler2D uG;uniform vec4 uF,uX;${LIT}
      float h2(vec2 p){p=fract(p*vec2(123.34,345.45));p+=dot(p,p+34.35);return fract(p.x*p.y);}float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1.,0.)),f.x),mix(h2(i+vec2(0.,1.)),h2(i+1.),f.x),f.y);}
      void main(){vec2 r=vP-uX.xy;float al=dot(r,uX.zw),ac=dot(r,vec2(-uX.w,uX.z));if(abs(al)<120.&&abs(ac)<4.2)discard; // the cut for the Valley Line
      vec2 uv=(vP-uF.xy)/uF.zw;vec2 e=abs(uv-.5);float inn=step(max(e.x,e.y),.5);vec3 t=mix(vec3(.93,.90,.81),texture2D(uG,uv).rgb,inn);float wet=smoothstep(.02,.10,t.b-t.r);
      vec2 q=vP+vec2(ns(vP*.004)-.5,ns(vP*.004+9.)-.5)*46.,c1=vec2(402.,268.),id=floor(q/c1);float k=h2(id),sub=step(.5,h2(id+17.));vec2 c2=mix(c1,c1*vec2(.5,1.),sub);id=floor(q/c2);k=h2(id*1.37+3.);vec2 b=abs(fract(q/c2)-.5)*c2;float edge=smoothstep(5.,1.,min(c2.x*.5-b.x,c2.y*.5-b.y));
      vec3 fd=k<.26?vec3(.82,.74,.56):k<.48?vec3(.73,.65,.50):k<.62?vec3(.57,.49,.41):k<.76?vec3(.62,.66,.47):vec3(.71,.69,.54);float near=exp(-vZ/900.),row=sin((sub>.5?vP.x:vP.y)*2.4)*exp(-vZ/70.);
      fd*=.92+.16*ns(vP*.05)+.10*(ns(vP*.6)-.5)*exp(-vZ/160.);fd*=1.+.035*row*step(k,.62);fd=mix(fd,fd*.72,edge*.7);
      float lu=dot(t,vec3(.3,.5,.2));vec3 gr=mix(fd,vec3(.60,.60,.44),.30)*lu*1.12;vec3 col=mix(t,mix(t*fd*1.24,gr,smoothstep(.12,.8,near)),(.50+.42*near)*(1.-wet));col=mix(col,vec3(.42,.55,.60)+.05*(ns(vP*vec2(.02,.09))-.5),wet*.75);
      vec3 n=normalize(mix(vN,vec3(0.,1.,0.),wet));vec3 o=lit(col,n)*1.06;gl_FragColor=vec4(fog(o,vZ),1.);}` });
    const q = new T.Mesh(g, m); q.frustumCulled = false; this.scene.add(q);
  }
  /** A band that lies on the ground. pts is a flat list. yf gives heights. o is {w, min, near, far, rails}. */
  band(pts, yf, o) {
    const P = [], S = [], A = [], I = [], n = pts.length / 2; let s = 0;
    for (let i = 0; i < n; i++) { const a = Math.max(0, i - 1), b = Math.min(n - 1, i + 1), dx = pts[b * 2] - pts[a * 2], dz = pts[b * 2 + 1] - pts[a * 2 + 1], l = Math.hypot(dx, dz) || 1, x = pts[i * 2], z = pts[i * 2 + 1], y = yf(x, z, i); if (i) s += Math.hypot(x - pts[i * 2 - 2], z - pts[i * 2 - 1]); for (const k of [-1, 1]) { P.push(x, y, z); S.push(-dz / l * k, dx / l * k); A.push(k, s); } if (i) { const q = i * 2; I.push(q - 2, q - 1, q, q, q - 1, q + 1); } }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('aS', new T.Float32BufferAttribute(S, 2)); g.setAttribute('aA', new T.Float32BufferAttribute(A, 2)); g.setIndex(I);
    const c = v => new T.Vector3(...new T.Color(v).toArray()), m = new T.ShaderMaterial({ uniforms: { ...this.u, uW: { value: o.w }, uMin: { value: o.min }, uN: { value: c(o.near) }, uC: { value: c(o.far ?? o.near) }, uR: { value: o.rails ? 1 : 0 } }, side: T.DoubleSide, transparent: true, depthWrite: false,
      vertexShader: `attribute vec2 aS,aA;uniform float uW,uMin,uPx;varying vec2 vA;varying float vZ,vH;void main(){float d=length(cameraPosition-position);float h=max(uW*.5,uMin*d*uPx);vH=h;vA=vec2(aA.x*h,aA.y);vec3 p=position;p.xz+=aS*h;p.y+=(h-uW*.5)*.35;vec4 v=viewMatrix*vec4(p,1.);vZ=-v.z;gl_Position=projectionMatrix*v;gl_Position.z-=.00002*gl_Position.w;}`,
      fragmentShader: `varying vec2 vA;varying float vZ,vH;uniform vec3 uN,uC;uniform float uR;${LIT}void main(){float far=smoothstep(140.,520.,vZ);vec3 c=lit(uN,vec3(0.,1.,0.));if(uR>.5){float x=abs(vA.x),tie=step(fract(vA.y/.62),.42)*step(x,1.3),fd=exp(-vZ/60.);c=mix(c,lit(vec3(.30,.24,.19),vec3(0.,1.,0.)),tie*fd*.85);float w=.05+vZ*.0006;c=mix(c,vec3(.36,.33,.31),smoothstep(w+.04,w,abs(x-.75))*(1.-far));}c=mix(c,uC,far);float a=1.-smoothstep(.86,1.,abs(vA.x)/vH)*far*.8;gl_FragColor=vec4(fog(c,vZ*.55),a);}` });
    const q = new T.Mesh(g, m); q.frustumCulled = false; q.renderOrder = o.order ?? 1; this.scene.add(q); return q;
  }
  dense(p, step = 30) { const o = []; for (let i = 0; i < p.length - 2; i += 2) { const n = Math.max(1, Math.ceil(Math.hypot(p[i + 2] - p[i], p[i + 3] - p[i + 1]) / step)); for (let k = 0; k < n; k++) o.push(p[i] + (p[i + 2] - p[i]) * k / n, p[i + 1] + (p[i + 3] - p[i + 1]) * k / n); } o.push(p.at(-2), p.at(-1)); return o; }
  /** How far the cut under the bridge drops the ground at a map point. */
  cut(x, z) { const X = this.X, a = Math.abs((x - X.x) * X.c + (z - X.z) * X.s), k = clamp((a - 26) / 92, 0, 1); return 7.4 * (1 - k * k * (3 - 2 * k)); }
  #lines() {
    const d = this.d, up = h => (x, z) => this.y(x, z) + h, X = this.X;
    for (const r of d.roads) this.band(this.dense(r, 34), up(.5), { w: 7, min: .55, near: 0xb79f78, far: 0xb29a72 });
    for (const w of d.wabash) this.band(this.dense(w), up(1), { w: 4, min: 1, near: 0x84796a, far: 0x4b4238, rails: true, order: 2 });
    for (const e of d.electric) this.band(this.dense(e), up(.7), { w: 3, min: .9, near: 0x84796a, far: 0xc9772d, rails: true, order: 2 });
    for (const e of d.streetcar) this.band(this.dense(e, 20), up(.7), { w: 3, min: .9, near: 0x84796a, far: 0x1f5f78, rails: true, order: 2 });
    const sgn = Math.sign(X.c) || 1, p = [], q = []; for (let a = -118; a <= 118; a += 8) p.push(X.x + X.c * a * sgn, X.z + X.s * a * sgn);
    for (const v of d.valley) { const c = []; for (let i = 0; i < v.length; i += 2) if (Math.hypot(v[i] - X.x, v[i + 1] - X.z) > 118) c.push(v[i], v[i + 1]); if (c.length > 3) { if (Math.hypot(c.at(-2) - p[0], c.at(-1) - p[1]) < 200) c.push(p[0], p[1]); this.band(this.dense(c), up(.9), { w: 4, min: 1.2, near: 0x84796a, far: 0x1f5f78, rails: true, order: 2 }); } }
    const low = (x, z) => this.y(x, z) - this.cut(x, z); this.band(p, (x, z) => low(x, z) + .5, { w: 4, min: .9, near: 0x84796a, far: 0x1f5f78, rails: true, order: 2 });
    // the cut's floor and sides
    const P = [], N = [], C = [], I = [], nx = -X.s, nz = X.c; for (let i = 0, a = -124; a <= 124; a += 8, i++) { const x = X.x + X.c * a, z = X.z + X.s * a; for (const [o, h, c, n] of [[-4.6, 0, [.62, .60, .44], [nx, .4, nz]], [-3.2, 1, [.50, .45, .34], [nx, .4, nz]], [3.2, 1, [.50, .45, .34], [-nx, .4, -nz]], [4.6, 0, [.62, .60, .44], [-nx, .4, -nz]]]) { const u = x + nx * o, v = z + nz * o; P.push(u, h ? low(x, z) : this.y(u, v) + .15, v); C.push(...c); N.push(...n); } if (i) for (let k = 0; k < 3; k++) { const b = i * 4 + k; I.push(b - 4, b - 3, b, b, b - 3, b + 1); } }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(N, 3)); g.setAttribute('color', new T.Float32BufferAttribute(C, 3)); g.setIndex(I); const m = new T.Mesh(g, this.mat); m.frustumCulled = false; this.scene.add(m); this.low = low;
    // the main line: a low bank with a gap for the bridge, then the track
    const t = this.trip, BP = [], BC = [], BN = [], BI = []; let last = false, b = 0;
    const xs = this.near(X.x, X.z), at = []; for (let s = 0; s <= t.len; s += Math.abs(s - xs) < 60 ? 3 : 25) at.push(s);
    for (const s of at) { const [x, z] = t.at(s), h = t.heading(s), y = this.rail(s), gap = Math.hypot(x - X.x, z - X.z) < 11.5, sx = Math.cos(h), sz = -Math.sin(h); if (gap) { last = false; continue; } for (const [o, dy, c] of [[-7, -2.6, [.66, .62, .44]], [-2.4, 0, [.52, .48, .42]], [2.4, 0, [.52, .48, .42]], [7, -2.6, [.66, .62, .44]]]) { BP.push(x + sx * o, y + dy, z + sz * o); BC.push(...c); BN.push(Math.sign(o) * sx * (dy ? .4 : 0), 1, Math.sign(o) * sz * (dy ? .4 : 0)); } if (last) for (let k = 0; k < 3; k++) BI.push(b - 4 + k, b + k, b - 3 + k, b + k, b + 1 + k, b - 3 + k); b += 4; last = true; }
    const bg = new T.BufferGeometry(); bg.setAttribute('position', new T.Float32BufferAttribute(BP, 3)); bg.setAttribute('normal', new T.Float32BufferAttribute(BN, 3)); bg.setAttribute('color', new T.Float32BufferAttribute(BC, 3)); bg.setIndex(BI); const bm = new T.Mesh(bg, this.mat); bm.frustumCulled = false; this.scene.add(bm);
    this.band(t.r, (x, z, i) => this.rail(i * t.step) + .12, { w: 4.4, min: 2, near: 0x857a6c, far: 0xa23b2a, rails: true, order: 3 });
    // the bridge: iron plate girders on stone, near enough to life to be recognized
    const s = this.near(X.x, X.z), h = t.heading(s), y = this.rail(s), br = new T.Mesh(shape([[box, -2.5, .1, 0, .35, 1.9, 30, 0x3d3a36], [box, 2.5, .1, 0, .35, 1.9, 30, 0x3d3a36], [box, 0, -.35, 0, 5, .35, 30, 0x4a453f], [box, 0, -4.6, 12.5, 9, 8.4, 3, 0xa79c88], [box, 0, -4.6, -12.5, 9, 8.4, 3, 0xa79c88]]), this.mat); const [bx, bz] = t.at(s); br.position.set(bx, y, bz); br.rotation.y = h; this.scene.add(br); this.bridgeAt = s;
  }
  /** Distance along the line of the point nearest to a map point. */
  near(x, z) { const t = this.trip; let b = 1e9, s = 0; for (let i = 0; i < t.n; i++) { const d = Math.hypot(t.r[i * 2] - x, t.r[i * 2 + 1] - z); if (d < b) { b = d; s = i * t.step; } } return s; }
  many(geo, list, colors, mat = this.mat) { const m = new T.InstancedMesh(geo, mat, list.length), M = new T.Matrix4(), q = new T.Quaternion(), Y = new T.Vector3(0, 1, 0), c = new T.Color(); list.forEach(([x, y, z, a, sx, sy, sz], i) => { m.setMatrixAt(i, M.compose(new T.Vector3(x, y, z), q.setFromAxisAngle(Y, a), new T.Vector3(sx, sy, sz))); if (colors) m.setColorAt(i, c.set(colors(i))); }); m.frustumCulled = false; this.scene.add(m); return m; }
  #things() {
    const d = this.d, t = this.trip, pick = a => i => a[rand(i * 3.1) * a.length | 0];
    const house = shape([[box, 0, .5, 0, 1, 1, 1, 0xffffff], [gable, 0, 1, 0, 1.16, .62, 1.1, 0x8b8076], [box, .18, 1.5, .1, .1, .5, .1, 0x9a5b45], [box, -.505, .55, .2, .01, .3, .12, 0x4d5558], [box, .505, .55, .2, .01, .3, .12, 0x4d5558], [box, -.505, .55, -.2, .01, .3, .12, 0x4d5558], [box, .505, .55, -.2, .01, .3, .12, 0x4d5558], [box, 0, .4, .505, .16, .6, .01, 0x5b4b3e]]), F = [], B = [];
    for (let i = 0; i < d.farms.length; i += 2) { const x = d.farms[i], z = d.farms[i + 1], r = Math.floor(rand(i) * 4), a = r * Math.PI / 2, k = .85 + .4 * rand(i + 5); F.push([x, this.y(x, z) - .3, z, a, 8 * k, 6 * k, 10 * k]); const bx = x + (rand(i + 1) > .5 ? 34 : -34), bz = z + 24 * (rand(i + 2) - .5); if (this.clear(bx, bz, 30)) B.push([bx, this.y(bx, bz) - .3, bz, a + (rand(i + 3) > .5 ? Math.PI / 2 : 0), 12, 7.5, 20]); }
    this.many(house, F, pick([0xf1ebdd, 0xf1ebdd, 0xe8dcc0, 0xd9cdb4, 0xb8795f])); const barn = shape([[box, 0, .5, 0, 1, 1, 1, 0xffffff], [gable, 0, 1, 0, 1.12, .8, 1.06, 0x8a8076], [box, 0, .38, .505, .4, .7, .01, 0x4b3a30]]); this.many(barn, B, pick([0x97402f, 0x8a3b2c, 0xa09077, 0xa24a35]));
    this.many(house, d.town.map(([x, z, l, w, a], i) => [x, this.y(x, z) - .3, z, a * D, clamp(w, 6, 16), 5.5 + 3 * rand(i), clamp(l, 7, 22)]), pick([0xf1ebdd, 0xe8dcc0, 0xc9b592, 0xb06a50, 0xdad6c8, 0xa85f49]));
    const far = shape([[stem, 0, .2, 0, .06, .4, .06, 0x6b5c50], [ball, 0, .62, 0, .62, .72, .62, 0xffffff], [ball, .16, .5, .1, .46, .46, .46, 0xe6e6e6]]);
    const near = shape([[stem, 0, .25, 0, .05, .5, .05, 0x5f5146], [stem, .07, .52, .02, .025, .4, .025, 0x5f5146, -.4, 'z'], [stem, -.07, .5, -.02, .025, .4, .025, 0x5f5146, .45, 'z'], ...[[0, .8, 0, .36, .38], [.2, .66, .08, .34, .3], [-.2, .64, .04, .34, .32], [.04, .62, -.2, .36, .3], [-.05, .6, .21, .34, .28], [.13, .84, -.1, .24, .24], [-.12, .82, .1, .26, .24]].map(([x, y, z, w, h], i) => [ball, x, y, z, w, h, w, [0xffffff, 0xededed, 0xf6f6f6, 0xe2e2e2][i % 4], i * 1.3])]);
    const pine = shape([[stem, 0, .1, 0, .06, .2, .06, 0x5f5146], [cone, 0, .35, 0, .5, .4, .5, 0xffffff], [cone, 0, .6, 0, .38, .36, .38, 0xf2f2f2], [cone, 0, .84, 0, .22, .32, .22, 0xffffff]]), K = [[], [], []];
    for (let i = 0; i < d.trees.length; i += 2) { const x = d.trees[i], z = d.trees[i + 1], h = 8 + 10 * rand(i), close = !this.clear(x, z, 330); K[rand(i + 7) > .95 ? 2 : close ? 1 : 0].push([x, this.y(x, z) - .3, z, rand(i + 1) * 6.3, h * .85, h, h * .85]); }
    const fall = pick([0x9b8d7c, 0xa39481, 0x8f8171, 0x8d7f70, 0xa07c5c, 0xa88e66, 0x988a76]); this.many(far, K[0], fall, this.leaf); this.groves = []; const G = Array.from({ length: Math.ceil(t.len / 1500) }, () => []); for (const p of K[1]) G[Math.min(G.length - 1, this.near(p[0], p[2]) / 1500 | 0)].push(p); G.forEach((g, i) => g.length && this.groves.push({ s: (i + .5) * 1500, hi: this.many(near, g, fall, this.leaf), lo: this.many(far, g, fall, this.leaf) })); this.many(pine, K[2], pick([0x5b6b52, 0x54654e]), this.leaf); // November: mostly bare, some oak leaves
    const fence = []; for (const o of [-15, 15]) { let p = null; for (let s = 0; s < t.len; s += 6) { const [x, z] = t.at(s), h = t.heading(s), u = x + Math.cos(h) * o, v = z - Math.sin(h) * o; if (Math.hypot(u - this.X.x, v - this.X.z) < 40 || t.stops.some(q => Math.abs(q.s - 30 - s) < 60)) { p = null; continue; } const y = this.y(u, v); fence.push(u, y - .2, v, u, y + 1.35, v); if (p) for (const k of [.5, .9, 1.25]) fence.push(p[0], p[1] + k, p[2], u, y + k, v); p = [u, y, v]; } }
    const fg = new T.BufferGeometry(); fg.setAttribute('position', new T.Float32BufferAttribute(fence, 3)); this.fence = new T.LineSegments(fg, new T.LineBasicMaterial({ color: 0x6d6154, transparent: true, opacity: .6 })); this.fence.frustumCulled = false; this.scene.add(this.fence);
    // telegraph poles and wires on the west side
    const O = [], L = [], pole = shape([[cyl, 0, 3.9, 0, .22, 8.4, .22, 0x6a5a49], [box, 0, 7.5, 0, 2.2, .14, .14, 0x6a5a49], [box, 0, 6.9, 0, 2.2, .14, .14, 0x6a5a49]]); let pv = null;
    for (let s = 20; s < t.len - 20; s += 50) { const [x, z] = t.at(s), h = t.heading(s), sx = Math.cos(h), sz = -Math.sin(h), px = x - sx * 10, pz = z - sz * 10; if (Math.hypot(x - this.X.x, z - this.X.z) < 16) continue; const y = this.rail(s) - 1.6; O.push([px, y, pz, h, 1, 1, 1]); const w = [[-1, 7.6], [1, 7.6], [-1, 7], [1, 7]].map(([o, k]) => [px + sx * o, y + k, pz + sz * o]); if (pv) w.forEach((b, i) => { const a = pv[i], m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - .5, (a[2] + b[2]) / 2]; L.push(...a, ...m, ...m, ...b); }); pv = w; }
    this.many(pole, O); const lg = new T.BufferGeometry(); lg.setAttribute('position', new T.Float32BufferAttribute(L, 3)); this.wires = new T.LineSegments(lg, new T.LineBasicMaterial({ color: 0x5a5148, transparent: true, opacity: .55 })); this.wires.frustumCulled = false; this.scene.add(this.wires);
    // depots, on the town's side of the track. Their real sites and shapes are still to be found.
    const depot = shape([[box, 0, .2, 0, 8, .5, 34, 0xa5937a], [box, 1.2, 2.3, 0, 5, 4, 17, 0xc4a565], [box, 1.2, 1.1, 0, 5.08, 1.5, 17.08, 0x7a4a34], [gable, 1.2, 4.2, 0, 8.4, 2.6, 21, 0x5b534c], [box, -1.34, 2.4, 3, .06, 1.7, 1.2, 0x3f484a], [box, -1.34, 2.4, -3, .06, 1.7, 1.2, 0x3f484a], [box, -1.34, 2, 0, .06, 2.7, 1.3, 0x4d3a2d]]);
    this.depots = t.stops.map((q, i) => { const s = q.s - 30, h = t.heading(s), side = q.depotSide === 'left' ? 1 : -1, [x, z] = t.at(s), m = new T.Mesh(depot, this.mat); m.position.set(x + Math.cos(h) * 6.6 * side, this.rail(s) - .5, z - Math.sin(h) * 6.6 * side); m.rotation.y = h + (side < 0 ? Math.PI : 0); this.scene.add(m); return m; });
    const ice = shape([[box, 0, .5, 0, 1, 1, 1, 0xd8cdb6], [gable, 0, 1, 0, 1.06, .5, 1.04, 0x7b7167], [box, .505, .5, 0, .01, .8, .08, 0x8c7b62]]), ps = t.stops[3].s; this.many(ice, [0, 1, 2, 3].map(i => { const s = ps + 150 + i * 46, [x, z] = t.at(s), h = t.heading(s), o = 34; return [x - Math.cos(h) * o, this.rail(s) - 1.8, z + Math.sin(h) * o, h, 30, 13, 36]; }));
    // the Valley Line's depot, just west of the crossing
    const X = this.X, w = -Math.sign(X.c) * 150, vx = X.x + X.c * w - X.s * 10, vz = X.z + X.s * w + X.c * 10, vd = new T.Mesh(depot, this.mat); vd.position.set(vx, this.y(vx, vz), vz); vd.rotation.y = Math.atan2(X.c, X.s); vd.scale.set(.8, .9, .55); this.scene.add(vd); this.valleyDepot = [vx, vz];
  }
  clear(x, z, m) { const t = this.trip; for (let i = 0; i < t.n; i += 1) if (Math.abs(t.r[i * 2] - x) < m && Math.abs(t.r[i * 2 + 1] - z) < m) return false; return true; }
  resize() { const w = this.canvas.clientWidth || innerWidth, h = this.canvas.clientHeight || innerHeight; this.w = w; this.h = h; this.gl.setPixelRatio(Math.min(devicePixelRatio || 1, this.sharp ?? 2)); this.gl.setSize(w, h, false); this.cam.aspect = w / h; }
  /** Full trees only close to the train, simple ones elsewhere. */
  detail(s, on) { for (const g of this.groves) { g.hi.visible = on && Math.abs(g.s - s) < 2000; g.lo.visible = !g.hi.visible; } }
  /** pos and look are [x, y, z]. shift moves the picture up by that many pixels, to clear the panel. */
  render(pos, look, fov, shift, near, far) {
    const c = this.cam; c.fov = fov; c.near = near; c.far = 70000; if (shift) c.setViewOffset(this.w, this.h, 0, shift, this.w, this.h); else c.clearViewOffset(); c.position.set(...pos); c.up.set(0, 1, 0); c.lookAt(...look); c.updateProjectionMatrix(); c.updateMatrixWorld();
    this.inv.value.multiplyMatrices(c.matrixWorld, c.projectionMatrixInverse); this.u.uFar.value = far; this.u.uPx.value = Math.tan(fov * D / 2) / this.h; this.wires.visible = this.fence.visible = far < 12000; this.gl.render(this.scene, c);
  }
  project(x, y, z) { const p = new T.Vector3(x, y, z).project(this.cam); return p.z > 1 || p.z < -1 ? null : [(p.x + 1) / 2 * this.w, (1 - p.y) / 2 * this.h]; }
}
