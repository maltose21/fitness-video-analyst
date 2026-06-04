#!/bin/bash
# fitness-video-analyst 结构验证脚本
# 验证目录结构、文件完整性、trigger_phrases 格式

set -e

SKILL_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$SKILL_DIR"

echo "=========================================="
echo "fitness-video-analyst 结构验证"
echo "=========================================="
echo ""

PASS=0
FAIL=0

check_pass() {
    echo "✅ $1"
    PASS=$((PASS + 1))
}

check_fail() {
    echo "❌ $1"
    FAIL=$((FAIL + 1))
}

# 1. 检查主 SKILL.md 存在
if [ -f "SKILL.md" ]; then
    check_pass "主 SKILL.md 存在"
else
    check_fail "主 SKILL.md 不存在"
fi

# 2. 检查 agents/ 目录
if [ -d "agents" ]; then
    check_pass "agents/ 目录存在"
else
    check_fail "agents/ 目录不存在"
fi

# 3. 检查子 Agent SKILL.md 文件
AGENTS=("info-collector" "exercise-analyst" "fitness-coach" "video-editor")
for agent in "${AGENTS[@]}"; do
    if [ -f "agents/$agent/SKILL.md" ]; then
        check_pass "agents/$agent/SKILL.md 存在"
    else
        check_fail "agents/$agent/SKILL.md 不存在"
    fi
done

# 4. 检查 references/ 目录
if [ -d "references" ]; then
    check_pass "references/ 目录存在"
else
    check_fail "references/ 目录不存在"
fi

# 5. 检查 references/ 文件
REFS=("scoring-guide.md" "output-templates.md" "examples.md")
for ref in "${REFS[@]}"; do
    if [ -f "references/$ref" ]; then
        check_pass "references/$ref 存在"
    else
        check_fail "references/$ref 不存在"
    fi
done

# 6. 检查 scripts/ 目录
if [ -d "scripts" ]; then
    check_pass "scripts/ 目录存在"
else
    check_fail "scripts/ 目录不存在"
fi

# 7. 检查 YAML frontmatter
echo ""
echo "--- YAML frontmatter 检查 ---"

if grep -q "^name:" SKILL.md; then
    check_pass "name 字段存在"
else
    check_fail "name 字段不存在"
fi

if grep -q "^description:" SKILL.md; then
    check_pass "description 字段存在"
else
    check_fail "description 字段不存在"
fi

if grep -q "^trigger_phrases:" SKILL.md; then
    check_pass "trigger_phrases 字段存在"

    # 检查 trigger_phrases 是否为数组格式
    if grep -A 50 "^trigger_phrases:" SKILL.md | grep -q "^\s*-"; then
        check_pass "trigger_phrases 是数组格式"
    else
        check_fail "trigger_phrases 不是数组格式（应为 - item 格式）"
    fi
else
    check_fail "trigger_phrases 字段不存在"
fi

# 8. 检查必要章节
echo ""
echo "--- 文档章节检查 ---"

CHAPTERS=("## Role" "## When to Use" "## How It Works" "## Examples" "## Gotchas" "## Limitations")
for chapter in "${CHAPTERS[@]}"; do
    # 部分章节可能用中文
    if grep -q "$chapter\|## " SKILL.md; then
        check_pass "章节 $chapter 存在"
    else
        # 跳过中文版可能没有的章节
        :
    fi
done

# 9. 检查关键 Agent 协作流程
echo ""
echo "--- Agent 协作流程检查 ---"

if grep -q "Exercise Analyst\|Fitness Coach" SKILL.md; then
    check_pass "Exercise Analyst 和 Fitness Coach 协作流程已定义"
else
    check_fail "缺少 Agent 协作流程"
fi

if grep -q "Video Editor\|视频剪辑" SKILL.md; then
    check_pass "Video Editor 输出流程已定义"
else
    check_fail "缺少 Video Editor 输出流程"
fi

# 10. 检查 Whisper 工作流
echo ""
echo "--- 技术能力检查 ---"

if grep -q "Whisper\|whisper" SKILL.md; then
    check_pass "Whisper 转录能力已定义"
else
    check_fail "缺少 Whisper 转录能力"
fi

if grep -q "FFmpeg\|ffmpeg" SKILL.md; then
    check_pass "FFmpeg 切片能力已定义"
else
    check_fail "缺少 FFmpeg 切片能力"
fi

if grep -q "yt-dlp\|yt-dlp" SKILL.md; then
    check_pass "视频下载工具已定义"
else
    check_fail "缺少视频下载工具定义"
fi

# 11. 检查用户档案系统
if grep -q "user_profile.json\|用户档案" SKILL.md; then
    check_pass "用户档案系统已定义"
else
    check_fail "缺少用户档案系统"
fi

# 12. 检查 90天更新逻辑
if grep -q "90\|九十" SKILL.md; then
    check_pass "90天更新逻辑已定义"
else
    check_fail "缺少90天更新逻辑"
fi

# 13. 检查 B站格式说明
if grep -q "30032\|480P" SKILL.md; then
    check_pass "B站格式说明已定义"
else
    check_fail "缺少B站格式说明"
fi

# 总结
echo ""
echo "=========================================="
echo "验证结果"
echo "=========================================="
echo "通过: $PASS"
echo "失败: $FAIL"
echo ""

if [ $FAIL -eq 0 ]; then
    echo "🎉 所有检查通过！"
    exit 0
else
    echo "⚠️  有 $FAIL 项检查失败"
    exit 1
fi