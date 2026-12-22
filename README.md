# Taiwan stroke order for 2,090 traditional Chinese characters

`HanziStrokes.txt` holds the centre line of every stroke, in the order and direction taught in Taiwan. It is a modified version of the Taiwan data in [AnimCJK](https://github.com/parsimonhi/animCJK), checked against Taiwan's CNS11643 全字庫.

國字的台灣筆順資料：2,090 個字，每一筆的中心線，照台灣的順序和方向。改編自 AnimCJK，並用全字庫核對。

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

36 characters fail (來, 過, 房, 感 and others). They are included anyway, in AnimCJK's order, and are listed in `included.txt`. **Nobody has checked them one by one.** After a rebuild, `build/conflicts.txt` shows both orders.

Corrections are welcome as issues.
