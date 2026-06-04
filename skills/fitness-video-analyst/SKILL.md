---
name: fitness-video-analyst
description: |
  当用户提供健身视频链接（YouTube/B站/抖音/小红书/快手）并要求分析动作、拆解训练、
  生成计划、评估是否适合自己时触发。也在用户仅描述身体情况（如"175/70 引体5个 想增肌"）
  要求出训练计划时触发。涵盖：动作评估（form check）、发力分析、训练参数设计。
  不处理：视频推荐搜索、版权查询、视频转码压缩、训练计划执行追踪。
when_to_use: |
  - "帮我看看怎么练"、"拆解动作"、"生成训练计划"、"这视频能跟着练吗"
  - "这个动作标准吗"、"动作对不对"、"发力感在哪"、"适合新手吗"
  - "给我安排训练"、"175/70 增肌 给个计划"
  - 用户发送健身视频链接 + 任何分析/评估/跟练相关意图
  - 用户发送动作视频/GIF 并问"这样做对吗"（form check 场景）
  - 用户说"看了个视频想练但不确定适不适合我"
  - 用户提供本地视频文件路径要求分析
  - 不触发：推荐视频、视频编辑、执行追踪、营养计划、论文分析
---

# Fitness Video Analyst

多 Agent 协作的健身视频分析与训练计划生成系统。主流程在本文件，细节散落在 `references/`
和 `agents/<role>/SKILL.md`。

## 何时触发

- 用户提供健身视频链接 + 任意分析意图（"怎么练 / 拆解 / 跟练 / 强度多少 / 适合新手吗"）
- 用户描述自身情况要求出训练计划（"175/70 增肌 给个计划"）
- 用户问动作要领、发力感、动作是否标准（form check）

## 不触发

| 场景 | 路由到 |
|------|--------|
| 推荐健身视频 | 搜索类 skill |
| 视频版权/作者 | 不归本 skill |
| 视频转码、压缩、加速 | video-editor skill |
| 文章/论文分析 | 通用阅读 skill |
| 训练计划执行追踪 | progress-tracker skill |

---

## Agent 架构

```
用户：视频链接 + 意图
        ↓
┌──────────────────────┐
│ Orchestrator（本文件） │  调度
└──────────────────────┘
        ↓
┌──────────────────────┐
│ Info Collector 📹     │  收集用户档案 + 提取动作清单
└──────────────────────┘
        ↓
┌──────────────────────┐  ┌──────────────────────┐
│ Exercise Analyst 🔬  │ ⇄│ Fitness Coach 🏋️     │  讨论达成共识
│ 8 维评估 + 论文依据   │  │ FITT 参数 + 计划制定 │
└──────────────────────┘  └──────────────────────┘
        ↓
┌──────────────────────┐
│ Video Editor ✂️       │  FFmpeg 切片 + HTML 报告
└──────────────────────┘
        ↓
用户：./fitness_video_slices/<视频标题>/
       ├─ 00m00s_动作名.mp4 × N
       └─ training_plan.html
```

各 Agent 的职责细则见各自 `agents/<role>/SKILL.md`。

---

## 工作流四阶段

### 阶段 1：收集用户档案

Info Collector 主动询问：性别/年龄/身高/体重、五大基础动作成绩（俯卧撑/引体/深蹲/硬拉/平板）、
训练目标（增肌/减脂/力量/体能）、频率与时长、伤病与慢性病。

档案存 `agents/info-collector/user_profile.json`。距离上次 > 90 天强制重采，≤ 90 天确认"有变化吗"。

### 阶段 2：视频下载 + 动作提取（并行）

```bash
# 下载视频（必须合并音视频流，否则 B 站 30032 无音频）
yt-dlp -f "bv*+ba/b" -o "/tmp/fitness_video.%(ext)s" "$URL"

# 提取字幕或弹幕（B 站非会员只有弹幕）
yt-dlp --write-sub --sub-lang zh-Hans,en "$URL"          # YouTube
yt-dlp --write-sub --sub-lang danmaku "$URL"             # B 站
```

无字幕/弹幕时回退 Whisper：

```bash
ffmpeg -i video.mp4 -vn -ac 1 -ar 16000 /tmp/audio.wav
whisper /tmp/audio.wav --model small
```

多模态融合策略见 `references/multimodal.md`。

**下载失败降级**：

| 失败原因 | 降级策略 |
|---------|---------|
| 视频私有/已删除 | 提示用户提供本地文件到 /tmp/ |
| 地域限制 | 提示用户换源或手动下载 |
| yt-dlp 不支持该平台 | 用户手动下载后继续流程 |
| 无法提取字幕/弹幕 | 直接进入 Whisper 转录 |

### 阶段 3：双 Agent 讨论达成共识

Info Collector 把【用户档案 + 动作清单】同时传给两个 Agent：

- **Exercise Analyst** 输出 8 维评估与适配度分析（动作质量 / 关节对齐 / 关节活动度 / 节奏张力 /
  呼吸 / 肌肉激活 / 安全风险 / 强度估算，每项 0-10 分）
- **Fitness Coach** 基于评估制定 FITT 参数初稿（强度 / 组数 / 次数 / 休息 / 节奏）

