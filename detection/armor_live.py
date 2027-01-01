import cv2
import numpy as np
import rclpy
import time
from sensor_msgs.msg import Image
from pathlib import Path
from armor_detector import detect_armors
from armor_tracker import ArmorTracker

# 保存图片的目录
save_dir = Path(__file__).resolve().parent.parent / "results"
save_dir.mkdir(exist_ok=True)

running = True
tracker = ArmorTracker()
det_count = {}
track_count = {}
# 性能统计
fps = 0.0
avg_time = 0.0
frame_stats = []


# 每收到一帧图像，就执行一次这个函数
def image_callback(msg):
    global running, fps, avg_time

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

        # RGB转换为BGR
    frame = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

        # 记录检测开始时间
    start = time.perf_counter()

    # 执行装甲板检测
    armors = detect_armors(frame)

    # 记录检测结束时间
    end = time.perf_counter()

    # 更新目标跟踪状态
    tracked_armors = tracker.update(armors, end)
    det_num = len(armors)
    track_num = len(tracked_armors)

    det_count[det_num] = det_count.get(det_num, 0) + 1
    track_count[track_num] = track_count.get(track_num, 0) + 1

    # 转换成毫秒
    detect_time = (end - start) * 1000

    # 保存每帧的统计信息
    frame_stats.append((start, detect_time, len(armors)))

    # 每60帧统计一次
    if len(frame_stats) >= 60:

        duration = frame_stats[-1][0] - frame_stats[0][0]

        if duration > 0:
            fps = 59 / duration

        avg_time = sum(
            item[1] for item in frame_stats
        ) / len(frame_stats)

        counts = [item[2] for item in frame_stats]

        print("========== 性能统计 ==========")
        print(f"处理帧率: {fps:.2f} FPS")
        print(f"平均检测耗时: {avg_time:.2f} ms")
        print(f"未检测到目标的帧数: {counts.count(0)}")
        print(f"检测到一个目标的帧数: {counts.count(1)}")
        print(f"检测到多个目标的帧数: {sum(n > 1 for n in counts)}")
        print("原始检测数量分布:", dict(sorted(det_count.items())))
        print("跟踪输出数量分布:", dict(sorted(track_count.items())))

        det_count.clear()
        track_count.clear()
        frame_stats.clear()

    # 复制原始图像
    result = frame.copy()

    # 绘制跟踪后的装甲板
    for box, lost in tracked_armors:

        x1, y1, x2, y2 = box

        # 绿色表示当前帧检测成功
        # 黄色表示暂时使用历史位置
        if lost == 0:
            color = (0, 255, 0)
        else:
            color = (0, 255, 255)

        cv2.rectangle(
            result,
            (x1, y1),
            (x2 - 1, y2 - 1),
            color,
            2
        )

        cv2.rectangle(
            result,
            (x1, y1),
            (x2 - 1, y2 - 1),
            (0, 255, 0),
            2
        )

    # 显示检测数量
    cv2.putText(
        result,
        f"Det: {len(armors)} Track: {len(tracked_armors)}",
        (10, 25),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (0, 255, 0),
        2
    )

        # 显示实时处理帧率
    cv2.putText(
        result,
        f"FPS: {fps:.1f}",
        (10, 48),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        (0, 255, 255),
        1
    )

    # 显示平均检测耗时
    cv2.putText(
        result,
        f"Time: {avg_time:.2f} ms",
        (10, 68),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        (0, 255, 255),
        1
    )
    
    # 实时显示检测结果
    cv2.imshow("RM Armor Detection", result)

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