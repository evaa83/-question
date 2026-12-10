# 完整線上服務部署準備

使用者已於 2026-12-10 同意試營運費用。Google Cloud 專案 `wenwen-studio-prod` 已連結帳務，正在部署正式網站。進度與上線步驟見 [部署計畫](../deploy/README.md)。

## 執行需求

正式環境使用 Dockerfile 的 Python 3.12，安裝 `requirements.txt` 中的 Waitress 及 Psycopg。啟動指令為 `python -B production.py`，由平台 HTTPS 代理提供外網服務。同一服務提供登入頁、工作台及 API，不用跨網域 Cookie。

## 私密與服務設定

- `PUBLIC_ORIGIN`：正式 HTTPS 網址，只含協定與網域，不含路徑。
- `PUBLIC_ORIGIN_ALIASES`：明確列出的其他 HTTPS 網址，以逗號分隔；僅用於 Cloud Run 的兩種正式網域，不接受任意 Host。
- `DATABASE_URL`：PostgreSQL 連線字串，必須經 Secret Manager 提供，不能放到 repo、公開建置參數或日誌。Cloud Run 偵測到沒有此設定時拒絕退回 SQLite 暫存檔。
- `STUDIO_AUTH_FILE`：主機私密檔案的絕對路徑，格式採既有 `.local/auth.json` 的雜湊設定；以 Secret Manager 掛載。絕不複製進來源或 Docker image。
- `PORT`：平台指定 HTTP 埠，預設 8080。
- `STUDIO_DATA_DIR`：只供非 Cloud Run 的本機 WSGI 測試使用 SQLite；Cloud Run 一律須用 PostgreSQL。

執行身分僅需連接指定 Cloud SQL 及讀取指定秘密的權限，不授予整個專案 Owner。首次部署以低併發與最小實例數起步，再依實測調整。

## 資料與登入

題卡、修訂與活動資料由 PostgreSQL 保存。寫入及初始化使用資料庫交易與鎖，保留不可變活動快照。來源搬移工具只寫入空目標，保留所有既有 ID 與版本記錄，不強制覆蓋資料。

登入工作階段、CSRF token 與失敗計數在資料庫共用；隨機 session token 的明文只在 HttpOnly、Secure、SameSite=Strict Cookie 裡。不同實例可以驗證同一工作階段，登出會撤銷它。更換憑證設定後，新服務不接受舊設定建立的工作階段。重啟不刪除資料或持久化的有效工作階段。

Docker 以 UID 10001 非 root 執行；私密檔案需讓該使用者能讀取。`.gcloudignore`、`.dockerignore` 排除私密設定、環境檔、資料庫、Git 歷史與原始憑證文件。`/healthz` 不包含帳號或題庫資料。

## 免費本機驗證

一般測試：`python3 -B -m unittest discover -s tests -q`。

真實 PostgreSQL 測試需在支援 pgserver 套件的 Python 環境另安裝測試套件 pgserver 0.1.4，搭配 requirements.txt 的套件，再設定 `WENWEN_TEST_POSTGRES=1` 執行測試。測試會建立並關閉一次性的本機 PostgreSQL；僅使用虛構憑證及測試活動，不讀取真實登入文件或建立雲端資源。

## 官方資料

- [Waitress](https://docs.pylonsproject.org/projects/waitress/en/stable/runner.html)
- [Cloud Run 與 Cloud SQL](https://docs.cloud.google.com/sql/docs/postgres/connect-instance-cloud-run)
- [Cloud Run 私密設定](https://docs.cloud.google.com/run/docs/configuring/services/secrets)
- [Cloud Run 暫存檔限制](https://docs.cloud.google.com/run/docs/container-contract#file_system_access)
