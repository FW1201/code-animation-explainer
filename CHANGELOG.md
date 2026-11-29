# Changelog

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
