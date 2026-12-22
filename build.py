"""AnimCJK 的台灣筆順，用全字庫的筆順（橫豎撇點折）核對，核對過的字才輸出；另外放 included.txt 的字，
reordered.txt 的字先照全字庫重新排順序再放，swapped.txt 的字對調指定的兩筆。

用法：python3 -I build.py 下載資料夾 header.txt included.txt reordered.txt swapped.txt 輸出資料夾

全字庫只有「第幾筆是哪一種筆畫」，沒有形狀。所以先從全部的字學出每一種筆畫長什麼樣子（最近鄰，
看的都是別的字），再看 AnimCJK 每一筆的樣子和全字庫寫的是不是同一種。
分不出來的：同一種筆畫互換（例如兩個橫誰先誰後）。
"""
import datetime
import json
import random
import sys
import zipfile
from collections import Counter

import numpy as np

SOURCE, HEADER, INCLUDED, REORDERED, SWAPPED, OUT = sys.argv[1:7]
KINDS = 5
NEIGHBORS = 25
#: 像這種筆畫的機率低於這個就是對不上；只有一筆對不上時，其他筆都要高於 SURE。
UNLIKE, SURE = 0.05, 0.5


def load_cns():
    properties = zipfile.ZipFile(f"{SOURCE}/Properties.zip")
    maps = zipfile.ZipFile(f"{SOURCE}/MapingTables.zip")
    sequence = dict(line.split("\t")[:2] for line in properties.read("CNS_strokes_sequence.txt").decode("utf-8-sig").splitlines() if "\t" in line)
    result = {}
    for name in maps.namelist():
        if "unicode" not in name.lower() or not name.lower().endswith(".txt"):
            continue
        for line in maps.read(name).decode("utf-8-sig", "replace").splitlines():
            fields = line.split("\t")
            if len(fields) >= 2 and fields[0].strip() in sequence:
                result.setdefault(chr(int(fields[1], 16)), [int(kind) - 1 for kind in sequence[fields[0].strip()]])
    return result


def load_strokes(name):
    """字 → 每一筆的點（y 往下，格子 1024×1024）。"""
    result = {}
    with open(f"{SOURCE}/{name}", encoding="utf8") as file:
        for line in file:
            if line.strip():
                record = json.loads(line)
                if "\u4e00" <= record["character"] <= "\u9fff":
                    result[record["character"]] = [[(x, 900 - y) for x, y in stroke] for stroke in record["medians"]]
    return result


def feature(stroke):
    """一筆的樣子：沿著線等距 12 點（從起點算、除以長度），加上長度和直不直。"""
    points = np.array(stroke, float)
    steps = np.hypot(*np.diff(points, axis=0).T)
    total = steps.sum() or 1
    along = np.concatenate([[0], np.cumsum(steps)])
    at = np.linspace(0, along[-1], 12)
    even = np.stack([np.interp(at, along, points[:, 0]), np.interp(at, along, points[:, 1])], 1)
    return np.concatenate([((even - even[0]) / total).ravel()[2:], [total / 2000, np.hypot(*(even[-1] - even[0])) / total]])


def kinds(query, known, labels):
    """每一筆像五種筆畫的機率（最近的 25 筆裡各占幾成）。"""
    result = np.zeros((len(query), KINDS))
    norms = (known ** 2).sum(1)
    for start in range(0, len(query), 2000):
        part = query[start:start + 2000]
        distance = (part ** 2).sum(1)[:, None] + norms - 2 * part @ known.T
        nearest = np.argpartition(distance, NEIGHBORS, 1)[:, :NEIGHBORS]
        for kind in range(KINDS):
            result[start:start + 2000, kind] = (labels[nearest] == kind).mean(1)
    return result


def agrees(likely, expected):
    """likely：每一筆的機率。expected：全字庫的筆順。"""
    if len(expected) == len(likely) + 1 and expected[:4] == [3, 0, 2, 1]:
        # 全字庫把礻、衤的第二筆「橫撇」記成橫和撇兩筆。
        expected = [3, 4] + expected[3:]
    if len(expected) != len(likely):
        return False
    own = likely[np.arange(len(expected)), expected]
    unlike = np.where(own < UNLIKE)[0]
    if len(unlike) == 0:
        return True
    # 筆順不同的話至少有兩筆對不上。只有一筆對不上、其他都很確定，是那一筆的叫法不同（例如「之」的第二筆）。
    return len(unlike) == 1 and np.delete(own, unlike).min(initial=1) >= SURE


def reorder(likely, expected):
    """把連續的一段筆畫移到別的位置，讓每一筆都和全字庫對得上；有好幾種排法時，選動得最少的（前後對調的筆畫最少）。"""
    count, found = len(likely), {}
    assert len(expected) == count
    for start in range(count):
        for end in range(start + 1, count + 1):
            rest = [*range(start), *range(end, count)]
            for at in range(len(rest) + 1):
                order = (*rest[:at], *range(start, end), *rest[at:])
                if likely[list(order), expected].min() >= UNLIKE:
                    found[order] = sum(a > b for i, a in enumerate(order) for b in order[i + 1:])
    fewest = min(found.values())
    best = [order for order, moves in found.items() if moves == fewest]
    assert len(best) == 1 and fewest > 0, best
    return best[0]


