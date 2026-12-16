"""生成勘误表 Errata.csv：原文与有效文本（fixes.json 的更正 + 批量规则）的全部差异。

用法（项目根目录）:  python -I tools/report.py
每条字符串一行，按类别、ID 排序；只差省略号、问叹号写法的排在最后。UTF-8 带 BOM，Excel 可直接打开。
"""
import os, sys, csv, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import check, fix

OUT = os.path.join(HERE, '..', 'Errata.csv')
COLS = ['ID', '类别', '说话人', '英文原文', '现有译文', '建议译文', '说明']
ORDER = fix.TYPES + [n for n, _, _ in fix.BULK]


def collect():
    rows = []
    for kind, rid, k, e, f in check.effective():
        o = fix.original(kind)[rid][k]
        base = {'ID': f'{"LOCR" if kind == "ui" else "DLGE"} {rid} / {k}', '说话人': o.get('speaker', ''), '英文原文': o['en']}
        if e['cn'] != o['cn']:
            row = dict(base, 现有译文=o['cn'], 建议译文=e['cn'])
            if f and 'cn' in f:
                rows.append(dict(row, 类别=f['type'], 说明=f.get('note', '')))
            else:  # 只差批量规则
                hits = [(n, rep) for n, pat, rep in fix.BULK if pat.sub(rep, o['cn']) != o['cn']]
                rows.append(dict(row, 类别='、'.join(n for n, _ in hits),
                                 说明='；'.join(f'{n}统一为“{rep}”' for n, rep in hits)))
        if f and 'speaker' in f:
            rows.append(dict(base, 类别='说话人名', 现有译文=f['was_speaker'], 建议译文=f['speaker'], 说明=f.get('note', '')))
    rows.sort(key=lambda r: (ORDER.index(r['类别'].split('、')[0]), r['ID']))
    return rows


def main():
    rows = collect()
    with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, COLS, lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    print(f'共 {len(rows)} 条 -> Errata.csv')
    for t, n in collections.Counter(r['类别'] for r in rows).items():
        print(f'  {t}: {n}')


if __name__ == '__main__':
    main()
