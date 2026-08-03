"""
Logistics AI Agent - 物流 AI 代理
"""

from google.adk.agents.llm_agent import Agent
from ..tools import tracking_tools, order_tools, query_tools
from .prompts import LOGISTICS_AGENT_INSTRUCTION


def create_logistics_agent(
    model: str = "gemini-2.0-flash",
) -> Agent:
    """
    创建物流 AI Agent

    Args:
        model: 使用的模型名称，默认 gemini-2.0-flash
    Returns:
        Agent: 配置好的物流 Agent
    """

    # 定义所有可用工具
    tools = [
        # 物流追踪工具
        tracking_tools.track_shipment,
        tracking_tools.get_order_status,

        # 订单管理工具
        order_tools.create_shipment,
        order_tools.delete_order,
        order_tools.get_order_label,

        # 查询工具
        query_tools.get_available_channels,
        query_tools.calculate_shipping_cost,
        query_tools.get_channel_prices,
        query_tools.get_insurance_types,
        query_tools.get_currency_list,
    ]

    # 创建 Agent
    agent = Agent(
        model=model,
        name='logistics_agent',
        description='专业的跨境物流助手，处理订单管理、物流追踪和价格查询',
        instruction=LOGISTICS_AGENT_INSTRUCTION,
        tools=tools,
    )

    return agent
