# 問問 Google Cloud 上線計畫

目前階段：**正式服務已啟動，等待使用者登入驗收**。使用者已於 2026-12-10 同意建立付費資源，低流量粗估 US$10–25／月。帳單幣別為 TWD，設定每月 NT$1,000 預算通知（50%、90%、100%）；通知不是硬性停費上限。

使用獨立專案 `wenwen-studio-prod`（Wenwen Production），已連結帳務。所有資源設於臺灣 `asia-east1`。部署完成及驗收狀態另記於此文件。

部署前的程式準備：

- 正式啟動入口 `production.py`、Waitress 與 Dockerfile。
- `database.py`：本機可繼續使用 SQLite；正式服務使用 PostgreSQL。
- `persistent_auth.py`：跨實例共用工作階段及登入失敗限制，資料庫只存隨機 token 的雜湊。變更憑證設定後，新服務不接受舊設定的工作階段。
- `scripts/migrate_sqlite_to_postgres.py`：先做一致的來源快照，只允許寫入空目標，保留卡片、版本、修訂、活動及選用時的修訂 ID。拒絕覆蓋既有目標資料；不移轉登入工作階段。
- `.gcloudignore`、`.dockerignore`、`.gitignore`：排除本機憑證、資料庫及暫存檔。
- `tests/test_postgres.py`：使用一次性的本機 PostgreSQL 與虛構憑證驗證，不連雲端資料庫。

部署與驗收順序：

1. 使用者同意費用方案後，才連結帳務並確認預算通知。
2. 啟用 Cloud Run、Cloud SQL Admin、Secret Manager、Artifact Registry、Cloud Build 等 API；建立最小權限的執行身分。
3. 在同區域建立 PostgreSQL，設定備份與儲存限制；資料庫不對任意網路開放。
4. 將資料庫連線資訊與登入雜湊設定透過私密通道放進 Secret Manager；不進 Git、不進映像、不放命令列輸出。
5. 用一致快照搬移本機資料至空資料庫，核對來源與活動快照。
6. 建置映像，透過 Cloud Run 連接 Cloud SQL，掛載私密設定並設定正式 HTTPS origin。
7. 驗證三欄登入、登出、題庫、家長頁、活動新增與保存、不同實例共用登入狀態及重啟後資料存在。
8. 更新對外網址；確認私有 GitHub 存取及部署流程可用，再停止 Pages 發布並把 repository 改為 private。

**建立資源不等於已驗收。** 在正式服務完成驗收之前，GitHub Pages 仍只是登入介面。本階段不改變 repository 可見性。

## 正式環境（2026-12-10）

- 網站：[問問](https://wenwen-455767025864.asia-east1.run.app)。Cloud Run 控制台另有 `https://wenwen-gafkspgggq-de.a.run.app`；兩個網域採明確白名單。
- Cloud Run：`wenwen`，1 CPU／512 MiB、0–1 個實例、併發 8；公開 HTTP 入口由網站自己的三欄登入驗證保護，未登入不能讀題庫。
- PostgreSQL 16：`wenwen-db`，Enterprise `db-f1-micro`、10 GiB SSD、單區、關閉自動擴充儲存，保留 7 份每日備份，開啟刪除保護。未加入任何公開網路白名單，僅經 Cloud SQL connector／Auth Proxy 連接。
- runtime 身分 `wenwen-runtime` 僅有 Cloud SQL Client 及兩個指定 Secret 的讀取權限。
- `wenwen-auth:1` 保存既有登入雜湊設定；`wenwen-database:1` 保存連線資訊。秘密內容不進 Git、來源上傳或映像。
- 已搬移 389 張卡、591 個版本、1,115 筆修訂、200 筆來源、1 個活動與 3 個活動項目。版本數含草稿，啟用題卡數為 389。
- 本機 SQLite 原始資料保留；上線後的新修改以雲端 PostgreSQL 為準，不可再次覆蓋搬移。

後續發版可在有權限且已登入的 gcloud 環境執行 `sh deploy/deploy.sh`。它建置並部署程式，保留雲端資料及既有 Secret 版本。更換 Secret 時，先新增版本並驗證，再明確更新部署腳本內的版本號。

目前驗收：51 項本機／真實 PostgreSQL 測試通過；正式頁面登入按鈕可用。正式 HTTPS API 已驗證未登入保護、錯誤憑證拒絕、受控暫存工作階段的題庫讀取、搜尋、活動新增與選卡保存、登出與撤銷；測試工作階段及活動已清除。批次讀取後首次載入約 0.3 秒（單次實測，不含冷啟動）。這些檢查不代表已測試使用者的明文登入資料：最終仍需使用者以原有三欄憑證實際登入，此步通過之前不變更 GitHub 可見性或停用 Pages。
