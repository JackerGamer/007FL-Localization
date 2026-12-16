# 007 First Light Localization

《007 初露锋芒》（IO Interactive，Glacier 2 引擎）简体中文本地化修正项目。

- **安装补丁**：到 [Releases](https://github.com/JackerGamer/007FL-Localization/releases/latest) 下载压缩包，按页面上的说明安装。
- **查看更正**：[`Errata.csv`](Errata.csv)。

当前对应游戏 1.4.0（Steam BuildID 27297822，2026-12-11）。启动时的光敏癫痫警告比原版多出“即使是……”一句，即为生效。

## 勘误表

[`Errata.csv`](Errata.csv) 共 3,349 条：

- 1,449 处译文错误，包括错译、不统一、漏译、标签与按键、人称性别、错别字、音效标注、标点，以及说话人名。2026 年 11 月已把本文件链接发给官方，1.4.0 已改正其中 22 处（已从表中移除）。
- 1,900 条只差省略号、问叹号写法，按 GB/T 15834-2011 统一为“……”和“？！”，排在最后。

UTF-8 带 BOM，Excel 可直接打开；由 `report.py` 生成，不要手改。`LOCR <资源> / <hash>` 是界面文本，`DLGE <资源> / <序号>` 是字幕，分段字幕每段一行（单元格内换行）。说话人名的更正单独一行。

判断原则：

- 以英文为准，繁中、日、法、德只作参考；简中和繁中一致不代表译对了。
- 各语言字幕的分段位置常常不同，判断漏译要看全部段落。

## 工具

只依赖 Python 3，在项目根目录运行。游戏目录默认为 `D:\SteamLibrary\steamapps\common\007 First Light`，可用环境变量 `FL_GAME_DIR` 覆盖。仓库不含游戏原文，克隆后先运行 `export.py`。

| 命令 | 作用 |
| --- | --- |
| `python -I tools\export.py` | 从游戏导出原文到 `text\original\`（克隆后、游戏更新后运行） |
| `python -I tools\check.py` | 按 8 条规则检查译文，最后一行是各规则条数（当前都是 0） |
| `python -I tools\fix.py ...` | 登记一条修改或确认 |
| `python -I tools\report.py` | 生成勘误表 |
| `python -I tools\patch.py install` / `uninstall` | 安装 / 卸载补丁 |
| `python -I tools\patch.py package` | 打包给玩家的 `build\007FL-zh-Hans-Fix-<版本>.zip` |

```powershell
python -I tools\fix.py dialogue 011BD9B549AE1B87 0 --cn "你根本就不该在这儿！" --type 错译 --note "译文与原文无关"
```

```powershell
python -I tools\fix.py ui 01FF8FD1D37DB622 6262E0D0 --ok --note "各语言都只有人名"
```

改动只写在 [`text/fixes.json`](text/fixes.json)：`cn` 新译文（分段字幕按行写，段数与原文一致），`type` 类别（取值见 `fix.py` 的 `TYPES`），`note` 为什么改，`was` / `was_speaker` 自动记下原译，`ok` 表示确认原译无误。省略号和问叹号由 `fix.py` 的 `BULK` 规则统一套用，不逐条登记。

`text/original/`（游戏原文，版权归 IO Interactive，请勿上传）和 `build/` 都在本机生成，不进仓库。文件格式、安装原理和**游戏更新后的处理步骤**见 [docs/TECHNICAL.md](docs/TECHNICAL.md)。
