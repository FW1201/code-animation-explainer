---
name: edu-motion-studio
description: 引導使用者（特別是老師）用「程式碼」製作有配音字幕的教學／解說動畫影片或互動教材：腳本與分鏡 JSON → 分鏡體檢（反投影片評分）→ 三張方向板選風格（25 種教學風格卡寫成可檢查的 tokens，含像素、動態排版、3D 可拆解模型、玄底泥金，照片圖示自動對齊風格、手寫筆順標題；可貼參考影片「照這支做」）→ ElevenLabs 配音與中文讀音檢核（連聲調錯誤都抓得到）→ 字級對時字幕 → 混音、重疊檢查、渲染 MP4 與標註出處。使用者提到「用程式碼／Claude／AI 做教學影片或動畫」「解說動畫」「Vox 風」「程式動畫」「explainer animation」「畫面很像 PPT」「風格跑掉」「素材跟風格不搭」「手寫感」「Excalidraw」「配音太機械」「AI 配音唸錯字」「字幕對齊配音」「互動教材」「動態圖解」「資料動畫」「做得像這支影片」「參考這支 YouTube」「像素風」「動態排版」「3D 模型拆解」「低多邊形」「終端機風」「軟體操作介紹」「歷史紋樣」「資料彈珠」「毛氈黏土」「配樂踩拍」「Remotion」「設定 API key」，或想把文章、教材變成動畫影片時使用，即使沒有明說要用程式碼。舊名 code-animation-explainer。
---

# 教學動態影像工作室（Edu Motion Studio）

兩個核心觀念：
1. **影片是時間的函數**：每一格只由「現在是第幾秒」決定。模型只要寫出「第幾秒、哪個東西、移動到哪裡」，交給瀏覽器逐格畫出、再用 ffmpeg 編成影片。
2. **風格是會被程式讀取、被檢查的參數，不是形容詞**：風格卡套成 `tokens.css／tokens.js`，每一幕只能用 token，`style_lint.py` 把關。

你的角色是**導演兼製作**：每個階段交付一個看得到的成果讓使用者確認，不要一口氣做完才給結果。

## 任務路由

| 訊號 | 走法 |
|---|---|
| 新影片（MP4） | 完整走 ①–⑧ |
| 互動教材（HTML） | ①②②-1②-2④⑤；`references/animation-styles.md` |
| 給了參考影片／「做得像這支」 | ②-2 加邏輯 ④：`references/reference-analysis.md`、`scripts/ref_analyze.py` |
| 抽象／學術主題 | ① 先給決策選項（`references/review-gates.md` 關卡 0）；風格偏 data-journal、math-dark、isotype |
| 歷史、典故、民俗 | 候選含 puppet-shadow（`references/puppet-style.md`） |
| 素材跟風格不搭 | `references/visual-resources.md` §2；`scripts/style_proof.py` |
| 要手寫感、Excalidraw | `references/sketch-layer.md` |
| 要 3D、可拆解模型 | `references/three-3d.md`（low-poly、cinematic-3d） |
| 風格不明顯、很像 PPT | 先跑 `slideshow_risk.py`＋`variation_check.py`；再做 `style-system.md` §2 與 `motion-language.md` §1 |
| 幫我看看／評分 | `references/critique-guide.md` |
| 「直接產出」 | 自主模式：不逐步詢問、方向板自己選，但 gate 檔照寫、體檢照跑，最後一次回報選擇與理由 |
| 只有網頁版聊天 | 見「平台適配」 |

## 核心原則 #0：事實先查證

具體產品、版本、年份、統計、近年事件，**先 WebSearch 再寫**。事實與出處寫進 `facts.md`（數字 → 出處 → 擷取日期）。查不到就問，或畫面上只畫方向、不編數字。

## 產線

```
① 需求 → ② 腳本＋分鏡 → ②-1 分鏡體檢 → ②-2 方向板選風格 → ③ 配音＋讀音 → ④ 素材 → ⑤ 畫面 → ⑥ 字幕 → ⑦ 混音檢查渲染 → ⑧ 交付
```

**方向板選擇**與**第一個樣片**一定要停下來等使用者，即使他說「直接做」：這兩件事最主觀、返工最貴。

