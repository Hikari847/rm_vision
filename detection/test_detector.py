import cv2
from pathlib import Path
from armor_detector import detect_armors

# 测试图片及预期检测数量
samples = {
    "armor_close.png": 1,
    "armor_multi.png": 3,
    "armor_complex.png": 1
}

# 创建结果目录
output_dir = Path("results/refactored")
output_dir.mkdir(parents=True, exist_ok=True)

# 遍历测试图片
for filename, expected in samples.items():

    image_path = Path("data/samples") / filename

    img = cv2.imread(str(image_path))

    if img is None:
        raise FileNotFoundError(image_path)

    # 调用封装好的检测算法
    armors = detect_armors(img)

    print("==========")
    print("测试图片:", filename)
    print("预期数量:", expected)
    print("检测数量:", len(armors))
    print("装甲板坐标:", armors)

    if len(armors) == expected:
        print("数量测试通过")
    else:
        print("数量测试失败")

    # 绘制检测结果
    result = img.copy()

    for x1, y1, x2, y2 in armors:

        cv2.rectangle(
            result,
            (x1, y1),
            (x2 - 1, y2 - 1),
            (0, 255, 0),
            2
        )

    # 保存检测结果
    output_path = output_dir / filename

    if not cv2.imwrite(str(output_path), result):
        raise RuntimeError("图片保存失败")

    # 显示检测结果
    cv2.imshow("Armor Detection", result)
    cv2.waitKey(0)

cv2.destroyAllWindows()