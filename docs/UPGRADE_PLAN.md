# edu-motion-studio v3 升級計劃（舊名 code-animation-explainer）

> 狀態：**第一輪、第二輪完成**。Omni 影片素材生成 `omni_gen.py` 已加入（Veo 不再列入）。未完成：Omni 素材接進合成流程、繪本彩色鉛筆變體。

## 0. 已確認的決策

| 項目 | 決定 |
|---|---|
| OpenMontage 使用方式 | **改授權為 AGPL-3.0，直接移植程式碼** |
| 新增風格卡 | 像素 8-bit、動態排版、低多邊形／體素＋電影感 3D、復古終端＋產品 UI |
| 吸收 OpenMontage 機制 | 反投影片評分器、參考影片分析、Taste profile 三旋鈕、Remotion 引擎範本 |
| 畫風圖鑑提示詞 | 只收 12 段風格配方＋每類 2–3 個精選案例連結（CC BY 4.0 標註） |
| 第三個參考 yihui-dev/awesome-opus5-5-videos（MIT） | 納入：3D 可拆解互動模型、玄底泥金＋紋樣演進、資料實體化／物理沙盒、彩色鉛筆繪本＋毛氈黏土、配樂節拍格線切點 |
| 專案與 skill 名稱 | 改名為 `edu-motion-studio`（repo 由維護者在 GitHub Settings 改名；skill 資料夾與 `name` 已改，README 附升級步驟） |
| 上一輪盤點的問題 | 全部納入（SKILL.md 瘦身、清理舊腳本、範例不足、無測試／CI） |

來源版本鎖定（寫進 NOTICE）：
- OpenMontage `2e003e65fa99a0f329478a2c1cdcf26bc481933a`（AGPL-3.0）
- awesome-opus-5-5-video-styles `66740f923b09546a6da7f7b4fbb63a8b74c227e3`（CC BY 4.0）
- awesome-opus5-5-videos `92aee2f586ac0715cb3cbcb6384834f98a33383d`（MIT；703 條，其中 293 條與上一份重複）

---

## Phase 1：授權與出處（先做，其他 Phase 的前提）

| 檔案 | 變更 |
|---|---|
| `LICENSE` | MIT → AGPL-3.0 全文；版權人維持 Kevin Wu (FW1201) |
| `NOTICE.md`（新） | 列出 OpenMontage（AGPL-3.0，移植檔案清單＋commit）、畫風圖鑑（CC BY 4.0，配方出處）、Rough.js（MIT）、hanzi 資料（Arphic PL）、字型 OFL |
| 移植檔案檔頭 | 每支移植的檔案加 `Ported from OpenMontage (AGPL-3.0) <commit>/<path>, modified by FW1201` |
| `README.md` | 授權徽章改 AGPL；說明「教學使用、修改後再發布須開源」的白話解釋 |

⚠ 影響：之前用 MIT 拿走的人不受影響；之後的版本，別人改了再發布必須同樣開源。tw-edu-skills 若要引用本 skill 的程式碼，也會受 AGPL 約束（只連結不受影響）。

## Phase 2：清理技術債（上一輪點出的問題）

1. **SKILL.md 瘦身**：目標 ≤ 120 行（目前約 200 行）。
   - 保留：核心觀念、任務路由表、產線總覽、每步「做什麼＋交付物＋讀哪份 reference」、Gate 檔、平台適配。
   - 移出：腳本索引 → `references/scripts-index.md`；③配音與⑤畫面的細則已在 references 裡，只留一行路由。
2. **刪除** `scripts/verify_vo.py`（已被 `pron_check.py` 取代），並同步更新 `doctor.py`、README 與 SKILL.md 中的引用。
3. **合併** `bgm.py` + `bgm_qin.py` → `bgm.py --mode general|qin`（行為不變，舊參數保留相容）。
4. `doctor.py` 加入新路線的檢查（Remotion：Node 版本；參考影片：ffmpeg / yt-dlp / scenedetect；3D：Chromium WebGL）。

