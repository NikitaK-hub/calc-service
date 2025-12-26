from typing import TypedDict


class Cost(TypedDict):
    Type_change: bool


class PriceRequestForCost(TypedDict):
    Cost: Cost
    Cost_price: float


class CostRequest(TypedDict):
    ID: int
    Min_volume: int
    Max_volume: int
    Price_request_for_cost: list[PriceRequestForCost]
