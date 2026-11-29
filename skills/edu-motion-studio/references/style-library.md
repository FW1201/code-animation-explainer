# 教學動畫風格庫

完整參數在 `assets/styles/<id>.json`，預覽圖在 `assets/styles/previews/<id>.jpg`（同一段內容「近義介詞：跟／對／給」套不同風格），瀏覽全部：`assets/styles/previews/index.html`。列出全部：`python scripts/style_apply.py --list`。

這個庫是**沒有想法時的起點，不是只能從這裡選**。使用者有自己的品牌、學校識別或參考作品時，從那裡長出風格（`style-system.md` §3）。

## 總表

<!-- catalog:start -->
<!-- 由 scripts/style_catalog.py 產生，請改風格卡再重跑，不要手改 -->
| id | 風格 | 溫度 | 最適合 | 原生招式 | 手寫感 | 預覽 |
|---|---|---|---|---|---|---|
| `blueprint` | 藍圖工程 | 中性 | 科技與工程、生活科技、物理機構 | 爆炸拆解、尺寸標註、線稿描出 | — | `previews/blueprint.jpg` |
| `chalkboard` | 黑板粉筆 | 中性·暖 | 數學解題步驟、國語文字詞拆解、公式推導 | 板書寫出、黃粉筆圈答案、板擦擦掉 | roughness 1.4 | `previews/chalkboard.jpg` |
| `cinematic-3d` | 電影感 3D | 大膽·冷靜 | 天文、物理（力、光、波）、生物（心臟、細胞） | 主光掃過、剪影到全亮、慢速拆解 | — | `previews/cinematic-3d.jpg` |
| `data-journal` | 資料新聞 | 安靜 | 統計、研究方法、社會領域 | 同一批資料換圖、座標軸長出來、其他變灰只留一條 | — | `previews/data-journal.jpg` |
| `data-physics` | 資料實體化／物理沙盒 | 中性·大膽 | 社會（人口、資源分配）、地科（板塊、地震、侵蝕）、數學（機率、大數） | 彈珠落下、傾倒重分配、沙盒擠壓 | — | `previews/data-physics.jpg` |
| `felt-craft` | 毛氈黏土（手作軟體） | 安靜·暖 | 國小低年級、生活課程、情緒教育、健康教育 | 壓扁回彈、縫線出現、呼吸眨眼 | — | `previews/felt-craft.jpg` |
| `flat-geo` | 扁平幾何（Kurzgesagt 式） | 大膽 | 自然科學、天文、生物細胞 | 尺度穿越、擬人角色、形狀 morph | — | `previews/flat-geo.jpg` |
| `ink-wash` | 水墨 | 安靜 | 國文古詩詞、成語與典故意境、書法與漢字 | 一筆就是一切、留白即物、飛白 | — | `previews/ink-wash.jpg` |
| `iso-infographic` | 等距資訊圖 | 中性·明亮 | 自然科學系統（水循環、發電、消化）、社會領域（產業鏈、城市運作）、科技（網路、資料中心） | 剖面、圖示數量、焦點＋脈絡 | — | `previews/iso-infographic.jpg` |
| `isotype` | 圖形統計（ISOTYPE） | 中性 | 社會領域統計、人口與地理、環境議題 | 逐個堆疊、多出來的變色、重新排列 | — | `previews/isotype.jpg` |
| `kinetic-type` | 動態排版（字是主角） | 大膽 | 國語文字詞、近義詞比較、華語文（TOCFL）語法點、詩詞朗讀 | 同位替換、部件拆解、基線對照 | — | `previews/kinetic-type.jpg` |
| `lacquer-gold` | 玄底泥金＋紋樣演進 | 大膽·暖 | 歷史（朝代、文明演進）、國文（古文、文化教材）、藝術與工藝 | 紋樣演進、逐詞書法、朱印點題 | — | `previews/lacquer-gold.jpg` |
| `living-screencast` | 實機錄影（重繪） | 中性·明亮 | Google 工具教學、AI 工具操作、教師研習 | 聚光燈定格、會動的地板、縮時加標籤 | — | `previews/living-screencast.jpg` |
| `low-poly` | 低多邊形／體素 | 中性·明亮 | 地理（地形、板塊、水循環）、自然（生態系、細胞結構）、可拆解的結構模型 | 爆炸圖拆解、分階段組裝、X 光透視 | — | `previews/low-poly.jpg` |
| `magazine` | 雜誌撞色編排 | 大膽 | 國語文與文學、議題探究、公民 | 大字砸下、色塊擦出、網格換位 | — | `previews/magazine.jpg` |
| `math-dark` | 深底數學（3Blue1Brown 式） | 大膽·冷靜 | 數學、物理公式、幾何證明 | 符號飛到圖形上、代換、曲線描出 | — | `previews/math-dark.jpg` |
| `neon-circuit` | Neon Circuit（品牌系統） | 大膽 | AI 與程式教學、數位敘事力期刊系列、工具操作教學 | 訊號流動、逐行亮起、節點接通 | — | `previews/neon-circuit.jpg` |
| `picture-book` | 繪本水彩 | 安靜·暖 | 國小、生命教育、生活課程 | 水彩暈開、翻頁、蠟筆塗出 | roughness 1.6 | `previews/picture-book.jpg` |
| `pixel-8bit` | 像素 8-bit | 大膽·明亮 | 國小、遊戲化闖關與測驗、程式入門（迴圈、條件） | 闖關前進、金幣計分、對話框揭示 | — | `previews/pixel-8bit.jpg` |
| `product-ui` | 產品 UI 宣傳片 | 中性·明亮 | AI 工具功能介紹、教師研習開場、自製教學工具／Chrome 擴充介紹 | 元件拆出、點擊漣漪、狀態 morph | — | `previews/product-ui.jpg` |
| `puppet-shadow` | 剪紙皮影 | 大膽·暖 | 歷史、典故、成語故事 | 燈暗換景、關節表演、墨跡浮字 | — | `previews/puppet-shadow.jpg` |
| `retro-terminal` | 復古終端・老電影 | 中性·冷 | 資訊課、程式教學、命令列操作、電腦史、科技史 | 打字對旁白、輸出捲動、CRT 關機 | — | `previews/retro-terminal.jpg` |
| `sketch-board` | 手繪草圖（Excalidraw 式） | 中性·輕鬆 | 概念圖與心智圖、流程與系統、教師研習簡報 | 先描邊再塗色、Excalidraw 匯入、便利貼補充 | roughness 0.7 | `previews/sketch-board.jpg` |
| `vox-paper` | Vox 紙張拼貼 | 中性 | 媒體素養、科技、社會議題 | 證據甩入、紅筆圈起、螢光筆劃過 | — | `previews/vox-paper.jpg` |
| `whiteboard` | 白板講解 | 中性 | 自然科學、「X 怎麼運作」、數學應用題 | 照筆順寫出、筆帶著鏡頭、磁鐵 | roughness 0.8 | `previews/whiteboard.jpg` |
<!-- catalog:end -->

