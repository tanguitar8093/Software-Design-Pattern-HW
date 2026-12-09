"""支援以檔案路徑或 python3 -m hw9.v5.main 執行。"""
from __future__ import annotations
import json
from pathlib import Path

if __package__ in (None, ''):
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    __package__ = 'hw9.v5'

from .factories import SchedulingIndividualFactory, ShoppingIndividualFactory
from .genetic_algorithm import GeneticAlgorithm
from .genetic_algorithm.selection import TournamentSelection
from .genetic_algorithm.crossover import SinglePointCrossover
from .genetic_algorithm.mutation import InversionMutation

INPUT_DATA = json.loads(Path(__file__).with_name('input.json').read_text())
SCHEDULE_DATA = INPUT_DATA['scheduling']['data']
SCHEDULE_PARAMETERS = INPUT_DATA['scheduling']['algorithm']
RECOMMENDATION_DATA = INPUT_DATA['shopping']['data']
RECOMMENDATION_PARAMETERS = INPUT_DATA['shopping']['algorithm']


def buildSchedulingAlgorithm():
    jobs = [(job['product'], job['duration'])
            for job in SCHEDULE_DATA['jobs'] for _ in range(job['quantity'])]
    factory = SchedulingIndividualFactory(SCHEDULE_DATA['machineCount'],
                                          SCHEDULE_DATA['workerCount'], jobs)
    algorithm = GeneticAlgorithm(factory, TournamentSelection(SCHEDULE_PARAMETERS['tournamentSize']),
                                 SinglePointCrossover(), InversionMutation())
    return factory.settings, algorithm


def buildShoppingAlgorithm():
    factory = ShoppingIndividualFactory(**RECOMMENDATION_DATA)
    algorithm = GeneticAlgorithm(factory, TournamentSelection(RECOMMENDATION_PARAMETERS['tournamentSize']),
                                 SinglePointCrossover(), InversionMutation())
    return factory.settings, algorithm


def describeSchedule(settings, individual):
    answer = [gene.value for gene in individual.chromosome.genes]
    machineHours = [0] * settings['machineCount']
    schedule = []
    for index, task in enumerate(answer):
        machineHours[task['machine']] += task['end'] - task['start']
        schedule.append({'job': index + 1, 'product': task['product'],
                         'machine': task['machine'] + 1, 'worker': task['worker'] + 1,
                         'start': task['start'], 'end': task['end']})
    return {'makespan': max(task['end'] for task in answer),
            'machineHours': machineHours, 'schedule': schedule}


def describeShopping(settings, individual):
    products = [gene.value for gene in individual.chromosome.genes]
    quantities = {}
    for product in products:
        product_id = product['id']
        if product_id not in quantities:
            quantities[product_id] = dict(product, quantity=0)
        quantities[product_id]['quantity'] += 1
    return {'items': list(quantities.values()),
            'cost': sum(p['price'] for p in products),
            'weight': sum(p['weight'] for p in products),
            'preferenceScore': individual.fitness}


def main():
    settings, algorithm = buildSchedulingAlgorithm()
    best = algorithm.run(
        populationSize=SCHEDULE_PARAMETERS['populationSize'],
        maximumIterations=SCHEDULE_PARAMETERS['maximumIterations'],
        crossoverRate=SCHEDULE_PARAMETERS['crossoverRate'],
        mutationRate=SCHEDULE_PARAMETERS['mutationRate'],
    )
    schedule = describeSchedule(settings, best)
    print('工廠排程：分配機器與工人，目標為最小化完工時間。')
    print(f"工作數：{len(schedule['schedule'])}；各機器工時：{schedule['machineHours']}")
    print(f"完工時間：{schedule['makespan']} 小時；個體型別：{type(best).__name__}")
    settings, algorithm = buildShoppingAlgorithm()
    best = algorithm.run(
        populationSize=RECOMMENDATION_PARAMETERS['populationSize'],
        maximumIterations=RECOMMENDATION_PARAMETERS['maximumIterations'],
        crossoverRate=RECOMMENDATION_PARAMETERS['crossoverRate'],
        mutationRate=RECOMMENDATION_PARAMETERS['mutationRate'],
    )
    shopping = describeShopping(settings, best)
    print('商品推薦：')
    for item in shopping['items']:
        print(f"  商品 {item['id']} × {item['quantity']}")
    print(f"花費：{shopping['cost']} 元；重量：{shopping['weight']} 公斤；"
          f"喜好分數：{shopping['preferenceScore']:.2f}；個體型別：{type(best).__name__}")


if __name__ == '__main__':
    main()
