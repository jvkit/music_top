import argparse
import sys
from datetime import datetime
from pathlib import Path

from src.crawlers.netease import fetch_all_charts, fetch_chart
from utils.file_io import load_json, save_json


DEFAULT_CONFIG = Path("config/charts.json")
DEFAULT_OUTPUT = Path("output")


def _today_str() -> str:
    return datetime.now().strftime("%Y-%m-%d")


def _chart_filename(chart_name: str, date_str: str) -> str:
    safe_name = "".join(c if c.isalnum() or c in "-_" else "_" for c in chart_name)
    return f"netease_toplist_{safe_name}_{date_str}.json"


def _load_config(config_path: Path) -> dict:
    if not config_path.exists():
        raise FileNotFoundError(f"config not found: {config_path}")
    return load_json(config_path)


def _find_chart_config(config: dict, name: str) -> dict | None:
    for chart in config.get("charts", []):
        if chart.get("name") == name:
            return chart
    return None


def _already_fetched_today(output_dir: Path, chart_name: str, date_str: str) -> bool:
    return (output_dir / _chart_filename(chart_name, date_str)).exists()


def _save_chart(output_dir: Path, chart_result: dict, date_str: str) -> Path:
    filename = _chart_filename(chart_result["chart_name"], date_str)
    path = output_dir / filename
    save_json(chart_result, path)
    return path


def _save_summary(output_dir: Path, results: list[dict], config: dict, date_str: str) -> Path:
    summary = {
        "source": config.get("source", "netease"),
        "version": config.get("version", ""),
        "fetched_at": results[0]["fetched_at"] if results else _today_str(),
        "date": date_str,
        "total_charts": len(results),
        "charts": [
            {
                "chart_id": r.get("chart_id"),
                "chart_name": r.get("chart_name"),
                "song_count": r.get("song_count", 0),
                "error": r.get("error"),
            }
            for r in results
        ],
    }
    path = output_dir / f"netease_all_charts_{date_str}.json"
    save_json(summary, path)
    return path


def run_full(config_path: Path, output_dir: Path, limit: int | None, force: bool) -> list[dict]:
    config = _load_config(config_path)
    date_str = _today_str()
    charts_cfg = [c for c in config.get("charts", []) if c.get("enabled", True)]

    if not charts_cfg:
        print("[cli] no enabled charts in config")
        return []

    if not force:
        pending = [
            c for c in charts_cfg
            if not _already_fetched_today(output_dir, c.get("name", ""), date_str)
        ]
        if not pending:
            print("[cli] all charts already fetched today, use --force to refetch")
            return []
        charts_cfg = pending

    results = fetch_all_charts(charts_cfg, limit=limit)
    for result in results:
        if "error" not in result:
            _save_chart(output_dir, result, date_str)
            print(f"[cli] saved {result['chart_name']} ({result['song_count']} songs)")
        else:
            print(f"[cli] skipped saving {result['chart_name']} due to error")
    _save_summary(output_dir, results, config, date_str)
    return results


def run_single(chart_name: str, config_path: Path, output_dir: Path, limit: int | None, force: bool) -> dict:
    config = _load_config(config_path)
    chart_cfg = _find_chart_config(config, chart_name)
    if chart_cfg is None:
        raise ValueError(f"chart not found in config: {chart_name}")

    date_str = _today_str()
    if not force and _already_fetched_today(output_dir, chart_name, date_str):
        print(f"[cli] {chart_name} already fetched today, use --force to refetch")
        path = output_dir / _chart_filename(chart_name, date_str)
        return load_json(path)

    result = fetch_chart(
        chart_cfg["id"],
        chart_type=chart_cfg.get("type", "playlist"),
        limit=limit,
        expected_name=chart_cfg.get("name", ""),
    )
    path = _save_chart(output_dir, result, date_str)
    print(f"[cli] saved {path} ({result['song_count']} songs)")
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="网易云音乐榜单爬虫")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG, help="榜单配置文件路径")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="输出目录")
    parser.add_argument("--chart", type=str, default=None, help="只爬取指定榜单名称")
    parser.add_argument("--limit", type=int, default=None, help="限制每个榜单返回的歌曲数量")
    parser.add_argument("--force", action="store_true", help="强制重新爬取，不跳过今日已存在的文件")
    args = parser.parse_args(argv)

    args.output.mkdir(parents=True, exist_ok=True)

    try:
        if args.chart:
            run_single(args.chart, args.config, args.output, args.limit, args.force)
        else:
            results = run_full(args.config, args.output, args.limit, args.force)
            if results:
                total = sum(r.get("song_count", 0) for r in results if "error" not in r)
                print(f"[cli] finished {len(results)} charts, total {total} songs")
    except Exception as e:
        print(f"[cli] error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
