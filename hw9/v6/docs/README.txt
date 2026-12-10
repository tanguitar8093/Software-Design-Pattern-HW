v6 基因演算法套件
=================

執行（專案根目錄，Python 3.11 以上，僅使用標準函式庫）：
  python3 -m hw9.v6.main
  python3 hw9/v6/main.py

驗證（專案根目錄）：
  python3 -m unittest discover -s hw9/v6/test -t . -v
  涵蓋題目購物範例、完整生產需求、資源限制、策略組合及類別結構。

閱讀順序：
  ../input.json：題目資料與兩個情境各自的演算法參數。
  ../main.py：展開工作需求、組裝工廠與策略、顯示最佳個體。
  ../genetic_algorithm/genetic_algorithm.py：共用演化主流程。
  ../factories/：IndividualFactory 與兩個具體工廠。
  ../models/：Population、Individual、Chromosome、Gene 與兩個具體個體。
  ../strategies/：篩選、交配與變異策略。

類別職責：
  GeneticAlgorithm 透過建構子接收 IndividualFactory 與三個策略介面，
  負責決定建立個體的時機、數量及演化流程，不判斷情境名稱。
  IndividualFactory.createIndividual 由兩個具體工廠實作。
  Individual 的 evaluateFitness、isFeasible、copy 由兩個具體個體實作。
  Population 持有個體；Individual 持有染色體；Chromosome 持有基因。
  Gene.value 儲存答案的基本元素，商品與工作均使用字典資料。
  Product、ProductionJob 使用 TypedDict 宣告資料欄位與型別，
  執行時仍是字典，僅用於表達資料結構，不包含業務邏輯。
  數值欄位與適應度使用 Python float，亦可接收整數測資。

演化流程：
  初始化種群並評分 → 篩選 → 交配 → 變異 → 評分下一代。
  不可行子代以已選父代的副本替換，維持種群大小及可行性。
  達到迭代上限後，回傳最終種群中適應度最高的可行個體副本。
  交配、變異及選取結果均使用副本，避免修改子代時影響父代。
  不額外加入菁英保留；基因演算法不保證找到全域最佳解。

策略：
  Selection：TournamentSelection、RankSelection。
  Crossover：SinglePointCrossover、TwoPointCrossover、UniformCrossover。
  Mutation：InversionMutation，反轉一段連續基因的排列。
  預設使用錦標賽篩選、一點交配與反轉變異，可於組裝處替換策略。

生產排程：
  2 台機器、4 名工人；A 每件 2 小時、100 件；
  B 每件 4 小時、200 件；C 每件 6 小時、300 件，共 600 件工作。
  main.py 依 quantity 展開為逐件工作，再交給 ProductionSchedulingFactory。
  每個工作基因含 product、duration、machine、worker、start、end。
  評分時依基因順序安排工作，等機器與工人均空閒才開始，避免資源重疊。
  適應度為最晚完工時間的負值；全部工作總工時為 2800 小時。
  題目未提供金額成本公式，本實作以最短完工時間為最佳化目標。

購物推薦：
  6 項商品、預算 700 元、承重 15 公斤；類別喜好度 A/B/C 為 0.8/0.6/0.2。
  每個基因是一件商品，重複商品代表購買多件。
  工廠依剩餘預算與承重隨機選取商品，建立可行清單。
  可行性檢查商品目錄、預算與承重；適應度為每件商品的類別喜好度加總。
  題目範例清單的花費為 680 元、重量為 14 公斤、喜好分數為 2.4，
  該清單用於驗證評分與限制，不是演算法必須回傳的固定答案。
  題目未提供既有購物清單與商品相關性的計算規則，本實作不另訂公式。

執行參數（每個情境的 algorithm）：
  populationSize 100、maximumIterations 100、crossoverRate 0.8、
  mutationRate 0.2、tournamentSize 3。
  data 與 algorithm 分開設定，調整參數不需要修改演算法或個體類別。
