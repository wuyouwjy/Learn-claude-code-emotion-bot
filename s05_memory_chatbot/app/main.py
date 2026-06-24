"""
s05_memory_chatbot — 命令行入口（记忆增强版）

支持的功能：
  - Emotion + Persona + Memory 四层增强
  - 短期对话上下文 + 长期记忆持久化
  - 记忆查看、清空、开关命令

用法：
  python main.py              # mock 模式
  python main.py --api        # API 模式
"""

import argparse
import sys

from memory_chatbot import ChatBot
from memory_emotion_detector import EmotionDetector
from memory_persona import Persona


def print_banner(bot: ChatBot) -> None:
    """打印启动横幅。"""
    mode_label = "🤖 API（DeepSeek）" if bot.current_llm_mode == "api" else "📦 Mock"
    persona_mode = "🔄 自动切换" if bot.persona_selector.auto_select else "🔒 手动固定"
    emotion_label = "📋 规则匹配" if bot.current_emotion_mode == "rule" else "🧠 LLM 分类"
    p = bot.current_persona
    mem = bot.memory
    has_memory = bool(
        mem.long_term["user_profile"]["name"]
        or mem.long_term["user_profile"]["preferences"]
        or mem.long_term["emotion_history"]
    )

    print("=" * 60)
    print("  04EmotionBot — s05 记忆情感聊天机器人")
    print("=" * 60)
    print(f"  LLM 模式    : {mode_label}")
    print(f"  情感检测    : {emotion_label}")
    print(f"  当前人格    : {p.emoji} {p.name}（{persona_mode}）")
    print(f"  记忆状态    : {'📚 已加载历史记忆' if has_memory else '📖 全新对话'}")
    print("  命令说明：")
    print("    - 直接输入文字与机器人自由对话")
    print("    - 'exit' / 'quit' 退出")
    print("    - '!api' / '!mock' 切换 LLM 模式")
    print("    - '!persona list' 列出所有人格")
    print("    - '!persona 温柔陪伴型' 手动指定人格")
    print("    - '!persona auto' 恢复自动人格")
    print("    - '!memory' 查看记忆摘要")
    print("    - '!memory clear' 清空所有记忆")
    print("    - '!emotion on/off' 情感标签开关")
    print("    - '!persona_show on/off' 人格标签开关")
    print("=" * 60)
    print()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="04EmotionBot s05 — 记忆情感聊天机器人")
    parser.add_argument("--api", action="store_true", dest="use_api")
    parser.add_argument("--mock", action="store_false", dest="use_api")
    parser.set_defaults(use_api=False)
    return parser.parse_args()


def handle_persona_command(cmd: str, bot: ChatBot) -> str:
    """处理人格命令。"""
    parts = cmd.strip().split(maxsplit=1)
    if len(parts) < 2:
        return "用法：!persona list / auto / <人格名称>"
    action = parts[1].strip()
    if action == "list":
        lines = ["可用人格："]
        for i, p in enumerate(bot.list_personas(), 1):
            marker = " ← 当前" if p.name == bot.current_persona.name else ""
            lines.append(f"  {i}. {p.emoji} {p.name}（{p.style}）{marker}")
        return "\n".join(lines)
    if action == "auto":
        bot.set_auto_persona()
        return "人格模式：已切换到 🔄 自动选择"
    success = bot.set_persona(action)
    if success:
        p = bot.current_persona
        return f"人格已切换：{p.emoji} {p.name}\n（自动选择已关闭，用 !persona auto 恢复）"
    return f"未找到人格「{action}」"


def handle_memory_command(cmd: str, bot: ChatBot) -> str:
    """处理记忆命令。"""
    parts = cmd.strip().split(maxsplit=1)
    if len(parts) < 2 or parts[1].strip() == "":
        return f"📚 记忆摘要：\n{bot.get_memory_summary()}"
    action = parts[1].strip()
    if action == "clear":
        bot.clear_memory()
        return "记忆已清空 🗑️"
    return f"未知参数：{action}，可用：!memory 或 !memory clear"


def handle_emotion_command(cmd: str, bot: ChatBot) -> str:
    parts = cmd.strip().split()
    if len(parts) < 2:
        return "用法：!emotion on 或 !emotion off"
    action = parts[1].lower()
    if action == "on":
        bot.show_emotion = True
        return "情感标签显示：已开启 ✅"
    elif action == "off":
        bot.show_emotion = False
        return "情感标签显示：已关闭 ❌"
    return f"未知参数：{action}"


def handle_persona_show_command(cmd: str, bot: ChatBot) -> str:
    parts = cmd.strip().split()
    if len(parts) < 2:
        return "用法：!persona_show on 或 !persona_show off"
    action = parts[1].lower()
    if action == "on":
        bot.show_persona = True
        return "人格标签显示：已开启 ✅"
    elif action == "off":
        bot.show_persona = False
        return "人格标签显示：已关闭 ❌"
    return f"未知参数：{action}"


def main() -> None:
    args = parse_args()
    initial_llm_mode = "api" if args.use_api else "mock"
    bot = ChatBot(llm_mode=initial_llm_mode)
    print_banner(bot)

    while True:
        try:
            user_input = input("你：")
        except (EOFError, KeyboardInterrupt):
            print("\n机器人：再见！你的记忆我已经保存好了，下次继续聊～")
            sys.exit(0)

        stripped = user_input.strip()
        stripped_lower = stripped.lower()

        # ── 退出 ──────────────────────────────────────────────
        if stripped_lower in ("exit", "quit"):
            p = bot.current_persona
            print(f"[当前人格：{p.emoji} {p.name}]")
            print("机器人：再见！你的记忆我已经保存好了，下次继续聊～")
            break

        if not stripped:
            continue

        # ── 内置命令 ──────────────────────────────────────────
        if stripped_lower.startswith("!"):
            command = stripped_lower[1:].strip()

            if command == "api":
                if bot.switch_to_api():
                    print(f"机器人：已切换到 API 模式！模型: {bot.llm.model}")
                else:
                    print("机器人：切换失败，请检查 API Key。")
                print()
                continue
            if command == "mock":
                bot.llm.mode = "mock"
                print("机器人：已切换回 Mock 模式。")
                print()
                continue
            if command.startswith("memory"):
                print(f"机器人：\n{handle_memory_command(command, bot)}")
                print()
                continue
            if command.startswith("persona_show"):
                print(f"机器人：{handle_persona_show_command(command, bot)}")
                print()
                continue
            if command.startswith("persona"):
                print(f"机器人：\n{handle_persona_command(command, bot)}")
                print()
                continue
            if command.startswith("emotion"):
                print(f"机器人：{handle_emotion_command(command, bot)}")
                print()
                continue

        # ── 正常对话 ──────────────────────────────────────────
        response = bot.reply(user_input)
        print(f"机器人：{response}")
        print()


if __name__ == "__main__":
    main()
