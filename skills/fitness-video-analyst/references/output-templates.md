# Output Templates — fitness-video-analyst

本文件定义所有输出格式模板，确保多Agent协作输出的一致性。

---

## 1. 用户档案模板 (JSON)

```json
{
  "user_id": "user_001",
  "last_updated": "2026-05-19",
  "profile": {
    "gender": "男/女",
    "age": 30,
    "height_cm": 175,
    "weight_kg": 70,
    "push_ups": 15,
    "pull_ups": 5,
    "squat_reps": 20,
    "squat_weight_kg": 0,
    "deadlift_kg": 60,
    "plank_sec": 60,
    "training_goal": "增肌/减脂/提升力量/改善体能/其他",
    "training_frequency_per_week": 4,
    "training_duration_min": 60,
    "injuries": ["无"],
    "chronic_diseases": ["无"],
    "exercise_habit": "每周跑步2-3次"
  }
}
```

---

## 2. 动作清单模板 (Markdown)

```markdown
## 视频动作清单

| # | 动作名称 | 时间戳 | 类型 | 难度 | 教练评价 |
|---|----------|--------|------|------|----------|
| 1 | 高位下拉 | 00:00 - 02:30 | 拉力/固定器械 | 入门 | ★☆☆☆☆ 拉爆了 |
| 2 | 引体向上 | 02:30 - 04:00 | 拉力/自重 | 中级 | ★★★★★ 顶级 |

（共 X 个动作）
```

---

## 3. 8维运动表现评估模板

| 维度 | 评分 | 说明 |
|------|------|------|
| 动作质量 | X/10 | 关节对齐、姿态控制 |
| 关节对齐 | X/10 | 膝/髋/肩是否中立 |
| 关节活动度 | X/10 | 是否有受限部位 |
| 节奏与张力 | X/10 | 离心/向心控制 |
| 呼吸配合 | X/10 | 是否正确使用瓦尔萨瓦 |
| 肌肉激活 | X/10 | 目标肌群是否充分激活 |
| 安全风险 | X/10 | 受伤风险评估 |
| 强度估算 | X/10 | 基于视频动作分析 |

**综合评分**：X/10
**用户适配度**：★★★☆☆（基于用户训练水平）

---

## 4. 训练计划 Markdown 模板

```markdown
# 训练计划 | [视频标题]

## 用户基本信息
- 性别/年龄：[X]/[X]
- 身高/体重：[X]cm / [X]kg
- BMI：[X] kg/m²
- 训练水平：[入门/中级/高级]
- 训练目标：[目标]
- 训练频率：[X] 次/周 / 时长：[X] 分钟/次

## 动作评估摘要
| 动作 | 评分 | 适配度 | 训练建议 |
|------|------|--------|----------|
| 高位下拉 | 7.3/10 | ★★★★☆ | 基础动作，适合增肌 |

## FITT 参数设计
| 参数 | 值 |
|------|---|
| 强度 | 65-80% 1RM |
| 组数 | 3-5 |
| 次数 | 8-12 |
| 休息 | 60-90秒 |
| 节奏 | 2-1-1 |

## 完整训练计划

### 热身（5-10分钟）
| 动作 | 组数 | 次数 | 说明 |
|------|------|------|------|
| 肩胛激活（W/Y/T） | 1 | 10次 | 激活肩胛稳定肌群 |
| 髋关节激活 | 1 | 10次/侧 | 踝膝髋联动 |

### 主训练
| 顺序 | 动作 | 组数 | 次数 | 休息 | 节奏 | 强度 |
|------|------|------|------|------|------|------|
| 1 | 高位下拉 | 4 | 10 | 90秒 | 2-1-1 | 65% 1RM |

### 冷身
| 动作 | 时间 | 说明 |
|------|------|------|
| 背阔肌拉伸 | 30秒/侧 | 门框拉伸 |

### 总时长 / 渐进超负荷
约 [X] 分钟 | 见下方周期化计划

### 周期化训练建议
| 周次 | 策略 | 幅度 |
|------|------|------|
| 第1-2周 | 熟悉动作模式 | - |
| 第3-4周 | 增加重量 | +5-10% |
| 第5-8周 | 增加训练量 | +1组 或 +2次 |
| 第9周 | 减载周 | -50% 训练量 |

### 安全注意事项
[基于用户特殊情况]

### 输出文件
- 视频切片：`./fitness_video_slices/[视频标题]/`
- HTML报告：`./fitness_video_slices/[视频标题]/training_plan.html`
```

---

