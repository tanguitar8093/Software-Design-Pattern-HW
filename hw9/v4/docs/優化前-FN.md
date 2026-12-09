# V4 優化前：類別屬性與 FN

依新版類別圖補齊屬性與操作。各類別的「屬性」與「FN」分開提供文字區塊，可直接複製到 UML 對應欄位；`+` 表示 public，`#` 表示 protected，`-` 表示 private。繼承的屬性不重複列出；無新增屬性的類別會明確註明。標示「抽象」的方法請在繪圖工具中設為抽象操作，子類別提供實作。

`ShoppingCartProblem` 與 `ProductionSchedulingProblem` 繼承 `GeneticAlgorithm`，共用演化流程，覆寫 `createIndividual()` 建立各自的個體。`Individual` 的兩個子類別負責情境評分、可行性與解碼。

圖中 `GeneticAlgorithm` 的型別一併修正：`run` 回傳 `Individual`、`initializePopulation` 回傳 `Population`、`evaluatePopulation` 回傳 `void`，兩個機率使用 `float`。

屬性型別約定：`Product` 為含價格、重量與類別的商品資料；`ProductionJob` 為含產品與工時的單件工作資料；`preferences` 的鍵為商品類別，值為喜好度。這些是資料型別名稱，可沿用現有資料結構。Problem 持有建立個體所需的資料；具體 Individual 也持有所需資料，供後續評分、解碼與變異使用。

`populationSize`、迭代上限與兩種機率由 `run` 參數提供；目前種群與代數為執行期間的區域變數，不另列為類別屬性。策略的切點、交換位置與亂數結果也在呼叫時產生，不保存為屬性。

## 各類別職責

| 類別 | 一句話職責 |
| --- | --- |
| `GeneticAlgorithm` | 掌握個體建立時機與數量，執行初始化、評分、篩選、交配與變異流程，回傳最終種群的最佳可行個體。 |
| `ShoppingCartProblem` | 提供購物情境資料並建立可行購物個體，沿用父類別的演化流程求解。 |
| `ProductionSchedulingProblem` | 提供生產需求與資源資料並建立排程個體，沿用父類別的演化流程求解。 |
| `Individual` | 表示具有染色體與適應度的候選解，定義評分、可行性檢查、解碼與複製的共同契約。 |
| `ShoppingCartIndividual` | 以商品購買件數表示購物候選解，負責預算與承重檢查、喜好度評分及購物清單解碼。 |
| `ProductionSchedulingIndividual` | 以各工作的機器與工人分配表示排程候選解，負責資源編碼檢查、排程解碼與完工時間評分。 |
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

### FN-01 `GeneticAlgorithm.run(populationSize : int, maximumIterations : int, crossoverRate : float, mutationRate : float) : Individual`

- **主要行為**：驗證參數，建立初始種群並評分；每代依序篩選、交配、變異，將不可行子代替換為對應已選父代的副本，再評分並更新種群，最後回傳最後一代的最佳可行個體。
- **觸發時機**：呼叫端要求求解時。
- **被誰觸發**：排程或購物情境的應用程式。
- **協作對象**：具體 Problem、Population、Selection、Crossover、Mutation、Individual。
- **會觸發誰**：initializePopulation、evaluatePopulation、terminationCondition；各代呼叫 select、crossover、mutate、isFeasible，必要時呼叫父代 copy；結束後呼叫 findBestIndividual。種群至少 2 個，迭代上限為非負整數，機率介於 0 與 1；上限為 0 時直接評估初始種群。

### FN-02 `GeneticAlgorithm.initializePopulation(size : int) : Population`

- **主要行為**：建立指定數量的可行初始個體，包裝成 Population 回傳。
- **觸發時機**：演化開始前。
- **被誰觸發**：GeneticAlgorithm.run。
- **協作對象**：具體 Problem、Population、Individual。
- **會觸發誰**：重複呼叫 createIndividual 共 size 次，動態派送至具體 Problem 的實作。

### FN-03 `GeneticAlgorithm.evaluatePopulation(population : Population) : void`

- **主要行為**：按目前染色體重新計算每個個體的適應度，寫回各個體的 fitness，不沿用基因變更前的分數。
- **觸發時機**：初始種群建立後，以及每代基因操作與可行性處理完成後。
- **被誰觸發**：GeneticAlgorithm.run。
- **協作對象**：Population、Individual。
- **會觸發誰**：逐一呼叫 Individual.evaluateFitness。

