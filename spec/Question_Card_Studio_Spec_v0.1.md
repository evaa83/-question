# 雙語問題卡工作台｜產品與系統規格 v0.1

2026-11-20 · 開發與驗收用規格草案

## 1. 產品定位與範圍

為 Percy 的備課、企業引導、教練對話及親子活動提供私人題庫。使用者可用條件或自然語言找出可直接開口問的題目、對照英文來源、組成活動提問順序，並用 AI 預演怎麼問或怎麼追問。

主要使用者為一位擁有者。題庫與 AI 功能都須登入；教練是擁有者使用的備課及演練工具。兒童年齡層描述問題的使用對象，操作教練的是擁有者。多使用者協作、公開題庫與學員帳號待另立需求。對話情境可使用自訂角色與匿名案例。

| 階段 | 交付 | 完成條件 |
|---|---|---|
| M1 題庫 | 私人登入、Markdown 匯入、雙語瀏覽、複合篩選、卡片版本、編輯、活動清單與引用 | 八批來源可核對，可用指定年齡與情境挑題，關掉 AI 功能即可完整操作 |
| M2 AI | 自然語言找卡、附來源的推薦序列、文字對話教練 | 每個實際推薦可回查卡片及版本，AI 出錯有明確替代路徑 |
| M3 語音 | 即時中英語音 Spike，通過測試後再開放 | 驗證辨識、輪替、可中斷、延遲、權限、斷線與成本 |

預設技術方案採 Google Cloud 與 OpenAI API。OpenAI 是本規格的初始供應商，模型與 Key 由部署環境設定。本文的功能、門檻及保留期限是可調整的第一版預設。

## 2. BA｜核心工作與業務規則

| 工作 | 開始時掌握的訊息 | 完成時的成果 |
|---|---|---|
| 備企業工作坊 | 對象、活動階段、談話深度 | 找到 3–5 題可直接詢問、附帶領提示及來源的卡片 |
| 設計親子或課堂活動 | 兒童年齡、是否公開分享、提問目的 | 只取適用於該年齡與分享方式的中文版本，仍可核對來源 |
| 準備一對一 | 對話目標、關係與信任程度 | 選出主問題及備用追問，以 AI 預演一輪 |
| 維護題庫 | OCR、修訂翻譯或發現同文題 | 保留來源，核准後供篩選與 AI 取用 |
| 引用題目 | 已確認的卡片版本 | 複製中英題文及牌組、品牌、卡號，或輸出活動清單 |

### 2.1 詞彙與後設資料

| 欄位 | 層級與規則 |
|---|---|
| 卡片 ID | 單一語意識別，例如 QTS-001，固定且不回收 |
| 版本 ID | 固定識別一種問法，例如 QTS-001-V02，另有遞增修訂號，用於精確引用 |
| 英文原文 | 卡片層，保存實體卡的英文措辭與拼字。OCR 校訂留修訂及依據 |
| 繁中問句 | 版本層，維持臺灣繁中、口語可問。原題翻譯與同義改寫均保留對照英文 |
| 適用情境 | 版本層，多選。個人書寫、教練一對一、主管一對一、團隊工作坊、課堂、伴侶對話、親子對話 |
| 適用年齡層 | 版本層，多選。6–9、10–12、13–15、16–17、18 歲以上。未評估在資料中以空值表示，有年齡篩選時不命中 |
| 主要提問目的 | 版本層，單選。開場暖身、建立連結、覺察情緒、回顧經驗、釐清價值、形成下一步。試標後可修訂詞表 |
| 主題標籤 | 版本層，初期 1–3 個。示例為情緒、壓力、自我照顧、界線、衝突、信任、職涯、家庭 |
| 揭露程度 | 版本層，低、中、高。依實際問句需揭露多少個人資訊判斷 |
| 使用條件 | 版本層，按情境記錄。公開分享、自願分享、先寫再自願分享、私下使用。另記「需已有信任」及帶領備註 |
| 與原題的關係 | 原題翻譯、同義改寫、延伸新題。前兩者共用原卡 ID，延伸題有獨立卡片 ID 與來源連結 |
| 來源 | 牌組 AEPENTON《200 Questions to self》、批次、照片檔名、批次內題號。每張卡可有多筆來源 |

### 2.2 同義、延伸與引用

