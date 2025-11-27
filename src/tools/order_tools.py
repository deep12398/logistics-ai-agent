"""
订单管理工具函数
"""

from typing import List, Dict, Optional
from ..mock.mock_data import get_mock_api


def create_shipment(
    channel_id: str,
    customer_ref: str,
    dest_country: str,
    dest_city: str,
    dest_zipcode: str,
    consignee_name: str,
    consignee_address: str,
    weight_kg: float,
    items: List[Dict],
    order_type: str = "draft",
    consignee_province: Optional[str] = None,
    consignee_mobile: Optional[str] = None,
    consignee_tel: Optional[str] = None,
    number: int = 1,
    isbattery: int = 0,
    ismagnet: int = 0,
    isliquid: int = 0,
    ispowder: int = 0,
    **kwargs
) -> dict:
    """
    批量下单 Create Order

    接口说明：
    通过此接口可实现客户批量提交订单数据下单到系统。

    重要提示：
    - 系统需包含上下游板块，否则无法正常使用该接口。

    API 端点：
    - 下单到草稿: http://www.cntodd.top//api/order/create
      (注意：如果提交的运单客户参考号1系统中已存在且状态为草稿则修改原运单)

    - 下单到预报: http://www.cntodd.top//api/order/createForecast
      (注意：如果提交的运单客户参考号1系统中已存在则不允许重复提交)

    请求方式：POST

    认证：需要 authorization 对象（code + token）

    Args:
        channel_id (str): 收货渠道 ID (必需, 最大长度20)
        customer_ref (str): 客户参考号1，用于标识订单 (必需, 最大长度50)
        dest_country (str): 目的国家代码，2位代码 如 "US", "UK" (必需)
        dest_city (str): 收件人城市 (必需, 最大长度50)
        dest_zipcode (str): 收件人邮编 (必需, 最大长度10)
        consignee_name (str): 收件人姓名 (必需, 最大长度100)
        consignee_address (str): 收件人地址1 (必需, 最大长度100)
        weight_kg (float): 预报总重量，单位：KG (必需)
        items (List[Dict]): 物品信息列表 (必需)，每个物品包含:
            - cnname (str): 物品中文名 (可选)
            - enname (str): 物品英文名 (可选)
            - quantity (int): 数量 (可选)
            - price (float): 申报单价 (可选)
            - weight (float): 净重KG (可选)
            - declarecurrency (str): 申报币别 (可选)
            - hscode (str): 海关编码 (可选)
        order_type (str): 订单类型，"draft"(草稿) 或 "forecast"(预报)，默认 "draft"
        consignee_province (Optional[str]): 收件人省州 (可选, 最大长度50)
        consignee_mobile (Optional[str]): 收件人手机 (可选, 最大长度50)
        consignee_tel (Optional[str]): 收件人电话 (可选, 最大长度50)
        number (int): 总件数，默认 1
        isbattery (int): 是否带电，0=否, 1=是，默认 0
        ismagnet (int): 是否带磁，0=否, 1=是，默认 0
        isliquid (int): 是否液体，0=否, 1=是，默认 0
        ispowder (int): 是否粉末，0=否, 1=是，默认 0
        **kwargs: 其他可选参数

    Returns:
        dict: 订单创建结果
            {
                "code": 0,              # 0表示成功，其他表示失败
                "msg": "success",        # 说明信息
                "data": {
                    "systemnumber": "系统单号",
                    "waybillnumber": "运单号",
                    "customernumber1": "客户参考号",
                    "status": "draft" or "forecast",
                    "createtime": "创建时间"
                }
            }

    Example:
        result = create_shipment(
            channel_id="HK_DHL",
            customer_ref="TEST001",
            dest_country="US",
            dest_city="Los Angeles",
            dest_zipcode="90001",
            consignee_name="John Doe",
            consignee_address="123 Main St",
            consignee_province="CA",
            consignee_mobile="+1-555-1234",
            weight_kg=2.5,
            items=[{
                "cnname": "手机壳",
                "enname": "Phone Case",
                "quantity": 10,
                "price": 5.0,
                "weight": 0.2,
                "declarecurrency": "USD"
            }],
            order_type="draft"
        )
    """
    # 参数验证
    if not channel_id or len(channel_id) > 20:
        return {"code": 1, "msg": "Invalid channel_id (required, max 20 chars)", "data": None}

    if not customer_ref or len(customer_ref) > 50:
        return {"code": 1, "msg": "Invalid customer_ref (required, max 50 chars)", "data": None}

    if weight_kg <= 0:
        return {"code": 1, "msg": "Weight must be greater than 0", "data": None}

    if not items or len(items) == 0:
        return {"code": 1, "msg": "Items list cannot be empty", "data": None}

    if order_type not in ["draft", "forecast"]:
        return {"code": 1, "msg": "order_type must be 'draft' or 'forecast'", "data": None}

    if not dest_country or len(dest_country) != 2:
        return {"code": 1, "msg": "dest_country must be a 2-letter country code", "data": None}

    # 构建订单数据
    order_data = {
        "channelid": channel_id,
        "customernumber1": customer_ref,
        "countrycode": dest_country,
        "consigneename": consignee_name,
        "consigneeaddress1": consignee_address,
        "consigneecity": dest_city,
        "consigneezipcode": dest_zipcode,
        "forecastweight": weight_kg,
        "number": number,
        "isbattery": isbattery,
        "ismagnet": ismagnet,
        "isliquid": isliquid,
        "ispowder": ispowder,
        "items": items
    }

    # 添加可选参数
    if consignee_province:
        order_data["consigneeprovince"] = consignee_province
    if consignee_mobile:
        order_data["consigneemobile"] = consignee_mobile
    if consignee_tel:
        order_data["consigneetel"] = consignee_tel

    # 添加其他 kwargs
    order_data.update(kwargs)

    # 调用 Mock API
    mock_api = get_mock_api()
    return mock_api.generate_order_response(order_data, order_type=order_type)


def delete_order(order_number: str) -> dict:
    """
    删除运单 delete

    接口说明：
    通过此接口可删除未收货的运单。

    API 端点：
    - 接口地址: http://www.cntodd.top//api/order/delete

    请求方式：POST

    Args:
        order_number: 订单号（客户参考号或系统单号）

    Returns:
        dict: 删除结果
    """
    if not order_number:
        return {"code": 1, "msg": "order_number is required", "data": None}

    mock_api = get_mock_api()
    return mock_api.generate_generic_success({
        "order_number": order_number,
        "deleted": True,
        "message": f"Order {order_number} has been deleted successfully"
    })


def get_order_label(order_number: str) -> dict:
    """
    获取标签 Label

    接口说明：
    通过此接口可获取标签文件。

    API 端点：
    - 接口地址: http://www.cntodd.top//api/order/label

    请求方式：POST

    Args:
        order_number: 订单号

    Returns:
        dict: 标签信息（在实际应用中会返回 PDF 或图片链接）
    """
    if not order_number:
        return {"code": 1, "msg": "order_number is required", "data": None}

    mock_api = get_mock_api()
    return mock_api.generate_generic_success({
        "order_number": order_number,
        "label_url": f"https://example.com/labels/{order_number}.pdf",
        "label_format": "PDF",
        "generated_at": "2024-01-20 10:30:00"
    })
