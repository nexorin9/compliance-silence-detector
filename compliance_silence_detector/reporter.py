"""Report generation module for Compliance Silence Detector."""
import json
from pathlib import Path
from typing import Any

from .models import AnalysisResult, Severity


def _render_ascii_chart(category_data: dict[str, dict[str, int]]) -> str:
    """Render an ASCII bar chart for category distribution.

    Args:
        category_data: Dict mapping category to {"total": int, "silent": int}

    Returns:
        ASCII bar chart string
    """
    if not category_data:
        return "  (無數據)"

    lines = []
    max_val = max(cat_data["total"] for cat_data in category_data.values())

    lines.append("  類別分布圖")
    lines.append("  " + "-" * 40)

    for category, data in sorted(category_data.items()):
        total = data["total"]
        silent = data["silent"]
        bar_width = int((total / max_val) * 30) if max_val > 0 else 0
        bar = "█" * bar_width
        lines.append("  " + category[:12].ljust(12) + " |" + bar + " " + str(total) + " (沉默: " + str(silent) + ")")

    lines.append("  " + "-" * 40)
    return "\n".join(lines)


def _severity_color_class(severity: Severity) -> str:
    """Get CSS class name for severity level."""
    mapping = {
        Severity.LOW: "severity-low",
        Severity.MEDIUM: "severity-medium",
        Severity.HIGH: "severity-high",
        Severity.CRITICAL: "severity-critical",
    }
    return mapping.get(severity, "")


def _severity_label(severity: Severity) -> str:
    """Get Chinese label for severity."""
    mapping = {
        Severity.LOW: "低",
        Severity.MEDIUM: "中",
        Severity.HIGH: "高",
        Severity.CRITICAL: "危急",
    }
    return mapping.get(severity, "未知")


def _fmt_dt(dt):
    """Format datetime to string or return None."""
    return dt.strftime("%Y-%m-%d %H:%M") if dt else "無"