### FN-04 `GeneticAlgorithm.findBestIndividual(population : Population) : Individual`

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

- **主要行為**：宣告建立一個可行初始個體的抽象操作；具體 Problem 決定建立哪種個體及如何編碼。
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

- **主要行為**：依商品順序建立件數基因；隨機決定件數時逐步扣除剩餘預算與承重，建立整份清單可行的購物個體。
- **觸發時機**：建立購物初始種群時。
- **被誰觸發**：繼承的 initializePopulation，透過抽象 createIndividual 派送。
- **協作對象**：products、budget、capacity、preferences、Gene、Chromosome、ShoppingCartIndividual。
- **會觸發誰**：建立 Gene、Chromosome 與 ShoppingCartIndividual，提供後續評分與解碼所需資料；回傳初始個體。空購買清單可行。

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

- **主要行為**：依產品需求展開工作，每件工作隨機分配有效機器與工人，組成排程染色體；題目 A、B、C 共展開為 600 件工作。
- **觸發時機**：建立排程初始種群時。
- **被誰觸發**：繼承的 initializePopulation，透過抽象 createIndividual 派送。
- **協作對象**：jobs、machineCount、workerCount、Gene、Chromosome、ProductionSchedulingIndividual。
- **會觸發誰**：建立 Gene、Chromosome 與 ProductionSchedulingIndividual，提供工作與資源資料；回傳初始個體。時間由 decode 安排。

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
+ decode() : List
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
- **觸發時機**：接受子代、選取最終結果、評分與解碼之前。
- **被誰觸發**：GeneticAlgorithm.run、findBestIndividual，以及具體個體的 evaluateFitness、decode。
- **協作對象**：Chromosome、情境限制。
- **會觸發誰**：依個體實際型別派送至 ShoppingCartIndividual.isFeasible 或 ProductionSchedulingIndividual.isFeasible；抽象契約不重複執行。

### FN-11 `Individual.decode() : List`

- **主要行為**：宣告將可行染色體轉為答案的抽象操作；不可行個體不得解碼為正式答案。
- **觸發時機**：呼叫端取得結果後，或排程個體計算適應度時。
- **被誰觸發**：應用程式、ProductionSchedulingIndividual.evaluateFitness。
- **協作對象**：Chromosome、情境資料。
- **會觸發誰**：依個體實際型別派送至 ShoppingCartIndividual.decode 或 ProductionSchedulingIndividual.decode；抽象契約不重複執行。

### FN-12 `Individual.copy() : Individual`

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
+ decode() : List<Product>
+ copy() : ShoppingCartIndividual
```

### FN-13 `ShoppingCartIndividual.evaluateFitness() : Number`

- **主要行為**：先檢查可行性；不可行時回傳負無限大；可行時將各商品購買件數乘其類別喜好度後加總。
- **觸發時機**：初始種群及每代新種群需要評分時。
- **被誰觸發**：GeneticAlgorithm.evaluatePopulation，經 Individual 契約派送。
- **協作對象**：染色體、商品資料與類別喜好度。
- **會觸發誰**：isFeasible；回傳分數，由 evaluatePopulation 寫入 fitness。

### FN-14 `ShoppingCartIndividual.isFeasible() : bool`

- **主要行為**：檢查基因數等於商品數、件數皆為非負整數，並確認總價不超過預算、總重量不超過承重。
- **觸發時機**：接受子代、選擇結果、評分或解碼前。
- **被誰觸發**：GeneticAlgorithm.run、findBestIndividual、本個體的 evaluateFitness 與 decode。
- **協作對象**：染色體、商品價格與重量、budget、capacity。
- **會觸發誰**：無其他業務操作，回傳可行性。

### FN-15 `ShoppingCartIndividual.decode() : List<Product>`

- **主要行為**：將購買件數展開為商品清單；購買兩件就產生兩筆商品。
- **觸發時機**：呼叫端將結果轉為答案時。
- **被誰觸發**：應用程式。
- **協作對象**：染色體、products。
- **會觸發誰**：isFeasible；不可行時回報錯誤，可行時回傳List<Product>。

### FN-16 `ShoppingCartIndividual.copy() : ShoppingCartIndividual`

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
+ decode() : List<ScheduledTask>
+ copy() : ProductionSchedulingIndividual
```

### FN-17 `ProductionSchedulingIndividual.evaluateFitness() : Number`

