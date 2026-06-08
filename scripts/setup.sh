#!/bin/bash
# deepsee-vision 一键安装脚本
# 适用于中国区 DeepSeek 用户
set -e

echo "========================================"
echo " deepsee-vision 依赖安装"
echo " 为 DeepSeek 用户提供视觉理解能力"
echo "========================================"

# 使用清华 PyPI 镜像加速
PIP_MIRROR="https://pypi.tuna.tsinghua.edu.cn/simple"

# 避免因 PEP 668 (externally-managed-environment) 导致安装失败
export PIP_REQUIRE_VIRTUALENV=0

# 检测 Python（优先使用 Python 3.12，因为 PaddlePaddle 不支持 3.14+）
PYTHON=""
if command -v py &> /dev/null; then
    # Windows: 使用 py 启动器
    PYTHON="py -3.12"
elif python3.12 --version &> /dev/null; then
    PYTHON="python3.12"
elif python3 --version &> /dev/null; then
    PY_VER=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
    if [ "$PY_VER" = "3.12" ] || [ "$PY_VER" = "3.11" ] || [ "$PY_VER" = "3.10" ]; then
        PYTHON="python3"
    else
        echo "⚠️  当前 Python 版本为 $PY_VER，PaddlePaddle 最高支持 Python 3.12"
        echo "   建议安装 Python 3.12 后重试"
    fi
fi

if [ -z "$PYTHON" ]; then
    PYTHON="python3"
fi

PIP="$PYTHON -m pip"

# 检测 Python
if ! command -v ${PYTHON%% *} &> /dev/null; then
    echo "❌ 未找到 Python 3.12，请先安装 Python 3.8+"
    echo "   推荐使用 Python 3.12 (https://www.python.org/downloads/release/python-3129/)"
    exit 1
fi

# 检测 pip
if ! $PYTHON -m pip --version &> /dev/null; then
    $PYTHON -m ensurepip || {
        echo "❌ 请先安装 pip"
        exit 1
    }
fi

echo "📦 安装基础 Python 依赖..."
# DeepSeek 使用 OpenAI 兼容 API，需安装 openai SDK
$PIP install --upgrade -i "$PIP_MIRROR" pyyaml openai 2>&1

# GPU 检测：如果 nvidia-smi 可用，询问是否安装 GPU 版 PaddlePaddle
INSTALL_PADDLE="paddlepaddle"
if command -v nvidia-smi &> /dev/null; then
    echo "🖥️  检测到 NVIDIA GPU（nvidia-smi 可用）"
    read -r -p "是否安装 PaddlePaddle GPU 版 (paddlepaddle-gpu)？[y/N] " USE_GPU
    if [[ "$USE_GPU" =~ ^[Yy]$ ]]; then
        INSTALL_PADDLE="paddlepaddle-gpu"
    fi
fi

echo "📦 安装 ${INSTALL_PADDLE}..."
$PIP install --upgrade -i "$PIP_MIRROR" "$INSTALL_PADDLE" 2>&1

echo "📦 安装 PaddleOCR..."
$PIP install --upgrade -i "$PIP_MIRROR" paddleocr 2>&1

echo "📦 安装 MinerU (magic-pdf)..."
$PIP install --upgrade -i "$PIP_MIRROR" magic-pdf 2>&1

# 创建符号链接到 .claude/skills
SKILL_SRC="$(cd "$(dirname "$0")/.." && pwd)"
SKILL_DST="$HOME/.claude/skills/deepsee-vision"

if [ "$SKILL_SRC" != "$SKILL_DST" ]; then
    mkdir -p "$HOME/.claude/skills"
    if [ -L "$SKILL_DST" ] || [ -d "$SKILL_DST" ]; then
        echo "⚠️  目标路径已存在: $SKILL_DST"
    else
        ln -s "$SKILL_SRC" "$SKILL_DST"
        echo "🔗 已创建符号链接: $SKILL_DST → $SKILL_SRC"
    fi
fi

# 提示配置
echo ""
echo "========================================"
echo " ✅ 安装完成！"
echo "========================================"
echo ""
echo "下一步:"
echo "1. 复制配置文件:"
echo "   cp config.yaml.example config.yaml"
echo ""
echo "2. 编辑 config.yaml，填入你的 DeepSeek API Key"
echo ""
echo "3. 在 Claude Code 中使用:"
echo "   /deepsee <图片路径> [提示词]"
echo ""
echo "示例:"
echo "   /deepsee invoice.jpg 总结这张发票"
echo "   /deepsee screenshot.png 这个界面有什么问题"
echo "========================================"
