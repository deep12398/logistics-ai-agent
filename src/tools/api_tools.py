"""
API 工具 - 用于 Multi-Agent 架构
"""

import json
from typing import Dict, List
from pathlib import Path


def get_api_list() -> List[Dict[str, str]]:
    """
    获取所有 API 的简短列表（用于第一阶段 API 选择）

    Returns:
        list: [
            {
                "api_name": "track",
                "display_name": "查询轨迹 Track",
                "description": "通过此接口可查询系统运单的轨迹信息"
            },
            ...
        ]

    Example:
        # API Selector Agent 使用此工具查看所有可用 API
        api_list = get_api_list()
        # Agent 看到 26 个 API 的简短描述，选择最合适的
    """
    # 加载 API 汇总列表
    summary_file = Path("docs/api_specs/_api_summary_list.json")

    if not summary_file.exists():
        raise FileNotFoundError(
            "API summary list not found. Run scripts/fetch_api_docs.py first."
        )

    with open(summary_file, 'r', encoding='utf-8') as f:
        api_list = json.load(f)

    return api_list


def select_api(api_name: str) -> Dict:
    """
    选择一个 API 并返回其完整文档（用于第二阶段请求构造）

    这个工具会加载指定 API 的完整 JSON 规范，包括：
    - 端点地址
    - 请求方法
    - 参数详情
    - 请求示例
    - 响应格式

    Args:
        api_name (str): API 名称，如 "track", "createOrder"

    Returns:
        dict: 完整的 API 规范
            {
                "api_name": "track",
                "display_name": "查询轨迹 Track",
                "description": "...",
                "endpoints": [...],
                "method": "POST",
                "request_params": [...],
                "response_fields": [...],
                "request_example": "...",
                "response_example": "..."
            }

    Example:
        # API Selector Agent 选择了 "track" API
        api_spec = select_api("track")

        # Request Builder Agent 会接收这个完整文档
        # 并根据文档构造 HTTP 请求
    """
    # 加载指定 API 的完整规范
    spec_file = Path(f"docs/api_specs/{api_name}.json")

    if not spec_file.exists():
        available_apis = [api["api_name"] for api in get_api_list()]
        return {
            "error": f"API '{api_name}' not found",
            "available_apis": available_apis,
            "message": f"Available APIs: {', '.join(available_apis[:5])}..."
        }

    with open(spec_file, 'r', encoding='utf-8') as f:
        api_spec = json.load(f)

    return {
        "status": "success",
        "message": f"API '{api_name}' selected. Full specification loaded.",
        "api_spec": api_spec,
        "next_step": "Use call_api to execute the local mock request"
    }


def call_api(api_name: str, request_body: str):
    """
    根据物流 API 规范执行本地 Mock 调用。

    这是一个面向原型验证的通用工具。它根据 API 名称加载规范，并将请求交给
    本地 Mock 适配器；当前仓库不发送真实物流 API 请求。
    它会：
    1. 验证 API 规范存在
    2. 解析请求体
    3. 路由到本地 Mock 行为
    4. 返回结构化响应

    Args:
        api_name: API 名称（如 "track", "createOrder"）
        request_body: 请求体的 JSON 字符串，根据 API 文档构造。
            示例：'{"datas": {"customernumber": ["12345"]}}'

    Returns:
        API 响应的 JSON 字符串

    Example:
        response = call_api(
            api_name="track",
            request_body='{"datas": {"customernumber": ["12345"]}}'
        )
    """
    # 如果 request_body 是字符串，解析为 dict
    if isinstance(request_body, str):
        try:
            request_body = json.loads(request_body)
        except json.JSONDecodeError:
            return json.dumps({
                "error": "Invalid JSON in request_body",
                "message": "Please provide valid JSON string"
            })

    # 加载 API 规范，确保 Agent 选择的是已知接口。
    spec_file = Path(f"docs/api_specs/{api_name}.json")

    if not spec_file.exists():
        return json.dumps({
            "error": f"API '{api_name}' not found",
            "message": "Please check the API name"
        })

    from ..mock.mock_data import get_mock_api

    mock_api = get_mock_api()
    if api_name == "track":
        tracking_numbers = request_body.get('datas', {}).get('customernumber', [])
        if tracking_numbers:
            result = mock_api.generate_track_response(tracking_numbers[0], 'customernumber')
        else:
            result = mock_api.generate_generic_success({"message": "No tracking number supplied"})
    elif api_name == "createOrder":
        order_data = request_body.get('datas', [{}])[0].get('order', {})
        result = mock_api.generate_order_response(order_data)
    elif api_name == "channel":
        dest_country = request_body.get('datas', {}).get('countrycode')
        result = mock_api.generate_channel_list(dest_country)
    else:
        result = mock_api.generate_generic_success({
            "message": f"Mock response for {api_name}",
            "request_received": request_body
        })

    return json.dumps(result, ensure_ascii=False)
