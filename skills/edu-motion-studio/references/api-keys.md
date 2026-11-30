# API 金鑰：最簡單的設定方式

**什麼時候讀**：要配音（ElevenLabs）或要用 Gemini Omni 生成影片素材（`omni_gen.py`），而使用者還沒設定時。
**鐵律**：絕不請使用者把 key 貼進對話；key 只在使用者自己的終端機、或雲端環境的設定頁輸入。

## 依情況選一條（由簡單到進階）

| 情況 | 做法 | 使用者要做的事 |
|---|---|---|
| 只要配音 | **ElevenLabs 連接器**（不用 key） | Claude「設定 → 連接器」→ ElevenLabs → 連接、登入 |
| 在自己電腦用 Claude Code（最常見） | **設定精靈** `setup_keys.py` | 開終端機貼一行指令，照提示在網頁拿 key、貼回終端機，精靈會立刻驗證 |
| 在 claude.ai/code 雲端環境 | **Network secret** | 環境設定 → Network secrets 新增一筆（見下） |
| 有 GCP 專案與額度（學校、教育計畫 credit） | **Vertex AI**（`gcloud auth application-default login`） | Omni 影片生成目前只在 Gemini API 實測可用；先用 `google_video_scan.py` 看能用哪些模型 |

## 設定精靈（本機）

```bash
python scripts/setup_keys.py gemini
```

精靈會：
1. 用瀏覽器打開取得 key 的網頁，列出 3–4 個步驟；
2. 請使用者在**終端機**貼上 key（畫面不顯示，不經過對話）；
3. **立刻做一次唯讀驗證**（列出模型，不花錢），錯誤用中文說明怎麼修；
4. 存到 `~/.config/edu-motion-studio/.env`（權限 600，所有專案共用）；加 `--project` 改存在專案的 `.env` 並自動加進 `.gitignore`。

之後所有腳本都從這裡讀：環境變數 → 專案 `.env` → `~/.config/edu-motion-studio/.env`（`scripts/keys.py`）。
檢查：`python scripts/setup_keys.py --check`（不印出 key）。

在 Claude Code 裡，Agent 不能替使用者輸入 key：請使用者開一個自己的終端機視窗執行上面那行，完成後回來說「好了」，Agent 再跑 `--check`。

## 雲端環境（claude.ai/code）

1. 點 session 標題列上的雲端環境名稱 → **Edit**。
2. **Network secrets** 新增：

   | 服務 | Host | Header |
   |---|---|---|
   | Gemini（Omni 影片） | `generativelanguage.googleapis.com` | `x-goog-api-key` |
   | Vertex AI express（`AQ.` 開頭的 key） | `aiplatform.googleapis.com` | `x-goog-api-key` |
   | ElevenLabs | `api.elevenlabs.io` | `xi-api-key` |

**存檔後重新打開確認 Header**：有些版本的設定頁會把自訂 Header 存回預設的 `Authorization`（`get_environment` 看得到 `header_names`）。存不住時直接改用 Environment variables 的 `GEMINI_API_KEY`（`AQ.` 或 `AIza` 開頭都可以，腳本會自動判斷送到哪裡），再開新 session。

**Header 一定要填 `x-goog-api-key`，不要選 `Authorization`、不要加 `Bearer`**：Gemini API 不接受 `Authorization: Bearer <API key>`，會回 `CREDENTIALS_MISSING`。設定頁不能自訂 Header 時，改在 Environment variables 加 `GEMINI_API_KEY=…`（明文、同環境的 session 都讀得到），再開新 session。

3. 存檔後回來說「好了」；Agent 跑 `python scripts/setup_keys.py --check gemini` 驗證（代理會在送出時填上 key，Agent 看不到值）。

