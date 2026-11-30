/* physics.js — 決定性 2D 物理（data-physics 風格用）SPDX-License-Identifier: AGPL-3.0-or-later
 *
 * 原則：載入時用固定步長把整段模擬算完、存成位置表；畫面 render(t) 只查表。
 * 所以任意 seek 都一樣、渲染兩次結果相同，也不會因為電腦慢而改變。
 *
 *   const sim = PH.drop({
 *     box: { x: 300, y: 120, w: 600, h: 760 },           // 容器（左右牆＋底）
 *     balls: PH.schedule(48, { t0: 1, every: 0.08, r: 14, token: 'primary', seed: 3, x: [320, 880] }),
 *     duration: 8, hz: 120,
 *   });
 *   sim.mount('#stage-svg');                              // 產生 <circle>，顏色用 token
 *   window.__seek = t => { tl.seek(t); sim.render(t); };
 *   sim.events   // [{t, energy}] 碰撞事件（已限流：每秒最多 6 個），給音效軌用：JSON.stringify(sim.events)
 *
 * 1 顆＝多少單位寫在圖例上（kit.css .el-label），數字寫進 facts.md。
 * 超過約 3000 顆改用 canvas（sim.draw(ctx, t)）。
 */
(function () {
  const NS = 'http://www.w3.org/2000/svg';
  function rng(seed) { let a = (seed >>> 0) || 1; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

  /** 產生 n 顆彈珠的投放時間表 */
  function schedule(n, o = {}) {
    const r = rng(o.seed || 1), x = o.x || [0, 100];
    return Array.from({ length: n }, (_, i) => ({ t0: (o.t0 || 0) + i * (o.every || 0.1), x: x[0] + r() * (x[1] - x[0]), y: o.y == null ? -40 : o.y, r: o.r || 12, token: o.token || 'primary' }));
  }

  function drop(o) {
    const B = o.box, hz = o.hz || 120, dt = 1 / hz, steps = Math.ceil((o.duration || 10) * hz) + 1;
    const g = o.gravity == null ? 2200 : o.gravity, rest = o.restitution == null ? 0.25 : o.restitution, damp = o.damping == null ? 0.995 : o.damping;
    const balls = o.balls.map(b => Object.assign({}, b, { px: b.x, py: b.y, ox: b.x, oy: b.y, on: false }));
    const N = balls.length, X = new Float32Array(steps * N), Y = new Float32Array(steps * N), V = new Uint8Array(steps * N);
    const events = [];
    const cell = Math.max(...balls.map(b => b.r)) * 2;
    for (let s = 0; s < steps; s++) {
      const t = s * dt;
      let hitE = 0;
      for (const b of balls) {
        if (!b.on && t >= b.t0) { b.on = true; b.ox = b.px; b.oy = b.py - (o.v0 || 0) * dt; }
        if (!b.on) continue;
        const vx = (b.px - b.ox) * damp, vy = (b.py - b.oy) * damp;  // Verlet
        b.ox = b.px; b.oy = b.py; b.px += vx; b.py += vy + g * dt * dt;
      }
      for (let it = 0; it < 4; it++) {                              // 碰撞迭代（空間格子）
        const grid = new Map();
        balls.forEach((b, i) => { if (!b.on) return; const k = Math.floor(b.px / cell) + ',' + Math.floor(b.py / cell); (grid.get(k) || grid.set(k, []).get(k)).push(i); });
        balls.forEach((b, i) => {
          if (!b.on) return;
          const cx = Math.floor(b.px / cell), cy = Math.floor(b.py / cell);
          for (let dx = -1; dx <= 1; dx++) for (let dy = -1; dy <= 1; dy++) {
            for (const j of grid.get((cx + dx) + ',' + (cy + dy)) || []) {
              if (j <= i) continue;
              const c = balls[j], ddx = c.px - b.px, ddy = c.py - b.py, d2 = ddx * ddx + ddy * ddy, min = b.r + c.r;
              if (d2 > 0 && d2 < min * min) {
                const d = Math.sqrt(d2), push = (min - d) / 2, nx = ddx / d, ny = ddy / d;
                b.px -= nx * push; b.py -= ny * push; c.px += nx * push; c.py += ny * push;
                if (it === 0) hitE += push;
              }
            }
          }
          // 牆與底
          if (b.px < B.x + b.r) { b.px = B.x + b.r; b.ox = b.px + (b.px - b.ox) * rest; }
          if (b.px > B.x + B.w - b.r) { b.px = B.x + B.w - b.r; b.ox = b.px + (b.px - b.ox) * rest; }
          if (b.py > B.y + B.h - b.r) { const v = b.py - b.oy; b.py = B.y + B.h - b.r; b.oy = b.py + v * rest; if (it === 0 && v > 2) hitE += v; }
        });
      }
      balls.forEach((b, i) => { X[s * N + i] = b.px; Y[s * N + i] = b.py; V[s * N + i] = b.on ? 1 : 0; });
      if (hitE > 6) events.push({ t: +t.toFixed(3), energy: +hitE.toFixed(1) });
    }
    // 音效事件限流：每秒最多 6 個，取能量最大的
    const lim = [];
    for (let sec = 0; sec <= (o.duration || 10); sec++) {
      lim.push(...events.filter(e => e.t >= sec && e.t < sec + 1).sort((a, b) => b.energy - a.energy).slice(0, 6).sort((a, b) => a.t - b.t));
    }
    let nodes = null;
    const idx = t => Math.max(0, Math.min(steps - 1, Math.round(t * hz)));
    return {
      balls: o.balls, events: lim, steps, hz,
      at(t, i) { const s = idx(t); return { x: X[s * N + i], y: Y[s * N + i], on: !!V[s * N + i] }; },
      mount(svg) {
        const root = typeof svg === 'string' ? document.querySelector(svg) : svg;
        const g = document.createElementNS(NS, 'g'); g.setAttribute('class', 'ph-balls'); root.appendChild(g);
        nodes = o.balls.map(b => { const c = document.createElementNS(NS, 'circle'); c.setAttribute('r', b.r); c.setAttribute('fill', `var(--${b.token})`); g.appendChild(c); return c; });
        return g;
      },
      render(t) {
        if (!nodes) return;
        const s = idx(t);
        for (let i = 0; i < N; i++) {
          const on = V[s * N + i];
          nodes[i].style.display = on ? '' : 'none';
          if (on) { nodes[i].setAttribute('cx', X[s * N + i].toFixed(1)); nodes[i].setAttribute('cy', Y[s * N + i].toFixed(1)); }
        }
      },
      draw(ctx, t) {
        const s = idx(t), css = getComputedStyle(document.documentElement);
        for (let i = 0; i < N; i++) {
          if (!V[s * N + i]) continue;
          ctx.fillStyle = css.getPropertyValue('--' + o.balls[i].token).trim();
          ctx.beginPath(); ctx.arc(X[s * N + i], Y[s * N + i], o.balls[i].r, 0, Math.PI * 2); ctx.fill();
        }
      },
    };
  }

  window.PH = { drop, schedule, rng };
})();
