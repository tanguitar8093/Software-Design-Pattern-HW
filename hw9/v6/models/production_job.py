from typing import NotRequired, TypedDict


class ProductionJob(TypedDict):
    """一件生產需求；建立個體時附加資源分配與工作起訖時間。"""

    product: str
    duration: float
    machine: NotRequired[int]
    worker: NotRequired[int]
    start: NotRequired[float]
    end: NotRequired[float]
