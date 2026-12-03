# 雙語問題卡工作台｜開發交接

解壓後，將整個資料夾放到 Codex、Antigravity 或其他開發 AI 可以讀取的專案目錄。把下面這段話貼給開發 AI。

> 請先讀取 AI_VIBE_CODING.md，再讀取 spec/Question_Card_Studio_Spec_v0.1.md，使用 assets/ 內的實際素材，依交付順序開始開發 M1。請直接修改工作區並跑測試，最後回報可驗證的成果。

| 路徑 | 內容 |
|---|---|
| [AI_VIBE_CODING.md](../AI_VIBE_CODING.md) | 給開發 AI 的指令、工作順序、測試與回報格式 |
| [spec/Question_Card_Studio_Spec_v0.1.md](../spec/Question_Card_Studio_Spec_v0.1.md) | 產品、UX、資料、API、AI 與部署規格 |
| [assets/source-manifest.json](../assets/source-manifest.json) | 八批題庫與照片的對應、匯入順序與預期筆數 |
| assets/ocr/ | 八批英文原題 Markdown，共 200 筆來源，以及一份封面轉錄 |
| assets/photos/ | 八張題卡照片及一張封面照，供核對原文 |

規格附錄中的線上連結可用來回查原件。匯入與開發直接使用 ZIP 內的相對路徑。

## 已建立本機網站

本機使用與驗證方式見 [LOCAL_DEVELOPMENT.md](../LOCAL_DEVELOPMENT.md)。

```sh
python3 -B studio.py --demo --translate-all --themes --spoken
```

瀏覽器開啟 <http://127.0.0.1:8765>。亦可雙擊 `start.command`。


2026-11-26：新增「Bars 信念提問」獨立主題，36 題雙語口語改編、12 個公開來源；詳見 [研究紀錄](bars-inquiry-research.md) 與 assets/research/bars-inquiry.json。使用原啟動指令即會加入新題，不覆蓋使用者修改或封存。題卡詳情、含來源複製與活動匯出均保留參考網址。

2026-11-30：新增「家長專案」獨立主頁，網址為 `http://127.0.0.1:8765/#parents`。支援一題試用、暫存當次頁面反思、六階段 RECODE 題庫入口，以及家長圈課程規劃區。試用回答不傳送後端；課程報名與公開家長試用部署尚未串接。目前仍為本機服務。


本機登入：首次啟動前執行 `python3 -B local_auth.py`，從桌面文件建立僅供本機的雜湊設定。帳號、密碼、登入碼三欄皆須正確；詳細設定與保護範圍見 [登入說明](local-login.md)。登入設定與原始憑證文件由 `.gitignore` 排除。
