# 哈士奇消防 EMT 特仕版錶盤（Amazfit Balance 專用）

專為 **Amazfit Balance（一代，480×480 圓形 AMOLED，Zepp OS v3）** 打造的「消防／救護／醫護系列」第 5 款獨立錶盤（`appId: 1089915`，關閉 AOD `lockscreen: 0`）。

![預覽圖](preview_480.png)

## 設計亮點
- **帥氣白目哈士奇消防 EMT 主角**：冰藍眼＋壞笑小吐舌＋臉頰 OK 繃＋紅藍警示燈消防頭盔＋反光消防救護衣＋急救箱／無線電＋消防車與救護車，獨立拆層（`hero_husky.png`）維持 256 色高銳利度。
- **中性深石墨底色（防 AMOLED 偏藍）**：全錶盤採中性深石墨（`#111214`／`#16181B`），零藍偏並減少低亮度拖影。
- **4× 超採樣純向量繪製＋獨立高彩燈條拆層**：左右弧形巴騰堡高彩警燈條＋雙側發光 ECG 脈搏波（`lightbar_left.png`／`lightbar_right.png`）與圓窗發光弧條（`porthole_arcs.png`）皆獨立拆層。
- **放大現代幾何粗體＋不透明預混底色防毛邊**：Montserrat-ExtraBold / Bold 與 Noto Sans CJK TC Bold，採 RGB 不透明預混底色輸出。
- **4 格長按自訂（`editable: 1`）**：下方 3 格扇形槽位＋中央圓窗底部第 4 格，固定 10 項候選（**心率、血氧、壓力、電量、準備度、睡眠、7 日 PAI、即時氣溫、卡路里、距離**；不含氣壓與站立時間），切換時圖示、標籤、單位與點擊跳轉全自動聯動。

## Zepp App 開發者模式掃碼安裝

1. 開啟手機 **Zepp App** → **我的** → **設定** → **關於** → 連點 Zepp 圖示開啟**開發者模式**。
2. 進入 **我的** → **Amazfit Balance** → **開發者模式** → **掃碼安裝**，掃描下方 QR Code：

![掃碼安裝 QR Code](qr_install.png)

直接安裝連結：
```
zpkd1://raw.githubusercontent.com/f78914-ux/amazfit-balance-husky-emt/main/husky-emt.zpk
```

## 開發與建置
```bash
python3 scripts/generate_assets.py
zeus build
```
