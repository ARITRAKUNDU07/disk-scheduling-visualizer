"""generate_figures.py - Generates technical diagrams and charts for the OSRM & Disk Scheduling Guide."""

import os
import sys
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from core.disk_scheduling import compare_all_disk

OUTPUT_DIR = Path("output/charts")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# 1. Generate Space-Time Trajectory Comparison for all 6 Algorithms
def generate_trajectory_chart():
    reqs = [98, 183, 37, 122, 14, 124, 65, 67]
    head = 53
    size = 200
    res = compare_all_disk(reqs, head=head, size=size, direction="left", count_jump=True, ms_per_cyl=1.0)
    
    algorithms = ["FCFS", "SSTF", "SCAN", "C-SCAN", "LOOK", "C-LOOK"]
    
    fig, axes = plt.subplots(3, 2, figsize=(14, 15), dpi=200)
    fig.patch.set_facecolor("#08101a")
    
    for idx, alg in enumerate(algorithms):
        ax = axes[idx // 2, idx % 2]
        ax.set_facecolor("#0d1829")
        data = res["results"][alg]
        seq = data["sequence"]
        steps = list(range(len(seq)))
        
        # Color coding
        is_best = (data["total_movement"] == min(r["total_movement"] for r in res["results"].values()))
        line_color = "#2ec99a" if is_best else "#4f8ef7"
        
        # Plot trajectory with jump detection
        jump_idx = data.get("jump_index")
        
        if jump_idx is not None and 0 <= jump_idx < len(seq) - 1:
            # Segment 1
            ax.plot(seq[:jump_idx + 1], steps[:jump_idx + 1], color=line_color, marker="o", markersize=6, linewidth=2, label="Head Travel")
            # Return jump (dashed orange/red)
            ax.plot(seq[jump_idx:jump_idx + 2], steps[jump_idx:jump_idx + 2], color="#f0a23a", linestyle="--", linewidth=2.2, label="Return Jump (No Service)")
            # Segment 2
            ax.plot(seq[jump_idx + 1:], steps[jump_idx + 1:], color=line_color, marker="o", markersize=6, linewidth=2)
        else:
            ax.plot(seq, steps, color=line_color, marker="o", markersize=6, linewidth=2, label="Head Travel")
            
        # Annotate initial head
        ax.scatter([seq[0]], [steps[0]], color="#ffffff", s=90, zorder=5, edgecolor="#1678ff", linewidth=2)
        ax.text(seq[0] + 4, steps[0], f"Start ({seq[0]})", color="#ffffff", fontsize=9, fontweight="bold", va="center")
        
        # Invert y-axis so step 0 is at top
        ax.invert_yaxis()
        ax.set_xlim(-5, size + 5)
        ax.set_ylim(len(seq) - 0.5, -0.5)
        
        title_suffix = " ★ OPTIMAL (208 cyl)" if is_best else f" ({data['total_movement']} cyl)"
        ax.set_title(f"{alg} Trajectory{title_suffix}", color="#f0f4fc", fontsize=12, fontweight="bold", pad=8)
        ax.set_xlabel("Cylinder Number (0..199)", color="#acc1e7", fontsize=9)
        ax.set_ylabel("Step Sequence", color="#acc1e7", fontsize=9)
        ax.tick_params(colors="#8ca6d4", labelsize=8)
        ax.grid(True, linestyle=":", alpha=0.3, color="#6496e2")
        
        # Sub-caption
        ax.text(0.03, 0.05, f"Total Movement: {data['total_movement']} cyl | Avg Seek: {data['avg_seek']} cyl", 
                transform=ax.transAxes, color="#ffffff", fontsize=8.5,
                bbox=dict(boxstyle="round,pad=0.3", facecolor="#142240", edgecolor="#2680ff", alpha=0.8))
        
        if idx == 0:
            ax.legend(loc="lower right", facecolor="#142240", edgecolor="#6496e2", fontsize=8, labelcolor="#ffffff")

    plt.suptitle("Disk Head Trajectory Profiles (Queue=[98,183,37,122,14,124,65,67], Head=53, Left)", 
                 color="#ffffff", fontsize=14, fontweight="bold", y=0.995)
    plt.tight_layout()
    out_path = OUTPUT_DIR / "disk_trajectories.png"
    plt.savefig(out_path, facecolor=fig.get_facecolor(), edgecolor="none")
    plt.close(fig)
    print(f"Generated: {out_path}")


# 2. Comparative Bar Chart (Total Movement & Avg Seek)
def generate_comparison_bar_chart():
    reqs = [98, 183, 37, 122, 14, 124, 65, 67]
    head = 53
    size = 200
    res = compare_all_disk(reqs, head=head, size=size, direction="left", count_jump=True, ms_per_cyl=1.0)
    
    algorithms = ["FCFS", "SSTF", "SCAN", "C-SCAN", "LOOK", "C-LOOK"]
    movements = [res["results"][a]["total_movement"] for a in algorithms]
    avg_seeks = [res["results"][a]["avg_seek"] for a in algorithms]
    
    fig, ax1 = plt.subplots(figsize=(10, 5.5), dpi=200)
    fig.patch.set_facecolor("#08101a")
    ax1.set_facecolor("#0d1829")
    
    x = np.arange(len(algorithms))
    width = 0.55
    
    colors = ["#2ec99a" if m == min(movements) else "#4f8ef7" for m in movements]
    bars = ax1.bar(x, movements, width, color=colors, edgecolor="#ffffff", linewidth=0.8, alpha=0.9)
    
    ax1.set_title("Benchmark Comparison: Head Movement by Disk Scheduling Algorithm", color="#f0f4fc", fontsize=13, fontweight="bold", pad=15)
    ax1.set_xlabel("Algorithm", color="#acc1e7", fontsize=11, labelpad=10)
    ax1.set_ylabel("Total Head Travel (Cylinders)", color="#acc1e7", fontsize=11, labelpad=10)
    ax1.set_xticks(x)
    ax1.set_xticklabels(algorithms, color="#f0f4fc", fontsize=10, fontweight="bold")
    ax1.tick_params(colors="#8ca6d4")
    ax1.grid(axis="y", linestyle="--", alpha=0.25, color="#6496e2")
    
    for bar, m, a in zip(bars, movements, avg_seeks):
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 12,
            f"{m} cyl\n(avg {a})",
            ha="center",
            va="bottom",
            color="#ffffff",
            fontsize=9.5,
            fontweight="bold"
        )
        
    ax1.set_ylim(0, max(movements) * 1.18)
    
    plt.tight_layout()
    out_path = OUTPUT_DIR / "disk_comparison_bars.png"
    plt.savefig(out_path, facecolor=fig.get_facecolor(), edgecolor="none")
    plt.close(fig)
    print(f"Generated: {out_path}")


