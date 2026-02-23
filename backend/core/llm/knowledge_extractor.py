import os
import requests
import json

API_URL = "https://api.siliconflow.cn/v1/chat/completions"
API_KEY = os.getenv("SILICONFLOW_API_KEY")


def extract_knowledge_and_score(text: str, course: str = ""):
    """
    输入：文本
    输出：
    {
        "knowledge_points": [...],
        "scores": {...},
        "summary": "..."
    }
    """
    if not API_KEY:
        raise EnvironmentError("Missing SILICONFLOW_API_KEY")

    if not text.strip():
        return {"knowledge_points": [], "scores": {}, "summary": "文本为空"}

    prompt = f"""
你是一名{course or "学科"}老师，请阅读下列文本，并从中提取知识点，评分每个知识点掌握程度并总结。

输出严格 JSON：
{{
  "knowledge_points": ["知识点1", "知识点2"],
  "scores": {{"知识点1": 80, "知识点2": 66}},
  "summary": "一句话总结"
}}

正文内容：
{text}
"""

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": "Qwen/Qwen3-8B",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.2,
        "max_tokens": 2048,
        "stream": False,
    }

    response = requests.post(API_URL, json=payload, headers=headers, timeout=120)
    response.raise_for_status()

    content = response.json()["choices"][0]["message"]["content"]

    try:
        return json.loads(content)
    except Exception:
        return {
            "knowledge_points": [],
            "scores": {},
            "summary": f"解析失败，原始返回：{content[:200]}"
        }
