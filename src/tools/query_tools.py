"""
查询工具函数 - 渠道、价格等查询
"""

from typing import Optional
from ..mock.mock_data import get_mock_api


def get_available_channels(dest_country: Optional[str] = None) -> dict:
    """
    查询渠道 Channel

    接口说明：
    通过此接口可查询系统渠道信息。

    API 端点：
    - 接口地址: http://www.cntodd.top//api/channel

    请求方式：POST

    认证：需要 authorization 对象（code + token）

    Args:
        dest_country (Optional[str]): 目的国家代码（可选），如 "US", "UK"。
            如果提供，将只返回支持该目的地的渠道。

    Returns:
        dict: 渠道列表
            {
                "code": 0,
                "msg": "success",
                "data": [
                    {
                        "channelid": "渠道ID",
                        "channelname": "渠道名称",
                        "country": "目的国家",
                        "description": "渠道描述"
                    }
                ]
            }

    Example:
        # 查询所有渠道
        result = get_available_channels()

        # 查询到美国的渠道
        result = get_available_channels(dest_country="US")
    """
    mock_api = get_mock_api()
    return mock_api.generate_channel_list(dest_country=dest_country)


def calculate_shipping_cost(
    channel_id: str,
    dest_country: str,
    weight_kg: float,
    length_cm: Optional[float] = None,
    width_cm: Optional[float] = None,
    height_cm: Optional[float] = None
) -> dict:
    """
    运费试算 searchChannelPrice

    接口说明：
    通过此接口可实现试算指定渠道价格

    API 端点：
    - 接口地址: http://www.cntodd.top//api/price/search

    请求方式：POST

    认证：需要 authorization 对象（code + token）

    Args:
        channel_id (str): 渠道ID (必需)
        dest_country (str): 目的国家代码 (必需)
        weight_kg (float): 重量，单位：KG (必需)
        length_cm (Optional[float]): 长度，单位：CM (可选)
        width_cm (Optional[float]): 宽度，单位：CM (可选)
        height_cm (Optional[float]): 高度，单位：CM (可选)

    Returns:
        dict: 价格信息
            {
                "code": 0,
                "msg": "success",
                "data": {
                    "channelid": "渠道ID",
                    "country": "目的国家",
                    "weight": 重量,
                    "currency": "币种",
                    "freight": 运费,
                    "fuel_surcharge": 燃油附加费,
                    "total": 总费用
                }
            }

    Example:
        result = calculate_shipping_cost(
            channel_id="HK_DHL",
            dest_country="US",
            weight_kg=5.0,
            length_cm=30,
            width_cm=20,
            height_cm=15
        )
    """
    # 参数验证
    if not channel_id:
        return {"code": 1, "msg": "channel_id is required", "data": None}

    if not dest_country:
        return {"code": 1, "msg": "dest_country is required", "data": None}

    if weight_kg <= 0:
        return {"code": 1, "msg": "weight_kg must be greater than 0", "data": None}

    # 如果提供了尺寸，计算体积重
    volume_weight = None
    if length_cm and width_cm and height_cm:
        # 体积重 = 长 * 宽 * 高 / 5000 (常见的计算公式)
        volume_weight = (length_cm * width_cm * height_cm) / 5000

    # 取实际重量和体积重中的较大值
    chargeable_weight = max(weight_kg, volume_weight) if volume_weight else weight_kg

    mock_api = get_mock_api()
    result = mock_api.generate_price_quote(channel_id, dest_country, chargeable_weight)

    # 添加尺寸和体积重信息
    if volume_weight:
        result["data"]["dimensions"] = {
            "length_cm": length_cm,
            "width_cm": width_cm,
            "height_cm": height_cm
        }
        result["data"]["volume_weight_kg"] = round(volume_weight, 2)
        result["data"]["chargeable_weight_kg"] = round(chargeable_weight, 2)

    return result


def get_channel_prices(
    dest_country: str,
    weight_kg: float,
    length_cm: Optional[float] = None,
    width_cm: Optional[float] = None,
    height_cm: Optional[float] = None
) -> dict:
    """
    查询报价 Price (多渠道对比)

    接口说明：
    通过此接口可查询指定客户的订单价格信息，支持多渠道价格对比。

    API 端点：
    - 接口地址: http://www.cntodd.top//api/price

    请求方式：POST

    认证：需要 authorization 对象（code + token）

    Args:
        dest_country (str): 目的国家代码 (必需)
        weight_kg (float): 重量，单位：KG (必需)
        length_cm (Optional[float]): 长度，单位：CM (可选)
        width_cm (Optional[float]): 宽度，单位：CM (可选)
        height_cm (Optional[float]): 高度，单位：CM (可选)

    Returns:
        dict: 多渠道价格对比
            {
                "code": 0,
                "msg": "success",
                "data": [
                    {
                        "channel": {渠道信息},
                        "price": {价格信息}
                    }
                ]
            }

    Example:
        # 获取到美国5kg包裹的所有渠道报价
        result = get_channel_prices(
            dest_country="US",
            weight_kg=5.0,
            length_cm=30,
            width_cm=20,
            height_cm=15
        )
    """
    # 参数验证
    if not dest_country:
        return {"code": 1, "msg": "dest_country is required", "data": None}

    if weight_kg <= 0:
        return {"code": 1, "msg": "weight_kg must be greater than 0", "data": None}

    # 计算体积重
    volume_weight = None
    if length_cm and width_cm and height_cm:
        volume_weight = (length_cm * width_cm * height_cm) / 5000

    chargeable_weight = max(weight_kg, volume_weight) if volume_weight else weight_kg

    mock_api = get_mock_api()
    return mock_api.generate_multi_channel_prices(dest_country, chargeable_weight)


def get_insurance_types() -> dict:
    """
    查询投保类型 Insurance

    接口说明：
    通过此接口可查询系统支持的投保类型。

    API 端点：
    - 接口地址: http://www.cntodd.top//api/insurance

    请求方式：POST

    Returns:
        dict: 投保类型列表
    """
    mock_api = get_mock_api()
    return mock_api.generate_generic_success([
        {"id": 1, "name": "基本险", "coverage_rate": 0.01, "min_amount": 100},
        {"id": 2, "name": "全险", "coverage_rate": 0.02, "min_amount": 500},
        {"id": 3, "name": "高价值物品险", "coverage_rate": 0.03, "min_amount": 1000}
    ])


def get_currency_list() -> dict:
    """
    查询币别 Currency

    接口说明：
    通过此接口可查询系统可用的币别。

    API 端点：
    - 接口地址: http://www.cntodd.top//api/currency

    请求方式：POST

    Returns:
        dict: 币别列表
    """
    mock_api = get_mock_api()
    return mock_api.generate_generic_success([
        {"code": "USD", "name": "美元", "symbol": "$"},
        {"code": "CNY", "name": "人民币", "symbol": "¥"},
        {"code": "EUR", "name": "欧元", "symbol": "€"},
        {"code": "GBP", "name": "英镑", "symbol": "£"}
    ])
