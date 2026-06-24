"""
s04_persona_chatbot — 命令行入口（人格增强版）

支持的功能：
  - mock / api 双模式
  - 情感感知回复
  - 人格选择（自动 / 手动切换）
  - 情感标签 + 人格标签展示

用法：
  python main.py              # mock 模式
  python main.py --api        # API 模式（需要 API Key）
  python main.py --mock       # 显式 mock 模式
"""

import argparse
import sys

from persona import Persona
from persona_chatbot import ChatBot
from persona_emotion_detector import EmotionDetector


def print_banner(llm_mode: str, persona_name: str, emotion_mode: str, auto_persona: bool) -> None:
    """打印启动横幅。

    Args:
        llm_mode: LLM 运行模式。
        persona_name: 当前人格名称。
        emotion_mode: 情感检测模式。
        auto_persona: 是否自动选择人格。
    """
    mode_label: str = "🤖 API（DeepSeek）" if llm_mode == "api" else "📦 Mock"
    persona_mode: str = "🔄 自动切换" if auto_persona else "🔒 手动固定"
    emotion_label: str = "📋 规则匹配" if emotion_mode == "rule" else "🧠 LLM 分类"
    print("=" * 60)
    print("  04EmotionBot — s04 人格情感聊天机器人")
    print("=" * 60)
    print(f"  LLM 模式    : {mode_label}")
    print(f"  情感检测    : {emotion_label}")
    print(f"  当前人格    : {persona_name}")
    print(f"  人格模式    : {persona_mode}")
    print("  命令说明：")
    print("    - 直接输入文字与机器人自由对话")
    print("    - 'exit' / 'quit' 退出")
    print("    - '!api' / '!mock' 切换 LLM 模式")
    print("    - '!persona list' 列出所有人格")
    print("    - '!persona auto' 切换自动人格选择")
    print("    - '!persona 温柔陪伴型' 手动指定人格")
    print("    - '!emotion on/off' 显示/隐藏情感标签")
    print("    - '!persona_show on/off' 显示/隐藏人格标签")
    print("=" * 60)
    print()


def parse_args() -> argparse.Namespace:
    """解析命令行参数。"""
    parser = argparse.ArgumentParser(description="04EmotionBot s04 — 人格情感聊天机器人")
    parser.add_argument("--api", action="store_true", dest="use_api",
                        help="使用真实大模型 API")
    parser.add_argument("--mock", action="store_false", dest="use_api",
                        help="使用模拟 LLM（默认）")
    parser.set_defaults(use_api=False)
    return parser.parse_args()


def handle_persona_command(cmd: str, bot: ChatBot) -> str:
    """处理人格相关命令。

    Args:
        cmd: 去除叹号后的命令文本。
        bot: ChatBot 实例。

    Returns:
        str: 反馈信息。
    """
    parts: list[str] = cmd.strip().split(maxsplit=1)

    if len(parts) < 2:
        return (
            "用法：\n"
            "  !persona list              — 列出所有人格\n"
            "  !persona auto              — 自动切换人格\n"
            "  !persona 温柔陪伴型        — 手动指定人格\n"
            "  !persona 理性分析型        — 手动指定人格\n"
            "  !persona 傲娇型            — 手动指定人格"
        )

    action: str = parts[1].strip()

    if action == "list":
        lines: list[str] = ["可用人格："]
        for i, p in enumerate(bot.list_personas(), 1):
            marker: str = " ← 当前" if p.name == bot.current_persona.name else ""
            lines.append(f"  {i}. {p.emoji} {p.name}（{p.style}）{marker}")
        return "\n".join(lines)

    if action == "auto":
        bot.set_auto_persona()
        return "人格模式：已切换到 🔄 自动选择（根据情绪自动切换人格）"

    # 尝试按名称设置人格
    success: bool = bot.set_persona(action)
    if success:
        p: Persona = bot.current_persona
        return f"人格已切换：{p.emoji} {p.name}（{p.style}）\n（自动选择已关闭，使用 !persona auto 恢复）"
    else:
        return f"未找到人格「{action}」，请使用 !persona list 查看可用人格"


def handle_emotion_command(cmd: str, bot: ChatBot) -> str:
    """处理情感显示命令。"""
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
    return f"未知参数：{action}"


def handle_persona_show_command(cmd: str, bot: ChatBot) -> str:
    """处理人格标签显示命令。"""
    parts: list[str] = cmd.strip().split()
    if len(parts) < 2:
        return "用法：!persona_show on 或 !persona_show off"
    action: str = parts[1].lower()
    if action == "on":
        bot.show_persona = True
        return "人格标签显示：已开启 ✅"
    elif action == "off":
        bot.show_persona = False
        return "人格标签显示：已关闭 ❌"
    return f"未知参数：{action}"


def main() -> None:
    """主循环：人格 + 情感双重感知的聊天交互。"""
    args = parse_args()
    initial_llm_mode: str = "api" if args.use_api else "mock"

    bot = ChatBot(llm_mode=initial_llm_mode)
    print_banner(
        llm_mode=bot.current_llm_mode,
        persona_name=f"{bot.current_persona.emoji} {bot.current_persona.name}",
        emotion_mode=bot.current_emotion_mode,
        auto_persona=bot.persona_selector.auto_select,
    )

    while True:
        try:
            user_input: str = input("你：")
        except (EOFError, KeyboardInterrupt):
            print("\n机器人：再见！检测到退出信号，程序结束。")
            sys.exit(0)

        stripped: str = user_input.strip()
        stripped_lower: str = stripped.lower()

        # ── 退出 ──────────────────────────────────────────────
        if stripped_lower in ("exit", "quit"):
            p = bot.current_persona
            print(f"[当前人格：{p.emoji} {p.name}]")
            if bot.current_llm_mode == "api":
                try:
                    farewell: str = bot.reply("请用一句话告别")
                    print(f"机器人：{farewell}")
                except Exception:
                    print("机器人：再见！期待下次和你聊天~")
            else:
                print("机器人：再见！期待下次和你聊天~")
            break

        if not stripped:
            continue

        # ── 内置命令 ──────────────────────────────────────────
        if stripped_lower.startswith("!"):
            command: str = stripped_lower[1:].strip()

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

            if command.startswith("persona_show"):
                feedback: str = handle_persona_show_command(command, bot)
                print(f"机器人：{feedback}")
                print()
                continue

            if command.startswith("persona"):
                feedback: str = handle_persona_command(command, bot)
                print(f"机器人：\n{feedback}")
                print()
                continue

            if command.startswith("emotion"):
                feedback: str = handle_emotion_command(command, bot)
                print(f"机器人：{feedback}")
                print()
                continue

        # ── 正常对话 ──────────────────────────────────────────
        response: str = bot.reply(user_input)
        print(f"机器人：{response}")
        print()


if __name__ == "__main__":
    main()
