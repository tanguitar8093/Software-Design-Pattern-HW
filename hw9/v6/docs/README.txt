v6 測資定義
===========

測資檔：../input.json，沿用 v4 的格式與數值。
每個情境的 data 是題目資料，algorithm 是該情境的執行參數。

scheduling.data：
  machineCount：2 台機器。
  workerCount：4 名工人。
  jobs：A 每件 2 小時、100 件；B 每件 4 小時、200 件；C 每件 6 小時、300 件。
  引入時依 quantity 展開成 600 筆 {product, duration}，
  再傳入圖中的 jobs 屬性；quantity 是輸入格式，不新增為個體屬性。
  machine、worker 與 start、end 由後續建立及評估個體時產生。

shopping.data：
  products：題目給定的 6 項商品，包含 id、price、weight、category。
  budget：700 元；capacity：15 公斤。
  preferences：A 為 0.8、B 為 0.6、C 為 0.2。
  此區欄位對應圖中的 products、budget、capacity、preferences。

兩個情境的 algorithm：
  populationSize：100；maximumIterations：100。
  crossoverRate：0.8；mutationRate：0.2；tournamentSize：3。
  這些是沿用 v4 的執行設定，不是題目指定的固定數值。

未展開內容與缺漏：
  圖中未定義 Product、ProductionJob 的欄位，以上資料結構沿用既有版本。
  題目未提供金額成本公式、既有購物清單與商品相關性的計算規則，測資不補造。
  題目中的推薦清單是結果示例，不作為輸入或固定預期答案。
  此步只定義輸入；載入、展開與工廠串接尚待後續實作。
