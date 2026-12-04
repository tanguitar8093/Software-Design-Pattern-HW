# v1 基因演算法套件：OOA 改善與設計模式評估

建議以 **Template Method 固定演化流程、Strategy 分離各階段演算法、Factory Method 在生命週期需要新個體時建立正確的具體個體**。先分清楚「共同的演化規則」與「各問題自己的答案、基因、限制、評分」，才能落實題目要求的 OCP。

本文件是分析與設計建議；v1 程式未修改。

## 1. 依據與範圍

僅依據下列資料，未引用其他版本、既有 OOA／OOD 文件、網路文章或其他題目：

- [題目 readme2.md](readme2.md)：B 的領域知識、C 的套件需求、D 的非功能性需求、E／F 的測試情境。
- [附件影片](2-景點工廠方法生命週期約束.mp4)：以畫面、程式碼與可見字幕核對工廠方法的使用方式，非逐字音訊轉錄。片中實際示範聊天伺服器與 Tunnel。
- [v1/genetic_algorithm.py](v1/genetic_algorithm.py)、[v1/models.py](v1/models.py)、[v1/main.py](v1/main.py) 與 v1 測試：作為被分析的實作與既有行為證據。

題目中「實作套件與兩個情境」是作業要求，作為分析的驗收依據；本次使用者請求是 OOA 改善及模式評估，不據此另行開始實作。

影片可核對的關鍵位置：

| 時間 | 畫面／字幕內容 | 對本題的啟發 |
|---|---|---|
| 約 12:00–13:00 | Tunnel 的 `message()` 只能使用一次，每個 Client 需要建立對應實例；同時要求新增 Tunnel 實作不改 ChatServer | 找出必須建立新物件的時機，再讓具體建立方式可擴充 |
| 約 15:00–18:00 | `startServer()` 內呼叫 `createTunnel(client)`；建立點被抽成工廠方法 | 使用者提供具體型態，框架維持呼叫順序與建立時機 |
| 約 19:30–21:00 | 多個步驟透過繼承組合會造成組合爆炸；展示封裝變動、萃取共同行為、委派／組合 | 篩選、交配、變異應獨立組合 |
| 約 25:30–27:00 | 抽出 `TunnelFactory` 並注入使用它的情境 | 工廠也可採委派形式，避免把所有變動綁在同一繼承樹 |
| 約 29:00–30:30 | 區分單純依賴注入與因使用限制而必須在適當時機建立物件；提醒不該濫用工廠方法 | 不能只因為程式有 `new` 就套工廠；要說明生命週期上的必要性 |

本題沒有「個體只能使用一次」的規定。以下的個體建立時機與隔離需求，是由交配創造新個體、變異產生新答案，以及 v1 已採用複製保護父代推導，不把 Tunnel 的限制直接搬成新需求。

## 2. 從題目抽出的問題結構

### 2.1 穩定與變動必須分開

| 面向 | 題目中的穩定部分 | 題目允許／需要變動的部分 |
|---|---|---|
| 演化流程 | 初始化 → 篩選 → 交配 → 變異 → 更新種群 → 終止 → 取結果 | 各步驟的具體規則 |
| 候選答案 | 個體代表一個答案；一群個體組成種群 | 排程、推薦清單、整數、整數陣列、領域物件 |
| 答案結構 | 染色體是有順序的基因序列 | 基因的型態、長度、位置語意與合法值 |
| 品質比較 | 需要評估答案表現 | 目標函數、最大化／最小化、可行性與限制條件 |
| 產生答案 | 初始化與交配會需要新個體 | 新個體的具體類別、編碼與領域上下文 |
| 結束演化 | 每代後判斷是否結束，最後交付答案 | 最大迭代次數、其他終止條件 |

施力點是這些變動邊界，不是把現有 `if` 平均分配到更多檔案。

### 2.2 OOA 中需要存在的領域概念

