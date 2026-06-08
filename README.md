# deepsee-vision 🧠👁️

**为 DeepSeek 装上眼睛** — 一个 Claude Code Skill，让 DeepSeek 用户也能"看懂"图片和文档。

## 解决的问题

DeepSeek 本身只能处理文本。当你有一张发票截图、一份扫描件、一个 UI 界面截图时，DeepSeek 无法直接理解图片内容。

**deepsee-vision** 通过 **MinerU** (PaddleOCR) 提取图片中的文字，再发给 DeepSeek API — 相当于给 DeepSeek 装上了"视觉翻译器"。

## 使用效果

```
你:  /deepsee invoice.jpg 这张发票金额多少？税率是多少？
→ 提取到发票上的文字 → DeepSeek 分析并回答

你:  /deepsee screenshot.png 这个界面有什么布局问题？
→ 提取截图中的文字 → DeepSeek 给出分析建议

你:  /deepsee report.pdf 帮我总结这份报告
→ MinerU 解析 PDF → DeepSeek 概括要点
```

## 快速开始

### 前置要求

- [DeepSeek API Key](https://platform.deepseek.com/)（必需）
- Python 3.8+
- Claude Code

### 安装

```bash
# 1. 克隆仓库
git clone https://github.com/<你的用户名>/deepsee-vision.git

# 2. 进入目录
cd deepsee-vision

# 3. 一键安装依赖（使用清华镜像，国内用户友好）
bash scripts/setup.sh

# 4. 配置 API Key
cp config.yaml.example config.yaml
# 编辑 config.yaml，填入你的 DeepSeek API Key
```

### 在 Claude Code 中使用

```bash
claude
> /deepsee invoice.jpg 总结这张发票
> /deepsee screenshot.png 这个界面有什么问题
```

## 命令参考

| 命令 | 说明 |
|------|------|
| `/deepsee <图片> [提示词]` | 提取图片内容并让 DeepSeek 分析 |
| `deepsee-vision.py extract <路径>` | 仅提取文本（不调用 API） |
| `deepsee-vision.py ask <路径> "<提示词>"` | 提取 + 问答一步完成 |

## 技术架构

```
用户输入 /deepsee invoice.jpg
        │
        ▼
┌──────────────────┐
│  PaddleOCR       │  ← 图片 → 文本
│  / magic-pdf     │     PDF → 结构化内容
└──────┬───────────┘
       │ 提取的文本
       ▼
┌──────────────────┐
│  DeepSeek API    │  ← 文本 + 提示词 → AI 回答
└──────┬───────────┘
       │ 推理结果
       ▼
   显示给用户
```

## 文件说明

```
deepsee-vision/
├── SKILL.md                 # Claude Code Skill 定义
├── config.yaml.example      # 配置模板
├── scripts/
│   ├── deepsee-vision.py    # 核心引擎（OCR + API）
│   └── setup.sh             # 一键安装脚本
└── README.md                # 本文件
```

## 技术栈

- [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR) — 百度飞桨 OCR 引擎
- [MinerU](https://github.com/opendatalab/MinerU) — PDF 解析工具
- [DeepSeek API](https://platform.deepseek.com/) — 大模型推理
- Python 3, PyTorch, OpenAI SDK

## 常见问题

### 需要 GPU 吗？
不需要。CPU 可以运行，只是慢一些。有 NVIDIA GPU 可在配置中启用 `device: cuda` 加速。

### 支持哪些格式？
图片: PNG、JPG、JPEG、BMP、TIFF、WebP
文档: PDF

### 准确率如何？
PaddleOCR 对中文印刷体的识别准确率在 95% 以上。手写体或模糊图片会有所下降。

### 和直接问 Claude 看图有什么区别？
- 如果你用 Claude Code，Claude 本身就能看图（直接问就行）
- 如果你**坚持用 DeepSeek** 但需要处理图片，这个 Skill 就是桥梁

## 许可证

MIT

## 贡献

欢迎 PR！如果你有更好的 OCR 方案或想支持更多文件格式，请开 Issue 或提交 PR。
