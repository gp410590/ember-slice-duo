import io, json, os

d = r'D:\大肥鱼的记忆\交接\信箱\outbox'
os.makedirs(d, exist_ok=True)
base = r'C:\Users\MECHREVO\Documents\deepseek-harness\default-workspace\games\elemental\art\_a2-assets'
rec = {
    "id": "20261213-art-019",
    "role": "art",
    "state": "review",
    "finished": "2026-12-13T23:42:00+08:00",
    "summary": "A2 第一批资产 7 件全出（房间/玩家四向/傀儡四向/道具/图标/UI/接触表），全部程序合成，未新出豆包图。",
    "produced": [os.path.join(base, f) for f in [
        "room-a2-clean.png", "player-a2-4dir.png", "enemy-automaton-4dir.png",
        "props-a2.png", "icons-a2.png", "ui-a2.png", "contact-sheet.png", "notes.md", "_gen.py"]],
    "gates": [
        {"item": "room-a2-clean 960×600：墙四层+转角回墙；门框提亮/金属门楣；无角色道具", "verdict": "PASS",
         "note": "墙=顶面40(#E2AC6E)+棱(亮线#F8CA94/深线#2E1C12 5px/棱下暗带8px)+内立面98(错缝砖)+墙脚影22；左侧转角回墙 宽56 y40→330（顶面窄条18+竖砖+下端断面+内角缝）；门=提亮石框#C4925C+#E8BA82 门柱+黄铜门楣#96763E(#C8A260 高光+4 颗铆钉)+暖光门洞；火把在门右 x=600,y=92。无角色/道具。"},
        {"item": "player-a2-4dir：4 格透明 96px 脚底同线 顺序前后右左", "verdict": "PASS",
         "note": "424×116，单格 106×116，角色高 96，脚底 y=110，3px #2E1C12，源图为历史豆包资产 _c-slice-cloud/player-4dir.png（本次只裁格+缩放+重打描边）。左=右的镜像。"},
        {"item": "enemy-automaton-4dir：4 格透明 78px 脚底同线，方肩/铁面/大方形钳/垂链离身", "verdict": "PASS",
         "note": "400×96，单格 100×96，角色高 78，脚底 y=92。前=横缝#FFC96B+两方孔；后=暗背板+中缝；右=侧面缝+单钳前伸；左=镜像。垂链离身 6px（bx=±36），链环交替横/竖椭圆，6 环垂到脚踝。全程序画。"},
        {"item": "props-a2 / icons-a2 / ui-a2：透明、3px 描边、同色板；图标 48/24 两档；UI 三件", "verdict": "PASS",
         "note": "props 288×96（木箱/陶罐/骨头，格 96×96，自带接触影）；icons 512×200（4 列，48px 行 y=18、24px 行 y=112，24px 行即 1:1 验收行，四颗均可辨）；ui 340×240（HP 条 300×26 / 武器槽 150×30 ×2 / 元素槽 52×52 ×4（前两格装填着火水图标）/ 房间名条）。"},
        {"item": "contact-sheet 含 96/78 实装 + 24px 图标；notes 写清 cell/脚底线/朝向/豆包 vs 程序画", "verdict": "PASS",
         "note": "1560×1250：房间缩览 + 玩家/傀儡/道具 1:1 + 图标 48/24 两行 + UI + 色板 8 色；notes.md 六节（清单/朝向映射/脚底线/色板/来源/已知缺口）。"},
        {"item": "只写 art/_a2-assets/；未改 index.html/dist/art/bg/art/sprites", "verdict": "PASS",
         "note": "写入只在 games/elemental/art/_a2-assets/；另复制 3 份到 C:\\Users\\MECHREVO\\Downloads 便于查看。"}
    ],
    "asked": "傀儡要不要按 n234 让豆包出四向替掉程序版（约 1.5–2h）；门洞暖光 alpha 165→120 是否更合适。",
    "note": "重跑：python _gen.py（依赖 _src.py 与 ../_sample-soul/gen.py）。引擎摆位用脚底线（玩家 y=110 / 傀儡 y=92），不要用图片高度。"
}
p = os.path.join(d, '20261213-art-019.json')
with io.open(p, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(rec, f, ensure_ascii=False, indent=2)
print('wrote', p)