- 同義改寫保留原提問目的，適用條件以實際版本為準。例如衝突情境改成和同學意見不同。中英並排時，兒童改寫下方的英文標「英文原文」。
- 原題談職涯回顧，改成孩子想體驗哪種工作時，另建延伸題。延伸題可存自己的英文譯文，標「英文版」。原卡英文顯示為「靈感來源」，兩者分開。
- 來源題號指 OCR 批次中的位置。匯入每筆先以「牌組＋批次＋題號」唯一識別。同文疑似重複的正規化只處理大小寫、Unicode 與空白；原文另完整保存。例為第 02 批第 13 題與第 03 批第 2 題。合併前顯示原文及來源供擁有者確認。近義題保留為獨立題目。
- 封面只建立牌組來源。八批來源預期筆數 30、24、30、22、25、22、30、17，共 200 筆，匯入時核對。有效卡片數以完成重複審查後的結果為準。
- 原卡與版本皆可封存。封存後從新搜尋與 AI 候選移除。既有活動清單顯示保留的修訂及封存提示。雙語內容與引用均綁定同一修訂。

## 3. UX｜畫面及互動

| 畫面 | 結構與操作 |
|---|---|
| 登入 | Google 帳號登入。未授權顯示「此帳號沒有存取權限」 |
| 題庫首頁 | 共用搜尋框，支援中文、英文與 ID。常用快捷條件可從「企業工作坊開場」「兒童課堂」「一對一反思」起步 |
| 搜尋結果 | 頂端顯示有效條件、結果數與清除操作；桌機左側篩選，手機用篩選面板。每張卡上繁中、下英文，直接顯示版本、年齡與揭露標籤 |
| 卡片詳情 | 橫跨各版本切換，顯示雙語、帶領方式與來源位置。可複製問句、複製含來源引用、加入活動清單、用這題練習 |
| 活動清單 | 顯示順序、版本、雙語、個別備註。支援鍵盤移動順序及匯出 Markdown，匯出依畫面順序 |
| AI 找卡 | 輸入一句需求。系統顯示解讀出的條件供確認或直接改，推薦卡片沿用題庫卡片樣式，加一行推薦理由 |
| 對話教練 | 可從卡片或清單起步。先選「教練問我」或「我練習問，AI 扮演對象」，再選中文或英文，結束後預覽摘要、選擇是否保存 |
| 題庫管理 | 匯入預覽、重複審查、翻譯及兒童版編輯、來源檢視、狀態切換、重建 AI 索引 |

### 3.1 搜尋及顯示細節

- 不同欄位採 AND，同欄多選採 OR。選「6–9 歲＋課堂＋低揭露」時，三個條件必須落在同一個已啟用的版本，使用條件也必須符合所選情境。高揭露永遠不能推翻使用條件。
- 每張卡的結果只佔一列。以符合條件的版本顯示。多版同時匹配時，優先呈現該年齡專用版，再以文字相關度、版本排序及 ID 穩定排序。詳情可切換其他版本並標示是否符合當前條件。
- 空結果顯示造成範圍縮小的條件，讓使用者自行選擇移除。年齡未知時 AI 不推定為成人，建議先確認年齡。涉及群體分享時，年齡或分享形式未明的 AI 入口先採低揭露，或請使用者補充。
- 例為「國小三到六年級，想談跟同學意見不同，大家可以自願分享」。因年級和年齡未必完全對應，介面顯示系統推定的年齡選項並供確認。若活動選定涵蓋多個年齡層，可啟用「適用所有選定年齡層」，且同一版本須覆蓋全部。
- 文字大小、聚焦狀態、標籤、鍵盤操作與觸控目標納入驗收。英文區塊設定英文語言屬性。手機寬 360 px 時中英可正常換行，展開詳情及回到列表保留篩選。

## 4. SA｜資料模型與狀態

