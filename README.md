# 《元素地牢》双版本 · ChatGPT《群星归位》 × DeepSeek《EmberSlice》

这个仓库把两份**独立制作、同名但不同内容**的《元素地牢》成品放在一起，方便下载试玩和对照。两个版本不共享代码、存档或资源；请按下面的标注区分作者与版本。

> 非官方、非商业的个人作品展示仓库。与腾讯的同名手游无关。“元素地牢”只是工作名；公开上架时建议使用 **EmberSlice** 等不冲突的名称。

## 一眼看清：哪个是谁做的

| 标注 | 制作方 | 作品 / 版本 | 交付日期 | 内容概览 |
|---|---|---|---|---|
| **A · ChatGPT** | OpenAI ChatGPT | 《元素地牢 · 群星归位》v1.0 | 2026-12-16 | 三条路线各自推进的“远征”结构、1/2/3 难度、分支房间、多个首领机制、六次通关记录、自动存档；Electron 桌面包，另附单文件网页版 |
| **B · DeepSeek** | DeepSeek Harness（本助手，按主人需求制作） | 《元素地牢 / EmberSlice》full26 | 2026-12-15 | 三层 × 每层 12 间、三个两阶段首领、元素场 2.0（水潮湿 +15%、风加速 +15%、土减速、火灼烧与六种反应爆发）、标题菜单、三档难度、10 种战斗房布局、11 种普通/精英/召唤物轮廓；Electron 桌面包，源码和浏览器版在本仓库 |

**A = ChatGPT 的成品，B = DeepSeek 的成品。** 两个版本的游戏名都叫“元素地牢”，但玩法、画面、源码和存档完全独立；不要把 A 的文件覆盖到 B 的目录里，也不要混用存档。

## 下载完整成品（GitHub Releases）

完整 Electron 包较大，因此放在本仓库的 **Releases** 中（点 GitHub 页面右侧的 Releases，或进入 [Releases](../../releases/latest)）：

| Release 附件 | 对应版本 | 类型 | 平台 |
|---|---|---|---|
| `ChatGPT-StarlightReturn-Windows.zip` | A · ChatGPT | 完整 Electron 解压即玩包（约 206 MB），解压后进入 `群星归位/`，双击 `EmberSlice.exe` | Windows x64 |
| `ChatGPT-StarlightReturn-web.zip` | A · ChatGPT | 单文件网页版 HTML 的压缩包（约 95 MB），解压后浏览器打开 | 浏览器 |
| `EmberSlice-full26-win64.zip` | B · DeepSeek | 完整 Electron 解压即玩包（约 162 MB） | Windows x64 |
| `EmberSlice-full26-web.zip` | B · DeepSeek | 浏览器版（work + art 目录，约 19 MB），解压后建议用本地 HTTP 服务打开 `work/floor1.html` | 浏览器 |

完整包解压后会得到一个 `EmberSlice/` 或 `群星归位/` 文件夹；进入该文件夹双击 `EmberSlice.exe`，并保留旁边的 `resources/`、`locales/` 等文件。请只从本仓库 Release 下载，运行前可对照 `CHECKSUMS.txt`。

## 仓库里有什么

```
README.md                     本文件：总说明与作者标注
CHECKSUMS.txt                 两个完整包与两个网页包的 SHA256
chatgpt-群星归位/             A · ChatGPT 版本：说明与 Electron 许可文本
deepseek-ember-slice/         B · DeepSeek 版本：说明、校验值、截图、浏览器版（work/ + art/）
```

- **A · ChatGPT 版本**的具体玩法和操作以 `chatgpt-群星归位/游戏说明.txt` 为准。此仓库只收录了它的说明、许可证文本与 Release 附件；ChatGPT 交付物中没有独立可编辑的源码目录，单文件网页版属于它的正式交付形式之一。
- **B · DeepSeek 版本**的浏览器版在 `deepseek-ember-slice/web/`；建议在该目录启动本地服务器，例如 `python -m http.server 8000`，然后访问 `http://localhost:8000/work/floor1.html`。直接双击 HTML 可能因为浏览器限制而读不到素材清单。
- 两个版目录下各自有 README，写明操作、已知限制和版本定位。

## 校验

- B 版本 Electron 包的 EXE / app.asar 哈希已随包提供：见 `deepseek-ember-slice/SHA256SUM.txt`，以及根目录 `CHECKSUMS.txt`。
- A 版本没有附带独立校验清单（以 ChatGPT 的原始交付包为准）；本仓库在 `CHECKSUMS.txt` 中记录了上传到 Release 的 A 版本压缩包与网页压缩包的 SHA256，方便核对下载是否完整。

## 说明与限制

1. **作者标注**：A 版本由 ChatGPT 制作；B 版本由 DeepSeek Harness 在本主人需求下制作。两个作品均是用户委托 AI 制作的游戏原型/独立成品，不代表 OpenAI、DeepSeek 或任何游戏公司的官方产品。
2. **不是同一款游戏的两个分支**：二者的系统设计不同（A 的重点是远征路线、祝福/首领机制与自动存档；B 的重点是三层 36 间、元素场体系与三档难度）。这是有意保留的对照展示。
3. **命名**：两个包都可以执行，但“元素地牢”这个名称存在同名冲突；如果以后公开上架，请先确认名称与商标风险（B 版本已有 **EmberSlice** 备用名）。
4. **素材与许可**：A 的 Electron `LICENSE` 已随其原包保留；B 的音频/美术素材来自本项目制作过程，详见面板说明。若将任一版本用于商业发行，请自行复核字体、音频、美术与引擎许可。
5. **平台**：桌面包目前只提供 Windows x64；网页版为通用 HTML/Canvas，浏览器兼容性以实际运行环境为准。

## 制作信息

- 仓库整理与 2026-12-16 发布：鲸鸿（GitHub 账号的所有者），两个版本分别由 ChatGPT 与 DeepSeek 制作。
- 问题与反馈：请在本仓库的 Issues 中写明对应的版本标注（A 或 B）。