3D 風格（low-poly、cinematic-3d）用 `three-3d.md`；外部畫風配方與案例見 `style-recipes.md`。

每張卡的**風格語法**（辨識特徵、不是什麼、原生招式、運鏡詞彙、媒材陷阱、變化空間）見 `style-system.md` §1.2；寫分鏡前先讀選定那張卡的這幾欄。

## 依科目與年級挑候選（方向板用）

| 科目 \ 年級 | 國小 | 國中 | 高中以上／教師研習 |
|---|---|---|---|
| 國語文 | picture-book、chalkboard、kinetic-type | chalkboard、ink-wash、magazine、kinetic-type | ink-wash、magazine、vox-paper、kinetic-type |
| 古詩詞、成語、典故 | puppet-shadow、picture-book | ink-wash、puppet-shadow、lacquer-gold | ink-wash、lacquer-gold |
| 華語文（TOCFL） | picture-book、sketch-board、pixel-8bit | chalkboard、whiteboard、kinetic-type | data-journal（語料量化）、sketch-board、kinetic-type |
| 數學 | chalkboard、isotype、pixel-8bit | chalkboard、whiteboard、math-dark、data-physics | math-dark、data-journal、data-physics |
| 自然科學 | picture-book、flat-geo、felt-craft、low-poly | whiteboard、iso-infographic、flat-geo、low-poly | iso-infographic、data-journal、cinematic-3d |
| 社會（史地公） | puppet-shadow、isotype | iso-infographic、isotype、vox-paper、lacquer-gold、data-physics | vox-paper、data-journal、data-physics |
| 科技（資訊、生科） | flat-geo、sketch-board、pixel-8bit | blueprint、sketch-board、living-screencast、retro-terminal | living-screencast、neon-circuit、retro-terminal、cinematic-3d |
| 數位工具與 AI 研習 | — | living-screencast | living-screencast、product-ui、sketch-board、neon-circuit |
| 研究方法與統計 | — | isotype | data-journal、math-dark |
| 生活、健康、情緒教育 | felt-craft、picture-book | picture-book、flat-geo | — |

