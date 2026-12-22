# StackChan K151 · TamaPoke Precious Edition 候選版
原版 Pikachu / 繁中韌體、既有工具及分割表不改。此目標單獨編譯 Precious v1.63-leva96，從家中草叢進入野外、角色卡檢查隊伍／盒子、向右滑進地圖挑戰道館。關都另有第四個初始夥伴皮卡丘。詳見 [Precious 英文圖解手冊](https://github.com/foulusama37/TamaPoke/blob/v1.63-leva96/docs/manual/README.md)。
## 橫式介面
視窗與實體面板一樣是 **320×240**，輸出起點 (0,0)，不再使用左右各 40 像素的留黑模式。遊戲畫面保持等比例；右側會按所在畫面提供地圖、角色、翻頁、招式等捷徑。點右欄是啟用對應遊戲操作；點左邊或滑動則操作遊戲場景。頂部／底部皆為直邊，背包、道具及戰鬥欄位不再以圓形邊緣截字。瀏覽器「100%」即 320×240，另提供 200% 或 300%；大字閱讀不影響遊戲內的操作。

## 卡片與存檔
免刷機試玩與完整對照見 [FEATURES.md](FEATURES.md)。

使用有備份的專用 FAT32 microSD（2 GB 或以上）。若有合法取得的 v1.63 素材，把素材目錄放在卡片根目錄。建立資料夾 pe 並在內放入空白文字檔 ENABLE.TXT：表示允許這個版本**僅在 /pe 下寫入遊戲進度**，不會轉移或覆寫舊存檔。多語、道館、對戰規則、挖礦、交易與遠征源自固定版本。原版圖像、音效、訓練家肖像等依各自授權，不作為本候選包下載內容；無素材時使用簡化圖。此版不自動下載素材，不把整張 SD 以 USB 磁碟輸出。備份或還原前先正常關機，整個 /pe 一起複製。
## 連線
不設定 Wi-Fi 可玩單機。雙機交換或對戰：兩台均進入隊伍頁的交換功能，選鄰近裝置，再選交易或單／雙打。遠端房間需要自有相容 TLS WebSocket 中繼，編譯前設定 K151_TLS_RELAY 為已部署的 DNS 主機名（443、公認 CA）；未設定則不連原作者伺服器。協議及自架範例見[同一標籤的 servidor](https://github.com/foulusama37/TamaPoke/tree/v1.63-leva96/servidor)。啟用房間與校時為自願；不需提供個人 Wi-Fi 密碼給開發者。
## 建置和驗收
使用本 repo boards/stackchan/versions.env 的工具與依賴，套用原有 M5GFX、開機追蹤 patch，另外準備 Precious 上游 tag v1.63-leva96 (9424e319a36f1b2130272e00dd653dc938b72804) 的乾淨 checkout。執行 bash tools/build_k151_precious.sh /path/to/Precious new-output。檢查 SHA256SUMS、BUILD.txt、檔案大小不超過既有 0x4f0000 分割。CI 只建立 app 候選，不附原廠資料、bootloader、分割表、或強刷工具。
**本新映像未獲硬體核准，不可直接刷。** 請勿使用上游 Waveshare 的 .bin、網頁刷機、OTA 或手動寫入位址；即使有舊版允許安裝的記錄也不適用。實機驗收需對此 exact commit/binary 作專案既有獨立安全審查，再由擁有者另外授權監督進行。開機→觸控選初始夥伴→三次點蛋→碰草叢→對戰→重開讀檔→雙機交換/對戰，均須獨立填寫實測結果，不以 CI 取代。

### 不另下載素材也能玩
沒有素材卡包時，皮卡丘、雷丘用這個專案既有並署名的動畫，其他寶可夢和特殊型態顯示這個移植版自行繪製的幾何小生物（不是官方圖鑑原畫）。有待機、走路、吃東西和出招等動作；圖鑑描述用編號、名稱與六種能力值代替原作圖鑑文案。選單保留原版已翻譯的繁中詞條與關都 151 個繁中名稱。在設定切換語言到 **TW**；本版新增、尚無繁中翻譯的內容會顯示英文。不影響上游九個原有語言。

### 建置前的測試
在 repo 根目錄執行：
1. `python3 boards/stackchan/precious/test_stage.py /path/to/Precious`：比對韌體來源版本、移植檔案和原廠分割配置。
2. `python3 boards/stackchan/precious/test_host.py /path/to/Precious`：在臨時資料夾開局、孵化、還原、載入戰鬥動畫和形態。完全不會碰實體 SD。
3. 完整交叉編譯還需既有的 U8g2 字型原始碼 checkout（`boards/stackchan/versions.env` 中的 `U8G2_FONT_COMMIT`）。設置 `U8G2_SOURCE_DIR` 指向該 checkout，或直接使用分支的「K151 Precious Edition」CI；CI 自行取得鎖定版本。
