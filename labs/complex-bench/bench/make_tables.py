"""把 results/results.json 渲染成 Markdown 表格（results/results.md），避免手抄数字。"""
import json
import os

LAB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = {"a": "A 纯 Python", "b": "B Python+Rust 扩展", "c": "C 纯 Rust"}
STAGES = ["load", "join_aggregate", "rank", "serialize"]


def main():
    r = json.load(open(os.path.join(LAB, "results", "results.json"), encoding="utf-8"))
    m = r["meta"]
    out = ["# 实测结果（自动生成，勿手改）", "",
           f"- 日期：{m['date']}；机器：{m['machine']}；系统：{m['os']}",
           f"- Python {m['python']}；{m['rustc']}；构建：{m['build']}",
           f"- 预热 {m['warmup']} 次，计时 {m['repeats']} 次；空 Python 进程基线 RSS {m['python_baseline_rss_mb']:.1f} MB",
           f"- 开跑时 load average（1/5/15 分钟）：{', '.join(f'{x:.1f}' for x in m['loadavg_at_start'])}（10 核机器，说明当时机器很忙，绝对值偏保守、仅供参考）",
           "", "## 端到端", "",
           "| 规模（行） | 输入 MB | 变体 | 中位数 s | 最小–最大 s | 吞吐 行/s | 峰值 RSS MB | 相对 A |",
           "|---|---|---|---|---|---|---|---|"]
    for s in r["sizes"]:
        a = s["variants"]["a"]["total_median_s"]
        for v, d in s["variants"].items():
            out.append(f"| {s['n']:,} | {s['input_mb']:.1f} | {NAMES[v]} | {d['total_median_s']:.3f} | "
                       f"{d['total_min_s']:.3f}–{d['total_max_s']:.3f} | {d['throughput_lines_per_s']:,.0f} | "
                       f"{d['peak_rss_mb']:.0f} | {a / d['total_median_s']:.2f}x |")
    out += ["", "## 分阶段（中位数，毫秒）", "",
            "| 规模（行） | 变体 | load | join_aggregate | rank | serialize |", "|---|---|---|---|---|---|"]
    for s in r["sizes"]:
        for v, d in s["variants"].items():
            st = d["stage_median_s"]
            out.append(f"| {s['n']:,} | {NAMES[v]} | " + " | ".join(f"{st[k] * 1000:.1f}" for k in STAGES) + " |")
    with open(os.path.join(LAB, "results", "results.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
