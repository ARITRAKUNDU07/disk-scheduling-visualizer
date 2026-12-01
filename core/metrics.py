"""Analytical Metrics and Performance Narrative Engine for Disk Scheduling Visualiser."""

from typing import Any, Dict


def generate_disk_analysis(results: Dict[str, Any]) -> str:
    """Generate in-depth qualitative analysis comparing disk scheduling algorithms."""
    sorted_algs = sorted(results.items(), key=lambda kv: kv[1]["total_movement"])
    best_alg, best_res = sorted_algs[0]
    worst_alg, worst_res = sorted_algs[-1]

    reduction_pct = (
        (worst_res["total_movement"] - best_res["total_movement"])
        / max(1, worst_res["total_movement"])
        * 100
    )

    analysis_lines = [
        f"**Benchmark Summary:** Under this workload, **{best_alg}** demonstrated optimal efficiency with only "
        f"{best_res['total_movement']} cylinder movements ({best_res['seek_time_ms']:.1f} ms seek delay), "
        f"representing a {reduction_pct:.1f}% reduction compared to {worst_alg} ({worst_res['total_movement']} cylinders).",
        "",
        "- **SSTF Starvation Risk:** While SSTF minimizes immediate seek times, it is susceptible to starvation "
        "if incoming requests cluster near the current head position, indefinitely deferring peripheral cylinders.",
        "- **SCAN / C-SCAN Uniformity:** SCAN provides bounded response times via bidirectional sweeps. "
        "C-SCAN enhances fairness by strictly servicing in one direction; its return jump carries the head back without servicing, "
        "ensuring uniform wait-time variance across inner and outer tracks.",
        "- **LOOK / C-LOOK Efficiency:** LOOK and C-LOOK eliminate redundant head travel to track extremes (0 and max cylinder) "
        "by reversing or jumping immediately after servicing the outermost pending request in the active direction."
    ]

    return "\n".join(analysis_lines)
