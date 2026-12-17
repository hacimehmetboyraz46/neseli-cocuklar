import * as THREE from 'three';
import { makePamuk, makeFistik, hopAt, applyHop } from './characters.js';
import { lerp, smooth, easeInOut, range, clamp, cam, place, shake } from './anim.js';
import { EP } from './episode.js';
import { storyShots } from './oda.js';

// Neşeli Video Fabrikası: builds every shot from src/episode.js (written by arac/uret.py).
// EP = { duration, captions: [[t, text, end?]], fades, night, scenes: [{start, end, who, action, objects}] }
export const DURATION = EP.duration;
export const CAPTIONS = EP.captions;
export const FADES = EP.fades || [];

function rng(seed) { let s = seed; return () => (s = (s * 16807) % 2147483647) / 2147483647; }
const std = (c, r = 0.85, extra = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: r, ...extra });
function add(parent, geo, mat, pos, scl = [1, 1, 1], shadow = true) {
  const m = new THREE.Mesh(geo, mat); m.position.set(...pos); m.scale.set(...scl);
  m.castShadow = shadow; m.receiveShadow = true; parent.add(m); return m;
}

// ---------- world: sunny meadow, or the same meadow at night ----------
function world(makeStage, night) {
  const scene = makeStage(night ? { shadowSize: 4, sunDir: [3, 7, 4], sun: 0.9 } : { shadowSize: 4, sunDir: [-4, 7, 5], sun: 2.6 });
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => o.visible = false);
  if (night) {
    const u = scene.userData.sky.material.uniforms;
    u.top.value.set(0x0b1a4a); u.mid.value.set(0x1d3270); u.horizon.value.set(0x4a5a9c); u.floorC.value.set(0x26305a);
    scene.environmentIntensity = 0.45;
    scene.children.filter(o => o.isHemisphereLight).forEach(h => { h.color.set(0x9fb2ff); h.intensity = 0.55; });
  }
  const R = rng(7);
  add(scene, new THREE.CircleGeometry(40, 64), std(night ? 0x3f7a45 : 0x86cc5c, 0.95), [0, 0, 0]).rotation.x = -Math.PI / 2;
  const hill = std(night ? 0x356b3b : 0x6fbb4c, 0.95);
  for (const [x, z, r, sy] of [[-9, -16, 9, 0.35], [8, -20, 12, 0.3], [0, -26, 14, 0.28], [-18, -10, 8, 0.4], [17, -9, 8, 0.38]])
    add(scene, new THREE.SphereGeometry(r, 48, 24), hill, [x, -r * sy * 0.2, z], [1, sy, 1], false);
  const trunk = std(0x8a5a33), leaf = [std(0x4fa83b), std(0x5cb845), std(0x47993a)];
  for (const [x, z, s] of [[-3.2, -4.5, 1.1], [3.6, -5.5, 1.3], [-6, -8, 1.5], [6.5, -9.5, 1.4], [-1.2, -10, 1.2], [9, -6, 1.2], [-9, -5, 1.2]]) {
    add(scene, new THREE.CylinderGeometry(0.08 * s, 0.12 * s, 1.1 * s, 12), trunk, [x, 0.55 * s, z]);
    for (let i = 0; i < 3; i++) add(scene, new THREE.SphereGeometry(0.55 * s, 28, 20), leaf[i], [x + (i - 1) * 0.35 * s, 1.35 * s + (i === 1 ? 0.35 * s : 0), z + (R() - 0.5) * 0.3]);
  }
  const petals = [0xffe14d, 0xff7aa8, 0xffffff, 0xb48cff, 0xff9a3d].map(c => std(c, 0.6));
  const stem = std(0x3f8f2f);
  for (let i = 0; i < 70; i++) {
    const a = R() * Math.PI * 2, d = 1.4 + R() * 7;
    const x = Math.cos(a) * d, z = Math.sin(a) * d - 1.5;
    if (Math.abs(x) < 1.6 && z > -2 && z < 1.6) continue;
    add(scene, new THREE.CylinderGeometry(0.01, 0.01, 0.16, 6), stem, [x, 0.08, z], [1, 1, 1], false);
    add(scene, new THREE.SphereGeometry(0.06, 12, 8), petals[i % 5], [x, 0.17, z], [1, 0.55, 1]);
  }
  if (night) {
    const moon = add(scene, new THREE.SphereGeometry(1.6, 32, 20), new THREE.MeshBasicMaterial({ color: 0xfff6c8 }), [-7, 14, -38], [1, 1, 1], false);
    const starM = new THREE.MeshBasicMaterial({ color: 0xfff3b0 });
    for (let i = 0; i < 90; i++) add(scene, new THREE.SphereGeometry(0.07 + R() * 0.08, 8, 6), starM, [(R() - 0.5) * 70, 6 + R() * 22, -36 - R() * 6], [1, 1, 1], false);
    scene.userData.moon = moon;
  } else {
    const cl = std(0xffffff, 1, { emissive: 0xffffff, emissiveIntensity: 0.25 });
    for (const [x, y, z] of [[-8, 9, -30], [7, 11, -34], [0, 13, -40], [14, 8, -28]])
      for (let i = 0; i < 4; i++) add(scene, new THREE.SphereGeometry(1.4 + R(), 20, 14), cl, [x + i * 1.4, y + (i % 2) * 0.6, z], [1, 0.7, 1], false);
  }
  return scene;
}