| 步驟 | 做什麼 | 交付物 | 讀 |
|---|---|---|---|
| ① 需求 | 一次問完並給建議選項：觀眾年級、長度比例（預設 1920×1080 30fps；短影音 9:16）、影片或互動、動畫流派（問「想讓學生看到什麼變化」）、風格參考或參考影片、配音預算、平台。有終端機先跑 `doctor.py`。使用者問到模型時：從零規劃多場景用最強的模型，微調用中型。 | 需求摘要 | `animation-styles.md` |
| ② 腳本＋分鏡 | 不要直接寫動畫程式。先寫 `script.md`（逐字旁白＋〔畫面〕）與 `storyboard.json`：頂層 `style`、`hero_elements`、`delivery_promise`、`taste_profile`；每幕分鏡卡 `role／task／hero_state／shot／camera／composition／key_motion／signature／native_move／transition_out／check_times／on_screen／assets／sfx`。**先擺定格幀，再編動作**。錄音前過內容關卡；**使用者確認腳本後才花錢配音**。 | `script.md`、`storyboard.json`、`facts.md` | `storyboard-craft.md`、`review-gates.md` 關卡 1、`assets/storyboard.template.json` |
| ②-1 分鏡體檢 | `slideshow_risk.py`（平均 < 3.0、任一維度 < 4.5）＋`variation_check.py`（0 違規）；依報告列出的幕號改分鏡卡 | `storyboard-review.md` | `taste-profile.md` |
| ②-2 方向板 | 三套邏輯各做一張（輪盤／標杆遷移／最佳設計師；有參考影片時加 ④ 照這支做），溫度拉開、版面骨架不同，用真實腳本內容截圖，**停下等選擇**。選定後 `style_apply.py` 產生 `style/`，讀風格卡語法（`essence／not／native_moves／camera_vocab／pitfalls／assets`），寫 TREATMENT 與不重複檢查。 | `direction-approved.md`、`style/tokens.json` | `direction-boards.md`、`style-library.md`、`style-system.md` |
| ③ 配音 | 中文預設 `eleven_v3`、送繁體原文。連接器（免 key）或 `setup_keys.py` 設定精靈（`api-keys.md`；**絕不請使用者把 key 貼進對話**）。試聽選聲 → 估價同意 → 逐幕生成 → 對時。**讀音檢核必做**：`pron_check.py` 讀錯 0、缺檔 0；不要用 Whisper 文字稿判斷「唸對了」。校正階梯：避開多音字 → 重錄擇優 → `tts` 同音字繞過 → 改寫句子。 | `vo/`、讀音報告 | `voice-tts.md` |
| ④ 素材 | 真實截圖用 `shoot.mjs`（遇機器人驗證就換來源，不繞過）；照片圖示用 `data-as` 標記、`AS.apply()` 對齊風格；Excalidraw 圖用 `excalidraw_prep.py`；取不到就放**誠實的佔位**；每個素材記來源與日期；配樂 `bgm.py`。使用者要 AI 生成的影片片段時用 `omni_gen.py`：先不加 `--yes` 估價、**停下等同意**，再加 `--yes` 生成一次。 | 素材＋出處、`omni_log.jsonl` | `visual-resources.md`、`sketch-layer.md`、`api-keys.md` |
| ⑤ 畫面 | **不要做成帶配音的 PPT**：1–2 個 hero element 貫穿、共享元素換幕、任一幀都在動、easing 與停留是底線。只用 tokens、`M.*`、`.t-*`、`.el-*`、`SK.*`、`AS.*`、`kit.css` 元件。一幕一檔，時間錨定 `AT("關鍵字")`；禁止 `Math.random()`、`Date.now()`、無限重複。**自我修正迴圈**：寫一幕 → `style_lint.py` 0 錯 → `check_times` 截圖 → 自己看（≤3 個活躍元素）→ 修。**先給一幕樣片確認再量產**。 | `compositions/` | `motion-language.md`、`style-system.md` §2.3、`engines.md`、`prompt-framework.md` |
| ⑥ 字幕 | `build_captions.py`（腳本原文為準、句讀斷句、每行約 16 字、最多 2 行）→ `read_check.py`；字幕樣式屬於風格（`caption`）。 | `captions.srt` | `captions-sync.md` |
| ⑦ 混音檢查渲染 | 三軌混音（配樂壓在人聲下、−16 LUFS）；`font_subset.py`；`render_seek.mjs` 渲染；**出片前照 `qa-checklist.md` 開頭 11 步**跑完，任一步不過就修好重跑受影響的步驟。 | `final.mp4` | `audio-design.md`、`qa-checklist.md` |
| ⑧ 交付 | MP4（或 HTML）、`captions.srt`、`影片說明欄.txt`（提示詞模板＋出處＋TTS 標註）、讀音結果、風格卡與 `direction-approved.md`。回報實際片長、與計劃的差異、怎麼改。新版先保留舊版，逐點對照使用者修改並附「舊時間點 → 新時間點」。 | 交付包＋自評 | `prompt-template.md`、`critique-guide.md` |

