"""
物流追踪工具函数
"""

from typing import Union, List
from ..mock.mock_data import get_mock_api
from ..utils.api_loader import get_api_loader


def track_shipment(
    tracking_number: Union[str, List[str]],
    tracking_type: str = "customernumber"
) -> dict:
    """
    查询轨迹 Track

    接口说明：
    通过此接口可查询系统运单的轨迹信息。

    API 端点：
    - 接口地址: http://www.cntodd.top//api/track

    请求方式：POST

    认证：需要 authorization 对象（code + token）

    Args:
        tracking_number (Union[str, List[str]]): 运单号、系统单号或客户参考号。
            可以是单个字符串或字符串列表
        tracking_type (str): 查询类型，可选值:
            - "waybillnumber": 运单号查询
            - "systemnumber": 系统单号查询
            - "customernumber": 客户参考号查询（默认）

    Returns:
        dict: 查询结果
            {
                "code": 0,              # 0表示成功，其他表示失败
                "msg": "success",        # 说明信息
                "data": [
                    {
                        "searchNumber": "查询的单号",
                        "systemnumber": "系统单号",
                        "waybillnumber": "运单号",
                        "tracknumber": "转单号",
                        "orderstatus": "运单状态编码",
                        "orderstatusName": "运单状态名称",
                        "trackItems": [
                            {
                                "trackdate": "轨迹时间",
                                "trackdate_utc8": "轨迹时间(UTC+8)",
                                "location": "所在地",
                                "info": "轨迹说明",
                                "responsecode": "响应状态码"
                            }
                        ]
                    }
                ]
            }

    Example:
        # 查询单个订单
        result = track_shipment("12345", tracking_type="customernumber")

        # 查询多个订单
        result = track_shipment(["12345", "67890"], tracking_type="waybillnumber")
    """
    # 参数验证
    if isinstance(tracking_number, str):
        tracking_numbers = [tracking_number]
    elif isinstance(tracking_number, list):
        tracking_numbers = tracking_number
    else:
        return {
            "code": 1,
            "msg": "tracking_number must be a string or list of strings",
            "data": None
        }

    if not tracking_numbers:
        return {
            "code": 1,
            "msg": "tracking_number cannot be empty",
            "data": None
        }

    valid_types = ["waybillnumber", "systemnumber", "customernumber"]
    if tracking_type not in valid_types:
        return {
            "code": 1,
            "msg": f"tracking_type must be one of {valid_types}",
            "data": None
        }

    # 调用 Mock API
    mock_api = get_mock_api()

    # 为每个追踪号生成响应
    all_results = []
    for num in tracking_numbers:
        result = mock_api.generate_track_response(num, tracking_type)
        if result.get("code") == 0 and result.get("data"):
            all_results.extend(result["data"])

    return {
        "code": 0,
        "msg": "success",
        "data": all_results
    }


def get_order_status(tracking_number: str) -> dict:
    """
    快速获取订单状态（基于 track_shipment 的简化版本）

    Args:
        tracking_number: 订单号

    Returns:
        dict: 包含订单状态的简化信息
    """
    result = track_shipment(tracking_number)

    if result["code"] != 0:
        return result

    if not result.get("data"):
        return {
            "code": 1,
            "msg": "Order not found",
            "data": None
        }

    order_data = result["data"][0]
    return {
        "code": 0,
        "msg": "success",
        "data": {
            "tracking_number": tracking_number,
            "status": order_data.get("orderstatusName", "Unknown"),
            "status_code": order_data.get("orderstatus", ""),
            "last_location": order_data.get("trackItems", [{}])[0].get("location", "") if order_data.get("trackItems") else "",
            "last_update": order_data.get("trackItems", [{}])[0].get("trackdate_utc8", "") if order_data.get("trackItems") else ""
        }
    }
