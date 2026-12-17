import * as THREE from 'three';

// Pamuk (white baby rabbit, red neckerchief) and Fıstık (orange squirrel, green backpack).
// Each returns { root, body, head, lArm, rArm, tail, ... } so shots can hop, squash and wave them.

const std = (color, rough = 0.75, extra = {}) => new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: 0, ...extra });
function mesh(geo, mat, pos = [0, 0, 0], scl = [1, 1, 1], rot = [0, 0, 0]) {
  const m = new THREE.Mesh(geo, mat);
  m.position.set(...pos); m.scale.set(...scl); m.rotation.set(...rot);
  m.castShadow = true; m.receiveShadow = true;
  return m;
}
const S = (r, w = 40, h = 28) => new THREE.SphereGeometry(r, w, h);

function eyes(head, { x = 0.11, y = 0.03, z = 0.245, r = 0.07 } = {}) {
  const black = std(0x15131a, 0.18);
  const white = new THREE.MeshBasicMaterial({ color: 0xffffff });
  const out = [];
  for (const s of [-1, 1]) {
    const g = new THREE.Group();
    g.position.set(s * x, y, z);
    g.add(mesh(S(r), black, [0, 0, 0], [0.85, 1.05, 0.55]));
    g.add(mesh(S(r * 0.32, 16, 12), white, [-0.022, 0.03, r * 0.4]));
    g.add(mesh(S(r * 0.14, 12, 8), white, [0.02, -0.02, r * 0.45]));
    head.add(g); out.push(g);
  }
  return out;
}
function cheeks(head, color, { x = 0.17, y = -0.06, z = 0.2 } = {}) {
  const m = new THREE.MeshStandardMaterial({ color, roughness: 0.9, transparent: true, opacity: 0.55 });
  for (const s of [-1, 1]) head.add(mesh(S(0.05, 20, 14), m, [s * x, y, z], [1, 0.6, 0.35], [0, s * 0.5, 0]));
}
function smile(head, { y = -0.075, z = 0.262, w = 0.05 } = {}) {
  const g = new THREE.TorusGeometry(w, 0.012, 8, 24, Math.PI);
  const m = mesh(g, std(0x4a2228, 0.5), [0, y, z], [1, 0.8, 1], [0, 0, Math.PI]);
  head.add(m); return m;
}
function arm(color, side, len = 0.2, r = 0.065) {
  const pivot = new THREE.Group();
  const a = mesh(new THREE.CapsuleGeometry(r, len, 8, 16), std(color), [0, -len / 2 - 0.02, 0]);
  pivot.add(a);
  pivot.rotation.z = side * 0.35;
  return pivot;
}

export function makePamuk() {
  const fur = std(0xfbf8f3, 0.9), pink = std(0xf6a8b8, 0.8), red = std(0xd92b2b, 0.65);
  const root = new THREE.Group();
  const body = new THREE.Group(); root.add(body);          // squash/stretch pivot at the feet
  body.add(mesh(S(0.3), fur, [0, 0.36, 0], [1, 1.08, 0.95]));
  body.add(mesh(S(0.2), std(0xfff3ea, 0.9), [0, 0.33, 0.13], [1, 1.1, 0.7]));
  // feet
  for (const s of [-1, 1]) body.add(mesh(S(0.1), fur, [s * 0.14, 0.06, 0.1], [0.9, 0.5, 1.5]));
  // tail puff
  const tail = mesh(S(0.1), fur, [0, 0.25, -0.28]); body.add(tail);
  // neckerchief: a ring and a triangle at the front
  body.add(mesh(new THREE.TorusGeometry(0.17, 0.035, 12, 40), red, [0, 0.62, 0], [1, 1, 0.9], [Math.PI / 2, 0, 0]));
  body.add(mesh(new THREE.ConeGeometry(0.11, 0.17, 3), red, [0, 0.56, 0.255], [1, 1, 0.35], [Math.PI, 0, 0]));
  // arms
  const lArm = arm(0xfbf8f3, 1), rArm = arm(0xfbf8f3, -1);
  lArm.position.set(0.25, 0.52, 0.02); rArm.position.set(-0.25, 0.52, 0.02);
  body.add(lArm, rArm);
  // head
  const head = new THREE.Group(); head.position.set(0, 0.88, 0); body.add(head);
  head.add(mesh(S(0.29), fur, [0, 0, 0], [1.05, 0.95, 0.95]));
  head.add(mesh(S(0.12), std(0xfff3ea, 0.9), [0, -0.08, 0.2], [1.2, 0.8, 0.7]));
  head.add(mesh(S(0.035, 16, 12), pink, [0, -0.02, 0.29], [1.3, 1, 1]));
  const ears = [];
  for (const s of [-1, 1]) {
    const e = new THREE.Group(); e.position.set(s * 0.11, 0.2, -0.02); e.rotation.z = -s * 0.18;
    e.add(mesh(new THREE.CapsuleGeometry(0.075, 0.32, 8, 20), fur, [0, 0.22, 0], [1, 1, 0.55]));
    e.add(mesh(new THREE.CapsuleGeometry(0.045, 0.26, 8, 16), pink, [0, 0.22, 0.03], [1, 1, 0.3]));
    head.add(e); ears.push(e);
  }
  const eye = eyes(head); cheeks(head, 0xff8aa0); const mouth = smile(head);
  return { root, body, head, lArm, rArm, tail, ears, eye, mouth, height: 1.4 };
}

