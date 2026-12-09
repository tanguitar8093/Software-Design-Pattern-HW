# 優化前 FN2：直接持有商品與生產工作

本文件保留原圖中 Problem 繼承 GeneticAlgorithm 的結構，僅簡化候選解的資料表示；V5 程式則延續 V4 的獨立工廠結構。兩者皆由基因直接持有商品或生產工作，呼叫端直接讀取結果。原版 [優化前-FN.md](./優化前-FN.md) 保留。

依新版類別圖補齊屬性與操作。各類別的「屬性」與「FN」分開提供文字區塊，可直接複製到 UML 對應欄位；`+` 表示 public，`#` 表示 protected，`-` 表示 private。繼承的屬性不重複列出；無新增屬性的類別會明確註明。標示「抽象」的方法請在繪圖工具中設為抽象操作，子類別提供實作。

`ShoppingCartProblem` 與 `ProductionSchedulingProblem` 繼承 `GeneticAlgorithm`，共用演化流程，覆寫 `createIndividual()` 建立各自的個體。`Individual` 的兩個子類別負責情境評分、可行性與工作時間安排。

圖中 `GeneticAlgorithm` 的型別一併修正：`run` 回傳 `Individual`、`initializePopulation` 回傳 `Population`、`evaluatePopulation` 回傳 `void`，兩個機率使用 `float`。

屬性型別約定：`Product` 為含價格、重量與類別的商品資料；`ProductionJob` 為含產品與工時的單件需求資料；基因中的生產工作另直接包含機器、工人與起訖時間；`preferences` 的鍵為商品類別，值為喜好度。這些是資料型別名稱，可沿用現有資料結構。Problem 持有建立個體所需的資料；具體 Individual 也持有所需資料，供後續評分與變異使用。

`populationSize`、迭代上限與兩種機率由 `run` 參數提供；目前種群與代數為執行期間的區域變數，不另列為類別屬性。策略的切點、交換位置與亂數結果也在呼叫時產生，不保存為屬性。

## ⭐ Trigger 重點

以下標記用來指出既有 FN 的入口與呼叫責任，不新增方法或類別。

| FN | 方法 | 觸發責任 |
| --- | --- | --- |
| **FN-01** | `GeneticAlgorithm.run()` | 整體入口：掌握初始化、每代演化、停止判斷與取得結果。 |
| **FN-02** | `GeneticAlgorithm.initializePopulation()` | 建立觸發點：決定何時及呼叫幾次 createIndividual()。 |
| **FN-03** | `GeneticAlgorithm.evaluatePopulation()` | 評分觸發點：逐一呼叫個體 evaluateFitness()。 |
| **FN-04** | `GeneticAlgorithm.findBestIndividual()` | 結果觸發點：檢查可行性，選出最佳個體並呼叫 copy()。 |
| **FN-19** | `Selection.select()` | 篩選入口：派送至具體篩選策略，再複製入選父代。 |
| **FN-22** | `Crossover.crossover()` | 交配觸發點：掌握配對與機率，呼叫 exchangeIndices() 後交換基因。 |
| **FN-27** | `Mutation.mutate()` | 變異觸發點：掌握複製與機率，呼叫 mutateIndividual()。 |

建立個體這條線最重要：**FN-01 run → FN-02 initializePopulation → FN-06 createIndividual → FN-07／FN-08 具體實作**。其中 FN-02 掌握建立時機與數量，FN-06 是被觸發的抽象擴充點，FN-07／FN-08 決定建立內容。

同樣地，`exchangeIndices()` 與 `mutateIndividual()` 是被父類別流程觸發的擴充點；呼叫完成後，由 `run()` 接續檢查與評分，各策略不自行啟動下一個演化步驟。

## 各類別職責

