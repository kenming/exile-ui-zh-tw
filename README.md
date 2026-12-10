# Exile-UI zh-TW

Path of Exile 1 繁體中文相容性專案（非官方）。優先支援異界地圖詞綴辨識、地圖追蹤及 SSF 正火拓圖。

## 狀態

v0.1.0-preview：上游 Exile-UI v1.66.5，commit 31fd5da391e34dee8bbdbf144ab09895e4a166cb。
POE1 3.30 為目標版本。地圖摘要 202 欄位（197 種不同摘要）已翻譯；本機資料建置辨識 155/201 組，46 組仍未匹配。核心 UI 73 項，並非完整 UI 翻譯。原型已用實際地圖驗證 Overlay，正式建置仍需遊戲內驗收。Map-Tracker 死亡及 CSV 完整流程尚未驗收。

## 安裝與建置

需求：Windows、Python 3.10+、Git、AutoHotkey v1.1.36+ 64-bit（非 v2），以及自行合法取得的 PobTools 資料。選用 pob4agents 的 POE1 3.30 corpus。此 repository 不散布這些工具或其資料庫，也不散布 GGG 遊戲資產。

```powershell
git clone --branch v1.66.5 --depth 1 https://github.com/Lailloken/Exile-UI.git .upstream
python build.py --pobtools-data "C:\path\to\PobTools\Data" --output dist\Exile-UI --rf-preset
```

可選參數：
- `--corpus`：本機 pob4agents 的 map_mods_3_30.json。
- `--french-slot`：僅用於以法文語言槽承載繁中內容的客戶端；一般客戶端不要使用。
- `--rf-preset`：套用保守的正火地圖分級。非通用安全保證，未知詞綴設為最高風險。

輸出目錄必須不存在。完全退出原本 Exile-UI，再啟動輸出目錄的 Exile UI.ahk。預設啟用 Map-info、Map-Tracker 及地圖詞綴記錄，按 Caps Lock 查看地圖，詳細流程見 [操作指南](docs/usage.md)。

## 資料來源與授權

- [Lailloken/Exile-UI](https://github.com/Lailloken/Exile-UI)：MIT；保留原作者授權。
- [PobTools-zh](https://github.com/Hsiung-Shao/PobTools-zh) 的本機 GGPK 對照資料（請自行取得適用版本），以及 [pob4agents](https://github.com/exilemoulei/pob4agents) 的可選 corpus，僅作為本機建置輸入。
- 繁中摘要與核心介面翻譯為本專案獨立維護。未複製無明確授權的第三方中文化專案。
- 本專案不隸屬 GGG 或 Exile-UI 原作者。第三方工具無官方使用安全保證。

## 驗證

```powershell
python -m unittest discover -s tests -v
python tests/check_build.py dist\Exile-UI
```

詳見 [設計與限制](docs/design.md) 與 [驗收清單](docs/validation.md)。
