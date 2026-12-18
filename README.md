# quality-tools 质量小工具

质量工程师的日常小工具集：过程能力、测量系统、数据核对。
Small, practical tools for quality engineering — process capability,
measurement systems, and data checks.

## 工具 Tools

| 工具 | 说明 |
|---|---|
| `cpk_calculator.py` | CPK/PPK 过程能力计算器：均值、组内/整体标准差、Cp/Cpk/Pp/Ppk、超差件数、预估 PPM，支持单边规格和 CSV 输入 |

## 快速开始

```bash
python cpk_calculator.py --usl 1.0 --lsl -1.0 --data 0.1 0.2 -0.1 0.0 0.3 0.15 -0.05
python cpk_calculator.py --usl 10.5 --lsl 9.5 --csv measurements.csv
```

判定参考（汽车行业常用）：Cpk ≥ 1.67 优秀 / ≥ 1.33 可接受 / < 1.33 需改善。

## 计划中 Roadmap

- GR&R（量具重复性与再现性）计算器
- 测量数据超差自动核对（测点标准表 vs 实测值）
- 8D 报告模板生成器

## License

MIT