| 類別 | 一句話職責 |
| --- | --- |
| `GeneticAlgorithm` | 掌握個體建立時機與數量，執行初始化、評分、篩選、交配與變異流程，回傳最終種群的最佳可行個體。 |
| `ShoppingCartProblem` | 提供購物情境資料並建立可行購物個體，沿用父類別的演化流程求解。 |
| `ProductionSchedulingProblem` | 提供生產需求與資源資料並建立排程個體，沿用父類別的演化流程求解。 |
| `Individual` | 表示具有染色體與適應度的候選解，定義評分、可行性檢查與複製的共同契約。 |
| `ShoppingCartIndividual` | 以實際商品清單表示購物候選解，負責預算與承重檢查及喜好度評分。 |
| `ProductionSchedulingIndividual` | 以生產工作清單表示排程候選解，負責需求與資源檢查、工作時間安排及完工時間評分。 |
| `Population` | 保存同一代的候選個體集合，供演算法與策略處理。 |
| `Chromosome` | 保存候選解的有序基因序列，並提供獨立複製能力。 |
| `Gene` | 保存組成候選解的單一基因值，其意義與型別由情境決定。 |
| `Selection` | 定義從已評分種群選出父代種群的共同契約。 |
| `TournamentSelection` | 透過隨機分組比較適應度，選出各組勝者作為父代。 |
| `RankSelection` | 依適應度排名分配抽選權重，選出父代種群。 |
| `Crossover` | 掌握父代複製、配對與交配機率，依具體策略指定的位置交換基因以建立子代。 |
| `SinglePointCrossover` | 選取一個切點，指定交換父母染色體後半段的基因位置。 |
| `TwoPointCrossover` | 選取兩個邊界，指定交換兩者之間的基因位置。 |
| `UniformCrossover` | 逐一以相同機率決定是否交換各位置的基因。 |
| `Mutation` | 掌握子代複製與變異機率，委派具體策略改變被選中個體的基因。 |
| `InversionMutation` | 隨機選取一段連續基因，反轉其排列順序。 |

## GeneticAlgorithm

屬性：

```text
- selection : Selection
- crossover : Crossover
- mutation : Mutation
```

FN：

```text
+ run(populationSize : int, maximumIterations : int, crossoverRate : float, mutationRate : float) : Individual
+ initializePopulation(size : int) : Population
+ evaluatePopulation(population : Population) : void
+ findBestIndividual(population : Population) : Individual
+ terminationCondition(iteration : int, maximumIterations : int) : bool
# createIndividual() : Individual
```

### FN-01 `GeneticAlgorithm.run(populationSize : int, maximumIterations : int, crossoverRate : float, mutationRate : float) : Individual` ⭐ Trigger 重點

- **主要行為**：驗證參數，建立初始種群並評分；每代依序篩選、交配、變異，將不可行子代替換為對應已選父代的副本，再評分並更新種群，最後回傳最後一代的最佳可行個體。
- **觸發時機**：呼叫端要求求解時。
- **被誰觸發**：排程或購物情境的應用程式。
- **協作對象**：具體 Problem、Population、Selection、Crossover、Mutation、Individual。
- **會觸發誰**：initializePopulation、evaluatePopulation、terminationCondition；各代呼叫 select、crossover、mutate、isFeasible，必要時呼叫父代 copy；結束後呼叫 findBestIndividual。種群至少 2 個，迭代上限為非負整數，機率介於 0 與 1；上限為 0 時直接評估初始種群。

### FN-02 `GeneticAlgorithm.initializePopulation(size : int) : Population` ⭐ Trigger 重點

- **主要行為**：建立指定數量的可行初始個體，包裝成 Population 回傳。
- **觸發時機**：演化開始前。
- **被誰觸發**：GeneticAlgorithm.run。
- **協作對象**：具體 Problem、Population、Individual。
- **會觸發誰**：重複呼叫 createIndividual 共 size 次，動態派送至具體 Problem 的實作。

### FN-03 `GeneticAlgorithm.evaluatePopulation(population : Population) : void` ⭐ Trigger 重點

- **主要行為**：按目前染色體重新計算每個個體的適應度，寫回各個體的 fitness，不沿用基因變更前的分數。
- **觸發時機**：初始種群建立後，以及每代基因操作與可行性處理完成後。
- **被誰觸發**：GeneticAlgorithm.run。
- **協作對象**：Population、Individual。
- **會觸發誰**：逐一呼叫 Individual.evaluateFitness。

### FN-04 `GeneticAlgorithm.findBestIndividual(population : Population) : Individual` ⭐ Trigger 重點

- **主要行為**：從已評分種群中篩出可行個體，回傳適應度最高者的獨立副本；沒有可行個體時回報錯誤。
- **觸發時機**：演化停止後。
- **被誰觸發**：GeneticAlgorithm.run。
- **協作對象**：Population、Individual、fitness。
- **會觸發誰**：逐一呼叫 isFeasible；對選出的個體呼叫 copy。結果不保證為全域最佳解。

