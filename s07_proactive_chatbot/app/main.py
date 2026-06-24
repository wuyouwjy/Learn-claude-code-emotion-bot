"""
s07_proactive_chatbot — 命令行入口（主动陪伴增强版）

支持的功能：
  - Emotion + Persona + Memory + Agent + Proactive 六层增强
  - 主动关怀：连续负面情绪安慰 / 压力感知 / 时间问候
  - 情绪趋势分析可视化
  - 所有 s06 的 Agent 工具调用能力

用法：
  python main.py              # mock 模式
  python main.py --api        # API 模式
"""

import argparse
import sys

from proactive_chatbot import ChatBot
from proactive_emotion_detector import EmotionDetector
from proactive_persona import Persona


def print_banner(bot: ChatBot) -> None:
    mode_label = "🤖 API（DeepSeek）" if bot.current_llm_mode == "api" else "📦 Mock"
    p = bot.current_persona
    proactive_status = "🟢 已启用" if bot.proactive_mode else "⚪ 已关闭"
    has_memory = bool(bot.memory.long_term["user_profile"]["name"] or bot.memory.long_term["emotion_history"])

    print("=" * 62)
    print("  04EmotionBot — s07 主动陪伴聊天机器人")
    print("=" * 62)
    print(f"  LLM 模式    : {mode_label}")
    print(f"  当前人格    : {p.emoji} {p.name}")
    print(f"  记忆状态    : {'📚 已加载历史' if has_memory else '📖 全新对话'}")
    print(f"  主动陪伴    : {proactive_status}")
    print("  命令说明：")
    print("    - 直接输入文字自由对话（机器人会在适当时主动关怀）")
    print("    - 'exit' / 'quit' 退出")
    print("    - '!api' / '!mock' 切换 LLM 模式")
    print("    - '!proactive on/off' 主动陪伴开关")
    print("    - '!trend' 查看情绪趋势分析")
    print("    - '!tools' 列出所有工具")
    print("    - '!persona list' / '!persona <名称>' 人格管理")
    print("    - '!memory' / '!memory clear' 记忆管理")
    print("=" * 62)
    print()


def parse_args():
    p = argparse.ArgumentParser(description="04EmotionBot s07 — 主动陪伴聊天机器人")
    p.add_argument("--api", action="store_true", dest="use_api")
    p.add_argument("--mock", action="store_false", dest="use_api")
    p.set_defaults(use_api=False)
    return p.parse_args()


def handle_trend_command(bot: ChatBot) -> str:
    trend = bot.get_emotion_trend()
    emo_names = {
        "happy": "开心", "sad": "难过", "angry": "生气",
        "anxious": "焦虑", "neutral": "平静", "excited": "兴奋", "lonely": "孤独",
    }
    dom = emo_names.get(trend["dominant_emotion"], trend["dominant_emotion"])
    trend_cn = {"worsening": "⚠️ 恶化中", "improving": "✅ 改善中", "stable": "➡️ 稳定"}

    return (
        f"📊 情绪趋势分析（最近 {len(trend['recent_emotions'])} 条）：\n"
        f"  - 主导情绪：{dom}\n"
        f"  - 负面比例：{trend['negative_ratio']:.0%}\n"
        f"  - 趋势方向：{trend_cn.get(trend['trend'], trend['trend'])}\n"
        f"  - 连续负面：{trend['consecutive_negative']} 轮\n"
        f"  - 最近情绪：{' → '.join(trend['recent_emotions'][-5:])}"
    )


def handle_tools_command(bot: ChatBot) -> str:
    tools = bot.list_tools()
    lines = ["🔧 已注册工具："]
    for t in tools: lines.append(f"  - {t['name']}: {t['description'][:60]}")
    return "\n".join(lines)


def handle_persona_command(cmd, bot):
    parts = cmd.strip().split(maxsplit=1)
    if len(parts) < 2: return "用法：!persona list / auto / <人格名称>"
    a = parts[1].strip()
    if a == "list":
        return "\n".join(["可用人格："] + [
            f"  {i}. {p.emoji} {p.name}{' ← 当前' if p.name == bot.current_persona.name else ''}"
            for i, p in enumerate(bot.list_personas(), 1)
        ])
    if a == "auto": bot.set_auto_persona(); return "已切换到 🔄 自动选择"
    return f"已切换：{bot.current_persona.emoji} {bot.current_persona.name}" if bot.set_persona(a) else f"未找到「{a}」"


def handle_memory_command(cmd, bot):
    parts = cmd.strip().split(maxsplit=1)
    if len(parts) < 2 or not parts[1].strip(): return f"📚 记忆摘要：\n{bot.get_memory_summary()}"
    if parts[1].strip() == "clear": bot.clear_memory(); return "记忆已清空 🗑️"
    return f"未知参数：{parts[1].strip()}"


def handle_proactive_command(cmd, bot):
    parts = cmd.strip().split()
    if len(parts) < 2: return "用法：!proactive on 或 !proactive off"
    a = parts[1].lower()
    if a == "on": bot.proactive_mode = True; return "主动陪伴：已开启 🟢"
    elif a == "off": bot.proactive_mode = False; return "主动陪伴：已关闭 ⚪"
    return f"未知参数：{a}"


def main():
    args = parse_args()
    bot = ChatBot(llm_mode="api" if args.use_api else "mock")
    print_banner(bot)

    while True:
        try: user_input = input("你：")
        except (EOFError, KeyboardInterrupt):
            print("\n机器人：再见！我会一直在这儿等你回来～")
            sys.exit(0)

        stripped = user_input.strip()
        sl = stripped.lower()
        if sl in ("exit", "quit"):
            print(f"[{bot.current_persona.emoji} {bot.current_persona.name}] 再见！记得想我哦～")
            break
        if not stripped: continue

        # ── 内置命令 ──────────────────────────────────────────
        if sl.startswith("!"):
            cmd = sl[1:].strip()
            if cmd == "api":
                ok = bot.switch_to_api()
                print(f"机器人：{'已切换 API 模式！' if ok else '切换失败'}"); print(); continue
            if cmd == "mock": bot.llm.mode = "mock"; print("机器人：已切换 Mock 模式。"); print(); continue
            if cmd == "trend": print(f"机器人：\n{handle_trend_command(bot)}"); print(); continue
            if cmd == "tools": print(f"机器人：\n{handle_tools_command(bot)}"); print(); continue
            if cmd.startswith("proactive"): print(f"机器人：{handle_proactive_command(cmd, bot)}"); print(); continue
            if cmd.startswith("memory"): print(f"机器人：\n{handle_memory_command(cmd, bot)}"); print(); continue
            if cmd.startswith("persona"): print(f"机器人：\n{handle_persona_command(cmd, bot)}"); print(); continue
            if cmd.startswith("emotion"):
                a = cmd.split()[-1] if len(cmd.split()) > 1 else ""
                if a == "on": bot.show_emotion = True
                elif a == "off": bot.show_emotion = False
                print(f"机器人：情感标签 {'开 ✅' if bot.show_emotion else '关 ❌'}"); print(); continue

        # ── 正常对话 ──────────────────────────────────────────
        response = bot.reply(user_input)
        print(f"机器人：{response}")
        print()


if __name__ == "__main__":
    main()
