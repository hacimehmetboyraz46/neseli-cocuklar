import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { makePamuk, makeFistik, hopAt, applyHop } from './characters.js';
import { lerp, easeInOut, range, clamp, cam, place, shake } from './anim.js';

// Hikâye bölümleri: Pamuk ile Fıstık'ın odası, oyuncak araba, diyalog (ağız hareketi) ve kesmeli kamera.
// Sahne tanımı (arac/uret.py yazar): {start, end, kim, yer, kamera, araba, eylem:{pamuk|fistik|ikisi: ...}, konusma:[a,b]}

const std = (c, r = 0.8, extra = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: r, ...extra });
function add(parent, geo, mat, pos, scl = [1, 1, 1], rot = [0, 0, 0], shadow = true) {
  const m = new THREE.Mesh(geo, mat); m.position.set(...pos); m.scale.set(...scl); m.rotation.set(...rot);
  m.castShadow = shadow; m.receiveShadow = true; parent.add(m); return m;
}
const RB = (w, h, d, r = 0.04) => new RoundedBoxGeometry(w, h, d, 4, r);

// ---------- oda ----------
const BOX = [-1.9, 0, -0.8], SHELF = [2.1, 0, -1.75], SOFA = [0.1, 0, -2.05];
function room(makeStage, opts = {}) {
  const scene = makeStage({ shadowSize: 4.5, sunDir: [-2, 7, 6], sun: 2.2 });
  scene.children.filter(o => o.material && o.material.isShadowMaterial).forEach(o => o.visible = false);
  scene.environmentIntensity = 0.8;
  // zemin: tahta parke
  const wood = std(0xd9a46a, 0.7);
  add(scene, new THREE.PlaneGeometry(10, 10), wood, [0, 0, 0], [1, 1, 1], [-Math.PI / 2, 0, 0], false);
  const seam = std(0xc48f58, 0.7);
  for (let i = -12; i <= 12; i++) add(scene, new THREE.BoxGeometry(0.012, 0.002, 10), seam, [i * 0.38, 0.001, 0], [1, 1, 1], [0, 0, 0], false);
  // duvarlar
  const wall = std(0x9fd4f2, 0.95), wallS = std(0x8cc6ea, 0.95), skirt = std(0xffffff, 0.6);
  add(scene, new THREE.PlaneGeometry(10, 5), wall, [0, 2.5, -2.75], [1, 1, 1], [0, 0, 0], false);
  add(scene, new THREE.PlaneGeometry(10, 5), wallS, [-3.5, 2.5, 2], [1, 1, 1], [0, Math.PI / 2, 0], false);
  add(scene, new THREE.PlaneGeometry(10, 5), wallS, [3.5, 2.5, 2], [1, 1, 1], [0, -Math.PI / 2, 0], false);
  add(scene, new THREE.BoxGeometry(10, 0.14, 0.04), skirt, [0, 0.07, -2.73], [1, 1, 1], [0, 0, 0], false);
  // pencere: gökyüzü ve bulut
  add(scene, RB(1.3, 1.1, 0.08, 0.03), std(0xffffff, 0.5), [1.75, 2.0, -2.72]);
  add(scene, new THREE.PlaneGeometry(1.12, 0.92), new THREE.MeshBasicMaterial({ color: 0x8fd0ff }), [1.75, 2.0, -2.67], [1, 1, 1], [0, 0, 0], false);
  for (let i = 0; i < 3; i++) add(scene, new THREE.SphereGeometry(0.12, 16, 12), new THREE.MeshBasicMaterial({ color: 0xffffff }), [1.55 + i * 0.14, 2.12 + (i % 2) * 0.05, -2.66], [1, 0.6, 0.2], [0, 0, 0], false);
  add(scene, new THREE.BoxGeometry(1.12, 0.04, 0.05), std(0xffffff, 0.5), [1.75, 2.0, -2.66]);
  add(scene, new THREE.BoxGeometry(0.04, 0.92, 0.05), std(0xffffff, 0.5), [1.75, 2.0, -2.66]);
  // duvarda güneş resmi
  add(scene, RB(0.7, 0.7, 0.05, 0.02), std(0xffd23a, 0.6), [-1.0, 1.9, -2.72]);
  add(scene, new THREE.PlaneGeometry(0.58, 0.58), std(0xfff7e0, 0.9), [-1.0, 1.9, -2.69], [1, 1, 1], [0, 0, 0], false);
  add(scene, new THREE.CircleGeometry(0.13, 32), std(0xffb020, 0.6), [-1.0, 1.92, -2.68], [1, 1, 1], [0, 0, 0], false);
  // halı
  add(scene, new THREE.CylinderGeometry(1.5, 1.5, 0.02, 64), std(0xff9fb5, 0.95), [0, 0.01, 0.3], [1, 1, 0.75]);
  add(scene, new THREE.CylinderGeometry(1.1, 1.1, 0.022, 64), std(0xffd86b, 0.95), [0, 0.012, 0.3], [1, 1, 0.75]);
  // koltuk (altı boş: araba buraya kaçar)
  const sofa = new THREE.Group(); sofa.position.set(...SOFA); scene.add(sofa);
  const blue = std(0x4f86e8, 0.9), blueD = std(0x3d6fcc, 0.9);
  add(sofa, RB(2.0, 0.28, 0.85, 0.08), blue, [0, 0.42, 0]);
  add(sofa, RB(2.0, 0.6, 0.25, 0.1), blueD, [0, 0.82, -0.32]);
  for (const s of [-1, 1]) add(sofa, RB(0.25, 0.45, 0.85, 0.1), blueD, [s * 1.0, 0.6, 0]);
  for (const s of [-0.45, 0.45]) add(sofa, RB(0.85, 0.14, 0.7, 0.06), std(0x6b9cf0, 0.9), [s, 0.6, 0.04]);
  for (const [x, z] of [[-0.9, -0.35], [0.9, -0.35], [-0.9, 0.35], [0.9, 0.35]]) add(sofa, new THREE.CylinderGeometry(0.04, 0.03, 0.28, 12), std(0x7a4a2a), [x, 0.14, z]);
  // oyuncak kutusu (içinde toplar)
  const box = new THREE.Group(); box.position.set(...BOX); box.rotation.y = 0.35; scene.add(box);
  add(box, RB(0.8, 0.5, 0.55, 0.04), std(0xff9a2e, 0.7), [0, 0.25, 0]);
  add(box, RB(0.82, 0.06, 0.57, 0.03), std(0xe2781c, 0.7), [0, 0.62, -0.3], [1, 1, 1], [-1.1, 0, 0]);
  add(box, new THREE.BoxGeometry(0.4, 0.12, 0.01), std(0xffffff, 0.6), [0, 0.28, 0.28]);
  [[0xe63a3a, -0.2, 0.05], [0x3a7de6, 0.05, -0.08], [0x46b04a, 0.22, 0.08], [0xffd23a, 0.0, 0.12]].forEach(([c, x, z]) => add(box, new THREE.SphereGeometry(0.11, 24, 16), std(c, 0.4), [x, 0.5, z]));
  // kitaplık
  const shelf = new THREE.Group(); shelf.position.set(...SHELF); shelf.rotation.y = -0.35; scene.add(shelf);
  const white = std(0xffffff, 0.6);
  add(shelf, new THREE.BoxGeometry(1.0, 1.5, 0.05), white, [0, 0.75, -0.17]);
  for (const s of [-1, 1]) add(shelf, new THREE.BoxGeometry(0.05, 1.5, 0.36), white, [s * 0.5, 0.75, 0]);
  const books = [0xe63a3a, 0x3a7de6, 0x46b04a, 0xffd23a, 0x9a5ae0, 0xff7ab0, 0xff8a2a];
  for (const y of [0.02, 0.5, 0.98]) {
    add(shelf, new THREE.BoxGeometry(1.0, 0.04, 0.36), white, [0, y, 0]);
    let x = -0.42;
    for (let i = 0; x < 0.4; i++) { const w = 0.07 + (i % 3) * 0.02, h = 0.28 + ((i * 7) % 5) * 0.03; add(shelf, new THREE.BoxGeometry(w, h, 0.26), std(books[(i + y * 10) % books.length | 0], 0.7), [x + w / 2, y + 0.02 + h / 2, 0.02]); x += w + 0.01; }
  }
  add(shelf, new THREE.BoxGeometry(1.0, 0.04, 0.36), white, [0, 1.48, 0]);
  // yerde küpler (küp hikâyesinde buildStory kendisi koyar)
  if (!opts.kup) [[0xe63a3a, -1.0, 1.2, 0.3], [0x46b04a, -0.78, 1.32, -0.2], [0x3a7de6, -0.9, 1.15, 0.6]].forEach(([c, x, z, r], i) => add(scene, RB(0.16, 0.16, 0.16, 0.025), std(c, 0.5), [x, 0.08 + (i === 2 ? 0.16 : 0), z], [1, 1, 1], [0, r, 0]));
  // tavan lambası ışığı (sıcak)
  const warm = new THREE.PointLight(0xffd9a0, 6, 9, 1.6); warm.position.set(0, 3.2, 0.5); scene.add(warm);
  return scene;
}

