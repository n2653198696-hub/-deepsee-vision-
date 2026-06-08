# deepsee-vision 👁️🧠

> 为 DeepSeek 装上眼睛 — 一个 Claude Code Skill，让 DeepSeek 用户也能"看懂"图片和文档。

## 📂 目录结构

```
~/.claude/skills/deepsee-vision/
├── SKILL.md                # Claude Code Skill 定义（核心）
├── config.yaml             # 用户配置（含 API Key，已 .gitignore）
├── config.yaml.example     # 配置模板
├── README.md               # GitHub 项目文档（中文）
├── CLAUDE.md               # 本文件 — 项目说明
├── .gitignore
└── scripts/
    ├── deepsee-vision.py   # 核心引擎（OCR + DeepSeek API）
    └── setup.sh            # 一键安装脚本
```

## 🚀 快速使用

在 Claude Code 中：

```
/deepsee <图片路径> [提示词]
```

示例：

```
/deepsee invoice.jpg 这张发票金额多少？税率是多少？
/deepsee screenshot.png 这个界面有什么 bug？
/deepsee report.pdf 帮我总结这份报告
```

## ⚙️ 技术架构

```
用户输入 /deepsee invoice.jpg
        │
        ▼
┌──────────────────┐
│  PaddleOCR 2.8   │  ← 图片 → 文本
│  / magic-pdf     │     PDF → 结构化内容
└──────┬───────────┘
       │ 提取的文本
       ▼
┌──────────────────┐
│  DeepSeek API    │  ← 文本 + 提示词 → AI 回答
│  (deepseek-chat) │
└──────┬───────────┘
       │ 推理结果
       ▼
   显示给用户
```

## 🔧 核心命令

| 命令 | 说明 |
|------|------|
| `deepsee-vision.py extract <路径>` | 仅提取文本（不调用 API） |
| `deepsee-vision.py ask <路径> "<提示词>"` | 提取 + 问答一步完成 |

## ⚠️ 已知约束

- **PaddlePaddle 不支持 Python 3.14+**，当前用 `py -3.12` 运行
- 已安装依赖：PaddlePaddle 2.6.2, PaddleOCR 2.8, magic-pdf, openai, pyyaml
- DeepSeek API Key 已配置在 `config.yaml` 中
- GPU 可用（NVIDIA），当前配置为 CPU 模式，可在 `config.yaml` 中改 `device: cuda`

## 📝 配置参考

`config.yaml` 关键字段：

```yaml
deepseek:
  api_key: "sk-xxx"           # DeepSeek API Key
  model: "deepseek-chat"      # 或 deepseek-reasoner
  temperature: 0.7
  max_tokens: 4096
  max_context_chars: 24000

mineru:
  device: "cpu"               # cpu / cuda
  lang: "ch,en"               # OCR 语言
  min_confidence: 0.5        # OCR 最小置信度
```

## 🌐 GitHub

```bash
git remote add origin https://github.com/<用户名>/deepsee-vision.git
git push -u origin main
```

## 🧪 测试命令

```bash
# 语法检查
py -3.12 -c "import ast; ast.parse(open('scripts/deepsee-vision.py', encoding='utf-8').read()); print('OK')"

# OCR 提取测试
py -3.12 scripts/deepsee-vision.py extract test.png --lang ch,en

# 完整流程测试
py -3.12 scripts/deepsee-vision.py ask test.png "这是什么？"
```

## 📋 Todo / 未来方向

- [ ] 支持 Word / Excel 文件格式
- [ ] 发布到 GitHub
- [ ] 添加更多 OCR 引擎选项（如 Surya、Tesseract）
- [ ] 优化模型下载体验（预缓存）

---

*创建于 2026-06-08 | 许可证: MIT*
