# /home/HwHiAiUser/pdf_ocr_demo/llm_postprocess.py
import os
import requests
import re
from typing import List
import traceback

API_URL = "https://api.siliconflow.cn/v1/chat/completions"
API_KEY = os.getenv("SILICONFLOW_API_KEY")
print("🔑 API_KEY 类型:", type(API_KEY))
print("🔑 API_KEY 值前10字符:", repr(API_KEY[:10] if API_KEY else "None"))
if not API_KEY:
    raise EnvironmentError("请设置环境变量: export SILICONFLOW_API_KEY='your_new_key'")


def split_text_by_semantic_chunks(
    text: str,
    max_chunk_size: int = 5000,
    min_chunk_size: int = 200   # ← 新增：最小块长度
) -> List[str]:
    """
    按语义边界智能分块，避免过短块
    """
    if len(text) <= max_chunk_size:
        return [text.strip()] if text.strip() else []

    paragraphs = [p.strip() for p in text.split('\n') if p.strip()]
    if not paragraphs:
        return []

    chunks = []
    current_chunk = ""

    for para in paragraphs:
        # 如果加入当前段落后不超过 max，就加入
        if len(current_chunk) + len(para) + 1 <= max_chunk_size:
            current_chunk += para + "\n"
        else:
            # 检查当前块是否太短
            if len(current_chunk) < min_chunk_size and chunks:
                # 合并到上一块（前提是上一块加上它不超限）
                if len(chunks[-1]) + len(current_chunk) + len(para) + 2 <= max_chunk_size:
                    chunks[-1] += "\n" + current_chunk + para
                    current_chunk = ""
                else:
                    # 无法合并，则单独成块（即使短）
                    chunks.append(current_chunk.strip())
                    current_chunk = para + "\n"
            else:
                # 当前块够长，直接保存
                if current_chunk.strip():
                    chunks.append(current_chunk.strip())
                current_chunk = para + "\n"

            # 处理超长段落（单段 > max_chunk_size）
            while len(current_chunk) > max_chunk_size:
                # 尝试在句号等处分割
                split_pos = -1
                for end in ['。', '！', '？', '；', '……', '.']:
                    pos = current_chunk.rfind(end, 0, max_chunk_size)
                    if pos != -1:
                        split_pos = pos + 1
                        break
                if split_pos == -1:
                    split_pos = max_chunk_size  # 强制切

                part = current_chunk[:split_pos]
                if len(part.strip()) >= min_chunk_size or not chunks:
                    chunks.append(part.strip())
                else:
                    # 太短，尝试合并到上一块
                    if chunks and len(chunks[-1]) + len(part) <= max_chunk_size:
                        chunks[-1] += " " + part.strip()
                    else:
                        chunks.append(part.strip())
                current_chunk = current_chunk[split_pos:].lstrip()

    # 处理最后一块
    if current_chunk.strip():
        if len(current_chunk) < min_chunk_size and chunks:
            # 合并到上一块
            if len(chunks[-1]) + len(current_chunk) <= max_chunk_size:
                chunks[-1] += "\n" + current_chunk.strip()
            else:
                chunks.append(current_chunk.strip())
        else:
            chunks.append(current_chunk.strip())

    # 最终兜底：过滤空块
    chunks = [c for c in chunks if c.strip()]
    return chunks if chunks else [text.strip()]

def clean_chunk_with_llm(chunk: str, timeout: int = 30) -> str:
    """修复单个文本块"""
    prompt = (
        "你是一个专业的中文文档校对专家。请对以下 OCR 识别片段进行智能修复：\n"
        "- 修正错别字、乱码、多余空格\n"
        "- 合并被错误断开的词语或句子\n"
        "- 删除页眉页脚、页码、水印等干扰\n"
        "- 保持内容原意，不要添加虚构信息\n"
        "- 输出必须是干净、连贯的中文文本\n\n"
        "-保证不对原文做任何的更改，只修复你确定错误的片段\n"
        "OCR 片段：\n"
        f"{chunk}\n\n"
        "修复后的文本："
    )

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": "Qwen/Qwen3-8B",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.2,
        "max_tokens": 2048,
        "stream": False
    }

    try:
        # 注意：这里确保用 json= 或手动序列化
        response = requests.post(
            "https://api.siliconflow.cn/v1/chat/completions",
            headers=headers,
            json=payload,
            timeout=100
        )
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"].strip()

    except Exception as e:
        print("💥 LLM 调用失败！完整错误信息：")
        traceback.print_exc()  # ← 打印详细堆栈
        return "[AI修复失败]"

def clean_ocr_text_with_llm(ocr_text: str, timeout_per_chunk: int = 30) -> str:
    """
    自动分块 + 批量修复长文本
    """
    if not ocr_text.strip():
        return ""

    # 第一步：智能分块
    chunks = split_text_by_semantic_chunks(ocr_text, max_chunk_size=5000)
    print(f"📌 OCR 文本过长，已自动分为 {len(chunks)} 个语义块进行处理...")

    # 第二步：逐块修复
    cleaned_chunks = []
    for i, chunk in enumerate(chunks, 1):
        print(f"🔄 正在修复第 {i}/{len(chunks)} 块...")
        cleaned = clean_chunk_with_llm(chunk, timeout=timeout_per_chunk)
        cleaned_chunks.append(cleaned)

    # 第三步：合并结果
    final_text = "\n\n".join(cleaned_chunks)
    return final_text