def listed(path, known):
    with open(path, encoding="utf8") as file:
        characters = {line.strip() for line in file if line.strip() and not line.startswith("#")}
    assert characters <= known, f"{path} 有 AnimCJK 或全字庫沒有的字：{characters - known}"
    return characters


def main():
    cns, taiwan, mainland = load_cns(), load_strokes("graphicsZhHant.txt"), load_strokes("graphicsZhHans.txt")
    characters = [c for c in taiwan if c in cns]
    trained = [c for c in characters if len(cns[c]) == len(taiwan[c])]
    features = np.array([feature(s) for c in trained for s in taiwan[c]])
    labels = np.array([kind for c in trained for kind in cns[c]])
    owner = np.array([i for i, c in enumerate(trained) for _ in taiwan[c]])
    likely = np.zeros((len(labels), KINDS))
    for fold in range(5):
        held = owner % 5 == fold
        likely[held] = kinds(features[held], features[~held], labels[~held])
    by_character = {c: likely[owner == i] for i, c in enumerate(trained)}
    for c in characters:
        if c not in by_character:
            by_character[c] = kinds(np.array([feature(s) for s in taiwan[c]]), features, labels)
    passed = {c for c in characters if agrees(by_character[c], cns[c])}
    print(f"單筆種類認對 {(likely.argmax(1) == labels).mean():.1%}；{len(taiwan)} 個字，核對過 {len(passed)}")

    # 檢查這個核對有沒有用：故意對調相鄰兩筆（種類不同的），和餵大陸筆順。
    rng, caught, tried = random.Random(2), 0, 0
    for c in sorted(passed & set(trained)):
        spots = [i for i in range(len(cns[c]) - 1) if cns[c][i] != cns[c][i + 1]]
        if spots:
            order, i = list(range(len(cns[c]))), rng.choice(spots)
            order[i], order[i + 1] = order[i + 1], order[i]
            tried += 1
            caught += not agrees(by_character[c][order], cns[c])
    print(f"對調相鄰兩筆：抓到 {caught}/{tried}")
    def moved(a, b):
        return np.hypot(*np.subtract(a[0], b[0])) + np.hypot(*np.subtract(a[-1], b[-1])) > 250

    different = [c for c in sorted(passed) if c in mainland and len(mainland[c]) == len(taiwan[c]) and any(map(moved, taiwan[c], mainland[c]))]
    missed = [c for c in different if agrees(kinds(np.array([feature(s) for s in mainland[c]]), features, labels), cns[c])]
    print(f"餵大陸筆順（筆畫數相同、順序或方向不同的字）：抓到 {len(different) - len(missed)}/{len(different)}，沒抓到 {''.join(missed)}")

    included, reordered = listed(INCLUDED, set(characters)), listed(REORDERED, set(characters))
    assert not passed & (included | reordered) and not included & reordered
    for c in sorted(reordered):
        order = reorder(by_character[c], cns[c])
        taiwan[c] = [taiwan[c][i] for i in order]
        print(f"重新排 {c}：{' '.join(str(i + 1) for i in order)}")
    with open(SWAPPED, encoding="utf8") as file:
        for line in file:
            if line.strip() and not line.startswith("#"):
                c, first, second = line.split()
                assert c in passed
                i, j = int(first) - 1, int(second) - 1
                taiwan[c][i], taiwan[c][j] = taiwan[c][j], taiwan[c][i]
                print(f"對調 {c}：第 {first}、{second} 筆")
    names = "橫豎撇點折"
    with open(f"{OUT}/conflicts.txt", "w", encoding="utf8") as file:
        file.write("# 沒通過核對的字：AnimCJK 的筆畫（照樣子認的）、全字庫的筆順、有沒有放進資料\n")
        for c in characters:
            if c not in passed:
                file.write(f"{c}\t{''.join(names[k] for k in by_character[c].argmax(1))}\t{''.join(names[k] for k in cns[c])}\t{'放' if c in included else '重新排' if c in reordered else '不放'}\n")
    kept = sorted(passed | included | reordered)
    with open(HEADER, encoding="utf8") as file:
        header = file.read().replace("@DATE@", datetime.date.today().isoformat()).replace("@COUNT@", str(len(kept)))
    with open(f"{OUT}/HanziStrokes.txt", "w", encoding="utf8") as file:
        file.write(header)
        for c in kept:
            file.write(c + "=" + "|".join(",".join(f"{x} {y}" for x, y in stroke) for stroke in taiwan[c]) + "\n")
    print("輸出", len(kept), "個字，沒過", Counter(c in passed for c in characters)[False], "個")


main()
