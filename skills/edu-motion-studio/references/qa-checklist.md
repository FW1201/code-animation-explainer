# 驗收清單（每幕與全片）

## 出片前固定順序（每次重新渲染前都從頭跑；任何一步不通過就修好再往下）
| # | 指令 | 通過標準 |
|---|---|---|
| 1 | `python scripts/doctor.py` | 必要項目缺 0 個 |
| 2 | 改過分鏡時：`python scripts/slideshow_risk.py storyboard.json`、`python scripts/variation_check.py storyboard.json` | 平均 < 3.0 且任一維度 < 4.5；違規 0（或 `storyboard-review.md` 有寫理由） |
| 3 | `python scripts/style_lint.py style/tokens.json compositions/` | 錯誤 0；警告逐條確認 |
| 4 | 改過旁白或 `tts` 時：`hanzi_prep.py`、`font_subset.py` 重跑，再 `sync_check.py storyboard.json --html compositions/ --cues captions/cues.json --vo vo/` | 每個 `AT()` 關鍵字都在旁白裡、字幕用字＝narration（沒有同音字）、每幕都有音檔 |
| 5 | `python scripts/pron_check.py storyboard.json --vo vo/` | 讀錯 0、缺音檔 0；「待確認」附秒數請使用者試聽 |
| 6 | `python scripts/read_check.py captions/cues.json --storyboard storyboard.json --timeline captions/timeline.json` | 不足 0 |
| 7 | `node scripts/render_seek.mjs page.html - --scan 0.25`（HyperFrames：`npx hyperframes check`＋逐階段截圖） | 重疊 0 |
| 8 | `render_seek.mjs page.html shots/ --at <snapshot-times>` 截圖目視 | 標題字型一致（中文筆順字與英數同一種楷體，沒有退回系統字型）、筆畫寫完、筆尖在最上層看得到；圖片裡的字不和字幕疊 |
| 9 | 渲染後：`ffprobe` | 1920×1080、30fps、h264＋AAC；**片長＝timing 總長（誤差 ≤0.1 秒）** |
| 10 | `ffmpeg -i final.mp4 -af volumedetect -f null -`、`-af ebur128` | max ≤ −1 dB；整體響度約 −16 LUFS（±1） |
| 11 | `ffmpeg -i final.mp4 -af silencedetect=noise=-40dB:d=2 -f null -` | 長靜音只出現在預期位置（幕間、片尾） |

修正後重跑受影響的步驟，並重截同一批時間點，確認修好、也沒有造成新問題。

## 每幕（寫完就截圖檢查，至少取 3 個時間點：開頭、中段、結尾前）
- [ ] 文字沒有溢出卡片或畫面；中文沒有變成方框（字型有載入）
- [ ] 元素對齊網格，沒有非刻意的重疊
- [ ] 截圖卡、圖示沒有壓到字幕區（底部 180px）
- [ ] 動畫出現時機對上旁白關鍵字（用 AT 錨點）
- [ ] 上一個階段的元素已淡出，沒有殘影
- [ ] 截圖都有來源標示
- [ ] 用 snapshot-times.txt 逐階段截圖：元素在自己的容器內、清單不壓說明、圖形不碰標題線、數字不超出右緣、標籤不壓圖、標題不怪斷行
- [ ] 動畫順序符合概念邏輯（階層由上而下逐層長出）

## 風格（每幕，詳見 style-system.md）
- [ ] 載入了 `style/tokens.css`、`kit.css`、`tokens.js`；舞台掛了風格卡的材質 class
- [ ] `python scripts/style_lint.py style/tokens.json compositions/` 錯誤 0；警告逐條確認
- [ ] 顏色照 `color_semantics` 用（同一概念全片同色）
- [ ] 至少用了一個風格卡招牌動作與指定轉場
- [ ] 風格辨識測試：遮掉文字，一眼認得出是哪個風格
- [ ] 沒有 emoji 圖示、紫藍漸層、霓虹光暈、假資料

