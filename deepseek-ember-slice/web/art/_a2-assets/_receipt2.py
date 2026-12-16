import io, json, os

BASE = r'C:\Users\MECHREVO\Documents\deepseek-harness\default-workspace\games\elemental\art\_a2-assets'
OUT = r'D:\大肥鱼的记忆\交接\信箱\outbox'

notes_append = '''

---

## 七、art-020 / art-021 追加（2026-12-13 23:5x，豆包对话模式出四向）

这一轮把两只主角换掉了：杂兵换成 **B 熔渣兽**（主人要求的），玩家换成 **二次元提灯人**。
两张四向图都是**豆包出图 + 程序裁格**（不再程序画），所以形状比上一版程序傀儡/兜帽人复杂得多。

| 文件 | 尺寸 | 单格 | 角色高 | 脚底线 |
| --- | --- | --- | --- | --- |
| `enemy-slag-4dir.png` | 608×100 | 152×100 | 78 | y=92 |
| `player-anime-4dir.png` | 288×116 | 72×116 | 96 | y=110 |
| `player-a2-4dir.png`（旧兜帽版，留档） | 424×116 | 106×116 | 96 | y=110 |
| `enemy-automaton-4dir.png`（旧傀儡版，留档） | 400×96 | 100×96 | 78 | y=92 |

朝向顺序仍是 **前 / 后 / 右 / 左**。

### 出图与裁切

- 豆包：**对话模式 + 专家档**（按 n205，不用工作模式）；上传角色/怪物参考图，要求「一张图横排四个、等大、脚底同线、纯白底、只输出图」。
- 裁切脚本：`_raw/cut_slag.py`、`_raw/cut_player.py`。共同手法：
  1. 先抹掉右下角水印（`0.82W/0.88H` 起涂白），否则会被算进第 4 格把角色缩半 —— **这个坑又踩了一次**；
  2. 白底转 alpha（离白距离 `tol=26~30`，`(d-tol)*12` 做软边）；
  3. **切四格**：两只靠得近（间隙 <14px），找空隙会失败 —— 改成「等分位置附近找列投影最低谷」切；
  4. 按高度统一缩放（78 / 96），侧向更宽就顺其自然，`cell` 宽度按最宽那格定（熔渣兽侧向 133px）；
  5. `MaxFilter` 外扩 **3px `#2E1C12`** 描边；
  6. **先画接触影再贴角色**（顺序反了影子会盖住脚，这是本轮修的 bug），影子椭圆 alpha 92–96、blur 2；
  7. 脚底对齐 `FEET`，描边留 3px 余量。

### 已知缺口

1. **熔渣兽侧向明显比正面宽**（133 vs 97）：因为画的就是四足兽，侧身带尾巴。若要统一宽度，只能砍尾巴，不建议。
2. **玩家在 96px 下脸很小**（约 20px），五官能看出「有脸、有眼睛」，但认不出表情；要更清楚得靠「对话头像」而不是把立绘放大。
3. 提灯在左向是**另行绘制**、不是镜像（豆包按「褶皱要重画」要求出的），所以四向灯的位置有细微差别，属正常。
4. 两只都没有走路帧，仍是单张立绘。
'''

