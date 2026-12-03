# WebP Desktop Converter

這是一個專為提升前端開發效率設計的桌面自動化工具。

- **擺脫限制**：無需依賴線上轉換器，免除上傳等待與轉換次數限制。
- **極簡操作**：將圖片拖拽至程式圖示即可完成轉換與優化，流程直覺。
- **隱私安全**：所有影像處理皆在本地端完成，無需上傳至雲端伺服器。

## 💡 開發初衷

在前端開發過程中，圖片優化（LCP 優化）是關鍵的一環。
我希望建立一個「無感」的自動化流程，讓原本繁瑣的「開啟線上轉換器 -> 上傳 -> 下載 -> 改名」過程，簡化成一個簡單的拖拽動作。

這也是我探索 Python 自動化腳本與影像處理的一個練習作品。

## ✨ 核心功能

- **自動化處理**：支援 `JPG`, `PNG`, `BMP`, `TIFF` 格式，Windows 拖拽至 `.exe`，macOS 拖拽至 `.app` 圖示即可執行。
- **智能路徑管理**：自動偵測桌面路徑，並整理產出至 `WebP_Converted` 資料夾。
- **智能體積優化**：
  - **> 1MB**：自動執行深度壓縮 (Quality: 70)，確保效能。
  - **< 1MB**：維持高品質轉換 (Quality: 90)，保留視覺細節。
- **極致壓縮比**：採用 `method=6` 演算法，追求同畫質下的最小體積。
- **操作反饋**：轉換完成後自動開啟輸出資料夾，流程不中斷。

## 🛠️ 技術棧

- **Language**: Python 3.12+
- **Library**: `Pillow` (PIL) - 專業影像編碼與壓縮處理。
- **Tool**: `PyInstaller` - 環境封裝與執行檔打包。

## 🚀 快速開始

#### 對於一般使用者 (Windows)

1.  前往本專案的 [Releases](https://github.com/uuna15/webp_converter/releases/latest) 頁面下載最新版本的 `webp_converter.exe`。
2.  將檔案放置於桌面。
3.  選取欲轉換的圖片，直接拖拽到 `webp_converter.exe` 圖示上。
4.  桌面將自動彈出包含新 WebP 檔案的資料夾。

#### 對於一般使用者 (macOS 15+)

1. 前往 [Releases](https://github.com/uuna15/webp_converter/releases/latest) 下載對應版本：
   - Apple Silicon（M 系列）：`webp_converter-macos-arm64.zip`
   - Intel：`webp_converter-macos-x86_64.zip`
2. 解壓縮，將 `WebP Converter.app` 移至「應用程式」。不需要安裝 Python。
3. 將圖片拖曳至 Finder / Dock 中的程式圖示，或開啟程式後按「選擇圖片」。
4. 轉換結果存於桌面的 `WebP_Converted`；同名檔案會自動加編號。
5. 程式視窗會顯示結果與失敗原因，可繼續處理下一批；轉換完成後再關閉視窗。

本版尚未使用 Apple Developer ID 簽署及公證。若首次啟動被 Gatekeeper 阻擋，確認下載來源後，至「系統設定 → 隱私權與安全性」按「強制打開」。如系統詢問桌面存取權，請允許以便儲存圖片。

#### 對於開發者 (本地運行)

如果您想自行修改邏輯或運行腳本：

```bash
# 安裝依賴
python -m pip install -r requirements.txt

# 運行腳本
python webp_converter.py [圖片路徑]
```

## 📝 學習心得

作為一個正在轉型前端開發的學習者，這個小工具讓我體會到：

1. 代碼不一定要複雜，但必須精準解決痛點。從最初的拖曳工具到 macOS 選圖視窗，「自動化」帶來的效率提升非常顯著。

2. 架構思維：學習如何處理作業系統路徑、檔案權限以及影像編碼模式（如 RGBA 與 RGB 的轉換）。

3. 效能意識：將網頁效能優化的思維實作在工具的邏輯中。

## 打包與測試

正式打包使用 Python 3.12，各平台須在對應系統及 CPU 架構上建置。

```bash
python -m pip install -r requirements-build.txt
python -m unittest discover -s tests -v
python -m PyInstaller --clean --noconfirm webp_converter.spec
```

macOS 可用 `python macos_app.py` 執行視窗版（需 Tcl/Tk）。命令列支援 `--output-dir <資料夾>`、`--no-open` 與 `--version`。

推送 `v1.1.0` 形式的版本標籤會啟動 GitHub Actions，在 Windows、Mac arm64、Mac x86_64 測試並打包。全部成功後才建立 Release，附上三個下載檔與 `SHA256SUMS.txt`。版本需同時更新 `webp_converter.py`、`webp_converter.spec` 與 `RELEASE_NOTES.md`。
