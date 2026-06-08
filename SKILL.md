---
name: deepsee-vision
description: Use when users need to understand images, screenshots, scanned documents, or PDFs through DeepSeek API. Triggered by /deepsee command or when a user mentions analyzing an image with DeepSeek.
---

# deepsee-vision

## 简介

**deepsee-vision** 是一个 Claude Code Skill，为 DeepSeek API 用户提供图片/文档的视觉理解能力。

当用户想用 DeepSeek 查看图片内容时，此 Skill 会自动：
1. **提取** — 用 MinerU/PaddleOCR 从图片/PDF 中提取文本
2. **理解** — 把提取的文本发给 DeepSeek API 进行推理分析

## 使用前提

- DeepSeek API Key（在 [platform.deepseek.com](https://platform.deepseek.com) 获取）
- Python 3.8+
- PaddleOCR + magic-pdf（运行 `scripts/setup.sh` 一键安装）

## 命令

### `/deepsee` — 图片理解命令

```
/deepsee <图片路径> [提示词]
```

| 参数 | 说明 | 示例 |
|------|------|------|
| `<图片路径>` | 图片或 PDF 文件路径（必填） | `invoice.jpg`, `report.pdf` |
| `[提示词]` | 你想问 DeepSeek 的问题（可选） | `这张发票金额是多少？` |

### 使用示例

```
用户: /deepsee invoice.jpg 这张发票金额多少？税率是多少？
→ 自动提取发票 OCR 文本 → DeepSeek 分析并回答

用户: /deepsee screenshot.png 这个界面有什么 bug？
→ 自动提取截图文字 → DeepSeek 分析并指出问题

用户: /deepsee report.pdf 帮我总结这份报告
→ MinerU 解析 PDF → DeepSeek 概括要点
```

### 无提示词时

如果只给了路径没给提示词，Claude 会询问用户想了解什么。

## 工作流程

```dot
digraph deepsee_flow {
    "用户输入: /deepsee <图片> [提示词]" [shape=box];
    "文件是否存在?" [shape=diamond];
    "提示文件不存在" [shape=box];
    "提取文本 (PaddleOCR / magic-pdf)" [shape=box];
    "提取到文本?" [shape=diamond];
    "提示未识别到内容" [shape=box];
    "确定提示词" [shape=box];
    "调用 DeepSeek API" [shape=box];
    "显示 AI 回答" [shape=box];

    "用户输入: /deepsee <图片> [提示词]" -> "文件是否存在?";
    "文件是否存在?" -> "提示文件不存在" [label="否"];
    "文件是否存在?" -> "提取文本 (PaddleOCR / magic-pdf)" [label="是"];
    "提取文本 (PaddleOCR / magic-pdf)" -> "提取到文本?";
    "提取到文本?" -> "提示未识别到内容" [label="否"];
    "提取到文本?" -> "确定提示词" [label="是"];
    "确定提示词" -> "调用 DeepSeek API";
    "调用 DeepSeek API" -> "显示 AI 回答";
}
```

## 文件结构

```
deepsee-vision/
├── SKILL.md                        # 本文件
├── config.yaml.example             # 配置模板
├── scripts/
│   ├── deepsee-vision.py           # 核心脚本
│   └── setup.sh                    # 一键安装
└── README.md                       # GitHub 项目文档
```

## 常见问题

### MinerU 是什么？
MinerU 是上海人工智能实验室开源的文档解析工具。本 Skill 使用它来解析 PDF，使用 PaddleOCR（MinerU 内部使用的 OCR 引擎之一）识别图片文字。

### 支持哪些图片格式？
PNG、JPG/JPEG、BMP、TIFF、WebP

### 提示词可以省略吗？
可以。只指定路径而不给提示词时，Claude 会直接提取文本并显示，或者询问你想了解什么。

### DeepSeek 模型支持哪些？
- `deepseek-chat`（DeepSeek V3，推荐）
- `deepseek-reasoner`（DeepSeek R1，深度推理）
可在 `config.yaml` 中切换。

### 提取的文本太长怎么办？
脚本会自动截断长文本（默认 24000 字符），并在结尾标注"[...内容已截断]"。可在 config.yaml 中调整 `max_context_chars`。

### 需要 GPU 吗？
CPU 即可运行，速度慢一些。有 CUDA GPU 可在 config.yaml 中设置 `device: cuda` 加速。

## 配置

参见 `config.yaml.example`，复制为 `config.yaml` 后编辑。

```yaml
deepseek:
  api_key: "sk-your-key"     # DeepSeek API Key（必填）
  base_url: "..."            # API 地址
  model: "deepseek-chat"     # 模型名称
  temperature: 0.7           # 生成温度
  max_tokens: 4096           # 最大生成 Token 数
  max_context_chars: 24000   # 提取文本最大字符数

mineru:
  device: "cpu"              # cpu 或 cuda
  lang: "ch,en"              # OCR 语言
  min_confidence: 0.5        # OCR 最小置信度
```

## 从源码安装

```bash
# 1. 克隆仓库
git clone https://github.com/<你的用户名>/deepsee-vision.git
cd deepsee-vision

# 2. 一键安装依赖
bash scripts/setup.sh

# 3. 配置 API Key
cp config.yaml.example config.yaml
# 编辑 config.yaml，填入你的 DeepSeek API Key

# 4. 在 Claude Code 中使用
/deepsee <图片路径> [提示词]
```