# 3. HDD Mechanical Architecture Diagram
def generate_hdd_diagram():
    fig, ax = plt.subplots(figsize=(10, 5), dpi=200)
    fig.patch.set_facecolor("#08101a")
    ax.set_facecolor("#0d1829")
    
    # Draw Platters (ellipses)
    from matplotlib.patches import Ellipse, Rectangle, Polygon, FancyBboxPatch
    
    for y_offset in [0.72, 0.47, 0.22]:
        # Platter disc
        platter = Ellipse((0.35, y_offset), 0.45, 0.22, angle=0, facecolor="#182c4d", edgecolor="#4f8ef7", linewidth=2, alpha=0.85)
        ax.add_patch(platter)
        # Inner spindle hole
        hole = Ellipse((0.35, y_offset), 0.08, 0.04, angle=0, facecolor="#08101a", edgecolor="#8ca6d4", linewidth=1.5)
        ax.add_patch(hole)
        # Concentric track rings
        track1 = Ellipse((0.35, y_offset), 0.32, 0.16, angle=0, fill=False, edgecolor="#2ec99a", linestyle=":", linewidth=1.2, alpha=0.7)
        track2 = Ellipse((0.35, y_offset), 0.22, 0.11, angle=0, fill=False, edgecolor="#f0a23a", linestyle="--", linewidth=1.2, alpha=0.7)
        ax.add_patch(track1)
        ax.add_patch(track2)
        
    # Vertical Spindle Axis
    ax.plot([0.35, 0.35], [0.15, 0.85], color="#8ca6d4", linewidth=5, solid_capstyle="round")
    
    # Actuator & Arm Assembly
    # Actuator pivot
    ax.scatter([0.75], [0.47], color="#f0a23a", s=320, edgecolor="#ffffff", linewidth=2, zorder=5)
    ax.text(0.75, 0.53, "Actuator\nMotor", color="#ffffff", fontsize=9, fontweight="bold", ha="center")
    
    # Arm extensions to platters
    for y_offset in [0.72, 0.47, 0.22]:
        ax.plot([0.75, 0.42], [0.47, y_offset], color="#acc1e7", linewidth=3)
        # Read/Write Head tip
        ax.scatter([0.42], [y_offset], color="#f08a8a", s=80, edgecolor="#ffffff", linewidth=1.5, zorder=6)
        
    ax.text(0.42, 0.79, "Read/Write Head\n(Flying ~3nm)", color="#f08a8a", fontsize=8.5, fontweight="bold", ha="center")
    ax.text(0.35, 0.91, "Cylinder\n(Vertically Aligned Tracks)", color="#2ec99a", fontsize=9, fontweight="bold", ha="center")
    ax.text(0.12, 0.47, "Magnetic\nPlatters", color="#4f8ef7", fontsize=10, fontweight="bold", ha="center")
    
    # Mathematical latency annotation box
    ax.text(0.72, 0.16, "Access Time = Seek Time + Rotational Latency + Transfer Time\n• Seek Time: Arm moves to cylinder (Largest component ~3-10ms)\n• Rotational Latency: Platter spins target sector under head\n• Transfer Time: Data stream to disk controller buffer",
            fontsize=8.5, color="#ffffff", va="center", ha="center",
            bbox=dict(boxstyle="round,pad=0.5", facecolor="#142240", edgecolor="#4f8ef7", alpha=0.9))
            
    ax.set_xlim(0, 1)
    ax.set_ylim(0.05, 1.0)
    ax.axis("off")
    ax.set_title("Hard Disk Drive (HDD) Physical Architecture & Mechanical Latencies", color="#f0f4fc", fontsize=12, fontweight="bold", pad=10)
    
    plt.tight_layout()
    out_path = OUTPUT_DIR / "disk_architecture.png"
    plt.savefig(out_path, facecolor=fig.get_facecolor(), edgecolor="none")
    plt.close(fig)
    print(f"Generated: {out_path}")

if __name__ == "__main__":
    generate_trajectory_chart()
    generate_comparison_bar_chart()
    generate_hdd_diagram()