**放對欄位**：key 要放在 **Environment variables**（`GEMINI_API_KEY=…`），不是 **Setup script**。Setup script 是每次開機執行的指令，裡面寫 `GEMINI_API_KEY=…` 只會在那支腳本裡生效，session 讀不到，而且會把 key 以腳本原文存起來；放錯了要移走並重建 key。

## 看 key 從哪裡來，不要只看開頭

| key | 從哪裡來 | 送到哪個 Host |
|---|---|---|
| `AIza…`，或 `AQ.…` 且 Cloud Console 顯示「繫結的帳戶」是 `ais-gemini-key-…` | AI Studio（Gemini API） | `generativelanguage.googleapis.com` |
| `AQ.…`，在 Vertex AI Studio express mode 建立 | Vertex AI | `aiplatform.googleapis.com` |

AI Studio 新發的 key 也是 `AQ.` 開頭，所以 `keys.gemini_check()` 一律先試 Gemini API，`AQ.` 開頭又失敗時才改試 Vertex。
AI Studio 建的 key 由 AI Studio 管理：在 Cloud Console 修改它的「API 限制」會回「無法儲存」，不用改，送到 Gemini API 就能用。

## 常見錯誤（精靈與 `--check` 會自動翻譯）

| 錯誤碼 | 意思 | 修法 |
|---|---|---|
| `API_KEY_SERVICE_BLOCKED` | key 有 API 限制、不允許送去的那個 API（AI Studio 的 key 送到 Vertex 也是這個錯） | **在 AI Studio 重建一把 key**；或在 Cloud Console 憑證頁把 Generative Language API 加進允許清單 |
| `ACCESS_DENIED`（403） | 送出的 key 是空的，或專案不能用 Gemini API | 雲端環境：重新在 Network secret 的 Value 貼上 key（改 Header 時值會被清空）；本機：確認專案已啟用 Generative Language API、不是被管理員關掉的 Workspace 帳號 |
| `CREDENTIALS_MISSING` | 請求沒帶到 key；雲端環境多半是 Header 設成 Authorization | Header 改成 `x-goog-api-key` |
| `API_KEY_INVALID` | key 打錯、刪除 | 重新複製或重建 |
| `SERVICE_DISABLED` | 專案沒啟用要用的 API | AI Studio 的 key 送到 Gemini API 會自動啟用；送到 Vertex 要在 Cloud Console 啟用 Vertex AI API |
| key 可以用但看不到 Omni 模型 | 專案沒開帳單 | AI Studio → Billing 開啟帳單（Tier 1） |
| `400 only supports Interactions API` | 用 `generateContent` 呼叫 Omni | 改用 `omni_gen.py`（Interactions API） |

## 費用與確認

- 驗證、列模型：免費。
- 配音與影片生成會花錢：每次生成前先估價、等使用者同意（`voice-tts.md`、`omni_gen.py` 的估價關卡）。

## Omni 影片素材（`omni_gen.py`）

```bash
python scripts/omni_gen.py "純白背景，藍色圓點從左平移到右" --seconds 3 --style flat-geo --out assets/clips/dot.mp4
```

1. 不加 `--yes`：只印出完整提示詞與估計用量，不送出。把估價給使用者看，**同意後**再加 `--yes`。
2. `--yes`：送 1 次、不自動重試；存 mp4，輸出資料夾的 `omni_log.jsonl` 記下提示詞、用量、interaction id。
3. 同一個模型＋同一段提示詞會命中快取（`~/.cache/edu-motion-studio/omni/`，可用 `OMNI_CACHE` 改），不再花錢。
4. `--style` 會把風格卡的色盤、特徵、禁忌附在提示詞後面；`--aspect 9:16` 給直式。

實測（2026-11，`gemini-omni-1.2-flash`）：要 2 秒回 3.03 秒、1280×720、24fps、H.264＋AAC；影片輸出約 17,400 tokens，約 20 秒回傳。
金額以 AI Studio 價目為準；知道單價時加 `--price-per-mtok` 讓估價顯示美元。
