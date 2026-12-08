v3-1：差異展示，不是 v3 完整副本

閱讀順序：
1. models.py
   Gene：int 改為型別參數；Chromosome：連基因值一起深複製。
   Individual（Product）：移除共同 geneLimit 要求，新增 randomGene 與 decode。
   兩個既有 ConcreteProduct：新增生成／解碼，copy 保留新版型別。
   舊評分與驗證以繼承沿用，不重貼；舊 geneLimit 留在舊個體上但不再是共同要求。
2. factories.py
   Factory／ConcreteFactory：從個體的 randomGene 取得基因，不再統一 randint。
   工廠仍決定建立哪種個體；個體只提供位置上的合法候選基因。
3. mutation.py
   RandomReplacement：向個體取得新基因，移除整數假設。
4. examples.py
   新增三組 ConcreteProduct／ConcreteFactory，驗證 int、int[]、領域物件答案。
   int 用 bool 位元；int[] 支援負數；Word 直接用 a/b/c 字母基因。
   三例皆可由具體個體建構子編碼，再以 decode 取回演化後的答案。

未複製：GeneticAlgorithm、Population、Selection、Crossover、Mutation、
InversionMutation、既有 Problem。驗證直接匯入並執行 v3 原版。
這是可執行的差異展示，須保留旁邊的 v3，不是可獨立搬走的套件。
原版演算法的型別註記仍指向 v3；此展示驗證 Python 執行期介面相容，
不是已完成靜態型別檢查的套件整併。

邊界：仍採用基因序列介面；沿用原交配時父母須等長、位置意義相容。
排列唯一性、變長結構等需求仍須新增相應策略；不是任意物件直接丟進去。
反轉可能破壞位置範圍，仍以 isFeasible／evaluateFitness 處理。
保留 v3 的歷代最佳可行解、排程假設及評分，未處理其他題目差異。

驗證（在專案根目錄執行）：
python3 -m unittest discover -s hw9/v3-1/test -v