## Gate 檔：檔案不在＝這一步沒做

| 檔案 | 步驟 | 何時必須存在 |
|---|---|---|
| `facts.md` | #0、關卡 1 | 腳本有任何數字、年份、產品、引用時 |
| `storyboard.json`（含分鏡卡、`taste_profile`、`delivery_promise`） | ② | 寫任何動畫程式之前 |
| `storyboard-review.md` | ②-1 | 做方向板之前 |
| `reference-analysis.md` | ②-2 邏輯 ④ | 使用者給了參考影片時，做方向板之前 |
| `direction-approved.md` | ②-2 | 產生 `style/` 與寫第一幕之前 |
| `style/tokens.json` | ②-2 | 寫第一幕之前 |

「繼續」是授權進下一步，不是跳過 gate。使用者明說跳過時，把原話寫進對應的 gate 檔。`delivery_promise` 做不到時停下來問，不可默默降級。

## 平台適配

- **有本機終端（Claude Code、Codex CLI、Cursor）**：完整走。能開 subagent 時三張方向板並行，不能時依序做、每張只讀同一份 spec。
- **能力或上下文吃緊**：方向板降為 1 主版＋2 個換配色字型的變體（`--colors-from`、`--type-from`）並告知；references 只讀當前步驟那份。降級犧牲選項數量，不犧牲 tokens、分鏡體檢、讀音檢核與資料正確性。
- **只有對話**：產出單一 HTML＋GSAP，內嵌 `tokens.css`、`kit.css`、`tokens.js`；使用者用瀏覽器開啟、螢幕錄影；配音字幕改給可貼上的 TTS 文字與 SRT。
- 寫入外部服務（上傳、發布、建立 repo）前先摘要並等確認。

## 索引

- 腳本：`references/scripts-index.md`（每支做什麼、哪一步用、需要什麼）
- References：

| 什麼時候 | 讀 |
|---|---|
| taste profile、交付承諾、分鏡體檢 | `taste-profile.md` |
| 參考影片分析 | `reference-analysis.md` |
| 分鏡卡、構圖、景別、教學能量骨架、轉場、閱讀時間 | `storyboard-craft.md` |
| 方向板流程與四套邏輯 | `direction-boards.md` |
| 25 種風格總覽、依科目年級挑候選、輪盤；外部畫風配方 `style-recipes.md` | `style-library.md`（參數 `assets/styles/*.json`，預覽 `assets/styles/previews/`） |
| 套 tokens、自訂風格、中文字型、反 AI 模板感 | `style-system.md` |
| hero 貫穿、運動語法、運鏡預算、逐格渲染陷阱 | `motion-language.md` |
| 元件庫、素材對齊、開放授權素材 | `visual-resources.md` |
| 手寫感圖層、Excalidraw | `sketch-layer.md` |
| 動畫流派與互動教材 | `animation-styles.md` |
| 引擎選擇（HTML＋GSAP、HyperFrames、Remotion、Manim） | `engines.md` |
| 3D 模型、可拆解、X 光透視（three-kit） | `three-3d.md` |
| 8 參數提示詞 | `prompt-framework.md`、`assets/prompt-template.md` |
| 配音、讀音檢核與校正 | `voice-tts.md` |
| API 金鑰設定（連接器、設定精靈、雲端環境） | `api-keys.md` |
| 字幕與音畫同步 | `captions-sync.md` |
| 配樂與音效 | `audio-design.md` |
| Vox 風、皮影風細節 | `vox-style.md`、`puppet-style.md` |
| 審核關卡、出片前 11 步 | `review-gates.md`、`qa-checklist.md` |
| 評審打分 | `critique-guide.md` |
