"""載入題目資料，使用同一套演算法執行生產排程與購物推薦。"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    __package__ = "hw9.v6"

from hw9.v6.factories.production_scheduling_factory import (
    ProductionSchedulingFactory,
)
from hw9.v6.factories.shopping_cart_factory import ShoppingCartFactory
from hw9.v6.genetic_algorithm.genetic_algorithm import GeneticAlgorithm
from hw9.v6.models.production_job import ProductionJob
from hw9.v6.strategies.crossover.single_point_crossover import (
    SinglePointCrossover,
)
from hw9.v6.strategies.mutation.inversion_mutation import InversionMutation
from hw9.v6.strategies.selection.tournament_selection import (
    TournamentSelection,
)

INPUT_DATA = json.loads(
    Path(__file__).with_name("input.json").read_text(encoding="utf-8")
)
SCHEDULE_DATA = INPUT_DATA["scheduling"]["data"]
SCHEDULE_PARAMETERS = INPUT_DATA["scheduling"]["algorithm"]
RECOMMENDATION_DATA = INPUT_DATA["shopping"]["data"]
RECOMMENDATION_PARAMETERS = INPUT_DATA["shopping"]["algorithm"]


def buildSchedulingAlgorithm() -> tuple[ProductionSchedulingFactory, GeneticAlgorithm]:
    jobs: list[ProductionJob] = [
        {"product": job["product"], "duration": job["duration"]}
        for job in SCHEDULE_DATA["jobs"]
        for _ in range(job["quantity"])
    ]
    factory = ProductionSchedulingFactory(
        jobs=jobs,
        machineCount=SCHEDULE_DATA["machineCount"],
        workerCount=SCHEDULE_DATA["workerCount"],
    )
    algorithm = GeneticAlgorithm(
        factory,
        TournamentSelection(SCHEDULE_PARAMETERS["tournamentSize"]),
        SinglePointCrossover(),
        InversionMutation(),
    )
    return factory, algorithm


def buildShoppingAlgorithm() -> tuple[ShoppingCartFactory, GeneticAlgorithm]:
    factory = ShoppingCartFactory(**RECOMMENDATION_DATA)
    algorithm = GeneticAlgorithm(
        factory,
        TournamentSelection(RECOMMENDATION_PARAMETERS["tournamentSize"]),
        SinglePointCrossover(),
        InversionMutation(),
    )
    return factory, algorithm


def main() -> None:
    factory, algorithm = buildSchedulingAlgorithm()
    best = algorithm.run(
        populationSize=SCHEDULE_PARAMETERS["populationSize"],
        maximumIterations=SCHEDULE_PARAMETERS["maximumIterations"],
        crossoverRate=SCHEDULE_PARAMETERS["crossoverRate"],
        mutationRate=SCHEDULE_PARAMETERS["mutationRate"],
    )
    tasks = [gene.value for gene in best.chromosome.genes]
    quantities = Counter(task["product"] for task in tasks)
    machineHours = [0.0] * factory.machineCount
    for task in tasks:
        machineHours[task["machine"]] += task["duration"]
    print("工廠生產排程：")
    print(f"  個體型別：{type(best).__name__}；工作數：{len(tasks)}")
    print(f"  需求數量：{dict(quantities)}；各機器工時：{machineHours}")
    print(f"  完工時間：{-best.fitness:g} 小時；可行：{best.isFeasible()}")

    _, algorithm = buildShoppingAlgorithm()
    best = algorithm.run(
        populationSize=RECOMMENDATION_PARAMETERS["populationSize"],
        maximumIterations=RECOMMENDATION_PARAMETERS["maximumIterations"],
        crossoverRate=RECOMMENDATION_PARAMETERS["crossoverRate"],
        mutationRate=RECOMMENDATION_PARAMETERS["mutationRate"],
    )
    products = [gene.value for gene in best.chromosome.genes]
    quantities = Counter(product["id"] for product in products)
    cost = sum(product["price"] for product in products)
    weight = sum(product["weight"] for product in products)
    print("購物網站推薦：")
    print(f"  個體型別：{type(best).__name__}")
    for identifier, quantity in sorted(quantities.items()):
        print(f"  商品 {identifier} × {quantity}")
    print(f"  花費：{cost:g} 元；重量：{weight:g} 公斤")
    print(f"  喜好分數：{best.fitness:.2f}；可行：{best.isFeasible()}")


if __name__ == "__main__":
    main()
