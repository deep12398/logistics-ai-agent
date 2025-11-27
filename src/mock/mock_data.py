"""
Mock 数据生成器 - 基于 API 规范生成 Mock 响应
"""

import json
import random
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any


class MockLogisticsAPI:
    """物流 API 的 Mock 实现"""

    def __init__(self):
        self.fake_tracking_data = self._generate_fake_tracking_data()
        self.fake_channels = self._generate_fake_channels()

    def _generate_fake_tracking_data(self) -> Dict[str, dict]:
        """生成一些预设的追踪数据"""
        return {
            "12345": {
                "systemnumber": "SYS2024010001",
                "waybillnumber": "TRACK12345CN",
                "tracknumber": "1Z999AA10123456784",
                "orderstatus": "InTransit",
                "orderstatusName": "运输中",
                "trackItems": [
                    {
                        "trackdate": "2024-01-15 14:30:00",
                        "trackdate_utc8": "2024-01-15 22:30:00",
                        "location": "Shenzhen, China",
                        "info": "包裹已发出",
                        "responsecode": "OT001"
                    },
                    {
                        "trackdate": "2024-01-16 08:20:00",
                        "trackdate_utc8": "2024-01-16 16:20:00",
                        "location": "Hong Kong",
                        "info": "到达转运中心",
                        "responsecode": "OT001"
                    },
                    {
                        "trackdate": "2024-01-17 18:45:00",
                        "trackdate_utc8": "2024-01-18 02:45:00",
                        "location": "Los Angeles, US",
                        "info": "清关中",
                        "responsecode": "OT001"
                    }
                ]
            },
            "TEST001": {
                "systemnumber": "SYS2024010002",
                "waybillnumber": "TRACKTEST01CN",
                "tracknumber": "1Z999AA10123456785",
                "orderstatus": "Sign",
                "orderstatusName": "已签收",
                "trackItems": [
                    {
                        "trackdate": "2024-01-10 09:00:00",
                        "trackdate_utc8": "2024-01-10 17:00:00",
                        "location": "Beijing, China",
                        "info": "包裹已发出",
                        "responsecode": "OT001"
                    },
                    {
                        "trackdate": "2024-01-12 15:30:00",
                        "trackdate_utc8": "2024-01-12 23:30:00",
                        "location": "New York, US",
                        "info": "已签收",
                        "responsecode": "OT001"
                    }
                ]
            }
        }

    def _generate_fake_channels(self) -> List[dict]:
        """生成假的渠道列表"""
        return [
            {
                "channelid": "HK_DHL",
                "channelname": "香港DHL",
                "country": "US",
                "description": "香港DHL快递 - 美国线路"
            },
            {
                "channelid": "CN_FEDEX",
                "channelname": "联邦快递",
                "country": "US",
                "description": "联邦快递 - 中国到美国"
            },
            {
                "channelid": "HK_UPS",
                "channelname": "香港UPS",
                "country": "US",
                "description": "UPS快递 - 香港转运"
            }
        ]

    def generate_track_response(
        self,
        tracking_number: str,
        tracking_type: str = "customernumber"
    ) -> dict:
        """
        生成追踪查询的 Mock 响应

        Args:
            tracking_number: 追踪号
            tracking_type: 追踪类型

        Returns:
            Mock 响应数据
        """
        # 检查是否有预设数据
        if tracking_number in self.fake_tracking_data:
            track_data = self.fake_tracking_data[tracking_number]
            return {
                "code": 0,
                "msg": "success",
                "data": [{
                    "searchNumber": tracking_number,
                    **track_data
                }]
            }

        # 返回未找到
        return {
            "code": 0,
            "msg": "success",
            "data": [{
                "searchNumber": tracking_number,
                "errormsg": "未找到该单号的物流信息"
            }]
        }

    def generate_order_response(
        self,
        order_data: dict,
        order_type: str = "draft"
    ) -> dict:
        """
        生成订单创建的 Mock 响应

        Args:
            order_data: 订单数据
            order_type: 订单类型 (draft 或 forecast)

        Returns:
            Mock 响应数据
        """
        customer_ref = order_data.get("customernumber1", "")

        # 模拟成功创建
        system_number = f"SYS{datetime.now().strftime('%y%m%d')}{random.randint(10000, 99999)}"
        waybill_number = f"WB{random.randint(100000, 999999)}"

        return {
            "code": 0,
            "msg": "success",
            "data": {
                "systemnumber": system_number,
                "waybillnumber": waybill_number,
                "customernumber1": customer_ref,
                "status": "draft" if order_type == "draft" else "forecast",
                "createtime": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
        }

    def generate_channel_list(self, dest_country: Optional[str] = None) -> dict:
        """
        生成渠道列表的 Mock 响应

        Args:
            dest_country: 目的国家代码

        Returns:
            Mock 响应数据
        """
        channels = self.fake_channels

        # 如果指定了国家，过滤渠道
        if dest_country:
            channels = [ch for ch in channels if ch["country"] == dest_country]

        return {
            "code": 0,
            "msg": "success",
            "data": channels
        }

    def generate_price_quote(
        self,
        channel_id: str,
        dest_country: str,
        weight_kg: float
    ) -> dict:
        """
        生成价格查询的 Mock 响应

        Args:
            channel_id: 渠道ID
            dest_country: 目的国家
            weight_kg: 重量

        Returns:
            Mock 响应数据
        """
        # 简单的价格计算逻辑
        base_price = 50.0
        weight_price = weight_kg * 15.0
        total_price = base_price + weight_price

        return {
            "code": 0,
            "msg": "success",
            "data": {
                "channelid": channel_id,
                "country": dest_country,
                "weight": weight_kg,
                "currency": "CNY",
                "freight": round(total_price, 2),
                "fuel_surcharge": round(total_price * 0.1, 2),
                "total": round(total_price * 1.1, 2)
            }
        }

    def generate_multi_channel_prices(
        self,
        dest_country: str,
        weight_kg: float
    ) -> dict:
        """
        生成多渠道价格对比的 Mock 响应

        Args:
            dest_country: 目的国家
            weight_kg: 重量

        Returns:
            Mock 响应数据
        """
        prices = []
        for channel in self.fake_channels:
            if channel["country"] == dest_country:
                price_data = self.generate_price_quote(
                    channel["channelid"],
                    dest_country,
                    weight_kg
                )
                prices.append({
                    "channel": channel,
                    "price": price_data["data"]
                })

        return {
            "code": 0,
            "msg": "success",
            "data": prices
        }

    def generate_generic_success(self, data: Any = None) -> dict:
        """生成通用成功响应"""
        return {
            "code": 0,
            "msg": "success",
            "data": data or {}
        }

    def generate_error(self, error_msg: str) -> dict:
        """生成错误响应"""
        return {
            "code": 1,
            "msg": error_msg,
            "data": None
        }


# 全局实例
_mock_api_instance: Optional[MockLogisticsAPI] = None


def get_mock_api() -> MockLogisticsAPI:
    """获取 MockLogisticsAPI 的全局实例（单例模式）"""
    global _mock_api_instance
    if _mock_api_instance is None:
        _mock_api_instance = MockLogisticsAPI()
    return _mock_api_instance
