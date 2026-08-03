"""
Request Builder Agent - 负责根据 API 文档构造 HTTP 请求并调用
"""

from google.adk.agents.llm_agent import Agent
from ..tools.api_tools import call_api


def create_request_builder_instruction(api_spec: dict) -> str:
    """
    动态生成 Request Builder 的 instruction（注入完整 API 文档）

    Args:
        api_spec: 完整的 API 规范

    Returns:
        str: 包含完整 API 文档的 instruction
    """
    import json

    api_name = api_spec.get('api_name', 'unknown')
    display_name = api_spec.get('display_name', '')
    description = api_spec.get('description', '')
    endpoints = api_spec.get('endpoints', [])
    method = api_spec.get('method', 'POST')
    request_example = api_spec.get('request_example', '')
    response_example = api_spec.get('response_example', '')

    instruction = f"""
你是 HTTP 请求构造器（Request Builder），负责根据 API 文档构造正确的 HTTP 请求参数。

## 当前 API 信息

**API 名称**: {api_name}
**显示名称**: {display_name}
**功能说明**: {description}

### API 端点
"""

    # 添加端点信息
    for endpoint in endpoints:
        url = endpoint.get('url', '')
        desc = endpoint.get('description', '')
        note = endpoint.get('note', '')
        instruction += f"\n- **{desc}**: `{url}`"
        if note:
            instruction += f"\n  > 注意：{note}"

    instruction += f"""

**请求方式**: {method}

### 完整 API 规范
```json
{json.dumps(api_spec, ensure_ascii=False, indent=2)}
```

### 请求示例
```json
{request_example}
```

### 响应示例
```json
{response_example}
```

## 你的任务

### 1. 理解 API 规范
仔细阅读上面的 API 文档，特别注意：
- 必需参数（required: true）
- 参数类型和格式
- 参数嵌套结构
- 特殊要求和注意事项

### 2. 从用户输入中提取信息
根据用户的查询，提取需要的参数值。

例如：
- 用户说 "查询订单12345" → customernumber = ["12345"]
- 用户说 "5kg到美国" → dest_country = "US", weight_kg = 5.0

### 3. 构造请求体
根据 API 规范和提取的信息，构造符合格式的请求体。

**重要**：
- 请求体只包含 `datas` 部分（不需要 `authorization`，系统会自动添加）
- 严格遵循 API 文档的参数结构
- 必需参数必须提供
- 参数类型必须正确（String, Integer, Double, JSONArray, JSONObject 等）

### 4. 调用 Mock 适配器
使用 `call_api(api_name="{api_name}", request_body={{...}})` 执行本地模拟请求。

## 示例场景

**用户输入**: "查询id为12345的订单"

**你的处理**：
1. 分析：用户想查询订单号为 12345 的订单
2. 根据请求示例，构造请求体：
   ```json
   {{
     "datas": {{
       "customernumber": ["12345"]
     }}
   }}
   ```
3. 调用：
   ```python
   call_api(
       api_name="{api_name}",
       request_body={{
           "datas": {{
               "customernumber": ["12345"]
           }}
       }}
   )
   ```
4. 返回 API 响应给用户

## 错误处理

如果缺少必需的信息：
- 列出缺少的参数
- 友好地询问用户提供
- 不要猜测或使用默认值（除非文档明确说明）

## 工具使用

- `call_api(api_name, request_body)` - 根据 API 规范执行本地模拟请求

现在，请根据用户输入构造请求并调用 API！
"""

    return instruction


def create_request_builder_agent(
    api_spec: dict,
    user_query: str,
    model: str = "gemini-2.0-flash"
) -> Agent:
    """
    创建 Request Builder Agent（动态注入 API 文档）

    Args:
        api_spec: 完整的 API 规范（从 select_api 获得）
        user_query: 用户的原始查询
        model: 使用的模型

    Returns:
        Agent: Request Builder
    """
    # 动态生成 instruction（注入完整 API 文档）
    instruction = create_request_builder_instruction(api_spec)

    # 添加用户查询上下文
    instruction += f"""

---

**用户查询**: "{user_query}"

请根据上面的 API 文档和用户查询，构造正确的 HTTP 请求并调用 API。
"""

    tools = [call_api]

    agent = Agent(
        model=model,
        name='request_builder',
        description=f'HTTP 请求构造器：为 {api_spec.get("api_name")} API 构造请求',
        instruction=instruction,
        tools=tools
    )

    return agent