// ---------- oyuncak araba ----------
function makeCar() {
  const g = new THREE.Group(), body = new THREE.Group(); g.add(body);
  const red = std(0xe8352c, 0.35, { metalness: 0.1 });
  add(body, RB(0.46, 0.13, 0.26, 0.05), red, [0, 0.1, 0]);
  add(body, RB(0.24, 0.12, 0.22, 0.05), red, [-0.03, 0.2, 0]);
  const glass = std(0x9fd8ff, 0.15, { metalness: 0.2 });
  add(body, new THREE.BoxGeometry(0.2, 0.08, 0.225), glass, [-0.03, 0.205, 0]);
  add(body, new THREE.SphereGeometry(0.025, 12, 8), std(0xfff3a0, 0.3, { emissive: 0xfff3a0, emissiveIntensity: 0.6 }), [0.23, 0.11, 0.08]);
  add(body, new THREE.SphereGeometry(0.025, 12, 8), std(0xfff3a0, 0.3, { emissive: 0xfff3a0, emissiveIntensity: 0.6 }), [0.23, 0.11, -0.08]);
  const wheels = [];
  for (const [x, z] of [[-0.14, 0.13], [0.14, 0.13], [-0.14, -0.13], [0.14, -0.13]]) {
    const w = new THREE.Group(); w.position.set(x, 0.06, z); g.add(w);
    add(w, new THREE.CylinderGeometry(0.06, 0.06, 0.05, 24), std(0x22222a, 0.6), [0, 0, 0], [1, 1, 1], [Math.PI / 2, 0, 0]);
    add(w, new THREE.CylinderGeometry(0.028, 0.028, 0.052, 16), std(0xd0d4da, 0.3, { metalness: 0.6 }), [0, 0, 0], [1, 1, 1], [Math.PI / 2, 0, 0]);
    wheels.push(w);
  }
  return { root: g, body, wheels };
}

