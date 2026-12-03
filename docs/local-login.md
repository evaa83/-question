# 問問本機登入

登入需要帳號（username）、密碼（password）、登入碼（code）三欄全部相符。code 是固定的額外登入碼，不是一次性驗證碼或驗證器產生的第二因素。這一版是單一本機帳號；活動清單與題庫維持同一份資料。

首次設定或變更資料後，在專案資料夾執行：

```sh
python3 -B local_auth.py
```

程式會讀取桌面 `username.docx` 的三行，標籤分別為 username、password、code，以冒號分隔。原文件只讀取，不複製進專案，也不顯示內容。變更設定後須重新啟動服務；既有登入會失效。

本機設定位於 `.local/auth.json`，資料夾權限 700，檔案權限 600。三欄各自以隨機鹽與 PBKDF2-HMAC-SHA256（600,000 次）儲存雜湊。`.gitignore` 排除整個 `.local/`、`username.docx`（包含子資料夾）與 `*.credentials.json`，以及既有資料庫和備份。不要強制加入這些私密檔案。

雙擊 `start.command` 或執行原本的啟動指令即可。沒有有效設定時，服務拒絕啟動；不提供預設帳密或略過登入的參數。

登入後用 HttpOnly、SameSite=Strict Cookie 保存隨機工作階段；憑證不放在 localStorage。每個工作階段有獨立 CSRF token，八小時後到期。登出、重新登入替換舊工作階段、或服務重啟都會使原工作階段失效。登入失敗只回傳同一訊息，五次失敗後暫停嘗試一分鐘。登入及修改請求檢查 Origin；修改與登出另檢查 CSRF token。

未登入只能讀取登入畫面及樣式、登入腳本、登入狀態；題庫 API、管理 API、活動匯出、來源照片和主應用腳本均要求登入。私密設定沒有 HTTP 檔案路由。

服務仍僅綁定本機 `127.0.0.1`；此 HTTP 本機版本未設 Secure Cookie。若要部署到網際網路，需另做 HTTPS 與部署設定，不能直接公開這個開發伺服器。

實作參考：
- https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html
- https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html

測試全部使用虛構帳密，不讀取桌面文件或真實登入設定。
