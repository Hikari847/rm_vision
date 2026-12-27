import cv2
import numpy as np

# 1. 创建一张黑色背景的图片
img = np.zeros((600, 800, 3), dtype=np.uint8)

# 2. 绘制蓝色矩形
cv2.rectangle(img, (80, 150), (320, 350), (255,0, 0), 3)

# 3. 绘制黄色实心圆
cv2.circle(img, (400, 300), 100, (0, 255, 255),3)

# 4. 添加白色文字
cv2.putText(img, "ROBOT-Z Vision", (100, 80),
            cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 255), 3)

print("A:", img[300,400])
print("B:", img[300,500])
print("C:", img[150,80])
print("D:", img[0,0])
# 5. 保存图片
cv2.imwrite("results/test2(1).jpg", img)

# 6. 重新读取图片
image = cv2.imread("results/test2(1).jpg")

# 7. 输出图片信息
print("Image shape:", image.shape)
print("OpenCV version:", cv2.__version__)

# 8. 显示图片
cv2.imshow("RM Vision", image)

# 9. 等待按键后关闭窗口
cv2.waitKey(0)
cv2.destroyAllWindows()
