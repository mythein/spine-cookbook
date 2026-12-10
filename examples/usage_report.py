"""Add up the last seven days of GPU time by GPU type.

    python usage_report.py
"""

from collections import defaultdict
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import spine


def main() -> None:
    client = spine.Client()
    end = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
    start = end - timedelta(days=7)

    gpu_ms = defaultdict(int)
    cost_micros = defaultdict(int)
    for row in client.usage(start, end):
        gpu_ms[row["gpu_type"]] += int(row["gpu_milliseconds"])
        cost_micros[row["gpu_type"]] += int(row["cost_micros"])

    print(f"GPU time from {start:%Y-%m-%d %H:%M} to {end:%Y-%m-%d %H:%M} UTC")
    if not gpu_ms:
        print("  none")
        return
    for gpu_type in sorted(gpu_ms):
        hours = Decimal(gpu_ms[gpu_type]) / Decimal(3_600_000)
        dollars = Decimal(cost_micros[gpu_type]) / Decimal(1_000_000)
        print(f"  {gpu_type:<16} {hours:>10.2f} GPU-hours  {dollars:>10.2f} USD")
    total = Decimal(sum(cost_micros.values())) / Decimal(1_000_000)
    print(f"  {'total':<16} {'':>10}            {total:>10.2f} USD")


if __name__ == "__main__":
    main()
