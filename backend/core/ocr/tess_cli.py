#!/usr/bin/env python3
import os
import sys
from PIL import Image
from pdf2image import convert_from_path
import pytesseract

# 设置 Tesseract 路径（通常不需要，除非报错）
# pytesseract.pytesseract.tesseract_cmd = '/usr/bin/tesseract'

def ocr_image(image_path, lang='chi_sim+eng'):
    """对单张图片进行 OCR"""
    img = Image.open(image_path)
    text = pytesseract.image_to_string(img, lang=lang)
    return text.strip()

def ocr_pdf(pdf_path, lang='chi_sim+eng'):
    """将 PDF 每页转为图片并 OCR"""
    print(f"正在将 PDF 转换为图像（可能需要几秒）...")
    images = convert_from_path(pdf_path, dpi=200)  # dpi=200 提高清晰度
    full_text = ""
    for i, img in enumerate(images):
        print(f"正在识别第 {i+1} 页...")
        page_text = pytesseract.image_to_string(img, lang=lang)
        full_text += f"--- Page {i+1} ---\n{page_text}\n\n"
    return full_text.strip()

def main(input_path):
    if not os.path.exists(input_path):
        print(f"错误：文件 {input_path} 不存在！")
        sys.exit(1)

    # 自动判断是 PDF 还是图片
    ext = input_path.lower().split('.')[-1]
    if ext == 'pdf':
        text = ocr_pdf(input_path)
    elif ext in ['jpg', 'jpeg', 'png', 'bmp', 'tiff']:
        text = ocr_image(input_path)
    else:
        print("仅支持 PDF、JPG、PNG 等常见格式！")
        sys.exit(1)

    # 输出结果
    print("\n" + "="*50)
    print("OCR 识别结果：")
    print("="*50)
    print(text)

    # 保存到同名 .txt 文件
    output_path = os.path.splitext(input_path)[0] + '_ocr.txt'
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(text)
    print(f"\n✅ 结果已保存到: {output_path}")

if __name__ == '__main__':
    if len(sys.argv) != 2:
        print("用法: python3 tess_ocr.py <图片或PDF路径>")
        print("示例: python3 tess_ocr.py document.pdf")
        print("     python3 tess_ocr.py photo.jpg")
        sys.exit(1)
    main(sys.argv[1])