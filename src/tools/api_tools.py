"""
API 工具 - 用于 Multi-Agent 架构
"""

import os
import json
import requests
from typing import Dict, List, Optional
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
        # Agent 看到 27 个 API 的简短描述，选择最合适的
    """
    # 加载 API 汇总列表
    summary_file = Path("docs/api_specs/_api_summary_list.json")

    if not summary_file.exists():
        return {
            "error": "API summary list not found",
            "message": "Please run scripts/fetch_api_docs.py first"
        }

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
        return {
            "error": f"API '{api_name}' not found",
            "available_apis": [api["api_name"] for api in get_api_list()],
            "message": f"Available APIs: {', '.join([api['api_name'] for api in get_api_list()[:5]])}..."
        }

    with open(spec_file, 'r', encoding='utf-8') as f:
        api_spec = json.load(f)

    return {
        "status": "success",
        "message": f"API '{api_name}' selected. Full specification loaded.",
        "api_spec": api_spec,
        "next_step": "Use call_api to execute the HTTP request"
    }


def call_api(api_name: str, request_body: str):
    """
    调用物流 API（真实 HTTP 请求）

    这是一个通用的 HTTP 调用工具，支持所有 27 个物流 API。
    它会：
    1. 加载 API 规范获取端点 URL
    2. 添加认证信息（如果未提供）
    3. 发送 HTTP 请求
    4. 返回响应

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
    import json

    # 如果 request_body 是字符串，解析为 dict
    if isinstance(request_body, str):
        try:
            request_body = json.loads(request_body)
        except json.JSONDecodeError:
            return json.dumps({
                "error": "Invalid JSON in request_body",
                "message": "Please provide valid JSON string"
            })

    use_mock = True  # 默认使用 Mock
    # 1. 加载 API 规范
    spec_file = Path(f"docs/api_specs/{api_name}.json")

    if not spec_file.exists():
        return json.dumps({
            "error": f"API '{api_name}' not found",
            "message": "Please check the API name"
        })

    with open(spec_file, 'r', encoding='utf-8') as f:
        api_spec = json.load(f)

    # 2. 获取端点信息
    if not api_spec.get('endpoints') or len(api_spec['endpoints']) == 0:
        return json.dumps({
            "error": "No endpoint found in API specification",
            "api_name": api_name
        })

    endpoint = api_spec['endpoints'][0]['url']
    method = api_spec.get('method', 'POST')

    # 3. 添加认证信息（如果请求体中没有）
    if 'authorization' not in request_body:
        # 从环境变量或配置读取
        auth_code = os.getenv('LOGISTICS_API_CODE', 'DEMO_CODE')
        auth_token = os.getenv('LOGISTICS_API_TOKEN', 'demo-token-12345')

        request_body['authorization'] = {
            'code': auth_code,
            'token': auth_token
        }

    # 4. 决定是 Mock 还是真实调用
    if use_mock:
        # Mock 模式：使用本地 Mock 数据
        from ..mock.mock_data import get_mock_api
        mock_api = get_mock_api()

        # 根据 API 类型返回 Mock 数据
        result = None
        if api_name == "track":
            tracking_numbers = request_body.get('datas', {}).get('customernumber', [])
            if tracking_numbers:
                result = mock_api.generate_track_response(tracking_numbers[0], 'customernumber')

        elif api_name == "createOrder":
            order_data = request_body.get('datas', [{}])[0].get('order', {})
            result = mock_api.generate_order_response(order_data)

        elif api_name == "channel":
            dest_country = request_body.get('datas', {}).get('countrycode')
            result = mock_api.generate_channel_list(dest_country)

        else:
            # 通用 Mock 响应
            result = mock_api.generate_generic_success({
                "message": f"Mock response for {api_name}",
                "request_received": request_body
            })

        return json.dumps(result, ensure_ascii=False)

    else:
        # 真实 API 调用
        try:
            response = requests.request(
                method=method,
                url=endpoint,
                json=request_body,
                headers={
                    'Content-Type': 'application/json',
                    'User-Agent': 'LogisticsAIAgent/1.0'
                },
                timeout=30
            )

            # 检查响应状态
            response.raise_for_status()

            return json.dumps(response.json(), ensure_ascii=False)

        except requests.exceptions.RequestException as e:
            return json.dumps({
                "error": "API call failed",
                "message": str(e),
                "endpoint": endpoint,
                "suggestion": "Try with use_mock=True for testing"
            })