## Phase 3：分鏡品質關卡（OpenMontage 移植）

| 新檔 | 來源 | 改寫重點 |
|---|---|---|
| `scripts/slideshow_risk.py` | `lib/slideshow_risk.py` | 輸入改吃我們的 `storyboard.json`（`shot / camera / key_motion / hero_state / on_screen / task` 對應它的 6 維度）；CLI 輸出分數＋逐幕問題；≥ 3.0 判 revise、≥ 4.0 判 fail |
| `scripts/variation_check.py` | `lib/variation_checker.py` | 檢查構圖／景別／轉場重複；GENERIC_PHRASES 加中文空話清單（「精彩」「震撼」「打造」「全方位」…） |
| `references/taste-profile.md` | `skills/meta/taste-direction.md` | 三旋鈕 `visual_variance / motion_intensity / information_density`（1–10）；**依年級給預設值**（國小：低密度、中運動；研究生：高密度、低運動） |
| `assets/storyboard.template.json` | — | 頂層加 `taste_profile`、`delivery_promise`（移植 `delivery_promise.py` 的類型：teacher_explainer / data_explainer / screen_demo…，鎖定後不得默默降級） |

產線變更：② 腳本＋分鏡之後新增 **②-1 分鏡體檢**：`slideshow_risk.py` < 3.0 且 `variation_check.py` 零錯誤，才進入方向板。新增 gate 檔 `storyboard-review.md`。`qa-checklist.md` 的 10 步中加入這兩支。

## Phase 4：參考影片分析（OpenMontage 移植）

- `scripts/ref_analyze.py`：把 `video_analyzer.py`、`scene_detect.py`、`frame_sampler.py`、`transcript_fetcher.py`、`audio_energy.py` 抽成**獨立 CLI**（拿掉 `base_tool` / `tool_registry` 框架依賴）。
  - 輸入：本地影片（優先）或 YouTube 連結（yt-dlp，僅供分析、不下載保存）。
  - 輸出 `reference-analysis.json`：鏡頭切點與平均鏡頭長、每鏡頭關鍵幀、逐字稿、語速、音量起伏曲線、色盤抽取。
- `references/reference-analysis.md`：移植 `video-reference-analyst.md`，改寫成「**保留什麼／改變什麼**」表格流程。
- 方向板新增**第四套邏輯「照這支做」**：從分析結果長出一張風格卡（色盤 → tokens、鏡頭長 → `motion` 參數、節奏 → 分鏡骨架）。
- 守則：只分析結構與節奏，不複製畫面、角色、音樂；寫進 `facts.md` 參考來源。

## Phase 5：新風格卡 × 9（兩份畫風清單延伸）

每張都完整做：風格卡 JSON（參數層＋風格語法：essence / not / native_moves / camera_vocab / pitfalls / assets / detail / caption）、`style_lint` 通過、預覽圖、真實素材校樣、`style_catalog.py --render` 更新。

