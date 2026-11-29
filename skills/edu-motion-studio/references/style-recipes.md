# 風格配方庫（外部參考）

**什麼時候讀**：方向板邏輯 ② 標杆遷移、寫新風格卡、或使用者說「想要像某某那種感覺」時，先在這裡找最接近的配方，再對應到本 skill 的風格卡。

配方是一段英文「畫風鎖定」描述，可以貼在提示詞後面；但在本 skill 裡，**配方只是起點**：真正的風格由風格卡的 tokens、原生招式與 `style_lint.py` 把關。

來源與授權：
- 12 段配方原文與精選案例：[awesome-opus-5-5-video-styles](https://github.com/HiAPIAI/awesome-opus-5-5-video-styles)（© HiAPI，**CC BY 4.0**，commit `66740f9`）。配方原文照錄，中文說明與對應為本 skill 所加。
- 教學精選：[awesome-opus5-5-videos](https://github.com/yihui-dev/awesome-opus5-5-videos)（© yihui-dev，MIT，commit `92aee2f`）。
- 案例的提示詞與影片屬原作者所有；這裡**只列標題、作者與原帖連結**，不轉載提示詞全文。

## 12 類配方 → 本 skill 風格卡

### 手繪・線稿・漫畫（`handdrawn`）

對應風格卡：`sketch-board`、`whiteboard`、`chalkboard`

```text
Style: hand-drawn. Every shape is drawn as wobbly pencil or ink lines on off-white paper, redrawn slightly every few frames (line boil). Limited palette: ink black plus one accent colour. No gradients, no 3D, no glossy UI. Hand-lettered labels only where needed.
```

精選案例：[谈话视频剪辑加字幕特效](https://x.com/sab8a/status/2103144778481475686)（@sab8a）；[Distilbook动态宣传片](https://x.com/itisRazak/status/2103517930424332386)（@itisRazak）；[恐怖披萨店完整音乐MV](https://x.com/ParanoidAmerica/status/2103570879619686717)（@ParanoidAmerica）

### 拼貼・剪紙・沙畫（`collage`）

對應風格卡：`vox-paper`、`puppet-shadow`

```text
Style: handmade collage. Build every frame from flat cut-out pieces (paper, photo scraps, card) with torn edges, soft drop shadows and visible paper texture; pieces move in stop-motion steps on twos (12 fps). Warm, slightly faded colours.
```

精選案例：[现代风格彼得盖布瑞尔MV](https://x.com/DavidShulmanFL/status/2103336310089842921)（@DavidShulmanFL）；[手绘风格品牌介绍动画](https://x.com/TomAndrieu96707/status/2103411144899875264)（@TomAndrieu96707）；[纸艺风格分形可视化](https://x.com/jrayon/status/2102861376184054015)（@jrayon）

### 像素（`pixel`）

對應風格卡：`pixel-8bit`

```text
Style: pixel art. Render the scene at 320×180 on a fixed 16–32 colour palette and scale it up with nearest-neighbour (no smoothing, no anti-aliasing). Sprites animate in 2–4 frame cycles; parallax background layers; chiptune audio.
```

精選案例：[像素风巫师施法动画](https://x.com/majidmanzarpour/status/2102476258948927543)（@majidmanzarpour）；[韩国中秋节像素动画](https://x.com/hoyoyoda/status/2103400046922543147)（@hoyoyoda）；[加密货币主题动画](https://x.com/0xEvinho/status/2103212966703436195)（@0xEvinho）

### 扁平卡通（`cartoon`）

對應風格卡：`flat-geo`、`felt-craft`

```text
Style: flat 2D cartoon. Bold rounded shapes with thick dark outlines, flat fills with one shade tone, squash-and-stretch on every move, big expressive eyes. Bright, saturated palette; simple layered backgrounds.
```

精選案例：[手游宝箱开启高光演出](https://x.com/op7418/status/2104085484347818226)（@op7418）；[茶杯头风格迷你游戏](https://x.com/TaylorBereiter/status/2104045641706189192)（@TaylorBereiter）；[鸡尾酒调制配方动画](https://x.com/Ror_Fly/status/2102853258582880547)（@Ror_Fly）

### 電影感 3D（`cinematic3d`）

對應風格卡：`cinematic-3d`

```text
Style: cinematic 3D in Three.js/WebGL. Physically based materials, one strong key light with soft shadows, depth of field, slow dolly or orbit camera moves, subtle film grain and colour grade. 24 fps, 2.39:1 letterbox optional.
```

精選案例：[复古物件无限缩放动画](https://x.com/koldo2k/status/2103129343253778767)（@koldo2k）；[精美鹈鹕骑自行车动画](https://x.com/AxtonLiu/status/2103119648271290566)（@AxtonLiu）；[迷幻催眠动态图形秀](https://x.com/monokern/status/2103563538828832979)（@monokern）

### 低多邊形・體素（`lowpoly`）

對應風格卡：`low-poly`

```text
Style: low-poly / voxel. Faceted flat-shaded geometry (or cubes), isometric or high three-quarter camera, pastel palette with one saturated accent, soft ambient occlusion, objects bounce and pop in with overshoot.
```

精選案例：[3D俯视角赛车游戏](https://x.com/_nieGRAMotny_/status/2103128800909197521)（@_nieGRAMotny_）；[动态设计师感谢用户短片](https://x.com/Sudiyasa_/status/2103638831669076027)（@Sudiyasa_）；[动态设计作品集展示](https://x.com/levabashidze/status/2103786742520184909)（@levabashidze）

### 生成藝術・霓虹（`generative`）

對應風格卡：`neon-circuit`（只取「程序生成」，不取霓虹光暈）

```text
Style: generative art. Everything is procedural: particles, flow fields, shaders or tiling geometric patterns driven by time and audio. Dark background with neon or a bold 3–4 colour palette; motion locked to the beat.
```

精選案例：[Claude与GPT史诗对决动漫](https://x.com/ishuagra02/status/2103247844542922825)（@ishuagra02）；[动态图形设计师作品集](https://x.com/eyishazyer/status/2103816865852129686)（@eyishazyer）；[Tron光速游戏](https://x.com/0xRathi/status/2102986585004511319)（@0xRathi）

### 動態排版（`typography`）

對應風格卡：`kinetic-type`、`magazine`

```text
Style: kinetic typography. One or two bold typefaces, huge words that snap, stretch, mask and wipe on the beat; a strict grid; 2–3 colours with one electric accent; hard cuts every 0.5–1 s; no stock imagery.
```

精選案例：[TechHalla品牌动态标识](https://x.com/techhalla/status/2103411244468498547)（@techhalla）；[创意动态图形全力演示](https://x.com/sudo_kiran/status/2103463886372696074)（@sudo_kiran）；[动态设计师作品展示卷](https://x.com/rendesr/status/2103395846578676116)（@rendesr）

### 產品 UI 宣傳片（`productui`）

對應風格卡：`product-ui`、`living-screencast`

```text
Style: product launch film. Recreate the product's real UI states as crisp vector screens, a moving cursor that clicks through one flow, smooth spring easing, soft shadows on a light background, a single headline per beat, logo lockup at the end.
```

精選案例：[苹果风品牌发布影片](https://x.com/twoclipping/status/2103835273813496100)（@twoclipping）；[产品功能动态展示片](https://x.com/ann_nnng/status/2103723183899852885)（@ann_nnng）；[Wrapscribe品牌视频](https://x.com/shribuilds/status/2102827288190689364)（@shribuilds）

### 復古・終端・老電影（`retro`）

對應風格卡：`retro-terminal`

```text
Style: retro. Either monochrome film (grain, gate weave, flicker, vignette, 18 fps) or a CRT terminal (green or amber phosphor, scanlines, ASCII art, type-on text with a blinking cursor). No modern gradients.
```

精選案例：[1906年旧金山市场街复原](https://x.com/alexalbert__/status/2102466523164274839)（@alexalbert__）；[英式低频电子音乐创作](https://x.com/Rames_Jusso/status/2103200703598776559)（@Rames_Jusso）；[迪士尼风AI对比动画](https://x.com/JehielPather/status/2102522446654190017)（@JehielPather）

### 科普圖解・資料視覺化（`explainer`）

對應風格卡：`data-journal`、`iso-infographic`、`math-dark`

```text
Style: explainer. One idea per scene, built step by step: axes draw on, values count up, arrows point, labels fade in next to what they name. Clean off-white or dark background, one highlight colour for the thing that matters.
```

精選案例：[动态设计师作品集展示](https://x.com/himanshutwtxs/status/2103495232637882858)（@himanshutwtxs）；[Transformer原理讲解视频](https://x.com/dotey/status/2103683057689522564)（@dotey）；[动漫风社媒动画](https://x.com/emollick/status/2103272686570918334)（@emollick）

### 寫實・真人・實拍感（`photoreal`）

對應風格卡：不做風格卡（本 skill 是程式畫出每一格）；真實素材走 `assets` 與 `AS.photo`

```text
Style: photoreal edit. Use the supplied real footage or photos (or call a video model for new shots), cut on the beat, add restrained typography, colour-match every shot to one grade, and keep motion graphics minimal.
```

精選案例：[AI奇点流行音乐MV](https://x.com/anabology/status/2103534482930491441)（@anabology）；[极简风格产品发布片](https://x.com/twoclipping/status/2102554209166000267)（@twoclipping）；[水循环动画](https://x.com/higgsfield_ai/status/2102781807179735211)（@higgsfield_ai）

## 教學精選（yihui-dev 清單）

| 案例 | 學什麼 | 對應 |
|---|---|---|
| [dotey](https://x.com/dotey/status/2103964025683927166) | 中華文明史編年片：宣紙白描與玄底泥金交替、紋樣隨朝代演進、五聲音階配樂踩拍 | `lacquer-gold`、節拍格線 |
| [woojinrad](https://x.com/woojinrad/status/2106083299462455731) | 彩色鉛筆繪本風解說（純 canvas 繪製） | `picture-book`（彩色鉛筆變體） |
| [rneayan](https://x.com/rneayan/status/2103400657856417829) | 各國人口彈珠：1 顆＝100 萬人，碰撞音效同步 | `data-physics` |
| [egeberkina](https://x.com/egeberkina/status/2105029713445949521) | 地震：可操作的板塊沙盒 | `data-physics`、互動教材 |
| [aichrislee](https://x.com/aichrislee/status/2107985027254378670) | 互動 3D 心臟（動脈、靜脈、內部構造） | `cinematic-3d`、`TK.xray` |
| [0xSpikez](https://x.com/0xSpikez/status/2108550549532483865) | 可拆解的 3D 渦扇引擎，每一級都有標籤 | `low-poly`、`TK.explode` |
| [techartist_](https://x.com/techartist_/status/2105350783416021472) | 房屋分階段蓋起來＋X 光透視 | `low-poly`、`TK.assemble` |
| [JakubAntowski](https://x.com/JakubAntowski/status/2105245285916020905) | 毛氈小藍帽：呼吸、眨眼、squash & stretch | `felt-craft` |
| [koldo2k](https://x.com/koldo2k/status/2104114332430741714) | 色相環 20 秒動態解說 | `kinetic-type`／`flat-geo` |
| [cagrimbakirci](https://x.com/cagrimbakirci/status/2104011756397842869) | 眼睛如何演化（每張視網膜圖都是程式畫的） | `flat-geo`、`iso-infographic` |
| [Drake5112](https://x.com/Drake5112/status/2108394129000661428) | 網路效應互動簡報（使用者數 × 連結數） | 互動教材、`data-journal` |
| [eyadnour](https://x.com/eyadnour/status/2108314868189172216) | QR code 如何儲存與修復訊息（Three.js＋音效） | `low-poly` |
| [yankis0x](https://x.com/yankis0x/status/2103502194578174321) | 「每一格都是時間的純函數」：歌曲 → numpy 節拍格線 → 單一 HTML → Playwright 渲染 | 節拍格線、`render_seek.mjs` |
| [HenrygSing](https://x.com/HenrygSing/status/2106208175792050247) | 先寫 STORYBOARD.md 再一場一場搭（Kurzgesagt × 皮克斯開場） | 本 skill 的 ② 分鏡流程 |

## 怎麼用

1. 使用者描述的感覺 → 上表找最接近的類別 → 看「對應風格卡」。
2. 有對應卡：直接用那張卡做方向板；配方裡提到、卡片沒有的細節，用 `--set` 調參或寫進 `direction-approved.md` 的 TREATMENT。
3. 沒有對應卡：複製最接近的卡、依配方改寫成新風格卡（`style-system.md` §3），跑 `style_apply.py` 檢查對比度，再跑 `style_catalog.py --render --only <id>` 產生預覽。
4. 看精選案例前先確認連結還在；引用畫面、節奏或手法時，在 `facts.md` 記下作者與網址。