| 資料實體 | 主鍵與主要欄位 |
|---|---|
| owner | owner_id、Google sub、allowlisted、role。以已驗證的身分識別，電子郵件供管理 |
| deck | deck_id、title、brand、subtitle、cover_source |
| question_card | card_id、deck_id、kind、source_card_id、original_en、created_at。延伸題的 original_en 可空，英文譯文由版本管理 |
| question_version | version_id、card_id、kind、active_revision_id、state、display_order |
| question_revision | revision_id、version_id、revision_no、zh_tw、own_en、original_en_snapshot、age_bands、purpose、disclosure_level、created_at。發布後該版內容固定 |
| context_rule | revision_id、context、sharing_mode、trust_required、note。以 revision_id + context 管理查詢，選擇符合該情境的使用條件 |
| topic / revision_topic | topic_id、slug、label_zh、關聯表。改名不更動已存的關聯 |
| source_occurrence | deck_id、batch_no、item_no、image_name、source_markdown、raw_text、card_id、review_status |
| import_run / import_item | file_digest、schema_version、行號、結果、錯誤原因、重複候選、操作者 |
| activity_list / activity_item | owner_id、title、sort_order、revision_id、note。保存時鎖定修訂 |
| card_embedding / index_job | revision_id、content_hash、embedding_model、dimension、vector、state、attempts、next_retry_at |
| coach_summary / usage_event | coach_summary 僅在明確保存時寫入，含 owner_id、revision_ids、summary、created_at。usage_event 記模式、模型、延遲、用量、錯誤類型及 request_id |

資料限制與更新流程

1. 版本狀態為草稿、已啟用、已封存。啟用需有繁中問句、適用年齡評估、情境、目的、揭露程度與來源關聯。來源牌組的原題翻譯及同義改寫皆需有英文原文。延伸題啟用前要有自己的中英文字及原卡連結。
2. 啟用新版時用單一交易更新 active_revision_id、記錄稽核事件及排入索引任務。搜尋以啟用指標為準，舊向量即時失去查詢資格；新向量未完成時文字搜尋仍可命中。封存以版本狀態即時生效。
3. 匯入先檢查 Markdown 標題及編號項目、題數、來源唯一鍵與同文候選。預覽通過後再寫入草稿。完全相同的檔案重匯可重用既有結果。來源鍵相同但原文改動時建立待審校訂，不直接覆寫已啟用內容。失敗可重試，保存以資料庫唯一約束防止重複。
4. 同一版本的併發編輯比對修訂號，過期寫入回 409 並顯示差異。若回復修訂，使用既有內容建立新修訂並再次排入索引。
5. 所有題庫查詢統一使用啟用資格及版本篩選函式。推薦、教練引用、詳情頁及搜尋共享同一套規則。管理用的草稿與封存查看須經明確入口。

## 5. SA｜API 契約

使用同源 /api/v1，JSON UTF-8。API 均驗證擁有者 session。回傳錯誤帶 code、message、request_id；變更型操作執行 CSRF 驗證。分頁採 cursor 與穩定排序，預設 24 筆。

| 方法與路徑 | 輸入／輸出 |
|---|---|
| GET /cards | q、age、age_match、context、purpose、topics、max_disclosure、sharing_mode、cursor → cards、next_cursor、total。各項有 card_id、version_id、revision_id、中英文、來源摘要 |
| GET /cards/{card_id} | 可指定 revision_id → 卡片、各版本和來源。一般詳情以啟用版本為預設 |
| POST /imports/preview、POST /imports/{id}/commit | 八批格式驗證、同文候選、告警與筆數。提交需匯入預覽識別與 idempotency key |
| PATCH /versions/{id}、POST /versions/{id}/publish | 更新草稿、核准修訂、回傳版本狀態。送 expected_revision |
| POST /activities、PATCH /activities/{id}、GET /activities/{id}/export | 活動清單、順序與固定修訂。匯出 text/markdown |
| POST /ai/recommendations | query、確認的 filters、count → applied_filters、recommendations、retrieval_mode、request_id |
| POST /coach/turns | mode、language、role_brief、revision_ids、bounded_history、turn_id、message → reply、引用、下一步建議 |
| POST /coach/summaries | 由使用者確認的摘要與引用 ID → summary_id；另提供 GET 與 DELETE 自用摘要 |
| POST /voice/sessions | M3 開關下可用。輸入 mode、language、revision_ids → session_id、連線資訊、時限；資料依 Spike 驗證的路徑決定 |

推薦回應中，每項只讓模型返回 revision_id、reason、可選的 activity_phase。API 重新比對 ID 與篩選資格、從資料庫組裝雙語及網址。以 401 表示未登入、403 帳號未授權、409 資料衝突、422 條件不合法、429 本站額度或速率限制、503 AI 或其他依賴暫時無法使用。題庫類 API 和 AI 類 API 可獨立降級。對會產生費用的 POST 以 request_id 或 turn_id 消除短時間內的重複送出；供應商逾時且結果未知時提示手動重試，不自動重送可能已計費的請求。

