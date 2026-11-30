// 像素 8-bit — 由 style_apply.py 產生。動態參數一律從這裡拿，不要在場景裡寫死秒數與 easing。
window.STYLE = {
 "id": "pixel-8bit",
 "name": "像素 8-bit",
 "temperature": "大膽·明亮",
 "positioning": "320×180 低解析放大、固定色盤、2–4 格精靈動畫：把概念變成闖關遊戲畫面",
 "fits": [
  "國小",
  "遊戲化闖關與測驗",
  "程式入門（迴圈、條件）",
  "數學應用題"
 ],
 "avoid_for": [
  "生命教育",
  "歷史悲劇事件",
  "研究方法"
 ],
 "benchmarks": [
  "Celeste、Stardew Valley 的 UI 字卡",
  "awesome-opus-5-5-video-styles：pixel 配方（CC BY 4.0）"
 ],
 "rationale": "像素格本身就是「離散」的教學隱喻：步驟一格一格走、分數一格一格加；限制色盤也逼畫面只留重點。",
 "color": {
  "bg": "#1B1F3B",
  "surface": "#2A3166",
  "ink": "#F4F4F4",
  "ink-2": "#B8C0E0",
  "primary": "#FFD23F",
  "accent": "#FF5D73",
  "accent-2": "#3EE6A8",
  "hl": "#FFD23F55"
 },
 "color_semantics": {
  "primary": "主角、金幣、答對",
  "accent": "敵人、錯誤、警告",
  "accent-2": "過關、正確路徑",
  "hl": "選取框"
 },
 "type": {
  "display": {
   "family": "\"DotGothic16\", \"Noto Sans TC\", sans-serif",
   "weight": 400
  },
  "body": {
   "family": "\"Noto Sans TC\", sans-serif",
   "weight": 500
  },
  "mono": "\"Press Start 2P\", monospace",
  "hand": "\"DotGothic16\", \"Noto Sans TC\", sans-serif",
  "google": [
   "DotGothic16",
   "Press Start 2P",
   "Noto Sans TC:wght@500;700"
  ],
  "scale": {
   "h1": 96,
   "h2": 72,
   "h3": 52,
   "body": 40,
   "label": 28,
   "small": 24,
   "stat": 160,
   "breath": 120,
   "caption": 44
  },
  "lh_display": 1.2,
  "lh_body": 1.5,
  "ls_display": "0.04em",
  "ls_body": "0.04em"
 },
 "layout": {
  "safe": 96,
  "caption_zone": 170,
  "radius": 0,
  "stroke": 6,
  "offset": 6,
  "tilt": "0deg",
  "shadow": "6px 6px 0 0 #0B0D1F",
  "tex_opacity": 0.35,
  "ink_width": 6,
  "cap_radius": 0,
  "composition": [
   "地面線固定在下 22%，角色站在地面上",
   "HUD（分數、關卡、生命）固定在上緣 8%",
   "一次只有一個互動物件閃爍"
  ]
 },
 "texture": [
  "tex-pixelgrid"
 ],
 "components": [
  "card",
  "chip",
  "callout"
 ],
 "motion": {
  "ease": {
   "enter": "steps(4)",
   "exit": "steps(3)",
   "pop": "steps(2)",
   "move": "steps(8)",
   "draw": "steps(6)"
  },
  "dur": {
   "enter": 0.4,
   "exit": 0.3,
   "pop": 0.25,
   "move": 0.8,
   "draw": 0.6,
   "hold": 0.5
  },
  "stagger": 0.08,
  "idle": "角色 2 格呼吸（上下 1 像素），有限次數",
  "signature": [
   "精靈 2–4 格循環",
   "金幣跳出＋計分",
   "對話框逐字打出"
  ]
 },
 "camera": {
  "establish": 1.0,
  "max_zoom": 2.0,
  "budget": "15 秒內 ≤2 次；縮放只用整數倍",
  "moves": [
   "橫向捲軸跟隨主角",
   "整數倍放大到物件"
  ]
 },
 "transition": {
  "default": "畫面向左捲動到下一關（共享主角）",
  "chapter": "圓形收縮（iris）切黑再展開"
 },
 "caption": {
  "bg": "var(--surface)",
  "ink": "var(--ink)",
  "kw": "var(--primary)",
  "world": "遊戲對話框：方角、粗邊、逐字打出"
 },
 "sound": {
  "bgm": "bgm.py --mode chip（方波、三角波；第二輪節拍格線）",
  "sfx_density": "3–4 個／10 秒",
  "sfx": [
   "金幣叮",
   "跳躍嗶",
   "過關和弦"
  ],
  "foley": [
   "金幣叮",
   "跳躍嗶",
   "過關和弦"
  ],
  "palette": "bgm.py --mode chip（方波、三角波；第二輪節拍格線）"
 },
 "do": [
  "所有座標吃 6px 網格",
  "色盤只用 token",
  "縮放只用整數倍"
 ],
 "dont": [
  "抗鋸齒與模糊",
  "漸層",
  "任意角度旋轉"
 ],
 "board": "stage",
 "essence": [
  "低解析放大、像素邊緣銳利",
  "固定色盤、沒有漸層",
  "2–4 格精靈動畫",
  "遊戲 HUD 與對話框"
 ],
 "not": [
  "不是等距資訊圖（有透視感的分層，不是等距投影）",
  "不是繪本（幾何、乾淨，不是手繪紋理）"
 ],
 "native_moves": [
  {
   "name": "闖關前進",
   "how": "主角走到下一個平台＝下一步",
   "fits": [
    "解題步驟",
    "演算法",
    "學習路徑"
   ]
  },
  {
   "name": "金幣計分",
   "how": "答對時金幣跳出、HUD 分數 +1",
   "fits": [
    "測驗",
    "累加概念",
    "統計次數"
   ]
  },
  {
   "name": "對話框揭示",
   "how": "方框對話逐字打出，打完才出下一句",
   "fits": [
    "定義",
    "角色對話",
    "提示"
   ]
  }
 ],
 "camera_vocab": [
  {
   "move": "橫向捲軸",
   "expresses": "往下一步走",
   "serves": "流程"
  },
  {
   "move": "整數倍放大",
   "expresses": "看清楚這個物件",
   "serves": "細節"
  },
  {
   "move": "iris 收縮",
   "expresses": "這一關結束",
   "serves": "章節"
  }
 ],
 "pitfalls": [
  {
   "issue": "瀏覽器把放大的像素模糊掉",
   "fix": "畫在 320×180 canvas 再用 image-rendering: pixelated 放大"
  },
  {
   "issue": "中文字在小解析下糊成一團",
   "fix": "中文用 DotGothic16 的大字級或一般字型疊在像素畫面上"
  },
  {
   "issue": "精靈動畫用 GSAP 連續插值",
   "fix": "ease 用 steps()，位置取整數"
  }
 ],
 "variation": {
  "structures": [
   "一關一個概念",
   "Boss 戰＝綜合題",
   "存檔點＝重點回顧"
  ],
  "openings": [
   "標題畫面 PRESS START",
   "主角從左邊走進來",
   "關卡地圖"
  ],
  "endings": [
   "過關煙火",
   "計分板",
   "存檔畫面"
  ]
 },
 "assets": {
  "icon": {
   "mode": "solid",
   "stroke": 0,
   "cap": "square",
   "color": "primary",
   "accent": "accent",
   "source": "自己用 16×16 方格畫，或 Lucide 轉 posterize"
  },
  "photo": {
   "treatment": "none",
   "frame": "none",
   "allowed": true,
   "tones": [
    "bg",
    "primary"
   ]
  },
  "illustration": {
   "recolor": true,
   "max_colors": 4
  },
  "chart": {
   "axis": "ink-2",
   "grid": "none",
   "mark": "bar",
   "label": "label"
  },
  "text": {
   "label": "tag",
   "emphasis": "seal",
   "number": "mono",
   "quote": "card"
  },
  "avoid": [
   "照片原色",
   "細線圖示",
   "漸層插畫"
  ],
  "note": "照片一律 posterize 成色盤再像素化"
 },
 "detail": {
  "object": {
   "surface": "flat",
   "edge": "clean",
   "border": "ink",
   "shadow": "hard",
   "grain": 0
  },
  "photo": {
   "mode": "posterize",
   "map": [
    "bg",
    "surface",
    "primary",
    "ink"
   ],
   "map_mix": 1,
   "tone": {
    "contrast": 1.3
   },
   "grain": 0,
   "edge": "none",
   "overlay": "none",
   "levels": 4
  },
  "illustration": {
   "mode": "palette",
   "tones": [
    "primary",
    "accent",
    "accent-2"
   ]
  }
 }
};
(function (S) {
  const m = S.motion, mk = k => (o = {}) => Object.assign({ duration: m.dur[k], ease: m.ease[k] }, o);
  window.M = {
    in: mk("enter"), out: mk("exit"), pop: mk("pop"), move: mk("move"), draw: mk("draw"),
    hold: m.dur.hold, stagger: m.stagger,
    // 鏡頭推拉時長依倍率變化量：1→2x 約 0.55s，夾在 0.30–0.94s
    zoomDur: (a, b) => Math.min(0.94, Math.max(0.30, 0.55 * Math.abs(Math.log(b / a)) / Math.LN2)),
    color: k => getComputedStyle(document.documentElement).getPropertyValue("--" + k).trim(),
  };
})(window.STYLE);
