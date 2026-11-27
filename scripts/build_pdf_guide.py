"""build_pdf_guide.py - Compiles an authoritative academic PDF guide for OSRM & Disk Scheduling."""

import base64
import os
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

def get_base64_image(path: Path) -> str:
    if not path.exists():
        return ""
    with open(path, "rb") as f:
        data = base64.b64encode(f.read()).decode("utf-8")
    return f"data:image/png;base64,{data}"

def generate_pdf():
    chart_trajectories = get_base64_image(PROJECT_ROOT / "output/charts/disk_trajectories.png")
    chart_comparison = get_base64_image(PROJECT_ROOT / "output/charts/disk_comparison_bars.png")
    chart_arch = get_base64_image(PROJECT_ROOT / "output/charts/disk_architecture.png")

    html_template = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>OS Resource Manager Simulator & Disk Scheduling Technical Guide</title>
  <style>
    @page {
      size: A4;
      margin: 16mm 15mm 16mm 15mm;
      @bottom-right {
        content: counter(page);
      }
    }
    
    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }
    
    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      font-size: 10pt;
      line-height: 1.5;
      color: #1a2333;
      background: #ffffff;
    }
    
    .page-break {
      page-break-after: always;
    }
    
    /* Cover Page */
    .cover-page {
      height: 96vh;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      padding: 30px 10px;
    }
    
    .badge {
      display: inline-block;
      padding: 6px 14px;
      font-size: 8.5pt;
      font-weight: 700;
      letter-spacing: 1px;
      text-transform: uppercase;
      border-radius: 6px;
      background: #e6f0ff;
      color: #0b57d0;
      border: 1px solid #c2e7ff;
    }
    
    .cover-title {
      font-size: 26pt;
      font-weight: 800;
      line-height: 1.2;
      color: #08101a;
      margin-top: 20px;
      margin-bottom: 12px;
    }
    
    .cover-subtitle {
      font-size: 12pt;
      font-weight: 400;
      color: #444746;
      line-height: 1.5;
    }
    
    .meta-card {
      background: #f8fafc;
      border: 1px solid #e2e8f0;
      border-radius: 12px;
      padding: 20px;
      margin-top: 30px;
    }
    
    .meta-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      row-gap: 10px;
      font-size: 9.5pt;
    }
    
    .meta-label {
      font-weight: 600;
      color: #64748b;
    }
    
    .meta-value {
      font-weight: 700;
      color: #0f172a;
    }
    
    /* Headings */
    h1 {
      font-size: 16pt;
      font-weight: 800;
      color: #0f172a;
      margin-top: 20px;
      margin-bottom: 12px;
      border-bottom: 2px solid #0b57d0;
      padding-bottom: 5px;
    }
    
    h2 {
      font-size: 12pt;
      font-weight: 700;
      color: #1e293b;
      margin-top: 16px;
      margin-bottom: 8px;
    }
    
    h3 {
      font-size: 10.5pt;
      font-weight: 700;
      color: #334155;
      margin-top: 12px;
      margin-bottom: 6px;
    }
    
    p {
      margin-bottom: 10px;
      text-align: justify;
    }
    
    ul, ol {
      margin-left: 20px;
      margin-bottom: 12px;
    }
    
    li {
      margin-bottom: 4px;
    }
    
    /* Tables */
    table {
      width: 100%;
      border-collapse: collapse;
      margin: 12px 0 16px 0;
      font-size: 9pt;
    }
    
    th, td {
      padding: 6px 9px;
      text-align: left;
      border: 1px solid #cbd5e1;
    }
    
    th {
      background-color: #f1f5f9;
      font-weight: 700;
      color: #0f172a;
    }
    
    tr:nth-child(even) {
      background-color: #f8fafc;
    }
    
    .best-highlight {
      background-color: #dcfce7 !important;
      font-weight: 700;
      color: #15803d;
    }
    
    /* Callouts */
    .callout {
      border-left: 4px solid #0b57d0;
      background: #f0f7ff;
      padding: 10px 14px;
      border-radius: 0 8px 8px 0;
      margin: 12px 0;
      font-size: 9.5pt;
    }
    
    .callout-warning {
      border-left: 4px solid #f59e0b;
      background: #fefce8;
    }
    
    .callout-success {
      border-left: 4px solid #10b981;
      background: #f0fdf4;
    }
    
    .callout-title {
      font-weight: 700;
      margin-bottom: 4px;
      color: #0f172a;
    }
    
    /* Code Blocks */
    pre, code {
      font-family: "Consolas", "Courier New", monospace;
      font-size: 8.5pt;
      background: #f1f5f9;
      border-radius: 4px;
      padding: 2px 4px;
    }
    
    pre {
      padding: 10px;
      margin: 10px 0;
      overflow-x: auto;
      border: 1px solid #cbd5e1;
      line-height: 1.4;
      background: #0f172a;
      color: #f8fafc;
      border-radius: 6px;
    }
    
    /* Figures */
    .figure-container {
      text-align: center;
      margin: 14px 0;
    }
    
    .figure-img {
      max-width: 98%;
      border-radius: 6px;
      border: 1px solid #cbd5e1;
    }
    
    .figure-caption {
      font-size: 8pt;
      color: #64748b;
      margin-top: 5px;
      font-style: italic;
    }
    
    .algo-card {
      border: 1px solid #e2e8f0;
      border-radius: 8px;
      padding: 12px;
      margin-bottom: 12px;
      background: #ffffff;
    }
    
    .algo-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 6px;
      border-bottom: 1px solid #f1f5f9;
      padding-bottom: 4px;
    }
  </style>
