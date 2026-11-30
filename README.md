# edu-motion-studio

> 教學動態影像工作室：用「程式碼」做教學動畫影片與互動教材的完整產線 Skill。腳本與分鏡 JSON → **分鏡體檢（反投影片評分）** → 方向板選風格（可貼**參考影片「照這支做」**）→ 風格寫成可檢查的 tokens → 畫面自我修正 → 自然配音與讀音檢核 → 素材（截圖、配樂，選用 **Gemini Omni 生成影片片段**）→ 字級字幕對齊 → 混音、渲染與出處標註。
> A cross-platform agent skill for teachers: from idea to a narrated, captioned, code-rendered teaching video or interactive lesson.

> **舊名 `code-animation-explainer`**（v3 改名）。舊網址會自動轉到這裡；已安裝舊版的人請看下方「從舊版升級」。

很多人在教「用 Claude 寫程式做動畫」，但大多只示範操作。這個 skill 把背後的**製作邏輯**打包起來，讓 Agent 像導演一樣一步步帶你完成，每個階段都有看得到的成果讓你確認。

支援 6 種教學動畫流派（動態圖解、動態文字、資料敘事、互動模擬、3D 空間、粒子生成），可輸出影片或互動教材；中文配音內建讀音檢核，連聲調唸錯（猜→踩）都抓得到，避免 AI 唸錯字。

**v3 新增**：
- **分鏡體檢**：寫動畫程式之前，`slideshow_risk.py` 用 6 個維度（重複、裝飾性畫面、沒有理由的運動、鏡頭意圖、文字為主、電影感撐不起來）替 `storyboard.json` 打分，`variation_check.py` 抓出景別重複、全片靜態、沒有高點、空話描述、hero 沒貫穿等 11 種問題。分數不過不准進方向板——「很像 PPT」在分鏡階段就擋下。
- **Taste profile 三旋鈕**：畫面變化、運動強度、資訊密度（1–10），依年級給預設值；每幕畫面字數上限跟著密度走。
- **交付承諾**：老師講解、資料敘事、操作示範、互動教材…在提案時鎖定，做不到要先問，不會默默降級成字卡＋配音。
- **參考影片分析**：貼一支喜歡的影片（本地檔或網址），`ref_analyze.py` 抽出鏡頭切點、平均鏡頭長、節奏、每鏡頭動態類型、色盤、響度起伏、語速與關鍵幀總覽圖，變成方向板第四套邏輯「照這支做」：保留節奏與結構、換成你的主題與風格。
- **25 種風格卡**（新增 9 種）：像素 8-bit、動態排版、低多邊形、電影感 3D、復古終端、產品 UI、玄底泥金＋紋樣演進、資料實體化／物理沙盒、毛氈黏土。
- **Three.js 決定性 3D**（`three-kit.js`）：可拆解模型、分階段組裝、X 光透視、環繞運鏡；同一時間點渲染兩次畫面一致（測試以 PSNR ≥ 45 dB 驗證）。
- **配樂節拍格線**：`bgm.py --beats`（另有 8-bit `--mode chip`），`BEAT(n)／SNAP(t)` 錨點，`build_captions --beats` 讓切點踩拍。
- **Remotion 範本**：`style_to_remotion.py` 把同一張風格卡、分鏡、字幕轉成 Remotion props。
- **API 設定精靈**：`setup_keys.py` 開網頁拿 key（ElevenLabs、Gemini）、在自己的終端機貼上、立刻驗證、錯誤翻成中文。
- **AI 影片素材（選用）**：`omni_gen.py` 用 Gemini Omni 生成短片段（Interactions API），預設只估價、同意後才生成；同一段提示詞走快取不重複花錢，`--style` 把風格卡的色盤與禁忌寫進提示詞。
- **風格配方庫**：12 類外部配方對應到風格卡，附教學精選案例。
- **自動測試與 CI**：25 張風格卡、lint、分鏡體檢、字幕與節拍同步、參考影片分析、逐格渲染與 3D 決定性都有測試。

**風格系統**。風格不再是一段形容詞，而是一張機器可讀的**風格卡**：
- **參數層**：色彩、字型、版面、材質、動態、運鏡、聲音、素材、手寫感。`style_apply.py` 把它套成 `tokens.css／tokens.js`，每一幕只能用 token；`style_lint.py` 抓出寫死的色碼、字型、字級、easing。
- **風格語法**：辨識特徵、易混淆界線、原生招式（附適合的教學內容）、運鏡詞彙、媒材陷阱、變化空間。讓每一幕「像這個風格」，而不只是「用了這個風格的顏色」。
- **素材對齊**：照片、圖示、插畫透過 `assets.js` 自動依風格處理（水墨風照片轉水墨、藍圖風轉線稿、手寫風圖示重畫成手繪線），標籤、數字、引文、強調用同一組 class、外觀跟著風格切換。
- **手寫感**：Rough.js（Excalidraw 背後的手繪引擎）包成 `sketch.js`，seed 固定、可逐筆畫出；老師在 Excalidraw 畫好的圖可以直接匯入做成動畫。

