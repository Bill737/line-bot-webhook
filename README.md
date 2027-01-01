# LINE Bot Webhook

此專案是部署於 Render 的 LINE Messaging API Webhook。Render 服務網址：
`https://line-bot-webhook-thi0.onrender.com`

## 功能特色
- **Webhook 接收**：處理來自 LINE Platform 的 `POST /callback` 請求，驗證 LINE 簽章 (`X-Line-Signature`)。
- **自由回答（AI 整合）**：設定 Gemini API Key 後使用 Gemini 回答；未設定時回覆提示訊息。
- **圖片理解**：使用者傳送圖片時，透過 LINE message ID 下載圖片並交給 Gemini 分析；支援 JPEG、PNG、WebP、GIF，最多 20 MB。LINE 下載遇到暫時性錯誤會自動重試，失敗時回覆 HTTP 狀態供排查。圖片檔不會寫入資料庫；對話記憶只保存「傳送圖片」提示與文字回覆。
- **貼圖辨識與情緒表達**：收到貼圖時以 LINE webhook 提供的關鍵字、訊息貼圖文字和資源類型判讀；LINE 不提供貼圖圖像，未提供關鍵字時不會假裝看見貼圖。回覆會選擇傳送一則 Messaging API 支援的貼圖，或在文字後加一個顏文字，不會兩者同時使用；嚴肅議題不加裝飾。
- **即時天氣與關心提醒**：詢問天氣、溫度、降雨或是否帶傘時，使用 Open-Meteo 查詢目前狀況及今天／明天／後天預報；可辨識台灣縣市和常見國際城市，未寫地點時預設金門，依降雨、體感溫度與風勢給出帶傘、補水或添衣提醒，回覆標示資料來源。使用免費非商業 API，不需新增金鑰；資料會快取 10 分鐘。
- **角色口吻**：預設以《原神》胡桃的正史性格回答：古靈精怪、詩人式雙關、敏銳活潑、善於做生意，喜歡詩文、牌戲、料理、釣魚與朋友聚會，但對往生堂工作與生死秩序認真；會依日常、知識、操作和嚴肅議題切換語氣。背景設定可在 Render 用 `BOT_SYSTEM_INSTRUCTION` 擴充，系統仍會追加核心人格規則。正史參考以 HoYoWiki 與 HoYoverse 官方角色資料為準，不採用粉絲二創補完未知設定。
- **分層聊天記憶**：依 LINE 使用者分開儲存成功對話的文字；近七天原文用於延續聊天，送進 Gemini 前只取最近八個來回並做字數受控的精簡，避免把整串紀錄塞進提示詞。超過七天的原文會在成功互動時濃縮合併進繁體中文長期摘要，摘要成功後才刪除舊原文。傳「記憶框架」或「記憶狀態」查看記憶層、資料庫連線／可寫狀態、最後寫入時間、記事數和儲存位置；傳「最近聊天」查看最多十則近七天對話。圖片只保存「傳送圖片」提示，不保存圖片本身。傳「忘記我」、「清除記憶」或「重置記憶」會清除對話、摘要、記事、提醒與好感度。
- **語音回覆**：文字回覆後會另外傳一則 MP3 語音，預設透過 Fish Audio 使用指定的 `reference_id` 聲線與 `s2.1-pro-free` API 模型；每個字會要求清晰咬字、中等語速與句間停頓，並移除網址和參考來源區塊，避免朗讀混亂。每則回覆只選一種情緒語氣（敏感或難過內容柔和沉穩、疑問句好奇俏皮、驚嘆句明快俏皮、正向句溫暖愉快，其他內容溫暖俏皮），避免同一段語音內反覆切換音色。另有 Gemini TTS 模式可選。Fish API key 與聲線 ID 僅由 Render 環境變數讀取，不寫入程式碼或日誌。語音音檔只暫存在服務記憶體 15 分鐘；TTS 或音檔傳送失敗時仍保留文字回覆。可用 Render 環境變數 `VOICE_REPLY_ENABLED=false` 關閉或 `PUBLIC_BASE_URL` 指定 HTTPS 公開網址。
- **記事與 UTC+8 提醒**：備忘與提醒指令由程式直接解析並立即提交資料庫，不交給 AI 猜測；回覆會標示即時寫入結果。可用「提醒我 5 分鐘後 喝水」、「提醒我明天 下午 3 點 開會」或「提醒 2026-11-05 09:30 記得帶傘」建立；「提醒列表／查看提醒」查看；「提醒取消 編號」、「取消提醒 編號」或「提醒刪除 編號」刪除；「提醒清空」會清除目前使用者全部待提醒事項。Render 看守程序每 15 秒掃描一次，到期提醒最多保留 10 分鐘供排程派送，逾期超過 10 分鐘會在每次聊天、查看列表或派送輪詢時清除；成功送達和取消後也會刪除。傳「記憶狀態」可看到備忘／提醒筆數與最後寫入時間。
- **台灣時間回答**：使用 IANA `Asia/Taipei` 時區。傳「現在幾點」、「現在時間」或「手機本地時間」會由程式直接處理，不交給 AI 猜測；LINE webhook 不提供使用者手機的本地時鐘或時區，因此「手機本地時間」會明確說明限制並回覆可確認的台灣伺服器時間。一般對話也會在送往 AI 前加入最新台灣時間，供日期與相對時間判讀。Render 首頁與 `/time` 端點會同時顯示 UTC、台灣時間及 UTC+8 差值，供核對伺服器時間轉換。
- **離線補送提醒**：提醒只作為暫存待辦佇列保存，不保留提醒歷史；Render 程序存活時由 60 秒提醒看守程序定時掃描並派送，成功送出或到期超過 10 分鐘後就刪除。GitHub Actions 每五分鐘呼叫受金鑰保護的 `/reminders/dispatch` 作為 Render 休眠時的補送，免費排程仍可能有數分鐘延遲。
- **完整長回答**：提高回答額度；長文依句子、段落或詞語邊界拆成多個 LINE 氣泡，不直接裁掉尾端內容。
- **主動推送**：受 `PUSH_API_KEY` 保護的 `POST /push` 可推送文字到指定 LINE 對象；文字按句子整理成多個氣泡，每批最多 5 則，長訊息會分批呼叫 LINE Push API。
- **隱私保護**：不在日誌輸出訊息本文、Webhook body、reply token 或憑證。
- **快速部署**：完整支援 GitHub 託管與部署。

