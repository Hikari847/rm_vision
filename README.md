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
├── ├── detection/
│   ├── camera_view.py      ROS 2 图像接收
│   ├── annotate.py         手工框选与图像裁剪
│   ├── hsv_test.py         传统视觉算法实验
│   ├── armor_detector.py   装甲板检测核心算法
│   └── test_detector.py    检测算法回归测试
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

## 6. 基于传统视觉的装甲板检测

### 实现功能

- 基于 HSV 颜色空间提取蓝色区域
- 使用形态学膨胀改善远距离灯条断裂问题
- 提取轮廓并筛选候选灯条
- 根据几何特征进行灯条配对
- 使用数字区域像素占比过滤错误配对
- 使用 NMS 去除重复检测框
- 实现检测算法的模块化封装

### 算法流程

```text
输入原始图像
      ↓
BGR 转 HSV
      ↓
颜色阈值分割
      ↓
形态学膨胀
      ↓
轮廓提取
      ↓
候选灯条筛选
      ↓
灯条几何配对
      ↓
数字区域验证
      ↓
NMS 去重
      ↓
输出装甲板坐标
```

### 核心算法模块

| 函数 | 功能 |
| --- | --- |
| preprocess() | 图像预处理 |
| find_lights() | 候选灯条提取 |
| match_armors() | 灯条配对与数字区域验证 |
| calculate_iou() | 计算矩形框交并比 |
| nms() | 非极大值抑制 |
| detect_armors() | 完整装甲板检测流程 |

### 主要参数

| 参数 | 数值 |
| --- | --- |
| HSV 下限 | (90, 100, 80) |
| HSV 上限 | (130, 255, 255) |
| 膨胀核尺寸 | 3 × 5 |
| 灯条高宽比 | > 2 |
| 灯条高度相似度 | > 0.65 |
| 灯条中心连线倾角 | < 15° |
| 灯条间距比例 | 1.0 ~ 5.0（不含端点） |
| 数字区域像素占比 | ≥ 0.05 |
| NMS IoU 阈值 | 0.4 |

### 运行方法

在项目根目录执行：

```bash
python3 detection/test_detector.py
```

### 检测效果

#### 近距离场景

![近距离检测](docs/detection/armor_close.png)

#### 多目标场景

![多目标检测](docs/detection/armor_multi.png)

#### 复杂背景场景

![复杂背景检测](docs/detection/armor_complex.png)

### 回归测试结果

| 测试场景 | 实际装甲板数 | 检测数量 | 漏检 | 误检 |
| --- | --- | --- | --- | --- |
| 近距离 | 1 | 1 | 0 | 0 |
| 多目标 | 3 | 3 | 0 | 0 |
| 复杂背景 | 1 | 1 | 0 | 0 |
| 合计 | 5 | 5 | 0 | 0 |

以上结果来自三张参与算法调试的仿真样例，
后续将使用独立测试数据和连续视频帧评估算法性能。

### 遇到的问题及解决方法

| 问题 | 解决方法 |
| --- | --- |
| 倾斜灯条被错误过滤 | 调整几何特征筛选条件 |
| 倾斜装甲板配对失败 | 引入灯条中心连线倾角 |
| 不同装甲板的灯条错误配对 | 增加数字区域验证 |
| 远距离灯条断裂 | 引入形态学膨胀 |
| 同一目标出现重复检测框 | 使用 IoU 和 NMS 去重 |

## 7. 项目进度

- [x] Ubuntu 基础环境配置
- [x] OpenCV 基础测试
- [x] 图像绘制及像素读取
- [x] Git 首次提交
- [x] Bevy 仿真环境搭建
- [x] Windows 与 Ubuntu 跨系统 ROS 2 通信
- [x] ROS 2 图像接收与实时显示
- [x] 仿真图像采集与保存
--[x] ROI 手工框选与图像裁剪
- [x] HSV 颜色分割与二值化
- [x] 轮廓提取与灯条筛选
- [x] 灯条配对与装甲板检测
- [x] NMS 非极大值抑制
- [x] 检测算法模块化封装
- [x] 三种仿真场景回归测试
- [ ] ROS 2 实时装甲板检测
- [ ] 装甲板数字分类
- [ ] 手眼标定
- [ ] 装甲板位姿解算
- [ ] 独立数据集性能评估
- [ ] 项目复现与验收