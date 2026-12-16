"""生成勘误表 Errata.csv：简中、繁中原文与有效文本（fixes.json 的更正 + 批量规则）的全部差异。

用法（项目根目录）:  python -I tools/report.py
每处更正一行，先简中后繁中，各按类别、ID 排序；只差标点写法的排在最后。UTF-8 带 BOM，Excel 可直接打开。
"""
import os, sys, csv, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import check, fix

OUT = os.path.join(HERE, '..', 'Errata.csv')
COLS = ['ID', '语言', '类别', '说话人', '英文原文', '现有译文', '建议译文', '说明']
ORDER = fix.TYPES + [r[0] for r in fix.RULES]


def collect():
    rows = []
    for lang, name in fix.LANGS.items():
        for kind, rid, k, e, f in check.effective(lang):
            o = fix.original(kind, lang)[rid][k]
            base = {'ID': f'{"LOCR" if kind == "ui" else "DLGE"} {rid} / {k}', '语言': name,
                    '说话人': o.get('speaker', ''), '英文原文': o['en']}
            for field in ('cn', 'speaker'):  # 译文、说话人名各占一行
                if e.get(field, '') == o.get(field, ''):
                    continue
                row = dict(base, 现有译文=o[field], 建议译文=e[field])
                if f and field in f:
                    rows.append(dict(row, 类别=f['type'] if field == 'cn' else '说话人名', 说明=f.get('note', '')))
                else:  # 只差批量规则
                    hits, t = [], o[field]
                    for n, pat, rep, note in fix.BULK[lang]:  # 依次套用，后一条规则可能因前一条才生效
                        new = pat.sub(rep, t)
                        if new != t:
                            hits.append((n, note))
                            t = new
                    rows.append(dict(row, 类别='、'.join(n for n, _ in hits), 说明='；'.join(note for _, note in hits)))
    langs = list(fix.LANGS.values())
    rows.sort(key=lambda r: (langs.index(r['语言']), ORDER.index(r['类别'].split('、')[0]), r['ID']))
    return rows


def main():
    rows = collect()
    with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, COLS, lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    print(f'共 {len(rows)} 条 -> Errata.csv')
    for (lang, t), n in collections.Counter((r['语言'], r['类别']) for r in rows).items():
        print(f'  {lang} {t}: {n}')


if __name__ == '__main__':
    main()
