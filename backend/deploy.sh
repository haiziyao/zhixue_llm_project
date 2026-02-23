#!/bin/bash

echo "============================================="
echo " 🚀 智学-LLM 一键部署脚本（openEuler / Linux）"
echo "============================================="

# -------------------------------
# 1. 更新软件源
# -------------------------------
echo "[1/6] 更新系统软件源..."
sudo dnf update -y

# -------------------------------
# 2. 安装系统依赖：Tesseract + Poppler
# -------------------------------
echo "[2/6] 安装 OCR 与 PDF 系统依赖..."

sudo dnf install -y tesseract
sudo dnf install -y tesseract-langpack-chi_sim
sudo dnf install -y poppler-utils
sudo dnf install -y gcc gcc-c++ make
sudo dnf install -y python3 python3-devel python3-pip

# -------------------------------
# 3. 创建项目目录（如不存在）
# -------------------------------
echo "[3/6] 创建项目目录结构..."
mkdir -p zhixue_llm
cd zhixue_llm

# -------------------------------
# 4. 生成 Conda 环境（可选）
# -------------------------------
echo "[4/6] 检查 conda 是否存在..."
if command -v conda &> /dev/null
then
    echo "Conda 已安装，自动创建虚拟环境 zhixue_llm_env ..."
    conda create -y -n zhixue_llm_env python=3.10
    echo "激活环境："
    echo "conda activate zhixue_llm_env"
else
    echo "⚠ 未检测到 conda，使用系统 python3 环境。"
fi

# -------------------------------
# 5. Python 依赖安装
# -------------------------------
echo "[5/6] 安装 Python 依赖..."

pip3 install --upgrade pip

pip3 install flask werkzeug pillow pytesseract pdf2image opencv-python psycopg2-binary requests

# -------------------------------
# 6. 环境变量设置
# -------------------------------
echo "[6/6] 设置环境变量..."
echo
read -p "请输入你的 SILICONFLOW_API_KEY（直接回车跳过）： " sf_key

if [ ! -z "$sf_key" ]; then
    echo "export SILICONFLOW_API_KEY=$sf_key" >> ~/.bashrc
    source ~/.bashrc
    echo "已写入 ~/.bashrc"
else
    echo "未设置 API Key，LLM 修复功能将无法使用。"
fi

echo
echo "============================================="
echo " 🎉 部署完成！"
echo "============================================="
echo
echo "你现在可以运行 Web 服务："
echo "  python3 run.py"
echo
echo "浏览器访问：http://<你的IP>:5000"
echo
echo "如需手动启动 Flask："
echo "  export FLASK_APP=run.py"
echo "  flask run --host=0.0.0.0 --port=5000"
echo
echo "---------------------------------------------"
echo " 如果你需要 Dockerfile，我也可以帮你生成！"
echo "---------------------------------------------"
