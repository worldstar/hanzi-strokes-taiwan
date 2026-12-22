# Taiwan stroke order for 2,082 traditional Chinese characters

`HanziStrokes.txt` holds the centre line of every stroke, in the order and direction taught in Taiwan. It is a modified version of the Taiwan data in [AnimCJK](https://github.com/parsimonhi/animCJK), checked against Taiwan's CNS11643 全字庫 and corrected in 16 characters.

國字的台灣筆順資料：2,082 個字，每一筆的中心線，照台灣的順序和方向。改編自 AnimCJK，並用全字庫核對。

## License

`HanziStrokes.txt` is distributed under the **Arphic Public License**; the full text is in [ARPHICPL.txt](ARPHICPL.txt). The changes made to it are described in the header of the file. For sources and attribution, see [NOTICE.md](NOTICE.md).

## Format

One character per line, UTF-8. Lines that start with `#` are comments.

```
字=x y,x y,…|x y,x y,…|…
```

- `|` separates strokes and `,` separates points.
- The grid is 1024 × 1024 with the origin at the top left.

## Rebuild

```sh
./fetch.sh     # downloads the sources
./make.sh      # about 15 seconds; needs numpy; writes build/HanziStrokes.txt
```

## How characters are checked

The strokes come from AnimCJK's Taiwan data. Each character is checked against 全字庫 (CNS11643), which lists the type of every stroke in order (橫 豎 撇 點 折) but has no shapes. `build.py` learns what each type looks like from the other characters, then compares.

- A character passes if every stroke looks like its listed type.
- One stroke may differ if all the others are certain. A different order always changes at least two strokes, so this is only a difference in naming (the second stroke of 之).
- 全字庫 counts the second stroke of 礻 and 衤 as two. `build.py` allows for that.

Measured on 2026-12-22:

- 2,054 of 2,093 characters pass.
- Swapping two neighbouring strokes of different types is caught in 2,015 of 2,019 characters.
- Fed with mainland China data, it catches 189 of the 262 characters whose order or direction differs.

**So passing does not prove a character is right.** The check cannot see two strokes of the same type in the wrong order (two 橫), or one stroke whose type is debatable (the first stroke of 比, 橫 or 撇). The order itself comes from AnimCJK's Taiwan data; the check only points out characters where the two sources clearly disagree.

36 characters fail; `build/conflicts.txt` shows both orders. They were compared with the Ministry of Education's stroke order on 2026-12-22, for verification only (none of its data is here):

- **13 are right** and are included as they are (`included.txt`). The two sources only name a stroke differently.
- **15 have the wrong order in AnimCJK** (來, 過, 房, 感 and others). `build.py` puts their strokes in CNS11643's order (`reordered.txt`), and the result matches the Ministry's.
- **8 are left out**: 聯藉徹緻 differ in other ways, and 关昇眞着 could not be compared.

The characters that pass were compared the same way. All 71 characters of the textbook pages used for testing match, and so do 1,822 of the others. **獻 was wrong**: 全字庫 calls both 捺 and 點 a 點, so the check cannot see which comes first. Its last two strokes are swapped (`swapped.txt`), as in AnimCJK's own 犬. 鹹 and 輛 differ from the reference but are right here, and 158 characters are not in the reference.

Corrections are welcome as issues.
