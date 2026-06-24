"""
s01_cli_chatbot — 命令行入口

启动一个 while True 循环，持续读取用户输入并输出机器人回复。
输入 "exit" 或 "quit" 退出程序。
"""

import sys

from chatbot import ChatBot


def print_banner() -> None:
    """打印启动横幅和帮助信息"""
    print("=" * 50)
    print("  04EmotionBot — s01 CLI 聊天机器人")
    print("=" * 50)
    print("  命令说明：")
    print("    - 直接输入文字与机器人对话")
    print("    - 输入 'exit' 或 'quit' 退出程序")
    print("=" * 50)
    print()


def main() -> None:
    """主循环：持续读取用户输入，调用 ChatBot.reply() 并输出回复。"""
    bot = ChatBot()
    print_banner()

    while True:
        try:
            # 读取用户输入
            user_input: str = input("你：")
        except (EOFError, KeyboardInterrupt):
            # Ctrl+C / Ctrl+D 优雅退出
            print("\n机器人：再见！检测到退出信号，程序结束。")
            sys.exit(0)

        # 退出条件检测
        if user_input.strip().lower() in ("exit", "quit"):
            print("机器人：再见！期待下次和你聊天~")
            break

        # 空输入跳过
        if not user_input.strip():
            continue

        # 获取并输出机器人回复
        response: str = bot.reply(user_input)
        print(f"机器人：{response}")
        print()  # 空行分隔，提升可读性


if __name__ == "__main__":
    main()