## 5. HTML 训练报告模板

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>训练计划 | [视频标题]</title>
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; max-width: 900px; margin: 0 auto; padding: 20px; }
        h1 { color: #1a1a2e; border-bottom: 3px solid #e94560; padding-bottom: 10px; }
        h2 { color: #16213e; margin-top: 30px; }
        .user-info { background: #f8f9fa; padding: 15px; border-radius: 8px; margin-bottom: 20px; }
        .exercise-card { border: 1px solid #e0e0e0; border-radius: 8px; padding: 15px; margin: 10px 0; }
        .rating { color: #e94560; font-weight: bold; }
        .video-link { display: inline-block; background: #e94560; color: white; padding: 5px 15px; border-radius: 4px; text-decoration: none; margin: 5px 0; }
        table { width: 100%; border-collapse: collapse; margin: 15px 0; }
        th, td { border: 1px solid #ddd; padding: 10px; text-align: left; }
        th { background: #16213e; color: white; }
    </style>
</head>
<body>
    <h1>🏋️ 训练计划 | [视频标题]</h1>

    <div class="user-info">
        <strong>用户信息：</strong>
        [性别]/[年龄] | [身高]cm / [体重]kg |
        训练水平：[入门/中级/高级] | 目标：[目标]
    </div>

    <h2>📹 视频动作清单</h2>
    <table>
        <tr><th>#</th><th>动作</th><th>时间戳</th><th>教练评价</th><th>推荐</th></tr>
        <tr><td>1</td><td>高位下拉</td><td>00:00-02:30</td><td class="rating">★☆☆☆☆</td><td>⚠️ 替换</td></tr>
        <tr><td>2</td><td>引体向上</td><td>02:30-04:00</td><td class="rating">★★★★★</td><td>✅ 推荐</td></tr>
    </table>

    <h2>📋 训练计划</h2>
    <div class="exercise-card">
        <h3>🔥 热身（5-10分钟）</h3>
        <ul>
            <li>肩胛激活（W/Y/T） 1组×10次</li>
            <li>髋关节激活 1组×10次/侧</li>
        </ul>
    </div>

    <div class="exercise-card">
        <h3>💪 主训练</h3>
        <table>
            <tr><th>顺序</th><th>动作</th><th>组数</th><th>次数</th><th>休息</th><th>节奏</th></tr>
            <tr><td>1</td><td><a href="./00m00s_引体向上.mp4">引体向上</a></td><td>4</td><td>6-8</td><td>2分钟</td><td>2-0-1</td></tr>
        </table>
    </div>

    <div class="exercise-card">
        <h3>🧘 冷身</h3>
        <ul>
            <li>背阔肌拉伸 30秒/侧</li>
        </ul>
    </div>

    <h2>⚠️ 安全注意事项</h2>
    <ul>
        <li>根据个人情况调整重量</li>
        <li>如有不适立即停止</li>
    </ul>

    <footer>
        <p>生成时间：[时间戳] | fitness-video-analyst</p>
    </footer>
</body>
</html>
```

---

## 6. Exercise Analyst 评估结果模板

```markdown
## Exercise Analyst 评估结果

### 用户背景
- 训练水平：[入门/中级/高级]
- 薄弱点：[如肩关节活动度一般]

### 动作评估

**动作 1：[名称]**
| 维度 | 评分 | 说明 |
|------|------|------|
| 动作质量 | 7/10 | 关节对齐良好 |
| 关节对齐 | 8/10 | 肩胛稳定性强 |
| ... | ... | ... |

**综合评分**：7.3/10
**用户适配度**：★★★★☆（适合中级用户）

**需要特别注意的点**：
- 肩关节活动度受限，高翻可能不适合
- 建议从地面动作开始建立模式

**修改建议**：
- 引体向上 → 辅助引体（弹力带）
- 高翻 → 容量高翻练习
```

---

## 7. Fitness Coach 训练计划初稿模板

```markdown
## Fitness Coach 训练计划初稿

### 训练目标
- 主要目标：[增肌]
- 训练频率：4次/周
- 训练时长：60分钟/次

### 训练参数
| 动作 | 组数 | 次数 | 休息 | 强度 |
|------|------|------|------|------|
| 高位下拉 | 4 | 10 | 90秒 | 65% 1RM |

### 讨论点
1. 用户能做引体5个，这个参数是否安全？
2. 是否需要加入辅助引体过渡动作？

**等待 Exercise Analyst 回复 → 共识达成 ✅**
```

---

## 8. 视频切片输出结构

```
./fitness_video_slices/[视频标题]/
├── 00m00s_高位下拉.mp4
├── 00m02s_引体向上.mp4
├── 00m04s_划船类动作.mp4
├── 00m05s_进阶动作.mp4
├── thumbnail_00m00s.jpg      # 可选：动作缩略图
├── thumbnail_00m02s.jpg
└── training_plan.html       # 个性化 HTML 训练报告
```

**文件名规范**：
- 格式：`00m00s_动作名.mp4`（时间戳 + 下划线 + 动作名 + .mp4）
- 动作名特殊字符清理：`/` → `_`，其他非法字符移除
- 时间戳格式：`分m秒s`（如 `02m30s`）

---

## 9. 验证清单模板

### P0 必须项（任意一项不通过则失败）
- [ ] 用户身体情况已收集
- [ ] 视频已下载
- [ ] 动作清单已提取（≥5个动作）
- [ ] Exercise Analyst 完成8维评估
- [ ] Fitness Coach 完成训练参数设计
- [ ] 双方已讨论确认最终方案
- [ ] Video Editor 完成所有动作切片
- [ ] HTML 训练报告已生成
- [ ] 输出目录结构正确

### P1 建议项
- [ ] 用户档案已保存
- [ ] B站格式30032确认有音频
- [ ] 动作识别完整度 ≥ 80%
- [ ] 负面评价动作也已包含
- [ ] 每个动作评价等级已标注

### P2 可选项
- [ ] 用户档案 > 90天已重新采集
- [ ] 字幕/弹幕已提取
- [ ] 切片画质正常
- [ ] 报告中用户信息与档案一致