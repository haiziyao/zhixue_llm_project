import numpy as np
import cv2

def preprocess_det(img):
    """检测模型预处理"""
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    img = img.astype(np.float32) / 255.0
    img = np.transpose(img, (2, 0, 1))  # HWC to CHW
    img = np.expand_dims(img, axis=0)   # Add batch dim
    return np.ascontiguousarray(img)

def preprocess_rec(img):
    """识别模型预处理"""
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    img = img.astype(np.float32) / 255.0
    img = np.transpose(img, (2, 0, 1))  # HWC to CHW
    img = np.expand_dims(img, axis=0)   # Add batch dim
    return np.ascontiguousarray(img)

def postprocess_det(output, scale_x, scale_y):
    """检测后处理（简化版，需根据你的模型输出调整）"""
    # 假设输出是 [1, 1, 256, 256] 的 heatmap
    # 你需要根据实际模型输出格式修改此函数！
    boxes = [
        [[100, 100], [200, 100], [200, 150], [100, 150]],  # 示例框
        [[300, 200], [400, 200], [400, 250], [300, 250]]
    ]
    # 还原到原图尺寸
    for box in boxes:
        for pt in box:
            pt[0] *= scale_x
            pt[1] *= scale_y
    return boxes

def postprocess_rec(output):
    """识别后处理（简化版，需根据你的模型输出调整）"""
    # 假设输出是字符索引
    # 你需要根据实际模型输出格式和字典修改此函数！
    return "SAMPLE TEXT"