### FN-05 `GeneticAlgorithm.terminationCondition(iteration : int, maximumIterations : int) : bool`

- **主要行為**：當已完成代數大於或等於迭代上限時回傳 true，否則回傳 false。
- **觸發時機**：每次準備進入下一代之前。
- **被誰觸發**：GeneticAlgorithm.run。
- **協作對象**：目前代數 iteration、迭代上限 maximumIterations。
- **會觸發誰**：無，回傳判斷結果。

### FN-06 `GeneticAlgorithm.createIndividual() : Individual`

- **主要行為**：宣告建立一個可行初始個體的抽象操作；具體 Problem 決定建立哪種個體及其資料內容。
- **觸發時機**：初始化需要新個體時。
- **被誰觸發**：GeneticAlgorithm.initializePopulation。
- **協作對象**：ShoppingCartProblem、ProductionSchedulingProblem。
- **會觸發誰**：動態派送至具體 Problem 的 createIndividual；抽象契約本身不額外執行一次。

## ShoppingCartProblem

屬性：

```text
- products : List<Product>
- budget : Number
- capacity : Number
- preferences : Map<string, float>
```

FN：

```text
# createIndividual() : ShoppingCartIndividual
```

### FN-07 `ShoppingCartProblem.createIndividual() : ShoppingCartIndividual`

- **主要行為**：從目前預算與承重可負擔的商品中隨機挑選，每挑選一件便建立一個直接持有該商品的基因，扣除花費與重量，直到沒有可加入的商品；相同商品可重複出現。
- **觸發時機**：建立購物初始種群時。
- **被誰觸發**：繼承的 initializePopulation，透過抽象 createIndividual 派送。
- **協作對象**：products、budget、capacity、preferences、Gene、Chromosome、ShoppingCartIndividual。
- **會觸發誰**：建立 Gene、Chromosome 與 ShoppingCartIndividual，提供後續評分所需資料；回傳初始個體。空購買清單可行。

## ProductionSchedulingProblem

屬性：

```text
- jobs : List<ProductionJob>
- machineCount : int
- workerCount : int
```

FN：

```text
# createIndividual() : ProductionSchedulingIndividual
```

### FN-08 `ProductionSchedulingProblem.createIndividual() : ProductionSchedulingIndividual`

- **主要行為**：依產品需求展開工作，每件工作隨機分配有效機器與工人，每個基因直接保存產品、工時、機器、工人與起訖時間；題目 A、B、C 共展開為 600 件工作。
- **觸發時機**：建立排程初始種群時。
- **被誰觸發**：繼承的 initializePopulation，透過抽象 createIndividual 派送。
- **協作對象**：jobs、machineCount、workerCount、Gene、Chromosome、ProductionSchedulingIndividual。
- **會觸發誰**：建立 Gene、Chromosome 與 ProductionSchedulingIndividual，提供工作與資源資料；呼叫個體 evaluateFitness 安排工作時間並評分，再回傳初始個體。

## Individual

屬性：

```text
- fitness : Number
- chromosome : Chromosome
```

FN：

```text
+ evaluateFitness() : Number
+ isFeasible() : bool
+ copy() : Individual
```

### FN-09 `Individual.evaluateFitness() : Number`

- **主要行為**：宣告依目前染色體評分的抽象操作，數值越大越好；不可行時回傳負無限大。
- **觸發時機**：種群需要評分時。
- **被誰觸發**：GeneticAlgorithm.evaluatePopulation。
- **協作對象**：Chromosome、具體情境資料。
- **會觸發誰**：依個體實際型別派送至 ShoppingCartIndividual.evaluateFitness 或 ProductionSchedulingIndividual.evaluateFitness；抽象契約不重複執行。

### FN-10 `Individual.isFeasible() : bool`

- **主要行為**：宣告檢查目前染色體是否符合情境限制的抽象操作，不修改基因。
- **觸發時機**：接受子代、選取最終結果與評分之前。
- **被誰觸發**：GeneticAlgorithm.run、findBestIndividual，以及具體個體的 evaluateFitness。
- **協作對象**：Chromosome、情境限制。
- **會觸發誰**：依個體實際型別派送至 ShoppingCartIndividual.isFeasible 或 ProductionSchedulingIndividual.isFeasible；抽象契約不重複執行。

