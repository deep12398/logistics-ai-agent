"""
测试工具函数
"""

import pytest
from src.tools import tracking_tools, order_tools, query_tools


class TestTrackingTools:
    """测试追踪工具"""

    def test_track_shipment_single(self):
        """测试单个订单追踪"""
        result = tracking_tools.track_shipment("12345")

        assert result["code"] == 0
        assert result["msg"] == "success"
        assert len(result["data"]) > 0
        assert result["data"][0]["searchNumber"] == "12345"

    def test_track_shipment_multiple(self):
        """测试多个订单追踪"""
        result = tracking_tools.track_shipment(["12345", "TEST001"])

        assert result["code"] == 0
        assert len(result["data"]) == 2

    def test_track_shipment_not_found(self):
        """测试追踪不存在的订单"""
        result = tracking_tools.track_shipment("NOTFOUND")

        assert result["code"] == 0
        assert result["data"][0].get("errormsg") is not None

    def test_get_order_status(self):
        """测试获取订单状态"""
        result = tracking_tools.get_order_status("12345")

        assert result["code"] == 0
        assert "status" in result["data"]
        assert result["data"]["tracking_number"] == "12345"


class TestOrderTools:
    """测试订单工具"""

    def test_create_shipment_success(self):
        """测试成功创建订单"""
        result = order_tools.create_shipment(
            channel_id="HK_DHL",
            customer_ref="TEST_ORDER_001",
            dest_country="US",
            dest_city="Los Angeles",
            dest_zipcode="90001",
            consignee_name="John Doe",
            consignee_address="123 Main St",
            weight_kg=2.5,
            items=[{
                "cnname": "测试商品",
                "enname": "Test Product",
                "quantity": 1,
                "price": 10.0
            }]
        )

        assert result["code"] == 0
        assert result["msg"] == "success"
        assert "systemnumber" in result["data"]
        assert "waybillnumber" in result["data"]

    def test_create_shipment_invalid_weight(self):
        """测试无效重量"""
        result = order_tools.create_shipment(
            channel_id="HK_DHL",
            customer_ref="TEST",
            dest_country="US",
            dest_city="LA",
            dest_zipcode="90001",
            consignee_name="Test",
            consignee_address="Test",
            weight_kg=0,  # Invalid
            items=[{"test": "item"}]
        )

        assert result["code"] == 1
        assert "Weight" in result["msg"]

    def test_create_shipment_no_items(self):
        """测试没有物品的订单"""
        result = order_tools.create_shipment(
            channel_id="HK_DHL",
            customer_ref="TEST",
            dest_country="US",
            dest_city="LA",
            dest_zipcode="90001",
            consignee_name="Test",
            consignee_address="Test",
            weight_kg=1.0,
            items=[]  # Empty
        )

        assert result["code"] == 1
        assert "Items" in result["msg"]

    def test_delete_order(self):
        """测试删除订单"""
        result = order_tools.delete_order("TEST001")

        assert result["code"] == 0
        assert result["data"]["deleted"] is True

    def test_get_order_label(self):
        """测试获取标签"""
        result = order_tools.get_order_label("TEST001")

        assert result["code"] == 0
        assert "label_url" in result["data"]


class TestQueryTools:
    """测试查询工具"""

    def test_get_available_channels_all(self):
        """测试获取所有渠道"""
        result = query_tools.get_available_channels()

        assert result["code"] == 0
        assert len(result["data"]) > 0

    def test_get_available_channels_by_country(self):
        """测试按国家过滤渠道"""
        result = query_tools.get_available_channels(dest_country="US")

        assert result["code"] == 0
        assert all(ch["country"] == "US" for ch in result["data"])

    def test_calculate_shipping_cost(self):
        """测试计算运费"""
        result = query_tools.calculate_shipping_cost(
            channel_id="HK_DHL",
            dest_country="US",
            weight_kg=5.0
        )

        assert result["code"] == 0
        assert "freight" in result["data"]
        assert "total" in result["data"]
        assert result["data"]["total"] > 0

    def test_calculate_shipping_cost_with_dimensions(self):
        """测试带尺寸的运费计算"""
        result = query_tools.calculate_shipping_cost(
            channel_id="HK_DHL",
            dest_country="US",
            weight_kg=5.0,
            length_cm=30,
            width_cm=20,
            height_cm=15
        )

        assert result["code"] == 0
        assert "dimensions" in result["data"]
        assert "volume_weight_kg" in result["data"]
        assert "chargeable_weight_kg" in result["data"]

    def test_get_channel_prices(self):
        """测试多渠道价格对比"""
        result = query_tools.get_channel_prices(
            dest_country="US",
            weight_kg=5.0
        )

        assert result["code"] == 0
        assert len(result["data"]) > 0
        assert "channel" in result["data"][0]
        assert "price" in result["data"][0]

    def test_get_insurance_types(self):
        """测试获取投保类型"""
        result = query_tools.get_insurance_types()

        assert result["code"] == 0
        assert len(result["data"]) > 0

    def test_get_currency_list(self):
        """测试获取币别列表"""
        result = query_tools.get_currency_list()

        assert result["code"] == 0
        assert len(result["data"]) > 0
        assert any(c["code"] == "USD" for c in result["data"])


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
