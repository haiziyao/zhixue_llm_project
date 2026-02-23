# /home/HwHiAiUser/pdf_ocr_demo/ocr_engine.py
import os
from PIL import Image
from pdf2image import convert_from_path
import pytesseract

def ocr_image(image_path, lang='chi_sim+eng'):
    img = Image.open(image_path)
    return pytesseract.image_to_string(img, lang=lang).strip()

def ocr_pdf(pdf_path, lang='chi_sim+eng'):
    images = convert_from_path(pdf_path, dpi=200)
    full_text = ""
    for i, img in enumerate(images):
        page_text = pytesseract.image_to_string(img, lang=lang)
        full_text += f"--- Page {i+1} ---\n{page_text}\n\n"
    return full_text.strip()