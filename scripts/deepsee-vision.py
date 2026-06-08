#!/usr/bin/env python3
"""
deepsee-vision.py — 为 DeepSeek 提供视觉理解能力

通过 MinerU/PaddleOCR 提取图片/文档中的文本，
调用 DeepSeek API 进行推理分析。

用法:
  deepsee-vision.py extract <路径>            # 提取文本
  deepsee-vision.py ask <路径> "<提示词>"     # 提取+问答（一步完成）
  deepsee-vision.py ask -c <文件> "<提示词>"  # 对已有提取结果提问
  deepsee-vision.py ask -t "<文本>" "<提示词>" # 直接对文本提问

示例:
  deepsee-vision.py extract invoice.jpg
  deepsee-vision.py ask screenshot.png "这个界面有什么问题?"
  deepsee-vision.py ask -c extracted.txt "总结一下"
"""
import argparse
import copy
import json
import os
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print("❌ 缺少依赖: pyyaml。请运行: pip install pyyaml", file=sys.stderr)
    sys.exit(1)


# ---------- 配置加载 ----------

# PaddlePaddle/PaddleOCR 不支持 Python 3.14+，检测并提示用 3.12
if sys.version_info >= (3, 14):
    print("⚠️  PaddlePaddle 不支持 Python 3.14+，请使用 Python 3.12 运行", file=sys.stderr)
    print("   运行: py -3.12 -m deepsee-vision.scripts.deepsee-vision ...", file=sys.stderr)
    print("   或设置别名: alias deepsee='py -3.12 $(which deepsee-vision.py)'", file=sys.stderr)
    print(file=sys.stderr)

CONFIG_PATHS = [
    "./config.yaml",
    str(Path.home() / ".claude" / "skills" / "deepsee-vision" / "config.yaml"),
    str(Path.home() / ".deepsee-vision" / "config.yaml"),
]

DEFAULT_CONFIG = {
    "deepseek": {
        "api_key": "",
        "base_url": "https://api.deepseek.com",
        "model": "deepseek-chat",
        "temperature": 0.7,
        "max_tokens": 4096,
        "max_context_chars": 24000,
    },
    "mineru": {
        "device": "cpu",
        "lang": "ch,en",
        "min_confidence": 0.5,
    },
}


def load_config():
    """加载配置，按优先级合并"""
    config = copy.deepcopy(DEFAULT_CONFIG)
    loaded_path = None
    for path in CONFIG_PATHS:
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                user_config = yaml.safe_load(f)
            if user_config:
                # 深度合并
                for section in ("deepseek", "mineru"):
                    if section in user_config and isinstance(user_config[section], dict):
                        config[section].update(user_config[section])
            loaded_path = path
            break

    if not loaded_path:
        # 提示用户创建配置
        example_path = os.path.join(os.path.dirname(__file__), "..", "config.yaml.example")
        target_path = os.path.join(os.path.dirname(__file__), "..", "config.yaml")
        if os.path.exists(example_path) and not os.path.exists(target_path):
            print(f"💡 首次使用? 请复制配置文件并填入 API Key:", file=sys.stderr)
            print(f"   cp {example_path} {target_path}", file=sys.stderr)
            print(f"   然后编辑 {target_path} 填入 DeepSeek API Key", file=sys.stderr)
            print(file=sys.stderr)
        else:
            print("💡 未找到配置文件。请创建 config.yaml 并填入 DeepSeek API Key:", file=sys.stderr)
            print(f"   参考模板: {example_path}", file=sys.stderr)
            print(file=sys.stderr)

    return config, loaded_path


def check_config(config, loaded_path):
    """检查配置是否完整"""
    if not config["deepseek"]["api_key"]:
        print("❌ 未配置 DeepSeek API Key！", file=sys.stderr)
        print("", file=sys.stderr)
        print(f"   请编辑: {loaded_path or 'config.yaml'}", file=sys.stderr)
        print("   填入你的 api_key (可在 https://platform.deepseek.com/ 获取)", file=sys.stderr)
        sys.exit(1)


# ---------- 文本提取 ----------

SUPPORTED_IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".bmp", ".tiff", ".webp"}
SUPPORTED_DOC_EXTS = {".pdf"}


def extract_text(path: str, lang: str, device: str = "cpu", min_confidence: float = 0.5) -> str:
    """从图片或 PDF 中提取文本"""
    path = os.path.abspath(path)
    if not os.path.exists(path):
        print(f"❌ 文件不存在: {path}", file=sys.stderr)
        sys.exit(1)

    ext = Path(path).suffix.lower()

    if ext in SUPPORTED_IMAGE_EXTS:
        return extract_image(path, lang, device, min_confidence)
    elif ext in SUPPORTED_DOC_EXTS:
        return extract_pdf(path, lang)
    else:
        print(f"❌ 不支持的文件格式: {ext} ({os.path.basename(path)})", file=sys.stderr)
        print(f"   支持的格式: 图片 {', '.join(sorted(SUPPORTED_IMAGE_EXTS))}, PDF", file=sys.stderr)
        sys.exit(1)