| 新卡 id | 對應圖鑑類別 | 教學定位 | 技術要點 |
|---|---|---|---|
| `pixel-8bit` | 像素 | 國小、遊戲化闖關、程式入門 | 320×180 畫布 nearest-neighbour 放大、16–32 色盤 token、`M.steps()` 2–4 格循環、`assets.js` 新增照片像素化濾鏡、chiptune 合成（併入 `bgm.py --mode chip`） |
| `kinetic-type` | 動態排版 | **語文、字詞、詩詞、近義詞比較** | 以字為 hero；逐字／逐部件進場（接 `hanzi_prep.py` 筆順）、`.el-*` 加字級節奏 token；與 `SK.write` 分工寫清楚 |
| `low-poly` | 低多邊形／體素 | 地理、自然、生態 | **新增 Three.js 路線**（見下） |
| `cinematic-3d` | 電影感 3D | 科學、天文、立體結構 | 同上，加燈光／景深 token；運鏡預算更嚴 |
| `retro-terminal` | 復古終端・老電影 | 資訊課、程式教學、歷史影像 | CRT 掃描線、磷光色、打字機進場；移植 `verify_scene_pacing.py` 讓指令輸出對齊旁白 |
| `product-ui` | 產品 UI 宣傳片 | 教 AI 工具／軟體操作 | 與 `living-screencast` 的分界寫進 `not`；游標路徑、點擊漣漪、介面縮放鏡頭 |
| `lacquer-gold` | 玄底泥金＋紋樣演進（yihui-dev） | 歷史、國文、文化課 | 黑底金線與宣紙白描兩種版面可交替；`assets/styles/patterns/` 收一組程式畫的紋樣（彩陶紋→饕餮紋→雲氣紋→捲草紋→纏枝紋→回紋），依朝代切換；書法大字逐詞出場；配樂用 `bgm.py --mode qin` |
| `data-physics` | 資料實體化／物理沙盒（yihui-dev） | 社會、地科、數學 | 資料變成實體（1 顆彈珠＝100 萬人）落下堆疊；**決定性物理**：固定步長預先模擬、逐格查表，不在渲染時即時算；碰撞音效由事件表產生 |
| `felt-craft` | 毛氈／黏土／果凍軟體（yihui-dev） | 國小低年級、生活課 | 毛氈材質濾鏡、squash & stretch、呼吸眨眼閒置動作；彈簧緩動用閉式解（seek-safe） |

**Three.js 3D 路線**（`low-poly`、`cinematic-3d` 共用）：
- `assets/styles/three-kit.js`：決定性場景（固定 seed、時間驅動 `render(t)`、禁用 `requestAnimationFrame` 時鐘）、tokens → 材質／燈光、相機運鏡 helper。
- `render_seek.mjs` 增加 WebGL 支援（`preserveDrawingBuffer`、headless GL flag）並驗證逐格一致。
- vendor 鎖版 three.js（MIT）。

**3D 可拆解互動模型**（yihui-dev）：併進 `cinematic-3d`／`low-poly` 當原生招式「爆炸圖拆解」「分階段組裝」「X 光透視」，部件有標籤；互動教材模式可拖曳旋轉、點部件看說明，影片模式由時間軸驅動同一組拆解狀態。適合心臟、引擎、火箭、地層、房屋結構。

**舊卡補強**（重疊類別的配方與案例併入）：`picture-book` 加彩色鉛筆筆觸變體（紙紋＋鉛筆排線濾鏡）；手繪 → `sketch-board` / `whiteboard`；拼貼 → `vox-paper`；科普圖解 → `data-journal` / `iso-infographic`；霓虹 → `neon-circuit`。

**配方庫**：`references/style-recipes.md`，收 HiAPI 的 12 段英文配方原文（CC BY 4.0 標註）＋ yihui-dev 清單的教學相關精選（MIT，只放作者與原帖連結）＋中文說明＋對應的本 skill 風格卡 id＋每類 2–3 個精選案例（標題、作者、原帖連結，**不搬提示詞全文**）。`photoreal` 只列出、不做卡（與「程式畫的教學動畫」定位不合）。

風格總數：16 → **25**。`style-library.md` 的科目×年級推薦表、輪盤一併更新。

**配樂節拍格線切點**（yihui-dev「配樂當時鐘」）：`bgm.py` 加 `--beats out.json` 輸出節拍時間；動畫新增 `BEAT(n)`／`BAR(n)` 錨點（和 `AT()` 一樣在建置時換成秒數）；`sync_check.py` 檢查轉場與關鍵動作是否落在拍點 ±1 格內。配音仍是第一優先，節拍只用在沒有旁白的段落與轉場。

## Phase 6：Remotion 引擎範本（OpenMontage 移植）

