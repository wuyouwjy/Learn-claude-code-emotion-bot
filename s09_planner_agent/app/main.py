"""
s09_planner_agent — CLI 入口（规划版）

支持：
  - 普通文本对话（继承 s08）
  - !plan <任务>   → 规划式对话（自动拆解任务并执行）
  - !plan-only     → 仅生成计划，不执行
  - !task status   → 查看当前任务进度
  - !task history  → 查看任务执行历史
  - !task stats    → 查看任务统计
  - !persona list / <名称>
  - !memory / !memory clear
  - !api / !mock   → 切换 LLM 模式
  - exit / quit    → 退出

用法：
  python main.py              # mock 模式
  python main.py --api        # API 模式
"""

import argparse
import sys
from datetime import datetime

from chatbot import ChatBot
from persona import Persona


def print_banner(bot: ChatBot) -> None:
    """打印启动横幅。"""
    mode_label = "🤖 API（DeepSeek）" if bot.current_llm_mode == "api" else "📦 Mock"
    p = bot.current_persona
    has_mem = bool(
        bot.memory.long_term["user_profile"]["name"]
        or bot.memory.long_term["emotion_history"]
    )
    print("=" * 64)
    print("  04EmotionBot — s09 规划情感聊天机器人")
    print("=" * 64)
    print(f"  LLM 模式    : {mode_label}")
    print(f"  当前人格    : {p.emoji} {p.name}")
    print(f"  记忆状态    : {'📚 已加载' if has_mem else '📖 全新'}")
    print(f"  规划引擎    : ✅ Planner + TaskManager + WorkflowEngine")
    print("  命令：")
    print("    - 直接输入文字 → 普通文本对话")
    print("    - '!plan <任务>' → 规划式对话（拆解任务并执行）")
    print("    - '!plan-only <任务>' → 仅生成计划预览")
    print("    - '!task status' → 查看当前任务进度")
    print("    - '!task history' → 查看任务历史")
    print("    - '!task stats' → 任务统计")
    print("    - '!persona list / <人格名称>' → 人格管理")
    print("    - '!memory / !memory clear' → 记忆管理")
    print("    - '!api / !mock' → 切换 LLM 模式")
    print("    - 'exit' / 'quit' → 退出")
    print("=" * 64)
    print()


def parse_args() -> argparse.Namespace:
    """解析命令行参数。"""
    p = argparse.ArgumentParser(
        description="04EmotionBot s09 — 规划情感聊天机器人"
    )
    p.add_argument("--api", action="store_true", dest="use_api")
    p.add_argument("--mock", action="store_false", dest="use_api")
    p.set_defaults(use_api=False)
    return p.parse_args()


# ── 命令处理器 ────────────────────────────────────────────────────


def handle_persona_command(cmd: str, bot: ChatBot) -> str:
    """处理 !persona 命令。"""
    parts = cmd.strip().split(maxsplit=1)
    if len(parts) < 2:
        return "用法：!persona list / auto / <人格名称>"
    arg = parts[1].strip()
    if arg == "list":
        return "\n".join(
            ["可用人格："]
            + [
                f"  {i}. {p.emoji} {p.name}"
                f"{' ← 当前' if p.name == bot.current_persona.name else ''}"
                for i, p in enumerate(bot.list_personas(), 1)
            ]
        )
    if arg == "auto":
        bot.set_auto_persona()
        return "已切换到 🔄 自动选择"
    ok = bot.set_persona(arg)
    if ok:
        return f"已切换：{bot.current_persona.emoji} {bot.current_persona.name}"
    return f"未找到「{arg}」"


def handle_plan_command(cmd: str, bot: ChatBot, auto_execute: bool = True) -> None:
    """处理 !plan / !plan-only 命令（人格感知版）。"""
    # 提取任务描述
    prefix = "plan-only" if not auto_execute else "plan"
    task_text = cmd[len(prefix):].strip()
    if not task_text:
        print("用法：!plan <任务描述>  如 !plan 帮我制定学习机器学习的计划")
        return

    persona = bot.current_persona

    # ── 人格感知的开场白 ──
    persona_intros = {
        "温柔陪伴型": f"🌸 好的呀～让我来帮你规划一下「{task_text}」，我会尽量把每一步都想得周到些～",
        "理性分析型": f"🧠 收到。正在对「{task_text}」进行结构化拆解，请稍候…",
        "傲娇型": f"😏 哼，看在你求我的份上，就勉为其难帮你规划一下「{task_text}」吧！可要好好感谢我哦～",
    }
    intro = persona_intros.get(persona.name, f"📋 正在规划：{task_text}")
    print(f"\n{intro}\n")

    if auto_execute:
        result = bot.chat_with_plan(task_text)
    else:
        result = bot.plan_only(task_text)

    # 打印结果
    plan = result.get("plan", {})
    steps = plan.get("steps", [])

    # ── 人格感知的标题 ──
    persona_titles = {
        "温柔陪伴型": "🌸 为你准备的计划～",
        "理性分析型": "🧠 结构化执行计划",
        "傲娇型": "😏 哼，给你列好了，自己看！",
    }
    title = persona_titles.get(persona.name, "📌 计划")

    print("=" * 50)
    print(f"{title}：v{result.get('plan_version', 1)}")
    print(f"   步骤数：{len(steps)}")
    print(f"   修订次数：{result.get('revision_count', 0)}")
    print("-" * 50)

    for step in steps:
        status_icon = {
            "completed": "✅",
            "failed": "❌",
            "skipped": "⏭️",
            "pending": "⏳",
            "running": "▶️",
        }.get(step.get("status", "pending"), "❓")

        print(f"  {status_icon} 步骤{step['step']}：{step['description']}")

        # 显示步骤结果
        step_result = result.get("results", {}).get(step["step"], "")
        if step_result:
            preview = step_result[:100] + "..." if len(step_result) > 100 else step_result
            print(f"      ↳ {preview}")

    print("-" * 50)
    # ── 人格感知的结束语 ──
    persona_endings = {
        "温柔陪伴型": "🌸 都准备好了～有哪里不清楚的随时问我哦！",
        "理性分析型": "🧠 以上是完整的执行计划，逻辑清晰，步骤明确。",
        "傲娇型": "😏 就这些了！虽然帮你做了计划，但执行还得靠你自己哦～",
    }
    ending = persona_endings.get(persona.name, "✅ 全部完成" if result.get("completed") else "⚠ 部分完成")
    print(f"📊 状态：{ending}")
    if result.get("log"):
        print(f"📝 日志：{len(result['log'])} 条")
    print("=" * 50)


