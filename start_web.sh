#!/bin/bash

# AI Novel Generator Web 服务器启动脚本

echo "🚀 启动 AI Novel Generator Web 服务器..."

# 检查虚拟环境
if [ -d "venv" ]; then
    echo "📦 激活虚拟环境..."
    source venv/bin/activate
fi

# 启动服务器
cd /workspace
python3 -m novel_gen.web_server --host 0.0.0.0 --port 8000