**共识协议**：
- 最多 2 轮讨论。2 轮后仍有分歧 → 安全性优先（Exercise Analyst 否决权）
- Exercise Analyst 评分 < 4 的动作自动触发替代流程，Fitness Coach 必须给替代方案
- 共识标志：双方各确认 "✅ 共识达成" 后 Orchestrator 才进入阶段 4
- 这是 P0 约束——两个 Agent 各执一词会让用户拿到矛盾建议

### 阶段 4：Video Editor 输出

接收最终时间线 + 训练计划 → FFmpeg 切片每个动作 → 生成 HTML 报告 → 输出到
`./fitness_video_slices/<视频标题>/`。

输出模板见 `references/output-templates.md`。

---

## 输出结构

```
./fitness_video_slices/<视频标题>/
├── 00m00s_高位下拉.mp4
├── 02m30s_引体向上.mp4
├── ...
└── training_plan.html        # 包含动作清单、用户档案、训练计划、安全注意事项
```

HTML 报告引用切片用相对路径 `./00m00s_动作名.mp4`，分享时才不会失效。

---

## 一个最小示例

```
用户：https://www.bilibili.com/video/BV1p1qxBME6N 帮我总结训练计划

Info Collector：
  - 检测档案 < 90 天，确认无变化（男/30/175/70，引体 5，增肌目标）
  - 下载视频 + 弹幕，解析 15 个动作时间线
Exercise Analyst：
  - 对 15 个动作 8 维评估
  - 用户中级，引体 5 个 → 高位下拉可换引体
Fitness Coach：
  - 增肌 FITT：65–80% 1RM × 3-5 组 × 8-12 次，休息 60–90s
  - 与 Analyst 讨论确认安全性 → 共识 ✅
Video Editor：
  - 切 15 个 mp4 + training_plan.html
  - 输出到 ./fitness_video_slices/背部训练_v2/
```

更多示例（YouTube 肩训、抖音 Whisper、腰伤特殊处理、长视频分段、近误识别）见
`references/examples.md`。

---

## 边界场景处理

| 场景 | 处理策略 |
|------|---------|
| 长视频 (>30分钟) | 按章节分段处理，每段独立走完整流程 |
| 多人示范 | 以主讲/教练动作为准，跟练者动作忽略 |
| 本地视频文件 | 跳过下载，直接进入动作提取阶段 |
| 纯英文视频 | 正常处理，输出统一中文 |
| 动作有多种变体 | 每个变体独立评估（宽距/窄距/正握/反握） |
| 用户中途改目标 | 更新档案 → 重新执行阶段 3-4 |
| 视频含非训练内容 | 识别并跳过广告/闲聊段落 |

---

## 易错点速查

主文件只点最致命的三条，详见 `references/gotchas.md`（共 18 条 P0/P1/P2 分级）：

1. **B 站 480P (格式 30032) 是 video-only**，没有音频。必须 `bv*+ba/b` 合并。
2. **Whisper 要预处理音频**：`ffmpeg -ac 1 -ar 16000`，不接受视频文件。
3. **用户档案 > 90 天必须重采**，否则推荐与实际错位。

---

## 依赖

| 工具 | 安装 | 用途 |
|------|------|------|
| ffmpeg | `brew install ffmpeg` | 切片、音频提取 |
| yt-dlp | `pip3 install yt-dlp` | 视频下载、字幕提取 |
| whisper | `pip3 install openai-whisper` | 无字幕视频转录 |
| mediapipe | `pip3 install mediapipe` | 姿态检测兜底 |
| opencv-python | `pip3 install opencv-python` | 视频帧处理 |

---

## 限制

- B 站非会员最高 480P，1080P/720P 需大会员
- Whisper small 模型 10 分钟视频 ~3-5 分钟（CPU），medium 更慢但精度高
- 不处理视频压缩/转码（用 video-editor）、不做营养计划、不替代专业教练
- 不支持直播流，仅点播视频

---

## 文件索引

| 文件 | 内容 |
|------|------|
| `references/multimodal.md` | 多模态识别融合策略、MediaPipe 关键点 |
| `references/output-templates.md` | 用户档案 / 动作清单 / 8 维评估 / 训练计划 / HTML 报告模板 |
| `references/gotchas.md` | 18 条 P0/P1/P2 分级易错点 + 调试 checklist |
| `references/validation.md` | 七阶段验证清单 + 决策表 |
| `references/examples.md` | 10 个端到端示例 |
| `agents/info-collector/SKILL.md` | 用户档案采集 + 动作时间线提取 |
| `agents/info-collector/references/whisper-impl.md` | Whisper 转录实现 + 错别字纠正词典 |
| `agents/info-collector/references/mediapipe-impl.md` | MediaPipe Pose 视觉识别实现 |
| `agents/exercise-analyst/SKILL.md` | 8 维评估方法 + 论文知识库 |
| `agents/exercise-analyst/knowledge/actions/` | 已验证的动作分析档案（含 DOI） |
| `agents/fitness-coach/SKILL.md` | FITT 参数 + 周期化设计 + 计划制定 |
| `agents/video-editor/SKILL.md` | FFmpeg 切片 + HTML 报告生成 |
| `scripts/auto_update.py` | Exercise Analyst 知识库每周自动更新 |
| `scripts/generate_html_report.py` | HTML 报告生成 |
| `scripts/validate-skill.sh` | skill 结构自检 |
