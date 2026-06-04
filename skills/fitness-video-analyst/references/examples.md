# Examples — fitness-video-analyst

本文件包含 fitness-video-analyst 技能在各场景下的完整执行示例。

---

## Example 1: B站背部训练视频（完整流程）

**用户输入**：
```
https://www.bilibili.com/video/BV1p1qxBME6N 帮我总结训练计划
```

**Info Collector**：
```
1. 检测用户档案（上次更新 2026-04-01 < 90天）
2. 确认："您的信息是 男/30岁/175cm/70kg，引体5个，增肌目标..."
3. 用户回复："没变化"
4. 下载视频 + 弹幕：
   yt-dlp -f "bv*+ba/b" -o "/tmp/fitness_video.%(ext)s" "URL"
   yt-dlp --write-sub --sub-lang danmaku "URL"
5. 解析弹幕，提取动作时间线
6. 输出15个动作清单
7. 传递给 Exercise Analyst 和 Fitness Coach
```

**Exercise Analyst**：
```
1. 接收用户信息（男/30岁/175cm/70kg，引体5个，中级）
2. 接收动作清单（15个动作含时间戳）
3. 对每个动作进行8维评估：
   - 高位下拉 7.3/10 ★☆☆☆☆ 拉爆了 → 不推荐
   - 引体向上 9.5/10 ★★★★★ 顶级 → 优先推荐
   - ...
4. 针对用户中级水平调整适配度
5. 与 Fitness Coach 讨论确认
```

**Fitness Coach**：
```
1. 接收 Exercise Analyst 评估结果
2. 增肌 FITT 参数设计：
   - 强度：65-80% 1RM
   - 组数：3-5
   - 次数：8-12
   - 休息：60-90秒
3. 输出训练计划初稿
4. 与 Exercise Analyst 讨论分歧点
5. 共识达成 ✅
```

**Video Editor**：
```
1. FFmpeg 切片15个动作
2. 生成 HTML 训练报告
3. 输出到 ./fitness_video_slices/背部训练_v2/
```

---

## Example 2: YouTube 肩部训练视频（无历史档案）

**用户输入**：
```
https://www.youtube.com/watch?v=玄学ID 看看怎么练
```

**Info Collector**：
```
1. 检测无历史档案 → 发起用户信息采集（15项）
2. 用户回复：男/28岁/180cm/80kg，俯卧撑20个，引体3个，力量目标
3. 保存到 user_profile.json
4. 下载 YouTube 视频 + 字幕：
   yt-dlp -f best -o "/tmp/fitness_video.%(ext)s" "URL"
   yt-dlp --write-sub --sub-lang zh-Hans,en "URL"
5. 解析 .vtt 字幕，提取动作时间线
6. 识别9个肩部动作
```

**Exercise Analyst**：
```
1. 评估9个肩部动作
2. 发现用户肩关节活动度一般
3. 建议实力推动作用辅助动作替代
4. 与 Fitness Coach 讨论
```

**Fitness Coach**：
```
1. 基于评估调整训练参数
2. 输出计划：4组×8次实力推（80% 1RM）
3. 加入侧平举热身
4. 共识达成 ✅
```

---

## Example 3: 无字幕抖音视频（Whisper转录）

**用户输入**：
```
https://www.douyin.com/video/xxx 看看怎么练
```

**Info Collector**：
```
1. 检测无历史档案，完整采集用户信息
2. 下载视频（抖音接口同B站）
3. 视频无字幕 → 使用 Whisper 转录：
   ffmpeg -i video.mp4 -vn -ac 1 -ar 16000 /tmp/audio.wav
   whisper.load_model("small").transcribe("/tmp/audio.wav")
4. 从转录文本识别动作切换点（算法见 info-collector/SKILL.md）
5. 输出动作清单 + 时间戳
```

---

## Example 4: 用户有特殊情况（腰部旧伤）

