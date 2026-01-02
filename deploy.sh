#!/bin/bash

# 个人博客系统部署脚本
# 用于在ECS服务器上部署Flask博客应用

set -euo pipefail

echo "开始部署个人博客系统..."

# 选择 Python 解释器（优先 python3.10，兼容指导文档）
PYTHON_BIN=${PYTHON_BIN:-python3.10}
if ! command -v "$PYTHON_BIN" >/dev/null 2>&1; then
	PYTHON_BIN=python3
fi
echo "使用 Python: $PYTHON_BIN"

# 安装Python依赖包
# 使用pip安装requirements.txt中列出的所有依赖
echo "安装Python依赖..."
"$PYTHON_BIN" -m pip install --upgrade pip
"$PYTHON_BIN" -m pip install -r requirements.txt

# 初始化数据库
# 通过Python命令执行数据库创建操作，确保所有表存在
echo "初始化数据库..."
"$PYTHON_BIN" -c "from app import app, db; app.app_context().push(); db.create_all(); print('数据库初始化完成')"

# 关闭调试（生产部署建议关闭）
export FLASK_DEBUG=${FLASK_DEBUG:-0}

# SECRET_KEY 建议通过环境变量设置（不设置也能跑，但不推荐用于生产）
export SECRET_KEY=${SECRET_KEY:-dev-secret-key-change-me}

# 停止之前的进程（如果存在）
echo "停止旧进程（如果存在）..."
pkill -f "python.*app.py" >/dev/null 2>&1 || true
pkill -f "$PYTHON_BIN.*app.py" >/dev/null 2>&1 || true

# 启动Flask应用
# 使用nohup将应用在后台运行，输出重定向到app.log文件
echo "启动Flask应用..."
nohup "$PYTHON_BIN" app.py > app.log 2>&1 &

# 部署完成提示
echo "部署完成！应用正在后台运行..."
echo "查看日志: tail -f app.log"