### FN-11 `Individual.copy() : Individual`

- **主要行為**：宣告複製個體的抽象操作；保留具體型別、情境資料與分數，獨立複製可變染色體。不可行中間解也必須可複製。
- **觸發時機**：保留父代、篩選、交配、變異或回傳結果時。
- **被誰觸發**：GeneticAlgorithm.run、findBestIndividual、具體 Selection、Crossover.crossover、Mutation.mutate。
- **協作對象**：具體 Individual、Chromosome。
- **會觸發誰**：依個體實際型別派送至 ShoppingCartIndividual.copy 或 ProductionSchedulingIndividual.copy；抽象契約不重複執行。

## ShoppingCartIndividual

屬性：

```text
- products : List<Product>
- budget : Number
- capacity : Number
- preferences : Map<string, float>
```

FN：

```text
+ evaluateFitness() : Number
+ isFeasible() : bool
+ copy() : ShoppingCartIndividual
```

### FN-12 `ShoppingCartIndividual.evaluateFitness() : Number`

- **主要行為**：先檢查可行性；不可行時回傳負無限大；可行時逐件加總商品類別喜好度，重複商品逐件計分。
- **觸發時機**：初始種群及每代新種群需要評分時。
- **被誰觸發**：GeneticAlgorithm.evaluatePopulation，經 Individual 契約派送。
- **協作對象**：染色體、商品資料與類別喜好度。
- **會觸發誰**：isFeasible；回傳分數，由 evaluatePopulation 寫入 fitness。

### FN-13 `ShoppingCartIndividual.isFeasible() : bool`

- **主要行為**：檢查每個基因皆為候選商品資料，並確認逐件累計的總價不超過預算、總重量不超過承重；空清單可行。
- **觸發時機**：接受子代、選擇結果或評分前。
- **被誰觸發**：GeneticAlgorithm.run、findBestIndividual、本個體的 evaluateFitness。
- **協作對象**：染色體、商品價格與重量、budget、capacity。
- **會觸發誰**：無其他業務操作，回傳可行性。

### FN-14 `ShoppingCartIndividual.copy() : ShoppingCartIndividual`

- **主要行為**：建立同型別副本，保留情境資料與 fitness，獨立複製染色體；不因中間個體不可行而拒絕複製。
- **觸發時機**：篩選、交配、變異、保留父代或回傳最佳個體時。
- **被誰觸發**：GeneticAlgorithm.run、findBestIndividual、具體 Selection、Crossover.crossover、Mutation.mutate。
- **協作對象**：ShoppingCartIndividual、Chromosome、情境資料。
- **會觸發誰**：Chromosome.copy，回傳個體副本。

## ProductionSchedulingIndividual

屬性：

```text
- jobs : List<ProductionJob>
- machineCount : int
- workerCount : int
```

FN：

```text
+ evaluateFitness() : Number
+ isFeasible() : bool
+ copy() : ProductionSchedulingIndividual
```

### FN-15 `ProductionSchedulingIndividual.evaluateFitness() : Number`

- **主要行為**：先檢查可行性；不可行時回傳負無限大；可行時依工作清單順序直接安排起訖時間：開始時間取指定機器與工人空閒時間的最大值，結束時間加上工時，再更新兩者空閒時間；將時間寫入各工作，以最晚完工時間的負值評分。
- **觸發時機**：初始種群及每代新種群需要評分時。
- **被誰觸發**：GeneticAlgorithm.evaluatePopulation，經 Individual 契約派送。
- **協作對象**：染色體、工作、機器與工人資料。
- **會觸發誰**：isFeasible；直接更新工作時間並回傳分數，由 evaluatePopulation 寫入 fitness。

### FN-16 `ProductionSchedulingIndividual.isFeasible() : bool`

- **主要行為**：檢查各產品與工時的工作數量符合需求，且每件工作使用有效機器與工人；時間不重疊由 evaluateFitness 的資源安排方式保證。
- **觸發時機**：接受子代、選擇結果或評分前。
- **被誰觸發**：GeneticAlgorithm.run、findBestIndividual、本個體的 evaluateFitness。
- **協作對象**：染色體、jobs、machineCount、workerCount。
- **會觸發誰**：無其他業務操作，回傳可行性。

