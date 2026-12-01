"""Headless Static Chart Generator for Disk Scheduling Reports.

Uses Matplotlib configured with the non-interactive 'Agg' backend to generate
clean PNG plots saved directly into output/charts/.
"""

from pathlib import Path
from typing import Any, Dict
import matplotlib

# Enforce headless rendering backend for WSL2 / server execution
matplotlib.use("Agg")
import matplotlib.pyplot as plt

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CHARTS_DIR = PROJECT_ROOT / "output" / "charts"


def _ensure_charts_dir() -> Path:
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    return CHARTS_DIR


def plot_disk_comparison(
    comparison_results: Dict[str, Any],
    filename: str = "disk_comparison.png",
) -> Path:
    """Generate a high-contrast bar chart comparing disk scheduling head movements."""
    _ensure_charts_dir()
    output_path = CHARTS_DIR / filename

    algorithms = list(comparison_results.keys())
    movements = [comparison_results[alg]["total_movement"] for alg in algorithms]

    plt.style.use("dark_background")
    fig, ax = plt.subplots(figsize=(9, 5), dpi=150)

    colors = ["#2ec99a" if m == min(movements) else "#4f8ef7" for m in movements]
    bars = ax.bar(algorithms, movements, color=colors, edgecolor="#ffffff", linewidth=0.8, width=0.55)

    ax.set_title("Disk Scheduling Comparison - Total Head Movement (Cylinders)", fontsize=13, pad=15, fontweight="bold", color="#f0f4fc")
    ax.set_xlabel("Algorithm", fontsize=11, labelpad=10, color="#acc1e7")
    ax.set_ylabel("Total Head Travel (Cylinders)", fontsize=11, labelpad=10, color="#acc1e7")
    ax.grid(axis="y", linestyle="--", alpha=0.25, color="#6496e2")

    for bar, val in zip(bars, movements):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + (max(movements) * 0.02),
            f"{val}",
            ha="center",
            va="bottom",
            fontsize=10,
            fontweight="bold",
            color="#ffffff"
        )

    plt.tight_layout()
    plt.savefig(str(output_path), facecolor="#08101a")
    plt.close(fig)
    return output_path