def extract_image(path: str, lang: str, device: str = "cpu", min_confidence: float = 0.5) -> str:
    """使用 PaddleOCR 从图片中提取文本"""
    try:
        from paddleocr import PaddleOCR
    except ImportError:
        print("❌ 缺少依赖: PaddleOCR。请运行: pip install paddleocr paddlepaddle", file=sys.stderr)
        sys.exit(1)

    print(f"🔍 正在识别图片: {os.path.basename(path)} ...", file=sys.stderr)

    try:
        lang_map = {
            "ch": "ch",
            "ch,en": "ch",
            "en": "en",
            "japan": "japan",
            "korean": "korean",
        }
        ocr_lang = lang_map.get(lang, "ch")

        ocr = PaddleOCR(
            use_angle_cls=False,
            lang=ocr_lang,
            show_log=False,
        )
        result = ocr.ocr(path, cls=True)
    except Exception as e:
        print(f"❌ OCR 识别失败: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"❌ OCR 识别失败: {e}", file=sys.stderr)
        sys.exit(1)

    lines = []

    for page in result:
        if page is None:
            continue
        for line_info in page:
            text = line_info[1][0]
            confidence = line_info[1][1]
            if confidence >= min_confidence:
                lines.append(text)

    output = "\n".join(lines)
    char_count = len(output.replace("\n", "").replace(" ", ""))

    print(f"✅ 识别完成，共 {len(lines)} 行，{char_count} 字符", file=sys.stderr)

    if not output.strip():
        print("⚠️  未识别到有效文本（置信度过低或图片为空）", file=sys.stderr)

    return output


def extract_pdf(path: str, lang: str) -> str:
    """使用 MinerU (magic-pdf) 从 PDF 中提取文本"""
    import shutil
    import subprocess
    import tempfile

    print(f"📄 正在解析 PDF: {os.path.basename(path)} ...", file=sys.stderr)

    # 检查 magic-pdf 是否可用
    if not shutil.which("magic-pdf"):
        print("❌ 未找到 magic-pdf (MinerU CLI)", file=sys.stderr)
        print("   请运行: pip install magic-pdf", file=sys.stderr)
        print("   或参考: https://github.com/opendatalab/MinerU", file=sys.stderr)
        sys.exit(1)

    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = os.path.join(tmpdir, "output")
            result = subprocess.run(
                ["magic-pdf", "-p", path, "-o", output_dir],
                capture_output=True, text=True, timeout=300,
            )
            if result.returncode != 0:
                print(f"⚠️  magic-pdf 警告: {result.stderr}", file=sys.stderr)

            # magic-pdf 输出结构: output_dir/<pdf_name>/xxx.md
            pdf_name = Path(path).stem
            md_dir = os.path.join(output_dir, pdf_name)

            # 查找 markdown 输出
            md_files = list(Path(md_dir).glob("*.md")) if os.path.exists(md_dir) else []
            if md_files:
                with open(md_files[0], "r", encoding="utf-8") as f:
                    text = f.read()
            else:
                # 尝试查找其他输出
                all_files = list(Path(md_dir).rglob("*")) if os.path.exists(md_dir) else []
                text_files = [f for f in all_files if f.suffix in (".md", ".txt")]
                if text_files:
                    with open(text_files[0], "r", encoding="utf-8") as f:
                        text = f.read()
                else:
                    text = f"[无法提取 PDF 内容: {path}]"

    except subprocess.TimeoutExpired:
        print("❌ PDF 解析超时 (5分钟)", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"❌ PDF 解析失败: {e}", file=sys.stderr)
        sys.exit(1)

    char_count = len(text.replace("\n", "").replace(" ", ""))
    print(f"✅ PDF 解析完成，共 {char_count} 字符", file=sys.stderr)

    if not text.strip():
        print("⚠️  未从 PDF 中提取到文本内容", file=sys.stderr)

    return text


# ---------- DeepSeek API 调用 ----------

SYSTEM_PROMPT = """你是一个拥有视觉理解能力的 AI 助手。
用户通过 OCR/文档解析工具提取了图片或文档中的文本内容，
现在请你基于这些文本内容回答用户的问题。

注意事项：
1. 你无法直接"看到"图片，你看到的是 OCR 提取出的文本
2. 如果文本中有明显 OCR 识别错误（如乱码、错字），请指出
3. 对于表格数据，尽量以结构化方式呈现
4. 如果提取的文本不足以回答问题，请说明"""


def ask_deepseek(config: dict, context_text: str, user_prompt: str, stream: bool = False) -> str:
    """将提取的文本 + 用户问题发送给 DeepSeek API"""
    try:
        from openai import OpenAI
    except ImportError:
        print("❌ 缺少依赖: openai。请运行: pip install openai", file=sys.stderr)
        sys.exit(1)

    ds_config = config["deepseek"]

    client = OpenAI(
        api_key=ds_config["api_key"],
        base_url=ds_config["base_url"],
    )

    # 如果上下文文本很长，截取
    max_context_chars = ds_config.get("max_context_chars", 24000)
    if len(context_text) > max_context_chars:
        context_text = context_text[:max_context_chars] + "\n\n[...内容已截断，完整内容过长]"

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT,
        },
        {
            "role": "user",
            "content": f"""以下是从图片/文档中提取的文本内容：
--- 提取内容开始 ---
{context_text}
--- 提取内容结束 ---

基于以上内容，请回答: {user_prompt}""",
        },
    ]

    print(f"🤖 正在调用 DeepSeek ({ds_config['model']}) ...", file=sys.stderr)

    try:
        response = client.chat.completions.create(
            model=ds_config["model"],
            messages=messages,
            temperature=ds_config["temperature"],
            max_tokens=ds_config["max_tokens"],
            stream=stream,
        )

        if stream:
            collected = []
            for chunk in response:
                if chunk.choices[0].delta.content:
                    content = chunk.choices[0].delta.content
                    print(content, end="", flush=True)
                    collected.append(content)
            print()  # 换行
            return "".join(collected)
        else:
            return response.choices[0].message.content

    except Exception as e:
        error_msg = str(e).lower()
        if "401" in str(e) or "unauthorized" in error_msg:
            print("❌ API Key 无效，请检查 config.yaml 中的 api_key", file=sys.stderr)
        elif "402" in str(e) or "insufficient" in error_msg or "insufficient_quota" in error_msg:
            print("❌ API 余额不足，请充值: https://platform.deepseek.com/", file=sys.stderr)
        elif "rate" in error_msg:
            print("❌ 请求频率过高，请稍后重试", file=sys.stderr)
        else:
            print(f"❌ DeepSeek API 调用失败: {e}", file=sys.stderr)
        sys.exit(1)


