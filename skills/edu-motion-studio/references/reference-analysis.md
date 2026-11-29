<!-- SPDX-License-Identifier: AGPL-3.0-or-later
     Ported from OpenMontage (AGPL-3.0) @ 2e003e6 skills/meta/video-reference-analyst.md
     Modified by FW1201: Chinese teaching context, ref_analyze.py CLI, keep/change table, mapped to style cards. -->
# 參考影片分析：「我想做得像這支」

**什麼時候讀**：使用者貼了 YouTube／Shorts／Reels 網址或給了一支影片，說「做一支像這樣的」「照這個風格」「參考這支」。
**不是這份**：使用者說「幫我剪這支」「把這支切成短片」——那是剪輯，不是參考。

## 1. 先跑分析

```bash
python scripts/ref_analyze.py 參考.mp4 --out ref/                       # 本地檔（優先）
python scripts/ref_analyze.py 參考.mp4 --out ref/ --transcript 參考.srt   # 有字幕檔就附上，算語速
python scripts/ref_analyze.py "https://youtu.be/…" --out ref/            # 網址：yt-dlp 下載 ≤720p，只供分析
```

| 輸出 | 用途 |
|---|---|
| `reference-analysis.json` | 切點、每鏡頭長度與動態分類、節奏、色盤、每秒響度、靜默段、語速 |
| `contact.jpg`、`frames/NNN.jpg` | **一定要打開看**：腳本只給結構，畫面內容要靠你看圖判斷 |
| `reference-analysis.md` | 待填的骨架：五面向拆解＋保留／改變表 |

選用套件讓結果更準：`scenedetect[opencv]`（切點聯集、每鏡頭動態分類）、`numpy`（色盤）、`youtube-transcript-api`（YouTube 字幕）。沒裝也能跑，`doctor.py` 會列出。

**動態分類一定要看，不要猜**（`motion` 欄位）：
- 大多是 `animated_still`（一張圖推拉搖移）→ 我們用 Ken Burns＋圖層視差就做得到。
- 大多是 `motion_clip`（畫面內有東西在動）→ 要用程式動畫演出動作（`key_motion`、`SK.*`、3D 路線），不能只是推拉一張圖。
- 混合 → 標出哪幾段是哪一種。

## 2. 看圖填五面向（每個鏡頭群組）

每個面向都要填；**不適用就寫 N/A，不要留白**——留白是最常見的分析失誤，下游會不知道是「沒有」還是「忘了看」。

| 面向 | 要寫什麼 |
|---|---|
| 主體 | 是什麼、幾個、特徵；跨鏡頭怎麼變（揭示／消失／切換） |
| 主體動作 | 依時間順序的動作；互動方式 |
| 場景 | **疊字、圖形、字卡另列一層**；視角（俯拍、微距、螢幕錄影…）、場景、時間、動態元素 |
| 構圖與景別 | 景別（遠景／全景／中景／近景／特寫）、主體位置、前中後景、怎麼變化 |
| 鏡頭 | 速度（正常／慢動作／縮時）、高度、角度、運鏡（推、拉、搖、移、環繞） |

再寫 **它為什麼有效**：2–3 點，要具體（開場用什麼鉤子、節奏怎麼起伏、轉場的招牌手法、旁白語氣）。

## 3. 保留什麼／改變什麼

先給使用者看這張表再動手。教學影片通常**保留節奏與結構、改變主題與視覺**：

| 面向 | 參考影片 | 保留 | 改成 |
|---|---|---|---|
| 節奏 | 平均鏡頭 2.4 秒、每分鐘 25 刀 | ✓（國中生注意力） | 定義幕放慢到 4 秒，留閱讀時間 |
| 開場鉤子 | 反問句＋快速三連切 | ✓ | 換成「跟、對、給差在哪？」 |
| 視覺處理 | 3D 產品渲染 | ✗ | 紙張拼貼（vox-paper） |
| 色彩 | 黑底＋螢光綠 | 部分 | 保留單一強調色邏輯，換成學校識別色 |
| 旁白語速 | 4.8 字／秒 | ✗ | 3.6 字／秒（年級） |

## 4. 轉成方向板與分鏡

- 方向板邏輯 ④「照這支做」（`direction-boards.md`）：色盤 → `colors`（`style_apply.py` 會檢查對比度）、鏡頭長與切點密度 → `motion` 的停留與轉場時長、結構 → `storyboard.json` 的幕數與 `role` 骨架。
- 把參考影片的網址、作者與擷取日期記進 `facts.md`，片尾出處頁列為「節奏參考」。
- 語速差太多時，以年級為準，不以參考影片為準（`voice-tts.md` 語速表）。

## 5. 界線

- 只分析結構、節奏、色彩邏輯；**不複製畫面、角色、商標、音樂與台詞**。
- 下載的影片只放在 `ref/`、不進版控（加進 `.gitignore`），做完可刪。
- 遇到登入牆、機器人驗證就停，請使用者自行下載後給本地檔。
