import cv2

# 读取采集的装甲板图片
img = cv2.imread("data/samples/armor_close.png")

# 检查图片是否成功读取
if img is None:
    print("图片读取失败")
    exit()

# 获取图像尺寸
height,width,channels = img.shape

print("图像宽度：", width)
print("图像高度：", height)
print("通道数量：", channels)

# 读取图像中心像素
pixel = img[120,160]

print("中心像素BGR:", pixel)

# 手动框选ROI
x, y, w, h = cv2.selectROI(
    "Select Armor",
    img,
    showCrosshair=True,
    fromCenter=False
)

cv2.destroyAllWindows()

# 检查是否成功框选
if w == 0 or h == 0:
    print("已取消框选")
    exit()

# 输出矩形框信息
print("左上角坐标:", (x, y))
print("宽度:", w)
print("高度:", h)

# 裁剪装甲板区域
roi = img[y:y+h, x:x+w].copy()

# 复制原图
result = img.copy()

# 绘制绿色矩形框
cv2.rectangle(
    result,
    (x, y),
    (x+w-1, y+h-1),
    (0, 255, 0),
    1
)

# 显示结果
cv2.imshow("Result", result)
cv2.imshow("ROI", roi)

# 保存结果
cv2.imwrite("results/armor_box.png", result)
cv2.imwrite("results/armor_roi.png", roi)

cv2.waitKey(0)
cv2.destroyAllWindows()