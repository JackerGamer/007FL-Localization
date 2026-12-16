# 技术说明

面向维护者：补丁的安装方式、游戏更新后的处理步骤和文件格式。

## 补丁的安装方式

`tools\patch.py install` 不动原版 `chunk0.rpkg` / `chunk1.rpkg`：

1. 从原包读出被修改的 LOCR / DLGE，套用 `fixes.json` 和批量规则（同一资源的简中、繁中槽位一起写），按资源原来所在的 chunk 写成 `chunk0patch1.rpkg`、`chunk1patch1.rpkg`，保留资源 hash 和引用表，并回读校验。
2. 复制到 `Runtime\`，把 `packagedefinition.txt` 中 `super`、`base` 分区的 `patchlevel` 从 0 改为 1。

`uninstall` 删除补丁、把 `patchlevel` 改回 0，结果与原版逐字节相同。Steam 验证文件完整性或游戏更新会还原 `packagedefinition.txt`，补丁随之失效，重新 `install` 即可。

## 游戏更新后

1. 先 `patch.py uninstall`，再更新游戏。
2. `export.py` 重新导出。报错多半是密钥变了：
   - 在 exe 中搜索 XTEA 解密的初始 sum `0xC6EF3720`（字节 `20 37 EF C6`）定位解密函数（BuildID 27382578 在文件偏移 `0x81cb0`）。`0x9E3779B9` 多数属于哈希函数，不要找它。
   - 调用前的 `lea r8, [rip+X]` 指向 16 字节密钥（BuildID 27382578：文本密钥在 `0x2c45bc0`，`0x81b6d` 处的调用指向配置密钥），填进 `glacier.py` 的 `TEXT_KEY` / `CONFIG_KEY`。
3. 跑 `check.py`：“原文已变”列出官方改过或删掉的条目，逐条确认（已改好就删掉那条修改，否则按新原文重新登记），再 `patch.py install`。
4. 更新 README 的版本和条数、本文的密钥偏移、`patch.py` 的 `RELEASE`，重新 `report.py` 和 `patch.py package`，发新 Release。如果补丁和 `packagedefinition` 都与上一版逐字节相同，只改版本说明即可。

## 格式

### RPKG v2

文件头 0x19 字节：`2KPR`、`u32` 1、`u8` chunk 编号、`u8` chunk 类型、`u8` patch 编号、2 字节、`u32` 资源数、`u32` hash 表大小、`u32` 信息表大小。patch 包在文件头后多一个删除列表（`u32` 数量 + `u64` hash）。

- hash 表每项：`u64 hash`、`u64 offset`、`u32 size`（bit31 表示 XOR，低位是 LZ4 压缩后大小，0 为未压缩）。
- 信息表每项 20 字节 + 引用表：类型（四字符码反序）、引用表大小、解包后大小、显存相关两项（LOCR / DLGE 都是 `0xFFFFFFFF`）。
- XOR 密钥 `DC 45 A6 9C D3 72 4C AB`，压缩为 LZ4 block。补丁里的资源只做 XOR 不压缩，原包里也有这样存的 DLGE。

chunk0 约 21.2 GB（分区 `super`），chunk1 约 35.9 GB（`base`）。LOCR 173 + 36 个，DLGE 18,769 + 23,401 个。

### 文本加密

XTEA，32 轮，delta `0x9E3779B9`，8 字节分块，明文 UTF-8 末尾补 `\0`。

- 文本密钥（LOCR / DLGE / RTLV）：`61 33 ac 68 a0 4a 2b 56 1f 77 f2 b9 e7 3c eb 28`。
- 配置密钥（`packagedefinition.txt` / `thumbs.dat`）：`f0 2c 48 71 9f 4b dc 5f 9d 56 ce 86 1e fc 09 05`。文件结构为固定头 `B7E2EA00545B6B8711BD6FE84D6AD4BF` + 明文 CRC32 + 密文。

语言槽位 16 个：0 英文变体、1 en、2 fr、3 it、4 de、5 es、6 ru、7 mx、8 br、9 pl、**10 简中**、11 jp、**12 繁中**、13 ko、14 tr、15 uk。

### LOCR（界面文本）

版本字节（0 或 1）+ 16 个 `u32` 语言块偏移；语言块为 `u32` 条目数，每条 `u32 hash`、`u32 长度`、密文、`0x00`。

### DLGE（对白 / 字幕）

```
8 字节头，之后是元素序列，每个元素首字节为类型：
  1 = 台词：u8 multi；multi=1 时 u32 var_ref, nvar, extra；u32 soundtag, wavname, unk2
      16 种语言 × { i32 wav_ref（multi 且 ≠-1 时再跟 nvar-1 个 i32）, u8 flag, i32 ffx_ref, u32 len + 密文 }
  2 = Random：  u32 a, b, n；n × {u16 ref, u32 c, u32 weight}
  3 = Switch：  u32 key, default, n；n × {u16 ref, u32 m, m × u32}
  4 = Sequence：u32 a, b, n；n × {u16 ref, u32 c}
末尾 u16 根节点引用
```

字幕明文是元数据前缀（字段用 `\\` 分隔）加一个或多个 `//(起,止)\\正文`（单位秒）：

```
//[CIVMRM04]\\//{Civilian}\\//##B3B3B3#\\//||\\//%DX_NPC_Story%\\//^1^\\//(0,30)\\Keep moving.
  说话人ID      说话人名        颜色          ?    类别              ?      时间轴    正文
```

- **分段字幕**：一句台词按时间分几段显示，英文约 11%、简中约 6% 的字幕如此，多为 2～4 段。各语言分段不同，导出时各段用换行连接（`dlge.split_segments` / `join_segments`）。也有只带元数据、没有正文的字幕，补上的正文不分段。
- 说话人名里可能嵌有 `{0}`（如 `{安保{0}}`），修改时要保留。
- 视频字幕也在 DLGE 里（类别 `DX_Cinematic_*`）；RTLV 只是音频语言映射，GFXV 是不带字幕轨的 CRI USM 视频。
- 全部 42,170 个 DLGE 及其分段都能逐字节往返。

### 字体（GFXF）

BIN1 头包裹的 Scaleform GFX v15（未压缩，GFX 数据从 0x54 开始）。简中字体资源 `01147D5803C66AF1`（32.9 MB，`fonts_chi_sim`）含 3 个 DefineFont3（Noto Sans SC ExtraBold / SemiBold / Medium，各约 2.26 万字形），以及 Noto Sans KNT Global、Kimono（拉丁）。

替换思路：TTF/OTF 转 DefineFont3（三次曲线先用 fontTools `cu2qu` 转二次），替换 tag 后修正 GFX 头长度、BIN1 头和 rpkg 信息表大小。

## 参考

- [glacier-modding/RPKG-Tool](https://github.com/glacier-modding/RPKG-Tool)：《杀手》系列的 rpkg 格式与 XTEA
- [Nexus：乌克兰语本地化](https://www.nexusmods.com/007firstlight/mods/83)：致谢中提到 ZHMTools、TonyTools（DLGE 格式）
- [Nexus：希腊语翻译](https://www.nexusmods.com/007firstlight/mods/55)：说明可以替换自定义字体
