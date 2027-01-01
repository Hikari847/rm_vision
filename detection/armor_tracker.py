from armor_detector import calculate_iou


class ArmorTracker:

    def __init__(self):

        # 保存上一次调用跟踪器的时间
        self.last_update = None

        # 保存历史目标
        self.tracks = []

        # IoU匹配阈值
        self.iou_threshold = 0.25

        # 最多允许连续丢失2帧
        self.max_lost = 2

        # 历史目标最长允许参与匹配100毫秒
        self.max_match_age = 0.10

        # 漏检后历史位置最多补偿60毫秒
        self.max_hold_age = 0.06

    def update(self, armors, now):

        # 保留仍然可以参与匹配的历史目标
        old_tracks = [
            track for track in self.tracks
            if now - track["time"] <= self.max_match_age
        ]

        pairs = []

        # 计算历史目标与当前目标之间的IoU
        for i, track in enumerate(old_tracks):

            for j, box in enumerate(armors):

                iou = calculate_iou(track["box"], box)

                if iou >= self.iou_threshold:
                    pairs.append((iou, i, j))

        # 优先匹配IoU较大的组合
        pairs.sort(reverse=True)

        used_old = set()
        used_new = set()

        new_tracks = []

        # 处理匹配成功的目标
        for iou, i, j in pairs:

            if i in used_old or j in used_new:
                continue

            used_old.add(i)
            used_new.add(j)

            new_tracks.append({
                "box": armors[j],
                "confirmed": True,
                "lost": 0,
                "time": now
            })

        # 处理暂时丢失的目标
        for i, track in enumerate(old_tracks):

            if i in used_old:
                continue

        # 距离上一次成功检测的时间
            age = now - track["time"]

        # 同时满足三个条件才允许补偿
            if (
                track["confirmed"]
                and track["lost"] < self.max_lost
                and age <= self.max_hold_age
            ):
                track["lost"] += 1
                new_tracks.append(track)

        # 处理新出现的目标
        for j, box in enumerate(armors):

            if j not in used_new:

                new_tracks.append({
                    "box": box,
                    "confirmed": False,
                    "lost": 0,
                    "time": now
                })

        # 保存已经确认的目标
        result = [
            (track["box"], track["lost"])
            for track in new_tracks
            if track["confirmed"]
        ]

        # 检查跟踪异常
        if self.last_update is not None:

            dt = (now - self.last_update) * 1000

            if len(armors) == 2 and len(result) == 0:

                print("========== 跟踪异常 ==========")
                print(f"帧间隔: {dt:.2f} ms")
                print(f"当前检测数量: {len(armors)}")
                print(f"原历史目标数量: {len(self.tracks)}")
                print(f"过滤后历史目标数量: {len(old_tracks)}")
                print(f"成功匹配数量: {len(used_new)}")
                print(f"最终跟踪数量: {len(result)}")
                print("=============================")

        # 更新历史记录
        self.tracks = new_tracks

        # 更新时间
        self.last_update = now

        return result