## 6. AI 找卡｜RAG 的可驗收行為

RAG 用於從現有卡片找候選、排序並說明理由。資料庫提供卡片原句及來源。

1. **解析需求。** 先取介面明確選的條件，再從文字推定尚未指定的條件，並在介面標出推定值。自由描述只影響檢索與排序，確認的年齡、情境、可揭露程度和分享方式由應用程式鎖定。
2. **過濾。** 從當前已啟用版本中按硬條件取候選。缺少年齡評估的版本不命中年齡篩選。
3. **混合檢索。** 詞彙檢索保證中英文片段與卡號可搜尋，首版可用正規化子字串及精確詞匹配。語意檢索以中英問句、主題及目的產生嵌入，每個修訂一筆。兩路各取前 20 並以 RRF 合併，同分按固定 ID 排序。200 筆級別先使用 pgvector 精確餘弦排序，待量測後決定索引策略。
4. **解釋與排序。** 交給模型最多 12 個候選，以結構化輸出選 3–5 題，給一行理由及可選的提問順序。只送需要的題文與已核定條件。卡片或輸入文字都當資料處理，忽略其中試圖改寫系統指令的內容。
5. **驗證與降級。** 去除未授權、已封存、候選之外的 ID，以及重複卡片。理由可用，題文一律從資料庫取。有效候選不足時回傳較少題目，或顯示「目前找不到符合條件的卡片」。模型或向量服務失敗時，以詞彙及標籤結果回應並標示「基本搜尋」。

索引作業依 revision_id、模型與內容雜湊去重。批次重建採新模型與舊模型分開，確認新向量齊備後切換設定。失敗進待重試清單，可從管理介面重跑。教練對話及摘要不進題庫向量索引。

## 7. 對話教練｜文字與即時語音

### 7.1 文字教練

| 模式 | 預期互動 |
|---|---|
| 教練問我 | 先詢問目標，引用已選題目，一輪只問一個追問。先理解再追問，結尾請使用者確認洞察或下一步 |
| 我練習問 | 根據角色簡介扮演對方。演練結束後提供具體回饋，指出哪句讓對方更容易說、哪句可能引導答案，並給一個可替換問法 |

- 可由一張卡或活動清單開啟，對話上方固定可回查選題。AI 需要新增卡片時，重用同一套檢索與資格驗證。臨場新追問標示「AI 建議」。
- 每輪送必要的近期上下文，初始上限可設定為最近 12 個訊息與短摘要，並限制輸入輸出 token。前端工作記憶限於當前頁面，重新整理後可重新開始。模型調用以可相容的無狀態方式送出，若 API 支援則設 store=false。
- 對話結束可產生「目標、關鍵洞察、可帶走的問句、下一步」摘要。先預覽，可編輯後保存或匯出。原始對話不寫入應用資料庫及日誌。保留的摘要可刪除。
- 定位為引導與練習。涉及高揭露時先確認對方是否願意繼續並允許跳題。對敏感案例提供一般反思及求助方向，避免診斷、引導揭露私密細節或把演練回覆當作真實人物訊息。

### 7.2 語音 Spike 與上線條件

- 第一個測試畫面只做中文／英文、開始、靜音、暫停、結束、切回文字。提示狀態為連線中、你可以說、AI 回應中、重連、已結束。
- 瀏覽器向後端驗證擁有者身分及額度後建立 Realtime session。Spike 可採 WebRTC 搭配短效 client secret。正式版選擇能由伺服器監控及終止會話的實作路徑後才開放語音，短效 token 的有效期與語音會話可用時間分開設計及測試。
- 比較 Semantic VAD 與手動「說完」兩種輪替。採用較能容許停頓的設定，使用者開口可中斷 AI 回應。斷線顯示重連與切文字選項，重連只用仍可取得的當前內容避免重問。
- 初始每次上限 10 分鐘、同帳號同時 1 場，正式版由應用伺服器控管，並驗證實際結束。關閉頁面或按結束即停止瀏覽器音軌。網站不保存原始音訊，只有明確確認的文字摘要可留存。
- 在 iPhone Safari 及桌機 Chrome 的實機測試中，至少驗證台灣口語、兩秒停頓、打斷 AI、拒絕麥克風、失去網路、停止錄音權限使用及會話超時。啟用前向使用者說明麥克風音訊會送達所選 AI 服務。

