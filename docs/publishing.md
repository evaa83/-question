# 入口與發布

專案根目錄 `index.html` 是唯一登入入口。`web/app.html` 是登入後工作台；本機 Python 伺服器會依工作階段提供正確畫面。不以改名後的靜態工作台作為公開入口。

`python3 -B scripts/build_pages.py` 僅複製三個前端檔案至 `dist/`，另加 `.nojekyll`。Pages 從 `gh-pages` 分支根目錄提供這份乾淨產物；不從 main 根目錄發布整份原始碼與開發文件。不再以 README 作為網站首頁。

產物為 `index.html`、`web/login.css`、`web/login.js`、`.nojekyll`。沒有題庫、工作台、研究文件、帳密、雜湊設定或資料庫。CSS、JavaScript、首頁連結與 API 探測都支援 `/-question/` 子路徑。

公開 Pages 目前只有登入介面。它會先以 GET 檢查同站登入服務；無服務時停用欄位及登入按鈕，不送出帳密，不將訪客導向自己的 localhost。前端沒有內建帳密或驗證雜湊。不能用 localStorage 標記取代伺服器驗證。

完整網站使用本機 Python API，帳號設定留在 `.local/auth.json`。下一階段若要在外網登入並使用題庫，需選定支援 Python 的主機、HTTPS、私密設定的部署方式與持久化資料庫，再部署完整服務。資料夾調整本身不會使 GitHub Pages 能執行 Python。

更新流程：測試 → 建立 `dist/` → 提交來源至 main → 僅將產物發布到 gh-pages → 等待 Pages build → 檢查公開網址。不要把 `.local/`、資料庫或桌面文件複製到發布分支。
