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

Pages 不執行 Python，現階段公開入口可顯示登入頁，但正式登入服務尚未部署。登入頁會先確認服務可用性，沒有後端時停用登入欄位，不會送出帳密。完整登入與題庫請使用本機網址。正式對外登入需要部署 Python 後端至支援它的主機。

說明：[本機登入](docs/local-login.md)、[網站發布](docs/publishing.md)、[原開發交接](docs/development-handoff.md)。

## 完整後端部署準備

新增 `production.py` WSGI 入口、Waitress、PostgreSQL 相容層、共用登入狀態與 Dockerfile。問問獨立 Google Cloud 專案已建立但未連結帳務；依目前決策只做免費準備，尚未部署線上後端。見 [部署計畫](deploy/README.md) 與 [後端部署說明](docs/backend-deployment.md)。