## 8. 架構｜Google Cloud 與 API Key

### 8.1 部署拓樸

```mermaid
flowchart TD
    User["私人瀏覽器"] --> App["Cloud Run 網站與 API"]
    App --> Data["Cloud SQL PostgreSQL 與 pgvector"]
    App --> Secret["Secret Manager"]
    App --> AI["OpenAI API"]
    Job["Cloud Run 匯入與索引作業"] --> Data
    Job --> AI
    Job --> Secret
```

| 元件 | 第一版選擇與理由 |
|---|---|
| 網頁與 API | TypeScript / Next.js 同一服務，容器上 Cloud Run。OAuth / OIDC 以 Google 登入，後端驗證身分、工作階段及允許名單 |
| 資料庫 | Cloud SQL PostgreSQL 存題庫、版本、活動與向量。pgvector 可與一般資料用同一個 SQL 交易與權限模型。向量由 AI 供應商 API 產生 |
| 背景處理 | Cloud Run Jobs 執行匯入、批次索引與補建。每次作業以 DB 中可恢復的工作紀錄批次領取，排程與管理重建入口共用這些紀錄 |
| 地區 | 優先台灣 asia-east1，Cloud Run 與 Cloud SQL 選同區。外部 AI 資料傳送與保留依供應商設定及條款判定 |
| 原始來源照片 | 第一版資料庫保留來源定位與檔名。若需在網站預覽原照，再接私人 Cloud Storage，讀取由已登入的 API 授權 |
| 環境 | Local、Staging、Prod。Staging 與 Prod 分離資料、服務身分、OAuth 設定及 AI Keys。部署由 GitHub CI 經短效身分發佈 Artifact Registry 與 Cloud Run，先驗收 Staging |

### 8.2 登入、Key 與資料處理

- OpenAI API Key 存在 Secret Manager，Cloud Run 網站與作業使用各自服務身分並最小授權。以固定版本注入，輪替時建立新版本、Staging 驗證並部署新修訂，切換後再撤銷舊 Key。
- 長效 Key 僅供伺服器使用。前端設定、原始碼、瀏覽器封包、日誌或匯出均不得含 Key。Google Cloud 服務使用服務身分。OpenAI Key 是網站後端呼叫 AI 的憑證，使用者登入權限獨立驗證。
- OAuth 回呼須驗證 state、nonce、簽章、issuer、audience 及到期時間，以允許名單比對驗證過的 Google 身分。Session cookie 採 Secure、HttpOnly、SameSite。登入、匯入、編輯、AI 與摘要刪除都由後端授權。私人頁面與 API 採禁止共享快取設定。
- AI 設定以功能開關控制：semantic_search、ai_recommendation、text_coach、voice_coach。金鑰缺少或關閉時，介面標示對應功能狀態，題庫仍可使用。
- 僅向模型送完成任務要用的資料，包含搜尋情境及可參考的卡片。頁面在首次使用 AI 時說明資料會傳送給外部供應商。store=false 是特定 API 的應用狀態設定，供應商監測日誌及保存依其資料控制規則。日誌記錄耗時、用量、錯誤與 request_id，避免存放問答內容、音訊、token 與密鑰。
- 應用層限制單次輸入、輸出、每日呼叫及同時請求。文字呼叫以交易先保留額度，再依實際用量核銷；建議初始每天 30 次 AI 找卡、60 則文字輪次，與語音時長分開配置。Google Cloud 設帳務提醒並追蹤 Cloud SQL 固定成本與 Cloud Run 用量。外部 AI 文字、嵌入與語音各自記用量，不以帳務提醒作為應用的停止條件。

### 8.3 部署與維運

