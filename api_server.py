#!/usr/bin/env python3
"""
物流 AI Agent HTTP 接口

提供 RESTful API 接口，接收用户查询并返回处理结果
"""

import os
from datetime import datetime
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 导入 coordinator
from src.agent.coordinator_agent import query_logistics_simple

# 创建 Flask 应用
app = Flask(__name__)
CORS(app)  # 允许跨域请求


@app.route('/', methods=['GET'])
def index():
    """
    首页 - API 说明
    """
    return jsonify({
        "service": "Logistics AI Agent API",
        "version": "1.0.0",
        "endpoints": {
            "/query": {
                "method": "POST",
                "description": "查询物流信息",
                "parameters": {
                    "query": "用户查询（文本或语音转文本）",
                    "use_mock": "是否使用 Mock 数据（可选，默认 true）"
                }
            },
            "/health": {
                "method": "GET",
                "description": "健康检查"
            },
            "/apis": {
                "method": "GET",
                "description": "获取所有可用 API 列表"
            }
        },
        "example": {
            "request": {
                "method": "POST",
                "url": "/query",
                "body": {
                    "query": "我想查询id为12345的订单"
                }
            }
        }
    })


@app.route('/health', methods=['GET'])
def health():
    """
    健康检查端点
    """
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "google_api_key_configured": bool(os.getenv('GOOGLE_API_KEY'))
    })


@app.route('/apis', methods=['GET'])
def list_apis():
    """
    获取所有可用的物流 API 列表
    """
    from src.tools.api_tools import get_api_list

    try:
        api_list = get_api_list()
        return jsonify({
            "success": True,
            "count": len(api_list),
            "apis": api_list
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/query', methods=['POST'])
def query():
    """
    主查询端点 - 接收用户查询并返回 AI Agent 处理结果

    请求格式：
    {
        "query": "我想查询id为12345的订单",
        "use_mock": true  // 可选，默认 true
    }

    响应格式：
    {
        "success": true,
        "user_query": "...",
        "stages": {
            "stage1_api_selection": {...},
            "stage2_request_execution": {...}
        },
        "final_response": "...",
        "timestamp": "...",
        "processing_time_ms": 1234
    }
    """
    start_time = datetime.now()

    # 获取请求数据
    data = request.get_json()

    if not data or 'query' not in data:
        return jsonify({
            "success": False,
            "error": "Missing 'query' parameter",
            "example": {
                "query": "我想查询id为12345的订单"
            }
        }), 400

    user_query = data['query']
    use_mock = data.get('use_mock', True)  # 默认使用 Mock

    try:
        # 检查 API Key
        if not os.getenv('GOOGLE_API_KEY'):
            return jsonify({
                "success": False,
                "error": "GOOGLE_API_KEY not configured",
                "message": "Please set GOOGLE_API_KEY in .env file"
            }), 500

        # 处理查询
        result = query_logistics_simple(user_query, use_mock=use_mock)

        # 计算处理时间
        end_time = datetime.now()
        processing_time_ms = int((end_time - start_time).total_seconds() * 1000)

        # 添加时间戳和处理时间
        result["timestamp"] = end_time.isoformat()
        result["processing_time_ms"] = processing_time_ms

        return jsonify(result)

    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e),
            "user_query": user_query,
            "timestamp": datetime.now().isoformat()
        }), 500


@app.route('/query/stream', methods=['POST'])
def query_stream():
    """
    流式查询端点（未来扩展）

    支持服务器推送事件（Server-Sent Events），实时返回 Agent 的处理进度
    """
    return jsonify({
        "error": "Streaming not implemented yet",
        "message": "Use /query endpoint for non-streaming queries"
    }), 501


if __name__ == '__main__':
    # 检查配置
    if not os.getenv('GOOGLE_API_KEY'):
        print("\n⚠️  Warning: GOOGLE_API_KEY not set!")
        print("Please configure .env file with your Google API Key\n")

    # 启动服务器
    port = int(os.getenv('PORT', 8000))
    debug = os.getenv('DEBUG', 'true').lower() == 'true'

    print(f"""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║           🚚  物流 AI Agent HTTP 服务  📦                      ║
║                                                              ║
║           Listening on http://0.0.0.0:{port}                  ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝

Endpoints:
  GET  /              - API documentation
  GET  /health        - Health check
  GET  /apis          - List all available APIs
  POST /query         - Query logistics information

Example:
  curl -X POST http://localhost:{port}/query \\
       -H "Content-Type: application/json" \\
       -d '{{"query": "我想查询id为12345的订单"}}'

Press Ctrl+C to stop the server
""")

    app.run(
        host='0.0.0.0',
        port=port,
        debug=debug
    )
