V5：商品與生產工作直接作為基因資料。

執行：python3 -m hw9.v5.main
測試：python3 -m unittest discover -s hw9/v5/test -t . -q

main.py                              組裝情境，直接讀取個體中的商品與工作。
input.json                           題目資料與各情境執行參數。
factories.py                         具體工廠直接建立可行個體。
models/individual/individual.py       評分、可行性、複製契約。
models/individual/shopping_individual.py    商品清單與預算、承重檢查。
models/individual/scheduling_individual.py  工作清單、時間安排與完工時間評分。
genetic_algorithm/                   共用演化流程及各種策略。
docs/摘要.md                         範圍、資料表示與限制。
docs/OOD.mmd                         本版本類別圖。

V4 程式與原有文件保留。
