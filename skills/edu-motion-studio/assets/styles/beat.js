/* beat.js — 配樂節拍格線錨點（SPDX-License-Identifier: AGPL-3.0-or-later）
 * 先跑：python scripts/bgm.py 90 audio/bgm.wav --mode chip --beats style/beats.json（同時產生 style/beats.js）
 * 頁面載入 style/beats.js 再載入 style/beat.js：
 *   BEAT(n)   第 n 拍的秒數（0 起算）       BAR(n)   第 n 小節開頭的秒數
 *   SNAP(t)   把任意秒數吸到最近的拍子      SNAPBAR(t) 吸到最近的小節
 *   SNAP(AT("關鍵字"))：配音優先，再往最近的拍子對齊（差距超過半拍就保留原時間）
 * 配音是第一優先；節拍只拿來對齊沒有旁白的段落、轉場與章節切點。
 */
(function () {
  const B = window.BEATS;
  if (!B) { console.error('beat.js：先載入 bgm.py --beats 產生的 beats.js'); return; }
  const near = (arr, t, max) => {
    let best = t, d = Infinity;
    for (const x of arr) { const dd = Math.abs(x - t); if (dd < d) { d = dd; best = x; } }
    return d <= max ? best : t;
  };
  window.BEAT = n => B.beats[Math.max(0, Math.min(B.beats.length - 1, Math.round(n)))];
  window.BAR = n => B.bars[Math.max(0, Math.min(B.bars.length - 1, Math.round(n)))];
  window.SNAP = t => near(B.beats, t, B.beat_sec / 2);
  window.SNAPBAR = t => near(B.bars, t, B.beat_sec * B.beats_per_bar / 2);
})();
