"""
reporter.py - HTML 报告生成模块
"""

from pathlib import Path
from datetime import datetime
from jinja2 import Template


REPORT_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>AI 重复照片清理报告</title>
<style>
  body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; 
         max-width: 1200px; margin: 0 auto; padding: 20px; background: #f5f5f5; }
  h1 { color: #333; }
  .stats { display: flex; gap: 20px; margin: 20px 0; flex-wrap: wrap; }
  .stat-card { background: white; border-radius: 12px; padding: 20px; 
               flex: 1; min-width: 150px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); }
  .stat-card .value { font-size: 2em; font-weight: bold; color: #e74c3c; }
  .stat-card .label { color: #666; font-size: 0.9em; }
  .group { background: white; border-radius: 12px; padding: 20px; 
           margin: 15px 0; box-shadow: 0 2px 8px rgba(0,0,0,0.1); }
  .group h3 { margin: 0 0 10px; color: #555; font-size: 0.95em; }
  .files { display: flex; flex-wrap: wrap; gap: 10px; }
  .file { background: #f8f8f8; border-radius: 8px; padding: 10px; 
          font-size: 0.85em; color: #333; max-width: 300px; word-break: break-all; }
  .file.keeper { border: 2px solid #27ae60; background: #eafaf1; }
  .badge { display: inline-block; padding: 2px 8px; border-radius: 10px; 
           font-size: 0.75em; margin-bottom: 5px; }
  .badge-keep { background: #27ae60; color: white; }
  .badge-dup { background: #e74c3c; color: white; }
  .section-title { font-size: 1.3em; font-weight: bold; margin: 30px 0 10px; color: #333; }
</style>
</head>
<body>
<h1>🖼️ AI 智能重复照片清理报告</h1>
<p style="color:#888">生成时间：{{ generated_at }}</p>

<div class="stats">
  <div class="stat-card">
    <div class="value">{{ total_files }}</div>
    <div class="label">扫描照片总数</div>
  </div>
  <div class="stat-card">
    <div class="value">{{ duplicate_count }}</div>
    <div class="label">发现重复照片</div>
  </div>
  <div class="stat-card">
    <div class="value">{{ wasted_mb }} MB</div>
    <div class="label">可释放空间</div>
  </div>
  <div class="stat-card">
    <div class="value">{{ exact_groups|length }}</div>
    <div class="label">精确重复组</div>
  </div>
  <div class="stat-card">
    <div class="value">{{ similar_groups|length }}</div>
    <div class="label">相似照片组</div>
  </div>
</div>

{% if exact_groups %}
<div class="section-title">🔴 精确重复（完全相同）</div>
{% for group in exact_groups %}
<div class="group">
  <h3>重复组 #{{ loop.index }}（{{ group|length }} 张）</h3>
  <div class="files">
    {% for path in group %}
    <div class="file {% if loop.first %}keeper{% endif %}">
      <span class="badge {% if loop.first %}badge-keep{% else %}badge-dup{% endif %}">
        {% if loop.first %}保留{% else %}重复{% endif %}
      </span><br>
      {{ path }}
    </div>
    {% endfor %}
  </div>
</div>
{% endfor %}
{% endif %}

{% if similar_groups %}
<div class="section-title">🟡 相似照片（视觉相似）</div>
{% for group in similar_groups %}
<div class="group">
  <h3>相似组 #{{ loop.index }}（{{ group|length }} 张）</h3>
  <div class="files">
    {% for path in group %}
    <div class="file {% if loop.first %}keeper{% endif %}">
      <span class="badge {% if loop.first %}badge-keep{% else %}badge-dup{% endif %}">
        {% if loop.first %}保留{% else %}相似{% endif %}
      </span><br>
      {{ path }}
    </div>
    {% endfor %}
  </div>
</div>
{% endfor %}
{% endif %}

</body>
</html>
"""


def generate_report(result: dict, output_path: str | Path) -> None:
    """
    生成 HTML 可视化报告
    
    Args:
        result: DuplicateFinder.find_duplicates() 的返回值
        output_path: 报告输出路径
    """
    template = Template(REPORT_TEMPLATE)
    html = template.render(
        generated_at=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        total_files=result['total_files'],
        duplicate_count=result['duplicate_count'],
        wasted_mb=round(result['wasted_bytes'] / 1024 / 1024, 2),
        exact_groups=[[str(p) for p in g] for g in result['exact']],
        similar_groups=[[str(p) for p in g] for g in result['similar']],
    )
    Path(output_path).write_text(html, encoding='utf-8')
    print(f"📊 报告已生成：{output_path}")