內建 25 種教學風格（★ 為 v3 新增）：

| | | |
|---|---|---|
| Vox 紙張拼貼 `vox-paper` | 資料新聞 `data-journal` | 黑板粉筆 `chalkboard` |
| 白板講解 `whiteboard` | 手繪草圖（Excalidraw 式）`sketch-board` | 扁平幾何 `flat-geo` |
| 等距資訊圖 `iso-infographic` | 藍圖工程 `blueprint` | 剪紙皮影 `puppet-shadow` |
| 水墨 `ink-wash` | 深底數學 `math-dark` | 繪本水彩 `picture-book` |
| 雜誌撞色 `magazine` | 圖形統計 `isotype` | 實機錄影（重繪）`living-screencast` |
| Neon Circuit `neon-circuit` | ★ 像素 8-bit `pixel-8bit` | ★ 動態排版 `kinetic-type` |
| ★ 低多邊形 `low-poly` | ★ 電影感 3D `cinematic-3d` | ★ 復古終端 `retro-terminal` |
| ★ 產品 UI `product-ui` | ★ 玄底泥金 `lacquer-gold` | ★ 資料實體化 `data-physics` |
| ★ 毛氈黏土 `felt-craft` | 自訂：複製一張卡改 | |

預覽（同一段內容套不同風格）在 [`skills/edu-motion-studio/assets/styles/previews/`](skills/edu-motion-studio/assets/styles/previews/)。

![Vox 紙張拼貼風格板](skills/edu-motion-studio/assets/styles/previews/vox-paper.jpg)

v3 新範例（[`examples/`](examples/)）：
- [`kinetic-type-synonyms`](examples/kinetic-type-synonyms/)：跟／對／給 近義介詞，9:16 動態排版。
- [`lowpoly-water-cycle`](examples/lowpoly-water-cycle/)：低多邊形 3D 水循環（three-kit）。
- [`pixel-quiz-interactive`](examples/pixel-quiz-interactive/)：像素風闖關測驗，同一頁可出影片也可讓學生點選。

![v3 新風格卡](skills/edu-motion-studio/assets/styles/previews/pixel-8bit.jpg)

它來自一支實際做完的影片《用程式碼拍動畫：Claude 做教學動畫的底層邏輯》（7 分 48 秒，Vox 解說風），完整腳本、分鏡與字幕放在 [`examples/`](examples/claude-opus-animation-explainer/)。

## 核心觀念

**影片是時間的函數**：每一格畫面只由「現在是第幾秒」決定。語言模型不必會畫圖，只要寫出「第幾秒、哪個東西、移動到哪裡」，交給瀏覽器逐格畫出、再由 ffmpeg 編成影片。

## 產線