# ---------- CLI 入口 ----------

def main():
    config, loaded_path = load_config()

    parser = argparse.ArgumentParser(
        description="deepsee-vision — 为 DeepSeek 赋予视觉理解能力",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  deepsee-vision.py extract invoice.jpg
  deepsee-vision.py ask screenshot.png "这个界面有什么问题?"
  deepsee-vision.py ask -c extracted.txt "总结一下"
        """,
    )
    subparsers = parser.add_subparsers(dest="command", help="子命令")

    # extract 子命令
    extract_parser = subparsers.add_parser("extract", help="从图片/文档中提取文本")
    extract_parser.add_argument("path", help="图片或 PDF 文件路径")
    extract_parser.add_argument("-o", "--output", help="输出文件路径（默认输出到终端）")
    extract_parser.add_argument("--lang", default=config["mineru"]["lang"], help="OCR 语言")

    # ask 子命令
    ask_parser = subparsers.add_parser("ask", help="提取文本并让 DeepSeek 回答")
    ask_parser.add_argument("path", nargs="?", default=None, help="图片/PDF 路径")
    ask_parser.add_argument("prompt", nargs="?", default="", help="向 DeepSeek 提出的问题")
    ask_parser.add_argument("-c", "--context", help="已提取的文本文件路径")
    ask_parser.add_argument("-t", "--text", help="直接传入文本（不做 OCR）")
    ask_parser.add_argument("--lang", default=config["mineru"]["lang"], help="OCR 语言")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    # 提取子命令
    if args.command == "extract":
        text = extract_text(args.path, args.lang, config["mineru"]["device"], config["mineru"]["min_confidence"])

        if args.output:
            try:
                with open(args.output, "w", encoding="utf-8") as f:
                    f.write(text)
                print(f"✅ 提取结果已保存到: {args.output}")
            except OSError as e:
                print(f"❌ 无法写入输出文件: {e}", file=sys.stderr)
                sys.exit(1)
        else:
            print(text)

    # 问答子命令
    elif args.command == "ask":
        check_config(config, loaded_path)
        text = ""

        if args.text:
            text = args.text
        elif args.context:
            try:
                with open(args.context, "r", encoding="utf-8") as f:
                    text = f.read()
            except OSError as e:
                print(f"❌ 无法读取上下文文件: {e}", file=sys.stderr)
                sys.exit(1)
        elif args.path:
            text = extract_text(args.path, args.lang, config["mineru"]["device"], config["mineru"]["min_confidence"])
            if not args.prompt:
                args.prompt = ""
        elif args.prompt:
            # No path provided, just a text prompt — use prompt as direct text
            pass
        else:
            print("❌ 请提供图片路径或文本 (-c 已提取文件 或 -t 直接文本)", file=sys.stderr)
            sys.exit(1)

        if not text.strip():
            if not args.prompt.strip():
                print("⚠️  未能从输入中提取到有效文本", file=sys.stderr)
                sys.exit(1)
            # If we have a prompt but no text, it's a text-only query
            answer = ask_deepseek(config, "", args.prompt, stream=True)
        else:
            answer = ask_deepseek(config, text, args.prompt, stream=True)
        print(answer)


if __name__ == "__main__":
    main()