挑三個時要**拉開溫度**：一個安靜、一個中性、一個大膽。三個都落在「米白底＋留白＋一個點綴色」是最常見的失敗。容易混淆的幾組（黑板／白板／手繪草圖、藍圖／等距、水墨／繪本／玄底泥金、低多邊形／電影感 3D、實機錄影／產品 UI、復古終端／Neon Circuit）不要同時放進三張方向板，選它們之間差最多的那一個。

## 方向板輪盤（邏輯 ①）

<!-- roulette:start -->
<!-- 由 scripts/style_catalog.py 產生，請改風格卡再重跑，不要手改 -->
`date +%S`，`秒數 % 25` 對照下表（0 起算）：

| 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| blueprint | chalkboard | cinematic-3d | data-journal | data-physics | felt-craft | flat-geo | ink-wash | iso-infographic | isotype | kinetic-type | lacquer-gold | living-screencast | low-poly | magazine | math-dark | neon-circuit | picture-book | pixel-8bit | product-ui | puppet-shadow | retro-terminal | sketch-board | vox-paper | whiteboard |
<!-- roulette:end -->

抽到 `avoid_for` 列有的科目就重抽一次，並說明為什麼重抽。

## 風格 × 構圖是兩件事

風格全片定一次（色彩、字型、材質、動態都從風格卡來），**構圖每幕換**（置中特寫、左右分欄、三欄並排、對角線、滿版字卡）。任兩幕截圖比較：風格應該看不出差別，構圖應該一眼不同。

## 每種風格的實作提醒

- **vox-paper**：截圖要真的截（`scripts/shoot.mjs`），標「來源：網域」；細節見 `vox-style.md`。
- **data-journal**：圖表用 D3 或手寫 SVG，資料綁定後由時間軸驅動轉換；沒有原始數值不畫數值。
- **chalkboard**：開了手寫感圖層（zigzag 填色像粉筆塗）；文字描寫用 `SK.text` 逐字出現。
- **whiteboard**：手寫感圖層＋`tex-whiteboard`（反光與殘影）；一支筆一種意義；鏡頭在白板上移動，不剪接。
- **sketch-board**：手寫感圖層的標準示範；老師可以先在 Excalidraw 畫好，用 `excalidraw_prep.py` 匯入（見 `sketch-layer.md`）。
- **flat-geo**：角色元件化（圓角幾何＋眼睛），前中後景各一層，視差速度 0.35／0.7／1.4。
- **iso-infographic**：投影角度永遠不變；積木三面三明度用 `color-mix` 從一個色相推出；先畫路線或引線，東西才動。
- **blueprint**：線寬只用兩級；標註一律等寬字；拆解沿單一軸線進行。
- **puppet-shadow**：人物結構與關節工具見 `puppet-style.md`。
- **ink-wash**：畫面 60–80% 留白；朱紅只用一次；題字直排放在留白處；轉場用墨暈或手卷橫移。
- **math-dark**：公式用 KaTeX 或 Manim；同一變數全片同色，寫進 `color_semantics`。
- **picture-book**：開了手寫感圖層（粗、彎、像蠟筆）；一頁一句話，字比其他風格大一級。
- **magazine**：標題寫結論；字級只用三級但差距 ≥6 倍；允許大字出血被裁切。
- **isotype**：一個圖示代表固定數量，圖例先出現；絕對不用放大圖示表示數量。
- **living-screencast**：每個按鈕、選單名稱都要對照官方說明文件；介面是重畫的，不放真截圖；游標是使用者、像素小助手是軟體。
- **neon-circuit**：作者品牌；主色只給訊號與主角，不加外發光。

新增或修改風格卡後：`python scripts/style_catalog.py --render`（重寫上面兩張表、重產預覽圖與索引頁）。