| 概念 | 責任 | 不應混入的責任 |
|---|---|---|
| OptimizationProblem 最佳化問題 | 定義答案語意、目標、限制、基因生成規則 | 篩選父母、管理世代迴圈 |
| Population 種群 | 表達同一問題的一代候選個體，提供集合操作 | 商品價格、機器數等特定情境規則 |
| Individual 個體 | 表達一個候選答案，提供其評估與領域答案 | 管理整個演化流程 |
| Chromosome 染色體 | 表達有序基因、長度與基因存取／組合 | 根據問題字串決定基因代表什麼 |
| Gene 基因 | 表達組成答案的元素 | 一律假定為整數 |
| Evaluation 評估結果 | 區分答案是否可行及其品質 | 用未評估的負無限大兼任所有狀態 |
| Selection 篩選 | 根據已評估個體選出父母 | 解讀商品、排程或建立領域報表 |
| Crossover 交配 | 根據父母染色體產生後代染色體 | 決定後代具體個體類別 |
| Mutation 變異 | 依機率與變異規則產生變異染色體 | 將某情境的基因上限寫死 |

OOA 中的「最佳化問題」是一個領域角色；不表示實作必須新增一個同名類別。它的責任可由領域上下文與具體個體共同承擔，但應有明確且單一的規則來源。

### 2.3 兩個情境的答案語意

**生產排程：**答案應能表達每件工作使用哪台機器、哪名工人，以及開始／結束時間。每件工作必須完成；機器與工人各自在同一時段不能被重複占用。基因可選擇表達工作指派，也可用較精簡的編碼再解碼為完整排程；題目沒有指定編碼。

v1 的「每件工作基因只記機器編號，依工作清單順序解碼，每台機器固定一名工人」是一種可行的簡化編碼。它能滿足附件的 2 機器／4 工人情境，但把工人安排與工作順序排除在搜尋空間之外。OOA 應保留 Machine、Worker、Job、Assignment 與 Schedule，不把這項簡化當成通用框架限制。

**購物推薦：**答案是包含商品及數量的推薦清單；數量可重複，附件範例已有產品 1 × 2。必須符合預算與承重，並依類別喜好評估。v1 的每個位置對應一種商品、基因值代表數量，也是合理的編碼選擇。OOA 應表達 Product、RecommendationItem、RecommendationList、Budget、Capacity 與 CategoryPreference，而不是讓套件到處讀取商品字典。

領域關係圖另存為 [v1-OOA改善.mmd](v1-OOA改善.mmd)。該圖表達問題與答案的概念關係；工廠和策略的實作介面放在後面的模式設計，避免混淆 OOA 與 OOD。

## 3. v1 的 Problems：具體證據、影響與改善方向

行號以本次分析的 v1 為準。

