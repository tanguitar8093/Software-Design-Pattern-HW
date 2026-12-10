from typing import TypedDict


class Product(TypedDict):
    """商品資料；重複商品基因代表購買多件。"""

    id: int
    price: float
    weight: float
    category: str
