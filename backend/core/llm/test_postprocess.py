# test_llm_postprocess.py
import os
import sys

# 添加当前目录到 Python 路径（以便导入 llm_postprocess）
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 设置 API_KEY（如果还没设）
if "SILICONFLOW_API_KEY" not in os.environ:
    os.environ["SILICONFLOW_API_KEY"] = "sk-你的实际密钥"  # ← 替换为你的密钥！

from llm_postprocess import clean_chunk_with_llm

def test_clean_chunk():
    print("🔍 开始测试 clean_chunk_with_llm 函数...\n")

    # 测试用例 1：正常中文（含 OCR 常见错误）
    test1 = "人 工 智 能 是 未 来 的 发 展 方 向 。"
    print(f"输入: {repr(test1)}")
    result1 = clean_chunk_with_llm(test1, timeout=60)
    print(f"输出: {repr(result1)}\n")

    # 测试用例 2：含乱码/错字（模拟 OCR 错误）
    test2 = "今 天 天 气 很 好 ，适 合 出 去 散 步 。"
    print(f"输入: {repr(test2)}")
    result2 = clean_chunk_with_llm(test2, timeout=60)
    print(f"输出: {repr(result2)}\n")

    # 测试用例 3：极端情况 - 空字符串
    test3 = ""
    print(f"输入: {repr(test3)}")
    result3 = clean_chunk_with_llm(test3, timeout=60)
    print(f"输出: {repr(result3)}\n")

    # 测试用例 4：英文 + 中文混合
    test4 = "AI (人工 智能) will change the world."
    print(f"输入: {repr(test4)}")
    result4 = clean_chunk_with_llm(test4, timeout=60)
    print(f"输出: {repr(result4)}\n")

    print("✅ 测试完成！请检查输出是否合理。")

if __name__ == "__main__":
    test_clean_chunk()