| ID | Problem 與證據 | 為什麼是問題 | 改善施力點 |
|---|---|---|---|
| P1 | `GeneticAlgorithm.__init__()`，13–33 行，以 `problem` 字串混裝兩種情境的參數並限制只能有兩種問題 | 新增問題必改框架；還能出現排程物件帶著預算、推薦物件帶著機器數的無意義狀態 | 情境使用自己的領域上下文；核心依賴共同契約 |
| P2 | `_geneLimit()`、`initializePopulation()`、`evaluateFitness()`，37–68 行，依問題決定長度、合法值、評分 | 答案編碼與領域目標混入通用演算法，新增情境必修改多個階段 | 封裝基因生成及個體評估責任 |
| P3 | `selection()`、`crossover()`、`mutate()`，70–122 行，以整數方法代碼分派 | 新增策略要改方法本體，也要改 `run()` 的允許清單；呼叫端看不出 `1` 的意義 | 每階段以 Strategy 物件取代代碼 |
| P4 | `crossover()` 同時複製父母、洗牌、配對、判斷機率、選交換區間、交換基因、包裝種群 | 共同行為和交換規則黏在一起；新增交換規則容易重複整段流程 | 共用配對／機率流程；策略只負責染色體交配 |
| P5 | `mutate()` 同時複製、判斷機率、選變異方式、查領域上限、修改基因 | 變異算子與領域生成規則耦合；新增非整數基因時須修改核心 | 共用變異流程；算子與基因生成契約分離 |
| P6 | `Gene.value: int`；框架使用 `randint()` 產生所有基因 | 題目明示基因可為 Product、位元等型態，v1 僅支援整數編碼 | 染色體／個體具型別參數；框架不對基因值做整數運算 |
| P7 | 初始化直接 `Individual(Chromosome(...))`；`Individual.copy()` 23–27 行也直接建立基底 `Individual` 與 `Gene` | 新增具體個體／基因類別後，建立或複製會丟失其型態及上下文 | 建立新候選答案時呼叫工廠方法；複製需保留型態或改用不可變資料 |
| P8 | `run()`，150–172 行，特別辨識推薦，建立空清單並保留歷代最佳可行答案 | 主流程已知道推薦領域；排程回傳最終代最佳、推薦回傳歷代最佳，結果語意不一致 | 通用可行性契約；明確定義結果選取政策 |
| P9 | 推薦花費／重量在 `evaluateFitness()`、`_isFeasibleRecommendation()`、`describe()` 重複計算 | 領域規則散落，修改時容易不一致；框架也承擔解碼與限制計算 | 由領域答案／評估提供統一的摘要與可行性 |
| P10 | `describe()`，39–58 行，依 `algorithm.problem` 再解讀基因並存取演算法的領域欄位 | 呼叫端須知道核心內部資料配置；新增情境仍要修改中央分派 | 具體答案解碼成 Schedule 或 RecommendationList，由各情境呈現 |
| P11 | 染色體及基因公開可變；交配、變異的複製仍帶著父代 `fitness` | 變更後到重新評分前存在「新基因＋舊分數」的暫態；直接呼叫階段方法時尤其容易誤用 | 新染色體視為未評估；進入篩選／比較前必須完成評估 |
| P12 | 評分及 `describe()` 使用 `zip()`；缺少長度／位置語意檢查 | 外部傳入長度不符的染色體會被靜默截斷，可能將未涵蓋全部工作的答案視為已評分 | 建立與評估契約檢查染色體結構；策略維持長度與位置契約 |
| P13 | 排程要求 `workerCount >= machineCount` 且固定一機一工人；成本未計算；推薦採數量 × 喜好度 | 前者是比題目更強的資源配置假設；後兩者是未由題目完整定義的領域決策 | 假設留在情境層並明文記錄；不升格為核心限制 |

`run()` 確實會在每次變異後重新評分，因此 P11 不是指現有完整流程一直使用舊分數，而是階段介面沒有維護評估有效性的契約。

同樣地，問題不是所有 `if` 都應消失。機率判斷、邊界檢查、是否終止、是否違反限制，都有其領域意義。應移除的是「以問題名稱或策略代碼選擇具體實作」的中央分派。

附件中的產品名稱 A／B／C、商品 ID、價格與數量是情境資料，不因為它們以常數出現在 `main.py` 就違反 OCP。真正限制擴充的是核心依靠 `"schedule"`／`"recommendation"` 決定行為，以及靠 `"price"` 等字典鍵解讀領域資料。改成 enum 只能改善名稱，無法解除這項依賴。

## 4. Forces：設計需要同時滿足的拉力

Force 是必須兼顧的限制或需求。下面列出其拉扯關係，而不只重述「可維護性要好」。

