"""从游戏中导出全部简中、繁中文本（附英文对照），并对每个资源做 解密→重建→比对 的往返校验。

用法（项目根目录）:  python -I tools/export.py
输出:
  text/original/ui.json         界面文本（LOCR）  {资源: {字符串id: {en, sc, tc}}}
  text/original/dialogue.json   对白与字幕（DLGE）{资源: {元素序号: {en, sc, tc, en_speaker, sc_speaker, tc_speaker}}}
                                按时间轴分段的字幕，各段正文用换行连接
"""
import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
import glacier, locr, dlge, fix
from glacier import LANG_EN, LANG_SC, LANG_TC


def export_ui():
    out = {}
    for rid, data in glacier.iter_resources('LOCR'):
        ver, langs = locr.parse(data)
        if locr.build(ver, langs) != data:
            raise SystemExit(f'LOCR 往返校验失败: {rid}')
        if not langs[LANG_SC]:
            continue
        en, tc = dict(langs[LANG_EN] or []), dict(langs[LANG_TC] or [])
        out[rid] = {f'{h:08X}': {'en': en.get(h, ''), 'sc': s, 'tc': tc.get(h, '')} for h, s in langs[LANG_SC]}
    return out


def export_dialogue():
    out = {}
    for rid, data in glacier.iter_resources('DLGE'):
        d = dlge.parse(data)
        if dlge.build(d) != data:
            raise SystemExit(f'DLGE 往返校验失败: {rid}')
        res = {}
        for i, e in enumerate(d['elements']):
            if e['type'] != 1:
                continue
            texts = {}
            for lang in (LANG_EN, LANG_SC, LANG_TC):
                t = e['langs'][lang]['text']
                meta, segs = dlge.split_segments(t)
                if dlge.join_segments(meta, segs) != t:
                    raise SystemExit(f'DLGE 字幕分段往返失败: {rid} {i}')
                texts[lang] = dlge.meta_field(meta, '{', '}'), dlge.subtitle(segs)
            (esp, en), (ssp, sc), (tsp, tc) = texts[LANG_EN], texts[LANG_SC], texts[LANG_TC]
            if en or sc:
                res[str(i)] = {'en': en, 'sc': sc, 'tc': tc, 'en_speaker': esp, 'sc_speaker': ssp, 'tc_speaker': tsp}
        if res:
            out[rid] = res
    return out


def main():
    os.makedirs(fix.ORIGINAL, exist_ok=True)
    for name, fn in (('ui', export_ui), ('dialogue', export_dialogue)):
        t0 = time.time()
        data = fn()
        dst = os.path.join(fix.ORIGINAL, f'{name}.json')
        with open(dst, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
        n = sum(len(v) for v in data.values())
        print(f'{name}: {len(data)} 个资源, {n} 条, 往返校验通过, {int(time.time() - t0)}s -> {dst}')


if __name__ == '__main__':
    main()