| 步驟 | 做什麼 | 對應檔案 |
|---|---|---|
| ① 釐清需求 | 觀眾、長度、輸出方式（影片／互動）、6 種教學動畫流派、選模型 | `SKILL.md`、`references/animation-styles.md` |
| ② 腳本＋分鏡 | 逐字旁白＋`storyboard.json`（含分鏡卡：景別、運鏡、構圖、hero、驗收時間點） | `assets/storyboard.template.json`、`references/storyboard-craft.md` |
| ②-1 分鏡體檢 | 反投影片評分（6 維度）＋變化檢查（11 項）；taste profile 三旋鈕與交付承諾 | `scripts/slideshow_risk.py`、`scripts/variation_check.py`、`references/taste-profile.md` |
| ②-2 方向板 | 三套邏輯各出一張風格板（有參考影片時加第四套「照這支做」）（含素材對齊示範），使用者用眼睛選；選定後產生 `style/` tokens，寫三候選結構與不重複檢查 | `references/direction-boards.md`、`references/style-library.md`、`references/reference-analysis.md`、`scripts/style_apply.py`、`scripts/ref_analyze.py`、`assets/styles/` |
| ③ 配音 | 擺脫機械音、試聽選聲；ElevenLabs 連接器（免 key）或 API key；**讀音校正**（離線 CTC 辨識逐字比對帶調拼音、重錄擇優、同音字繞過）；逐字對時 | `references/voice-tts.md`、`scripts/pron_check.py`、`scripts/align_audio.py`、`scripts/tts_elevenlabs.py` |
| ④ 素材 | 真實截圖＋出處紀錄、開放授權圖示字型、程式合成配樂（一般／五聲音階琴音）；選用 Gemini Omni 生成影片片段（估價同意後才生成） | `scripts/shoot.mjs`、`scripts/bgm.py`（`--mode qin` 琴音）、`scripts/omni_gen.py` |
| ⑤ 畫面 | 只用 tokens 與 `M.*` 動態 helper、物件與外部素材依風格卡 `detail` 統一質感、hero element 貫穿（不做帶配音的 PPT）、原生招式、運鏡預算、手寫圖層 `SK.*`、素材對齊 `AS.*`、`AT("關鍵字")` 對時、`style_lint` 自我修正 | `references/style-system.md`、`references/motion-language.md`、`references/visual-resources.md`、`references/sketch-layer.md`、`assets/styles/kit.css`、`assets/styles/sketch.js`、`assets/styles/assets.js`、`scripts/style_lint.py`、`scripts/excalidraw_prep.py`、`references/prompt-framework.md`、`references/engines.md` |
| ⑥ 字幕 | 腳本原文＋字級時間、斷句、SRT、閱讀時間檢查 | `scripts/build_captions.py`、`scripts/read_check.py`、`references/captions-sync.md` |
| ⑦ 混音、檢查、渲染 | 出片前固定 11 步檢查（環境、分鏡體檢、lint、旁白／錨點同步、讀音、閱讀時間、重疊、截圖、片長、響度、靜音）；配音＋配樂＋音效三軌混音、逐階段截圖、容器溢出與重疊、動畫語義、資料出處、對比度、靜音與音量 | `references/audio-design.md`、`references/review-gates.md`、`references/qa-checklist.md`、`scripts/render_seek.mjs`（單一 HTML 逐格渲染＋重疊檢查） |
| ⑧ 交付 | MP4＋SRT＋說明欄（提示詞模板＋出處）＋6 維度自評 | `assets/prompt-template.md`、`references/critique-guide.md` |

## 安裝（約 5 分鐘）

> 不會寫程式也沒關係：只要會「複製、貼上」。下面每一步都有說明這一步在做什麼。