</head>
<body>

  <!-- ==================== COVER PAGE ==================== -->
  <div class="cover-page page-break">
    <div>
      <span class="badge">ENSC-351 · Operating Systems Laboratory</span>
      <h1 class="cover-title">OS Resource Manager Simulator<br><span style="font-size: 19pt; font-weight: 600; color: #0b57d0;">(osrm) Architecture & Disk Scheduling Guide</span></h1>
      <p class="cover-subtitle">
        A Comprehensive Technical Reference on Multi-Resource Operating System Simulation,
        Mechanical Hard Disk Latency Modeling, and Head Scheduling Algorithms.
      </p>
    </div>

    <div style="text-align: center; margin: 15px 0;">
      <img src="__CHART_COMPARISON__" style="max-width: 88%; border-radius: 8px; border: 1px solid #cbd5e1;">
    </div>

    <div class="meta-card">
      <div class="meta-grid">
        <div><span class="meta-label">Course:</span> <span class="meta-value">Operating Systems Laboratory (ENSC-351)</span></div>
        <div><span class="meta-label">Degree / Semester:</span> <span class="meta-value">B.Tech, Semester V</span></div>
        <div><span class="meta-label">Author / Student:</span> <span class="meta-value">Aritra Kundu</span></div>
        <div><span class="meta-label">Department:</span> <span class="meta-value">Computer Science & Engineering</span></div>
        <div><span class="meta-label">Core Tech Stack:</span> <span class="meta-value">Python 3 (Standard Library) + Bash</span></div>
        <div><span class="meta-label">Front-end Engine:</span> <span class="meta-value">Vanilla HTML5 + Canvas 2D (100% Offline)</span></div>
        <div><span class="meta-label">Repository:</span> <span class="meta-value">github.com/ARITRAKUNDU07/disk-scheduling-visualizer</span></div>
        <div><span class="meta-label">Date of Publication:</span> <span class="meta-value">November 2026</span></div>
      </div>
    </div>
  </div>

  <!-- ==================== CHAPTER 1: PROJECT OVERVIEW ==================== -->
  <h1>1. Executive Summary & Project Architecture</h1>
  
  <p>
    The <strong>OS Resource Manager Simulator (osrm)</strong> is an integrated, production-grade academic capstone project developed for the <em>Operating Systems Laboratory (ENSC-351)</em> curriculum. The simulator unifies four pivotal resource management domains of modern operating systems into a cohesive analytical workbench:
  </p>

  <ul>
    <li><strong>Disk Head Scheduling:</strong> FCFS, SSTF, SCAN, C-SCAN, LOOK, and C-LOOK with return-jump accounting and seek latency calculations.</li>
    <li><strong>CPU Core Scheduling:</strong> FCFS, Shortest Job First (SJF Non-preemptive), Shortest Remaining Time First (SRTF Preemptive), Round Robin (RR with configurable quantum), and Non-preemptive Priority.</li>
    <li><strong>Virtual Memory Page Replacement:</strong> FIFO, Least Recently Used (LRU), Optimal (MIN), and empirical proof of Belady's Anomaly.</li>
    <li><strong>Deadlock Avoidance:</strong> Dijkstra's Banker's Algorithm featuring safety vector analysis and transactional resource request evaluation.</li>
  </ul>

  <h2>1.1 Architectural Philosophy: Strict Decoupling & Offline Autonomy</h2>
  <div class="callout">
    <div class="callout-title">Core Design Principles</div>
    <strong>1. Pure Python 3 Core:</strong> All algorithmic computations, mathematical modeling, metrics computation, and validators reside in <code>core/</code>. Algorithms are pure, deterministic functions returning strongly-typed dataclasses (e.g. <code>DiskResult</code>).<br>
    <strong>2. Dual Front-End Interfaces:</strong> Both the <em>Peak Glow Canvas Web Dashboard</em> and the <em>Interactive ANSI Terminal Menu</em> interface with the exact same underlying core functions.<br>
    <strong>3. Zero External Front-End Dependencies:</strong> The web interface contains no React, Tailwind, NPM, Node build steps, CDN links, or external fonts. Every chart, halo, and particle trace is drawn by hand using the native HTML5 Canvas 2D API.<br>
    <strong>4. Zero Heavy Backend Frameworks:</strong> The HTTP server is built entirely upon Python's built-in <code>http.server.ThreadingHTTPServer</code>, binding strictly to loopback (<code>127.0.0.1</code>).
  </div>

  <h2>1.2 Directory Layout & Subsystem Roles</h2>
  <pre>osrm/