// ---------- yerler: karakterlerin durduğu noktalar ----------
const ST = {
  orta: { p: [-0.48, 0, 0.3], f: [0.48, 0, 0.3], car: [0, 0, 0.95], look: null },
  kutu: { p: [-2.55, 0, -0.15], f: [-1.25, 0, -0.05], car: null, look: BOX },
  raf: { p: [1.5, 0, -0.75], f: [2.6, 0, -0.55], car: null, look: SHELF },
  koltuk: { p: [-0.5, 0, -0.85], f: [0.6, 0, -0.95], car: null, look: [0.35, 0, -1.9] },
};
const UNDER = [0.45, 0, -2.0];  // arabanın saklandığı yer: koltuğun altı

function mouthTrack(name) {
  const m = EP_().mouth; if (!m || !m[name]) return () => 0;
  const a = m[name], fps = m.fps;
  return t => { const i = (t - m.off) * fps, k = Math.floor(i); if (k < 0 || k >= a.length - 1) return 0; return lerp(a[k], a[k + 1], i - k); };
}
let _EP = null; const EP_ = () => _EP;

export function storyShots(EP) {
  _EP = EP;
  return EP.scenes.map(s => ({ start: s.start, end: s.end, build: buildStory(s) }));
}

function buildStory(spec) {
  return ({ makeStage }) => {
    const scene = room(makeStage, { kup: !!spec.kup });
    const yer = ST[spec.yer] || ST.orta;
    const P = makePamuk(), F = makeFistik();
    const chars = { pamuk: P, fistik: F };
    P.root.position.set(...yer.p); F.root.position.set(...yer.f);
    scene.add(P.root, F.root);
    // ağız: konuşurken açılan koyu ağız içi
    // ağız, burun-ağız çıkıntısının yüzeyine oturur (eski gülüş çizgisi çıkıntının içinde kalıyordu)
    for (const [ch, y, z] of [[P, -0.122, 0.272], [F, -0.128, 0.247]]) {
      ch.mouth.visible = false;
      const g = new THREE.Group(); g.position.set(0, y, z); g.rotation.x = 0.45; ch.head.add(g);
      const lip = std(0x4a2228, 0.5);
      ch.smile = add(g, new THREE.TorusGeometry(0.032, 0.008, 8, 24, Math.PI), lip, [0, 0.012, 0], [1, 0.75, 1], [0, 0, Math.PI]);
      ch.open = add(g, new THREE.SphereGeometry(0.04, 20, 14), std(0x6b1f2e, 0.6), [0, 0, 0], [1, 0.05, 0.3]);
      add(ch.open, new THREE.SphereGeometry(0.02, 12, 8), std(0xff7d8f, 0.7), [0, -0.012, 0.004], [1.2, 0.6, 0.8]);
    }
    const car = makeCar(); scene.add(car.root); car.root.visible = spec.araba !== 'gizli';
    // küpler: daginik (yerde), topla (tek tek uçup kutuya girer), toplu (kutuda)
    const KUP = [[0xe63a3a, -0.6, 1.25], [0x46b04a, 0.55, 1.15], [0x3a7de6, -0.22, 1.55], [0xffd23a, 0.3, 1.6], [0x9a5ae0, 0.75, 0.75], [0xff8a2a, -0.78, 0.8]];
    const kupler = spec.kup ? KUP.map(([c, x, z], i) => {
      const m = add(scene, RB(0.17, 0.17, 0.17, 0.028), std(c, 0.5), [x, 0.085, z], [1, 1, 1], [0, i * 0.7, 0]);
      const a = 0.35 + 0.6 * i;  // kutunun içindeki yeri (kutu döndürülmüş)
      m.userData = { from: [x, 0.085, z], to: [BOX[0] - 0.22 + (i % 3) * 0.2 + 0.06 * Math.sin(a), 0.42 + Math.floor(i / 3) * 0.08, BOX[2] - 0.06 + Math.floor(i / 3) * 0.12], r0: i * 0.7 };
      return m;
    }) : [];
    const mt = { pamuk: mouthTrack('pamuk'), fistik: mouthTrack('fistik') };
    const eylem = spec.eylem || {};
    const ey = n => eylem[n] || eylem.ikisi || 'dur';
    const { start, end } = spec, len = end - start;
    const hops = {};
    for (const n of ['pamuk', 'fistik']) {
      const e = ey(n), h = [];
      if (e === 'zipla' || e === 'sevin') for (let t = start + (n === 'fistik' ? 0.45 : 0.25); t < end - 0.3; t += 0.6) h.push(t);
      hops[n] = h;
    }
    const center = [(yer.p[0] + yer.f[0]) / 2, 0, (yer.p[2] + yer.f[2]) / 2];
    const speaker = chars[spec.kim];
    const kam = spec.kamera === 'yakin' && speaker ? 'yakin' : 'genis';
    const c = cam(34), seed = start * 2.3;
    const carPos = (lt) => {
      const a = spec.araba;
      if (a === 'oyna') return { p: [yer.car[0] + 0.38 * Math.sin(lt * 1.6), 0, yer.car[2]], dir: Math.cos(lt * 1.6) >= 0 ? 0 : Math.PI, spin: lt * 14 };
      if (a === 'kac') {
        const k = easeInOut(range(lt, 0.4, len - 0.2));
        const p = [lerp(yer.car[0], UNDER[0], k), 0, lerp(yer.car[2], UNDER[2], k)];
        return { p, dir: Math.atan2(-(UNDER[2] - yer.car[2]), UNDER[0] - yer.car[0]), spin: k * 40 };
      }
      if (a === 'bul') {
        const k = easeInOut(range(lt, 0.3, 1.6)), to = [0.15, 0, -1.25];
        return { p: [lerp(UNDER[0], to[0], k), 0, lerp(UNDER[2], to[2], k)], dir: Math.atan2(-(to[2] - UNDER[2]), to[0] - UNDER[0]), spin: k * 12 };
      }
      if (a === 'elde') return { p: [0, 0, 0.8], dir: 0.4 * Math.sin(lt), spin: 0 };
      return { p: UNDER, dir: 0, spin: 0 };  // yok: koltuğun altında, görünmez
    };
    return {
      scene, camera: c,
      update(lt, t) {
        const cp = carPos(lt);
        car.root.position.set(...cp.p); car.root.rotation.y = cp.dir;
        kupler.forEach((m, i) => {
          const u = m.userData;
          let k = spec.kup === 'toplu' ? 1 : 0;
          if (spec.kup === 'topla') { const span = (len - 1.2) / kupler.length; k = easeInOut(range(lt, 0.3 + i * span, 0.3 + i * span + 0.8)); }
          m.position.set(lerp(u.from[0], u.to[0], k), lerp(u.from[1], u.to[1], k) + Math.sin(Math.PI * k) * 0.7, lerp(u.from[2], u.to[2], k));
          m.rotation.set(Math.PI * 2 * k, u.r0 + Math.PI * k, 0);
        });
        car.wheels.forEach(w => w.rotation.z = -cp.spin);
        car.body.position.y = 0.006 * Math.sin(t * 30) * (spec.araba === 'oyna' || spec.araba === 'kac' ? 1 : 0);
        for (const n of ['pamuk', 'fistik']) {
          const ch = chars[n], e = ey(n), other = chars[n === 'pamuk' ? 'fistik' : 'pamuk'];
          applyHop(ch, hopAt(t, hops[n], 0.42, 0.3), t + (n === 'fistik' ? 0.9 : 0));
          // yön: konuşana ya da bakılan yere dön, yoksa hafif kameraya
          let face = n === 'pamuk' ? 0.25 : -0.25;
          const target = e === 'egil' && yer.look ? yer.look : (speaker && speaker !== ch ? other.root.position.toArray() : null);
          if (target) { const dx = target[0] - ch.root.position.x, dz = target[2] - ch.root.position.z; face = Math.atan2(dx, dz) * (e === 'egil' ? 1 : 0.45); }
          ch.root.rotation.y = face;
          ch.body.rotation.x = 0; ch.head.rotation.set(0, 0, 0.05 * Math.sin(t * 2.3 + (n === 'fistik' ? 1 : 0)));
          const w = range(lt, 0.1, 0.4) * (1 - range(lt, len - 0.3, len));
          if (e === 'dur') ch.body.position.y = Math.abs(Math.sin(t * 2.2 + (n === 'fistik' ? 1 : 0))) * 0.015;
          if (e === 'salla') { const arm = n === 'pamuk' ? ch.lArm : ch.rArm, sg = n === 'pamuk' ? 1 : -1; arm.rotation.z = lerp(arm.rotation.z, sg * (2.6 + Math.sin(t * 9) * 0.35), w); }
          if (e === 'sevin') { ch.lArm.rotation.z = lerp(ch.lArm.rotation.z, 2.5, w); ch.rArm.rotation.z = lerp(ch.rArm.rotation.z, -2.5, w); }
          if (e === 'uzgun') { ch.head.rotation.x = 0.32 * w; ch.ears.forEach(ea => ea.rotation.x = 0.7 * w); ch.lArm.rotation.z = 0.15; ch.rArm.rotation.z = -0.15; }
          if (e === 'ara') { ch.head.rotation.y = 0.65 * Math.sin(t * 2.1 + (n === 'fistik' ? 1.7 : 0)) * w; if (spec.yer === 'raf') ch.head.rotation.x = -0.25 * w; }
          if (e === 'egil') { ch.body.rotation.x = 0.42 * easeInOut(range(lt, 0.2, 0.9)); ch.head.rotation.x = 0.2 * w; }
          // konuşma: ağız sesin gücüyle açılır, baş hafifçe sallanır
          const amp = clamp(mt[n](t) * 1.2);
          ch.open.scale.set(1 + amp * 0.2, 0.05 + amp * 1.0, 0.3);
          ch.smile.visible = amp < 0.12;
          if (amp > 0.05) { ch.head.rotation.x += 0.05 * Math.sin(t * 11); ch.head.rotation.z += 0.03 * Math.sin(t * 7); }
        }
        const s = shake(t, 0.5, seed);
        let pos, look;
        if (kam === 'yakin') {
          const p = speaker.root.position, k = easeInOut(range(lt, 0, len));
          const side = speaker === P ? -1 : 1;
          const hop = ['zipla', 'sevin'].includes(ey(spec.kim)) ? 1 : 0;  // zıplayan karakter kadrajdan taşmasın
          pos = [p.x + side * 0.3 + s[0], 1.0 + 0.12 * hop + s[1], p.z + lerp(2.7, 2.4, k) + 0.7 * hop];
          look = [p.x + side * 0.15, speaker.height * 0.53 + 0.14 * hop, p.z];
        } else {
          const k = easeInOut(range(lt, 0, len));
          pos = [center[0] + 0.15 * Math.sin(seed) + s[0], 1.25 + s[1], center[2] + lerp(5.3, 4.8, k)];
          look = [center[0], 0.5, center[2] - 0.1];
        }
        place(c, pos, look);
        const dist = Math.hypot(pos[0] - look[0], pos[2] - look[2]);
        return { dof: { focus: dist, aperture: 0.0012, maxblur: 0.007 }, bloom: 0.25 };
      },
    };
  };
}
