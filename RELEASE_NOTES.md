## v1.1.0 — macOS 與 Windows

- 新增 macOS `.app`，提供 Apple Silicon（arm64）與 Intel（x86_64）下載。
- 支援將圖片拖入 Finder / Dock 的程式圖示，或開啟程式後按「選擇圖片」。可連續轉換多批圖片。
- 保留 Windows 拖入 `.exe` 的操作方式。
- 整批轉換後只開啟一次輸出資料夾；同名檔案自動加編號，避免覆寫。
- 保留透明背景；個別圖片損壞時仍繼續處理其他檔案。
- 新增跨平台測試、打包後驗證及 SHA256SUMS.txt。

### 下載選擇
- Mac M 系列：`webp_converter-macos-arm64.zip`
- Mac Intel：`webp_converter-macos-x86_64.zip`
- Windows x64：`webp_converter.exe`

Mac 版支援 macOS 15 或更新版本，解壓縮後將 `WebP Converter.app` 移入「應用程式」。本版未使用 Apple Developer ID 簽署／公證；首次開啟若遭阻擋，請確認下載來源後，在「系統設定 → 隱私權與安全性」選擇「強制打開」。不需要安裝 Python。
