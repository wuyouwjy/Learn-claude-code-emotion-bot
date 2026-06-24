"""
s06_agent_chatbot — 命令行入口（Agent 增强版）

支持的功能：
  - Emotion + Persona + Memory + Agent 五层增强
  - 3 种内置工具：calculator / search / memory
  - Agent 自动决策：需要工具时自动调用
  - 工具列表查看

用法：
  python main.py              # mock 模式
  python main.py --api        # API 模式
"""

import argparse
import sys

from agent_chatbot import ChatBot
from agent_emotion_detector import EmotionDetector
from agent_persona import Persona


def print_banner(bot: ChatBot) -> None:
    """打印启动横幅。"""
    mode_label = "🤖 API（DeepSeek）" if bot.current_llm_mode == "api" else "📦 Mock"
    persona_mode = "🔄 自动切换" if bot.persona_selector.auto_select else "🔒 手动固定"
    p = bot.current_persona
    mem = bot.memory
    has_memory = bool(
        mem.long_term["user_profile"]["name"]
        or mem.long_term["user_profile"]["preferences"]
        or mem.long_term["emotion_history"]
    )

    print("=" * 62)
    print("  04EmotionBot — s06 Agent 情感聊天机器人")
    print("=" * 62)
    print(f"  LLM 模式    : {mode_label}")
    print(f"  当前人格    : {p.emoji} {p.name}（{persona_mode}）")
    print(f"  记忆状态    : {'📚 已加载历史' if has_memory else '📖 全新对话'}")
    print(f"  Agent 工具  : calculator | search | memory")
    print("  命令说明：")
    print("    - 直接输入文字自由对话（Agent 自动判断是否需要工具）")
    print("    - 'exit' / 'quit' 退出")
    print("    - '!api' / '!mock' 切换 LLM 模式")
    print("    - '!tools' 列出所有工具")
    print("    - '!persona list' / '!persona <名称>' 人格管理")
    print("    - '!memory' / '!memory clear' 记忆管理")
    print("    - '!agent on/off' Agent 调用信息开关")
    print("    - '!emotion on/off' / '!persona_show on/off' 标签开关")
    print("=" * 62)
    print()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="04EmotionBot s06 — Agent 聊天机器人")
    parser.add_argument("--api", action="store_true", dest="use_api")
    parser.add_argument("--mock", action="store_false", dest="use_api")
    parser.set_defaults(use_api=False)
    return parser.parse_args()


def handle_tools_command(bot: ChatBot) -> str:
    """处理 !tools 命令。"""
    tools = bot.list_tools()
    lines = ["🔧 已注册工具："]
    for t in tools:
        lines.append(f"  - {t['name']}: {t['description'][:60]}")
    lines.append("\n提示：直接输入计算式（如 128*37）、搜索内容（如 搜索Python）、")
    lines.append("或记忆查询（如 你记得我吗），Agent 会自动调用相应工具。")
    return "\n".join(lines)


def handle_persona_command(cmd: str, bot: ChatBot) -> str:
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
        return f"人格已切换：{bot.current_persona.emoji} {bot.current_persona.name}"
    return f"未找到人格「{action}」"


def handle_memory_command(cmd: str, bot: ChatBot) -> str:
    parts = cmd.strip().split(maxsplit=1)
    if len(parts) < 2 or parts[1].strip() == "":
        return f"📚 记忆摘要：\n{bot.get_memory_summary()}"
    if parts[1].strip() == "clear":
        bot.clear_memory()
        return "记忆已清空 🗑️"
    return f"未知参数：{parts[1].strip()}"


def handle_agent_command(cmd: str, bot: ChatBot) -> str:
    parts = cmd.strip().split()
    if len(parts) < 2:
        return "用法：!agent on 或 !agent off"
    action = parts[1].lower()
    if action == "on":
        bot.show_agent = True
        bot.agent.show_tool_usage = True
        return "Agent 调用信息显示：已开启 ✅"
    elif action == "off":
        bot.show_agent = False
        bot.agent.show_tool_usage = False
        return "Agent 调用信息显示：已关闭 ❌"
    return f"未知参数：{action}"


def handle_emotion_command(cmd: str, bot: ChatBot) -> str:
    parts = cmd.strip().split()
    if len(parts) < 2:
        return "用法：!emotion on 或 !emotion off"
    a = parts[1].lower()
    if a == "on": bot.show_emotion = True; return "情感标签：已开启 ✅"
    elif a == "off": bot.show_emotion = False; return "情感标签：已关闭 ❌"
    return f"未知参数：{a}"


def handle_persona_show_command(cmd: str, bot: ChatBot) -> str:
    parts = cmd.strip().split()
    if len(parts) < 2:
        return "用法：!persona_show on 或 !persona_show off"
    a = parts[1].lower()
    if a == "on": bot.show_persona = True; return "人格标签：已开启 ✅"
    elif a == "off": bot.show_persona = False; return "人格标签：已关闭 ❌"
    return f"未知参数：{a}"


def main() -> None:
    args = parse_args()
    bot = ChatBot(llm_mode="api" if args.use_api else "mock")
    print_banner(bot)

    while True:
        try:
            user_input = input("你：")
        except (EOFError, KeyboardInterrupt):
            print("\n机器人：再见！你的记忆和工具配置都已保存～")
            sys.exit(0)

        stripped = user_input.strip()
        sl = stripped.lower()

        if sl in ("exit", "quit"):
            print(f"[当前人格：{bot.current_persona.emoji} {bot.current_persona.name}]")
            print("机器人：再见！下次继续聊～")
            break

        if not stripped:
            continue

        # ── 内置命令 ──────────────────────────────────────────
        if sl.startswith("!"):
            cmd = sl[1:].strip()
            if cmd == "api":
                ok = bot.switch_to_api()
                print(f"机器人：{'已切换 API 模式！' if ok else '切换失败'}")
                print(); continue
            if cmd == "mock":
                bot.llm.mode = "mock"
                print("机器人：已切换 Mock 模式。"); print(); continue
            if cmd == "tools":
                print(f"机器人：\n{handle_tools_command(bot)}"); print(); continue
            if cmd.startswith("memory"):
                print(f"机器人：\n{handle_memory_command(cmd, bot)}"); print(); continue
            if cmd.startswith("agent"):
                print(f"机器人：{handle_agent_command(cmd, bot)}"); print(); continue
            if cmd.startswith("persona_show"):
                print(f"机器人：{handle_persona_show_command(cmd, bot)}"); print(); continue
            if cmd.startswith("persona"):
                print(f"机器人：\n{handle_persona_command(cmd, bot)}"); print(); continue
            if cmd.startswith("emotion"):
                print(f"机器人：{handle_emotion_command(cmd, bot)}"); print(); continue

        # ── 正常对话（Agent 自动决策）──────────────────────────
        response = bot.reply(user_input)
        print(f"机器人：{response}")
        print()


if __name__ == "__main__":
    main()
