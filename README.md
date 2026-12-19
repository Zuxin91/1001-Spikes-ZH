# 1001 Spikes 简体中文汉化

[![Platform](https://img.shields.io/badge/platform-Windows%20Steam-1f6feb)](#)
[![Game](https://img.shields.io/badge/game-1001%20Spikes-c79b3a)](#)
[![Language](https://img.shields.io/badge/language-简体中文-e34b4b)](#)

Steam 版 **1001 Spikes** 的粉丝汉化补丁。覆盖菜单、文件选择/角色选择、教学、过场、物品/商店、角色/关卡、音乐标题、解锁通知、关卡结算与结局、物品拾取提示，并扩展了游戏内 5 套位图字体的中文字形。补丁通过游戏目录内的 `dinput8.dll` 代理加载，不修改原版 `1001 Spikes.exe` 与 `steam_api.dll`。

> 本仓库是玩家自制汉化，与 Nicalis, Inc. 没有关联，也未获其认可。游戏本体及原始资源版权归 Nicalis 及相关权利人所有。使用前请确认你拥有正版游戏。

**版本**：1.4（2026-12-19）

![主菜单](screenshots/01_main_menu.png)

![1-1 教学对话](screenshots/06_tutorial.png)

![《The Golden Vase》开场过场](screenshots/10_cutscene_dialogue.png)

更多截图见 [`screenshots/`](screenshots/)。

## 汉化内容

- 主菜单、选项、按键设置与重新绑定提示；
- 文件选择/角色选择界面：底部操作提示、角色卡名称（游戏会按空格把名字拆成单词逐个绘制，单词级译名也已收录）与存档统计；
- 存档选择、模式选择、角色/关卡选择；
- 暂停菜单、确认框、操作提示；
- 关卡内全部 40 条教学 / NPC 消息（含数组和标量 `Message` 格式）；
- 全部 610 条过场文本（开场、结局、制作人员名单等）及“继续/跳过”类提示；
- 动态生成的结局/过场文本（引擎通过 `Text=` 指令构造）也会在拆行前翻译；
- 关卡结算、结局标题/标语与过场标题别名；
- 物品名称与描述、商店文本、角色名/简介、关卡名、音乐标题、解锁通知、结局文本、物品拾取提示；
- 含 `\n` 的提示框文本（丢失神器、Jim's Keepsake 拾取、购买/存档/重置确认等）按行收录，适配引擎逐行绘制；
- 5 套位图字体的 CJK 扩展字形：Normal16 使用 GNU Unifont 16px，Normal8 / Skinny8 / Skinny7 / Normal6 使用 Fusion Pixel 8px；
- 翻译保留原文的 `%s` / `%d` 等占位符、`[MENU ACCEPT]` 等按键标签、颜色标签与 `\n` 换行；
- 过场 `.ctf` 文本已按引擎的 BoxWidth 预换行，避免 UTF-8 汉字被按字节截断；颜色标签跨行保持颜色。

**保留英文的部分**

- 图片内嵌文字：游戏标题 Logo、The Golden Vase 标题图、场景招牌（如 Admiral Louis Inn）等美术资源；
- 运行时按键名：`<Enter>`、`<Esc>`、`<Left>`、`<Right>`、`<D>`、`<S>`、`<A>`、`<L Shift>` 等；
- 纯数字 / 计时 / 生命计数：如 `X1001`、`--:--.--`、`1-1`、`00` 等；
- 角色名 `Commander Video` 中的 `Video` 作为客串角色的专有名词保留；
- Steam 客户端自身的成就 / Overlay 文案；游戏内的解锁通知已经汉化。

## 安装

> 仅支持当前 Steam 版 1001 Spikes。原版 `1001 Spikes.exe` 与 `steam_api.dll` 没有包含在本仓库内，也不需要替换。

### 方法一：直接覆盖（推荐）

1. 退出游戏。
2. 将 `overlay/` **里面的内容**复制到游戏根目录，与 `1001 Spikes.exe` 同级：
   - `overlay/dinput8.dll` → 游戏根目录；
   - `overlay/Resources/` → 与游戏根目录的 `Resources/` 合并，覆盖同名文件。
3. 从 Steam 正常启动游戏。

### 方法二：使用安装脚本

- 双击 `install.bat`。如果脚本没找到游戏目录，可以把**游戏根目录**（包含 `1001 Spikes.exe` 的文件夹）拖到 `install.bat` 图标上。
- 也可以把本仓库放在游戏根目录内，脚本会自动使用上一级目录。
- 若提示没有写入权限，请右键以管理员身份运行，或直接使用方法一。

安装后**不要**在 Steam 中执行“验证文件完整性”。验证会覆盖已修改的字体、过场和关卡文本；如果被覆盖，重新运行安装即可。

## 卸载 / 还原

补丁不会修改原版 exe 和 `steam_api.dll`。卸载时：

1. 退出游戏。
2. 运行 `uninstall.bat`，它会删除游戏根目录的 `dinput8.dll` 和 `Resources/zh/`。
3. 在 Steam → 1001 Spikes → 属性 → 已安装文件 → **验证文件完整性**，让 Steam 恢复被修改的字体、过场和关卡文件。

> 本仓库没有附带原始游戏资源的备份，以避免重复分发原版美术/关卡资源；因此“还原”的第二步需要 Steam 的完整性验证。

## 发行包

发布时提供的 `1001-Spikes-ZH-v1.4.rar` 是本仓库工作区内容（不含 `.git`）的压缩包，可用于分发或离线安装。解压后按“安装”操作即可。

## 更新日志

- **v1.4**（2026-12-19）：新增过场指令解析函数钩子，在引擎拆行前翻译 `Text=` 内容，修复动态生成的失败结局文本（如 `HAVING FAILED TO COMPLETE ALL THE TRIALS INSIDE THE UKAMPA TEMPLE, ...`）仍为英文的问题。补齐 `You Gatta Golden Flower!` 拾取提示与 Cutscene Theatre 的 `Credits` 标题。根据实机诊断日志复查：未翻译的动态文本只剩数字、计时、关卡编号和按键名；同时核对了全部 610 条过场文本、40 条关卡消息、商店/音乐/过场标题表与可执行文件 UI 字符串。运行时词典为 704 条精确 + 17 条模式；未新增字形。`STAGE CLEAR!` 大标题仍未进入文本钩子（疑似预渲染或独立显示路径），保留英文。
- **v1.3**（2026-12-18）：修复 `You Gatta Lost Artifact!` / `[The Key of Beggar]` 等含 `\n` 的提示框文本仍为英文的问题。游戏会先把 `\n` 拆成单独的行，再调用文本绘制函数，因此完整多行字符串永远不会命中。现已为全部 53 条含换行的词典条目补充 114 条行级译文（112 条精确 + 2 条模式），覆盖丢失神器提示、Jim's Keepsake 拾取提示、购买/存档/重置确认提示、结局文本及带换行的教学/NPC 文本。运行时词典扩展为 702 条精确 + 17 条模式；新增文字仍使用现有字形。
- **v1.2**（2026-12-18）：补齐文件选择/角色选择提示（如 `[MENU BACK] CHARACTER SELECT`）、角色卡名字、存档统计、关卡结算与结局标题/标语、过场标题别名、`Stage Skip`/`Antarctic Key` 名称与说明、4 条 Jim's Keepsake 拾取提示等 UI 文本。角色卡会把名字按空格拆成单词逐个绘制，因此同时加入 `Aban`/`Hawkins`/`Space`/`Marine` 等单词级译名；新增 `Time: %s`、`Best: %s`、`%s Part %d` 三条运行时模式，并加入 18 个全大写角色名别名。运行时词典由 518 条精确 + 12 条模式扩展为 590 条精确 + 15 条模式；新增文字均使用现有字形，无需重建字体。
- **v1.1**（2026-12-18）：补齐 1-1～1-5 中 18 条未汉化的关卡教学/NPC 消息（`Message = "..."` 标量格式）；新增 `1-3.lvl` 到覆盖文件；为“吐、毒、睡、镖”补充 4 个字形并重建字体。现在全部 40 条关卡消息均为中文。
- **v1.0**（2026-12-18）：首个打包版本。

## 目录结构

```text
1001-Spikes-ZH/
├─ overlay/                  覆盖到游戏根目录的汉化文件
│  ├─ dinput8.dll            汉化引擎代理（加载文本/字形钩子）
│  └─ Resources/
│     ├─ zh/                 运行时翻译表与字形映射
│     ├─ images/fonts/       5 套扩展字体
│     ├─ cutscenes/          59 个过场文本文件（仅修改 Text）
│     └─ levels/             7 个含教学消息的关卡文件
├─ source/
│  ├─ engine/                汉化引擎 C 源码、生成的 hook_stubs.h、构建说明
│  ├─ tools/                 字体/翻译/过场/关卡的构建与提取脚本
│  ├─ translations/          运行时翻译表、中文译文 TSV 与英文源对照
│  └─ fonts/                 字体源 BDF（Unifont / Fusion Pixel）
├─ screenshots/              实机截图
├─ licenses/                 字体许可与声明
├─ install.bat               安装辅助脚本
├─ uninstall.bat             移除补丁文件的辅助脚本
├─ LICENSE.md                代码/译文/游戏资源的许可说明
└─ README.md
```

## 技术说明

- **不修改原版 exe**：游戏启动时会在游戏目录加载 `dinput8.dll`。这是一个本地代理，负责：
  - 把 `DirectInput8Create` 转发给系统 `dinput8`；
  - 在 DirectInput 初始化失败时做兼容保护，避免游戏因空指针崩溃（正常 DirectInput 环境不影响手柄功能）；
  - 在 `DrawText` / 文本宽度函数入口替换字符串；
  - 在过场指令解析入口翻译 `Text=` 内容，让动态生成的结局文本在引擎拆行和排版前变成中文；
  - 在字形解码处将 UTF-8 多字节字符映射到扩展字体的 CJK 字形，并让宽度计算也走中文。
- **字体**：保持原 ASCII 字形，追加 CJK 字形；Normal16 为 16×16，小字号字体统一扩展到 8×8 单元以容纳汉字。字体许可见 [`licenses/`](licenses/)。
- **过场**：`.ctf` 文本按引擎的 256 字节行缓冲和 BoxWidth 预换行；翻译保留颜色标签，使说话人名称和正文跨行时仍保持颜色。
- **兼容保护**：当 `DirectInput8Create` 返回失败时，补丁会让游戏跳过手柄轮询分支而不是对空指针解引用；没有手柄或环境受限时仍可进入游戏。

源码与重新构建说明见 [`source/README.md`](source/README.md)、[`source/engine/README.md`](source/engine/README.md) 和 [`source/tools/README.md`](source/tools/README.md)；字体源说明见 [`source/fonts/README.md`](source/fonts/README.md)。

## 测试情况

实机验证过：

- 主菜单、选项、按键设置列表与重新绑定提示；
- 模式选择、角色/关卡选择；
- 1-1 教学对话、暂停菜单；
- 《The Golden Vase》开场过场（地点标题、对话、跳过提示）。

中文显示、字号、换行、颜色标签和动态提示（例如“请为%s按下新按键……”）均正常。

v1.1 对关卡内消息做了全量数据核对：0、1-1～1-6 共 40 条教学/NPC `Message` 均为中文；其中 18 条标量消息为本次补译，尚待游戏内最终确认。

v1.2 对新增 UI 条目做了静态核对：对照原版可执行文件中的 UI 字符串、确认 590 条精确 + 15 条模式均已进入运行时词典、核对角色名按空格拆分后的每个单词都有译名，并确认所有新增字符都在现有字形表中。文件选择提示与角色卡名字等界面变化需重启游戏后最终确认。

v1.3 对含换行的条目做了静态核对：53 条完整多行条目拆分出的 114 个非空行全部有对应译文，未出现行冲突，且所有新增行仍使用现有字形；运行时词典为 702 条精确 + 17 条模式。丢失神器提示框等需要重启游戏后最终确认。

v1.4 根据用户实机诊断日志做了复查：`DrawText`、宽度、字形、过场指令和手柄保护钩子均已成功安装；`spikes_zh_strings.log` 中未翻译的 ASCII 字符串只剩计时、数字、关卡编号和按键名。随后核对了 610 条过场文本、40 条关卡消息、商店物品/音乐/过场标题表与可执行文件中的 UI 字符串，补齐了 `Credits` 和 `You Gatta Golden Flower!`；运行时词典为 704 条精确 + 17 条模式。过场指令钩子的字符串转换已通过本地测试，`HAVING FAILED...` 结局文字需在实机中最终确认。`STAGE CLEAR!` 标题在日志中没有作为未翻译文本经过绘制钩子，仍保持英文。

受测试环境限制，以下内容没有逐界面走查：

- 需要存档进度解锁的 **Conseil's Duty Free**（商店）、**Music Box**、**Cutscene Theatre**；
- **The Lost Levels / Tower of Nannar** 等后续模式。

这些条目的文本、占位符和格式字符串已经翻译并包含在补丁内。若你解锁后看到遗漏或排版异常，欢迎反馈。

游戏本体已由用户在 Steam 中成功启动；但制作环境无法直接通过 Steam 驱动原版 exe。若仍看到英文或排版异常，请提交 issue 或反馈截图。

## 已知问题

- 游戏更新后，Steam 可能覆盖字体/过场/关卡文件；重新运行安装即可。
- 如果使用了 Steam Input / 手柄映射，Steam Overlay 自身可能加载 `dinput8` 并接管 DirectInput；若发现汉化完全不生效，请先确认 `dinput8.dll` 未被覆盖，并反馈游戏启动方式（Steam 启动、手柄是否连接等）。
- 图片内的英文 Logo、场景招牌不会随文本翻译；它们不是字体/文本资源。
- 关卡结算界面的 `STAGE CLEAR!` 大标题仍为英文。诊断日志显示它没有作为未翻译文本经过当前文本绘制钩子（疑似预渲染或独立显示路径）；其余结算数据与提示已汉化。
- 角色卡的多词名字沿用原版逐词换行逻辑，因此 `Aban Hawkins` 会分成“阿班 / 霍金斯”两行；个别带称谓的名字也可能按单词顺序换行（例如 “总统 / 汤普森”）。
- 运行时按键名、数字/计时和 Steam 客户端自身的成就/Overlay 文案保持英文。
- 部分汉化内容使用原文中的 `%s` / `%d` 占位符；如果反馈排版问题，请附上所在界面和截图。

## 许可与致谢

- 引擎源码、构建脚本的许可见 [`LICENSE.md`](LICENSE.md)；游戏原始资源及被修改的 overlay 资源仅用于拥有正版游戏的玩家本地汉化，不在本项目的开源许可范围内。
- 字体：
  - **GNU Unifont**（16.0.04）：SIL Open Font License 1.1 与 GPLv2+（附 GNU 字体嵌入例外）；
  - **Fusion Pixel Font**（8px）：SIL Open Font License 1.1，包含第三方字形许可。
  - 完整许可文本与版权声明在 [`licenses/`](licenses/)。
- 翻译、校对、字体与引擎、打包：由用户与 DeepSeek Harness AI 助手协作完成。
- 感谢 GNU Unifont、Fusion Pixel Font 以及所有参与 1001 Spikes 社区汉化/工具工作的玩家。

---

**English short note**: This is a fan-made Simplified Chinese localization for the Steam version of *1001 Spikes*. It is not affiliated with or endorsed by Nicalis, Inc. You must own a legitimate copy of the game. The repository does not contain the game executable or `steam_api.dll`. To install, copy the contents of `overlay/` into the game root, or run `install.bat`. A RAR release archive is produced alongside the repository for distribution.
