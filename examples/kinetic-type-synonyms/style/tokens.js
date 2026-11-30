// 動態排版（字是主角） — 由 style_apply.py 產生。動態參數一律從這裡拿，不要在場景裡寫死秒數與 easing。
window.STYLE = {
 "id": "kinetic-type",
 "name": "動態排版（字是主角）",
 "temperature": "大膽",
 "positioning": "字本身就是 hero：逐字、逐部件進場，字的大小、位置、筆順就是意思",
 "fits": [
  "國語文字詞、近義詞比較",
  "華語文（TOCFL）語法點",
  "詩詞朗讀",
  "短影音 9:16 金句"
 ],
 "avoid_for": [
  "資料密集的統計",
  "需要真實照片佐證的議題"
 ],
 "benchmarks": [
  "Saul Bass 片頭",
  "NextCore 式心理學解說（yihui-dev 清單）",
  "awesome-opus-5-5-video-styles：typography 配方（CC BY 4.0）"
 ],
 "rationale": "語文課的內容就是字：讓字移動、對比、拆部件，比配插圖更直接；這是唯一允許「文字為主」的風格，slideshow_risk 的文字維度在這裡要搭配 key_motion 才不算 PPT。",
 "color": {
  "bg": "#F3EFE6",
  "surface": "#FFFFFF",
  "ink": "#141414",
  "ink-2": "#5A5650",
  "primary": "#D7263D",
  "accent": "#1B4DE4",
  "accent-2": "#0F8B5F",
  "hl": "#FFE45C"
 },
 "color_semantics": {
  "primary": "正在講的那個字",
  "accent": "對照組",
  "accent-2": "例句裡的搭配詞",
  "hl": "螢光筆"
 },
 "type": {
  "display": {
   "family": "\"Noto Serif TC\", serif",
   "weight": 900
  },
  "body": {
   "family": "\"Noto Sans TC\", sans-serif",
   "weight": 500
  },
  "mono": "\"JetBrains Mono\", monospace",
  "hand": "\"LXGW WenKai TC\", serif",
  "google": [
   "Noto Serif TC:wght@400;900",
   "Noto Sans TC:wght@500;900",
   "LXGW WenKai TC:wght@400;700"
  ],
  "scale": {
   "h1": 140,
   "h2": 96,
   "h3": 64,
   "body": 44,
   "label": 30,
   "small": 26,
   "stat": 260,
   "breath": 200,
   "caption": 46
  },
  "lh_display": 1.05,
  "lh_body": 1.5,
  "ls_display": "0",
  "ls_body": "0.04em"
 },
 "layout": {
  "safe": 96,
  "caption_zone": 170,
  "radius": 0,
  "stroke": 3,
  "offset": 0,
  "tilt": "0deg",
  "shadow": "none",
  "tex_opacity": 0.08,
  "ink_width": 4,
  "cap_radius": 0,
  "composition": [
   "一個大字佔畫面 40–60%，其他字退成小字",
   "對照組永遠在同一條基線上",
   "9:16 時字從上往下排，字幕放字的下方"
  ]
 },
 "texture": [
  "tex-paper"
 ],
 "components": [
  "callout",
  "chip"
 ],
 "motion": {
  "ease": {
   "enter": "expo.out",
   "exit": "power3.in",
   "pop": "back.out(2)",
   "move": "expo.inOut",
   "draw": "power2.inOut"
  },
  "dur": {
   "enter": 0.45,
   "exit": 0.3,
   "pop": 0.35,
   "move": 0.7,
   "draw": 0.8,
   "hold": 0.6
  },
  "stagger": 0.04,
  "idle": "主字基線上下 2px 呼吸（有限次數）",
  "signature": [
   "逐字砸入、對齊基線",
   "字拆成部件再合起來",
   "同一個字換位置＝換用法"
  ]
 },
 "camera": {
  "establish": 1.0,
  "max_zoom": 3.0,
  "budget": "15 秒內 ≤3 次",
  "moves": [
   "推進到字的部件",
   "跟著句子橫移"
  ]
 },
 "transition": {
  "default": "上一幕的主字縮小變成下一幕的標題（共享元素）",
  "chapter": "一個字放大到滿版變成底色"
 },
 "caption": {
  "bg": "transparent",
  "ink": "var(--ink)",
  "kw": "var(--primary)",
  "world": "字幕就是畫面的一部分：同字體、不加底條"
 },
 "sound": {
  "bgm": "低頻鼓點＋木魚（字砸入時）",
  "sfx_density": "3–5 個／10 秒",
  "sfx": [
   "字砸入悶響",
   "翻紙",
   "筆尖點"
  ],
  "foley": [
   "字砸入悶響",
   "翻紙",
   "筆尖點"
  ],
  "palette": "低頻鼓點＋木魚（字砸入時）"
 },
 "do": [
  "一次只讓一個字是主角",
  "字的位置有語法意義（主語左、對象右）",
  "大字一定有動作，不靜止超過 2 秒"
 ],
 "dont": [
  "整頁條列",
  "同時三種以上字重",
  "字只淡入淡出"
 ],
 "board": "editorial",
 "essence": [
  "字是 hero，畫面幾乎只有字",
  "大小反差極大（260 vs 26）",
  "位置＝意義",
  "逐字、逐部件進場"
 ],
 "not": [
  "不是資料新聞（大膽、強對比，不安靜）",
  "不是 Vox 拼貼（排版本身是主角，不靠截圖）"
 ],
 "native_moves": [
  {
   "name": "同位替換",
   "how": "句子不動，只把「跟」換成「對」，看語意怎麼變",
   "fits": [
    "近義詞",
    "語法替換",
    "病句修改"
   ]
  },
  {
   "name": "部件拆解",
   "how": "字拆成部首與部件，滑開再合起來",
   "fits": [
    "字形",
    "形聲字",
    "識字教學"
   ]
  },
  {
   "name": "基線對照",
   "how": "兩個字在同一條基線上，對照組變灰",
   "fits": [
    "比較",
    "對比",
    "辨析"
   ]
  }
 ],
 "camera_vocab": [
  {
   "move": "推進到部件",
   "expresses": "看這一筆",
   "serves": "字形"
  },
  {
   "move": "沿句子橫移",
   "expresses": "讀下去",
   "serves": "例句"
  },
  {
   "move": "拉遠看全句",
   "expresses": "整句意思",
   "serves": "統整"
  }
 ],
 "pitfalls": [
  {
   "issue": "字只是淡入淡出",
   "fix": "每次進場都要有方向與落點（砸入、滑入、拆開）"
  },
  {
   "issue": "中文標點在大字級跑到行首",
   "fix": "標點用 .t-h1 內的 nowrap 片段或不出現"
  },
  {
   "issue": "slideshow_risk 判成文字為主",
   "fix": "每幕寫 key_motion＋hero_state，讓「字在做事」"
  }
 ],
 "variation": {
  "structures": [
   "一個字三種用法",
   "病句→修正",
   "詩句逐字慢讀"
  ],
  "openings": [
   "一個字砸在畫面中央",
   "一句話裡一個字亮起",
   "空白頁上的筆尖"
  ],
  "endings": [
   "三個字並排定格",
   "字縮回句子裡",
   "一個字放大成底色"
  ]
 },
 "assets": {
  "icon": {
   "mode": "none",
   "stroke": 0,
   "cap": "round",
   "color": "ink",
   "accent": "primary",
   "source": "不用圖示"
  },
  "photo": {
   "treatment": "none",
   "frame": "none",
   "allowed": false,
   "tones": [
    "bg",
    "ink"
   ]
  },
  "illustration": {
   "recolor": true,
   "max_colors": 2
  },
  "chart": {
   "axis": "ink-2",
   "grid": "none",
   "mark": "bar",
   "label": "label"
  },
  "text": {
   "label": "plain",
   "emphasis": "color",
   "number": "stat",
   "quote": "rule"
  },
  "avoid": [
   "照片",
   "圖示",
   "插畫裝飾"
  ],
  "note": "這個風格不用照片；需要語境就用例句"
 },
 "detail": {
  "object": {
   "surface": "flat",
   "edge": "clean",
   "border": "none",
   "shadow": "none",
   "grain": 0
  },
  "photo": {
   "mode": "map",
   "map": [
    "bg",
    "ink"
   ],
   "map_mix": 1,
   "tone": {
    "contrast": 1.2
   },
   "grain": 0,
   "edge": "none",
   "overlay": "none"
  },
  "illustration": {
   "mode": "mono",
   "tones": [
    "ink"
   ]
  }
 },
 "graphic_only": [
  "hl"
 ]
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