def handle_task_command(cmd: str, bot: ChatBot) -> str:
    """处理 !task 命令。"""
    parts = cmd.strip().split(maxsplit=1)
    if len(parts) < 2:
        return "用法：!task status / history / stats"

    sub = parts[1].strip().lower()
    if sub == "status":
        return f"当前任务进度：{bot.get_task_progress()}"
    elif sub == "history":
        history = bot.list_task_history()
        if not history:
            return "暂无任务执行历史。"
        lines = ["📋 任务执行历史："]
        for i, entry in enumerate(history[-10:], 1):
            icon = "✅" if entry.get("completed") else "⚠️"
            lines.append(
                f"  {i}. {icon} {entry.get('task_description', '?')[:50]}"
                f" (v{entry.get('plan_version', 0)}, "
                f"{entry.get('completed_steps', 0)}/{entry.get('total_steps', 0)} 步)"
            )
        return "\n".join(lines)
    elif sub == "stats":
        stats = bot.get_task_stats()
        lines = [
            "📊 任务统计：",
            f"  活跃任务：{stats.get('total', 0)}",
            f"  待执行：{stats.get('pending', 0)}",
            f"  执行中：{stats.get('running', 0)}",
            f"  已完成：{stats.get('completed', 0)}",
            f"  失败：{stats.get('failed', 0)}",
            f"  历史记录：{stats.get('history', 0)}",
            f"  执行次数：{stats.get('execution_count', 0)}",
        ]
        return "\n".join(lines)
    else:
        return f"未知子命令：{sub}。支持：status / history / stats"


# ── 主函数 ────────────────────────────────────────────────────────


def main() -> None:
    """主入口。"""
    args = parse_args()
    bot = ChatBot(llm_mode="api" if args.use_api else "mock")
    print_banner(bot)

    while True:
        try:
            user_input = input("你：")
        except (EOFError, KeyboardInterrupt):
            print("\n机器人：再见！规划系统已关闭～")
            sys.exit(0)

        stripped = user_input.strip()
        sl = stripped.lower()

        # 退出
        if sl in ("exit", "quit"):
            persona = bot.current_persona
            print(f"[{persona.emoji} {persona.name}] 再见！")
            break
        if not stripped:
            continue

        # ── 内置命令 ──────────────────────────────────────────────
        if sl.startswith("!"):
            cmd = sl[1:].strip()

            # LLM 模式切换
            if cmd == "api":
                ok = bot.switch_to_api()
                print(f"机器人：{'已切换 API！' if ok else '切换失败'}")
                continue
            if cmd == "mock":
                bot.llm.mode = "mock"
                print("机器人：已切换 Mock。")
                continue

            # 规划命令
            if cmd.startswith("plan-only"):
                handle_plan_command(cmd, bot, auto_execute=False)
                continue
            if cmd.startswith("plan"):
                handle_plan_command(cmd, bot, auto_execute=True)
                continue

            # 任务管理命令
            if cmd.startswith("task"):
                print(f"机器人：\n{handle_task_command(cmd, bot)}")
                continue

            # 人格命令
            if cmd.startswith("persona"):
                print(f"机器人：\n{handle_persona_command(cmd, bot)}")
                continue

            # 记忆命令
            if cmd.startswith("memory"):
                parts = cmd.split(maxsplit=1)
                if len(parts) > 1 and parts[1] == "clear":
                    bot.clear_memory()
                    print("机器人：记忆已清空。")
                else:
                    print(f"机器人：\n{bot.get_memory_summary()}")
                continue

            # 帮助
            if cmd == "help":
                print("机器人：")
                print("  直接输入 → 普通对话")
                print("  !plan <任务> → 规划式对话")
                print("  !plan-only <任务> → 仅生成计划")
                print("  !task status/history/stats → 任务管理")
                print("  !persona list/<名称> → 人格管理")
                print("  !memory / !memory clear → 记忆管理")
                print("  !api / !mock → LLM 模式切换")
                continue

            # LLM 直接对话（!say 省略 → 直接用 ! 后面文本）
            print(f"机器人：未知命令 '{cmd}'，输入 !help 查看帮助。")
            continue

        # ── 普通文本对话 ──────────────────────────────────────────
        result = bot.chat_text(user_input)
        print(f"机器人：{result['text_response']}")


if __name__ == "__main__":
    main()
