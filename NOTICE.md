# NOTICE

edu-motion-studio（舊名 code-animation-explainer）
Copyright (C) 2026 Kevin Wu (FW1201)

本專案自 v3 起以 **GNU Affero General Public License v3.0**（AGPL-3.0）發布，全文見 [`LICENSE`](LICENSE)。
v2 以前（commit `b6c1241` 之前）的版本以 MIT 發布，已取得那些版本的人仍可依 MIT 使用。

## 移植自 OpenMontage（AGPL-3.0）

來源：<https://github.com/OpenMontageInc/OpenMontage>，commit `2e003e65fa99a0f329478a2c1cdcf26bc481933a`。
以下檔案移植並修改自 OpenMontage，檔頭都有標註原始路徑。修改內容：拿掉 `tools.base_tool`／`tool_registry` 框架、改讀本 skill 的 `storyboard.json` 欄位、改成可單獨執行的 CLI、加入中文規則。

| 本專案檔案 | OpenMontage 原始檔 |
|---|---|
| `skills/edu-motion-studio/scripts/slideshow_risk.py` | `lib/slideshow_risk.py` |
| `skills/edu-motion-studio/scripts/variation_check.py` | `lib/variation_checker.py` |
| `skills/edu-motion-studio/scripts/sb_fields.py` | `lib/delivery_promise.py`（類型清單） |
| `skills/edu-motion-studio/scripts/ref_analyze.py` | `tools/analysis/video_analyzer.py`、`scene_detect.py`、`frame_sampler.py`、`audio_energy.py`、`transcript_fetcher.py`、`video_downloader.py` |
| `skills/edu-motion-studio/scripts/style_to_remotion.py`、`templates/remotion/src/types.ts` | `lib/hyperframes_style_bridge.py`、`remotion-composer/src/Root.tsx`（ThemeConfig 結構，改寫） |
| `skills/edu-motion-studio/references/taste-profile.md` | `skills/meta/taste-direction.md` |
| `skills/edu-motion-studio/references/reference-analysis.md` | `skills/meta/video-reference-analyst.md` |

## 其他第三方

| 項目 | 授權 | 位置 |
|---|---|---|
| [Rough.js](https://github.com/rough-stuff/rough) © Preet Shihn | MIT | `assets/vendor/rough.js`、`rough.LICENSE` |
| [three.js](https://github.com/mrdoob/three.js) r159 © three.js authors | MIT | `assets/vendor/three.min.js`、`three.LICENSE` |
| [hanzi-writer-data](https://github.com/chanind/hanzi-writer-data)（Make Me a Hanzi，字形 AR PL KaitiM） | Arphic Public License | `vendor/hanzi/ARPHICPL.TXT` |
| [huashu-design](https://github.com/alchaincyf/huashu-design) © alchaincyf | MIT | 風格構築方法（改寫） |
| [lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar) © LemoLab | MIT | 風格語法層、四種風格（改寫） |
| [awesome-opus-5-5-video-styles](https://github.com/HiAPIAI/awesome-opus-5-5-video-styles) © HiAPI，commit `66740f9` | CC BY 4.0 | 風格配方（v3 第二輪的 `references/style-recipes.md`） |
| [awesome-opus5-5-videos](https://github.com/yihui-dev/awesome-opus5-5-videos) © yihui-dev，commit `92aee2f` | MIT | 風格方向參考與案例連結（v3 第二輪） |
| 範例中的網頁截圖 | 著作權屬原網站 | `examples/` |
