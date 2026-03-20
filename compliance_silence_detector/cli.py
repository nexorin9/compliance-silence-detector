"""CLI entry point for Compliance Silence Detector."""
import argparse
import os
import sys
from pathlib import Path
from typing import NamedTuple

from .loader import load_submission_logs
from .analyzer import analyze
from .reporter import generate_html_report, generate_json_report


class CLIArgs(NamedTuple):
    """Parsed CLI arguments."""
    input: str
    output: str
    threshold: int
    format: str


def build_parser() -> argparse.ArgumentParser:
    """Build and return the argument parser."""
    parser = argparse.ArgumentParser(
        prog="compliance-silence-detector",
        description="識別醫院向監管系統提交數據後長期無反饋的「沉默」狀態",
    )
    parser.add_argument(
        "--input",
        required=True,
        help="上報日誌文件路徑（CSV 或 JSON）",
    )
    parser.add_argument(
        "--output",
        default="output",
        help="輸出目錄路徑（預設：output）",
    )
    parser.add_argument(
        "--threshold",
        type=int,
        default=30,
        help="沉默閾值天數（預設：30）",
    )
    parser.add_argument(
        "--format",
        choices=["html", "json", "both"],
        default="both",
        help="輸出格式：html/json/both（預設：both）",
    )
    return parser


def validate_args(args: CLIArgs) -> bool:
    """Validate CLI arguments. Returns True if valid, prints error and returns False otherwise."""
    if not os.path.exists(args.input):
        print(f"錯誤：輸入文件不存在：{args.input}", file=sys.stderr)
        return False
    if args.threshold < 1:
        print("錯誤：閾值必須大於 0", file=sys.stderr)
        return False
    return True


def parse_args() -> CLIArgs:
    """Parse CLI arguments and return CLIArgs instance."""
    parser = build_parser()
    parsed = parser.parse_args()
    return CLIArgs(
        input=parsed.input,
        output=parsed.output,
        threshold=parsed.threshold,
        format=parsed.format,
    )


def main() -> CLIArgs:
    """Main CLI entry point. Runs the full analysis pipeline."""
    args = parse_args()
    if not validate_args(args):
        sys.exit(1)

    # Ensure output directory exists
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Step 1: Load data
    print("📂 正在載入上報日誌...")
    try:
        submissions = load_submission_logs(args.input)
        print(f"   已載入 {len(submissions)} 筆記錄")
    except FileNotFoundError as e:
        print(f"錯誤：{e}", file=sys.stderr)
        sys.exit(1)
    except ValueError as e:
        print(f"錯誤：資料格式錯誤 - {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"錯誤：載入失敗 - {e}", file=sys.stderr)
        sys.exit(1)

    if not submissions:
        print("警告：沒有找到任何上報記錄", file=sys.stderr)
        sys.exit(0)

    # Step 2: Analyze
    print("🔍 正在分析沉默狀態...")
    try:
        result = analyze(submissions, args.threshold)
        print(f"   分析完成：總提交 {result.total_submissions}，沉默 {result.silent_count}（{result.silence_rate*100:.1f}%）")
    except Exception as e:
        print(f"錯誤：分析失敗 - {e}", file=sys.stderr)
        sys.exit(1)

    # Step 3: Generate reports
    print("📝 正在生成報告...")
    try:
        if args.format in ("html", "both"):
            html_path = output_dir / "silence_report.html"
            generate_html_report(result, str(html_path))
            print(f"   ✅ HTML 報告已生成：{html_path}")

        if args.format in ("json", "both"):
            json_path = output_dir / "silence_report.json"
            generate_json_report(result, str(json_path))
            print(f"   ✅ JSON 報告已生成：{json_path}")
    except Exception as e:
        print(f"錯誤：報告生成失敗 - {e}", file=sys.stderr)
        sys.exit(1)

    print("✨ 完成！")
    return args
