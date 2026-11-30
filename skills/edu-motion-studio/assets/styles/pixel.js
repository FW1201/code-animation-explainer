/* pixel.js — 像素畫布與精靈（pixel-8bit 風格用）SPDX-License-Identifier: AGPL-3.0-or-later
 *
 * 在 320×180 的畫布上畫，CSS 用 image-rendering: pixelated 放大到 1920×1080（整數 6 倍），像素邊緣永遠銳利。
 *
 *   const P = PX.screen('#px');                     // <canvas id="px" class="pixelated"> 自動設 320×180 與 6 倍放大
 *   const hero = PX.sprite([                          // 一個字元＝一格；'.' 透明；字母對應色盤 token
 *     '..pp..', '.pppp.', 'pkppkp', 'pppppp', '.p..p.' ], { p: 'primary', k: 'bg' });
 *   const walk = [hero, heroStep];                    // 2–4 格循環
 *   window.__seek = t => {
 *     P.clear('bg'); P.ground(150, 'surface');
 *     P.draw(PX.frame(walk, t, 6), PX.snap(20 + t * 30), 120);   // 6 fps 換格、位置取整數
 *     P.text('SCORE ' + PX.count(t, 2, 4, 0, 30), 8, 8, 'primary');
 *   };
 * 所有位置都會取整數；GSAP ease 用 steps()。中文字疊在 HTML 層（.t-h1 等），畫布只畫英數與圖形。
 */
(function () {
  const W = 320, H = 180;
  const col = tok => getComputedStyle(document.documentElement).getPropertyValue('--' + tok).trim() || tok;
  const snap = v => Math.round(v);

  // 3×5 點陣字（英數＋少數符號），中文請用 HTML 文字層
  const FONT = {
    '0': '111101101101111', '1': '010110010010111', '2': '111001111100111', '3': '111001111001111', '4': '101101111001001',
    '5': '111100111001111', '6': '111100111101111', '7': '111001001001001', '8': '111101111101111', '9': '111101111001111',
    A: '010101111101101', B: '110101110101110', C: '011100100100011', D: '110101101101110', E: '111100110100111', F: '111100110100100',
    G: '011100101101011', H: '101101111101101', I: '111010010010111', J: '001001001101010', K: '101101110101101', L: '100100100100111',
    M: '101111111101101', N: '110101101101101', O: '010101101101010', P: '110101110100100', Q: '010101101110011', R: '110101110101101',
    S: '011100010001110', T: '111010010010010', U: '101101101101111', V: '101101101101010', W: '101101111111101', X: '101101010101101',
    Y: '101101010010010', Z: '111001010100111', ' ': '000000000000000', ':': '000010000010000', '-': '000000111000000', '!': '010010010000010',
    '+': '000010111010000', '/': '001001010100100', '.': '000000000000010', '?': '110001010000010',
  };

  function screen(sel) {
    const c = typeof sel === 'string' ? document.querySelector(sel) : sel;
    c.width = W; c.height = H; c.classList.add('pixelated');
    c.style.width = (c.dataset.w || 1920) + 'px'; c.style.height = (c.dataset.h || 1080) + 'px';
    const ctx = c.getContext('2d'); ctx.imageSmoothingEnabled = false;
    const S = {
      ctx, W, H,
      clear(tok) { ctx.fillStyle = col(tok || 'bg'); ctx.fillRect(0, 0, W, H); return S; },
      rect(x, y, w, h, tok) { ctx.fillStyle = col(tok); ctx.fillRect(snap(x), snap(y), snap(w), snap(h)); return S; },
      ground(y, tok) { return S.rect(0, y, W, H - y, tok || 'surface'); },
      draw(spr, x, y, flip) {
        spr.rows.forEach((row, j) => [...row].forEach((ch, i) => {
          const tok = spr.map[ch]; if (!tok) return;
          ctx.fillStyle = col(tok); ctx.fillRect(snap(x) + (flip ? spr.w - 1 - i : i), snap(y) + j, 1, 1);
        }));
        return S;
      },
      text(str, x, y, tok, scale = 1) {
        ctx.fillStyle = col(tok || 'ink');
        [...String(str).toUpperCase()].forEach((ch, k) => {
          const g = FONT[ch] || FONT['?'];
          for (let j = 0; j < 5; j++) for (let i = 0; i < 3; i++) if (g[j * 3 + i] === '1') ctx.fillRect(snap(x) + (k * 4 + i) * scale, snap(y) + j * scale, scale, scale);
        });
        return S;
      },
    };
    return S;
  }

  function sprite(rows, map) { return { rows, map, w: Math.max(...rows.map(r => r.length)), h: rows.length }; }
  /** 依時間挑精靈格：fps 換格速度（2–4 格循環），t0 之前停在第 0 格 */
  function frame(frames, t, fps = 6, t0 = 0) { return frames[t < t0 ? 0 : Math.floor((t - t0) * fps) % frames.length]; }
  /** 計分：t0 開始每 every 秒 +1，從 from 數到 to（整數） */
  function count(t, t0, every, from, to) { return t < t0 ? from : Math.min(to, from + Math.floor((t - t0) / every) + 1); }

  window.PX = { screen, sprite, frame, count, snap, W, H, FONT };
})();