| ID | Force | 拉扯／限制 | 對應問題 |
|---|---|---|---|
| F1 | 共用一份基因演算法，讓團隊少寫程式（C、D.1.1） | 各問題的答案型態與目標不同，不能靠複製整個演算法解決 | P1、P2、P4、P5 |
| F2 | 新問題不修改套件（D.1.2） | 核心不能預先知道未來的具體個體型態與領域資料 | P1、P2、P6、P7、P8、P10 |
| F3 | 篩選、交配、變異能各自客製化（B、C） | 多個變動軸若靠完整子類別組合，2 × 3 × 2 種策略就有 12 種組合，兩個情境再變成 24 種 | P3、P4、P5 |
| F4 | 框架要看得出演化領域知識（D.2） | 不能為了通用性將演化流程藏進沒有語意的 flag、代碼或任意 callback 陣列 | P3、P4、P5、P8 |
| F5 | 框架掌握建立候選答案的時機（B 的初始化與交配） | 具體答案由使用者定義，核心不能硬寫其建構式 | P7 |
| F6 | 子代與父代的狀態應隔離；評估必須對應目前染色體 | 可變資料方便操作，但直接共用會污染父代；複製舊 fitness 又可能帶入過期評估 | P7、P11 |
| F7 | 通用算子可處理不同基因型態（B 的 int、int[]、Product、領域物件） | 各位置可能具有不同語意與合法值，隨機替換不能由核心統一 `randint()` | P2、P5、P6、P12 |
| F8 | E／F 的限制必須成立；結果應有明確交付語意 | 提高適應度不等於答案可行；懲罰分數本身不保證最終結果合法 | P8、P9、P12、P13 |
| F9 | 保持易用、減少重複（D.1.1） | 不能為每個欄位或每個 `if` 都增加一種設計模式；抽象要對準實際變動面 | P1–P10 |
| F10 | 可以選擇不同終止條件（B） | 終止規則應可換，但不能破壞共同演化順序；暫時只需次數時也要保持簡單 | P3 所呈現的封閉分派風險 |

## 5. 模式選擇：Problem → Forces → Solution

### 5.1 Template Method：保護共同演化骨架

**Problem：**如何讓不同問題共用同一份演化程序，同時允許各階段客製化，且不必讓每個團隊重寫 `run()`？

**Forces：**F1、F2、F4、F6、F8、F10。步驟順序穩定，但各步驟的實作會變；框架還必須保證先評估，再篩選，並在變異後重新評估。

**施力點：**`GeneticAlgorithm.run()` 及一代演化的共同程序。維持初始化、評估、篩選、交配、變異、評估、更新、終止、結果的次序；以明確方法名稱表達每個階段。

**Solution：**`run()` 是樣板方法。各階段委派策略，領域評估委派個體契約，建立新個體經過工廠方法。情境擴充不應覆寫整個 `run()`。

只把目前 `run()` 拆成多個私有方法仍然不夠；若拆出的階段繼續判斷問題名稱，OCP 問題依然存在。

### 5.2 Strategy：分離獨立變動的階段

**Problem：**如何新增、替換、組合篩選／交配／變異規則，又不修改中央 `if/elif`，也不為每一種組合建立完整演算法子類別？

**Forces：**F1、F3、F4、F7、F9。階段間可獨立選擇，但它們必須遵守共同的資料與前後置條件。

**施力點與契約：**

| 角色 | 契約 | 題目已有的具體策略 | 留在共用流程的責任 |
|---|---|---|---|
| SelectionStrategy | 已評估種群 → 父母集合 | TournamentSelection、RankSelection | 要選多少父母及種群管理 |
| CrossoverStrategy | 相容的兩份染色體 → 兩份後代染色體 | SinglePoint、TwoPoint、Uniform | 配對、交配率、未配對個體處理、建立子代 |
| MutationStrategy | 染色體＋基因生成契約 → 新染色體 | RandomReplacement、Inversion | 個體變異率、建立新候選個體、重新評估 |
| TerminationCondition | 演化狀態 → 是否終止 | MaximumIterations | 每代呼叫時機、最大次數的保護 |

**Solution：**建構時注入具語意的策略物件，例如 `TournamentSelection(tournamentSize=3)`，取代 `selectionMethod=1`。策略各自實作，核心只呼叫共同介面。

交配的機率與配對流程不應在三個策略中各複製一次；變異的機率判斷也不應在每個變異策略中重複。這是在階段內繼續切開「共同外層流程」與「真正變動的算子」。

RandomReplacement 必須向領域基因生成契約索取某位置的新基因；Inversion 只操作順序。能對序列操作，不代表對所有領域編碼都適用；具體情境要確認算子相容性，框架要驗證結構契約。

### 5.3 Factory Method：在需要新答案時建立具體個體

