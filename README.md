# 問問

雙語提問網站，提供自我探索、工作合作、情緒敏捷力、家長 RECODE、學生探索及 Bars 信念提問。

## 網站入口

- `index.html`：登入頁，專案根目錄與對外網站的預設入口。
- `web/app.html`：登入後工作台，只由 Python 伺服器在驗證後提供。
- `web/login.css`、`web/login.js`：登入畫面樣式與互動。
- `web/app.js`、`web/style.css`：登入後工作台資源。

## 本機執行

首次設定登入資料：`python3 -B local_auth.py`。設定檔存於被 Git 忽略的 `.local/`，不會放入公開網站。

啟動：`python3 -B studio.py --demo --translate-all --themes --spoken`，或雙擊 `start.command`。

開啟 http://127.0.0.1:8765/ ，未登入會看到登入頁；登入後才提供題庫、家長專案與活動清單。

## 資料夾

| 路徑 | 用途 |
| --- | --- |
| `index.html` | 登入入口 |
| `web/` | 前端資源與受保護工作台 |
| `studio.py`、`local_auth.py` | Python API、登入與資料管理 |
| `*_content.py`、`catalog.py` 等 | 題庫與版本更新程式 |
| `assets/` | 題庫來源、編寫與研究紀錄 |
| `docs/`、`spec/` | 開發說明與規格，不作網站首頁 |
| `tests/` | 使用虛構登入資料的測試 |
| `.local/` | 私密雜湊設定；Git 忽略 |
| `data/` | 本機資料庫與備份；Git 忽略資料庫 |
| `dist/` | 僅含登入入口的發布產物；由腳本生成 |

## GitHub Pages

公開入口：https://evaa83.github.io/-question/ 。執行 `python3 -B scripts/build_pages.py` 會產生只含登入頁、登入樣式及腳本的 `dist/`。發布至 `gh-pages` 分支，Pages 使用該分支根目錄。

Pages 不執行 Python，舊公開入口目前只能顯示登入頁，沒有驗證後端。正式網站已改部署至 Google Cloud：[開啟問問](https://wenwen-455767025864.asia-east1.run.app)。完成使用者登入驗收後，停用 Pages 並將 repository 改為 private。

說明：[本機登入](docs/local-login.md)、[網站發布](docs/publishing.md)、[原開發交接](docs/development-handoff.md)。

## 正式後端部署

`production.py`、Waitress 與 PostgreSQL 提供完整後端及共用登入狀態。獨立 Google Cloud 專案 `wenwen-studio-prod` 已開通試營運資源，網站部署於臺灣 Cloud Run，資料保存於 Cloud SQL，私密設定由 Secret Manager 提供。見 [部署計畫](deploy/README.md) 與 [後端部署說明](docs/backend-deployment.md)。