## 素材與文字元素（每幕，詳見 visual-resources.md §2）
- [ ] 照片、圖示、插畫都透過 `AS.photo／AS.icon／AS.recolor`（或 `data-as`＋`AS.apply()`）放進畫面；沒有未處理的原圖
- [ ] 風格卡說不用照片（`assets.photo.allowed: false`）或不用圖示（`icon.mode: none`）時，畫面上沒有
- [ ] 圖示線寬、端點、顏色全片一致；手寫類風格的圖示是重畫的手繪線
- [ ] 標籤、數字、引文、強調只用 `.el-label／.el-num／.el-quote／.el-emph`，沒有各幕自己寫一套
- [ ] 截圖與照片標了來源；沒有 emoji、3D 圖示、彩色漸層插畫

## 手寫感與閱讀（每幕）
- [ ] 手寫線條都用 `SK.*` 並有 id（seed 固定）；`style_lint.py` 沒有 Rough.js seed 錯誤
- [ ] `read_check.py` 零不足：字幕 ≥1.8 秒、每秒 ≤6 字；字卡 ≥ 字數÷4.5＋1.5 秒；標題卡 ≥4 秒
- [ ] 出場順序符合這一幕的教學任務（`storyboard-craft.md` §6）

## 動態與運鏡（每幕，詳見 motion-language.md）
- [ ] hero element 在這一幕的狀態符合 `hero_state`；換幕不是整頁淡出淡入
- [ ] 封面測試：`check_times` 截圖，每幀 ≤3 個活躍元素、有一個明確焦點
- [ ] 隨便暫停一個非重點時刻，畫面仍有閒置運動
- [ ] 15 秒內鏡頭變化 ≤4 次；推近 ≥1.25x 且有具體錨點；結尾回全景
- [ ] 每幕開頭幀沒有「不該在場」的元素（immediateRender 幻影）
- [ ] 推近後的文字清楚（相機層用 CSS zoom，不是 scale）

## 內容（錄音前，詳見 review-gates.md）
- [ ] 每個數字、統計量都有出處；沒有原始數值的圖只畫方向並標註
- [ ] 自行加的詮釋已標出、驗算過，並經使用者同意
- [ ] 多案例影片有「案例關係地圖」幕；每個方法有核心概念＋一行總結

## 配音（每幕）
- [ ] `pron_check.py` 讀錯 0 處；「待確認」的位置已請使用者試聽
- [ ] 用過 `tts` 同音字替換的幕，字幕（`narration`）仍是正確用字
- [ ] 生成前已避開多音字、關鍵詞不放在音檔第一個字（`voice-tts.md`）
- [ ] 錄音前已估算額度（多版本翻倍）

## 全片
- [ ] 引擎檢查零錯誤（HyperFrames：`npx hyperframes check`，含版面與 WCAG 對比度）
- [ ] 轉場色塊完全離開畫面、沒有殘留
- [ ] 字幕沒有孤字換行、沒有閃爍、關鍵詞高亮時機正確
- [ ] 出片前固定順序 8–10 全部通過；背景音樂明顯低於人聲（ducking，見 audio-design.md）
- [ ] 音效密度符合風格卡 `sound.sfx_density`；只配在答案揭曉、焦點轉移、章節轉換
- [ ] 片尾出處頁與說明欄出處一致；TTS 服務要求的標註已加上
- [ ] 字型已用 `font_subset.py` 做成本機子集，渲染時不連網；畫面沒有方框字
- [ ] 關鍵時刻主體 ≥ 畫面高 1/3；沒有同色疊同色（紅字放紅底）；轉場中沒有空白幀
- [ ] 至少兩次靜默；動作都有材質對的聲音（`audio-design.md`）

