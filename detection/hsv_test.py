import math
from itertools import combinations
import cv2
import numpy as np
import sys
from pathlib import Path

# 计算两个矩形框的交并比
def calculate_iou(box1, box2):

    x1, y1, x2, y2 = box1
    x3, y3, x4, y4 = box2

    # 计算交集区域
    left = max(x1, x3)
    top = max(y1, y3)
    right = min(x2, x4)
    bottom = min(y2, y4)

    # 计算交集面积
    width = max(0, right - left)
    height = max(0, bottom - top)

    intersection = width * height

    # 计算两个框各自的面积
    area1 = (x2 - x1) * (y2 - y1)
    area2 = (x4 - x3) * (y4 - y3)

    # 计算并集面积
    union = area1 + area2 - intersection

    if union == 0:
        return 0.0

    return intersection / union

# 获取命令行传入的图片路径
if len(sys.argv) > 1:
    image_path = Path(sys.argv[1])
else:
    image_path = Path("data/samples/armor_close.png")

print("正在检测:", image_path.name)

# 读取图片
img = cv2.imread(str(image_path))

if img is None:
    print("图片读取失败")
    exit()

# 将 BGR 转换为 HSV
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

# 设置蓝色的 HSV 范围
lower_blue = np.array([90, 100, 80])
upper_blue = np.array([130, 255, 255])

# 提取符合条件的像素
mask = cv2.inRange(hsv, lower_blue, upper_blue)

# 创建形态学操作核
kernel = cv2.getStructuringElement(
    cv2.MORPH_RECT,
    (3, 5)
)

# 对二值图进行膨胀
dilated_mask = cv2.dilate(
    mask,
    kernel,
    iterations=1
)

# 显示膨胀结果
cv2.imshow("Dilated Mask", dilated_mask)

# 保存膨胀结果
cv2.imwrite("results/dilated_mask.png", dilated_mask)

# 保留原图中的蓝色区域
blue_result = cv2.bitwise_and(img, img, mask=mask)

# 提取轮廓
contours, hierarchy = cv2.findContours(
    dilated_mask,
    cv2.RETR_EXTERNAL,
    cv2.CHAIN_APPROX_SIMPLE
)

# 输出轮廓数量
print("轮廓数量:", len(contours))

# 复制原始图片
contour_img = img.copy()

# 绘制所有轮廓
cv2.drawContours(
    contour_img,
    contours,
    -1,
    (0, 255, 0),
    1
)

# 遍历每一个轮廓
for i, contour in enumerate(contours):

    # 计算轮廓面积
    area = cv2.contourArea(contour)

    # 获取外接矩形
    x, y, w, h = cv2.boundingRect(contour)

    print(f"轮廓{i}: 面积={area}, x={x}, y={y}, 宽={w}, 高={h}")

    # 标记轮廓编号
    cv2.putText(
        contour_img,
        str(i),
        (x, y - 5),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.4,
        (0, 0, 255),
        1
    )

# 显示轮廓
cv2.imshow("Contours", contour_img)

# 保存结果
cv2.imwrite("results/contours.png", contour_img)

# 创建灯条候选列表
lights = []

# 复制原始图片
light_img = img.copy()

# 遍历所有轮廓
for i, contour in enumerate(contours):

    area = cv2.contourArea(contour)
    x, y, w, h = cv2.boundingRect(contour)

    # 计算高宽比和填充率
    ratio = h / w
    extent = area / (w * h)

    # 打印几何特征
    print(f"轮廓{i}: 高宽比={ratio:.2f}, 填充率={extent:.2f}")

    # 筛选灯条
    if ratio > 2:

        lights.append((x, y, w, h))

        # 绘制绿色外接矩形
        cv2.rectangle(
            light_img,
            (x, y),
            (x+w-1, y+h-1),
            (0, 255, 0),
            1
        )

print("候选灯条数量:", len(lights))

cv2.imshow("Lights", light_img)
cv2.imwrite("results/lights.png", light_img)

# 创建装甲板结果图
armor_img = img.copy()

# 记录候选装甲板
armors = []
scores = []

# 将灯条按照横坐标从左到右排序
lights.sort(key=lambda light: light[0])
print("所有候选灯条:", lights)

