from flask import Flask
from configs.config import UPLOAD_FOLDER, OUTPUT_FOLDER, MAX_CONTENT_LENGTH
from app.routes.ocr_api import bp_ocr
import os


def create_app():
    app = Flask(__name__)

    # 配置
    app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
    app.config["OUTPUT_FOLDER"] = OUTPUT_FOLDER
    app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LENGTH

    # 确保目录存在
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)

    # 注册蓝图（后端 API）
    app.register_blueprint(bp_ocr)

    return app


if __name__ == "__main__":
    app = create_app()
    print("🚀 Flask 后端已启动：http://0.0.0.0:5000")
    app.run(host="0.0.0.0", port=5000, debug=True)