**Problem：**框架在初始化與產生後代時，如何建立使用者定義的具體個體，同時維持適當的建立時機、父子隔離與 OCP？

**Forces：**F2、F5、F6、F7、F9。框架知道何時有新染色體，卻不知道它應包裝成排程個體、推薦個體，或未來的其他答案型態。

**主要施力點：**`createIndividual(chromosome)`。初始化、交配及變異產生新候選染色體後，都由同一建立邊界產生具體個體。新個體綁定正確的領域上下文，評估初始狀態為未評估。

採用影片展示的經典形式時，角色對應如下：

| 工廠方法角色 | 本題對應 | 責任 |
|---|---|---|
| Creator／Context | 抽象 GeneticAlgorithm | 共同 `run()`，在需要新個體時呼叫工廠方法 |
| Factory Method | `createIndividual(chromosome)` | 宣告個體建立契約 |
| ConcreteCreator | SchedulingGeneticAlgorithm、RecommendationGeneticAlgorithm | 只實作情境建立接點，沿用共同流程與注入的策略 |
| Product | 抽象 Individual | 提供染色體、評估與答案解碼契約 |
| ConcreteProduct | SchedulingIndividual、RecommendationIndividual | 綁定領域上下文，表達具體答案 |

這裡模式中的 Product 指「被工廠建立的個體」，與購物情境的商品 Product 是不同角色。

具體演算法子類別不承擔策略組合。因此不需要 `SchedulingTournamentSinglePointReplacementGA` 等組合類別。

影片也展示把建立方法委派給注入的 Factory。若希望連情境演算法子類別也省去，可改成 `GeneticAlgorithm` 使用 `IndividualFactory`，由 SchedulingIndividualFactory／RecommendationIndividualFactory 建立個體。這是影片的委派形式；與上述繼承形式是兩種選擇，**不必同時加入兩層工廠**。

本分析用經典形式展示模式角色；實作時可依易用性選擇委派形式。兩者都要維持同一要求：核心在生命週期中呼叫建立接點，具體建立方法由情境提供。

**不能只在入口使用工廠：**若僅用工廠建立 `GeneticAlgorithm("recommendation")`，內部仍以問題字串分派，也仍直接建立基底 Individual，P1、P2、P7、P8 都未解除。

**與影片的界線：**Individual 不必像 Tunnel 一樣用完即失效。需要新候選個體的原因是新染色體代表新答案，且不能把父代的可變狀態或舊評估帶過來。若採不可變染色體／個體，可共享不可變基因；工廠不要求無條件深複製每個領域物件。

### 5.4 其他模式的必要性

| 選項 | 評估 |
|---|---|
| Prototype | v1 已有 `copy()`，但寫死基底型態。可用正確的多型複製保留父代快照；若採不可變個體則不必另加此模式。它不能取代初始化時的建立契約 |
| Abstract Factory | 題目目前沒有要求建立「多種必須配套的產品家族」，不需為了兩個情境增加這層 |
| State | 評估有效性需要契約，但「未評估／已評估」可先用資料型態或明確欄位表達，無需額外建 State 類別 |

## 6. 改善後的階段責任與生命週期

### 6.1 階段邊界

| 階段 | 輸入 → 輸出 | 框架責任 | 情境／策略責任 |
|---|---|---|---|
| 初始化 | 問題定義 → 未評估種群 | 重複產生所需個體、維持數量、呼叫工廠 | 提供染色體長度、合法基因生成、必要的種子答案 |
| 評估 | 未評估種群 → 已評估種群 | 確保每個候選答案已評估 | 個體依領域上下文計算品質與可行性 |
| 篩選 | 已評估種群 → 父母 | 維持所需父母數量 | SelectionStrategy 決定抽取規則 |
| 交配 | 父母 → 子代 | 配對、機率、奇數剩餘處理、工廠建立 | CrossoverStrategy 產生新染色體 |
| 變異 | 子代 → 新候選種群 | 個體變異機率、隔離舊資料、工廠建立 | MutationStrategy 操作染色體；領域提供新基因 |
| 更新／終止 | 已評估新種群 → 演化狀態 | 替換當前世代、增加代數、呼叫終止契約 | 終止條件的判斷規則 |
| 結果 | 已評估種群 → 領域答案或無可行答案 | 執行明確的結果政策 | 個體解碼為排程或推薦清單 |

