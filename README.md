# 《007 初露锋芒》中文本地化修正

本项目旨在提升《007 First Light》（IO Interactive，Glacier 2 引擎）简体中文及繁体中文译本的质量。

当前对应游戏版本 1.4.1（Steam BuildID 27382578，2026-12-16）。

## 安装补丁

请前往 [Releases](https://github.com/JackerGamer/007FL-Localization/releases) 下载压缩包，按页面上的说明操作。

欢迎通过 Issue 或 Pull Request 报告和修正问题。

## 勘误表

[Errata.csv](Errata.csv) 列出全部更正，每处一行，共 7,229 条：

| 语言 | 译文错误 | 只差标点写法 | 合计 |
| --- | ---: | ---: | ---: |
| 简中 | 1,689 | 1,896 | 3,585 |
| 繁中 | 657 | 2,987 | 3,644 |

译文错误分为意思错误、内容遗漏、不统一、人称性别、错别字、标点、音效标注、标签或按键和说话人名，例如：

| 类别 | 英文 | 原译 | 更正 |
| --- | --- | --- | --- |
| 意思错误 | No shit. Have a look around. | 别瞎说，四下看看吧 | 不会吧？四下看看吧 |
| 意思错误 | Since he signed with the Foreign Office. | 從他跟國防部簽約起就開始了 | 從他跟外交部簽約起就開始了 |
| 内容遗漏 | Alright, thanks, I'm sure she's around here somewhere. | 好，沒問題 | 好，謝了，她一定就在附近 |
| 不统一 | That's St. John Smythe, my dear. | 是辛金·史密斯，亲爱的 | 是辛金·斯迈思，亲爱的 |
| 人称性别 | Punching's no good. Block him. | 出拳不行，防住她的拳 | 出拳不行，防住他的拳 |
| 错别字 | How do I reach you? | 怎么和你汇合？ | 怎么和你会合？ |
| 说话人名 | MI6 Handler | 军情六处指挥官 | 军情六处联络员 |

标点写法两种语言规则基本相同，说话人名也套用：省略号用“……”，问叹号用“？！”，全角标点前后不留空格，人名间隔号用“·”；繁中另把制表符“──”等破折号统一为“——”。简中依据 GB/T 15834-2011，繁中参照台湾《重訂標點符號手冊》。

`LOCR <资源> / <hash>` 是界面文本，`DLGE <资源> / <序号>` 是字幕，分段字幕每段在单元格内换行。文件为 UTF-8 带 BOM，Excel 可直接打开；由 `report.py` 生成，不要手改。

判断原则：

- 以英文原文为准，必要时参考其他语言（例如日语、法语或德语）。
- 有配音的台词以配音为准：约 200 句配音与字幕不同（游戏里有两版英文台词，部分字幕还与别组对调），按配音翻译；只标注为“敌方无线电”的背景对话保持原样。
- 各语言字幕的分段位置常常不同，判断有无遗漏要看全部段落。
- 繁中主要改了与简中相同的错误、检查规则发现的问题和不统一的译名，暂未逐句审查。

2026 年 11 月已把本文件链接发给官方客服。

## 工具

只依赖 Python 3，在项目根目录运行。游戏目录默认为 `D:\SteamLibrary\steamapps\common\007 First Light`，可用环境变量 `FL_GAME_DIR` 覆盖。仓库不含游戏原文，克隆后先运行 `export.py`。

| 命令 | 作用 |
| --- | --- |
| `python -I tools\export.py` | 从游戏导出原文到 `text\original\`（克隆后、游戏更新后运行） |
| `python -I tools\check.py` | 按 8 条规则检查译文，最后两行是简中、繁中各规则条数（当前都是 0） |
| `python -I tools\fix.py ...` | 登记一条修改或确认（繁中加 `--tc`） |
| `python -I tools\report.py` | 生成勘误表 |
| `python -I tools\patch.py install` / `uninstall` | 安装 / 卸载补丁 |
| `python -I tools\patch.py package` | 打包给玩家的 `build\007FL-zh-Fix-<版本>.zip` |

```powershell
python -I tools\fix.py dialogue 011BD9B549AE1B87 0 --cn "你根本就不该在这儿！" --type 意思错误 --note "译文与原文无关"
```

```powershell
python -I tools\fix.py ui 01FF8FD1D37DB622 6262E0D0 --ok --note "各语言都只有人名"
```

改动只写在 [text/fixes.json](text/fixes.json)：`cn` 新译文（分段字幕按行写，段数与原文一致），`type` 类别（取值见 `fix.py` 的 `TYPES`），`note` 为什么改，`was` / `was_speaker` 自动记下原译，`ok` 表示确认原译无误。繁中的改动在顶层 `tc` 分区，字段相同。标点写法由 `fix.py` 的 `BULK` 规则统一套用，不逐条登记。

`text/original/`（游戏原文，版权归 IO Interactive，请勿上传）和 `build/` 都在本机生成，不进仓库。文件格式、安装原理和**游戏更新后的处理步骤**见 [docs/TECHNICAL.md](docs/TECHNICAL.md)。
