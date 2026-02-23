# @Version : 1.0
# @Author  : 亥子曜
# @File    : ocr_api.py
# @Time    : 2025/11/23 21:04
from flask import Blueprint, request, jsonify, send_file, current_app
from werkzeug.utils import secure_filename
import os

# OCR 引擎 & LLM 后处理
from core.ocr.engine import ocr_pdf, ocr_image
from core.llm.postprocess import clean_ocr_text_with_llm

bp_ocr = Blueprint("ocr_api", __name__)


@bp_ocr.route("/api/upload", methods=["POST"])
def api_upload():
    file = request.files.get("file")
    if not file:
        return jsonify({"success": False, "message": "未选择文件"}), 400

    filename = secure_filename(file.filename)
    if not filename:
        return jsonify({"success": False, "message": "文件名无效"}), 400

    upload_folder = current_app.config["UPLOAD_FOLDER"]
    output_folder = current_app.config["OUTPUT_FOLDER"]

    os.makedirs(upload_folder, exist_ok=True)
    os.makedirs(output_folder, exist_ok=True)

    input_path = os.path.join(upload_folder, filename)
    file.save(input_path)

    try:
        # ① OCR
        if filename.lower().endswith(".pdf"):
            raw_text = ocr_pdf(input_path)
        elif filename.lower().endswith((".png", ".jpg", ".jpeg")):
            raw_text = ocr_image(input_path)
        else:
            return jsonify({"success": False, "message": "仅支持 PDF/JPG/PNG"}), 400

        # ② LLM 修复
        cleaned_text = raw_text
        txt_filename = os.path.splitext(filename)[0] + "_ocr.txt"

        if os.getenv("SILICONFLOW_API_KEY"):
            try:
                cleaned_text = clean_ocr_text_with_llm(raw_text)
                txt_filename = os.path.splitext(filename)[0] + "_cleaned.txt"
            except Exception as e:
                print(f"LLM 处理异常: {e}")

        # ③ 保存结果文件
        txt_path = os.path.join(output_folder, txt_filename)
        with open(txt_path, "w", encoding="utf-8") as f:
            f.write(cleaned_text)

        # ④ 返回 JSON 给前端
        return jsonify({
            "success": True,
            "download_url": f"/download/{txt_filename}",
            "raw_text": raw_text,
            "cleaned_text": cleaned_text,
        })

    except Exception as e:
        return jsonify({"success": False, "message": f"处理失败: {e}"}), 500


@bp_ocr.route("/download/<filename>", methods=["GET"])
def download_file(filename):
    output_folder = current_app.config["OUTPUT_FOLDER"]
    path = os.path.join(output_folder, filename)
    if os.path.exists(path):
        return send_file(path, as_attachment=True)
    return "文件不存在", 404
