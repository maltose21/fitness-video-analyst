# MediaPipe Pose 视觉动作识别

当 Whisper 转录效果不佳或需要视觉辅助验证时使用。

## 初始化 + 姿态序列提取

```python
import cv2
import mediapipe as mp
import json
import numpy as np

mp_pose = mp.solutions.pose
pose = mp_pose.Pose(model_complexity=1, min_detection_confidence=0.5, min_tracking_confidence=0.5)

cap = cv2.VideoCapture("/tmp/fitness_video_full.mp4")
fps = cap.get(cv2.CAP_PROP_FPS)
total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

sample_interval = 5  # 每5帧采一次
frame_idx = 0
pose_sequence = []

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break
    if frame_idx % sample_interval == 0:
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = pose.process(rgb)
        if results.pose_landmarks:
            landmarks = results.pose_landmarks.landmark
            keypoints = {
                "frame": frame_idx, "time": frame_idx / fps,
                "left_shoulder": [landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER].x, landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER].y],
                "right_shoulder": [landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER].x, landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER].y],
                "left_elbow": [landmarks[mp_pose.PoseLandmark.LEFT_ELBOW].x, landmarks[mp_pose.PoseLandmark.LEFT_ELBOW].y],
                "right_elbow": [landmarks[mp_pose.PoseLandmark.RIGHT_ELBOW].x, landmarks[mp_pose.PoseLandmark.RIGHT_ELBOW].y],
                "left_wrist": [landmarks[mp_pose.PoseLandmark.LEFT_WRIST].x, landmarks[mp_pose.PoseLandmark.LEFT_WRIST].y],
                "right_wrist": [landmarks[mp_pose.PoseLandmark.RIGHT_WRIST].x, landmarks[mp_pose.PoseLandmark.RIGHT_WRIST].y],
                "left_hip": [landmarks[mp_pose.PoseLandmark.LEFT_HIP].x, landmarks[mp_pose.PoseLandmark.LEFT_HIP].y],
                "right_hip": [landmarks[mp_pose.PoseLandmark.RIGHT_HIP].x, landmarks[mp_pose.PoseLandmark.RIGHT_HIP].y],
                "left_knee": [landmarks[mp_pose.PoseLandmark.LEFT_KNEE].x, landmarks[mp_pose.PoseLandmark.LEFT_KNEE].y],
                "right_knee": [landmarks[mp_pose.PoseLandmark.RIGHT_KNEE].x, landmarks[mp_pose.PoseLandmark.RIGHT_KNEE].y],
                "left_ankle": [landmarks[mp_pose.PoseLandmark.LEFT_ANKLE].x, landmarks[mp_pose.PoseLandmark.LEFT_ANKLE].y],
                "right_ankle": [landmarks[mp_pose.PoseLandmark.RIGHT_ANKLE].x, landmarks[mp_pose.PoseLandmark.RIGHT_ANKLE].y],
            }
            pose_sequence.append(keypoints)
    frame_idx += 1

cap.release()
pose.close()
```

## 动作切换检测

```python
def pose_distance(p1, p2):
    keys = ["left_shoulder", "right_shoulder", "left_elbow", "right_elbow",
            "left_wrist", "right_wrist", "left_hip", "right_hip",
            "left_knee", "right_knee", "left_ankle", "right_ankle"]
    dist = sum((p1[k][0]-p2[k][0])**2 + (p1[k][1]-p2[k][1])**2 for k in keys)
    return np.sqrt(dist)

change_points = []
for i in range(1, len(pose_sequence)):
    dist = pose_distance(pose_sequence[i-1], pose_sequence[i])
    if dist > 0.05:  # 姿态变化阈值
        change_points.append({"frame": pose_sequence[i]["frame"], "time": pose_sequence[i]["time"]})

# 合并 30 秒内的多次检测
merged = []
for cp in change_points:
    if not merged or cp["time"] - merged[-1]["time"] > 30:
        merged.append(cp)
```

## 基于姿态角度的动作分类

```python
def calculate_angle(p1, p2, p3):
    v1 = np.array([p1[0]-p2[0], p1[1]-p2[1]])
    v2 = np.array([p3[0]-p2[0], p3[1]-p2[1]])
    cos_angle = np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))
    return np.degrees(np.arccos(np.clip(cos_angle, -1, 1)))

def classify_exercise_by_pose(pose):
    ls, rs = pose["left_shoulder"], pose["right_shoulder"]
    le, re = pose["left_elbow"], pose["right_elbow"]
    lw, rw = pose["left_wrist"], pose["right_wrist"]
    lh, rh = pose["left_hip"], pose["right_hip"]
    lk, rk = pose["left_knee"], pose["right_knee"]
    la, ra = pose["left_ankle"], pose["right_ankle"]
    
    left_elbow_angle = calculate_angle(ls, le, lw)
    left_knee_angle = calculate_angle(lh, lk, la)
    
    if lw[1] < ls[1] and rw[1] < rs[1]:
        return "推举" if left_elbow_angle < 90 else "高位下拉"
    elif lw[1] > ls[1] and le[1] > ls[1]:
        return "划船类"
    elif left_knee_angle < 150:
        return "深蹲" if lh[1] < lk[1] else "硬拉"
    elif ls[1] > lh[1]:
        return "俯身划船"
    else:
        return "未知动作"
```

## MediaPipe vs Whisper 使用策略

| 场景 | 首选 | 说明 |
|------|------|------|
| 教练讲解详细 | Whisper | 能识别动作名称和评价 |
| 纯演示无讲解 | MediaPipe | 通过姿态变化检测切换点 |
| 两者结合 | Whisper 命名 + MediaPipe 验证 | 最高准确率 |