## 常見錯誤與修法
| 症狀 | 原因 | 修法 |
|---|---|---|
| 某段畫面空白 | 階段切換太快，被下一階段覆蓋 | 把示範拉到旁白真正描述它的句子 |
| 色塊停在畫面邊 | 位移距離不足（斜切＋寬度） | xPercent 拉到 ±190 |
| 一次寫入大檔失敗 | 平台單次寫入逾時 | 拆成 .css/.html/.js 與 .b/.c 小檔 |
| 字幕最後一行只有一個字 | 寬度剛好卡住 | `text-wrap: balance` |
| 動畫和聲音對不上 | 寫死秒數 | 改用 AT("關鍵字") 並重新建置 |
| 配音唸錯字或聲調（猜→踩、澱→沼） | multilingual_v2、多音字、模型對某詞發音偏差 | 改 `eleven_v3`＋繁體原文；重錄兩版挑通過的；仍錯就用 `tts` 欄位同音字繞過；全程以 `pron_check.py` 檢核 |
| scribe／Whisper 顯示配音正確，但聽起來唸錯 | 辨識模型的語言模型把錯音「猜回」正確字 | 改用 `pron_check.py`（無語言模型的 CTC 辨識，看得出聲調） |
| 連接器配音的字幕對不準 | 連接器沒有字級時間戳 | `align_audio.py --asr` 逐字對時 |
| 片長比預估長很多 | 用了錯誤語速 | 依所選聲音實測語速估算（`voice-tts.md` 語速表；連接器路線用第一幕實測） |
| 改寫旁白後某段動畫沒出現或報錯 | `AT("關鍵字")` 的字串已經不在旁白裡 | `sync_check.py` 找出來，改錨點用字 |
| 標題裡的英數字型和中文不一樣 | `--font-write` 字型沒下載到本機 | 重跑 `font_subset.py`（偵測到 SK.write 會自動加上 LXGW WenKai TC） |
| check 通過但使用者仍發現重疊／溢出 | 只抽幕中間點截圖，漏掉某階段 | 用 snapshot-times.txt 逐階段截圖 |
| 圖上數字被質疑 | 沒有原始數值卻畫了示意數字 | 改成只畫方向（▲▽、粗細），標註不代表實際數值 |
| 樹狀圖看起來怪 | 先撒節點再連線 | 由上而下逐層長出 |
| 觀眾不懂案例之間的關係 | 缺少導覽 | 案例前加「關係地圖」幕與每個方法的核心概念 |
| 配音中途 401 | 額度用完 | 錄音前估算額度；停下請使用者處理 |
| 字幕把引號內的話切成兩半 | 斷句沒考慮引號 | build_captions 已避開引號內斷句並自動補齊引號 |
| 第 5 幕之後風格越來越像通用簡報 | 寫死色碼、字型、秒數，退回模型預設 | 只用 tokens 與 `M.*`，跑 `style_lint.py` |
| 換了風格但看起來只是換色 | 只改了色彩層 | 風格卡 7 層一起換：字型、材質、easing、招牌動作、轉場、聲音 |
| 看起來像一頁頁的簡報 | 每幕獨立排版、整頁淡出淡入 | 設 hero element 貫穿；換幕用共享元素（motion-language.md §1） |
| 元素在動畫開始前就出現 | `from()`／`fromTo()` 的 immediateRender | 先 `gsap.set` 初始狀態再 `to` |
| 推近後字變糊 | 用 transform scale 放大 | 相機層改用 CSS zoom |
| 看了會暈 | 鏡頭動太頻繁、遠焦點連跳 | 運鏡預算：15 秒 ≤4 次，遠焦點刪一鏡 |
| 某色文字看不清 | 對比度不足 | 看 `style_apply.py` 的對比度警告，該色只當大字或色塊 |
| 配樂蓋過人聲 | 沒有 ducking | sidechaincompress（audio-design.md） |
| 照片、圖示看起來和畫面不同一個世界 | 素材直接放進來，沒依風格處理 | 用 `AS.*` 處理；風格卡 `assets` 決定濾鏡、外框、線寬 |
| 各幕的標籤、數字長得不一樣 | 每幕自己寫樣式 | 只用 `.el-label／.el-num／.el-quote／.el-emph` |
| 手繪線每一幀都在抖 | Rough.js seed 是 0 | 用 `SK.*` 並給 id |
| 字幕閃一下就換 | 字太多、停太短 | `read_check.py`；拆短句、放慢語速 |
| 同風格的第二支片和第一支一模一樣 | 沒做不重複檢查 | 三候選結構＋6 項比較（`direction-boards.md`） |

## 素材補充檢查
- [ ] 外部素材：`style_proof.py <風格> --photos 你的照片…` 截圖，沒有一樣東西「像從別支影片剪過來的」
- [ ] 滿版截圖／圖片裡自帶的字不和影片字幕、標籤疊在一起（檢查器看不到像素裡的字，要目視）
