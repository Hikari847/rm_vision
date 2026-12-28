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
├── calibration/          手眼标定
├── detection/            装甲板识别
│   └── camera_view.py    ROS 2 图像接收与保存
├── pose/                 位姿解算
├── data/                 原始数据
│   └── samples/          仿真图像样例
├── results/              运行结果
├── docs/                 项目文档
├── .gitignore            Git 忽略规则
├── README.md             项目说明
└── test.py               OpenCV 基础测试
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

## 5. Bevy 仿真与 ROS 2 图像采集

### 实现功能

- 搭建 Windows 端 Bevy RoboMaster 仿真环境
- 实现 Windows 与 Ubuntu 虚拟机之间的 ROS 2 通信
- 订阅仿真器发布的相机图像
- 使用 OpenCV 实时显示图像
- 保存原始图像，用于后续装甲板识别

### 数据传输流程

```text
Windows
Bevy RoboMaster 仿真器
        ↓
ROS 2 发布 /image_raw
        ↓
Ubuntu 虚拟机
ROS 2 订阅图像
        ↓
OpenCV 图像处理与显示
        ↓
保存图像
```

### 运行方法

确保 Windows 端仿真器已启动并发布图像。

在 Ubuntu 项目根目录执行：

```bash
source /opt/ros/humble/setup.bash
export ROS_DOMAIN_ID=23
export ROS_LOCALHOST_ONLY=0

mkdir -p results
python3 detection/camera_view.py
```

操作说明：

- 按 `s` 保存当前图像
- 按 `q` 退出图像窗口

采集的原始图像保存在 `results/` 目录下。

### 测试结果

| 测试项目 | 测试结果 |
| --- | --- |
| 图像话题 | /image_raw |
| 消息类型 | sensor_msgs/msg/Image |
| 图像分辨率 | 320 × 240 |
| 图像编码 | RGB8 |
| 图像接收频率 | 约 89 Hz |
| 图像保存格式 | PNG |

### 图像采集样例

#### 近距离装甲板

![近距离装甲板](data/samples/armor_close.png)

#### 多目标场景

![多目标场景](data/samples/armor_multi.png)

#### 复杂背景场景

![复杂背景场景](data/samples/armor_complex.png)

### 遇到的问题及解决方法

| 问题 | 解决方法 |
| --- | --- |
| Bevy 纹理格式编译错误 | 显式指定 Rgba8UnormSrgb 纹理格式 |
| 仿真器运行时发生 panic | 对装甲板中心节点查询增加空值处理 |
| 高分辨率图像传输大量丢帧 | 将图像分辨率由 1440 × 1080 调整为 320 × 240 |

## 6. 项目进度

- [x] Ubuntu 基础环境配置
- [x] OpenCV 基础测试
- [x] 图像绘制及像素读取
- [x] Git 首次提交
- [x] Bevy 仿真环境搭建
- [x] Windows 与 Ubuntu 跨系统 ROS 2 通信
- [x] ROS 2 图像接收与实时显示
- [x] 仿真图像采集与保存
- [ ] 手眼标定
- [ ] 装甲板识别
- [ ] 装甲板位姿解算
- [ ] 项目复现与验收