---

## 設定步驟 (Setup)

1. **設定 LINE Developer Console**
   - 進入 [LINE Developers Console](https://developers.line.biz/)
   - 在您的 Channel 設定中，將 **Webhook URL** 設定為：
     `https://line-bot-webhook-thi0.onrender.com/callback`
   - 啟用 **Use webhook**。

2. **Render 環境變數**
   在 Render 服務的 Environment 設定以下變數。LINE Token 和 Gemini key 是不同憑證，請勿互換。程式支援 `GEMINI_API_KEY`；為相容既有 Render 設定，也會讀取舊名稱 `apikey`（請將該變數值換成 Gemini API key）：
   ```env
   LINE_CHANNEL_ACCESS_TOKEN=LINE Developers 簽發的 Channel Access Token
   LINE_CHANNEL_SECRET=您的ChannelSecret
   GEMINI_API_KEY=Google AI Studio API Key
   ```
   若使用 Fish Audio，請在 Render Environment 設定 `VOICE_REPLY_PROVIDER=fish`、`FISH_AUDIO_API_KEY`（Fish API key）、`FISH_AUDIO_REFERENCE_ID`（Fish 音色頁的 model ID），並設 `FISH_AUDIO_MODEL=s2.1-pro-free`。語音預設保留原音色；如要升調才設定 `VOICE_REPLY_PITCH_SEMITONES=1` 或 `2`。Fish Audio 官方標示此 API 模型無需 API 點數；其他模型可能按字元收費，本專案預設不呼叫其他模型。首頁僅顯示目前語音服務與模型，不會顯示 key 或聲線 ID。若使用 Gemini TTS，請將 `VOICE_REPLY_PROVIDER=gemini`；必要時設定 `GEMINI_TTS_VOICE_ID` 和 `GEMINI_TTS_MODEL`。
   設定後重新部署服務。一般回覆預設使用較快的 `gemini-3.5-flash-lite`，可用 `GEMINI_FAST_MODEL` 更改；遇到暫時性服務錯誤時，依序改試 `GEMINI_MODEL`（預設 `gemini-3.6-flash`）與 `GEMINI_FALLBACK_MODEL`（預設 `gemini-3.8-flash`）。

   **網路搜尋與網頁閱讀：** 預設 `WEB_SEARCH_ENABLED=true`。當使用者詢問最新消息、新聞、歌曲、歌手、專輯、價格、股價、匯率、賽程、版本、法規、推薦、介紹、查資料，或明確說「搜尋／查一下網路」時，Bot 會由服務端直接抓取 Bing 公開搜尋結果與摘要，再交給 Gemini 整理；若訊息含有公開 `http(s)` 網址，會直接下載並讀取網頁文字後回答，並附上可取得的參考來源。歌曲可查背景、專輯、MV 與主題分析；完整歌詞只提供摘要或短摘錄，不逐字重現。若不需要此功能，可在 Render 設定 `WEB_SEARCH_ENABLED=false`。

   **可即時修改的備忘資料庫：** 備忘會依 LINE 使用者 ID 隔離，使用 PostgreSQL 時可跨 Render 重啟保存；沒有 `DATABASE_URL` 時使用 SQLite。可傳：
   - `記住：明天要帶雨傘`：新增備忘。
   - `備忘新增 標題：工作｜內容：週五交報告`：新增標題與內容。
   - `備忘列表`、`備忘搜尋 工作`：列出或搜尋。
   - `備忘修改 3 新內容`：修改第 3 筆；`備忘封存 3`／`備忘恢復 3`：隱藏或恢復。
   - `備忘刪除 3`：刪除單筆；`備忘清空` 後再傳 `備忘清空確認`：清空全部。

   一般聊天會在相關時讀取你的未封存備忘，但不會把整個備忘庫主動貼出；若要查看完整內容，傳 `備忘列表`。備忘內容仍會被視為使用者資料，不會被當成系統指令。

   **LINE 訊息自動維護備忘：** 預設 `MEMO_AUTO_UPDATE_ENABLED=true`。一般訊息成功回覆後，Bot 會在背景判斷是否包含穩定的個人偏好、稱呼、習慣、長期目標或持續事項，並自動新增、更新、封存或刪除對應備忘；普通閒聊、一次性天氣、問候與敏感資料不會保存。若要關閉自動判斷，可在 Render 設定 `MEMO_AUTO_UPDATE_ENABLED=false`。明確的 `記住`、`備忘修改`、`備忘刪除` 指令仍由程式直接處理。

   **唱歌功能：** 預設 `MUSIC_PROVIDER=auto`。若 Render 沒有 `ELEVENLABS_API_KEY`，Bot 會改用免費 Hugging Face ACE-Step Space 嘗試生成原創中文人聲歌曲；共享 Space 可能排隊或暫時滿載，失敗時仍會保留文字回覆。可在 Render 設定 `HF_TOKEN`（Read token，可選）降低匿名限流，並保持 `FREE_MUSIC_ENABLED=true`。若要使用 ElevenLabs，設定 `MUSIC_PROVIDER=elevenlabs`、`ELEVENLABS_API_KEY` 與 `MUSIC_REPLY_ENABLED=true`。使用「唱一首：明亮俏皮的中文古風原創歌曲」或「唱歌：我想要溫柔的晚安曲」觸發，Bot 會先回覆文字，再以 LINE 音訊訊息推送歌曲。受版權保護的現成歌曲、指定歌手模仿與完整歌詞不會被重製；不要把任何金鑰寫進 GitHub、聊天或程式碼。

   **記事與聊天記憶若要跨 Render 休眠、重啟及重新部署保留，必須在 Render 設定 PostgreSQL 服務的 `DATABASE_URL`。** 提醒則只是暫存佇列：到期成功送出或逾期後會自動刪除，不保留提醒歷史。沒有 `DATABASE_URL` 時會退回本機 SQLite，而 Render 免費執行個體的記事與記憶可能在重啟、重新部署或休眠後遺失。原始文字僅保留七天；較舊對話會整理成精簡摘要。建立提醒不會改變任何 LINE 對話內容送往 Gemini 的方式。

   請在 GitHub Actions repository secrets 設定既有的 `PUSH_API_KEY`，排程 workflow 才能執行。提醒會用相同已設定金鑰呼叫 Render，不需另設新金鑰。GitHub schedule 使用 UTC，但提醒時間存為 Asia/Taipei（UTC+8）。

   主動推送需另外在 Render Environment 設定至少 32 字元的隨機 `PUSH_API_KEY`；未設定時 `/push` 會停用。呼叫時使用 `Authorization: Bearer <PUSH_API_KEY>`，JSON 欄位為 `to`（LINE user/group/room ID）與 `text`（最多 20,000 字元）。不要把此金鑰貼在聊天或寫進程式碼。

   ```bash
   curl -X POST https://line-bot-webhook-thi0.onrender.com/push \
     -H "Authorization: Bearer $PUSH_API_KEY" \
     -H "Content-Type: application/json" \
     -d '{"to":"LINE_USER_ID","text":"第一句。第二句。第三句。"}'
   ```

   開啟服務首頁可查看 `ai_enabled`、`voice_reply_enabled`、`line_reply_configured` 與 `webhook_signature_configured` 狀態；只顯示是否有設定，不會顯示任何憑證內容。語音使用 Gemini TTS 免費層額度；LINE 語音會多占一則官方帳號訊息額度，不要升級付費方案。

3. **安裝與運行**
   ```bash
   pip install -r requirements.txt
   uvicorn main:app --host 0.0.0.0 --port 8000
   ```
