"""
Coordinator Agent - 协调整个物流查询流程
"""

from google.adk.agents.llm_agent import Agent
from google.adk.runners import InMemoryRunner
from google.genai.types import Part, UserContent
from .api_selector_agent import create_api_selector_agent
from .request_builder_agent import create_request_builder_agent


async def process_logistics_query(user_query: str, use_mock: bool = True) -> dict:
    """
    处理物流查询的主流程（两阶段）

    Stage 1: API Selection
        - API Selector Agent 理解用户需求
        - 选择合适的 API
        - 加载完整 API 文档

    Stage 2: Request Construction & Execution
        - Request Builder Agent 接收完整 API 文档
        - 根据文档构造 HTTP 请求
        - 调用 API 获取结果

    Args:
        user_query (str): 用户的查询，如 "我想查询id为12345的订单"
        use_mock (bool): 是否使用 Mock 数据（默认 True）

    Returns:
        dict: 包含完整的处理结果
            {
                "user_query": "...",
                "stage1_api_selection": {
                    "selected_api": "track",
                    "reason": "...",
                    "api_spec": {...}
                },
                "stage2_request_execution": {
                    "request_body": {...},
                    "api_response": {...}
                },
                "final_response": "..."
            }
    """
    result = {
        "user_query": user_query,
        "use_mock": use_mock,
        "stages": {}
    }

    try:
        # ========== Stage 1: API Selection ==========
        print(f"\n{'='*60}")
        print("Stage 1: API Selection")
        print(f"{'='*60}")
        print(f"User Query: {user_query}\n")

        # 创建 API Selector Agent
        api_selector = create_api_selector_agent()

        # 创建 Runner 并运行
        runner = InMemoryRunner(agent=api_selector, app_name="logistics_agent")

        # Create session - generate a unique session_id
        import uuid
        session_id = str(uuid.uuid4())
        user_id = "test_user"

        session = await runner.session_service.create_session(
            app_name=runner.app_name,
            user_id=user_id,
            session_id=session_id
        )

        content = UserContent(parts=[Part(text=user_query)])

        # 收集响应
        selector_response = ""
        async for event in runner.run_async(
            user_id=session.user_id,
            session_id=session.id,
            new_message=content
        ):
            for part in event.content.parts:
                if hasattr(part, 'text') and part.text:
                    selector_response += part.text
                    print(part.text, end='', flush=True)

        print(f"\n\nAPI Selector Response:\n{selector_response}\n")

        result["stages"]["stage1_api_selection"] = {
            "agent": "API Selector",
            "response": selector_response
        }

        # 解析选中的 API（这里简化处理，实际需要从响应中提取）
        # 在真实场景中，Agent 应该调用 select_api 工具并返回结构化数据
        # 这里我们做一个简化：直接调用工具
        from ..tools.api_tools import select_api

        # 尝试从响应中提取 API 名称（简化版）
        # 实际中 Agent 会调用 select_api 并返回结果
        selected_api_name = extract_api_name_from_response(selector_response)

        if not selected_api_name:
            return {
                **result,
                "error": "Failed to select API",
                "message": "API Selector did not return a valid API name"
            }

        # 加载完整 API 文档
        api_selection_result = select_api(selected_api_name)

        if "error" in api_selection_result:
            return {
                **result,
                "error": api_selection_result["error"],
                "message": api_selection_result.get("message", "")
            }

        api_spec = api_selection_result["api_spec"]
        print(f"✓ Selected API: {selected_api_name}")
        print(f"✓ API Spec Loaded: {api_spec.get('display_name')}\n")

        result["stages"]["stage1_api_selection"]["selected_api"] = selected_api_name
        result["stages"]["stage1_api_selection"]["api_spec_loaded"] = True

        # ========== Stage 2: Request Construction & Execution ==========
        print(f"{'='*60}")
        print("Stage 2: Request Construction & Execution")
        print(f"{'='*60}\n")

        # 创建 Request Builder Agent（动态注入 API 文档）
        request_builder = create_request_builder_agent(
            api_spec=api_spec,
            user_query=user_query
        )

        # 创建 Runner 并运行
        builder_runner = InMemoryRunner(agent=request_builder, app_name="logistics_agent")

        # Create session
        builder_session_id = str(uuid.uuid4())
        builder_user_id = "test_user"

        builder_session = await builder_runner.session_service.create_session(
            app_name=builder_runner.app_name,
            user_id=builder_user_id,
            session_id=builder_session_id
        )

        builder_content = UserContent(parts=[Part(text=user_query)])

        # 收集响应
        builder_response = ""
        async for event in builder_runner.run_async(
            user_id=builder_session.user_id,
            session_id=builder_session.id,
            new_message=builder_content
        ):
            for part in event.content.parts:
                if hasattr(part, 'text') and part.text:
                    builder_response += part.text
                    print(part.text, end='', flush=True)

        print(f"\n\nRequest Builder Response:\n{builder_response}\n")

        result["stages"]["stage2_request_execution"] = {
            "agent": "Request Builder",
            "response": builder_response
        }

        result["final_response"] = builder_response
        result["success"] = True

        print(f"{'='*60}")
        print("✓ Query Processing Complete")
        print(f"{'='*60}\n")

        return result

    except Exception as e:
        return {
            **result,
            "error": str(e),
            "success": False
        }


def extract_api_name_from_response(response: str) -> str:
    """
    从 Agent 响应中提取 API 名称（简化版）

    在实际场景中，Agent 应该返回结构化数据。
    这里做简单的文本匹配作为 fallback。

    Args:
        response: Agent 的文本响应

    Returns:
        str: API 名称，如 "track", "createOrder"
    """
    # 常见的 API 名称
    api_names = [
        "track", "createOrder", "createFbaOrder", "label", "Express",
        "delete", "waybillnumber", "pageOrders", "orderAnnexs",
        "orderRecSheets", "searchChannelPrice", "orderAmt", "orderVolume",
        "orderPickup", "equipReceipt", "uploadBoxPicture", "channel",
        "insurance", "productType", "declareType", "destination",
        "currency", "termsofsalecode", "exportreasoncode", "price",
        "dataPush", "receivePlatformData"
    ]

    response_lower = response.lower()

    # 尝试匹配 API 名称
    for api_name in api_names:
        if api_name.lower() in response_lower:
            return api_name

    # 如果找不到，返回 None
    return None


# 创建一个简化的协调器函数（直接使用，不需要 Agent）
def query_logistics_simple(user_query: str, use_mock: bool = True) -> dict:
    """
    简化版本：直接协调两个阶段，不使用额外的 Coordinator Agent

    Args:
        user_query: 用户查询
        use_mock: 是否使用 Mock

    Returns:
        dict: 处理结果
    """
    import asyncio
    return asyncio.run(process_logistics_query(user_query, use_mock=use_mock))
