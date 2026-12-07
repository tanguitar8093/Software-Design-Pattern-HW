"""執行 python3 -m hw9.v2.main，或直接執行此檔。"""
from __future__ import annotations

# 讓直接執行與 -m 執行均使用相同的套件匯入方式。
if __package__ in (None, ''):
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    __package__ = 'hw9.v2'

import argparse
from random import Random
from .problems import ProductionSchedulingProblem, ShoppingCartProblem
from .factories import SchedulingIndividualFactory, ShoppingIndividualFactory
from .genetic_algorithm import GeneticAlgorithm
from .selection import TournamentSelection
from .crossover import SinglePointCrossover
from .mutation import RandomReplacement

SCHEDULE_DATA = {
    "machineCount": 2,
    "workerCount": 4,
    "jobs": [("A", 2)] * 100 + [("B", 4)] * 200 + [("C", 6)] * 300,
}

RECOMMENDATION_DATA = {
    "products": [
        {"id": 1, "price": 100, "weight": 2, "category": "A"},
        {"id": 2, "price": 200, "weight": 3, "category": "A"},
        {"id": 3, "price": 150, "weight": 5, "category": "B"},
        {"id": 4, "price": 300, "weight": 4, "category": "B"},
        {"id": 5, "price": 180, "weight": 6, "category": "C"},
        {"id": 6, "price": 250, "weight": 7, "category": "C"},
    ],
    "budget": 700,
    "capacity": 15,
    "preferences": {"A": 0.8, "B": 0.6, "C": 0.2},
}


def buildSchedulingAlgorithm(rng: Random):
    problem = ProductionSchedulingProblem(**SCHEDULE_DATA)
    factory = SchedulingIndividualFactory(problem, rng)
    return problem, GeneticAlgorithm(problem, factory, TournamentSelection(rng),
                                     SinglePointCrossover(rng), RandomReplacement(rng))


def buildShoppingAlgorithm(rng: Random):
    problem = ShoppingCartProblem(**RECOMMENDATION_DATA)
    factory = ShoppingIndividualFactory(problem, rng)
    return problem, GeneticAlgorithm(problem, factory, TournamentSelection(rng),
                                     SinglePointCrossover(rng), RandomReplacement(rng))


def describeSchedule(problem, individual):
    loads = [0] * problem.machineCount
    schedule = []
    for index, (gene, (product, duration)) in enumerate(zip(individual.chromosome.genes, problem.jobs)):
        machine = gene.value
        start = loads[machine]
        loads[machine] += duration
        schedule.append({'job': index + 1, 'product': product, 'machine': machine + 1,
                         'worker': machine + 1, 'start': start, 'end': loads[machine]})
    return {'makespan': max(loads), 'machineHours': loads, 'schedule': schedule}


def describeShopping(problem, individual):
    items = [dict(product, quantity=gene.value)
             for gene, product in zip(individual.chromosome.genes, problem.products) if gene.value]
    return {'items': items,
            'cost': sum(p['price'] * p['quantity'] for p in items),
            'weight': sum(p['weight'] * p['quantity'] for p in items),
            'preferenceScore': individual.fitness}


def main():
    parser = argparse.ArgumentParser(description='v2 基因演算法：排程與購物推薦')
    parser.add_argument('--seed', type=int, default=42)
    parser.add_argument('--population-size', type=int, default=100)
    parser.add_argument('--iterations', type=int, default=100)
    args = parser.parse_args()
    problem, algorithm = buildSchedulingAlgorithm(Random(args.seed))
    best = algorithm.run(args.population_size, args.iterations)
    schedule = describeSchedule(problem, best)
    print('工廠排程：每台機器固定一名工人；目標為最小化完工時間。')
    print(f"工作數：{len(schedule['schedule'])}；各機器工時：{schedule['machineHours']}")
    print(f"完工時間：{schedule['makespan']} 小時；個體型別：{type(best).__name__}")
    problem, algorithm = buildShoppingAlgorithm(Random(args.seed))
    best = algorithm.run(args.population_size, args.iterations)
    shopping = describeShopping(problem, best)
    print('商品推薦：')
    for item in shopping['items']:
        print(f"  商品 {item['id']} × {item['quantity']}")
    print(f"花費：{shopping['cost']} 元；重量：{shopping['weight']} 公斤；"
          f"喜好分數：{shopping['preferenceScore']:.2f}；個體型別：{type(best).__name__}")


if __name__ == '__main__':
    main()