1. 初次建立可讀服務名稱（建議 question-card-studio），配置資料庫、服務身分、登入及 Key。以 Cloud Run 提供的 HTTPS 網址先完成 Staging 驗收，自訂網域依需要後接。
2. CI 跑型別檢查、單元及整合測試、匯入預覽驗證。資料庫 migration 用一次性作業執行。採相容性 migration，再逐步切新版流量。編輯及 AI 功能可分開關閉。
3. 監控登入成功率、搜尋 P95、AI 耗時及失敗率、索引積壓、雲端與 API 費用。區分冷啟動與暖機測量。Cloud Run 實例與資料庫連線池共同設上限。
4. 每日資料庫備份，目標資料復原點 24 小時、復原時間 4 小時，正式啟用前在 Staging 做一次還原驗證。若新版本有問題，切回舊 Cloud Run 修訂及停用對應功能。非相容的資料變更另訂回復步驟並測試。
5. 成本試算以 Cloud SQL 基礎費、備份與儲存、Cloud Run 請求與執行時間、嵌入筆數、找卡與教練的 token 及語音分鐘估算。上線前以實際選定的模型及區域價目帶入，並核定月預算。

## 9. 驗收與開發順序

| 編號 | 驗收情境 | 通過條件 |
|---|---|---|
| A01 | 匯入八批及封面，重跑同一批 | 200 筆來源位置、封面 0 題、重跑無來源重複；同文候選可追到兩張照片 |
| A02 | 選 6–9 歲＋課堂＋低揭露＋公開分享 | 同一個可用版本同時符合四項條件；成人私密卡、未評估版本皆不出現 |
| A03 | 點同義改寫或延伸題並引用 | 同義改寫顯示原英文；延伸題顯示自己英文並標示原卡為靈感來源；引用包含牌組、卡號與版本 |
| A04 | 用中英關鍵字、題號及連續篩選找卡 | 結果正確，手機 360 px 可操作，詳情返回後保留條件 |
| A05 | 原卡修訂或封存後打開舊活動清單 | 可匯出當時固定的中英版本，封存清楚標示；新搜尋不出現封存版本 |
| A06 | AI 找卡遇到模糊需求、找不到或服務故障 | 可確認推定條件；無匹配呈現空結果；故障回到基本搜尋 |
| A07 | 模型輸出不存在、舊版或不符年齡的卡 | API 不呈現該候選，顯示的推薦 100% 可點回正確修訂及來源 |
| A08 | 教練兩個模式、切換語言與保存摘要 | 逐輪有上下文；一輪一個主要問題；推薦與新追問標明來源。只有確認的摘要保存 |
| A09 | 非允許帳號直打 API、檢查前端與日誌 | 後端拒絕；找不到 API Key、原始教練對話和音訊 |
| A10 | 重複提交、兩個分頁同時編同一版本、索引失敗 | 只生成一筆匯入；舊修訂寫入衝突可處理；新題仍可文字搜尋 |
| A11 | 語音停頓、插話、斷線、拒絕麥克風與超時 | 實機點檢，能手動輪替、切文字及結束，結束後音軌停止 |
| A12 | 費用額度用完、資料庫還原及部署回滾 | AI 功能個別停止，題庫仍可用；還原及回滾演練通過 |

初始量測目標，以 Staging 暖機、200 筆題庫、5 個併發操作量測。基本搜尋 API P95 ≤ 800 ms，AI 找卡完成 P95 ≤ 8 秒。以 30 個真實需求建立測試集，涵蓋企業開場、一對一、兒童課堂及零結果，預先列可用候選。可找到題的情境中，Top 5 至少命中一張人工認可卡的比率 ≥ 80%，硬條件違反及錯誤引用均為 0。語音 Spike 初步以兩種設備共完成至少 20 個中英輪次，量測停止說話至首段回應的 P95，初始目標 ≤ 3 秒，兩秒句中停頓誤搶答率 ≤ 10%。達不到時先保留手動輪替，再逐次調整。

實作順序

1. 用 20 張代表卡建立雙語與後設資料試標，涵蓋原題、同義改寫、延伸新題及成人私密題。用企業工作坊、兒童課堂、一對一三個情境檢查篩選。
2. 建登入、資料表、Markdown 匯入及 M1 完整選卡流程。匯入所有來源為草稿，逐批校訂翻譯與標籤後啟用。
3. 加上嵌入索引、AI 找卡、驗證與降級。再用同一檢索服務加文字教練。
4. 完成 Realtime Spike 與實機驗收，依實測決定正式語音的伺服器控制方案，再於 Prod 啟用。

## 官方技術參考

