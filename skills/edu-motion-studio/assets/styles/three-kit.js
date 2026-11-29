/* three-kit.js — 決定性 3D 圖層（low-poly、cinematic-3d 風格用）
 * SPDX-License-Identifier: AGPL-3.0-or-later
 *
 * 原則：畫面只由時間 t 決定。沒有 requestAnimationFrame、沒有 Math.random()、沒有 Date.now()。
 * 每一格由 render_seek.mjs 呼叫 window.__seek(t) → TK.seek(t) → 依軌道算出所有物件狀態 → renderer.render。
 *
 * 需要：three.min.js（assets/vendor，style_apply.py 會複製到 style/）、tokens.js（window.STYLE）。
 * 渲染：node render_seek.mjs page.html out.mp4 --gl
 *
 *   const K = TK.stage('#gl', { fov: 35, distance: 6, camHeight: 1.5 });  // width/height 是畫布像素；讀 STYLE.color 當背景、主光、輪廓光
 *   const heart = K.add(TK.lowpoly(new THREE.IcosahedronGeometry(1, 2), { seed: 3, jitter: 0.08 }), TK.mat('accent'));
 *   K.track(0, 2, p => heart.scale.setScalar(p), 'back.out');
 *   K.track(2, 6, TK.orbit(K.camera, { radius: 6, from: -30, to: 60, height: 1.5 }), 'sine.inOut');
 *   K.track(6, 9, TK.explode(parts, { dist: 1.2 }), 'power3.out');
 *   K.label('#lbl-aorta', parts[0]);                       // HTML 標籤跟著 3D 物件（每格重算）
 *   window.__duration = 10; window.__seek = t => { K.seek(t); }; window.__ready = true;
 */
