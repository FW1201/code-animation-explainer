# Changelog

## v3.0 第三輪（2026-11）

新增
- `omni_gen.py`：Gemini Omni 影片素材生成（Interactions API）。預設只估價，`--yes` 才生成；快取、`omni_log.jsonl` 紀錄、`--style` 把風格卡色盤與禁忌寫進提示詞。

變更
- 影片生成改用 Gemini Omni，移除 Veo：`keys.py`、`google_video_scan.py`、`setup_keys.py`、`doctor.py`、`references/api-keys.md`。
- `keys.gemini_check()`：`AQ.` 開頭的 key 先試 Gemini API（AI Studio 新發的 key 也是 `AQ.`），失敗才改試 Vertex express。
- `SERVICE_DISABLED`、`ACCESS_DENIED` 的中文說明分清楚 Gemini API 與 Vertex AI。

## v3.0 第二輪（2026-11）

新增
- 9 張風格卡（共 25 張）：`pixel-8bit`、`kinetic-type`、`low-poly`、`cinematic-3d`、`retro-terminal`、`product-ui`、`lacquer-gold`、`data-physics`、`felt-craft`，各附預覽板與素材校樣；kit.css 新材質（pixelgrid、lowpoly、film、scanline、lacquer＋`.paper`、felt＋`.stitch`）與直式 `.stage.portrait`。
- Three.js 決定性 3D：`three-kit.js`（`TK.stage／track／label`、explode、assemble、xray、orbit、dolly、sweep、reveal、voxels），`render_seek.mjs --gl`，`references/three-3d.md`；附 three.js r159（MIT）。
- 配樂節拍格線：`bgm.py --beats`、`--mode chip`；`beat.js`（`BEAT／BAR／SNAP`）；`build_captions.py --beats`、`sync_check.py --beats`。
- 輔助工具：`patterns.js`（六種朝代紋樣帶）、`physics.js`（預先模擬的決定性堆疊與碰撞事件）、`pixel.js`（320×180 像素畫布、精靈、點陣字）。
- Remotion 範本 `templates/remotion/` 與 `style_to_remotion.py`。
- `references/style-recipes.md`：外部畫風配方（CC BY 4.0）與教學精選案例。
- API 金鑰：`setup_keys.py` 設定精靈、`keys.py`、`references/api-keys.md`；`google_video_scan.py` 唯讀掃描可用的影片模型。
- 範例：`kinetic-type-synonyms`（9:16）、`lowpoly-water-cycle`（3D）、`pixel-quiz-interactive`（影片＋互動）。

修正
- kit.css 字幕條在直式畫面超出寬度。
- `three-kit` 的 `TK.stage` 相機高度參數改名 `camHeight`（原本和畫布高度衝突）。

## v3.0 第一輪（2026-11）

**改名**：`code-animation-explainer` → `edu-motion-studio`（skill 資料夾、`SKILL.md` 的 `name`、repo）。升級步驟見 README「從舊版升級」。

**授權**：MIT → AGPL-3.0（因移植 OpenMontage）。v2 以前的版本仍是 MIT。見 `NOTICE.md`。

新增
- ②-1 分鏡體檢：`slideshow_risk.py`（6 維度反投影片評分）、`variation_check.py`（11 項變化檢查），gate 檔 `storyboard-review.md`。
- `storyboard.json` 頂層 `taste_profile`（三旋鈕＋design_read，依年級預設值）與 `delivery_promise`；`references/taste-profile.md`。
- 參考影片分析 `ref_analyze.py` 與 `references/reference-analysis.md`；方向板第四套邏輯「照這支做」。
- `references/scripts-index.md`；`tests/`（pytest）與 GitHub Actions CI。
- `doctor.py` 檢查參考影片路線的套件。

變更
- `SKILL.md` 從約 200 行精簡到 99 行，細節移到 references。
- 出片前固定檢查從 10 步變 11 步（加入分鏡體檢）。
- `bgm.py` 新增 `--mode qin`（輸出與舊 `bgm_qin.py` 逐位元組相同）。

移除
- `verify_vo.py`（Whisper 讀音檢核，抓不到聲調錯誤；改用 `pron_check.py`）。
- `bgm_qin.py`（併入 `bgm.py --mode qin`）。
