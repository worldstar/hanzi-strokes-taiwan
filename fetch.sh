#!/bin/zsh
# 下載 AnimCJK 的台灣筆順資料、Arphic 授權全文，以及全字庫的筆順屬性資料（放在 downloads/，不提交）。
set -e
DIR=${0:A:h}
mkdir -p $DIR/downloads
cd $DIR/downloads
curl -fsSL -o graphicsZhHant.txt https://raw.githubusercontent.com/parsimonhi/animCJK/master/graphicsZhHant.txt &
# 大陸筆順的版本只用來測試核對抓不抓得到錯，不會放進 App
curl -fsSL -o graphicsZhHans.txt https://raw.githubusercontent.com/parsimonhi/animCJK/master/graphicsZhHans.txt &
curl -fsSL -o ARPHICPL.txt https://raw.githubusercontent.com/parsimonhi/animCJK/master/licenses/APL/english/ARPHICPL.TXT &
curl -fsSLO https://www.cns11643.gov.tw/opendata/Properties.zip &
curl -fsSLO https://www.cns11643.gov.tw/opendata/MapingTables.zip &
curl -fsSL -o cns-release.txt https://www.cns11643.gov.tw/opendata/release.txt &
wait
ls -l
shasum -a 256 *