OOA 不應要求所有隨機候選都符合全部限制。例如推薦的每個商品數量各自合法，合計仍可能超出預算。要分清楚：**染色體結構合法**、**答案符合領域限制**、**答案品質好壞**。

### 6.2 樣板流程草圖

以下是責任分配的偽碼，不是新增的可執行版本：

```text
run(configuration):
    current = initializePopulation(problemDefinition, createIndividual)
    current = evaluatePopulation(current)
    state = EvolutionState(current, generation = 0)

    while not terminationCondition.shouldStop(state):
        parents = selectParents(current, selectionStrategy)
        offspring = reproduce(parents, crossoverStrategy, createIndividual)
        candidates = mutate(offspring, mutationStrategy,
                            problemDefinition.generateGene, createIndividual)
        current = evaluatePopulation(candidates)
        state = advanceGeneration(state, current)

    return selectResult(current)
```

每一行都使用演化領域詞彙。核心不出現 `problem == "recommendation"`、`method == 1`，也不讀取商品價格或排程工作清單。

`problemDefinition` 表示初始化與基因生成的共同契約；領域上下文也供具體個體評估／解碼使用。兩者共享同一份問題資料，避免各自保存互相矛盾的規則。

### 6.3 不變條件

1. 同一次演化的個體屬於同一最佳化問題；父母染色體符合長度與位置相容性。
2. 交配與變異不改變父代答案；若資料可變，必須採足夠的複製隔離。
3. 新染色體不可沿用父代分數；篩選和結果比較只能使用有效評估。
4. 框架使用一致的品質比較契約。保留 v1「越大越好」可行，例如排程將最小完工時間轉成負值；轉換屬於領域評估責任。
5. 最終交付答案必須符合該問題的限制；懲罰分數不能取代可行性判斷。
6. 未找到可行答案時，有明確的無可行答案結果，或由情境提供可行種子；核心不能假設所有問題都存在「全零答案」。

第 2、3 項是建議的框架契約；不是附件額外規定的「物件只能用一次」。

### 6.4 結果政策需明確選擇

附件偽碼在最後取「最終種群最佳個體」。因此預設建議：**從最終種群的可行個體中選取品質最佳者**；若不存在可行個體，明確回傳無可行答案。

v1 推薦則保留「歷代最佳可行答案」。若要延續這項行為，應另提供通用的結果保留政策，例如 BestFeasibleAcrossGenerations，在每代已評估後更新；不可只對推薦寫特判。需要保留空清單時，由推薦領域提供可行種子。

這是結果語意的選擇，不是 Factory Method 自動解決的事。兩種政策要在重構前明確決定，避免無意改變既有行為。

## 7. 設計模式的接點示意

此圖是 OOD 方向，與領域 OOA 圖分開。省略泛型記號與完整領域上下文，避免圖面過重；實作契約仍需保留基因型態。

