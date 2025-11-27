#!/usr/bin/env python3
"""
物流 AI Agent 系统 - 主程序入口
"""

import os
import sys
from dotenv import load_dotenv
from src.agent.logistics_agent import create_logistics_agent


def print_banner():
    """打印欢迎横幅"""
    banner = """
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║           🚚  物流 AI Agent 系统  📦                          ║
║                                                              ║
║           Logistics AI Agent powered by Google ADK           ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝

可以帮您：
  ✓ 查询订单物流状态和轨迹
  ✓ 创建新的物流订单
  ✓ 查询运费报价和渠道对比
  ✓ 获取渠道和基础数据信息

示例查询：
  - "Check the shipping status for order #12345"
  - "Create a shipment from Shenzhen to Los Angeles"
  - "How much to ship 5kg to New York?"
  - "What channels are available to the US?"

命令：
  - 'quit' 或 'exit' - 退出系统
  - 'help' - 显示帮助信息
  - 'clear' - 清屏

---
"""
    print(banner)


def print_help():
    """打印帮助信息"""
    help_text = """
📖 帮助信息

## 支持的查询类型：

1. 物流追踪查询
   - "Track order #12345"
   - "What's the status of my shipment TEST001?"
   - "Show me tracking info for 12345"

2. 创建订单
   - "Create a new shipment to Los Angeles"
   - "I want to ship something to New York"

3. 价格查询
   - "How much for 5kg to US?"
   - "Calculate shipping cost for 10kg to UK"
   - "Compare prices to Japan"

4. 渠道查询
   - "What channels are available?"
   - "Show me shipping options to Europe"

## 注意事项：
- 这是演示系统，所有数据都是 Mock 数据
- 需要 Google API Key 才能使用（设置在 .env 文件中）
- 系统会智能理解您的需求并调用相应的 API

---
"""
    print(help_text)


def main():
    """主函数"""
    # 加载环境变量
    load_dotenv()

    # 检查 API Key
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key or api_key == "your_gemini_api_key_here":
        print("❌ 错误：未找到有效的 GOOGLE_API_KEY")
        print("\n请按以下步骤配置：")
        print("1. 复制 .env.example 到 .env")
        print("2. 在 https://aistudio.google.com/app/apikey 获取 API Key")
        print("3. 在 .env 文件中设置 GOOGLE_API_KEY\n")
        sys.exit(1)

    # 打印欢迎横幅
    print_banner()

    try:
        # 创建 Agent
        print("🔄 正在初始化 AI Agent...")
        agent = create_logistics_agent()
        print("✅ AI Agent 已就绪！\n")

    except Exception as e:
        print(f"❌ 初始化失败: {str(e)}")
        sys.exit(1)

    # 交互式命令行循环
    while True:
        try:
            # 获取用户输入
            user_input = input("\n💬 您: ").strip()

            # 处理命令
            if not user_input:
                continue

            if user_input.lower() in ['quit', 'exit', 'q']:
                print("\n👋 再见！感谢使用物流 AI Agent 系统。\n")
                break

            if user_input.lower() == 'help':
                print_help()
                continue

            if user_input.lower() == 'clear':
                os.system('clear' if os.name == 'posix' else 'cls')
                print_banner()
                continue

            # 调用 Agent 处理查询
            print("\n🤖 Agent: ", end="", flush=True)

            try:
                response = agent.run(user_input)
                print(response)

            except Exception as e:
                print(f"\n❌ 处理错误: {str(e)}")
                print("请尝试重新表述您的问题，或输入 'help' 查看帮助。")

        except KeyboardInterrupt:
            print("\n\n👋 检测到中断信号，正在退出...")
            break

        except Exception as e:
            print(f"\n❌ 意外错误: {str(e)}")
            continue


if __name__ == "__main__":
    main()
