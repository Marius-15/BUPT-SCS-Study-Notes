
@echo off
echo 正在创建虚拟环境...
python -m venv env
call env\Scripts\activate
echo 正在安装依赖库...
pip install -r requirements.txt
echo 正在运行实验代码...
python mnist_cnn_experiment.py
pause
