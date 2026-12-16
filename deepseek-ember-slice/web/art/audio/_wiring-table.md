# 元素地牢 · 音效接线全景表（audio-003）

> 生成时间 2026-12-13 15:5x ｜ 引擎：`games/elemental/index.html`（只读，本单未改）
> 采样：`art/audio/sfx/*.ogg`（28 条 Mixkit）+ 3 条程序合成探针；manifest：`art/audio/manifest-sfx-samples.json`
> 自检：`python check-sfx.py --json _sfx-check.json` → **31 条全部通过**（格式/峰值；采样不做起音与 0.5s 时长要求）

## 一、接线表

| 事件键 | 变体 | 峰值 dBFS | 时长 s | 触发函数:行 | 状态 |
|---|---|---|---|---|---|
| `swing` | 3 | -14.7 ~ -13.9 | 0.35 | tryAttack:949 / updateEnemy:1322 | 已接 |
| `hit` | 2 | -14.1 ~ -14.0 | 0.22 | damageEnemy:820 | 已接 |
| `heavy` | 2 | -14.0 ~ -13.7 | 0.50 | damageEnemy:820 | 已接 |
| `kill` | 2 | -14.0 ~ -13.7 | 0.37 ~ 0.80 | killEnemy:835 | 已接 |
| `shoot` | 2 | -14.1 ~ -13.7 | 0.30 ~ 0.32 | tryAttack:1002 / updateEnemy:1289,1336,1363 | 已接 |
| `arrow` | 2 | -14.8 ~ -13.9 | 0.30 | fireCharged:1023 | 已接 |
| `dash` | 2 | -14.1 ~ -13.9 | 0.40 | dash:464 | 已接 |
| `hurt` | 2 | -14.4 ~ -14.2 | 0.40 ~ 0.42 | hurtPlayer:1045 | 已接 |
| `pickup` | 1 | -14.2 | 0.60 | installElement:663 / resolvePick:677 / useInteractable:796 | 已接 |
| `coin` | 1 | -13.9 | 0.40 | installElement:657 / installWeapon:714 | 已接 |
| `react` | 1 | -13.7 | 0.62 | doReaction:922 / updateEnemy:1307 | 已接 |
| `boom` | 1 | -13.5 | 1.20 | killEnemy:836 / updateEnemy:1269,1346,1404 / finishRun:2337 | 已接 |
| `chime` | 1 | -14.0 | 0.80 | installWeapon:723 / useInteractable:767,803 / update:1191 / off:1394 / advanceFloor:2321 / finishRun:2337 | 已接 |
| `buy` | 1 | -14.0 | 0.60 | useInteractable:790 / buyUnlock:2282 | 已接 |
| `full` | 1 | -14.1 | 0.82 | installElement:667 / update:1111 | 已接 |
| `dead` | 1 | -13.9 | 1.60 | hurtPlayer:1050 | 已接 |
| `chest` | 1 | -14.1 | 1.00 | useInteractable:766 | 已接 |
| `door` | 1 | -13.9 | 0.92 | enterRoom:599 | 已接 |
| `boss` | 1 | -14.1 | 2.00 | enterRoom:600 | 已接 |

**程序合成探针 3 条（不在采样 manifest 里，也没被任何事件键使用）**：
`sfx-atk-melee-01.ogg` / `sfx-hit-enemy-light.ogg` / `sfx-crit.ogg`，峰值 -12.0/-12.1/-12.0。留着当 A 批的对照，目前不接线。

## 二、结论：三处「缺触发点」里两处其实已经有了

派单假设的三处，当前代码里：

| 派单说的 | 实际现状 |
|---|---|
| chest 现在走 pickup 音 | **已经不是**：`useInteractable` 第 766 行 `SFX.chest();` + 767 `SFX.chime();`（捡石/捡武器才走 pickup） |
| door 过门现在无声 | **已经有**：`enterRoom` 第 599 行 `if (fromId != null) SFX.door();` |
| boss 出场/转阶段无声 | **出场有**：`enterRoom` 第 600 行 `if (cur.type === 'boss' && !cur.cleared) SFX.boss();`；**转阶段确实没有** → 见 P1 |

也就是说：真实缺口只有 **boss3 二阶段（“以太崩解”）** 和 **下潜换层** 两处。

## 三、精确 patch 坐标（只给坐标，不改文件）

### P1（推荐，必做）boss3 转阶段补 BOSS 音

- 文件：`games/elemental/index.html`
- 函数：`updateEnemy`，`} else if (e.kind === 'boss3') {` 分支（1340 行起）
- 现码（1342–1349）：

```js
    if (e.phase === 1 && e.hp <= e.maxHp * 0.55) {
      e.phase = 2;
      rings.push({ x: e.x, y: e.y, r: 220, k: 0, dur: 0.85, color: '#ffe9a8' });
      shake = Math.max(shake, 15); hurtFlash = 0.35;
      SFX.boom();            // ← 1346 行
      float(e.x, e.y - e.r - 44, '以太崩解', '#ffe9a8');
```

- **建议**：在 1346 行 `SFX.boom();` 之后插入一行

```js
      SFX.boss();
```

理由：`boom` 只给爆点（1.2s 低频冲击），缺「它变了」的低吼；`boss` 采样 2.0s、峰值 -14.1，正好压在这段 0.85s 震屏 + 0.35s 闪白之上。顺序是 boom 在前、boss 在后，避免 2s 长音盖掉爆点的起手。
（`SFX` 的方法目前都不带参数，音量只能在 `sampPlay` 里统一调，见第四节。）

### P2（可选）下潜换层补开门音

- 文件同上；函数 `advanceFloor`（2319 行）
- 现码 2321 行：`  SFX.chime();`
- **建议**：2321 行改成 `  SFX.chime(); SFX.door();`，或在其后插一行 `  SFX.door();`
- 说明：`enterRoom(0, null)` 的 `fromId == null` 所以 599 行不响；换层是「进新门」的语义，补一声门最顺。`chime` 保留（那声是「升级/换层」的正反馈）。

### P3（音频侧建议，不算 patch）总线增益留头

- 现状：`SAMP.gain = 1.7`（294 行），采样峰值 -12 ~ -14.8，乘 1.7 约等于 +4.6dB → 单声部有效峰值约 -7.4 dBFS。
- 风险：BOSS 战 + 多发声部（swing/hit/shoot/kill/boom 叠一起）时总线可能触顶；`sampPlay` 每条 `gain.value` 都乘同一个系数，没有总压缩。
- 建议二选一：①`SAMP.gain` 降到 1.15~1.25（听感只低 1.5~2dB，换 ~3dB 动态余量）；②在 `AC` 的总线上挂一个 `DynamicsCompressorNode`（阈值 -12dB、ratio 4、attack 3ms、release 200ms）。我更倾向 ②，因为它同时压住程序化音和采样音。
