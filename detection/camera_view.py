import cv2
import numpy as np
import rclpy
from sensor_msgs.msg import Image
from pathlib import Path

# 保存图片的目录
save_dir = Path(__file__).resolve().parent.parent / "results"
save_dir.mkdir(exist_ok=True)

running = True


# 每收到一帧图像，就执行一次这个函数
def image_callback(msg):
    global running

    # 检查图像编码
    if msg.encoding != "rgb8":
        print("不支持的图像编码：", msg.encoding)
        running = False
        return

    # 将 ROS 2 图像数据转换为 NumPy 数组
    image = np.frombuffer(msg.data, dtype=np.uint8)
    image = image.reshape(msg.height, msg.step)
    image = image[:, :msg.width * 3]
    image = image.reshape(msg.height, msg.width, 3)

    # 将RGB 转换为 OpenCV 使用的 BGR
    frame = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

    # 实时显示图像
    cv2.imshow("RM Vision", frame)

    key = cv2.waitKey(1) & 0xFF

    # 按 s 保存当前图片
    if key == ord("s"):
        stamp = msg.header.stamp
        filename = save_dir / f"bevy_{stamp.sec}_{stamp.nanosec:09d}.png"

        if cv2.imwrite(str(filename), frame):
            print("图片已保存：", filename)
        else:
            print("图片保存失败")

    # 按 q 退出程序
    elif key == ord("q"):
        running = False


# 初始化 ROS 2
rclpy.init()

# 创建视觉节点
node = rclpy.create_node("rm_camera_view")

# 订阅仿真器图像
node.create_subscription(
    Image,
    "/image_raw",
    image_callback,
    1
)

print("正在等待仿真器图像……")

try:
    while rclpy.ok() and running:
        rclpy.spin_once(node, timeout_sec=0.1)

except KeyboardInterrupt:
    pass

finally:
    node.destroy_node()
    cv2.destroyAllWindows()

    if rclpy.ok():
        rclpy.shutdown()