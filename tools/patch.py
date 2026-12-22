"""把修改打包成 patch rpkg，安装到游戏或卸载。原版 rpkg 不动；packagedefinition.txt 只改 patchlevel。

用法（项目根目录）:
  python -I tools/patch.py build       生成 build/chunk{0,1}patch1.rpkg 并回读校验
  python -I tools/patch.py install     build + 复制到游戏 Runtime + patchlevel 设为 1
  python -I tools/patch.py uninstall   删除补丁，patchlevel 改回 0（与原版逐字节相同）
  python -I tools/patch.py package     build + 打包给玩家的 build/007FL-zh-Fix-<RELEASE>.zip
"""
import os, sys, re, shutil, struct, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import glacier, locr, dlge, fix, check
from glacier import LANG_EN, LANG_CN, LANG_TC

ROOT = os.path.normpath(os.path.join(HERE, '..'))
BUILD = os.path.join(ROOT, 'build')
RUNTIME = os.path.join(glacier.GAME, 'Runtime')
PKGDEF = os.path.join(RUNTIME, 'packagedefinition.txt')
PARTITION = {0: 'super', 1: 'base'}  # chunk 编号 → packagedefinition 中的分区名
PATCH_LEVEL = 1
SLOT = {'cn': LANG_CN, 'tc': LANG_TC}  # 语言槽位


def load_changes():
    """{资源哈希: (类型, {(语言, 序号): {cn?, speaker?}})}：fixes.json 的更正加上批量规则，只收与原文不同的条目。"""
    typ = {'ui': 'LOCR', 'dialogue': 'DLGE'}
    out = {}
    for lang in fix.LANGS:
        for kind, rid, k, e, f in check.effective(lang):
            o = fix.original(kind, lang)[rid][k]
            ch = {x: e[x] for x in ('cn', 'speaker') if x in e and e[x] != o.get(x, '')}
            if ch:
                out.setdefault(int(rid, 16), (typ[kind], {}))[1][lang, k] = ch
    return out


def apply_locr(data, ch):
    ver, langs = locr.parse(data)
    for (lang, k), v in ch.items():
        ents = langs[SLOT[lang]]
        i = next(i for i, (h, _) in enumerate(ents) if h == int(k, 16))
        ents[i] = (ents[i][0], v['cn'])
    out = locr.build(ver, langs)
    back = locr.parse(out)[1]
    assert all(dict(back[SLOT[lang]])[int(k, 16)] == v['cn'] for (lang, k), v in ch.items())
    return out


def apply_dlge(data, ch):
    d = dlge.parse(data)
    for (lang, k), v in ch.items():
        L = d['elements'][int(k)]['langs'][SLOT[lang]]
        meta, segs = dlge.split_segments(L['text'])
        if 'speaker' in v:
            if not meta:
                raise ValueError('没有元数据，无法改说话人')
            meta = dlge.set_meta_field(meta, '{', '}', v['speaker'])
        if 'cn' in v:  # 多段字幕按行拆回各段，时间轴不变
            new = v['cn'].split('\n')
            if segs == [(None, '')]:  # 原来只有元数据：正文必须带时间轴，沿用英文的
                segs = dlge.split_segments(d['elements'][int(k)]['langs'][LANG_EN]['text'])[1]
            if len(new) != len(segs):
                raise ValueError(f'DLGE {k}: 译文 {len(new)} 段，原字幕 {len(segs)} 段')
            segs = [(t, s) for (t, _), s in zip(segs, new)]
        L['text'] = dlge.join_segments(meta, segs)
    out = dlge.build(d)
    d2 = dlge.parse(out)
    for (lang, k), v in ch.items():
        meta, segs = dlge.split_segments(d2['elements'][int(k)]['langs'][SLOT[lang]]['text'])
        body, sp = dlge.subtitle(segs), dlge.meta_field(meta, '{', '}')
        assert body == v.get('cn', body) and sp == v.get('speaker', sp)
    return out


def write_rpkg(path, chunk, res):
    """res: [(hash, type, refs, data)]。数据不压缩、做 XOR（与原包中部分资源相同的存储方式）。"""
    ht = bytearray(); it = bytearray()
    head = 0x19 + 4
    for h, typ, refs, data in res:
        it += typ[::-1].encode('latin1') + struct.pack('<IIII', len(refs), len(data), 0xFFFFFFFF, 0xFFFFFFFF) + refs
    off = head + 20 * len(res) + len(it)
    body = bytearray()
    for h, typ, refs, data in res:
        ht += struct.pack('<QQI', h, off + len(body), 0x80000000)
        body += bytes(b ^ glacier.XOR_KEY[i & 7] for i, b in enumerate(data))
    hdr = b'2KPR' + struct.pack('<I', 1) + bytes([chunk, 0, PATCH_LEVEL]) + b'xx' + struct.pack('<III', len(res), len(ht), len(it))
    with open(path, 'wb') as f:
        f.write(hdr + struct.pack('<I', 0) + ht + it + body)