### FN-17 `ProductionSchedulingIndividual.copy() : ProductionSchedulingIndividual`

- **主要行為**：建立同型別副本，保留情境資料與 fitness，獨立複製染色體；不因中間個體不可行而拒絕複製。
- **觸發時機**：篩選、交配、變異、保留父代或回傳最佳個體時。
- **被誰觸發**：GeneticAlgorithm.run、findBestIndividual、具體 Selection、Crossover.crossover、Mutation.mutate。
- **協作對象**：ProductionSchedulingIndividual、Chromosome、情境資料。
- **會觸發誰**：Chromosome.copy，回傳個體副本。

## Population

屬性：

```text
- individuals : List<Individual>
```

FN：無新增方法。`individuals` 保存目前種群內的個體。

## Chromosome

屬性：

```text
- genes : List<Gene>
```

FN：

```text
+ copy() : Chromosome
```

### FN-18 `Chromosome.copy() : Chromosome`

- **主要行為**：建立新的基因清單，複製其中可變 Gene 及其值，避免副本變更影響來源。
- **觸發時機**：個體需要獨立染色體副本時。
- **被誰觸發**：ShoppingCartIndividual.copy、ProductionSchedulingIndividual.copy。
- **協作對象**：genes、Gene。
- **會觸發誰**：無其他業務操作，回傳獨立 Chromosome。

## Gene

屬性：

```text
- value : T
```

FN：無新增方法。`T` 表示依情境決定的基因值型別；購物值直接為商品資料，重複商品表示購買多件；排程值直接為含產品、工時、機器、工人與起訖時間的生產工作資料。

## Selection

屬性：無新增屬性。

FN：

```text
+ select(population : Population) : Population
```

### FN-19 `Selection.select(population : Population) : Population` ⭐ Trigger 重點

- **主要行為**：宣告選出與原種群相同數量父代副本的抽象操作；允許同一個體重複入選；空種群回報錯誤。
- **觸發時機**：每代交配之前。
- **被誰觸發**：GeneticAlgorithm.run。
- **協作對象**：已評分 Population、Individual.fitness。
- **會觸發誰**：派送至 TournamentSelection.select 或 RankSelection.select。

## TournamentSelection

屬性：

```text
- tournamentSize : int
```

FN：

```text
+ select(population : Population) : Population
```

### FN-20 `TournamentSelection.select(population : Population) : Population`

- **主要行為**：每次隨機抽取一組個體，選適應度最高者；組內不重複、組間可重複，直到父代數量等於原種群。tournamentSize 須為正數，實際抽取數不超過種群大小。
- **觸發時機**：篩選策略設定為錦標賽且需要父代時。
- **被誰觸發**：GeneticAlgorithm.run，經 Selection.select 派送。
- **協作對象**：Population、fitness、tournamentSize。
- **會觸發誰**：對入選個體呼叫 copy，組成新 Population 回傳。

## RankSelection

屬性：無新增屬性。

FN：

```text
+ select(population : Population) : Population
```

### FN-21 `RankSelection.select(population : Population) : Population`

- **主要行為**：依適應度由低至高排序，依序給予 1 至 N 的權重，有放回抽取 N 名父代；排名越好越容易入選。
- **觸發時機**：篩選策略設定為排名且需要父代時。
- **被誰觸發**：GeneticAlgorithm.run，經 Selection.select 派送。
- **協作對象**：Population、fitness、排名權重。
- **會觸發誰**：對入選個體呼叫 copy，組成新 Population 回傳。

## Crossover

屬性：無新增屬性。

FN：

```text
+ crossover(parents : Population, rate : float) : Population
# exchangeIndices(length : int) : List<int>
```

### FN-22 `Crossover.crossover(parents : Population, rate : float) : Population` ⭐ Trigger 重點

- **主要行為**：複製父代後隨機配對，每對依交配率決定是否交換基因；未交配者與奇數時最後一名保留副本，回傳相同數量子代。父母須屬於同一問題，清單長度可不同；交換範圍以較長者為準，交換位置僅一方有資料時將該基因移至另一方，兩者皆無資料則略過；較長清單少於兩個基因時略過。工作數量不符的子代由主流程保留父代。
- **觸發時機**：父代篩選完成後。
- **被誰觸發**：GeneticAlgorithm.run。
- **協作對象**：父代 Population、Individual、Chromosome、rate。
- **會觸發誰**：Individual.copy；機率判定成功時呼叫 exchangeIndices，依回傳位置交換兩個子代基因並使分數失效。