```mermaid
classDiagram
    class GeneticAlgorithm {
        <<abstract>>
        +run(configuration) Individual
        #createIndividual(chromosome) Individual
        -initializePopulation()
        -evaluatePopulation(population)
        -selectParents(population)
        -reproduce(parents)
        -mutate(offspring)
    }
    class SchedulingGeneticAlgorithm {
        #createIndividual(chromosome) SchedulingIndividual
    }
    class RecommendationGeneticAlgorithm {
        #createIndividual(chromosome) RecommendationIndividual
    }
    class Individual {
        <<abstract>>
        +evaluate() Evaluation
        +decode() Answer
    }
    class SchedulingIndividual
    class RecommendationIndividual
    class SelectionStrategy {
        <<interface>>
        +select(population) Parents
    }
    class CrossoverStrategy {
        <<interface>>
        +cross(first, second) Chromosomes
    }
    class MutationStrategy {
        <<interface>>
        +mutate(chromosome, geneGenerator) Chromosome
    }
    class TerminationCondition {
        <<interface>>
        +shouldStop(state) bool
    }
    class ProblemDefinition {
        <<interface>>
        +generateChromosome() Chromosome
        +generateGene(index) Gene
    }
    GeneticAlgorithm <|-- SchedulingGeneticAlgorithm
    GeneticAlgorithm <|-- RecommendationGeneticAlgorithm
    Individual <|-- SchedulingIndividual
    Individual <|-- RecommendationIndividual
    SchedulingGeneticAlgorithm ..> SchedulingIndividual : creates
    RecommendationGeneticAlgorithm ..> RecommendationIndividual : creates
    GeneticAlgorithm --> SelectionStrategy : delegates
    GeneticAlgorithm --> CrossoverStrategy : delegates
    GeneticAlgorithm --> MutationStrategy : delegates
    GeneticAlgorithm --> TerminationCondition : delegates
    GeneticAlgorithm --> ProblemDefinition : gene generation
    GeneticAlgorithm ..> Individual : evaluates
```

具體個體持有對應領域上下文；核心只使用抽象 Individual。評估公式與答案解碼不放在工廠方法內，工廠只負責建立與綁定正確上下文。

## 8. 題目尚未定義，不能當成既定需求的事項

| 事項 | 附件已知 | v1 選擇／仍待定義 |
|---|---|---|
| 生產成本 | 要最小化生產成本，也要盡快完成 | 無單價、加班費、機器費或成本與時間的權重；v1 僅最小化 makespan，不能宣稱已完成成本最佳化 |
| 工人安排 | 4 名工人，同時各只能處理一項工作 | v1 固定每機一工人；題目未指定只能採此配置 |
| 工作順序及換線 | 必須完成 A100、B200、C300 | v1 固定清單順序、不計換線時間；題目沒有給換線成本或工作相依 |
| 推薦品質 | 預算、承重、類別喜好；希望買更多喜歡的產品 | v1 採數量 × 喜好度總和；題目未指定唯一公式，範例清單也不是唯一最佳解 |
| 現有購物清單的相關性 | F 提到與現有購物清單相關 | 未提供清單資料或相關性公式；v1 尚未表達此面向 |
| 推薦結果保留 | 最終種群取最佳個體的共同偽碼 | v1 推薦保留歷代最佳；應明文選擇政策 |

這些缺口不阻止抽出共同框架，但不能用設計模式補出不存在的領域規則。

## 9. 如何評估改善是否成功

| 驗收面向 | 成功標準 |
|---|---|
| 新問題擴充 | 加入題目背景提到的定價最佳化時，新增自己的領域答案、基因生成／評估與建立接點；沿用既有策略及 `run()`，無須修改核心 |
| 新策略擴充 | 新增一種 CrossoverStrategy，既有交配流程及合法代碼清單不需修改 |
| 少量程式碼 | 兩個情境共用世代迴圈、父母配對、機率判斷、評估遍歷及種群管理 |
| 可讀性 | `run()` 清楚展示初始化、篩選、交配、變異與種群更新；呼叫端使用有名稱的策略 |
| 正確建立 | 初始化及後代均保留具體個體型態、領域上下文與有效評估狀態；不由基底 `copy()` 消除型態 |
| 領域限制 | 排程完整涵蓋工作且機器／工人不重疊；推薦符合預算及承重；結構不符的染色體不能被靜默評分 |
| 結果語意 | 所有情境使用明確選定的最終代／歷代結果政策；未找到可行答案時行為明確 |

上述是分析的驗收準則，沒有新增定價規格，也沒有以「一定找到全域最佳解」作為測試標準；附件已說明基因演算法不保證最佳解。

改善順序建議：先抽出領域答案、評估與基因生成契約，再拆三個階段策略，接著統一個體建立邊界，最後收斂樣板流程與結果政策。單獨增加工廠類別，無法解除目前整個框架的耦合。