// ---------- objects to show or count ----------
const COLORS = { kirmizi: 0xe63a3a, sari: 0xffd23a, mavi: 0x3a7de6, yesil: 0x46b04a, turuncu: 0xff8a2a, mor: 0x9a5ae0, pembe: 0xff7ab0, beyaz: 0xf5f5f5 };
function makeObject(kind, color) {
  const g = new THREE.Group();
  const c = COLORS[color] ?? color ?? null;
  if (kind === 'elma') {
    add(g, new THREE.SphereGeometry(0.16, 32, 24), std(c ?? 0xe63a3a, 0.45), [0, 0.16, 0], [1, 0.92, 1]);
    add(g, new THREE.CylinderGeometry(0.012, 0.015, 0.08, 8), std(0x6b4423), [0, 0.33, 0]);
    add(g, new THREE.SphereGeometry(0.05, 12, 8), std(0x4caf3a), [0.05, 0.33, 0], [1, 0.3, 0.55]);
  } else if (kind === 'cicek') {
    add(g, new THREE.CylinderGeometry(0.015, 0.015, 0.36, 8), std(0x3f8f2f), [0, 0.18, 0]);
    for (let i = 0; i < 6; i++) { const a = i / 6 * Math.PI * 2; add(g, new THREE.SphereGeometry(0.07, 16, 12), std(c ?? 0xffd23a, 0.6), [Math.cos(a) * 0.08, 0.4, Math.sin(a) * 0.08 + 0.02], [1, 1, 0.5]); }
    add(g, new THREE.SphereGeometry(0.05, 16, 12), std(0x8a5a2a), [0, 0.4, 0.05]);
  } else if (kind === 'yildiz') {
    const sh = new THREE.Shape();
    for (let i = 0; i < 10; i++) { const r = i % 2 ? 0.08 : 0.19, a = i / 10 * Math.PI * 2 + Math.PI / 2; i ? sh.lineTo(Math.cos(a) * r, Math.sin(a) * r) : sh.moveTo(Math.cos(a) * r, Math.sin(a) * r); }
    add(g, new THREE.ExtrudeGeometry(sh, { depth: 0.06, bevelEnabled: true, bevelThickness: 0.02, bevelSize: 0.02, bevelSegments: 3 }), std(c ?? 0xffd23a, 0.4, { emissive: c ?? 0xffd23a, emissiveIntensity: 0.35 }), [0, 0.3, 0]);
  } else if (kind === 'balon') {
    add(g, new THREE.SphereGeometry(0.17, 32, 24), std(c ?? 0xe63a3a, 0.3), [0, 0.75, 0], [0.9, 1.1, 0.9]);
    add(g, new THREE.CylinderGeometry(0.004, 0.004, 0.55, 6), std(0xffffff), [0, 0.3, 0]);
  } else { // top (ball)
    add(g, new THREE.SphereGeometry(0.17, 32, 24), std(c ?? 0x3a7de6, 0.4), [0, 0.17, 0]);
    add(g, new THREE.TorusGeometry(0.172, 0.025, 8, 40), std(0xffffff, 0.4), [0, 0.17, 0], [1, 1, 1], false).rotation.x = Math.PI / 2;
  }
  return g;
}
const backOut = t => { t = clamp(t); const c = 1.9; return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2; };

