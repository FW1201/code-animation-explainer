/* patterns.js — 程式畫的傳統紋樣帶（lacquer-gold 風格用）SPDX-License-Identifier: AGPL-3.0-or-later
 *
 *   const g = PT.band(svg, 'yunqi', { x: 0, y: 40, w: 1920, h: 90, color: 'primary', stroke: 3 });
 *   tl.to(g, { '--draw': 1, duration: M.dur.draw * 2, ease: M.ease.draw }, AT("漢代"));   // 沿邊飾畫出
 *   PT.morph(svg, gFrom, 'juancao', …)：舊紋樣淡出、新紋樣畫出（朝代更替）
 *
 * 紋樣（依時代先後）：caitao 彩陶紋（新石器）→ taotie 饕餮紋（商周）→ yunqi 雲氣紋（漢）
 *   → juancao 捲草紋（唐）→ chanzhi 纏枝紋（宋元明）→ huiwen 回紋（明清，也是通用邊飾）
 * 這些是幾何化的教學示意，不是文物複製；用在影片前，紋樣與朝代的對應寫進 facts.md 並查證。
 * 每條路徑 pathLength=1，畫出進度由 CSS 變數 --draw（0→1）控制，可逐格 seek。
 */
(function () {
  const NS = 'http://www.w3.org/2000/svg';
  const tok = n => `var(--${n})`;
  const f = x => +x.toFixed(2);

  // 每個紋樣：給一個單元寬 u、高 h，回傳該單元的 path d（原點在單元左上）
  const UNITS = {
    caitao(u, h) {   // 彩陶：連續漩渦波
      const m = h / 2, r = h * 0.32;
      return `M0 ${f(m)} C${f(u * .25)} ${f(m - h * .55)} ${f(u * .5)} ${f(m + h * .55)} ${f(u)} ${f(m)}` +
        ` M${f(u * .5 - r * .6)} ${f(m)} a${f(r * .6)} ${f(r * .6)} 0 1 1 ${f(r * 1.2)} 0`;
    },
    taotie(u, h) {   // 饕餮：左右對稱的雷紋眼＋角
      const c = u / 2, e = h * .18;
      const half = s => `M${f(c)} ${f(h * .15)} L${f(c + s * u * .38)} ${f(h * .15)} L${f(c + s * u * .38)} ${f(h * .85)} L${f(c + s * u * .12)} ${f(h * .85)}` +
        ` L${f(c + s * u * .12)} ${f(h * .4)} L${f(c + s * u * .26)} ${f(h * .4)} L${f(c + s * u * .26)} ${f(h * .65)}` +
        ` M${f(c + s * u * .19)} ${f(h * .52 - e)} m${f(-e)} 0 a${f(e)} ${f(e)} 0 1 0 ${f(2 * e)} 0 a${f(e)} ${f(e)} 0 1 0 ${f(-2 * e)} 0`;
      return half(1) + ' ' + half(-1);
    },
    yunqi(u, h) {    // 雲氣：流動 S 形＋捲雲頭
      const m = h * .6;
      return `M0 ${f(m)} C${f(u * .3)} ${f(m)} ${f(u * .35)} ${f(h * .15)} ${f(u * .6)} ${f(h * .2)}` +
        ` C${f(u * .82)} ${f(h * .24)} ${f(u * .8)} ${f(h * .5)} ${f(u * .66)} ${f(h * .48)}` +
        ` C${f(u * .56)} ${f(h * .46)} ${f(u * .58)} ${f(h * .32)} ${f(u * .68)} ${f(h * .34)}` +
        ` M${f(u * .6)} ${f(h * .2)} C${f(u * .85)} ${f(h * .9)} ${f(u * .95)} ${f(m)} ${f(u)} ${f(m)}`;
    },
    juancao(u, h) {  // 捲草：波狀主莖＋捲葉
      const m = h / 2;
      return `M0 ${f(m)} C${f(u * .25)} ${f(h * .1)} ${f(u * .75)} ${f(h * .9)} ${f(u)} ${f(m)}` +
        ` M${f(u * .3)} ${f(h * .3)} c${f(u * .05)} ${f(-h * .25)} ${f(u * .22)} ${f(-h * .2)} ${f(u * .18)} ${f(h * .02)} c${f(-u * .03)} ${f(h * .12)} ${f(-u * .12)} ${f(h * .1)} ${f(-u * .1)} 0` +
        ` M${f(u * .7)} ${f(h * .7)} c${f(-u * .05)} ${f(h * .25)} ${f(-u * .22)} ${f(h * .2)} ${f(-u * .18)} ${f(-h * .02)} c${f(u * .03)} ${f(-h * .12)} ${f(u * .12)} ${f(-h * .1)} ${f(u * .1)} 0`;
    },
    chanzhi(u, h) {  // 纏枝：纏繞的雙莖＋圓花
      const m = h / 2, r = h * .18;
      return `M0 ${f(m)} C${f(u * .3)} ${f(h * .05)} ${f(u * .7)} ${f(h * .05)} ${f(u)} ${f(m)}` +
        ` M0 ${f(m)} C${f(u * .3)} ${f(h * .95)} ${f(u * .7)} ${f(h * .95)} ${f(u)} ${f(m)}` +
        ` M${f(u * .5 - r)} ${f(m)} a${f(r)} ${f(r)} 0 1 0 ${f(2 * r)} 0 a${f(r)} ${f(r)} 0 1 0 ${f(-2 * r)} 0` +
        ` M${f(u * .5)} ${f(m - r)} L${f(u * .5)} ${f(m + r)} M${f(u * .5 - r)} ${f(m)} L${f(u * .5 + r)} ${f(m)}`;
    },
    huiwen(u, h) {   // 回紋：方形迴旋
      const a = h * .15, b = h * .85, s = (b - a) / 4;
      return `M0 ${f(b)} L${f(u * .2)} ${f(b)} L${f(u * .2)} ${f(a)} L${f(u * .8)} ${f(a)} L${f(u * .8)} ${f(b - s)}` +
        ` L${f(u * .4)} ${f(b - s)} L${f(u * .4)} ${f(a + s)} L${f(u * .6)} ${f(a + s)} L${f(u * .6)} ${f(a + 2 * s)} M${f(u * .8)} ${f(b)} L${f(u)} ${f(b)}`;
    },
  };
  const ERA = { caitao: '新石器', taotie: '商周', yunqi: '漢', juancao: '唐', chanzhi: '宋元明', huiwen: '明清' };

  function band(svg, motif, o = {}) {
    if (!UNITS[motif]) throw new Error('patterns.js：沒有這個紋樣 ' + motif + '（' + Object.keys(UNITS).join('、') + '）');
    const h = o.h || 80, u = o.unit || h * 1.6, n = Math.ceil((o.w || 1920) / u);
    const g = document.createElementNS(NS, 'g');
    g.setAttribute('class', 'pt-band pt-' + motif);
    g.setAttribute('transform', `translate(${o.x || 0},${o.y || 0})`);
    g.style.setProperty('--draw', o.draw == null ? 0 : o.draw);
    for (let i = 0; i < n; i++) {
      const p = document.createElementNS(NS, 'path');
      p.setAttribute('d', UNITS[motif](u, h));
      p.setAttribute('transform', `translate(${f(i * u)},0)`);
      p.setAttribute('pathLength', '1');
      p.setAttribute('fill', 'none');
      p.setAttribute('stroke', tok(o.color || 'primary'));
      p.setAttribute('stroke-width', o.stroke || 3);
      p.setAttribute('stroke-linecap', 'round');
      p.setAttribute('stroke-linejoin', 'round');
      // 依位置錯開：左邊先畫，整條像沿邊飾流過去
      p.style.strokeDasharray = '1 1';
      p.style.strokeDashoffset = `calc(1 - clamp(0, var(--draw) * ${n + 2} - ${i}, 1))`;
      g.appendChild(p);
    }
    if (o.rules !== false) {   // 上下兩條框線
      [0, h].forEach(y => {
        const l = document.createElementNS(NS, 'line');
        l.setAttribute('x1', 0); l.setAttribute('x2', n * u); l.setAttribute('y1', y); l.setAttribute('y2', y);
        l.setAttribute('stroke', tok(o.color || 'primary')); l.setAttribute('stroke-width', (o.stroke || 3) * .6);
        l.setAttribute('pathLength', '1'); l.style.strokeDasharray = '1 1'; l.style.strokeDashoffset = 'calc(1 - var(--draw))';
        g.appendChild(l);
      });
    }
    (typeof svg === 'string' ? document.querySelector(svg) : svg).appendChild(g);
    return g;
  }

  /** 朝代更替：舊紋樣帶淡出、新紋樣帶畫出；回傳新的 g（交給 GSAP 時間軸控制 --draw 與 opacity） */
  function morph(svg, from, motif, o = {}) {
    const g = band(svg, motif, Object.assign({}, o, { draw: 0 }));
    g.style.opacity = 1;
    if (from) from.dataset.next = motif;
    return g;
  }

  window.PT = { band, morph, UNITS, ERA, motifs: Object.keys(UNITS) };
})();
