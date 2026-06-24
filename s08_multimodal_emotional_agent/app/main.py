"""
s08_multimodal_emotional_agent — CLI 入口（多模态版）

支持：
  - 文本对话（默认）
  - !audio <path> 语音文件对话
  - !image <path> 图像情绪检测 + 对话
  - !speak <text> 模拟 TTS 朗读
  - !stats 查看模态使用统计

用法：
  python main.py              # mock 模式
  python main.py --api        # API 模式
"""

import argparse
import sys

from multimodal_chatbot import ChatBot
from multimodal_persona import Persona


def print_banner(bot: ChatBot) -> None:
    mode_label = "🤖 API（DeepSeek）" if bot.current_llm_mode == "api" else "📦 Mock"
    p = bot.current_persona
    has_mem = bool(bot.memory.long_term["user_profile"]["name"] or bot.memory.long_term["emotion_history"])
    print("=" * 64)
    print("  04EmotionBot — s08 多模态情感聊天机器人")
    print("=" * 64)
    print(f"  LLM 模式    : {mode_label}")
    print(f"  当前人格    : {p.emoji} {p.name}")
    print(f"  记忆状态    : {'📚 已加载' if has_mem else '📖 全新'}")
    print(f"  STT 引擎    : {bot.multimodal.stt.engine}")
    print(f"  TTS 引擎    : {bot.multimodal.tts.engine}")
    print(f"  视觉引擎    : {bot.multimodal.image_detector.engine}")
    print("  命令：")
    print("    - 直接输入文字 → 文本对话")
    print("    - '!audio <文件名>' → 语音对话（如 !audio sad.wav）")
    print("    - '!image <文件名>' → 图像情绪检测（如 !image happy_face.jpg）")
    print("    - '!speak <文本>' → TTS 模拟朗读")
    print("    - '!stats' → 查看模态统计")
    print("    - '!persona list / <名称>' ")
    print("    - 'exit' / 'quit' 退出")
    print("=" * 64)
    print()


def parse_args():
    p = argparse.ArgumentParser(description="04EmotionBot s08 — 多模态情感聊天机器人")
    p.add_argument("--api", action="store_true", dest="use_api")
    p.add_argument("--mock", action="store_false", dest="use_api")
    p.set_defaults(use_api=False)
    return p.parse_args()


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


def main():
    args = parse_args()
    bot = ChatBot(llm_mode="api" if args.use_api else "mock")
    print_banner(bot)

    while True:
        try: user_input = input("你：")
        except (EOFError, KeyboardInterrupt):
            print("\n机器人：再见！多模态系统已关闭～")
            sys.exit(0)

        stripped = user_input.strip()
        sl = stripped.lower()
        if sl in ("exit", "quit"):
            print(f"[{bot.current_persona.emoji} {bot.current_persona.name}] 再见！")
            break
        if not stripped: continue

        # ── 内置命令 ──────────────────────────────────────────
        if sl.startswith("!"):
            cmd = sl[1:].strip()
            if cmd == "api":
                ok = bot.switch_to_api()
                print(f"机器人：{'已切换 API！' if ok else '切换失败'}"); continue
            if cmd == "mock": bot.llm.mode = "mock"; print("机器人：已切换 Mock。"); continue
            if cmd == "stats":
                s = bot.get_stats()
                print(f"机器人：📊 模态统计：文本={s['text_inputs']} 语音={s['audio_inputs']} 图像={s['image_inputs']} TTS={s['tts_outputs']}"); continue
            if cmd.startswith("speak"):
                parts = cmd.split(maxsplit=1)
                if len(parts) > 1: bot.speak(parts[1])
                else: print("用法：!speak <要朗读的文本>")
                continue
            if cmd.startswith("audio"):
                parts = cmd.split(maxsplit=1)
                if len(parts) < 2: print("用法：!audio <音频文件名>  如 !audio sad.wav"); continue
                audio_name = parts[1].strip()
                # 构建音频路径
                audio_path = f"assets/audio/{audio_name}"
                print(f"🎤 处理语音文件: {audio_name}")
                result = bot.chat_audio(audio_path)
                print(f"机器人：[转录] {result.get('transcribed_text', '')}")
                print(f"机器人：{result['text_response']}")
                print(f"🔊 TTS 输出已保存到: {result['audio_path']}")
                continue
            if cmd.startswith("image"):
                parts = cmd.split(maxsplit=1)
                if len(parts) < 2: print("用法：!image <图像文件名>  如 !image happy_face.jpg"); continue
                img_name = parts[1].strip()
                img_path = f"assets/images/{img_name}"
                print(f"🖼️ 分析图像: {img_name}")
                result = bot.chat_image(img_path)
                print(f"机器人：[视觉情绪: {result.get('visual_emotion', '?')} (置信度 {result.get('confidence', 0):.0%})]")
                print(f"机器人：{result['text_response']}")
                print(f"🔊 TTS 输出已保存到: {result['audio_path']}")
                continue
            if cmd.startswith("persona"):
                print(f"机器人：\n{handle_persona_command(cmd, bot)}"); continue
            if cmd == "trend":
                trend = bot.proactive_engine.analyze_emotion_trend()
                print(f"机器人：📊 情绪趋势：主导={trend['dominant_emotion']} 负面={trend['negative_ratio']:.0%} 趋势={trend['trend']}"); continue
            if cmd.startswith("proactive"):
                a = cmd.split()[-1] if len(cmd.split()) > 1 else ""
                if a == "on": bot.proactive_mode = True; print("机器人：主动陪伴已开启 🟢")
                elif a == "off": bot.proactive_mode = False; print("机器人：主动陪伴已关闭 ⚪")
                else: print("用法：!proactive on 或 !proactive off")
                continue
            if cmd.startswith("emotion"):
                a = cmd.split()[-1] if len(cmd.split()) > 1 else ""
                if a == "on": bot.show_emotion = True; print("机器人：情感标签已开启 ✅")
                elif a == "off": bot.show_emotion = False; print("机器人：情感标签已关闭 ❌")
                else: print("用法：!emotion on 或 !emotion off")
                continue
            if cmd.startswith("memory"):
                a = cmd.split(maxsplit=1)
                if len(a) > 1 and a[1] == "clear": bot.clear_memory(); print("机器人：记忆已清空。")
                else: print(f"机器人：\n{bot.get_memory_summary()}")
                continue

        # ── 文本对话（默认）───────────────────────────────────
        result = bot.chat_text(user_input)
        print(f"机器人：{result['text_response']}")


if __name__ == "__main__":
    main()
