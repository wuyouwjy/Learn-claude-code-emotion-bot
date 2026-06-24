"""
s02_llm_chatbot — 命令行入口（LLM 升级版）

支持两种运行模式：
  - mock（默认）：模拟 LLM 返回，无需网络
  - api        ：调用 DeepSeek 大模型，需要正确的环境变量配置

用法：
  python main.py              # mock 模式
  python main.py --api        # API 模式（需要 ANTHROPIC_AUTH_TOKEN）
  python main.py --mock       # 显式指定 mock 模式
"""

import argparse
import sys

from llm_chatbot import ChatBot


def print_banner(mode: str) -> None:
    """打印启动横幅和帮助信息。

    Args:
        mode: 当前运行模式（mock 或 api）。
    """
    mode_label: str = "🤖 API 模式（DeepSeek 大模型）" if mode == "api" else "📦 Mock 模式（模拟 LLM）"
    print("=" * 50)
    print("  04EmotionBot — s02 LLM 聊天机器人")
    print("=" * 50)
    print(f"  运行模式：{mode_label}")
    print("  命令说明：")
    print("    - 直接输入文字与机器人自由对话")
    print("    - 输入 'exit' 或 'quit' 退出程序")
    print("    - 输入 '!api' 尝试切换到 API 模式")
    print("    - 输入 '!mock' 切换回 Mock 模式")
    print("=" * 50)
    print()


def parse_args() -> argparse.Namespace:
    """解析命令行参数。

    Returns:
        argparse.Namespace: 解析后的命令行参数。
    """
    parser = argparse.ArgumentParser(
        description="04EmotionBot s02 — LLM 聊天机器人"
    )
    parser.add_argument(
        "--api",
        action="store_true",
        dest="use_api",
        help="使用真实大模型 API（需要 ANTHROPIC_AUTH_TOKEN 环境变量）",
    )
    parser.add_argument(
        "--mock",
        action="store_false",
        dest="use_api",
        help="使用模拟 LLM（默认模式）",
    )
    # 默认值：mock 模式
    parser.set_defaults(use_api=False)
    return parser.parse_args()


def main() -> None:
    """主循环：LLM 驱动的聊天交互。"""
    args = parse_args()

    # 根据命令行参数决定初始模式
    initial_mode: str = "api" if args.use_api else "mock"
    bot = ChatBot(mode=initial_mode)
    print_banner(mode=bot.current_mode)

    while True:
        try:
            # 读取用户输入
            user_input: str = input("你：")
        except (EOFError, KeyboardInterrupt):
            # Ctrl+C / Ctrl+D 优雅退出
            print("\n机器人：再见！检测到退出信号，程序结束。")
            sys.exit(0)

        # 退出条件检测
        stripped: str = user_input.strip().lower()
        if stripped in ("exit", "quit"):
            if bot.current_mode == "api":
                try:
                    farewell: str = bot.reply("请用一句话告别")
                    print(f"机器人：{farewell}")
                except Exception:
                    print("机器人：再见！期待下次和你聊天~")
            else:
                print("机器人：再见！期待下次和你聊天~")
            break

        # 空输入跳过
        if not user_input.strip():
            continue

        # ── 内置命令 ──────────────────────────────────────────
        if stripped == "!api":
            success: bool = bot.switch_to_api()
            if success:
                print(f"机器人：已切换到 API 模式！模型: {bot.llm.model}")
            else:
                print("机器人：切换失败，请检查 API Key 和网络配置。")
            print()
            continue

        if stripped == "!mock":
            bot.llm.mode = "mock"
            print("机器人：已切换回 Mock 模式。")
            print()
            continue

        # 获取并输出机器人回复
        response: str = bot.reply(user_input)
        print(f"机器人：{response}")
        print()  # 空行分隔，提升可读性


if __name__ == "__main__":
    main()
