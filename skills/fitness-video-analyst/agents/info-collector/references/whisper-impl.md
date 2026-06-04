# Whisper 转录实现

无字幕视频时使用 Whisper 进行音频转录。

## 前置条件

B站需要合并音视频（格式 30032 无音频轨道）：
```bash
yt-dlp -f "bv*+ba/b" -o "/tmp/fitness_video_full.%(ext)s" "URL"
```

## 音频提取

```bash
ffmpeg -i /tmp/fitness_video_full.mp4 -vn -ac 1 -ar 16000 /tmp/audio.wav
```
参数说明：`-ac 1`（单声道）、`-ar 16000`（16kHz）是 Whisper 训练数据格式。

## Whisper 转录

```python
import whisper
model = whisper.load_model("small", device="cpu")
result = model.transcribe("/tmp/audio.wav", language="zh", verbose=True)
import json
with open("/tmp/whisper_out/transcription.json", "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
```

## 从转录文本识别动作切换点

```python
import json, re
import defusedxml.ElementTree as ET  # 安全 XML 解析，防 XXE 攻击

with open("/tmp/whisper_out/transcription.json", "r", encoding="utf-8") as f:
    data = json.load(f)

segments = data.get("segments", [])

# 动作识别关键模式:
# 1. "接下来" + 动作名 -> 新动作开始
# 2. "下一个动作" -> 新动作开始
# 3. 评价词（拉爆了/顶级/人上人/MV3）→ 某动作有评分

# 动作关键词表
all_exercise_patterns = [
    (r"高位下拉", "高位下拉"),
    (r"直臂[下压|想压]", "直臂下压"),
    (r"引体向上", "引体向上"),
    (r"一体向上", "引体向上"),  # Whisper 错别字
    (r"单臂.{0,5}划船", "单臂哑铃划船"),
    (r"杠铃划船", "杠铃划船"),
    (r"剃眼滑船", "杠铃划船"),  # Whisper 错别字
    (r"哑铃划船", "哑铃划船"),
    (r"海棒滑船", "哑铃划船"),  # Whisper 错别字
    (r"澳式引体", "仰卧自重划船(澳式引体)"),
    (r"背身斩", "背身挺"),     # Whisper 错别字
    (r"背身挺", "背身挺"),
    (r"六角杠铃拉", "六角杠铃拉"),
    (r"相扑拉", "相扑拉"),
    (r"传统引拉", "传统引拉"),
    (r"高翻", "举重式拉(高翻)"),
]

# 评分关键词（已弃用——仅用于辅助动作切分定位，不用于最终评级判定）
# 最终评级由 LLM 读完整段语义判定，不依赖此表
rating_patterns = {
    "拉爆了": 1, "拉爆": 1,
    "MV3": 2, "勉强": 2,
    "方茫茫": 3, "中等": 3,
    "人上人": 4, "不错": 4,
    "顶级": 5, "必杀": 5, "大力丸": 5,
}

# 遍历 segments 识别"接下来"+动作名模式
action_timeline = []
for i, seg in enumerate(segments):
    text = seg.get("text", "").strip()
    start = seg.get("start", 0)
    
    if "接下来" in text or "下一个动作" in text:
        for j in range(i, min(i+3, len(segments))):
            check_text = segments[j].get("text", "")
            for pattern, name in all_exercise_patterns:
                if re.search(pattern, check_text):
                    action_timeline.append({"name": name, "start": segments[j].get("start", 0)})
                    break

# 去重并按时间排序
seen = set()
unique_actions = []
for a in action_timeline:
    if a["name"] not in seen:
        seen.add(a["name"])
        unique_actions.append(a)

# 计算起止时间
exercises = []
for i, action in enumerate(unique_actions):
    end = unique_actions[i+1]["start"] if i+1 < len(unique_actions) else segments[-1]["end"]
    exercises.append({"name": action["name"], "start": action["start"], "end": end})
```

## Whisper 错别字纠正词典

| Whisper 输出 | 正确名称 |
|-------------|----------|
| 一体向上 | 引体向上 |
| 剃眼滑船 | 杠铃划船 |
| 海棒滑船 | 哑铃划船 |
| 海报表船 | 哑铃划船 |
| 背身斩 | 背身挺 |
| 钢链滑船 | 钢缆划船 |
| 六角钢引拉 | 六角杠铃拉 |
| 相不影拉 | 相扑拉 |