// ---------- one shot from a scene spec ----------
function buildScene(spec) {
  return ({ makeStage }) => {
    const scene = world(makeStage, EP.night);
    const who = spec.who || 'ikisi';
    const chars = [];
    if (who === 'pamuk' || who === 'ikisi') chars.push(makePamuk());
    if (who === 'fistik' || who === 'ikisi') chars.push(makeFistik());
    if (chars.length === 2) {
      chars[0].root.position.x = -0.42; chars[1].root.position.x = 0.42;
      chars[0].root.rotation.y = 0.18; chars[1].root.rotation.y = -0.18;
    }
    chars.forEach(c => scene.add(c.root));
    const objs = [];
    const o = spec.objects;
    if (o && o.count > 0) {
      const n = o.count, gap = 0.36, z = 0.85;
      for (let i = 0; i < n; i++) {
        const m = makeObject(o.kind, o.color); const k0 = n === 1 ? 1.15 : 0.75; m.scale.setScalar(k0); m.userData.k = k0;
        m.position.set((i - (n - 1) / 2) * gap, 0, z);
        scene.add(m); objs.push(m);
      }
    }
    const { start, end } = spec, len = end - start;
    const action = spec.action || 'dur';
    const hops = [];
    if (action === 'zipla') for (let t = start + 0.35; t < end - 0.3; t += 0.55) hops.push(t);
    if (action === 'hop') (spec.beats || []).forEach(b => hops.push(b - 0.2));
    const c = cam(34);
    const seed = start * 3.1;
    // when objects are shown, the camera pulls back and looks a little lower
    const wide = objs.length ? 0.6 : 0;
    const base = chars.length === 2 ? 4.9 : 3.9;
    return {
      scene, camera: c,
      update(lt, t) {
        chars.forEach((ch, i) => {
          const h = action === 'hop' ? hopAt(t, hops, 0.2, 0.22) : hopAt(t, hops, 0.42, 0.38);
          applyHop(ch, h, t + i * 0.7);
          if (action === 'salla' || action === 'esne') {
            const w = range(lt, 0.2, 0.5) * (1 - range(lt, len - 0.4, len));
            const arm = i === 0 && chars.length === 2 ? ch.lArm : (chars.length === 2 ? ch.rArm : ch.lArm);
            const sgn = arm === ch.lArm ? 1 : -1;
            if (action === 'salla') arm.rotation.z = lerp(arm.rotation.z, sgn * (2.6 + Math.sin(t * 9 + i) * 0.35), w);
            else { ch.head.rotation.x = -0.25 * w; ch.mouth.scale.set(1, 1 + 1.6 * w, 1); ch.lArm.rotation.z = lerp(ch.lArm.rotation.z, 2.2, w); ch.rArm.rotation.z = lerp(ch.rArm.rotation.z, -2.2, w); }
          }
          if (action === 'dur') ch.body.position.y = Math.abs(Math.sin(t * 2.2 + i)) * 0.02;
          ch.head.rotation.z = 0.06 * Math.sin(t * 2.5 + i);
        });
        objs.forEach((m, i) => {
          // objects pop in one by one across the first 70% of the shot (good for counting)
          const before = o.already || 0, fresh = objs.length - before;
          const at = i < before ? -1 : 0.15 + (fresh > 1 ? (len * 0.7) * (i - before) / fresh : 0);
          const k = backOut(range(lt, at, at + 0.35));
          m.scale.setScalar(Math.max(0.001, k * m.userData.k));
          m.rotation.y = 0.4 * Math.sin(t * 1.5 + i);
          if (o.kind === 'balon') m.position.y = 0.05 * Math.sin(t * 2 + i);
        });
        const s = shake(t, 0.5, seed);
        const z = lerp(base + wide, base + wide - 0.5, easeInOut(range(lt, 0, len)));
        place(c, [s[0] + 0.1 * Math.sin(seed), 0.85 + s[1] + wide * 0.15, z], [0, 0.65 - wide * 0.1, 0]);
        return { dof: { focus: z, aperture: 0.0014, maxblur: 0.008 }, bloom: EP.night ? 0.55 : 0.3 };
      },
    };
  };
}

// hikâye bölümleri (oda, diyalog, araba) oda.js'te; diğerleri çayırda
export const SHOTS = EP.tur === 'hikaye' ? storyShots(EP) : EP.scenes.map(s => ({ start: s.start, end: s.end, build: buildScene(s) }));
