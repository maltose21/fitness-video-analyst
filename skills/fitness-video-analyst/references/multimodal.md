# Multimodal Action Recognition — fitness-video-analyst

视频动作识别的多模态架构与实现细节。主流程见 `SKILL.md`。

---

## 三种输入模态对比

| 输入模态 | 技术方案 | 优势 | 劣势 |
|---------|---------|------|------|
| 音频 | Whisper 转录 | 教练讲解清晰、动作名称准确 | 静音视频失效 |
| 视觉 | MediaPipe Pose | 不依赖音频、识别动作形式 | 依赖人体可见、镜头切换敏感 |
| 字幕/弹幕 | 时间戳解析 | 速度快、时间戳精确 | B站需大会员或弹幕兜底 |

实际使用时三种来源可融合，互相校验。

---

## 识别流程

```
视频输入
    │
    ├─ 音频流 ──→ Whisper 转录 ──→ 动作名称 + 时间戳
    │
    ├─ 视频帧 ──→ MediaPipe Pose ─→ 姿态变化 → 动作切换点
    │
    └─ 字幕/弹幕 → 时间戳解析 ──→ 动作边界
              ↓
        融合三个来源
              ↓
   统一动作时间线（名称 + 起止 + 视觉验证）
```

**优先级**：字幕/弹幕 > Whisper > MediaPipe（精度从高到低，但覆盖率反向）。

---

## MediaPipe Pose 关键点

BlazePose 提供 **33 个关键点**：

| 部位 | 关键点 |
|------|--------|
| 头部 | nose, left_eye, right_eye, left_ear, right_ear |
| 躯干 | left_shoulder, right_shoulder, left_hip, right_hip |
| 手臂 | left_elbow, right_elbow, left_wrist, right_wrist |
| 腿部 | left_knee, right_knee, left_ankle, right_ankle |

---

## 基于姿态角度的动作分类规则

```python
# 简化判断逻辑（实际需结合时序与置信度）
if wrist_y < shoulder_y and elbow_angle < 90:
    return "推举类"
elif wrist_y > hip_y and elbow_angle > 150:
    return "下拉类"
elif knee_angle < 150:
    return "蹲类"
elif shoulder_y > hip_y:
    return "俯身类"
```

完整分类器见 `agents/info-collector/SKILL.md` 的姿态分析章节。

---

## 融合策略

1. **有字幕/弹幕** → 以时间戳为骨架，Whisper 校验动作名称
2. **无字幕但有讲解** → Whisper 主导，MediaPipe 验证姿态切换
3. **无字幕无讲解（纯演示）** → MediaPipe 主导，按姿态聚类切分动作段
4. **三者冲突时**：以**用户可见信息**优先（弹幕 > 音频转录 > 姿态推断）
