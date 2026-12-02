"""執行：python3 hw9/v1/main.py

第一版實作假設：工廠連續生產，不計換線時間，每件產品獨立排程，
每台機器固定一名工人。題目沒有成本單價，所以只最小化完工時間。
推薦允許重複買商品，以「數量 × 類別喜好度」加總評分。
這些是本版的具體選擇，題目沒有指定編碼或評分公式。
"""

from collections import Counter

from genetic_algorithm import GeneticAlgorithm
from models import Individual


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

POPULATION_SIZE = 100
MAXIMUM_NUMBER_OF_ITERATIONS = 100


def describe(algorithm: GeneticAlgorithm, individual: Individual) -> dict:
    if algorithm.problem == "recommendation":
        items = [dict(product, quantity=gene.value)
                 for gene, product in zip(individual.chromosome.genes, algorithm.products) if gene.value]
        return {"items": items,
                "cost": sum(p["price"] * p["quantity"] for p in items),
                "weight": sum(p["weight"] * p["quantity"] for p in items),
                "preferenceScore": individual.fitness}
    loads = [0] * algorithm.machineCount
    counts = [{} for _ in loads]
    schedule = []
    for index, (gene, (product, duration)) in enumerate(zip(individual.chromosome.genes, algorithm.jobs)):
        machine = gene.value
        start = loads[machine]
        loads[machine] += duration
        counts[machine][product] = counts[machine].get(product, 0) + 1
        schedule.append({"job": index + 1, "product": product, "machine": machine + 1,
                         "worker": machine + 1, "start": start, "end": loads[machine]})
    return {"makespan": max(loads), "machineHours": loads,
            "machineProducts": counts, "schedule": schedule}


def main() -> None:
    factory = GeneticAlgorithm("schedule", **SCHEDULE_DATA)
    print(f"開始計算工廠排程：{POPULATION_SIZE} 個個體，"
          f"演化 {MAXIMUM_NUMBER_OF_ITERATIONS} 代……", flush=True)
    schedule = describe(factory, factory.run(POPULATION_SIZE, MAXIMUM_NUMBER_OF_ITERATIONS))
    quantities = Counter(product for product, _ in factory.jobs)
    print("工廠生產排程：" + "、".join(f"{product} {quantity} 件"
                                          for product, quantity in quantities.items()))
    print("每台機器固定一名工人，依原工作清單順序逐件生產。")
    for index, counts in enumerate(schedule["machineProducts"]):
        print(f"機器 {index + 1}／工人 {index + 1}：{counts}；工時 {schedule['machineHours'][index]} 小時")
    print(f"完工時間：{schedule['makespan']} 小時")

    shop = GeneticAlgorithm("recommendation", **RECOMMENDATION_DATA)
    print(f"\n開始計算商品推薦：{POPULATION_SIZE} 個個體，"
          f"演化 {MAXIMUM_NUMBER_OF_ITERATIONS} 代……", flush=True)
    recommendation = describe(shop, shop.run(POPULATION_SIZE, MAXIMUM_NUMBER_OF_ITERATIONS))
    print(f"商品推薦：預算 {shop.budget} 元、承重 {shop.capacity} 公斤")
    for item in recommendation["items"]:
        print(f"產品 {item['id']} × {item['quantity']}")
    print(f"花費：{recommendation['cost']} 元；重量：{recommendation['weight']} 公斤；"
          f"喜好分數：{recommendation['preferenceScore']:.2f}")
    if recommendation["cost"] > shop.budget or recommendation["weight"] > shop.capacity:
        print("本次演化未找到符合預算與承重的清單。")


if __name__ == "__main__":
    main()