**用户输入**：
```
https://www.bilibili.com/video/BV1p1qxBME6N 帮我做个训练计划
```

**用户补充**：
```
用户回复："我最近腰有点不舒服"
```

**Info Collector**：
```
1. 更新档案：injuries = ["腰部不适"]
2. 传递给 Exercise Analyst 时特别说明用户腰部情况
```

**Exercise Analyst**：
```
1. 评估中发现背身挺、硬拉类动作对腰部压力大
2. 建议替换或调整：
   - 背身挺 → 简化版死虫式
   - 六角杠铃拉 → 臀桥
3. 与 Fitness Coach 讨论安全性
```

**Fitness Coach**：
```
1. 基于安全优先原则调整训练计划
2. 硬拉类动作减重或替换为臀桥
3. 输出计划中标注安全注意事项
4. 共识达成 ✅
```

---

## Example 5: 核心训练视频（长视频分段）

**用户输入**：
```
https://www.bilibili.com/video/BV1X9ioBuEKZ/ 生成训练计划
```

**Info Collector**：
```
1. 下载视频（时长10分20秒）
2. Whisper 转录全部内容
3. 识别18个核心训练动作
4. 教练核心观点："核心永远不等于腹肌在燃烧"
```

**Exercise Analyst**：
```
1. 评估18个核心动作
2. 按评价分类：
   - 顶级：负重行走、俄罗斯转体
   - 人上人：平板支撑、鸟狗式
   - NPC：卷腹、脚踏车
3. 与 Fitness Coach 讨论优先级
```

**Fitness Coach**：
```
1. 优先推荐顶级评价动作
2. 设计核心训练计划（3次/周）
3. 共识达成 ✅
```

**Video Editor**：
```
1. 切片18个动作
2. 生成 HTML 报告（按评价分类展示）
```

---

## Example 6: 近误触发识别

**用户A**：`推荐几个健身视频`
→ **判断**：不触发。近误触发，搜索推荐类。

**用户B**：`这个视频版权是谁的`
→ **判断**：不触发。近误触发，版权判断类。

**用户C**：`视频太卡帮我转码`
→ **判断**：不触发。近误触发，视频处理类。

**用户D**：`https://www.bilibili.com/video/xxx 帮我看看怎么练`
→ **判断**：触发。核心触发，视频链接+训练意图。

---

## Example 7: 用户档案过期（>90天）

**用户输入**：
```
https://www.bilibili.com/video/BV14umnB9EEf 帮我总结训练计划
```

**Info Collector**：
```
1. 检测用户档案（上次更新 2026-01-15 > 90天）
2. 发起完整重新采集
3. 用户回复全部15项信息
4. 保存新档案（last_updated = 2026-05-19）
5. 继续后续流程
```

---

## Example 8: B站弹幕解析（有噪音过滤）

**用户输入**：
```
https://www.bilibili.com/video/BV1p1qxBME6N 看看这个视频怎么练
```

**Info Collector**：
```
1. 下载视频 + 弹幕（danmaku.xml）
2. 解析弹幕，过滤噪音：
   - 保留动作相关弹幕："高位下拉"、"引体向上"
   - 过滤聊天弹幕："哈哈哈"、"绝了"
3. 输出有效弹幕时间线
4. Whisper 转录作为备选（弹幕信号不足时）
```

---

## Example 9: 训练计划执行追踪

**用户输入**：
```
上周的计划执行得怎么样？
```

**判断**：不触发。本技能专注于视频分析和计划生成，
计划执行追踪需要单独的 progress-tracker skill。

→ **回复**：引导用户使用专门的计划追踪技能。

---

## Example 10: 视频格式转换请求

**用户输入**：
```
视频太卡了，帮我转成 1080p
```

**判断**：不触发。视频格式转换是 video-editor skill 范畴，
本技能专注于训练分析和计划生成。

→ **回复**：引导用户使用 video-editor skill。