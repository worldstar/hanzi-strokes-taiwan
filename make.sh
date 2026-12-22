#!/bin/zsh
# 重做國字筆順資料：AnimCJK（台灣筆順）經全字庫核對 → build/HanziStrokes.txt（約 15 秒）。先跑 fetch.sh。
# 確認後自己複製到這個資料夾的 HanziStrokes.txt。
set -e
DIR=${0:A:h}
mkdir -p $DIR/build
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 MKL_NUM_THREADS=4 VECLIB_MAXIMUM_THREADS=4
nice -n 15 python3 -I $DIR/build.py $DIR/downloads $DIR/header.txt $DIR/included.txt $DIR/reordered.txt $DIR/swapped.txt $DIR/build
ls -l $DIR/build
