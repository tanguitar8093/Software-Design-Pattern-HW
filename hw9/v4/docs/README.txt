基因演算法套件
==============

執行（專案根目錄）：
  python3 -m hw9.v4.main
  python3 hw9/v4/main.py

情境資料與執行設定：input.json
  每個情境的 data 放題目資料，algorithm 放該情境的五個執行參數。
  scheduling：2 台機器、4 名工人，以及 A／B／C 的工時與需求數量。
  shopping：6 項商品、預算 700、承重 15，以及類別喜好度。
  不包含範例推薦結果，也不新增現有清單或商品相關性規則。

閱讀順序：
  input.json           題目資料。
  main.py              展開工作數量、組裝情境與顯示答案。
  genetic_algorithm/genetic_algorithm.py 初始化、評分、篩選、交配、變異與回傳答案。
  factories.py         依情境資料直接建立候選個體。
  models/              個體、基因、染色體、種群與具體情境實作。
  genetic_algorithm/selection.py         錦標賽、排名篩選。
  genetic_algorithm/crossover.py         一點、雙點、均勻交配。
  genetic_algorithm/mutation.py          序列反轉。
  OOD.mmd              正式類別圖。

框架：
  GeneticAlgorithm 透過 IndividualFactory 建立個體，不判斷情境名稱。
  各情境實作 createIndividual、evaluateFitness、isFeasible、copy、decode。
  篩選、交配、變異策略可替換。
  工廠建立可行初始個體；不可行子代不進入下一代，該位置保留已選父代。
  演化結束時回傳最終種群的最佳可行個體，呼叫 decode 取得答案。
  copy 複製染色體，避免修改子代時影響父代。

排程：
  A／B／C 的數量展開為 600 件工作，工作順序依輸入資料。
  每個基因是一組（機器編號、工人編號）。
  解碼時等指定機器與工人都空閒才開始工作，兩種資源均不可重疊。
  適應度為最晚完工時間的負值，時間越短分數越高。

購物：
  每個基因是對應商品的購買件數；解碼為商品清單。
  初始化按剩餘預算與承重選數量，符合整份清單的限制。
  可行清單的適應度為購買件數乘類別喜好度的加總。
  不可行清單的適應度為負無限大。

執行設定（排程與購物各自在 input.json 的 algorithm 設定，由 main.py 傳入框架）：
  種群大小 100、迭代 100 次、交配率 0.8、變異率 0.2。
  預設錦標賽每組最多 3 人、一點交配、序列反轉。
  排程與購物的具體評分公式是上述目標的實作選擇，不是題目原列公式。
  基因演算法不保證全域最佳解。

既有測試：
  python3 -m unittest discover -s hw9/v4/test -t . -q