### FN-23 `Crossover.exchangeIndices(length : int) : List<int>`

- **主要行為**：宣告決定本次交配交換位置的抽象操作。
- **觸發時機**：配對符合交配條件且通過機率判定時。
- **被誰觸發**：Crossover.crossover。
- **協作對象**：染色體長度 length、具體交配策略。
- **會觸發誰**：派送至 SinglePointCrossover、TwoPointCrossover 或 UniformCrossover 的同名方法。

## SinglePointCrossover

屬性：無新增屬性。

FN：

```text
# exchangeIndices(length : int) : List<int>
```

### FN-24 `SinglePointCrossover.exchangeIndices(length : int) : List<int>`

- **主要行為**：隨機選一個內部切點，回傳切點至結尾的位置，供父類別交換後半段基因。
- **觸發時機**：使用本策略且交配機率判定成功時。
- **被誰觸發**：繼承的 Crossover.crossover。
- **協作對象**：染色體長度 length。
- **會觸發誰**：無，回傳 List<int>；基因交換由父類別執行。

## TwoPointCrossover

屬性：無新增屬性。

FN：

```text
# exchangeIndices(length : int) : List<int>
```

### FN-25 `TwoPointCrossover.exchangeIndices(length : int) : List<int>`

- **主要行為**：隨機選兩個不同邊界，回傳兩者之間的位置；包含起點，不包含終點。
- **觸發時機**：使用本策略且交配機率判定成功時。
- **被誰觸發**：繼承的 Crossover.crossover。
- **協作對象**：染色體長度 length。
- **會觸發誰**：無，回傳 List<int>；基因交換由父類別執行。

## UniformCrossover

屬性：無新增屬性。

FN：

```text
# exchangeIndices(length : int) : List<int>
```

### FN-26 `UniformCrossover.exchangeIndices(length : int) : List<int>`

- **主要行為**：每個位置獨立以 50% 機率決定是否交換，回傳被選中的位置。
- **觸發時機**：使用本策略且交配機率判定成功時。
- **被誰觸發**：繼承的 Crossover.crossover。
- **協作對象**：染色體長度 length。
- **會觸發誰**：無，回傳 List<int>；基因交換由父類別執行。

## Mutation

屬性：無新增屬性。

FN：

```text
+ mutate(offspring : Population, rate : float) : Population
# mutateIndividual(individual : Individual) : void
```

### FN-27 `Mutation.mutate(offspring : Population, rate : float) : Population` ⭐ Trigger 重點

- **主要行為**：先複製子代，每個個體依 rate 決定是否接受一次變異；空染色體略過。變異後使適應度失效，回傳相同數量的新個體。
- **觸發時機**：交配完成後。
- **被誰觸發**：GeneticAlgorithm.run。
- **協作對象**：子代 Population、Individual、rate。
- **會觸發誰**：Individual.copy；對選中個體呼叫 mutateIndividual。回傳後由 run 檢查可行性並重新評分。

### FN-28 `Mutation.mutateIndividual(individual : Individual) : void`

- **主要行為**：宣告對單一副本執行基因變異的抽象操作。
- **觸發時機**：個體被選中變異且染色體不為空時。
- **被誰觸發**：Mutation.mutate。
- **協作對象**：Individual、Chromosome。
- **會觸發誰**：派送至 InversionMutation.mutateIndividual。

## InversionMutation

屬性：無新增屬性。

FN：

```text
# mutateIndividual(individual : Individual) : void
```

### FN-29 `InversionMutation.mutateIndividual(individual : Individual) : void`

- **主要行為**：隨機選取連續區間，將區間內基因順序反轉。反轉會改變商品或工作的排列順序，整體限制仍須檢查。
- **觸發時機**：使用反轉策略，個體被選中變異時。
- **被誰觸發**：繼承的 Mutation.mutate。
- **協作對象**：Individual、Chromosome、區間邊界。
- **會觸發誰**：無其他業務操作；後續由 GeneticAlgorithm.run 檢查可行性，不可行時保留已選父代副本。
