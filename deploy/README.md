# 問問 Google Cloud 上線計畫

目前階段：**只完成程式與免費準備，不建立付費資源**。此限制來自使用者在 2026-12-10 的費用選擇，不能視為已同意建立 Cloud SQL、Cloud Run 或連結帳務。

已建立獨立專案 `wenwen-studio-prod`（Wenwen Production），已確認帳務未連結，billingEnabled 為 false。未建立資料庫、容器倉庫、Secret Manager 秘密或正式網站服務。

部署前的程式準備：

- 正式啟動入口 `production.py`、Waitress 與 Dockerfile。
- `database.py`：本機可繼續使用 SQLite；正式服務使用 PostgreSQL。
- `persistent_auth.py`：跨實例共用工作階段及登入失敗限制，資料庫只存隨機 token 的雜湊。變更憑證設定後，新服務不接受舊設定的工作階段。
- `scripts/migrate_sqlite_to_postgres.py`：先做一致的來源快照，只允許寫入空目標，保留卡片、版本、修訂、活動及選用時的修訂 ID。拒絕覆蓋既有目標資料；不移轉登入工作階段。
- `.gcloudignore`、`.dockerignore`、`.gitignore`：排除本機憑證、資料庫及暫存檔。
- `tests/test_postgres.py`：使用一次性的本機 PostgreSQL 與虛構憑證驗證，不連雲端資料庫。

後續順序（尚未執行）：

1. 使用者同意費用方案後，才連結帳務並確認預算通知。
2. 啟用 Cloud Run、Cloud SQL Admin、Secret Manager、Artifact Registry、Cloud Build 等 API；建立最小權限的執行身分。
3. 在同區域建立 PostgreSQL，設定備份與儲存限制；資料庫不對任意網路開放。
4. 將資料庫連線資訊與登入雜湊設定透過私密通道放進 Secret Manager；不進 Git、不進映像、不放命令列輸出。
5. 用一致快照搬移本機資料至空資料庫，核對來源與活動快照。
6. 建置映像，透過 Cloud Run 連接 Cloud SQL，掛載私密設定並設定正式 HTTPS origin。
7. 驗證三欄登入、登出、題庫、家長頁、活動新增與保存、不同實例共用登入狀態及重啟後資料存在。
8. 更新對外網址；確認私有 GitHub 存取及部署流程可用，再停止 Pages 發布並把 repository 改為 private。

**免費準備不等於已上線。** 在正式服務完成驗收之前，GitHub Pages 仍只是登入介面。本階段不改變 repository 可見性。