- **主要行為**：先檢查可行性；不可行時回傳負無限大；可行時以最晚完工時間的負值評分，完工越早分數越高。
- **觸發時機**：初始種群及每代新種群需要評分時。
- **被誰觸發**：GeneticAlgorithm.evaluatePopulation，經 Individual 契約派送。
- **協作對象**：染色體、工作、機器與工人資料。
- **會觸發誰**：isFeasible、decode；回傳分數，由 evaluatePopulation 寫入 fitness。

### FN-18 `ProductionSchedulingIndividual.isFeasible() : bool`

- **主要行為**：檢查基因數等於工作數，每個值皆由有效機器編號與工人編號組成；時間不重疊由 decode 的資源安排方式保證。
- **觸發時機**：接受子代、選擇結果、評分或解碼前。
- **被誰觸發**：GeneticAlgorithm.run、findBestIndividual、本個體的 evaluateFitness 與 decode。
- **協作對象**：染色體、jobs、machineCount、workerCount。
- **會觸發誰**：無其他業務操作，回傳可行性。

### FN-19 `ProductionSchedulingIndividual.decode() : List<ScheduledTask>`

- **主要行為**：依固定工作順序，開始時間取指定機器與工人空閒時間的最大值，結束時間加上產品工時，再更新兩種資源的空閒時間；回傳含產品、機器、工人與起訖時間的工作清單。
- **觸發時機**：呼叫端將結果轉為答案時，以及本個體評分時。
- **被誰觸發**：應用程式、本個體的 evaluateFitness。
- **協作對象**：染色體、jobs、機器與工人空閒時間。
- **會觸發誰**：isFeasible；不可行時回報錯誤，可行時回傳List<ScheduledTask>。

### FN-20 `ProductionSchedulingIndividual.copy() : ProductionSchedulingIndividual`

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

### FN-21 `Chromosome.copy() : Chromosome`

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

FN：無新增方法。`T` 表示依情境決定的基因值型別；購物值為非負整數件數，排程值為機器與工人編號組合。

## Selection

屬性：無新增屬性。

FN：

```text
+ select(population : Population) : Population
```

### FN-22 `Selection.select(population : Population) : Population`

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

### FN-23 `TournamentSelection.select(population : Population) : Population`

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

### FN-24 `RankSelection.select(population : Population) : Population`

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

### FN-25 `Crossover.crossover(parents : Population, rate : float) : Population`

- **主要行為**：複製父代後隨機配對，每對依交配率決定是否交換基因；未交配者與奇數時最後一名保留副本，回傳相同數量子代。父母須具有相同長度與相容位置意義；少於兩個基因時略過。
- **觸發時機**：父代篩選完成後。
- **被誰觸發**：GeneticAlgorithm.run。
- **協作對象**：父代 Population、Individual、Chromosome、rate。
- **會觸發誰**：Individual.copy；機率判定成功時呼叫 exchangeIndices，依回傳位置交換兩個子代基因並使分數失效。

### FN-26 `Crossover.exchangeIndices(length : int) : List<int>`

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

### FN-27 `SinglePointCrossover.exchangeIndices(length : int) : List<int>`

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

### FN-28 `TwoPointCrossover.exchangeIndices(length : int) : List<int>`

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

### FN-29 `UniformCrossover.exchangeIndices(length : int) : List<int>`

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

### FN-30 `Mutation.mutate(offspring : Population, rate : float) : Population`

- **主要行為**：先複製子代，每個個體依 rate 決定是否接受一次變異；空染色體略過。變異後使適應度失效，回傳相同數量的新個體。
- **觸發時機**：交配完成後。
- **被誰觸發**：GeneticAlgorithm.run。
- **協作對象**：子代 Population、Individual、rate。
- **會觸發誰**：Individual.copy；對選中個體呼叫 mutateIndividual。回傳後由 run 檢查可行性並重新評分。

### FN-31 `Mutation.mutateIndividual(individual : Individual) : void`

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

### FN-32 `InversionMutation.mutateIndividual(individual : Individual) : void`

- **主要行為**：隨機選取連續區間，將區間內基因順序反轉。基因位置具有情境意義，反轉結果可能不可行。
- **觸發時機**：使用反轉策略，個體被選中變異時。
- **被誰觸發**：繼承的 Mutation.mutate。
- **協作對象**：Individual、Chromosome、區間邊界。
- **會觸發誰**：無其他業務操作；後續由 GeneticAlgorithm.run 檢查可行性，不可行時保留已選父代副本。
