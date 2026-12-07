v2：共用 Individual 的工廠與策略設計
===================================

執行（在專案根目錄）：
  python3 -m hw9.v2.main
  python3 hw9/v2/main.py --seed 42 --population-size 100 --iterations 100

測試：
  python3 -m unittest discover -s hw9/v2/test -t . -v

僅使用 Python 標準函式庫，需 Python 3.10 以上。
每個版本可獨立閱讀及執行，v2 不匯入 v1 或 v3。

閱讀順序：
  OOD.mmd              核心協作圖。
  main.py              排程與購物資料、依賴組裝、結果展示。
  genetic_algorithm.py 共用演化流程；只呼叫抽象介面，沒有問題字串或策略代碼。
  factories.py         兩個具體工廠，都回傳同一個 Individual 類別。
  problems.py          問題資料、基因範圍、適應度與可行性判斷。
  models.py            Gene、Chromosome、Individual、Population。
  selection.py         TournamentSelection、RankSelection。
  crossover.py         SinglePointCrossover、TwoPointCrossover、UniformCrossover。
  mutation.py          RandomReplacement、InversionMutation。
  test/                工廠獨立性、策略、編碼、評分、保底與生命週期測試。

設計重點：
- GeneticAlgorithm.initializePopulation 每個名額各呼叫一次 createIndividual。
- 工廠決定如何初始化，演算法決定建立的時機與數量。
- OptimizationProblem.evaluateFitness(individual) 與 isFeasible(individual)
  負責解讀共用產品；Individual 本身只持有資料及提供深複製。
- 演算法與工廠持有同一個問題實例，以避免評估與初始化用到不同設定。
- 每個個體的可變染色體與基因互相獨立；問題設定是唯讀快照。
- RandomReplacement 透過傳入的 problem.geneLimit 取得指定位置範圍。
- main 將同一個 Random 傳給工廠與所有策略，相同種子可重現。
- 新增整數位置編碼問題時，新增問題類別與對應工廠，在組裝端接上即可。

相較 v1 的明示調整：
- 工廠多提供 createFallbackIndividual，保底個體不占初始種群名額。
  購物保底是全零數量；排程保底是全部工作分配至機器 0。
- 兩種問題統一保留歷代最佳可行解。v1 排程原本只回傳最終代最佳；
  v1 推薦原本就有歷代最佳可行解與空購物清單保底。
- 問題資料及參數在入口驗證；畸形染色體回傳不可行與負無窮分數。
- 初始化與變異仍可能產生總價或重量超限的推薦個體，沿用 v1 懲罰公式，
  沒有額外加入修復演算法。

沿用 v1 的範圍：
- 排程基因值是機器索引，不是產品排列；每台機器固定一名工人。
- 排程最佳化目標為最晚完工時間，未定義生產成本公式。
- 購物基因值是對應商品的件數，分數為件數乘類別喜好度的總和。
- 每次求解使用同一問題與同一編碼，不可混用不同問題的個體。
- 基因是整數且各位置意義固定；排列編碼或連續值問題需另外設計操作策略。
- InversionMutation 是反轉一段基因的排列，不是二進位取反。

與 v3 的差異：
  v2：problem.evaluateFitness(individual)
  v3：individual.evaluateFitness()
  v2 的兩個工廠都回傳 Individual；v3 分別回傳 SchedulingIndividual、ShoppingIndividual。

擴充驗證：test/test_extension.py 以角色配點作為測試用新需求；
v2 新增問題與工廠兩類，v3 再新增具體個體，均沿用原演算法與策略。
