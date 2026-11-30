# 3D 路線：three-kit.js（low-poly、cinematic-3d）

**什麼時候讀**：選了 `low-poly` 或 `cinematic-3d` 風格卡（`engine: "three"`），或內容需要「拆開來看、轉過去看」的立體模型：器官、地層、機械、建築、天體。

## 1. 原則：3D 也是時間的函數

- 每一格只由 `t` 決定：`window.__seek = t => K.seek(t)`。**不用** `requestAnimationFrame`、`Math.random()`、`Date.now()`、物理引擎即時運算。
- 隨機感用 `TK.rng(seed)`／`TK.lowpoly(geo, {seed})`：同一個 seed 每次渲染都一樣。
- 渲染加 `--gl`（SwiftShader 軟體 WebGL，headless 也能畫）；`tests/test_scripts.py::test_three_kit_deterministic` 確認同一時間點兩次渲染畫面一致（逐位元組相同，或 PSNR ≥ 45 dB：SwiftShader 多執行緒光柵化在部分機器上會有個別像素差一階）。
- 顏色只用 token：`TK.mat('primary')`、`TK.color('accent')`。燈光預設是主光（surface 色）＋輪廓光（accent 色）＋環境光。

```bash
python scripts/style_apply.py low-poly --out style/        # 自動附上 three.min.js、three-kit.js
node scripts/render_seek.mjs compositions/scene.html out.mp4 --gl --audio mix.wav
```

## 2. 骨架

```html
<div id="gl" style="position:absolute;inset:0"></div>
<div class="el-label" id="lbl-core">地核</div>
<script src="../style/tokens.js"></script><script src="../style/three.min.js"></script><script src="../style/three-kit.js"></script>
<script>
const T = TK.THREE, K = TK.stage('#gl', { distance: 7 });
const crust = K.add(TK.lowpoly(new T.SphereGeometry(1.6, 12, 8), { seed: 7 }), TK.mat('accent-2'));
const core  = K.add(new T.SphereGeometry(0.7, 10, 8), TK.mat('accent'));
K.track(0, 1.2, p => crust.scale.setScalar(p), 'back.out');                       // 登場
K.track(AT("地殼"), AT("地殼") + 4, TK.orbit(K.camera, { from: -30, to: 60 }), 'sine.inOut');
K.track(AT("裡面"), AT("裡面") + 1.5, TK.xray(crust, [core]), 'power2.inOut');    // X 光透視
K.label('#lbl-core', core, [0, 0.9, 0]);
window.__duration = 12; window.__seek = t => { K.seek(t); }; window.__ready = true;
</script>
```

`K.track(t0, t1, apply, ease)`：`t0` 之前 `p = 0`、`t1` 之後 `p = 1`（狀態保持），所以任意 seek 都正確。同一屬性被多條軌道控制時，後開始的覆蓋前面的。時間仍用 `AT("關鍵字")` 錨定配音。

## 3. 原生招式（風格卡 `native_moves` 對應的函式）

| 招式 | 函式 | 適合 |
|---|---|---|
| 爆炸圖拆解 | `TK.explode(parts, {dist, dirs})` | 器官、地層、引擎、火箭 |
| 分階段組裝 | `TK.assemble(parts, {drop})` | 建築、生態系、細胞 |
| X 光透視 | `TK.xray(shell, inner, {wire, glow})` | 人體、地球內部、植物 |
| 環繞 | `TK.orbit(camera, {from, to, radius, height})` | 看全貌 |
| 推進 | `TK.dolly(camera, {from, to})` | 看細節 |
| 主光掃過（電影感） | `TK.sweep(K.lights.key, {from, to})` | 表面結構 |
| 剪影到全亮（電影感） | `TK.reveal(K)` | 揭示答案 |
| 體素 | `TK.voxels([[x,y,z,'token'], …], {size})` | 地形、Minecraft 式模型 |

**3D 可拆解互動模型**：互動教材模式把同一組 `apply(p)` 接到滑桿或按鈕（`input.oninput = e => K.seek(+e.target.value)`），影片模式由時間軸驅動，兩者共用同一份場景程式。

## 4. 分鏡卡要寫什麼

- 每幕寫 `camera`（一條運鏡）；`cinematic-3d` 另寫 `lighting`（主光方向、色溫），`slideshow_risk.py` 會檢查。
- `hero_elements` 寫模型本身（例：「低多邊形地球」），每幕 `hero_state` 寫它的狀態（完整／拆開／X 光）。
- HTML 標籤用 `K.label()` 每格投影，**不要用 CSS transition**；標籤要過重疊掃描（`render_seek --overlap`）。

## 5. 常見問題

| 症狀 | 原因與修法 |
|---|---|
| 截圖全黑 | 沒加 `--gl`；或 renderer 沒有 `preserveDrawingBuffer`（`TK.stage` 已預設開） |
| 每次渲染不一樣 | 用了 `Math.random()`、即時物理或 `clock.getDelta()`；改 `TK.rng`、預先算好 |
| 標籤抖動 | 標籤加了 CSS transition；或位置不是每格從 `project()` 算 |
| 太慢 | 降低多邊形數（低多邊形本來就該少）；陰影只在 `cinematic-3d` 開；`--size 1280x720` 先出樣片 |
