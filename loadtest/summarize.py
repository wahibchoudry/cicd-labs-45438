"""Print one table row per k6 summary-export JSON file.

Usage: python loadtest/summarize.py results-directory
"""

from __future__ import annotations

import json
import sys
from pathlib import Path


def metric(summary: dict, name: str, field: str, default: float = 0.0) -> float:
    values = summary.get("metrics", {}).get(name, {})
    for key in (field,):
        if key in values:
            return float(values[key])
    for container in ("values", "value"):
        nested = values.get(container)
        if isinstance(nested, dict) and field in nested:
            return float(nested[field])
    if field in ("value", "rate") and isinstance(values.get("value"), (int, float)):
        return float(values["value"])
    return default


def main() -> int:
    directory = Path(sys.argv[1] if len(sys.argv) > 1 else "loadtest-results")
    files = sorted(directory.glob("*.json"))
    if not files:
        print("No k6 summary files found in", directory)
        return 1
    header = (
        f"{'scenario':<18} {'avg ms':>8} {'p95 ms':>8} {'max ms':>8} "
        f"{'req/s':>8} {'error rate':>11} {'requests':>9}"
    )
    print(header)
    print("-" * len(header))
    for path in files:
        data = json.loads(path.read_text(encoding="utf-8"))
        avg = metric(data, "http_req_duration", "avg")
        p95 = metric(data, "http_req_duration", "p(95)")
        max_ms = metric(data, "http_req_duration", "max")
        rps = metric(data, "http_reqs", "rate")
        err = metric(data, "http_req_failed", "rate")
        count = int(metric(data, "http_reqs", "count"))
        print(
            f"{path.stem:<18} {avg:>8.1f} {p95:>8.1f} {max_ms:>8.1f} "
            f"{rps:>8.1f} {err * 100:>10.2f}% {count:>9}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