├── main.py                      # Master Entry Point (--web, --cli, --port N)
├── run.sh                       # Unified Bash launcher (interactive / headless)
├── setup.sh                     # Dependency verifier & environment initializer
├── serve.sh                     # Web server daemon with automatic browser dispatch
├── run_tests.sh                 # Test runner with assertion reporting
├── sysinfo.sh                   # Linux kernel & hardware telemetry probe
├── collect_logs.sh              # Subsystem activity log analyzer
├── core/                        # PURE ALGORITHMIC ENGINE
│   ├── disk_scheduling.py       # FCFS, SSTF, SCAN, C-SCAN, LOOK, C-LOOK
│   ├── cpu_scheduling.py        # FCFS, SJF, SRTF, RR, Priority
│   ├── page_replacement.py      # FIFO, LRU, Optimal, Belady's Anomaly
│   ├── deadlock.py              # Banker's Safety & Resource Request
│   ├── metrics.py               # Mean, turnaround, waiting, ratios
│   ├── validators.py            # Rigorous boundary & format assertion guards
│   ├── logger.py                # Structured activity logging
│   └── serialization.py         # Dataclass -> JSON dictionary serialization
├── web/                         # LOCAL HTTP API & STATIC ASSETS
│   ├── server.py                # ThreadingHTTPServer with rate/payload guards
│   ├── api.py                   # REST routing table
│   └── static/                  # Vanilla HTML, CSS Tokens, Canvas ES Modules
└── docs/ & output/              # Reports, documentation & high-resolution figures</pre>

  <div class="page-break"></div>

  <!-- ==================== CHAPTER 2: DISK SCHEDULING THEORY ==================== -->
  <h1>2. Deep Dive: Mechanical Disk Storage & Head Scheduling</h1>
  
  <p>
    In secondary storage systems based on magnetic Hard Disk Drives (HDDs), I/O operations involve physical moving components. Because mechanical motion is orders of magnitude slower than electronic semiconductor speeds (milliseconds versus nanoseconds), the disk subsystem is the primary I/O bottleneck in computer systems.
  </p>

  <h2>2.1 Anatomy of a Hard Disk Drive (HDD)</h2>
  <p>
    An HDD comprises multiple flat circular disks called <strong>platters</strong> coated with a magnetic medium on both sides, mounted on a central <strong>spindle</strong> that rotates at constant angular velocity (commonly 5,400, 7,200, 10,000, or 15,000 RPM).
  </p>

  <div class="figure-container">
    <img src="__CHART_ARCH__" class="figure-img">
    <div class="figure-caption">Figure 2.1: Physical Architecture of an HDD and Component Latency Breakdown</div>
  </div>

  <ul>
    <li><strong>Tracks:</strong> Platters are logically partitioned into concentric circular rings called tracks.</li>
    <li><strong>Sectors:</strong> Each track is subdivided into sectors (traditionally 512 bytes, or 4096 bytes for Advanced Format). A sector is the smallest unit of physical data transfer.</li>
    <li><strong>Cylinder:</strong> The set of all tracks residing at the exact same radial distance from the spindle across all platter surfaces is known as a <strong>cylinder</strong>. A disk with N tracks per surface has cylinders labeled 0 through N-1.</li>
    <li><strong>Read/Write Heads:</strong> An actuator arm holds read/write heads positioned approximately 3 nm above each platter surface on a hydrodynamic air cushion. Because all heads are mechanically attached to a single rigid actuator assembly, all heads move across cylinders simultaneously.</li>
  </ul>

  <h2>2.2 Mathematical Modeling of Disk Access Latency</h2>
  <p>
    The total time required to service a disk read or write request is governed by three distinct mechanical and electronic phases:
  </p>
  
  <div class="callout callout-warning">
    <div class="callout-title">Disk Access Time Formula</div>
    <strong>Total Access Time = Seek Time + Rotational Latency + Transfer Time</strong>
  </div>

  <ol>
    <li>
      <strong>Seek Time:</strong> The time required for the mechanical actuator arm to accelerate, travel across the platter, and settle over the target cylinder. Seek time is typically <strong>3 to 10 ms</strong> and is by far the dominant component of disk latency.
    </li>
    <li>
      <strong>Rotational Latency:</strong> Once the head arrives at the correct cylinder, the system must wait for the target sector to rotate underneath the head. On average, the disk rotates half a revolution:
      <br>
      <code>Average Rotational Delay = 60,000 / (2 * RPM) ms</code>
      <br>
      For a 7,200 RPM drive, this delay equals approximately <strong>4.17 ms</strong>.
    </li>
    <li>
      <strong>Transfer Time:</strong> The time required to electronically read or write the data bits as the sector sweeps beneath the head (typically fractions of a millisecond).
    </li>
  </ol>

  <p>
    <strong>Core Engineering Objective:</strong> Because rotational latency and transfer rate are fixed physical constants governed by the spindle motor, the Operating System's only software lever to minimize I/O latency is <strong>Disk Head Scheduling</strong>: reordering pending cylinder requests in the I/O queue to minimize total actuator arm travel (total cylinders traveled).
  </p>

  <div class="page-break"></div>

  <!-- ==================== CHAPTER 3: THE 6 ALGORITHMS ==================== -->
  <h1>3. The Six Disk Scheduling Algorithms</h1>

  <div class="algo-card">
    <div class="algo-header">
      <h3>1. First-Come, First-Served (FCFS)</h3>
      <span class="badge" style="background:#fee2e2; color:#b91c1c; border-color:#fca5a5;">Baseline / Unoptimized</span>
    </div>
    <p>
      <strong>Principle:</strong> Services I/O requests strictly in the chronological order of their arrival in the queue, identical to a standard FIFO queue.
    </p>
    <p>
      <strong>Advantages:</strong> Completely fair; zero algorithmic overhead; absolute guarantee against starvation. Every process is serviced eventually.
    </p>
    <p>
      <strong>Disadvantages:</strong> Highly inefficient. The actuator arm wildly oscillates back and forth across outer and inner cylinders (the "wild swings" phenomenon), maximizing total head travel and degrading system I/O throughput.
    </p>
  </div>

  <div class="algo-card">
    <div class="algo-header">
      <h3>2. Shortest Seek Time First (SSTF)</h3>
      <span class="badge" style="background:#fef3c7; color:#b45309; border-color:#fde68a;">Greedy Heuristic</span>
    </div>
    <p>
      <strong>Principle:</strong> Selects the pending request that requires the least actuator movement from the current head position:
      <br><code>Next Request = argmin |request - current_head|</code>
    </p>
    <p>
      <strong>Advantages:</strong> Substantially reduces average seek time compared to FCFS; easy to implement with a priority queue.
    </p>
    <p>
      <strong>Disadvantages:</strong> <em>Starvation / Indefinite Postponement.</em> If new requests continuously arrive near the current head position, distant requests located at the platter edges will never be serviced.
    </p>
  </div>

  <div class="algo-card">
    <div class="algo-header">
      <h3>3. SCAN ("Elevator" Algorithm)</h3>
      <span class="badge" style="background:#e0f2fe; color:#0369a1; border-color:#bae6fd;">Directional Sweep</span>
    </div>
    <p>
      <strong>Principle:</strong> Mimics an elevator in a building. The disk arm begins at the current head position and moves in a designated direction (e.g. towards cylinder 0), servicing all requests in that path until it reaches the physical boundary of the disk (0). It then reverses direction and sweeps across to the opposite boundary (N-1), servicing requests along the return path.
    </p>
    <p>
      <strong>Advantages:</strong> Completely eliminates starvation; provides an upper bound on waiting times equal to approximately two full disk sweeps (2 * size).
    </p>
    <p>
      <strong>Disadvantages:</strong> Wasted travel to cylinder 0 even if no request exists there; favors requests located near the turnaround boundaries over middle requests.
    </p>
  </div>

  <div class="algo-card">
    <div class="algo-header">
      <h3>4. Circular SCAN (C-SCAN)</h3>
      <span class="badge" style="background:#f3e8ff; color:#7e22ce; border-color:#e9d5ff;">Uniform Wait Time</span>
    </div>
    <p>
      <strong>Principle:</strong> Modifies SCAN to provide a more uniform waiting time distribution. The arm sweeps in one direction only (e.g. downward to 0), servicing requests. Upon reaching cylinder 0, it immediately jumps to the opposite physical boundary (N-1) <em>without servicing any requests along the return jump</em>, and resumes sweeping downward.
    </p>
    <p>
      <strong>Return Jump Accounting:</strong> In <code>osrm</code>, the fast return jump from 0 to N-1 is counted in mechanical travel by default, as the physical actuator motor must move that distance.
    </p>
    <p>
      <strong>Advantages:</strong> Treats cylinders as a circular list; prevents cylinder clustering where requests just serviced wait the longest.
    </p>
  </div>

  <div class="algo-card">
    <div class="algo-header">
      <h3>5. LOOK</h3>
      <span class="badge" style="background:#dcfce7; color:#15803d; border-color:#86efac;">Practical Optimal</span>
    </div>
    <p>
      <strong>Principle:</strong> An optimization of SCAN. The arm travels in the designated direction only as far as the <em>last pending request</em> in that direction. As soon as no further requests exist ahead, it immediately reverses direction without traveling all the way to physical boundary 0 or N-1.
    </p>
    <p>
      <strong>Advantages:</strong> Eliminates all wasted boundary travel. In almost all real workloads, LOOK yields the lowest total seek travel among fair algorithms.
    </p>
  </div>

  <div class="algo-card">
    <div class="algo-header">
      <h3>6. Circular LOOK (C-LOOK)</h3>
      <span class="badge" style="background:#ecfdf5; color:#047857; border-color:#6ee7b7;">Circular Optimized</span>
    </div>
    <p>
      <strong>Principle:</strong> An optimization of C-SCAN. The arm moves in one direction servicing requests up to the extreme pending request in that direction, then jumps directly to the extreme pending request at the opposite end, without traveling to cylinder 0 or N-1.
    </p>
    <p>
      <strong>Advantages:</strong> Delivers the fairness and uniform distribution of C-SCAN while shaving off unnecessary boundary traversal.
    </p>
  </div>

  <div class="page-break"></div>

  <!-- ==================== CHAPTER 4: BENCHMARK TRACE & VERIFICATION ==================== -->
  <h1>4. Benchmark Trace & Mathematical Comparison</h1>

  <p>
    To evaluate and verify the algorithms under standardized academic conditions, all 6 algorithms were executed on the mandatory capstone benchmark workload:
  </p>
  
  <div class="callout">
    <div class="callout-title">Standard Benchmark Parameters</div>
    <strong>Request Queue:</strong> <code>[98, 183, 37, 122, 14, 124, 65, 67]</code> (8 requests)<br>
    <strong>Initial Head Position:</strong> <code>53</code><br>
    <strong>Disk Size:</strong> <code>200</code> cylinders (0 .. 199)<br>
    <strong>Initial Movement Direction:</strong> <code>Left</code> (towards cylinder 0)<br>
    <strong>Seek Rate:</strong> <code>1.0 ms / cylinder</code> (Total Travel in cylinders = Seek Time in ms)<br>
    <strong>Count Return Jump:</strong> <code>True</code>
  </div>

  <h2>4.1 Performance Comparison Matrix</h2>
  <table>
    <thead>
      <tr>
        <th>Algorithm</th>
        <th>Service Order Sequence</th>
        <th>Total Travel</th>
        <th>Avg Seek</th>
        <th>Seek Time</th>
        <th>Starvation Risk</th>
        <th>Boundary Traversal</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>FCFS</strong></td>
        <td>53 → 98 → 183 → 37 → 122 → 14 → 124 → 65 → 67</td>
        <td>640 cyl</td>
        <td>80.00 cyl</td>
        <td>640.0 ms</td>
        <td>None (FIFO)</td>
        <td>No</td>
      </tr>
      <tr>
        <td><strong>SSTF</strong></td>
        <td>53 → 65 → 67 → 37 → 14 → 98 → 122 → 124 → 183</td>
        <td>236 cyl</td>
        <td>29.50 cyl</td>
        <td>236.0 ms</td>
        <td>High (Greedy)</td>
        <td>No</td>
      </tr>
      <tr>
        <td><strong>SCAN</strong></td>
        <td>53 → 37 → 14 → <strong>0</strong> → 65 → 67 → 98 → 122 → 124 → 183</td>
        <td>236 cyl</td>
        <td>29.50 cyl</td>
        <td>236.0 ms</td>
        <td>None (Fair)</td>
        <td>Hits 0</td>
      </tr>
      <tr>
        <td><strong>C-SCAN</strong></td>
        <td>53 → 37 → 14 → <strong>0</strong> ⇒ <strong>199</strong> → 183 → 124 → 122 → 98 → 67 → 65</td>
        <td>386 cyl</td>
        <td>48.25 cyl</td>
        <td>386.0 ms</td>
        <td>None (Uniform)</td>
        <td>Hits 0 & 199 (Jump)</td>
      </tr>
      <tr class="best-highlight">
        <td><strong>LOOK ★</strong></td>
        <td>53 → 37 → 14 → 65 → 67 → 98 → 122 → 124 → 183</td>
        <td>208 cyl</td>
        <td>26.00 cyl</td>
        <td>208.0 ms</td>
        <td>None (Fair)</td>
        <td>No (Reverses at 14)</td>
      </tr>
      <tr>
        <td><strong>C-LOOK</strong></td>
        <td>53 → 37 → 14 ⇒ 183 → 124 → 122 → 98 → 67 → 65</td>
        <td>326 cyl</td>
        <td>40.75 cyl</td>
        <td>326.0 ms</td>
        <td>None (Uniform)</td>
        <td>No (Jumps 14 → 183)</td>
      </tr>
    </tbody>
  </table>

  <h2>4.2 Space-Time Head Trajectory Profiles</h2>
  <div class="figure-container">
    <img src="__CHART_TRAJECTORIES__" class="figure-img">
    <div class="figure-caption">Figure 4.1: Comparative Head Trajectories. Inverted Y-axis shows sequence progression from top to bottom. Dashed orange lines indicate return jumps.</div>
  </div>

  <h2>4.3 Step-by-Step Mathematical Calculation: LOOK (Optimal)</h2>
  <p>
    LOOK starts at cylinder <strong>53</strong> and moves <strong>Left</strong>. The pending requests to the left are <strong>37</strong> and <strong>14</strong>:
  </p>
  <table>
    <thead>
      <tr><th>Step</th><th>From</th><th>To</th><th>Calculation</th><th>Step Distance</th><th>Cumulative Distance</th></tr>
    </thead>
    <tbody>
      <tr><td>1</td><td>53</td><td>37</td><td>|37 - 53|</td><td>16 cyl</td><td>16 cyl</td></tr>
      <tr><td>2</td><td>37</td><td>14</td><td>|14 - 37|</td><td>23 cyl</td><td>39 cyl</td></tr>
      <tr><td colspan="6" style="text-align:center; font-style:italic; background:#f1f5f9;">No further requests to the left! LOOK immediately reverses rightwards to 65 (avoids cylinder 0).</td></tr>
      <tr><td>3</td><td>14</td><td>65</td><td>|65 - 14|</td><td>51 cyl</td><td>90 cyl</td></tr>
      <tr><td>4</td><td>65</td><td>67</td><td>|67 - 65|</td><td>2 cyl</td><td>92 cyl</td></tr>
      <tr><td>5</td><td>67</td><td>98</td><td>|98 - 67|</td><td>31 cyl</td><td>123 cyl</td></tr>
      <tr><td>6</td><td>98</td><td>122</td><td>|122 - 98|</td><td>24 cyl</td><td>147 cyl</td></tr>
      <tr><td>7</td><td>122</td><td>124</td><td>|124 - 122|</td><td>2 cyl</td><td>149 cyl</td></tr>
      <tr><td>8</td><td>124</td><td>183</td><td>|183 - 124|</td><td>59 cyl</td><td><strong>208 cyl (208.0 ms)</strong></td></tr>
    </tbody>
  </table>

  <p>
    <strong>Analytical Conclusion:</strong> LOOK achieves <strong>208 cylinders</strong>, outperforming SCAN (236 cyl) by exactly 28 cylinders (2 * (14 - 0)), because it eliminated the wasted round-trip to the physical boundary 0.
  </p>

  <div class="page-break"></div>

  <!-- ==================== CHAPTER 5: OTHER SUBSYSTEMS & MANUAL ==================== -->
  <h1>5. Overview of Other OS Resource Management Subsystems</h1>

  <h2>5.1 CPU Core Scheduling Subsystem</h2>
  <p>
    Simulates short-term process scheduling over an arrival timeline. Handles preemptive context switches and idle cycles, rendering animated canvas Gantt charts.
  </p>
  <ul>
    <li><strong>FCFS:</strong> Non-preemptive, subject to the convoy effect where short processes wait behind long bursts.</li>
    <li><strong>SJF (Non-preemptive):</strong> Proven mathematically optimal for minimizing average waiting time.</li>
    <li><strong>SRTF (Preemptive SJF):</strong> Context-switches immediately if a new process arrives with remaining burst time shorter than the currently executing process.</li>
    <li><strong>Round Robin (RR):</strong> Time-sliced quantum execution. Enforces strict fairness; quantum selection balances responsiveness versus context-switching overhead.</li>
    <li><strong>Priority Scheduling:</strong> Dispatches processes based on priority integer weights.</li>
  </ul>

  <h2>5.2 Virtual Memory Page Replacement Subsystem</h2>
  <p>
    Simulates demand paging across a fixed number of physical memory frames (M). Tracks page hits, page faults, and hit ratios, rendering frame residency matrices:
  </p>
  <ul>
    <li><strong>FIFO:</strong> Simple queue replacement; vulnerable to <em>Belady's Anomaly</em> (where allocating more physical page frames causes more page faults).</li>
    <li><strong>LRU:</strong> Replaces the frame that has not been referenced for the longest duration in the past (stack algorithm, immune to Belady's Anomaly).</li>
    <li><strong>Optimal (MIN):</strong> Replaces the page that will not be used for the longest period in future references (theoretical benchmark ceiling).</li>
  </ul>

  <h2>5.3 Banker's Deadlock Avoidance Subsystem</h2>
  <p>
    Implements Edsger Dijkstra's Banker's Algorithm for multi-instance resource systems. Maintains vectors Available[m], and matrices Allocation[n][m], Max[n][m], and derived Need[i][j] = Max[i][j] - Allocation[i][j].
  </p>
  <ul>
    <li><strong>Safety Algorithm:</strong> Determines if a safe execution sequence exists where all processes can terminate without deadlock.</li>
    <li><strong>Resource-Request Algorithm:</strong> Simulates provisional resource allocation for a requesting process and tests the resulting state before granting.</li>
  </ul>

  <h1>6. Quick-Start Execution Manual</h1>
  
  <h2>6.1 Starting the Web Dashboard</h2>
  <pre># From project root directory:
cd "c:\\Users\\Aritra Kundu\\Desktop\\antigravity projects\\disk schedulling visulaise"
python main.py --web --port 8080

# Open in any browser:
http://127.0.0.1:8080</pre>

  <h2>6.2 Starting the Terminal Interactive Menu</h2>
  <pre>python main.py --cli</pre>

  <h2>6.3 Running Automated Test Suite</h2>
  <pre>python -m unittest discover tests</pre>

  <div class="page-break"></div>

  <!-- ==================== CHAPTER 7: VIVA VOCE DEFENSE ==================== -->
  <h1>7. Academic Viva Voce Defense: 10 Critical Q&A</h1>

  <div class="callout">
    <div class="callout-title">Q1: Why is Disk Scheduling needed in an Operating System?</div>
    <strong>Answer:</strong> Hard disk drives rely on physical mechanical arm movement (seek time), which requires 3–10 milliseconds—hundreds of thousands of times slower than RAM or CPU registers. Disk scheduling reorders I/O requests to minimize total mechanical travel of the actuator arm, drastically increasing overall system I/O throughput.
  </div>

  <div class="callout">
    <div class="callout-title">Q2: Why does SSTF suffer from starvation? How does SCAN solve it?</div>
    <strong>Answer:</strong> SSTF is a greedy algorithm that always chooses the request nearest to the head. If new I/O requests keep arriving in the vicinity of the head, distant requests at the platter edges will never be serviced (starvation). SCAN solves this by enforcing a continuous unidirectional sweep across all cylinders, guaranteeing that every pending request is serviced within two sweeps.
  </div>

  <div class="callout">
    <div class="callout-title">Q3: What is the primary difference between SCAN and LOOK?</div>
    <strong>Answer:</strong> SCAN sweeps all the way to the physical disk boundary (0 or N-1) before reversing, regardless of whether a request exists at the boundary. LOOK "looks ahead" and reverses direction immediately after servicing the last pending request in that direction, saving valuable actuator arm travel.
  </div>

  <div class="callout">
    <div class="callout-title">Q4: What is the rationale behind C-SCAN and C-LOOK? Why return jump?</div>
    <strong>Answer:</strong> In standard SCAN, after reversing at a boundary, requests near that boundary have short wait times while requests at the far end wait longest. Circular algorithms (C-SCAN/C-LOOK) only service requests in one direction and perform a fast return jump to the start, providing a statistically uniform waiting-time distribution across all cylinders.
  </div>

  <div class="callout">
    <div class="callout-title">Q5: Should the return jump in C-SCAN and C-LOOK be counted in total head travel?</div>
    <strong>Answer:</strong> Yes. Although no data transfer occurs during the return jump, the physical actuator motor and mechanical arm must physically traverse that distance. Counting the jump reflects actual mechanical wear and physical seek time.
  </div>

  <div class="callout">
    <div class="callout-title">Q6: What is Belady's Anomaly in Virtual Memory Page Replacement?</div>
    <strong>Answer:</strong> Belady's Anomaly is the counter-intuitive phenomenon where increasing the number of physical memory frames results in an <em>increase</em> in the total number of page faults. It occurs in FIFO because FIFO is not a stack algorithm. LRU and Optimal are stack algorithms and are immune to Belady's Anomaly.
  </div>

  <div class="callout">
    <div class="callout-title">Q7: What is the difference between a Safe State and an Unsafe State in Banker's Algorithm?</div>
    <strong>Answer:</strong> A state is Safe if there exists at least one sequence &lt;P1, P2, ..., Pn&gt; such that each process can satisfy its maximum claims using currently available resources plus the resources released by completed processes. An unsafe state is not necessarily a deadlock, but it has the potential to lead to a deadlock.
  </div>

  <div class="callout">
    <div class="callout-title">Q8: How does your web dashboard communicate with the Python core?</div>
    <strong>Answer:</strong> The browser acts strictly as a rendering client. It communicates via asynchronous REST JSON calls (fetch()) to endpoints like /api/disk/run and /api/disk/compare. The Python backend parses the request, executes the pure core function, serializes the dataclass result into JSON, and returns it. Zero algorithmic logic is written in JavaScript.
  </div>

  <div class="callout">
    <div class="callout-title">Q9: Why does your implementation use vanilla Canvas instead of chart libraries?</div>
    <strong>Answer:</strong> To guarantee 100% offline autonomy, zero external network requests, zero CDN dependencies, and zero build toolchain bloat (no node_modules/webpack/Vite). All charts and glow effects are drawn dynamically using standard HTML5 Canvas 2D methods.
  </div>

  <div class="callout">
    <div class="callout-title">Q10: Which disk scheduling algorithm is generally preferred in modern general-purpose OS kernels?</div>
    <strong>Answer:</strong> In modern operating systems, LOOK/C-LOOK variants (or anticipation-based schedulers like the Linux Deadline and BFQ schedulers) are preferred for rotational media because they prevent boundary waste while maintaining high I/O throughput.
  </div>

</body>
</html>
"""

    html_content = html_template.replace("__CHART_TRAJECTORIES__", chart_trajectories)
    html_content = html_content.replace("__CHART_COMPARISON__", chart_comparison)
    html_content = html_content.replace("__CHART_ARCH__", chart_arch)

    html_path = PROJECT_ROOT / "docs" / "osrm_project_and_disk_scheduling_guide.html"
    pdf_path = PROJECT_ROOT / "docs" / "OSRM_Project_and_Disk_Scheduling_Guide.pdf"
    
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"Generated HTML source: {html_path}")

    # Chrome executable lookup
    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    if not Path(chrome_path).exists():
        chrome_path = r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"
    
    cmd = [
        chrome_path,
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path}",
        str(html_path)
    ]
    
    print(f"Compiling PDF via Chrome Headless...")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Chrome error: {result.stderr}")
    else:
        print(f"Successfully compiled PDF: {pdf_path}")
        print(f"File size: {pdf_path.stat().st_size} bytes")

if __name__ == "__main__":
    generate_pdf()
