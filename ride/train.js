// The train and the street car, built from simple shapes. The real engine and cars of train 456 are still to be found.
import * as T from './vendor/three.min.js';
import { shape, box, cyl, cone } from './world.js';
const H = Math.PI / 2, wheels = (list, r, w = 1.6) => list.flatMap(z => [[cyl, -w / 2, r, z, r * 2, .16, r * 2, 0x2b2825, H, 'z'], [cyl, w / 2, r, z, r * 2, .16, r * 2, 0x2b2825, H, 'z']]);
const engine = shape([[cyl, 0, 2.55, 1.2, 1.7, 8.2, 1.7, 0x23262a, H, 'x'], [cyl, 0, 2.55, 5.4, 1.8, .5, 1.8, 0x34383d, H, 'x'], [cone, 0, 4.15, 4.7, 1, 1.7, 1, 0x23262a], [cyl, 0, 3.7, 1.9, .8, .9, .8, 0x23262a], [cyl, 0, 3.6, -.5, .9, .8, .9, 0x3b3f44], [box, 0, 3, -3.6, 2.9, 2.3, 2.4, 0x23262a], [box, 0, 4.25, -3.6, 3.2, .2, 2.9, 0x3a3532], [box, 0, 3.5, -3.6, 2.94, .9, 1.3, 0x6d7a7b], [box, 0, 1.35, 1, 2.3, .4, 9.6, 0x1c1e21], [box, 0, .75, 6.2, 2.4, .9, .9, 0x3b3f44, .5, 'x'], [cyl, 0, 4.1, 5.6, .5, .5, .5, 0xc9a24b, H, 'x'], ...wheels([2.4, 0, -2.4], .85), ...wheels([4, 5.2], .42)]);
const tender = shape([[box, 0, 2.1, 0, 2.7, 1.7, 6.6, 0x23262a], [box, 0, 3, .8, 2.2, .5, 4, 0x17181a], ...wheels([-2.2, -1.2, 1.2, 2.2], .42)]);
const car = (n, doors) => shape([[box, 0, 2.35, 0, 2.95, 2.3, 18.4, 0x4a5a45], [box, 0, 3.68, 0, 3.1, .36, 18.8, 0x4a453e], [box, 0, 4.02, 0, 1.7, .42, 17.4, 0x57514a], [box, 0, 1.12, 0, 2.5, .3, 18.8, 0x25221f], ...Array.from({ length: n }, (_, i) => [box, 0, 2.72, (i - (n - 1) / 2) * (15.6 / n), 3, .95, .62, 0x77837f]), ...doors.map(z => [box, 0, 2.3, z, 3.02, 2, 1.7, 0x2c382b]), ...wheels([-7, -5.4, 5.4, 7], .45)]);
const street = shape([[box, 0, 2, 0, 2.5, 2.2, 10.5, 0x33513f], [box, 0, 3.2, 0, 2.6, .3, 10.8, 0xd8cfb8], [box, 0, 2.5, 0, 2.54, .9, 9, 0x9fb0ae], [box, 0, .95, 0, 2.2, .3, 10.4, 0x25221f], ...wheels([-3.4, 3.4], .42)]);
export class Train {
  constructor(world) {
    this.w = world; const mail = car(4, [-5, 4.6]), coach = car(13, []); this.list = [[engine, 0], [tender, 9.6], [mail, 23], [coach, 42.4], [coach, 61.8]].map(([g, o]) => { const m = new T.Mesh(g, world.mat); m.frustumCulled = false; m.matrixAutoUpdate = false; world.scene.add(m); return { m, o }; });
    this.street = new T.Mesh(street, world.mat); world.scene.add(this.street);
    const n = this.n = 90, g = this.pg = new T.BufferGeometry(); this.pp = new Float32Array(n * 3).fill(-9999); this.pa = new Float32Array(n * 2); g.setAttribute('position', new T.BufferAttribute(this.pp, 3)); g.setAttribute('aA', new T.BufferAttribute(this.pa, 2)); this.i = 0; this.t = 0;
    this.res = { value: 800 }; this.smoke = new T.Points(g, new T.ShaderMaterial({ uniforms: { ...world.u, uRes: this.res }, transparent: true, depthWrite: false, vertexShader: `attribute vec2 aA;varying float vA;uniform float uRes;void main(){vA=aA.x;vec4 v=viewMatrix*vec4(position,1.);gl_Position=projectionMatrix*v;gl_PointSize=min(aA.y*uRes/-v.z,uRes*.3);}`, fragmentShader: `varying float vA;void main(){float d=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(vec3(.93,.92,.90)-.16*gl_PointCoord.y,(1.-smoothstep(.05,1.,d))*vA);}` })); this.smoke.frustumCulled = false; this.smoke.renderOrder = 8; world.scene.add(this.smoke);
  }
  /** k enlarges the train so it still reads from high above. hide is the car the viewer sits in. */
  place(s, k, dt, moving, hide) {
    const w = this.w, t = w.trip, X = new T.Vector3(), Y = new T.Vector3(), Z = new T.Vector3();
    this.list.forEach(({ m, o }, i) => { const f = s - o * k, a = t.at(f + 6 * k), b = t.at(f - 6 * k), ya = w.rail(f + 6 * k), yb = w.rail(f - 6 * k); Z.set(a[0] - b[0], ya - yb, a[1] - b[1]).normalize(); X.set(Z.z, 0, -Z.x).normalize(); Y.crossVectors(Z, X); m.matrix.makeBasis(X.multiplyScalar(k), Y.multiplyScalar(k), Z.multiplyScalar(k)).setPosition((a[0] + b[0]) / 2, (ya + yb) / 2 + .2, (a[1] + b[1]) / 2); m.matrixWorldNeedsUpdate = true; m.visible = i !== hide && f > 0; });
    this.t += dt; for (let i = 0; i < this.n; i++) { this.pa[i * 2] *= Math.exp(-dt * .75); this.pa[i * 2 + 1] += dt * 3.4 * k; this.pp[i * 3 + 1] += dt * 2.6 * k; this.pp[i * 3] += dt * 1.2 * k; }
    if (this.t > (moving ? .06 : .3)) { this.t = 0; const i = this.i++ % this.n, p = t.at(s + 4.7 * k); this.pp.set([p[0], w.rail(s) + 5.4 * k, p[1]], i * 3); this.pa[i * 2] = moving ? .6 : .3; this.pa[i * 2 + 1] = 1.7 * k; } this.pg.attributes.position.needsUpdate = this.pg.attributes.aA.needsUpdate = true;
  }
  /** The street car goes back and forth under the bridge. c runs 0 to 1 and round again. */
  car(c, k) { const w = this.w, X = w.X, a = 104 * Math.cos(c * Math.PI * 2), x = X.x + X.c * a, z = X.z + X.s * a; this.street.position.set(x, w.low(x, z) + .6, z); this.street.rotation.y = Math.atan2(X.c, X.s); this.street.scale.setScalar(k); }
}
