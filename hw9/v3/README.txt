v3：依影片拆出抽象產品與具體產品
================================

執行（在專案根目錄）：
  python3 -m hw9.v3.main
  python3 hw9/v3/main.py --seed 42 --population-size 100 --iterations 100

測試：
  python3 -m unittest discover -s hw9/v3/test -t . -v

僅使用 Python 標準函式庫，需 Python 3.10 以上。
v3 為獨立版本，不匯入 v1 或 v2。原始設計對照圖：OOD.mmd。

影片角色與程式：
  Context          = genetic_algorithm.py / GeneticAlgorithm
  Factory          = factories.py / IndividualFactory
  ConcreteFactory  = SchedulingIndividualFactory、ShoppingIndividualFactory
  Product          = models.py / 抽象 Individual
  ConcreteProduct  = SchedulingIndividual、ShoppingIndividual
  anOperation      = initializePopulation
  factoryMethod    = createIndividual

責任與閱讀順序：
1. main.py 組裝唯讀問題資料、具體工廠與各個策略，同一個 Random 提供所有隨機行為。
2. factories.py 每次建立獨立具體產品，產品持有工廠的同一份問題資料。
3. genetic_algorithm.py 決定建立時機與數量；評估時只呼叫 individual.evaluateFitness()。
4. models.py 的具體產品實作 evaluateFitness、isFeasible、geneLimit、copy。
   SchedulingIndividual 計算負的最晚完工時間，ShoppingIndividual 計算喜好度與超限懲罰。
5. problems.py 僅提供情境資料、geneCount 與 geneLimit，不再負責評分。
6. selection.py、crossover.py、mutation.py 是可替換的策略，透過抽象產品工作。

生命週期：
- 工廠建立新個體；選擇、交配、變異透過多型 copy 取得獨立產品。
- SchedulingIndividual.copy 回傳 SchedulingIndividual；ShoppingIndividual.copy 回傳 ShoppingIndividual。
- 深複製染色體與 Gene，保留具體產品型別並共用唯讀問題資料。
- 基因變動後適應度失效；演算法在下一次選擇或比較前重新評分。
- Individual 是抽象類別，不能直接建立。
- 新增整數位置編碼問題時，新增問題類別、具體個體與具體工廠，在組裝端接上即可。

與 v2 共同的行為與假設：
- 兩個版本都注入 Selection、Crossover、Mutation，支援 2 × 3 × 2 種策略組合。
- 保底個體由 createFallbackIndividual 建立，不占初始種群名額。
  購物為全零數量、排程為全部工作分配至機器 0。
- 統一保留歷代最佳可行解；這會調整 v1 排程僅取最終代最佳的行為。
- 保留 v1 評分公式、整數位置編碼、每台機器固定一名工人的假設。
- 購物仍允許演化出超限個體，使用負分與可行性判斷處理，不默認修復。
- 同次求解不可混用不同問題與編碼的產品；目前策略只支援固定位置的整數編碼。
- 工廠輸入會被複製成唯讀問題資料；不同個體不共享可變基因。
- 相同種子與相同策略組裝下，v2 與 v3 應產生相同結果，差別在產品型別與評分責任。

擴充驗證：test/test_extension.py 以角色配點作為測試用新需求；
v2 新增問題與工廠兩類，v3 再新增具體個體，均沿用原演算法與策略。
