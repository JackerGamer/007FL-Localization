"""从原文与有效文本（text/fixes.json 的更正 + 批量规则）的差异生成两张勘误表：
Errata.csv 是译文错误，Errata-Style.csv 是只差省略号、问叹号写法的条目。

用法（项目根目录）:  python -I tools/report.py
两张表列相同，每条字符串一行，按类别、ID 排序；UTF-8 带 BOM，Excel 可直接打开。格式说明见 README。
"""
import os, sys, csv, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import check, fix

ROOT = os.path.join(HERE, '..')
ERRATA = 'Errata.csv'  # 相对项目根目录
STYLE = 'Errata-Style.csv'
COLS = ['ID', '类别', '说话人', '英文原文', '现有译文', '建议译文', '说明']


def collect():
    """返回 (错误, 写法)：写法是只差批量规则的条目。"""
    rows, style = [], []
    for kind, rid, k, e, f in check.effective():
        o = fix.original(kind)[rid][k]
        base = {'ID': f'{"LOCR" if kind == "ui" else "DLGE"} {rid} / {k}', '说话人': o.get('speaker', ''), '英文原文': o['en']}
        if e['cn'] != o['cn']:
            row = dict(base, 现有译文=o['cn'], 建议译文=e['cn'])
            if f and 'cn' in f:
                rows.append(dict(row, 类别=f['type'], 说明=f.get('note', '')))
            else:  # 只差批量规则
                hits = [(n, rep) for n, pat, rep in fix.BULK if pat.sub(rep, o['cn']) != o['cn']]
                style.append(dict(row, 类别='、'.join(n for n, _ in hits),
                                  说明='；'.join(f'{n}统一为“{rep}”' for n, rep in hits)))
        if f and 'speaker' in f:
            rows.append(dict(base, 类别='说话人名', 现有译文=f['was_speaker'], 建议译文=f['speaker'],
                             说明=f.get('note', '')))
    rows.sort(key=lambda r: (fix.TYPES.index(r['类别']), r['ID']))
    style.sort(key=lambda r: (r['类别'], r['ID']))
    return rows, style


def write(name, rows):
    with open(os.path.join(ROOT, name), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, COLS, lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    print(f'共 {len(rows)} 条 -> {name}')
    for t, n in collections.Counter(r['类别'] for r in rows).items():
        print(f'  {t}: {n}')


def main():
    rows, style = collect()
    write(ERRATA, rows)
    write(STYLE, style)


if __name__ == '__main__':
    main()
