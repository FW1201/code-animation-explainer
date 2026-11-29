<!-- SPDX-License-Identifier: AGPL-3.0-or-later
     Ported from OpenMontage (AGPL-3.0) @ 2e003e6 skills/meta/taste-direction.md and lib/delivery_promise.py
     Modified by FW1201: grade-level defaults, Chinese teaching context, mapped onto storyboard.json and style cards. -->
# Taste profile、交付承諾與分鏡體檢（②-1）

**什麼時候讀**：寫 `storyboard.json` 時（②），以及進方向板之前跑分鏡體檢時（②-1）。

## 1. taste_profile：三個旋鈕＋一句設計判讀

寫在 `storyboard.json` 頂層，**在挑風格卡之前**決定。它說明後面每個選擇「為什麼」，也讓 `variation_check.py` 能檢查。

```json
"taste_profile": {
  "design_read": "國二語文課：安靜、清楚、可信；三個介詞是主角，畫面不搶旁白",
  "visual_variance": 3,
  "motion_intensity": 4,
  "information_density": 3,
  "palette_discipline": "紙色底、墨色字、一個強調色只給正在講的那個字",
  "layout_variation": "比較幕用左右分割，定義幕用單一主角置中，兩種交替",
  "anti_patterns": ["整頁條列", "每幕都淡出淡入", "AI 紫色漸層"]
}
```

| 旋鈕（1–10） | 低 | 中 | 高 |
|---|---|---|---|
| `visual_variance` 畫面變化 | 同一套版面語法反覆用 | 有 2–3 種場景家族輪替 | 每個段落可以換一種視覺模式（要有共同錨點：字型、色票、hero） |
| `motion_intensity` 運動強度 | 安靜停留、小轉場 | 清楚的動作重點與揭示 | 快節奏、頻繁換方向 |
| `information_density` 資訊密度 | 一個畫面一個概念 | 主概念＋補充細節 | 密集圖表、多層標註 |

旋鈕之間的關係：
- **高運動＋低密度** → 短而有力的動作段落，不是密集圖表。
- **低運動＋高密度** → 畫面穩定、圖表逐步長出、留足閱讀時間（`read_check.py`）。
- **高變化** → 場景家族之間要有更強的錨點：hero element、字型、色票或聲音母題。

### 依年級的預設值（使用者沒特別要求時）

| 觀眾 | variance | motion | density | 每幕畫面字數上限（`variation_check.py`） |
|---|---|---|---|---|
| 國小低年級 | 3 | 6 | 2 | ≈ 20 字 |
| 國小中高年級 | 4 | 5 | 3 | ≈ 20 字 |
| 國中 | 5 | 5 | 4 | ≈ 45 字 |
| 高中 | 5 | 4 | 5 | ≈ 45 字 |
| 大學、研究生、教師研習 | 4 | 3 | 7 | ≈ 90 字 |
| 短影音 9:16 | 6 | 7 | 2 | ≈ 20 字 |

### design_read 寫法

好的判讀是具體的，綁著觀眾、平台、科目：
- 「國小自然：好奇、有手感；讓看不見的水循環變得摸得到」
- 「研究所方法論：冷靜、精準、低裝飾；證據要讀得清楚」

不好的判讀只有形容詞：「現代、簡潔」「有質感」「電影感」。

**換題目測試**：把標題換成別的主題，這份 taste_profile 還能原封不動用嗎？能的話就太空泛，重寫。

### 旋鈕怎麼往下游傳

| 階段 | 旋鈕影響什麼 |
|---|---|
| ② 分鏡 | 版面輪替依 `visual_variance`；`on_screen` 字數守 `information_density`；轉場與運鏡依 `motion_intensity` |
| ②-2 方向板 | 三張板都要符合同一份 taste_profile；它不是讓你挑風格的理由，是檢查風格對不對的尺 |
| ⑤ 畫面 | 停留時間與切點節奏對應 motion；不加違反 design_read 的裝飾 |
| ⑦ 檢查 | 評審對照 design_read 和 anti_patterns |

### 反預設清單（寫分鏡時就要避開）

- 沒有主題理由的 AI 紫色漸層、企業藍。
- `visual_variance` ≥ 4 卻每次都用同一種轉場。
- 動得太兇，讓旁白更難跟上。
- `information_density` ≤ 4 卻塞滿標註。
- 整幕純文字條列（除非 design_read 明說是文字敘事，例如 `kinetic-type` 風格）。
- 教軟體操作卻從沒出現真實介面。

## 2. 交付承諾（delivery_promise）

寫在 `storyboard.json` 頂層，**提案時鎖定**。後面做不到時要停下來問使用者，**不可以默默降級**（例如承諾「操作示範」卻改成只放幾張截圖）。

| 值 | 承諾什麼 | 不可接受的降級 |
|---|---|---|
| `teacher_explainer` | 老師講解：概念用畫面演出來、配音帶著走 | 退成字卡＋配音 |
| `motion_led` | 畫面運動本身就是內容 | 退成靜態圖＋Ken Burns |
| `data_explainer` | 數字有出處、圖表會動 | 編造數字、沒有出處的圖 |
| `screen_demo` | 真實介面、游標、步驟對齊旁白 | 用示意圖取代真實畫面 |
| `source_led` | 真實照片／影片片段為主 | 用生成或手畫取代真實素材 |
| `interactive` | 學生自己操作變因 | 變成只能看的影片 |
| `hybrid` | 混合：在 `_notes` 寫清楚哪幾幕是哪一種 | 未說明就混 |

## 3. ②-1 分鏡體檢（gate：`storyboard-review.md`）

寫完 `storyboard.json`、**進方向板之前**跑：

```bash
python scripts/slideshow_risk.py storyboard.json     # 平均 < 3.0 且任一維度 < 4.5
python scripts/variation_check.py storyboard.json    # 0 項違規
```

| 檢查 | 看什麼 | 不通過時怎麼改 |
|---|---|---|
| 反投影片評分（6 維度） | 重複、裝飾性畫面、沒有理由的運動、鏡頭意圖、文字為主、電影感撐不起來 | 依報告列出的幕號改分鏡卡：補 `visual_intent`＋`key_motion`、把字卡改成用畫面演、換景別與轉場 |
| 變化檢查（11 項） | 景別、靜態鏡頭、高點、空話、轉場、hero 貫穿、taste_profile 字數、delivery_promise | 照 `→` 建議修；空話改成看得到的描述 |

把兩份報告的結果（分數、違規數、怎麼改的）寫進 `storyboard-review.md`。**有刻意保留的違規**（例如整支片在同一張畫布上平移，轉場本來就都是平移）就在 gate 檔寫明理由，並用 `--max-violations N` 跑一次留紀錄。使用者說「直接做」也一樣要跑，這兩支只要幾秒。

### 欄位怎麼被讀

| 腳本讀的欄位 | 意思 |
|---|---|
| `shot` | 取第一個景別詞：大遠景／遠景／全景／中景／中近景／近景／特寫／大特寫（或 WS／MS／CU） |
| `camera` | 空白、「靜止」「固定」「停住」＝沒有運鏡 |
| `visual_intent`＋`key_motion` | 兩個都寫了才算有鏡頭意圖 |
| `task`、`role` | 這一幕在教什麼 |
| `native_move`（或 `hero_moment: true`） | 這一幕是視覺高點 |
| `on_screen`、`assets`、`hero_state` | 判斷是不是「文字為主」的幕 |
| `composition`、`transition_out` | 版面與轉場有沒有重複 |
| `lighting` | 只有 3D／電影感風格才檢查 |
