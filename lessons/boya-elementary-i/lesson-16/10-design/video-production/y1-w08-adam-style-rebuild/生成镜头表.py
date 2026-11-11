from pathlib import Path
import csv

root = Path(__file__).resolve().parent
rows = list(csv.DictReader((root / '对白时间表.csv').open(encoding='utf-8-sig', newline='')))
actions = [
    '小林在新家接通电话，纸箱和碗在身旁。',
    '小安在校门外接电话。',
    '切回小林，提出想吃饺子；提到学校对面店铺。',
    '切回小安，确认店铺营业并问口味。',
    '小林说出猪肉白菜。',
    '小安表示喜欢并决定去买。',
    '小林从纸箱拿出碗和筷子，放到桌上。',
    '店员站在柜台后，向小安打招呼。',
    '小安说明要带走；保留她与柜台的空间关系。',
    '店员询问馅料。',
    '小安说明馅料和两人用餐，询问份量。',
    '店员说明一份供一人吃。',
    '小安决定买两份。',
    '店员把两个盒子装袋并交给小安。',
    '小安接袋道谢。',
    '小安在路口看到旧窗户，停下打电话。',
    '小林在新家接电话，说明已经搬家。',
    '小安说明自己在饺子店出来后的第一个路口。',
    '从小安面向前方的方向示意往右，保持方向连续。',
    '小安往右看见书店。',
    '小林从书店旁的新家门口出来并挥手。',
    '小安看见小林，带着饺子前往新家。',
    '小林接过袋子，请小安进门并询问喝茶还是水。',
    '小安选择喝茶，窗外可见书店。',
    '小林倒茶；小安打开盒子，请小林尝饺子。',
    '小林吹一吹，尝一口。',
    '小安问小林以前是否吃过。',
    '小林回答并邀请小安下次再来。',
    '小安回应；两人在新家桌旁结束故事。',
]
assert len(rows) == len(actions) == 29
for row, action in zip(rows, actions):
    row['画面动作'] = action
with (root / '对白与动作对照.csv').open('w', encoding='utf-8-sig', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
print('29 dialogue and action cues')
