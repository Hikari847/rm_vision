# RM Vision

ROBOT-Z 算法组视觉方向考核项目。

## 1. 项目简介

本项目基于 Python、OpenCV 和 ROS 2 开展机器人视觉实践，
计划完成以下三项任务：

- 手眼标定（Hand-Eye Calibration）
- 装甲板识别（Armor Detection）
- 装甲板位姿解算（Pose Estimation）

## 2. 开发环境

| 软件 | 版本 |
| --- | --- |
| Ubuntu | 22.04.5 LTS |
| Python | 3.10.12 |
| OpenCV | 4.5.4 |
| NumPy | 1.21.5 |
| ROS 2 | Humble |
| Git | 2.34.1 |

## 3. 项目目录规划

```text
rm_vision/
├── calibration/    手眼标定
├── detection/      装甲板识别
├── pose/           位姿解算
├── data/           原始数据
├── results/        运行结果
├── docs/           项目文档
├── README.md       项目说明
└── test.py         OpenCV 基础测试
```

## 4. OpenCV 基础测试

### 运行方法

在项目根目录执行：

```bash
mkdir -p results
python3 test.py
```

### 实现功能

- 创建 800 × 600 的彩色图像
- 绘制蓝色矩形
- 绘制居中的黄色空心圆
- 添加文字
- 读取像素的 BGR 数值
- 保存、读取并显示图片

### 预期输出

```text
A: [0 0 0]
B: [  0 255 255]
C: [255   0   0]
D: [0 0 0]
Image shape: (600, 800, 3)
OpenCV version: 4.5.4
```

运行结果保存在 results/test2(1).jpg。

## 5. 项目进度

- [x] Ubuntu 基础环境配置
- [x] OpenCV 基础测试
- [x] 图像绘制及像素读取
- [ ] Git 首次提交
- [ ] Bevy 仿真环境搭建
- [ ] ROS 2 图像接收
- [ ] 手眼标定
- [ ] 装甲板识别
- [ ] 装甲板位姿解算
- [ ] 项目复现与验收