### 第 1 步：準備 Claude Code
這個 skill 裝在 **Claude Code**（Claude 的寫程式助手）裡使用。
- 還沒有的話，到 [claude.com/claude-code](https://claude.com/claude-code) 依照說明安裝（需要 Claude Pro 以上方案）。
- 用 Claude 桌面版的「Code」分頁也可以，不一定要開黑色視窗。

### 第 2 步：把 skill 放進 Claude Code
打開「終端機」——就是可以輸入文字指令的視窗：
- **Mac**：按 `⌘ + 空白鍵`，輸入「終端機」或 `Terminal`，按 Enter。
- **Windows**：按開始鍵，輸入 `PowerShell`，按 Enter。

把下面兩行**一次一行**複製、貼上、按 Enter：

```bash
git clone https://github.com/FW1201/edu-motion-studio.git
cp -r edu-motion-studio/skills/edu-motion-studio ~/.claude/skills/
```

- 第一行：把這個專案下載到你的電腦。
- 第二行：把裡面的 skill 資料夾複製到 Claude Code 的 skills 資料夾。
- **Windows** 第二行改貼這行：
  ```powershell
  Copy-Item -Recurse edu-motion-studio\skills\edu-motion-studio $HOME\.claude\skills\
  ```
- 出現 `No such file or directory`（找不到資料夾）？代表你的電腦還沒有 skills 資料夾，先貼 `mkdir -p ~/.claude/skills` 建立它，再貼一次第二行。
- 出現 `git: command not found`（找不到 git）？先到 [git-scm.com](https://git-scm.com/downloads) 安裝 Git，或直接在這個頁面按綠色 **Code → Download ZIP**，解壓縮後把 `skills/edu-motion-studio` 資料夾拖進 `~/.claude/skills/`（Mac 在 Finder 按 `⌘ + Shift + G` 輸入 `~/.claude/skills` 就能打開這個資料夾）。

### 第 3 步：開始用
打開 Claude Code，直接用說的：

> 幫我把這段教材，做成 2 分鐘的手繪風教學動畫，要有配音和字幕。

Claude 會一步一步問你：觀眾是誰、要什麼風格（會先給你看三張風格板挑選）、要不要配音。每個階段都會給你看成果再往下做。

### 第 4 步（選用）：讓配音像真人——接上 ElevenLabs
不接也能做（會是無聲影片＋字幕）。想要自然的中文配音：
1. 到 [elevenlabs.io](https://elevenlabs.io/) 免費註冊一個帳號（免費額度每月約可做 10 分鐘中文配音，影片需標註「Voice generated with ElevenLabs」）。
2. 打開 Claude →「**設定 Settings**」→「**連接器 Connectors**」→ 找到 **ElevenLabs** → 按「**連接 Connect**」並登入授權。
3. 完成！之後跟 Claude 說「要配音」，它會透過連接器幫你生成，**不需要申請或貼上任何金鑰**。

配音完成後，skill 會自動做**讀音檢核**：用兩個離線語音辨識模型逐字聽一遍，抓出唸錯的字和聲調（例如「猜」唸成「踩」），自動重錄或換說法修正，最後告訴你哪幾秒值得再聽一次。

> 熟悉程式的使用者也可以改用 API key：key 只放在專案的 `.env` 檔，**永遠不要貼進對話**。詳見 `references/voice-tts.md`。

### 第 5 步（選用）：AI 生成影片素材——Gemini Omni
動畫本身由程式畫出，不需要這一步。想加入實拍感或寫實的短片段時：
1. 到 [AI Studio](https://aistudio.google.com/apikey) 建立 API key，並在 Billing 替專案開啟帳單（Tier 1 以上才看得到 Omni 模型）。
2. 在自己的終端機執行 `python skills/edu-motion-studio/scripts/setup_keys.py gemini`，照提示貼上 key（不會顯示、不經過對話）。
3. 跟 Claude 說「這一幕要一段 AI 生成的影片」。它會先給你看提示詞與估計用量，**你同意後才生成**，每次只送一次、不自動重試。

詳見 `references/api-keys.md`。

### 從舊版（code-animation-explainer）升級
skill 的資料夾與名稱改成 `edu-motion-studio`。刪掉舊資料夾、複製新的即可（舊的專案檔不受影響）：

```bash
rm -rf ~/.claude/skills/code-animation-explainer
```

```bash
cp -r edu-motion-studio/skills/edu-motion-studio ~/.claude/skills/
```

腳本異動：`verify_vo.py` 已移除（改用 `pron_check.py`）；`bgm_qin.py` 改成 `bgm.py --mode qin`。

### 其他平台
- **Codex CLI 等支援 Agent Skills 的工具**：把同一個資料夾放進該工具的 skills 目錄（例如 `~/.codex/skills/`），或用 `npx skills add FW1201/edu-motion-studio`。
- **只能聊天的網頁版（Claude.ai、ChatGPT）**：上傳 `SKILL.md` 與 `references/` 當作專案知識。沒有本機環境時，skill 會改做「單一 HTML 動畫網頁」，你用瀏覽器開啟並螢幕錄影。

## 進階：會用到的工具

**不確定電腦裡裝了什麼？** 在 Claude 裡說「幫我檢查環境」，它會跑 `scripts/doctor.py`，列出缺哪些、並給你對應作業系統的安裝指令。不用一次全裝，用到哪條路線再裝。

| 工具 | 用途 | Mac | Windows | Linux |
|---|---|---|---|---|
| ffmpeg | 合成影片、混音、檢查音量 | `brew install ffmpeg` | `winget install Gyan.FFmpeg` | `sudo apt install ffmpeg` |
| Node.js 22+ | 逐格渲染、截圖 | `brew install node@22` | `winget install OpenJS.NodeJS.LTS` | 用 [nvm](https://github.com/nvm-sh/nvm) 安裝 22 |
| Python 3.9+ | 風格工具、字幕、讀音檢核 | `brew install python` | `winget install Python.Python.3.12` | `sudo apt install python3 python3-pip` |
| Playwright＋Chromium | 在背景開瀏覽器逐格截圖 | 在 skill 的 `scripts/` 資料夾執行：`npm i playwright && npx playwright install chromium` | 同左 | 同左 |
| 讀音檢核套件 | 抓配音唸錯的字與聲調、逐字對時 | `python3 -m pip install sherpa-onnx pypinyin numpy` | 同左（`python` 取代 `python3`） | 同左 |

> Mac 的 `brew` 是 [Homebrew](https://brew.sh)，沒有的話先照網站指示裝一次。

選用：
- 動畫引擎擇一：[HyperFrames](https://github.com/heygen-com/hyperframes)、[Remotion](https://www.remotion.dev/)、[Manim](https://www.manim.community/)；最簡單是單一 HTML＋GSAP（`npm i gsap`），不需另外的引擎。
- 批次截網頁：`npm i puppeteer-core`＋Chrome。
- 字型子集 `font_subset.py`、筆順 `hanzi_prep.py` 只需要 Python 與網路（筆順資料用 `npm pack` 下載，需要 Node）。
- 讀音檢核第一次執行會從 GitHub 下載約 400 MB 的離線模型（存在 `~/.cache/pron_check`）。
- 參考影片分析：只需要 ffmpeg；想更準再裝 `python3 -m pip install "scenedetect[opencv]" numpy`，分析網址需要 `yt-dlp`。

## 開發與測試

```bash
python3 -m pip install pytest numpy
```

```bash
python3 -m pytest tests -v
```

渲染測試另外需要 `npm ci --prefix skills/edu-motion-studio/scripts` 與 `npm ci --prefix examples/handdrawn-skill-demo`。GitHub Actions 在每個 PR 自動跑全部測試（`.github/workflows/ci.yml`）。

## 路線圖

- Omni 影片素材接進合成：目前 `omni_gen.py` 產出 mp4 素材（估價關卡、快取、提示詞與用量紀錄、`--style` 套風格卡），還沒有經 `AS.*` 放進分鏡與渲染流程。
- 繪本風格的彩色鉛筆變體。

完整計劃見 [`docs/UPGRADE_PLAN.md`](docs/UPGRADE_PLAN.md)。

## 安全與授權原則

- API key 用 `setup_keys.py` 存在 `~/.config/edu-motion-studio/.env` 或專案 `.env`（自動加進 `.gitignore`），不貼進對話、不進版控（`references/api-keys.md`）。
- 網頁截圖僅作教學評論引用並標註來源；遇到機器人驗證不嘗試繞過。
- 發布、上傳、建立外部資源前，Agent 會先摘要並等你確認。
- 會花錢的生成（配音、Omni 影片）一律先估價，等你同意才送出。

## 致謝

- 風格構築方法（方向板、定格幀構圖、hero element 連續敘事、運鏡預算、色彩推導、中文排印、反 AI 模板感、音訊雙軌、評審量表）改寫自 [huashu-design](https://github.com/alchaincyf/huashu-design)（MIT © alchaincyf 花叔）。
- 風格語法層（辨識特徵、原生招式、運鏡詞彙、媒材陷阱、變化空間）、閱讀時間規則、三候選結構與不重複檢查、聲音導演規則，以及白板、等距資訊圖、水墨、實機錄影四種風格，改寫自 [lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar)（MIT © LemoLab）。
- 手寫圖層使用 [Rough.js](https://github.com/rough-stuff/rough)（MIT © Preet Shihn，已附在 `assets/vendor/`），手寫草圖風格參考 [Excalidraw](https://excalidraw.com)（MIT）；Excalifont 字型為 [OFL-1.1](https://plus.excalidraw.com/excalifont)。
- 讀音檢核使用 [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx)（Apache-2.0）的離線模型 zipformer-ctc-zh 與 [SenseVoice](https://github.com/FunAudioLLM/SenseVoice)，拼音轉換使用 [pypinyin](https://github.com/mozillazg/python-pinyin)（MIT）。
- 分鏡體檢（`slideshow_risk.py`、`variation_check.py`）、taste profile、參考影片分析（`ref_analyze.py`）移植自 [OpenMontage](https://github.com/OpenMontageInc/OpenMontage)（AGPL-3.0）。
- 風格方向參考：[awesome-opus-5-5-video-styles](https://github.com/HiAPIAI/awesome-opus-5-5-video-styles)（CC BY 4.0 © HiAPI）、[awesome-opus5-5-videos](https://github.com/yihui-dev/awesome-opus5-5-videos)（MIT © yihui-dev）；只引用配方與原帖連結（第二輪）。
- 中文筆順資料 [hanzi-writer-data](https://github.com/chanind/hanzi-writer-data)（Make Me a Hanzi，字形取自文鼎 AR PL KaitiM），[Arphic Public License](skills/edu-motion-studio/vendor/hanzi/ARPHICPL.TXT)；`SK.write` 用它照筆順寫字。

以上皆調整為臺灣教學影片情境。

## License

[AGPL-3.0](LICENSE) © 2026 Kevin Wu (FW1201)。第三方元件與移植來源見 [`NOTICE.md`](NOTICE.md)；範例影片中的第三方截圖著作權屬原網站所有。

白話說明：
- **自己用、在課堂用、拿來做影片**：自由使用，做出來的影片不受 AGPL 約束。
- **修改這個 skill 再公開發布**（或架成網路服務給別人用）：修改後的版本也必須用 AGPL 開源。
- v2 以前的版本是 MIT，已經拿到那些版本的人不受影響。
