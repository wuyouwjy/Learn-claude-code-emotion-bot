"""
s03_emotion_chatbot — 命令行入口（情感增强版）

支持三种运行模式：
  - mock（默认）：模拟 LLM 返回 + 规则情感检测
  - api        ：调用 DeepSeek 大模型 + 规则情感检测

用法：
  python main.py              # mock 模式
  python main.py --api        # API 模式（需要 API Key 环境变量）
  python main.py --mock       # 显式指定 mock 模式
"""

import argparse
import sys

from emotion_chatbot import ChatBot
from emotion_detector import EmotionDetector


def print_banner(llm_mode: str, emotion_mode: str) -> None:
    """打印启动横幅和帮助信息。

    Args:
        llm_mode: LLM 运行模式（mock 或 api）。
        emotion_mode: 情感检测模式（rule 或 llm）。
    """
    mode_label: str = "🤖 API 模式（DeepSeek 大模型）" if llm_mode == "api" else "📦 Mock 模式（模拟 LLM）"
    emotion_label: str = "📋 规则匹配" if emotion_mode == "rule" else "🧠 LLM 分类"
    print("=" * 55)
    print("  04EmotionBot — s03 情感感知聊天机器人")
    print("=" * 55)
    print(f"  LLM 模式：{mode_label}")
    print(f"  情感检测：{emotion_label}")
    print("  命令说明：")
    print("    - 直接输入文字与机器人自由对话")
    print("    - 输入 'exit' 或 'quit' 退出程序")
    print("    - 输入 '!api' 尝试切换到 API 模式")
    print("    - 输入 '!mock' 切换回 Mock 模式")
    print("    - 输入 '!emotion off' 隐藏情感标签")
    print("    - 输入 '!emotion on' 显示情感标签")
    print("=" * 55)
    print()


def parse_args() -> argparse.Namespace:
    """解析命令行参数。

    Returns:
        argparse.Namespace: 解析后的命令行参数。
    """
    parser = argparse.ArgumentParser(
        description="04EmotionBot s03 — 情感感知聊天机器人"
    )
    parser.add_argument(
        "--api",
        action="store_true",
        dest="use_api",
        help="使用真实大模型 API（需要环境变量中的 API Key）",
    )
    parser.add_argument(
        "--mock",
        action="store_false",
        dest="use_api",
        help="使用模拟 LLM（默认模式）",
    )
    parser.set_defaults(use_api=False)
    return parser.parse_args()


def handle_emotion_command(cmd: str, bot: ChatBot) -> str:
    """处理情感相关的内置命令。

    Args:
        cmd: 去除叹号后的命令文本。
        bot: ChatBot 实例。

    Returns:
        str: 给用户的反馈消息。
    """
    parts: list[str] = cmd.strip().split()
    if len(parts) < 2:
        return "用法：!emotion on 或 !emotion off"

    action: str = parts[1].lower()
    if action == "on":
        bot.show_emotion = True
        return "情感标签显示：已开启 ✅"
    elif action == "off":
        bot.show_emotion = False
        return "情感标签显示：已关闭 ❌"
    else:
        return f"未知参数：{action}，可用参数：on / off"


def main() -> None:
    """主循环：情感感知的聊天交互。"""
    args = parse_args()

    # 根据命令行参数决定初始模式
    initial_llm_mode: str = "api" if args.use_api else "mock"
    # 情感检测默认使用规则模式（快速、无网络依赖）
    initial_emotion_mode: str = "rule"

    bot = ChatBot(llm_mode=initial_llm_mode, emotion_mode=initial_emotion_mode)
    print_banner(llm_mode=bot.current_llm_mode, emotion_mode=bot.current_emotion_mode)

    while True:
        try:
            # 读取用户输入
            user_input: str = input("你：")
        except (EOFError, KeyboardInterrupt):
            # Ctrl+C / Ctrl+D 优雅退出
            print("\n机器人：再见！检测到退出信号，程序结束。")
            sys.exit(0)

        # 退出条件检测
        stripped: str = user_input.strip()
        stripped_lower: str = stripped.lower()

        if stripped_lower in ("exit", "quit"):
            emotion: str = bot.emotion_detector.detect("再见")
            if emotion != EmotionDetector.NEUTRAL:
                print(f"[感知情绪：{EmotionDetector.emotion_cn_name(emotion)}]")
            if bot.current_llm_mode == "api":
                try:
                    farewell: str = bot.reply("请用一句话告别")
                    print(f"机器人：{farewell}")
                except Exception:
                    print("机器人：再见！期待下次和你聊天~")
            else:
                print("机器人：再见！期待下次和你聊天~")
            break

        # 空输入跳过
        if not stripped:
            continue

        # ── 内置命令 ──────────────────────────────────────────
        if stripped_lower.startswith("!"):
            command: str = stripped_lower[1:].strip()  # 去掉叹号

            if command == "api":
                success: bool = bot.switch_to_api()
                if success:
                    print(f"机器人：已切换到 API 模式！模型: {bot.llm.model}")
                else:
                    print("机器人：切换失败，请检查 API Key 和网络配置。")
                print()
                continue

            if command == "mock":
                bot.llm.mode = "mock"
                print("机器人：已切换回 Mock 模式。")
                print()
                continue

            if command.startswith("emotion"):
                feedback: str = handle_emotion_command(command, bot)
                print(f"机器人：{feedback}")
                print()
                continue

        # ── 获取并输出情感感知回复 ────────────────────────────
        response: str = bot.reply(user_input)
        print(f"机器人：{response}")
        print()  # 空行分隔，提升可读性


if __name__ == "__main__":
    main()