- `templates/remotion/`：從 `remotion-composer` 精簡出 Explainer 組合＋常用元件（CaptionOverlay、CalloutBox、ComparisonCard、SectionTitle、ProgressBar、ScreenshotScene），去掉 TalkingHead / Cinematic / Anime 這類非教學元件。
- `scripts/style_to_remotion.py`：移植 `hyperframes_style_bridge.py` 的思路，反向把我們的 `style/tokens.json` 轉成 Remotion `themeConfig`（同一張風格卡兩個引擎都能用）。
- 讀 `storyboard.json`＋字級時間戳 → props；`AT("關鍵字")` 在 Remotion 版以 helper 對應。
- `references/engines.md` 更新選擇表：單一 HTML＋GSAP（最低門檻）／Remotion（多幕、元件化）／HyperFrames／Manim／Three.js。

## Phase 7：範例擴充（上一輪點出：只有 2 個範例）

新增 3 個**短範例**（各 20–40 秒，完整跑過產線，附 storyboard、style、渲染 MP4 的關鍵截圖；MP4 太大就只放截圖＋渲染指令）：

| 範例 | 驗證什麼 |
|---|---|
| `examples/kinetic-type-synonyms/` 跟／對／給 近義介詞 | 新卡 `kinetic-type`、9:16 直式、語文教學 |
| `examples/pixel-quiz-interactive/` | 新卡 `pixel-8bit`、互動教材（HTML）輸出 |
| `examples/lowpoly-water-cycle/` | Three.js 3D 路線、Remotion 範本、slideshow_risk 體檢紀錄 |

配音：範例預設**不花 ElevenLabs 額度**，用字幕＋無聲或既有聲音；需要配音時再另外問你。

## Phase 8：測試與 CI（上一輪點出：無測試）

- `tests/`（pytest）：`style_apply` 每張卡都能產生 tokens、`style_lint` 對範例零錯誤、`slideshow_risk` / `variation_check` 用好壞兩份 fixture、`build_captions` / `read_check` / `sync_check` 小樣本、`bgm.py` 三種 mode 都能產生音檔、`excalidraw_prep` 轉檔。
- `tests/render_smoke.mjs`：`render_seek.mjs --at 1` 截一張圖，HTML 版和 Three.js 版各一。
- `.github/workflows/ci.yml`：Python 3.11 + Node 22，跑 pytest＋style_lint＋render smoke（Playwright Chromium）。不跑 TTS、ASR 等需要金鑰或大型模型的步驟。

## Phase 9：文件收尾

- README：產線表加 ②-1 分鏡體檢、參考影片、22 種風格、Remotion／3D 路線；新增「v3 更新了什麼」。
- `CHANGELOG.md`（新）。
- SKILL.md `description` 補觸發詞：像素風、動態排版、3D、低多邊形、終端機風、軟體操作教學、參考影片、「做得像這支」。

---

## 不做的事（避免範圍蔓延）

- 不移植 OpenMontage 的付費生成路線（Kling / FLUX / fal.ai 等第三方服務）、avatar、lip-sync、tool_registry 框架。本 skill 維持「程式畫出每一格」的定位。
- 不移植 Ink Theater（這次沒選；之後如果需要可以加，它有 OFL 字型與另外的出處要求）。
- 不建 `photoreal` 風格卡。

## 預估規模

| Phase | 主要產出 | 規模 |
|---|---|---|
| 1 授權 | LICENSE、NOTICE | 小 |
| 2 清理 | SKILL.md 重寫、刪 1 支、合併 1 支 | 中 |
| 3 分鏡體檢 | 2 支腳本＋1 份 reference＋模板欄位 | 中 |
| 4 參考影片 | 1 支 CLI（約 600–800 行，移植改寫） | 大 |
| 5 風格卡 | 9 張卡＋3D 拆解招式＋three-kit.js＋render_seek WebGL＋配方庫＋節拍格線 | **最大** |
| 6 Remotion | 範本專案＋轉換腳本 | 中 |
| 7 範例 | 3 個短範例 | 大 |
| 8 測試 CI | pytest＋workflow | 中 |
| 9 文件 | README、CHANGELOG | 小 |

建議分兩輪執行：**第一輪 Phase 1–4＋8 的骨架**（授權、清理、品質關卡、參考影片、CI），**第二輪 Phase 5–7＋9**（風格卡、引擎、範例）。每輪結束給你截圖驗收。