def build():
    changes = load_changes()
    os.makedirs(BUILD, exist_ok=True)
    made = {}
    for ci, src in enumerate(glacier.CHUNKS):
        es = sorted((e for e in glacier.read_index(src) if e['hash'] in changes and e['type'] == changes[e['hash']][0]),
                    key=lambda e: e['off'])
        if not es:
            continue
        res = []
        with open(src, 'rb') as f:
            for e in es:
                typ, ch = changes.pop(e['hash'])
                data = glacier.read_resource(f, e)
                new = apply_locr(data, ch) if typ == 'LOCR' else apply_dlge(data, ch)
                res.append((e['hash'], typ, e['refs'], new))
        dst = os.path.join(BUILD, f'chunk{ci}patch{PATCH_LEVEL}.rpkg')
        write_rpkg(dst, ci, res)
        # 回读校验：用读取原包的同一套代码解析补丁
        back = {e['hash']: e for e in glacier.read_index(dst)}
        with open(dst, 'rb') as f:
            for h, typ, refs, data in res:
                e = back[h]
                assert e['type'] == typ and e['refs'] == refs and glacier.read_resource(f, e) == data
        made[ci] = dst
        n = collections.Counter(r[1] for r in res)
        print(f'chunk{ci}patch{PATCH_LEVEL}.rpkg: {dict(n)}, {os.path.getsize(dst):,} 字节, 回读校验通过')
    if changes:
        raise SystemExit(f'有 {len(changes)} 个资源在游戏包里找不到: {[f"{h:016X}" for h in changes][:5]}')
    return made


def with_patchlevels(levels):
    """返回把游戏 packagedefinition.txt 各分区 patchlevel 改为 levels 后的加密内容。"""
    with open(PKGDEF, 'rb') as f:
        pt = glacier.decrypt_config(f.read()).decode('utf-8')
    for name, lv in levels.items():
        pt, n = re.subn(rf'(@partition name={name} .*?patchlevel=)\d+', rf'\g<1>{lv}', pt)
        if n != 1:
            raise SystemExit(f'packagedefinition 里找不到分区 {name}')
    return glacier.encrypt_config(pt.encode('utf-8'))


def set_patchlevels(levels):
    data = with_patchlevels(levels)
    with open(PKGDEF, 'wb') as f:
        f.write(data)


def print_partitions(data):
    """打印加密的 packagedefinition 内容里的分区行。"""
    for line in glacier.decrypt_config(data).decode('utf-8').splitlines():
        if line.startswith('@partition'):
            print('  ' + line)


def install():
    made = build()
    for ci, src in made.items():
        shutil.copy2(src, os.path.join(RUNTIME, os.path.basename(src)))
    set_patchlevels({PARTITION[ci]: PATCH_LEVEL for ci in made})
    print('已安装。packagedefinition 分区：')
    with open(PKGDEF, 'rb') as f:
        print_partitions(f.read())


def uninstall():
    for ci in PARTITION:
        p = os.path.join(RUNTIME, f'chunk{ci}patch{PATCH_LEVEL}.rpkg')
        if os.path.exists(p):
            os.remove(p)
            print(f'已删除 {p}')
    set_patchlevels({name: 0 for name in PARTITION.values()})
    print('已把 packagedefinition 的 patchlevel 改回 0')


RELEASE = 'v1.9'  # 发布版本号，发新 Release 前改
PACKAGE = f'007FL-zh-Fix-{RELEASE}.zip'


def package():
    """build + 打包给玩家：Runtime/ 下的补丁包和改好 patchlevel 的 packagedefinition.txt。"""
    import zipfile
    made = build()
    files = {f'Runtime/{os.path.basename(p)}': open(p, 'rb').read() for p in made.values()}
    files['Runtime/packagedefinition.txt'] = with_patchlevels({PARTITION[ci]: PATCH_LEVEL for ci in made})
    dst = os.path.join(BUILD, PACKAGE)
    with zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, data in files.items():
            z.writestr(zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0)), data, zipfile.ZIP_DEFLATED)  # 固定时间，重复打包结果相同
    with zipfile.ZipFile(dst) as z:  # 回读校验
        assert {n: z.read(n) for n in z.namelist()} == files
    print(f'{PACKAGE}: {os.path.getsize(dst):,} 字节, 回读校验通过')
    print_partitions(files['Runtime/packagedefinition.txt'])


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    {'build': build, 'install': install, 'uninstall': uninstall, 'package': package}.get(cmd, lambda: print(__doc__))()