export function makeFistik() {
  const fur = std(0xe2782c, 0.85), cream = std(0xf7dcb4, 0.9), dark = std(0xb85a1c, 0.85);
  const green = std(0x3f9a3a, 0.6), greenD = std(0x2c7529, 0.6);
  const root = new THREE.Group();
  const body = new THREE.Group(); root.add(body);
  body.add(mesh(S(0.27), fur, [0, 0.34, 0], [1, 1.1, 0.95]));
  body.add(mesh(S(0.18), cream, [0, 0.32, 0.12], [1, 1.15, 0.7]));
  for (const s of [-1, 1]) body.add(mesh(S(0.09), dark, [s * 0.13, 0.05, 0.1], [0.9, 0.5, 1.5]));
  // big bushy tail: a chain of puffs curling up behind
  const tail = new THREE.Group(); tail.position.set(0, 0.2, -0.22); body.add(tail);
  const pts = [[0, 0, 0, 0.13], [0, 0.12, -0.18, 0.16], [0, 0.28, -0.32, 0.18], [0, 0.47, -0.4, 0.19], [0, 0.64, -0.42, 0.18], [0, 0.77, -0.38, 0.15], [0, 0.84, -0.3, 0.11]];
  pts.forEach(([x, y, z, r], i) => tail.add(mesh(S(r, 28, 20), i >= 5 ? cream : fur, [x, y, z], [0.85, 1, 1])));
  // backpack with straps
  const pack = new THREE.Group(); pack.position.set(0, 0.42, -0.2); body.add(pack);
  pack.add(mesh(new THREE.BoxGeometry(0.34, 0.32, 0.14, 4, 4, 4), green, [0, 0, -0.04]));
  pack.add(mesh(new THREE.BoxGeometry(0.26, 0.12, 0.06), greenD, [0, -0.06, -0.13]));
  for (const s of [-1, 1]) body.add(mesh(new THREE.TorusGeometry(0.12, 0.022, 8, 24), greenD, [s * 0.15, 0.52, -0.02], [1, 1.25, 1], [0, Math.PI / 2, 0]));
  const lArm = arm(0xe2782c, 1, 0.17, 0.058), rArm = arm(0xe2782c, -1, 0.17, 0.058);
  lArm.position.set(0.23, 0.5, 0.03); rArm.position.set(-0.23, 0.5, 0.03);
  body.add(lArm, rArm);
  const head = new THREE.Group(); head.position.set(0, 0.83, 0); body.add(head);
  head.add(mesh(S(0.26), fur, [0, 0, 0], [1.08, 0.95, 0.95]));
  head.add(mesh(S(0.13), cream, [0, -0.08, 0.17], [1.25, 0.8, 0.7]));
  head.add(mesh(S(0.035, 16, 12), std(0x3a2016, 0.4), [0, -0.03, 0.27], [1.3, 1, 1]));
  const ears = [];
  for (const s of [-1, 1]) {
    const e = new THREE.Group(); e.position.set(s * 0.15, 0.18, 0); e.rotation.z = -s * 0.35;
    e.add(mesh(new THREE.ConeGeometry(0.075, 0.18, 20), fur, [0, 0.07, 0], [1, 1, 0.6]));
    e.add(mesh(new THREE.ConeGeometry(0.04, 0.1, 16), cream, [0, 0.05, 0.02], [1, 1, 0.4]));
    head.add(e); ears.push(e);
  }
  const eye = eyes(head, { x: 0.1, y: 0.03, z: 0.215, r: 0.065 }); cheeks(head, 0xff7a6a, { x: 0.16, y: -0.06, z: 0.18 });
  const mouth = smile(head, { y: -0.085, z: 0.235, w: 0.045 });
  return { root, body, head, lArm, rArm, tail, ears, eye, mouth, height: 1.3 };
}

// one hop: takeoff at t0, lands at t0 + dur. Returns height and squash for time t.
export function hopAt(t, takeoffs, dur = 0.42, H = 0.35) {
  let y = 0, sq = 0, air = false;
  for (const t0 of takeoffs) {
    const p = (t - t0) / dur;
    if (p >= 0 && p <= 1) { y = Math.max(y, H * 4 * p * (1 - p)); air = true; sq = Math.min(sq, -0.12 * Math.sin(Math.PI * p)); }
    const pre = (t0 - t) / 0.12;                // crouch before takeoff
    if (pre > 0 && pre < 1) sq = Math.max(sq, 0.12 * Math.sin(Math.PI * (1 - pre)));
    const post = (t - t0 - dur) / 0.16;          // squash after landing
    if (post > 0 && post < 1) sq = Math.max(sq, 0.16 * Math.sin(Math.PI * post));
  }
  return { y, sq, air };
}
// apply a hop result to a character (squash keeps volume)
export function applyHop(c, h, t) {
  c.body.position.y = h.y;
  const sy = 1 - h.sq, sxz = 1 / Math.sqrt(Math.max(0.5, sy));
  c.body.scale.set(sxz, sy, sxz);
  const k = h.air ? 1 : 0;
  c.lArm.rotation.z = 0.35 + k * 1.1; c.rArm.rotation.z = -0.35 - k * 1.1;
  if (c.ears.length) c.ears.forEach((e, i) => { e.rotation.x = -0.25 * k + 0.08 * h.sq * 4; });
  c.tail.rotation.x = 0.25 * k - 0.5 * h.sq;
  // blink now and then
  const b = (t % 2.7) < 0.1 ? 0.15 : 1;
  c.eye.forEach(e => e.scale.y = b);
}
