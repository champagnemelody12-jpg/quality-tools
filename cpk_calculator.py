"""
CPK / PPK 计算器 (Process Capability Calculator)

质量工程师日常小工具：输入实测数据和规格上下限，输出
均值、标准差、Cp、Cpk、Pp、Ppk、超差件数和预估不良率 (PPM)。

用法示例:
    python cpk_calculator.py --usl 1.0 --lsl -1.0 --data 0.1 0.2 -0.1 0.0 0.3
    python cpk_calculator.py --usl 10.5 --lsl 9.5 --csv measurements.csv

说明:
    - Cpk 用组内标准差估计 (移动极差法, d2=1.128)，反映短期过程能力
    - Ppk 用整体标准差，反映长期过程绩效
    - 单边规格只传 --usl 或 --lsl 之一即可
    - 判定参考 (汽车行业常用): Cpk >= 1.67 优秀 / >= 1.33 可接受 / < 1.33 需改善
"""

import argparse
import csv
import math
import statistics
import sys


def normal_cdf(x: float) -> float:
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def capability(data, usl=None, lsl=None):
    n = len(data)
    if n < 2:
        raise ValueError("至少需要 2 个数据点")
    mean = statistics.mean(data)
    sigma_overall = statistics.stdev(data)
    # 组内标准差：移动极差法
    moving_ranges = [abs(data[i] - data[i - 1]) for i in range(1, n)]
    sigma_within = (statistics.mean(moving_ranges) / 1.128) if moving_ranges else sigma_overall

    def indices(sigma):
        if sigma == 0:
            return None, None, None
        cpu = (usl - mean) / (3 * sigma) if usl is not None else None
        cpl = (mean - lsl) / (3 * sigma) if lsl is not None else None
        cp = (usl - lsl) / (6 * sigma) if (usl is not None and lsl is not None) else None
        vals = [v for v in (cpu, cpl) if v is not None]
        return cp, (min(vals) if vals else None), (cpu, cpl)

    cp, cpk, _ = indices(sigma_within)
    pp, ppk, _ = indices(sigma_overall)

    oos = sum(1 for x in data if (usl is not None and x > usl) or (lsl is not None and x < lsl))
    ppm = None
    if sigma_overall > 0:
        p = 0.0
        if usl is not None:
            p += 1 - normal_cdf((usl - mean) / sigma_overall)
        if lsl is not None:
            p += normal_cdf((lsl - mean) / sigma_overall)
        ppm = p * 1_000_000

    return dict(n=n, mean=mean, sigma_within=sigma_within, sigma_overall=sigma_overall,
                cp=cp, cpk=cpk, pp=pp, ppk=ppk, oos=oos, ppm=ppm,
                min=min(data), max=max(data))


def verdict(cpk):
    if cpk is None:
        return "-"
    if cpk >= 1.67:
        return "优秀 (>=1.67)"
    if cpk >= 1.33:
        return "可接受 (>=1.33)"
    if cpk >= 1.00:
        return "勉强，需改善计划"
    return "不足，需立即改善"


def main():
    ap = argparse.ArgumentParser(description="CPK/PPK 过程能力计算器")
    ap.add_argument("--usl", type=float, help="规格上限")
    ap.add_argument("--lsl", type=float, help="规格下限")
    ap.add_argument("--data", type=float, nargs="+", help="实测数据，空格分隔")
    ap.add_argument("--csv", help="CSV 文件，第一列为实测数据（可带表头）")
    args = ap.parse_args()

    if args.usl is None and args.lsl is None:
        sys.exit("至少给一个规格限: --usl 或 --lsl")
    data = args.data or []
    if args.csv:
        with open(args.csv, newline="", encoding="utf-8-sig") as f:
            for row in csv.reader(f):
                if not row:
                    continue
                try:
                    data.append(float(row[0]))
                except ValueError:
                    continue  # 跳过表头
    if len(data) < 2:
        sys.exit("数据不足：用 --data 或 --csv 提供至少 2 个数据点")

    r = capability(data, args.usl, args.lsl)
    fmt = lambda v, d=4: "-" if v is None else f"{v:.{d}f}"
    print(f"样本数 n        : {r['n']}")
    print(f"均值 mean       : {fmt(r['mean'])}   (min {fmt(r['min'])} / max {fmt(r['max'])})")
    print(f"组内 sigma      : {fmt(r['sigma_within'])}")
    print(f"整体 sigma      : {fmt(r['sigma_overall'])}")
    print(f"Cp / Cpk        : {fmt(r['cp'],3)} / {fmt(r['cpk'],3)}   -> {verdict(r['cpk'])}")
    print(f"Pp / Ppk        : {fmt(r['pp'],3)} / {fmt(r['ppk'],3)}")
    print(f"超差件数        : {r['oos']} / {r['n']}")
    print(f"预估不良率 PPM  : {fmt(r['ppm'],1)}")


if __name__ == "__main__":
    main()