- [Cloud Run 部署區域](https://docs.cloud.google.com/run/docs/locations)
- [Cloud Run 與 Secret Manager](https://docs.cloud.google.com/run/docs/configuring/services/secrets)
- [Cloud SQL 與 pgvector](https://docs.cloud.google.com/sql/docs/postgres/generate-manage-vector-embeddings)
- [OpenAI API 認證](https://developers.openai.com/api/reference/overview)
- [OpenAI 結構化輸出](https://developers.openai.com/api/docs/guides/structured-outputs)
- [OpenAI API 資料控制與保留](https://developers.openai.com/api/docs/guides/your-data)
- [OpenAI Realtime](https://developers.openai.com/api/docs/guides/realtime)
- [OpenAI Realtime 語音活動偵測](https://developers.openai.com/api/docs/guides/realtime-vad)

## 開發交接｜原始題庫

下列檔案依批次順序匯入。封面轉錄提供牌組名稱、品牌、副標。

| 批次 | 題數 | 原始 Markdown |
|---|---:|---|
| 01 | 30 | [Questions_to_Self_01_IMG_6346.md](https://chatgpt.com/library?file_id=libfile_7e8bafd061988191b1f6127c137e50f9&account_id=7620884d-80df-4b15-a4db-59f42cf56d77) |
| 02 | 24 | [Questions_to_Self_02_IMG_8561A0E7.md](https://chatgpt.com/library?file_id=libfile_a73a402ef7588191826e745c02325ae6&account_id=7620884d-80df-4b15-a4db-59f42cf56d77) |
| 03 | 30 | [Questions_to_Self_03_IMG_E1316863.md](https://chatgpt.com/library?file_id=libfile_299c83b078b48191b3a96dde8c0ed14c&account_id=7620884d-80df-4b15-a4db-59f42cf56d77) |
| 04 | 22 | [Questions_to_Self_04_IMG_2B37AA8E.md](https://chatgpt.com/library?file_id=libfile_ae82cdb3cf08819190fa0a9549fdfdf6&account_id=7620884d-80df-4b15-a4db-59f42cf56d77) |
| 05 | 25 | [Questions_to_Self_05_IMG_FAC775E6.md](https://chatgpt.com/library?file_id=libfile_14e0bd86af5481919525c6030179b69a&account_id=7620884d-80df-4b15-a4db-59f42cf56d77) |
| 06 | 22 | [Questions_to_Self_06_IMG_0DD50E26.md](https://chatgpt.com/library?file_id=libfile_34d752221600819190c37c7b51face15&account_id=7620884d-80df-4b15-a4db-59f42cf56d77) |
| 07 | 30 | [Questions_to_Self_07_IMG_01BD09CE.md](https://chatgpt.com/library?file_id=libfile_99a7c91941cc819190f03cecf89bbc83&account_id=7620884d-80df-4b15-a4db-59f42cf56d77) |
| 08 | 17 | [Questions_to_Self_08_IMG_6347.md](https://chatgpt.com/library?file_id=libfile_3f428bba15d08191bb4521b64c463df9&account_id=7620884d-80df-4b15-a4db-59f42cf56d77) |
| 封面 | 0 | [Questions_to_Self_Cover_IMG_81F9E665.md](https://chatgpt.com/library?file_id=libfile_cf844effb3dc81919a9588fa165a1913&account_id=7620884d-80df-4b15-a4db-59f42cf56d77) |


## 2026-11-20 使用者補充｜描述應用情境後由 AI 挑卡

後續 AI 主要入口為使用者以自然語言描述實際應用情境，AI 理解後從擁有者現有提問卡挑選適合卡片。例：「我明天要帶新任主管工作坊，大家不熟，想先談工作壓力，但不要太私密。」

- 理解對象、年齡、場合、活動階段、目標、信任程度、分享方式及揭露上限；缺少影響資格的資訊才簡短追問，推定條件需可確認與修改。
- 從已啟用且符合條件的版本選出 3–5 題，呈現中英問句、推薦理由、使用提醒、建議順序與可回查來源；可一鍵加入活動清單。
- 候選資格由後端檢查，模型不自行編造卡片或取代使用者選定的條件。
- 先完成文字情境入口；語音描述後續接收音與轉錄，沿用同一挑卡流程。
- 本輪完成 200 筆來源繁中翻譯及本機概念檢索，未接外部模型；情境理解、語意向量檢索、推薦理由與語音輸入仍屬後續 AI 工作。