rec20 = {
    "id": "20261213-art-020",
    "role": "art",
    "state": "review",
    "finished": "2026-12-13T23:56:00+08:00",
    "summary": "杂兵换回 B 熔渣兽：豆包（对话模式+专家档）出四向立绘 → 程序裁格/统一 78px/3px 描边/接触影，旧地牢傀儡留档。",
    "produced": [os.path.join(BASE, f) for f in [
        "enemy-slag-4dir.png", "contact-sheet.png", "notes.md",
        "_raw/raw_slag4.png", "_raw/cut_slag.py", "_raw/preview_slag_x2.png"]],
    "gates": [
        {"item": "横宽四足 / 背脊尖刺 / 熔渣裂口剪影，不萌不糊", "verdict": "PASS",
         "note": "608×100，单格 152×100，四向 前/后/右/左。正面大嘴熔渣发光、背面只见背刺与后臀无脸、右侧头在右端、左侧另画。剪影一眼是四足兽，不是方盒。"},
        {"item": "3px #2E1C12 描边 + A2 色板 + 带接触影", "verdict": "PASS",
         "note": "描边用 MaxFilter 外扩 3px #2E1C12；本体为豆包出的冷紫灰石壳 + 唯一暖色熔渣橙（#FF8430 系），与 A2「只有火是暖色」一致；每格自带椭圆接触影 alpha 96 blur 2。"},
        {"item": "78px 可辨、与玩家 96px 并排能分清", "verdict": "PASS",
         "note": "高度统一 78，脚底 y=92。侧向更宽（133px）是四足兽本身的比例，未强行压缩。与二次元提灯人并排在接触表上可一眼分出「矮宽兽 / 窄高披风人」。"},
        {"item": "只改杂兵，房间/玩家/道具/图标/UI 未动；只写 art/_a2-assets/", "verdict": "PASS",
         "note": "旧 enemy-automaton-4dir.png 保留作留档；contact-sheet 的怪那一行换成熔渣兽；写入全部在 art/_a2-assets/ 内，另复制到 Desktop\\元素地牢-A2\\ 供主人打开。"}
    ],
    "note": "裁切脚本 _raw/cut_slag.py；坑：水印必须先涂白，否则被算进第 4 格。"
}

rec21 = {
    "id": "20261213-art-021",
    "role": "art",
    "state": "review",
    "finished": "2026-12-13T23:56:00+08:00",
    "summary": "玩家换成二次元提灯人：以 _sample-A/raw_char.png 为设计源，豆包出四向立绘 → 程序裁格/统一 96px/3px 描边/接触影，旧兜帽版留档。",
    "produced": [os.path.join(BASE, f) for f in [
        "player-anime-4dir.png", "contact-sheet.png", "notes.md",
        "_raw/raw_player4.png", "_raw/cut_player.py", "_raw/preview_player_x2.png"]],
    "gates": [
        {"item": "四个特征至少三个在 96px 可读（银白短发/深墨蓝斗篷/青绿衬里/暖黄提灯）", "verdict": "PASS",
         "note": "96px 下：银白短发、深墨蓝斗篷、提灯的暖黄光点都清楚；青绿衬里只在领口与下摆露一线，属「第四个特征偏弱」。脸约 20px，能看出有眼睛/有脸，但读不出表情。"},
        {"item": "不是把正面图直接贴进去 / 不是头像半身 / 背面成立", "verdict": "PASS",
         "note": "豆包出的就是四视图：背面为兜帽背影 + 银白发尾 + 提灯在身侧露一角，无脸；左右向各自绘制（左向未用镜像，斗篷褶皱独立）。"},
        {"item": "3px #2E1C12 + A2 色板 + 接触影 + 与熔渣兽 78px 并排分得清", "verdict": "PASS",
         "note": "288×116，单格 72×116，角色高 96，脚底 y=110；椭圆接触影 alpha 92；与熔渣兽并排在接触表上形体系差异明显。"},
        {"item": "同一角色不换脸换发型；只写 art/_a2-assets/", "verdict": "PASS",
         "note": "四向发型/发色一致（银白短碎发）、斗篷同款、提灯同款。旧兜帽版 player-a2-4dir.png 保留留档，未删。"}
    ],
    "note": "裁切脚本 _raw/cut_player.py；四格间隙 <14px，找空隙会漏，改成「等分位置附近找最低谷」切。"
}

notes_path = os.path.join(BASE, 'notes.md')
s = io.open(notes_path, encoding='utf-8').read()
io.open(notes_path, 'w', encoding='utf-8', newline='\n').write(s + notes_append)

for rec in (rec20, rec21):
    p = os.path.join(OUT, rec['id'] + '.json')
    with io.open(p, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(rec, f, ensure_ascii=False, indent=2)
    print('wrote', rec['id'])
