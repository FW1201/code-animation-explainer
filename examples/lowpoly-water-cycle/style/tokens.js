// 低多邊形／體素 — 由 style_apply.py 產生。動態參數一律從這裡拿，不要在場景裡寫死秒數與 easing。
window.STYLE = {
 "id": "low-poly",
 "name": "低多邊形／體素",
 "temperature": "中性·明亮",
 "positioning": "Three.js 決定性 3D：平面著色多邊形或方塊體素，像一個可以轉動的教具模型",
 "fits": [
  "地理（地形、板塊、水循環）",
  "自然（生態系、細胞結構）",
  "可拆解的結構模型"
 ],
 "avoid_for": [
  "語文字詞",
  "抽象理論"
 ],
 "benchmarks": [
  "Monument Valley",
  "Minecraft 教育版",
  "3D 可拆解互動模型（yihui-dev 清單）"
 ],
 "rationale": "3D 讓「看不到裡面」的東西變成可以拆開、轉過去看的模型；低多邊形把材質雜訊降到最低，學生只看形狀與關係。",
 "color": {
  "bg": "#EAF2F4",
  "surface": "#FFFFFF",
  "ink": "#1E2B33",
  "ink-2": "#4F6470",
  "primary": "#1F7F74",
  "accent": "#C4502F",
  "accent-2": "#B07D0E",
  "hl": "#FFE8A3"
 },
 "color_semantics": {
  "primary": "水、主要系統",
  "accent": "被拆出來的部件、熱",
  "accent-2": "土地、結構",
  "hl": "選取"
 },
 "type": {
  "display": {
   "family": "\"Chiron Hei HK\", \"Noto Sans TC\", sans-serif",
   "weight": 800
  },
  "body": {
   "family": "\"Noto Sans TC\", sans-serif",
   "weight": 400
  },
  "mono": "\"JetBrains Mono\", monospace",
  "hand": "\"Noto Sans TC\", sans-serif",
  "google": [
   "Chiron Hei HK:wght@500;800",
   "Noto Sans TC:wght@400;700",
   "JetBrains Mono:wght@500"
  ],
  "scale": {
   "h1": 88,
   "h2": 66,
   "h3": 48,
   "body": 38,
   "label": 28,
   "small": 24,
   "stat": 150,
   "breath": 116,
   "caption": 42
  },
  "lh_display": 1.15,
  "lh_body": 1.5,
  "ls_display": "0.02em",
  "ls_body": "0.03em"
 },
 "layout": {
  "safe": 96,
  "caption_zone": 170,
  "radius": 12,
  "stroke": 2,
  "offset": 0,
  "tilt": "0deg",
  "shadow": "0 24px 60px -24px color-mix(in oklab, var(--ink) 40%, transparent)",
  "tex_opacity": 0,
  "ink_width": 3,
  "cap_radius": 999,
  "composition": [
   "模型佔畫面中央 60%，標籤用引線拉到左右兩側",
   "地面陰影固定，模型轉動時陰影跟著",
   "HTML 標籤疊在 3D 上（three-kit 的 project()）"
  ]
 },
 "texture": [
  "tex-lowpoly"
 ],
 "components": [
  "card",
  "chip",
  "callout"
 ],
 "motion": {
  "ease": {
   "enter": "power3.out",
   "exit": "power2.in",
   "pop": "back.out(1.6)",
   "move": "power2.inOut",
   "draw": "power2.inOut"
  },
  "dur": {
   "enter": 0.6,
   "exit": 0.4,
   "pop": 0.45,
   "move": 1.2,
   "draw": 1.0,
   "hold": 0.7
  },
  "stagger": 0.06,
  "idle": "模型以 6°/秒緩慢自轉（有限角度）",
  "signature": [
   "爆炸圖拆解",
   "分階段組裝",
   "X 光透視"
  ]
 },
 "camera": {
  "establish": 1.0,
  "max_zoom": 2.2,
  "budget": "15 秒內 ≤2 次大運鏡",
  "moves": [
   "環繞模型 90°",
   "推進到被拆出的部件",
   "俯視切成剖面"
  ]
 },
 "camera_vocab": [
  {
   "move": "環繞 90°",
   "expresses": "換個角度看",
   "serves": "結構"
  },
  {
   "move": "推進到部件",
   "expresses": "就是這個",
   "serves": "細節"
  },
  {
   "move": "俯視剖面",
   "expresses": "切開來看",
   "serves": "內部"
  }
 ],
 "transition": {
  "default": "模型保留，鏡頭轉到另一面（共享元素）",
  "chapter": "模型縮小成地圖上的一個點"
 },
 "caption": {
  "bg": "color-mix(in oklab, var(--surface) 90%, transparent)",
  "ink": "var(--ink)",
  "kw": "var(--primary)",
  "world": "圓角白卡字幕，像博物館展示說明"
 },
 "sound": {
  "bgm": "柔和馬林巴＋環境音",
  "sfx_density": "2–3 個／10 秒",
  "sfx": [
   "部件滑開",
   "卡榫",
   "水流"
  ],
  "foley": [
   "部件滑開",
   "卡榫",
   "水流"
  ],
  "palette": "柔和馬林巴＋環境音"
 },
 "essence": [
  "平面著色多邊形或體素",
  "一個模型貫穿全片",
  "可以拆開、轉過去看",
  "標籤引線"
 ],
 "not": [
  "不是低多邊形 3D（沒有透視與打光）",
  "不是平面解說動畫（全部有等距深度）",
  "不是藍圖（色塊，不是藍底線稿）"
 ],
 "native_moves": [
  {
   "name": "爆炸圖拆解",
   "how": "部件沿法線方向滑開，留引線與標籤",
   "fits": [
    "器官",
    "地層",
    "機械結構"
   ]
  },
  {
   "name": "分階段組裝",
   "how": "從地基開始一層一層長出來",
   "fits": [
    "建築",
    "生態系",
    "演化"
   ]
  },
  {
   "name": "X 光透視",
   "how": "外殼變半透明線框，內部亮起",
   "fits": [
    "人體",
    "地球內部",
    "植物運輸"
   ]
  }
 ],
 "pitfalls": [
  {
   "issue": "用 requestAnimationFrame 自己跑時間",
   "fix": "three-kit 的 render(t) 只看時間，交給 render_seek"
  },
  {
   "issue": "headless 截圖全黑",
   "fix": "renderer 要 preserveDrawingBuffer: true，render_seek 用 --gl"
  },
  {
   "issue": "標籤跟著模型抖",
   "fix": "標籤位置每格由 project() 算，不用 CSS transition"
  }
 ],
 "variation": {
  "structures": [
   "外→內→功能",
   "組裝順序",
   "同一模型三種狀態"
  ],
  "openings": [
   "模型從地面長出",
   "鏡頭從遠方飛近",
   "一塊碎片旋轉"
  ],
  "endings": [
   "組好的模型自轉一圈",
   "拉遠到地圖",
   "拆開的部件排成一列"
  ]
 },
 "do": [
  "平面著色（flatShading）",
  "同一個模型貫穿全片",
  "標籤引線指到部件"
 ],
 "dont": [
  "寫實貼圖",
  "景深模糊",
  "粒子特效滿天飛"
 ],
 "board": "stage",
 "assets": {
  "icon": {
   "mode": "line",
   "stroke": 2,
   "cap": "round",
   "color": "ink",
   "accent": "primary",
   "source": "Lucide"
  },
  "photo": {
   "treatment": "none",
   "frame": "rounded",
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
   "label": "pill",
   "emphasis": "hl",
   "number": "stat",
   "quote": "card"
  },
  "avoid": [
   "寫實照片當背景",
   "3D 圖示",
   "emoji"
  ],
  "note": "真實照片只放在圓角卡裡當對照"
 },
 "detail": {
  "object": {
   "surface": "flat",
   "edge": "clean",
   "border": "none",
   "shadow": "soft",
   "grain": 0
  },
  "photo": {
   "mode": "color",
   "map": [
    "bg",
    "primary"
   ],
   "map_mix": 0,
   "tone": {
    "contrast": 1.05
   },
   "grain": 0,
   "edge": "rounded",
   "overlay": "none"
  },
  "illustration": {
   "mode": "palette",
   "tones": [
    "primary",
    "accent",
    "accent-2"
   ]
  }
 },
 "engine": "three"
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
