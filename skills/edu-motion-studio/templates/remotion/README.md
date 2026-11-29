# Remotion 範本（edu-motion-studio）

同一張風格卡、同一份分鏡，換 Remotion 引擎出片。適合多幕、元件化、已經熟 React 的人；最低門檻仍是單一 HTML＋GSAP。

## 1. 產生 props.json

```bash
python ../../scripts/style_to_remotion.py --style style/tokens.json --storyboard storyboard.json \
  --captions captions/ --vo vo/ --scan src/ --audio mix.wav --out props.json
```

- `theme`：風格卡 tokens（色彩、字型、字級、版面、動態時長、字幕樣式）。
- `scenes`：每幕的 `start／dur`（來自 `captions/timeline.json`，沒有就用 `duration_sec`）、`on_screen`、`hero_state`、`key_motion`。
- `scenes[].anchors`：`--scan` 掃到的 `AT("關鍵字")` 預先換成秒數。
- `cues`：字幕；`keywords` 變色的詞。

## 2. 開發、截圖、渲染

```bash
npm install
npm run studio                       # 瀏覽器預覽
npm run still                        # 截一格檢查（out/still.png）
npm run render                       # 出片 out/video.mp4
```

雲端或沒有 Chrome 的環境加 `--browser-executable=/path/to/chromium`。音檔放在 `public/`。

## 3. 寫真正的畫面

`SceneCard` 只把 `on_screen` 排出來，是**起點不是成品**（全片都用它，`slideshow_risk.py` 會判成投影片）。照分鏡卡為每一幕寫元件：

```tsx
// src/scenes/S1.tsx
import { useProgress, useTheme } from '../Explainer';
export const S1 = ({ scene }) => {
  const th = useTheme();
  const p = useProgress(scene.anchors['主語'] - scene.start, th.motion.move);   // 錨定配音
  return <svg>…箭頭由主語射向對象，長度 = p…</svg>;
};
```

再在 `Root.tsx` 把 `sceneComponents={{ s1: S1 }}` 傳給 `<Explainer>`。顏色、字型、時長一律從 `useTheme()` 取，不寫死。
