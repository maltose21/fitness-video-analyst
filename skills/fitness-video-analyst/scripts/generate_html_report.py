#!/usr/bin/env python3
"""
Generate HTML Training Report
Video Editor generates this after slicing is complete
"""

import sys
import os
from pathlib import Path

def generate_html_report(
    video_title,
    platform,
    duration_min,
    action_count,
    actions,  # list of dicts with keys: name, timestamp, score, description
    training_plan,  # dict with keys: warmup, main, cooldown, total_min
    video_slices_dir,
    output_path
):
    """Generate a complete HTML training report"""

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>训练计划 | {video_title}</title>
    <style>
        :root {{
            --primary: #2563eb;
            --success: #16a34a;
            --warning: #ea580c;
            --danger: #dc2626;
            --bg: #f8fafc;
            --card-bg: #ffffff;
            --text: #1e293b;
            --text-muted: #64748b;
            --border: #e2e8f0;
        }}

        * {{ box-sizing: border-box; margin: 0; padding: 0; }}

        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: var(--bg);
            color: var(--text);
            line-height: 1.6;
            padding: 20px;
        }}

        .container {{
            max-width: 900px;
            margin: 0 auto;
        }}

        h1 {{
            font-size: 1.75rem;
            color: var(--primary);
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 2px solid var(--primary);
        }}

        h2 {{
            font-size: 1.25rem;
            color: var(--text);
            margin: 30px 0 15px;
            padding-left: 10px;
            border-left: 4px solid var(--primary);
        }}

        h3 {{ font-size: 1.1rem; margin: 15px 0 10px; }}

        .card {{
            background: var(--card-bg);
            border-radius: 8px;
            padding: 20px;
            margin-bottom: 20px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        }}

        .overview-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 15px;
        }}

        .overview-item {{
            text-align: center;
            padding: 15px;
            background: var(--bg);
            border-radius: 6px;
        }}

        .overview-item .label {{
            font-size: 0.75rem;
            color: var(--text-muted);
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}

        .overview-item .value {{
            font-size: 1.25rem;
            font-weight: 600;
            color: var(--primary);
        }}

        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 15px 0;
        }}

        th, td {{
            padding: 10px 12px;
            text-align: left;
            border-bottom: 1px solid var(--border);
        }}

        th {{
            background: var(--bg);
            font-weight: 600;
            font-size: 0.85rem;
            color: var(--text-muted);
        }}

        .score {{
            font-weight: 600;
            color: var(--primary);
        }}

        .score.high {{ color: var(--success); }}
        .score.medium {{ color: var(--warning); }}
        .score.low {{ color: var(--danger); }}

        .action-card {{
            margin-bottom: 20px;
            border-left: 4px solid var(--border);
            padding-left: 15px;
        }}

        .action-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 10px;
        }}

        .action-name {{
            font-weight: 600;
            font-size: 1.1rem;
        }}

        .action-timestamp {{
            font-size: 0.85rem;
            color: var(--text-muted);
            background: var(--bg);
            padding: 2px 8px;
            border-radius: 4px;
        }}

        .dimension-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 10px;
            margin: 10px 0;
        }}

        .dimension-item {{
            display: flex;
            justify-content: space-between;
            padding: 8px 12px;
            background: var(--bg);
            border-radius: 4px;
            font-size: 0.9rem;
        }}

        .video-slices {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 10px;
        }}

        .video-slice {{
            display: flex;
            align-items: center;
            gap: 10px;
            padding: 10px;
            background: var(--bg);
            border-radius: 6px;
        }}

        .video-slice-icon {{
            width: 32px;
            height: 32px;
            background: var(--primary);
            border-radius: 4px;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-size: 0.7rem;
        }}

        .video-slice a {{
            color: var(--primary);
            text-decoration: none;
            font-weight: 500;
        }}

        .video-slice a:hover {{
            text-decoration: underline;
        }}

        .notes {{
            background: #fef3c7;
            border-left: 4px solid #f59e0b;
            padding: 15px;
            border-radius: 0 6px 6px 0;
        }}

        .notes h3 {{
            color: #92400e;
            margin-top: 0;
        }}

        .notes ul {{
            margin-left: 20px;
        }}

        .notes li {{
            margin-bottom: 5px;
            color: #78350f;
        }}

        .footer {{
            text-align: center;
            color: var(--text-muted);
            font-size: 0.8rem;
            margin-top: 40px;
            padding-top: 20px;
            border-top: 1px solid var(--border);
        }}

        @media print {{
            body {{ background: white; padding: 0; }}
            .card {{ box-shadow: none; border: 1px solid var(--border); }}
            .container {{ max-width: 100%; }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🏋️ 训练计划 | {video_title}</h1>

        <div class="card">
            <h2>📺 视频概览</h2>
            <div class="overview-grid">
                <div class="overview-item">
                    <div class="label">来源</div>
                    <div class="value">{platform}</div>
                </div>
                <div class="overview-item">
                    <div class="label">时长</div>
                    <div class="value">{duration_min} 分钟</div>
                </div>
                <div class="overview-item">
                    <div class="label">动作数</div>
                    <div class="value">{action_count} 个</div>
                </div>
            </div>
        </div>

        <div class="card">
            <h2>🎯 动作分解与评估</h2>
"""

    for i, action in enumerate(actions, 1):
        score = action.get('score', 0)
        score_class = 'high' if score >= 8 else 'medium' if score >= 6 else 'low'

        html += f"""
        <div class="action-card">
            <div class="action-header">
                <span class="action-name">动作 {i}: {action['name']}</span>
                <span class="action-timestamp">{action['timestamp']}</span>
            </div>
            <div class="dimension-grid">
                <div class="dimension-item">
                    <span>动作质量</span>
                    <span class="score">{action.get('form_score', '?')}/10</span>
                </div>
                <div class="dimension-item">
                    <span>关节对齐</span>
                    <span class="score">{action.get('alignment_score', '?')}/10</span>
                </div>
                <div class="dimension-item">
                    <span>关节活动度</span>
                    <span class="score">{action.get('rom_score', '?')}/10</span>
                </div>
                <div class="dimension-item">
                    <span>节奏与张力</span>
                    <span class="score">{action.get('tempo_score', '?')}/10</span>
                </div>
                <div class="dimension-item">
                    <span>呼吸配合</span>
                    <span class="score">{action.get('breathing_score', '?')}/10</span>
                </div>
                <div class="dimension-item">
                    <span>肌肉激活</span>
                    <span class="score">{action.get('activation_score', '?')}/10</span>
                </div>
                <div class="dimension-item">
                    <span>安全风险</span>
                    <span class="score">{action.get('risk_score', '?')}/10</span>
                </div>
                <div class="dimension-item">
                    <span>强度估算</span>
                    <span class="score">{action.get('intensity_score', '?')}/10</span>
                </div>
            </div>
            <p><strong>综合评分:</strong> <span class="score {score_class}">{score}/10</span></p>
            <p><strong>动作要点:</strong> {action.get('description', '无详细描述')}</p>
            <p><strong>推荐训练参数:</strong> {action.get('training_params', '组数X组 X次 休息X秒')}</p>
        </div>
"""

    html += f"""
        </div>

        <div class="card">
            <h2>📋 完整训练计划</h2>
            <h3>🔥 热身（{training_plan.get('warmup_time', '5-10')}分钟）</h3>
            <table>
                <thead>
                    <tr>
                        <th>动作</th>
                        <th>组数</th>
                        <th>次数</th>
                        <th>说明</th>
                    </tr>
                </thead>
                <tbody>
"""

    for item in training_plan.get('warmup', []):
        html += f"""                    <tr>
                        <td>{item['name']}</td>
                        <td>{item.get('sets', 1)}</td>
                        <td>{item.get('reps', '-')}</td>
                        <td>{item.get('notes', '')}</td>
                    </tr>
"""

    html += """                </tbody>
            </table>

            <h3>💪 主训练</h3>
            <table>
                <thead>
                    <tr>
                        <th>顺序</th>
                        <th>动作</th>
                        <th>组数</th>
                        <th>次数</th>
                        <th>休息</th>
                        <th>节奏</th>
                    </tr>
                </thead>
                <tbody>
"""

    for i, item in enumerate(training_plan.get('main', []), 1):
        html += f"""                    <tr>
                        <td>{i}</td>
                        <td>{item['name']}</td>
                        <td>{item.get('sets', '-')}</td>
                        <td>{item.get('reps', '-')}</td>
                        <td>{item.get('rest', '-')}</td>
                        <td>{item.get('tempo', '-')}</td>
                    </tr>
"""

    html += """                </tbody>
            </table>

            <h3>🧘 冷身拉伸</h3>
            <table>
                <thead>
                    <tr>
                        <th>动作</th>
                        <th>时间/次数</th>
                        <th>说明</th>
                    </tr>
                </thead>
                <tbody>
"""

    for item in training_plan.get('cooldown', []):
        html += f"""                    <tr>
                        <td>{item['name']}</td>
                        <td>{item.get('duration', '-')}</td>
                        <td>{item.get('notes', '')}</td>
                    </tr>
"""

    html += f"""                </tbody>
            </table>

            <p><strong>总训练时长:</strong> 约 {training_plan.get('total_min', '30-40')} 分钟</p>
        </div>

        <div class="card">
            <h2>🎬 动作视频切片</h2>
            <p>以下视频切片已保存至本地，点击即可播放：</p>
            <div class="video-slices">
"""

    slices_dir = Path(video_slices_dir)
    for slice_file in sorted(slices_dir.glob("*.mp4")):
        slice_name = slice_file.stem
        html += f"""                <div class="video-slice">
                    <div class="video-slice-icon">▶</div>
                    <div>
                        <a href="{slice_file.name}" target="_blank">{slice_name}</a>
                    </div>
                </div>
"""

    html += """            </div>
        </div>

        <div class="card notes">
            <h3>⚠️ 注意事项</h3>
            <ul>
                <li>本训练计划仅供参考，不能替代专业教练面对面指导</li>
                <li>如有慢性疾病、运动损伤或特殊需求，请在专业教练监督下执行</li>
                <li>训练前请做好热身，训练后请做好拉伸放松</li>
                <li>如有不适，请立即停止训练并咨询医生</li>
            </ul>
        </div>

        <div class="footer">
            <p>训练计划由 Fitness Video Analyst Agent Team 生成 | 生成日期: """

    from datetime import datetime
    html += datetime.now().strftime("%Y-%m-%d")

    html += """</p>
            <p>基于国际私教认证标准（ACE, NASM, ACSM, NSCA）制定</p>
        </div>
    </div>
</body>
</html>"""

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html)

    print(f"[+] HTML report generated: {output_path}")
    return output_path


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python generate_html_report.py <video_title>")
        sys.exit(1)

    # Demo: generate with sample data
    import json

    video_title = sys.argv[1] if len(sys.argv) > 1 else "背部训练"
    output_path = f"/tmp/fitness_video_slices/{video_title}/training_plan.html"

    actions = [
        {
            'name': '高位下拉',
            'timestamp': '00:00 - 02:30',
            'score': 7.3,
            'form_score': 8,
            'alignment_score': 7,
            'rom_score': 7,
            'tempo_score': 6,
            'breathing_score': 7,
            'activation_score': 8,
            'risk_score': 8,
            'intensity_score': 7,
            'description': '固定器械入门动作，新手友好，重点练背阔肌宽度',
            'training_params': '4组 × 10次，休息90秒，节奏2-1-1'
        },
        {
            'name': '引体向上',
            'timestamp': '02:30 - 04:00',
            'score': 8.3,
            'form_score': 9,
            'alignment_score': 8,
            'rom_score': 8,
            'tempo_score': 8,
            'breathing_score': 8,
            'activation_score': 9,
            'risk_score': 7,
            'intensity_score': 9,
            'description': '自重练背王牌，动作模式完整，发力要求高',
            'training_params': '4-5组 × 6-8次，休息2-3分钟，节奏2-1-1'
        }
    ]

    training_plan = {
        'warmup_time': '5-10',
        'warmup': [
            {'name': '肩胛激活（W/Y/T）', 'sets': 1, 'reps': '10次', 'notes': '激活肩胛稳定肌群'},
            {'name': '髋关节激活', 'sets': 1, 'reps': '10次/侧', 'notes': '踝、膝、髋联动'},
            {'name': '动态拉伸', 'sets': 1, 'reps': '5分钟', 'notes': '提升肌肉温度'},
        ],
        'main': [
            {'name': '高位下拉', 'sets': 4, 'reps': 10, 'rest': '90秒', 'tempo': '2-1-1'},
            {'name': '引体向上', 'sets': 4, 'reps': '6-8', 'rest': '2-3分钟', 'tempo': '2-1-1'},
        ],
        'cooldown': [
            {'name': '背阔肌拉伸', 'duration': '30秒/侧', 'notes': '门框拉伸'},
            {'name': '胸肌拉伸', 'duration': '30秒/侧', 'notes': '墙角拉伸'},
        ],
        'total_min': '40-50'
    }

    video_slices_dir = f"/tmp/fitness_video_slices/{video_title}"

    generate_html_report(
        video_title=video_title,
        platform='B站',
        duration_min=6.5,
        action_count=2,
        actions=actions,
        training_plan=training_plan,
        video_slices_dir=video_slices_dir,
        output_path=output_path
    )
