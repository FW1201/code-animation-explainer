# 腳本索引（`scripts/`）

先跑 `python scripts/doctor.py`：它會依作業系統印出缺少的工具與安裝指令（只裝這次會用到的路線）。

| 腳本 | 做什麼 | 產線步驟 | 需要 |
|---|---|---|---|
| `doctor.py` | 環境檢查，缺什麼印出安裝指令 | ① | Python |
| `setup_keys.py` | API 金鑰設定精靈：開網頁、終端機貼上、立刻驗證、存好；`--check` 檢查 | ①③ | Python |
| `keys.py` | 金鑰讀取與唯讀驗證（其他腳本共用） | — | — |
| `slideshow_risk.py` | 反投影片評分：6 維度，平均 < 3.0 且任一維度 < 4.5 才通過 | ②-1 | Python |
| `variation_check.py` | 分鏡變化檢查：景別、運鏡、高點、空話、轉場、hero 貫穿、字數、交付承諾 | ②-1 | Python |
| `sb_fields.py` | 上面兩支共用的分鏡卡欄位讀取（不用直接執行） | — | — |
| `ref_analyze.py` | 參考影片分析：切點、鏡頭長、節奏、動態分類、色盤、響度、語速、關鍵幀總覽圖 | ②-2 邏輯 ④ | ffmpeg；選用 numpy、scenedetect＋opencv、yt-dlp、youtube-transcript-api |
| `style_apply.py` | 套風格卡、產生方向板與 `style/` tokens、對比度檢查、混搭 | ②-2 | Python |
| `style_lint.py` | 抓寫死的色碼、字型、字級、easing | ⑤⑦ | Python |
| `style_catalog.py` | 風格目錄與預覽（`--render` 重新截圖） | 維護 | Python；截圖需 playwright |
| `style_proof.py` | 用真實照片、圖示做素材對齊校樣 | ④ | Python、playwright |
| `font_subset.py` | 中文字型子集（只下載用到的字，渲染時不連網） | ⑦ | Python、網路 |
| `hanzi_prep.py` | 手寫筆順資料（`SK.write`） | ⑤ | Python、npm |
| `excalidraw_prep.py` | Excalidraw 圖轉成可逐步畫出的動畫資料 | ④ | Python |
| `tts_elevenlabs.py` | API key 路線配音＋字級時間戳＋多版本擇優 | ③ | `.env` 的 key；`--takes` 需 sherpa-onnx |
| `pron_check.py` | 讀音檢核（離線 CTC 辨識，看得出聲調） | ③ | sherpa-onnx、pypinyin、numpy、ffmpeg |
| `align_audio.py` | 沒有時間戳的配音對時（`--asr` 逐字） | ③ | ffmpeg；`--asr` 另需 sherpa-onnx、pypinyin |
| `build_captions.py` | 字級時間 → 字幕 cue 與 SRT；`--beats` 讓切點踩拍 | ⑥ | Python |
| `read_check.py` | 字幕與字卡的閱讀時間 | ⑥ | Python |
| `sync_check.py` | 旁白／字幕／`AT()` 錨點／音檔同步；`--beats` 檢查切點踩拍 | ⑦ | Python |
| `render_seek.mjs` | 逐格渲染 MP4、截圖、重疊掃描；`--gl` 給 3D | ⑦ | Node 22、playwright＋chromium、ffmpeg |
| `shoot.mjs` | 批次截網頁 | ④ | puppeteer-core、Chrome |
| `bgm.py` | 程式合成配樂（`--mode general｜qin｜chip`）；`--beats` 輸出節拍格線 | ④ | numpy |
| `style_to_remotion.py` | 風格卡 tokens＋分鏡＋字幕 → Remotion 範本的 props.json | ⑤ | Python；範本需 Node |
| `google_video_scan.py` | 掃描 Google 帳號可用的 Gemini Omni 影片模型（唯讀、不花錢） | ④ | gcloud 或 Gemini API key |
| `omni_gen.py` | Gemini Omni 影片素材生成（Interactions API）：估價關卡、快取、提示詞與用量紀錄、`--style` 套風格卡 | ④ | Gemini API key（AI Studio 開帳單） |

v3 移除：`verify_vo.py`（Whisper 讀音檢核，抓不到聲調錯誤，改用 `pron_check.py`）；`bgm_qin.py` 併入 `bgm.py --mode qin`。

測試：`python -m pytest tests/`（repo 根目錄），CI 見 `.github/workflows/ci.yml`。
