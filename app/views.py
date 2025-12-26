from concurrent import futures
from random import randint
from time import sleep
from typing import cast

import requests
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.request import Request
from rest_framework.response import Response

from app.models import CostRequest
from calc_service.settings import CALLBACK_KEY, CALLBACK_URL

executor = futures.ThreadPoolExecutor(max_workers=10)


def get_total_emission(cost_request: CostRequest) -> tuple[int, float]:
    min_change_costs = 0.0
    max_change_costs = 0.0
    fixed_costs = 0.0
    for prtc in cost_request["Price_request_for_cost"]:
        Cost = prtc["Cost"]
        if Cost["Type_change"]:
            min_change_costs += prtc["Cost_price"] * cost_request["Min_volume"]
            max_change_costs += prtc["Cost_price"] * cost_request["Max_volume"]
        if not Cost["Type_change"]:
            fixed_costs += prtc["Cost_price"]
    sleep(randint(3, 8))
    return cost_request["ID"], (fixed_costs + min_change_costs) / (
        fixed_costs + max_change_costs
    )


def total_emission_callback(task: futures.Future[tuple[int, float]]):
    try:
        result = task.result()
    except futures._base.CancelledError:
        return

    url = CALLBACK_URL.format(result[0])
    data = {"key": CALLBACK_KEY, "Ratio": result[1]}
    requests.put(url, json=data, timeout=3)


@api_view(["POST"])
def Ratio(request: Request):
    try:
        json = cast(dict, request.data)
        cost_request = CostRequest(
            ID=json["ID"],
            Min_volume=json["Min_volume"],
            Max_volume=json["Max_volume"],
            Price_request_for_cost=json["Price_request_for_cost"],
        )
        task = executor.submit(get_total_emission, cost_request)
        task.add_done_callback(total_emission_callback)
        return Response(status=status.HTTP_200_OK)
    except Exception:
        return Response(status=status.HTTP_400_BAD_REQUEST)