# 两两组合灯条
for left, right in combinations(lights, 2):

    x1, y1, w1, h1 = left
    x2, y2, w2, h2 = right

    # 计算两根灯条的中心
    cx1 = x1 + w1 / 2
    cy1 = y1 + h1 / 2

    cx2 = x2 + w2 / 2
    cy2 = y2 + h2 / 2

    # 平均高度
    avg_h = (h1 + h2) / 2

        # 计算高度相似度
    height_ratio = min(h1, h2) / max(h1, h2)

    # 计算中心坐标差
    dx = abs(cx1 - cx2)
    dy = abs(cy1 - cy2)

    # 计算间距比例
    distance_ratio = dx / avg_h

    # 计算倾斜角度
    angle = math.degrees(math.atan2(dy, dx))

    # 调试左侧机器人的灯条组合
    if cx1 < 130 and cx2 < 130:

        print("========== 配对分析 ==========")

        print(f"高度相似度: {height_ratio:.2f}")
        print(f"水平距离: {dx:.2f}")
        print(f"垂直距离: {dy:.2f}")
        print(f"倾斜角度: {angle:.2f}°")
        print(f"间距比例: {distance_ratio:.2f}")

        print("高度条件:", height_ratio > 0.7)
        print("角度条件:", angle < 15)
        print("间距条件:", 1.0 < distance_ratio < 5.0)
    # 判断是否配对成功
    if (height_ratio > 0.65
            and angle < 15
            and 1.0 < distance_ratio < 5.0):
                    # 计算两根灯条之间的中心
        center_x = (cx1 + cx2) / 2
        center_y = (cy1 + cy2) / 2

        # 确定数字区域的范围
        half_w = dx * 0.25
        half_h = avg_h * 0.8

        nx1 = max(0, int(center_x - half_w))
        ny1 = max(0, int(center_y - half_h))

        nx2 = min(img.shape[1], int(center_x + half_w))
        ny2 = min(img.shape[0], int(center_y + half_h))

        # 裁剪数字区域
        number_roi = hsv[ny1:ny2, nx1:nx2]

        if number_roi.size == 0:
            continue

        # 提取灰白色数字像素
        number_mask = cv2.inRange(
            number_roi,
            (0, 0, 60),
            (179, 70, 255)
        )

        # 计算符合条件的像素占比
        number_ratio = (
            cv2.countNonZero(number_mask)
            / number_mask.size
        )

        print(f"候选框中心: ({center_x:.1f}, {center_y:.1f})")
        print(f"数字像素占比: {number_ratio:.3f}")

        # 过滤数字像素过少的候选框
        if number_ratio < 0.05:
            print("数字区域验证失败，过滤该配对")
            continue

        # 向外扩展矩形，包含数字区域
        pad_x = int(avg_h * 0.25)
        pad_y = int(avg_h * 0.6)

        # 防止矩形超出图片边界
        left_x = max(0, x1 - pad_x)
        top_y = max(0, min(y1, y2) - pad_y)

        right_x = min(img.shape[1], x2 + w2 + pad_x)
        bottom_y = min(
            img.shape[0],
            max(y1 + h1, y2 + h2) + pad_y
        )

        # 保存装甲板坐标
        armors.append((left_x, top_y, right_x, bottom_y))
        scores.append(number_ratio)

        # 绘制装甲板矩形
        cv2.rectangle(
            armor_img,
            (left_x, top_y),
            (right_x - 1, bottom_y - 1),
            (0, 255, 0),
            2
        )

print("候选装甲板数量:", len(armors))
for i, armor in enumerate(armors):

    x1, y1, x2, y2 = armor

    print(f"装甲板{i}:")
    print(f"左上角: ({x1}, {y1})")
    print(f"右下角: ({x2}, {y2})")
    print(f"宽度: {x2 - x1}")
    print(f"高度: {y2 - y1}")

# NMS 非极大值抑制
iou_threshold = 0.4

# 按照评分从高到低排列候选框编号
indices = sorted(
    range(len(armors)),
    key=lambda i: scores[i],
    reverse=True
)

# 保存最终保留的候选框编号
keep = []

while indices:

    # 取出评分最高的框
    current = indices.pop(0)
    keep.append(current)

    remaining = []

    # 计算与其他框的重叠程度
    for i in indices:

        iou = calculate_iou(
            armors[current],
            armors[i]
        )

        print(f"框{current}与框{i}的IoU: {iou:.3f}")

        # 保留重叠程度较低的框
        if iou <= iou_threshold:
            remaining.append(i)

    indices = remaining

# 重新复制原图，清除之前绘制的重复框
armor_img = img.copy()

# 绘制去重后的装甲板
for i in keep:

    x1, y1, x2, y2 = armors[i]

    cv2.rectangle(
        armor_img,
        (x1, y1),
        (x2 - 1, y2 - 1),
        (0, 255, 0),
        2
    )

print("NMS前装甲板数量:", len(armors))
print("NMS后装甲板数量:", len(keep))
print("保留的装甲板编号:", keep)

cv2.imshow("Armor Detection", armor_img)

# 创建回归测试结果目录
output_dir = Path("results/regression")
output_dir.mkdir(parents=True, exist_ok=True)

# 根据原始图片名称生成结果文件名
output_path = output_dir / f"{image_path.stem}_result.png"

# 保存检测结果
if not cv2.imwrite(str(output_path), armor_img):
    raise RuntimeError(f"保存失败: {output_path}")

# 输出测试摘要
print("========== 回归测试结果 ==========")
print("测试图片:", image_path.name)
print("轮廓数量:", len(contours))
print("候选灯条数量:", len(lights))
print("NMS前数量:", len(armors))
print("NMS后数量:", len(keep))
print("保存路径:", output_path)

# 显示图片
cv2.imshow("Original", img)
cv2.imshow("Mask", mask)
cv2.imshow("Blue Result", blue_result)

# 保存处理结果
cv2.imwrite("results/blue_mask.png", mask)
cv2.imwrite("results/blue_result.png", blue_result)

cv2.waitKey(0)
cv2.destroyAllWindows()