def generate_html_report(analysis_result: AnalysisResult, output_path: str) -> None:
    """Generate HTML report from analysis result.

    Args:
        analysis_result: The analysis result to report
        output_path: Path to save the HTML file
    """
    silence_rate_pct = analysis_result.silence_rate * 100

    sev_low = sev_med = sev_high = sev_critical = 0
    for record in analysis_result.silence_records:
        label = _severity_label(record.severity)
        if label == "低":
            sev_low += 1
        elif label == "中":
            sev_med += 1
        elif label == "高":
            sev_high += 1
        elif label == "危急":
            sev_critical += 1

    # Build category table rows
    cat_lines = []
    for cat, data in sorted(analysis_result.category_breakdown.items()):
        cat_rate = (data["silent"] / data["total"] * 100) if data["total"] > 0 else 0
        cat_lines.append(
            "        <tr>\n"
            + "            <td>" + cat + "</td>\n"
            + "            <td class=\"num\">" + str(data["total"]) + "</td>\n"
            + "            <td class=\"num\">" + str(data["silent"]) + "</td>\n"
            + "            <td class=\"num\">" + ("%.1f" % cat_rate) + "%</td>\n"
            + "        </tr>"
        )
    category_rows = "\n".join(cat_lines)

    # Build silence records table rows
    rec_lines = []
    for record in analysis_result.silence_records:
        sub = record.submission
        sev_class = _severity_color_class(record.severity)
        sev_label = _severity_label(record.severity)
        fb_status = _fmt_dt(sub.feedback_timestamp)
        fb_content = sub.feedback_content or "無"
        rec_lines.append(
            "        <tr>\n"
            + "            <td>" + sub.id + "</td>\n"
            + "            <td>" + sub.timestamp.strftime("%Y-%m-%d %H:%M") + "</td>\n"
            + "            <td>" + sub.category + "</td>\n"
            + "            <td class=\"num " + sev_class + "\">" + str(record.silence_days) + " 天</td>\n"
            + "            <td class=\"" + sev_class + "\">" + sev_label + "</td>\n"
            + "            <td>" + fb_status + "</td>\n"
            + "            <td class=\"action-cell\" title=\"" + record.suggested_action + "\">" + record.suggested_action + "</td>\n"
            + "        </tr>"
        )
    record_rows = "\n".join(rec_lines)

    # ASCII chart
    ascii_chart = _render_ascii_chart(analysis_result.category_breakdown)
    chart_lines = []
    for line in ascii_chart.split("\n"):
        chart_lines.append("      " + line)
    ascii_chart_lines = "\n".join(chart_lines)

    html_content = (
        '<!DOCTYPE html>\n'
        '<html lang="zh-TW">\n'
        '<head>\n'
        '<meta charset="UTF-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1.0">\n'
        '<title>合規沉默檢測報告</title>\n'
        '<style>\n'
        '* { margin: 0; padding: 0; box-sizing: border-box; }\n'
        'body { font-family: "Microsoft JhengHei", "PingFang TC", Arial, sans-serif; background: #f5f7fa; color: #333; padding: 20px; }\n'
        '.container { max-width: 1100px; margin: 0 auto; }\n'
        'h1 { text-align: center; color: #2c3e50; margin-bottom: 8px; font-size: 1.8em; }\n'
        '.subtitle { text-align: center; color: #7f8c8d; margin-bottom: 25px; font-size: 0.95em; }\n'
        '.summary-cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin-bottom: 25px; }\n'
        '.card { background: #fff; border-radius: 10px; padding: 20px; box-shadow: 0 2px 8px rgba(0,0,0,0.08); text-align: center; }\n'
        '.card .label { font-size: 0.85em; color: #7f8c8d; margin-bottom: 8px; }\n'
        '.card .value { font-size: 2.2em; font-weight: bold; color: #2c3e50; }\n'
        '.card.danger .value { color: #e74c3c; }\n'
        '.card.warning .value { color: #f39c12; }\n'
        '.severity-summary { display: flex; gap: 10px; justify-content: center; flex-wrap: wrap; margin-top: 10px; }\n'
        '.sev-chip { padding: 4px 12px; border-radius: 20px; font-size: 0.8em; color: #fff; }\n'
        '.sev-chip.low { background: #27ae60; }\n'
        '.sev-chip.medium { background: #f39c12; }\n'
        '.sev-chip.high { background: #e67e22; }\n'
        '.sev-chip.critical { background: #c0392b; }\n'
        '.section { background: #fff; border-radius: 10px; padding: 20px; box-shadow: 0 2px 8px rgba(0,0,0,0.08); margin-bottom: 20px; }\n'
        '.section h2 { border-left: 4px solid #3498db; padding-left: 10px; margin-bottom: 15px; color: #2c3e50; font-size: 1.2em; }\n'
        'table { width: 100%; border-collapse: collapse; font-size: 0.9em; }\n'
        'th { background: #34495e; color: #fff; padding: 10px 8px; text-align: left; }\n'
        'td { padding: 9px 8px; border-bottom: 1px solid #ecf0f1; }\n'
        'tr:hover { background: #f8f9fa; }\n'
        '.num { text-align: right; }\n'
        '.severity-low { color: #27ae60; font-weight: bold; }\n'
        '.severity-medium { color: #f39c12; font-weight: bold; }\n'
        '.severity-high { color: #e67e22; font-weight: bold; }\n'
        '.severity-critical { color: #c0392b; font-weight: bold; }\n'
        '.action-cell { max-width: 300px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }\n'
        'pre { background: #2c3e50; color: #ecf0f1; padding: 15px; border-radius: 8px; overflow-x: auto; font-size: 0.85em; line-height: 1.6; }\n'
        '.footer { text-align: center; color: #95a5a6; font-size: 0.8em; margin-top: 20px; }\n'
        '</style>\n'
        '</head>\n'
        '<body>\n'
        '<div class="container">\n'
        '<h1>🏥 合規沉默檢測報告</h1>\n'
        '<p class="subtitle">被動合規失效（Passive Compliance Failure）分析</p>\n'
        '\n'
        '<div class="summary-cards">\n'
        '    <div class="card">\n'
        '        <div class="label">總提交數</div>\n'
        '        <div class="value">' + str(analysis_result.total_submissions) + '</div>\n'
        '    </div>\n'
        '    <div class="card danger">\n'
        '        <div class="label">沉默數量</div>\n'
        '        <div class="value">' + str(analysis_result.silent_count) + '</div>\n'
        '        <div class="severity-summary">\n'
        '            <span class="sev-chip critical">' + str(sev_critical) + ' 危急</span>\n'
        '            <span class="sev-chip high">' + str(sev_high) + ' 高</span>\n'
        '            <span class="sev-chip medium">' + str(sev_med) + ' 中</span>\n'
        '            <span class="sev-chip low">' + str(sev_low) + ' 低</span>\n'
        '        </div>\n'
        '    </div>\n'
        '    <div class="card warning">\n'
        '        <div class="label">沉默率</div>\n'
        '        <div class="value">' + ("%.1f" % silence_rate_pct) + '%</div>\n'
        '    </div>\n'
        '</div>\n'
        '\n'
        '<div class="section">\n'
        '<h2>📊 類別分布</h2>\n'
        '<pre>' + ascii_chart_lines + '</pre>\n'
        '<table style="margin-top: 15px;">\n'
        '    <thead>\n'
        '        <tr>\n'
        '            <th>類別</th>\n'
        '            <th class="num">總提交</th>\n'
        '            <th class="num">沉默數</th>\n'
        '            <th class="num">沉默率</th>\n'
        '        </tr>\n'
        '    </thead>\n'
        '    <tbody>\n'
        + category_rows + "\n"
        '    </tbody>\n'
        '</table>\n'
        '</div>\n'
        '\n'
        '<div class="section">\n'
        '<h2>📋 沉默記錄列表</h2>\n'
        '<table>\n'
        '    <thead>\n'
        '        <tr>\n'
        '            <th>ID</th>\n'
        '            <th>提交時間</th>\n'
        '            <th>類別</th>\n'
        '            <th class="num">沉默天數</th>\n'
        '            <th>嚴重程度</th>\n'
        '            <th>反饋時間</th>\n'
        '            <th>建議處置</th>\n'
        '        </tr>\n'
        '    </thead>\n'
        '    <tbody>\n'
        + record_rows + "\n"
        '    </tbody>\n'
        '</table>\n'
        '</div>\n'
        '\n'
        '<div class="footer">\n'
        '    由 Compliance Silence Detector 生成的自動報告\n'
        '</div>\n'
        '</div>\n'
        '</body>\n'
        '</html>'
    )

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html_content)


def generate_json_report(analysis_result: AnalysisResult, output_path: str) -> None:
    """Generate JSON report from analysis result.

    Args:
        analysis_result: The analysis result to report
        output_path: Path to save the JSON file
    """
    def fmt_dt(dt):
        return dt.strftime("%Y-%m-%d %H:%M:%S") if dt else None

    data = {
        "summary": {
            "total_submissions": analysis_result.total_submissions,
            "silent_count": analysis_result.silent_count,
            "silence_rate": round(analysis_result.silence_rate, 4),
            "silence_rate_percent": round(analysis_result.silence_rate * 100, 2),
        },
        "category_breakdown": analysis_result.category_breakdown,
        "silence_records": [
            {
                "id": record.submission.id,
                "timestamp": fmt_dt(record.submission.timestamp),
                "content": record.submission.content,
                "category": record.submission.category,
                "feedback_timestamp": fmt_dt(record.submission.feedback_timestamp),
                "feedback_content": record.submission.feedback_content,
                "silence_days": record.silence_days,
                "severity": record.severity.value,
                "suggested_action": record.suggested_action,
            }
            for record in analysis_result.silence_records
        ],
    }

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
