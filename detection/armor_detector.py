import cv2
import numpy as np
import math
from itertools import combinations

def preprocess(img):
    """将原始图像转换为HSV图像和膨胀后的二值图。"""

    # BGR转HSV
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

    # 蓝色阈值
    lower_blue = np.array([90, 100, 80])
    upper_blue = np.array([130, 255, 255])

    # 提取蓝色区域
    mask = cv2.inRange(hsv, lower_blue, upper_blue)

    # 创建结构元素
    kernel = cv2.getStructuringElement(
        cv2.MORPH_RECT,
        (3, 5)
    )

    # 膨胀处理
    dilated_mask = cv2.dilate(
        mask,
        kernel,
        iterations=1
    )

    return hsv, dilated_mask

def find_lights(mask):
    """从二值图中提取候选灯条。"""

    # 提取轮廓
    contours, _ = cv2.findContours(
        mask,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    lights = []

    # 遍历所有轮廓
    for contour in contours:

        x, y, w, h = cv2.boundingRect(contour)

        # 计算高宽比
        ratio = h / w

        # 筛选灯条
        if ratio > 2:
            lights.append((x, y, w, h))

    # 从左到右排序
    lights.sort(key=lambda light: light[0])

    return lights

def match_armors(lights, hsv):
    """灯条配对与数字区域验证。"""

    armors = []
    scores = []

    for left, right in combinations(lights, 2):

        x1, y1, w1, h1 = left
        x2, y2, w2, h2 = right

        # 计算灯条中心
        cx1 = x1 + w1 / 2
        cy1 = y1 + h1 / 2

        cx2 = x2 + w2 / 2
        cy2 = y2 + h2 / 2

        # 计算几何特征
        avg_h = (h1 + h2) / 2
        height_ratio = min(h1, h2) / max(h1, h2)

        dx = abs(cx1 - cx2)
        dy = abs(cy1 - cy2)

        distance_ratio = dx / avg_h
        angle = math.degrees(math.atan2(dy, dx))

        # 几何条件筛选
        if not (height_ratio > 0.65
                and angle < 15
                and 1.0 < distance_ratio < 5.0):
            continue

        # 计算数字区域中心
        center_x = (cx1 + cx2) / 2
        center_y = (cy1 + cy2) / 2

        half_w = dx * 0.25
        half_h = avg_h * 0.8

        # 裁剪数字区域
        nx1 = max(0, int(center_x - half_w))
        ny1 = max(0, int(center_y - half_h))
        nx2 = min(hsv.shape[1], int(center_x + half_w))
        ny2 = min(hsv.shape[0], int(center_y + half_h))

        number_roi = hsv[ny1:ny2, nx1:nx2]

        if number_roi.size == 0:
            continue

        # 提取灰白色数字像素
        number_mask = cv2.inRange(
            number_roi,
            (0, 0, 60),
            (179, 70, 255)
        )

        number_ratio = (
            cv2.countNonZero(number_mask)
            / number_mask.size
        )

        if number_ratio < 0.05:
            continue

        # 扩展装甲板区域
        pad_x = int(avg_h * 0.25)
        pad_y = int(avg_h * 0.6)

        left_x = max(0, x1 - pad_x)
        top_y = max(0, min(y1, y2) - pad_y)

        right_x = min(
            hsv.shape[1],
            x2 + w2 + pad_x
        )

        bottom_y = min(
            hsv.shape[0],
            max(y1 + h1, y2 + h2) + pad_y
        )

        # 保存候选框及评分
        armors.append((left_x, top_y, right_x, bottom_y))
        scores.append(number_ratio)

    return armors, scores

def calculate_iou(box1, box2):
    """计算两个矩形框的交并比。"""

    x1, y1, x2, y2 = box1
    x3, y3, x4, y4 = box2

    # 交集区域
    left = max(x1, x3)
    top = max(y1, y3)
    right = min(x2, x4)
    bottom = min(y2, y4)

    # 交集面积
    width = max(0, right - left)
    height = max(0, bottom - top)

    intersection = width * height

    # 各自面积
    area1 = (x2 - x1) * (y2 - y1)
    area2 = (x4 - x3) * (y4 - y3)

    # 并集面积
    union = area1 + area2 - intersection

    if union == 0:
        return 0.0

    return intersection / union

def nms(armors, scores, iou_threshold=0.4):
    """使用非极大值抑制去除重复检测框。"""

    # 按评分从高到低排序
    indices = sorted(
        range(len(armors)),
        key=lambda i: scores[i],
        reverse=True
    )

    keep = []

    while indices:

        # 保留评分最高的框
        current = indices.pop(0)
        keep.append(current)

        remaining = []

        for i in indices:

            iou = calculate_iou(
                armors[current],
                armors[i]
            )

            if iou <= iou_threshold:
                remaining.append(i)

        indices = remaining

    # 返回去重后的装甲板坐标
    return [armors[i] for i in keep]

def detect_armors(img):
    """检测输入图像中的蓝色装甲板，返回矩形框坐标列表。"""

    # 第一步：图像预处理
    hsv, mask = preprocess(img)

    # 第二步：提取候选灯条
    lights = find_lights(mask)

    # 第三步：灯条配对
    armors, scores = match_armors(lights, hsv)

    # 第四步：NMS去重
    results = nms(armors, scores)

    return results