(function () {
  'use strict';
  const T = window.THREE;
  if (!T) { console.error('three-kit：先載入 three.min.js'); return; }

  // ── 顏色：token 名稱 → THREE.Color ──
  function css(name) {
    const S = window.STYLE || { color: {} };
    if (S.color && S.color[name]) return S.color[name];
    const v = getComputedStyle(document.documentElement).getPropertyValue('--' + name).trim();
    return v || name;
  }
  const color = name => new T.Color(css(name));

  // ── 決定性亂數 ──
  function rng(seed) {
    let a = (seed >>> 0) || 1;
    return function () {
      a = (a + 0x6D2B79F5) >>> 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  // ── 緩動：有 GSAP 就用 gsap.parseEase，否則用內建 ──
  const P = (k, f) => ({ [k + '.in']: f, [k + '.out']: x => 1 - f(1 - x), [k + '.inOut']: x => x < .5 ? f(2 * x) / 2 : 1 - f(2 - 2 * x) / 2 });
  const EASES = Object.assign({ none: x => x, linear: x => x },
    P('power1', x => x * x), P('power2', x => x ** 3), P('power3', x => x ** 4), P('power4', x => x ** 5),
    P('sine', x => 1 - Math.cos(x * Math.PI / 2)), P('expo', x => x === 0 ? 0 : 2 ** (10 * x - 10)),
    P('back', x => 2.70158 * x ** 3 - 1.70158 * x * x));
  function ease(name) {
    if (typeof name === 'function') return name;
    if (window.gsap && name) { try { return window.gsap.parseEase(name); } catch (e) { /* 用內建 */ } }
    const M = window.M && window.M.ease && window.M.ease[name];
    return EASES[M || name] || EASES[(name || 'power2.inOut').replace(/\(.*\)/, '')] || EASES['power2.inOut'];
  }
  const clamp = x => Math.max(0, Math.min(1, x));

  // ── 材質：平面著色，顏色只用 token ──
  function mat(token, o = {}) {
    return new T.MeshStandardMaterial(Object.assign({ color: color(token), flatShading: true, roughness: 0.85, metalness: 0.0 }, o));
  }

  // ── 低多邊形化：用 seed 擾動頂點（同一 seed 每次一樣） ──
  function lowpoly(geo, o = {}) {
    const r = rng(o.seed || 1), j = o.jitter == null ? 0.06 : o.jitter;
    const g = geo.index ? geo.toNonIndexed() : geo;
    const pos = g.attributes.position, key = new Map();
    for (let i = 0; i < pos.count; i++) {   // 共用頂點要擾動同一個量，否則面會裂開
      const k = [pos.getX(i), pos.getY(i), pos.getZ(i)].map(v => v.toFixed(4)).join(',');
      if (!key.has(k)) key.set(k, [(r() - .5) * j, (r() - .5) * j, (r() - .5) * j]);
      const d = key.get(k);
      pos.setXYZ(i, pos.getX(i) + d[0], pos.getY(i) + d[1], pos.getZ(i) + d[2]);
    }
    g.computeVertexNormals();
    return g;
  }

  // ── 舞台 ──
  function stage(target, o = {}) {
    const host = typeof target === 'string' ? document.querySelector(target) : target;
    const W = o.width || host.clientWidth || innerWidth, H = o.height || host.clientHeight || innerHeight;
    const renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, alpha: !!o.transparent });
    renderer.setPixelRatio(1);
    renderer.setSize(W, H);
    renderer.outputColorSpace = T.SRGBColorSpace;
    if (o.shadows) { renderer.shadowMap.enabled = true; renderer.shadowMap.type = T.PCFShadowMap; renderer.shadowMap.autoUpdate = true; }
    host.appendChild(renderer.domElement);
    const scene = new T.Scene();
    if (!o.transparent) scene.background = color(o.bg || 'bg');
    const camera = new T.PerspectiveCamera(o.fov || 35, W / H, 0.1, 200);
    camera.position.set(0, o.camHeight == null ? 1.5 : o.camHeight, o.distance || 6);
    camera.lookAt(0, 0, 0);
    // 主光（暖）＋輪廓光（冷）＋環境光：電影感風格只調強度，不加光源
    const key = new T.DirectionalLight(color(o.keyColor || 'surface'), o.key == null ? 2.2 : o.key);
    key.position.set(4, 6, 5);
    if (o.shadows) { key.castShadow = true; key.shadow.mapSize.set(1024, 1024); }
    const rim = new T.DirectionalLight(color(o.rimColor || 'accent'), o.rim == null ? 0.8 : o.rim);
    rim.position.set(-5, 3, -4);
    const amb = new T.HemisphereLight(color('surface'), color('bg'), o.ambient == null ? 0.9 : o.ambient);
    scene.add(key, rim, amb);
    const tracks = [], labels = [];
    const K = {
      renderer, scene, camera, lights: { key, rim, amb }, W, H,
      add(geo, material, at) {
        const m = geo.isObject3D ? geo : new T.Mesh(geo, material || mat('primary'));
        if (o.shadows) { m.castShadow = true; m.receiveShadow = true; }
        if (at) m.position.set(at[0] || 0, at[1] || 0, at[2] || 0);
        scene.add(m);
        return m;
      },
      /** 時間軌道：t0–t1 之間把 p（0→1，已套緩動）交給 apply；之前 p=0、之後 p=1（狀態保持） */
      track(t0, t1, apply, easeName) { tracks.push({ t0, t1, apply, e: ease(easeName) }); return K; },
      /** HTML 標籤跟著 3D 物件：每格投影到螢幕座標（不要用 CSS transition） */
      label(el, obj, off = [0, 0, 0]) { labels.push({ el: typeof el === 'string' ? document.querySelector(el) : el, obj, off }); return K; },
      seek(t) {
        // 依開始時間排序後全部重算：同一屬性被多條軌道控制時，後開始的覆蓋前面的
        tracks.slice().sort((a, b) => a.t0 - b.t0).forEach(k => k.apply(k.e(clamp((t - k.t0) / Math.max(1e-6, k.t1 - k.t0))), t));
        scene.updateMatrixWorld(true);
        renderer.render(scene, camera);
        const rect = renderer.domElement.getBoundingClientRect();
        labels.forEach(L => {
          if (!L.el) return;
          const v = new T.Vector3().setFromMatrixPosition(L.obj.matrixWorld).add(new T.Vector3(...L.off)).project(camera);
          const x = rect.left + (v.x + 1) / 2 * rect.width, y = rect.top + (1 - v.y) / 2 * rect.height;
          L.el.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px)`;
          L.el.style.visibility = v.z < 1 ? 'visible' : 'hidden';
        });
      },
    };
    return K;
  }

  // ── 招式（回傳 apply(p) 給 K.track 用）──

  /** 環繞：相機繞 target 從 from° 轉到 to°（水平角），可同時改高度與半徑 */
  function orbit(camera, o = {}) {
    const tg = new T.Vector3(...(o.target || [0, 0, 0]));
    const r0 = o.radius || 6, r1 = o.radiusTo == null ? r0 : o.radiusTo;
    const h0 = o.height == null ? 1.5 : o.height, h1 = o.heightTo == null ? h0 : o.heightTo;
    return p => {
      const a = ((o.from || 0) + ((o.to || 0) - (o.from || 0)) * p) * Math.PI / 180, r = r0 + (r1 - r0) * p;
      camera.position.set(tg.x + Math.sin(a) * r, tg.y + h0 + (h1 - h0) * p, tg.z + Math.cos(a) * r);
      camera.lookAt(tg);
    };
  }

  /** 推進：相機沿視線從 from 距離推到 to 距離 */
  function dolly(camera, o = {}) {
    const tg = new T.Vector3(...(o.target || [0, 0, 0]));
    return p => {
      const dir = camera.position.clone().sub(tg).normalize();
      camera.position.copy(tg).addScaledVector(dir, (o.from || 6) + ((o.to || 3) - (o.from || 6)) * p);
      camera.lookAt(tg);
    };
  }

  /** 爆炸圖拆解：每個部件沿自己的方向（預設：離中心的方向）滑開 dist；記住起點，可重複 seek */
  function explode(parts, o = {}) {
    const c = new T.Vector3(...(o.center || [0, 0, 0]));
    const base = parts.map(m => m.position.clone());
    const dirs = parts.map((m, i) => (o.dirs && o.dirs[i] ? new T.Vector3(...o.dirs[i]) : m.position.clone().sub(c)).normalize());
    return p => parts.forEach((m, i) => m.position.copy(base[i]).addScaledVector(dirs[i], (o.dist || 1) * p * (1 + i * (o.spread || 0))));
  }

  /** 分階段組裝：第 i 個部件在 [i/n, (i+1)/n] 之間從下方升起並出現 */
  function assemble(parts, o = {}) {
    const base = parts.map(m => m.position.clone()), drop = o.drop == null ? 1.5 : o.drop;
    parts.forEach(m => { m.material = m.material.clone(); m.material.transparent = true; });
    return p => parts.forEach((m, i) => {
      const q = clamp(p * parts.length - i);
      m.position.copy(base[i]); m.position.y -= drop * (1 - q);
      m.material.opacity = q; m.visible = q > 0;
    });
  }

  /** X 光透視：外殼變半透明＋線框，內部（inner）亮起 */
  function xray(shell, inner = [], o = {}) {
    const shells = Array.isArray(shell) ? shell : [shell];
    shells.forEach(m => { m.material = m.material.clone(); m.material.transparent = true; });
    const wire = shells.map(m => {
      const w = new T.LineSegments(new T.WireframeGeometry(m.geometry), new T.LineBasicMaterial({ color: color(o.wire || 'ink-2'), transparent: true, opacity: 0 }));
      m.add(w); return w;
    });
    inner.forEach(m => { m.material = m.material.clone(); });
    const glow = color(o.glow || 'primary');
    const orig = inner.map(m => m.material.emissive ? m.material.emissive.clone() : null);
    return p => {
      shells.forEach(m => { m.material.opacity = 1 - 0.85 * p; m.material.depthWrite = p < 0.5; });
      wire.forEach(w => { w.material.opacity = 0.6 * p; });
      inner.forEach((m, i) => { if (orig[i]) m.material.emissive.copy(orig[i]).lerp(glow, 0.6 * p); });
    };
  }

  /** 主光掃過（電影感）：主光繞 Y 軸從 from° 到 to° */
  function sweep(light, o = {}) {
    const r = o.radius || 7, h = o.height == null ? 5 : o.height;
    return p => {
      const a = ((o.from == null ? -80 : o.from) + ((o.to == null ? 80 : o.to) - (o.from == null ? -80 : o.from)) * p) * Math.PI / 180;
      light.position.set(Math.sin(a) * r, h, Math.cos(a) * r);
    };
  }

  /** 剪影到全亮：主光與環境光強度從 0 升到原值 */
  function reveal(K, o = {}) {
    const k0 = K.lights.key.intensity, a0 = K.lights.amb.intensity, r0 = K.lights.rim.intensity;
    return p => { K.lights.key.intensity = k0 * p; K.lights.amb.intensity = a0 * (0.15 + 0.85 * p); K.lights.rim.intensity = r0 * (o.rimFirst ? 1 : p); };
  }

  /** 體素：把 [[x,y,z,token], …] 變成一組方塊（同色合併成 InstancedMesh） */
  function voxels(cells, o = {}) {
    const s = o.size || 0.2, g = new T.BoxGeometry(s, s, s), grp = new T.Group(), by = {};
    cells.forEach(c => (by[c[3] || 'primary'] = by[c[3] || 'primary'] || []).push(c));
    Object.entries(by).forEach(([tok, cs]) => {
      const im = new T.InstancedMesh(g, mat(tok), cs.length), m4 = new T.Matrix4();
      cs.forEach((c, i) => { m4.makeTranslation(c[0] * s, c[1] * s, c[2] * s); im.setMatrixAt(i, m4); });
      grp.add(im);
    });
    return grp;
  }

  window.TK = { stage, mat, color, rng, ease, lowpoly, orbit, dolly, explode, assemble, xray, sweep, reveal, voxels, THREE: T };
})();
