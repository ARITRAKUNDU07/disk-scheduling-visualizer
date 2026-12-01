/**
 * views/dashboard.js - Disk Scheduling Executive Overview
 * Features 4 Peak Glow KPI cards:
 *   1. Best Algorithm
 *   2. Total Head Movement
 *   3. Average Seek
 *   4. Seek Time
 * Plus an interactive Optimal Trajectory Preview and quick links to Visualiser & Compare.
 */

import { API } from "../api.js";
import { getAlgorithmColor, renderDiskHeadChart } from "../charts.js";
import { createGlowCard } from "../glowcard.js";
import { showToast } from "../ui.js";

export async function renderDashboard(container, router, appState) {
  const glowCards = [];
  let resizeHandler = null;

  container.innerHTML = `
    <div class="dashboard-view" style="display: flex; flex-direction: column; gap: 24px;">
      <!-- Page Header -->
      <div style="display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-end; gap: 12px;">
        <div>
          <h1 style="font-size: 24px; font-weight: 600; color: #fff;">Disk Scheduling Overview</h1>
          <p style="color: var(--text-mid); font-size: 13px; margin-top: 4px;">
            Real-time head movement telemetry across FCFS, SSTF, SCAN, C-SCAN, LOOK, and C-LOOK.
          </p>
        </div>
        <div style="display: flex; gap: 10px; align-items: center;">
          <button id="dash-btn-visualiser" class="glass-btn glass-btn-primary">▶ Open Visualiser</button>
          <button id="dash-btn-compare" class="glass-btn">📊 Compare All 6</button>
        </div>
      </div>

      <!-- 4 Required KPI Glow Cards -->
      <div id="dashboard-cards-grid" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 20px; justify-items: center;">
        <div class="glass-panel" style="width: 100%; text-align: center; padding: 40px; color: var(--text-mid);">
          Evaluating disk scheduling benchmarks...
        </div>
      </div>

      <!-- Benchmark Preview & Active Parameters -->
      <div style="display: grid; grid-template-columns: minmax(280px, 1fr) minmax(360px, 2fr); gap: 20px; align-items: stretch;">
        <!-- Workload Summary Panel -->
        <div class="glass-panel" style="display: flex; flex-direction: column; justify-content: space-between; gap: 16px;">
          <div>
            <h2 style="font-size: 16px; font-weight: 600; color: #fff; margin-bottom: 12px;">Benchmark Workload</h2>
            <div id="dash-workload-meta" style="display: flex; flex-direction: column; gap: 10px; font-size: 13px;">
              <div style="color: var(--text-dim);">Loading workload details...</div>
            </div>
          </div>

          <div id="dash-ranking-mini" style="display: flex; flex-direction: column; gap: 8px; border-top: 1px solid var(--glass-border); padding-top: 14px;">
          </div>
        </div>

        <!-- Optimal Head Movement Trajectory Preview -->
        <div class="glass-panel" style="display: flex; flex-direction: column; gap: 12px;">
          <div style="display: flex; justify-content: space-between; align-items: center;">
            <div>
              <h2 style="font-size: 16px; font-weight: 600; color: #fff;">Optimal Head Trajectory Preview</h2>
              <p id="dash-preview-subtitle" style="font-size: 12px; color: var(--text-mid); margin-top: 2px;">
                Lowest total cylinder movement across all 6 algorithms
              </p>
            </div>
            <span id="dash-best-pill" class="brand-badge" style="color: #34d399; border-color: rgba(52, 211, 153, 0.4); background: rgba(52, 211, 153, 0.14);">
              Optimal
            </span>
          </div>
          <div style="position: relative; width: 100%; height: 290px;">
            <canvas id="dash-preview-canvas" style="width: 100%; height: 100%; display: block;"></canvas>
          </div>
        </div>
      </div>
    </div>
  `;

  container.querySelector("#dash-btn-visualiser").addEventListener("click", () => router.navigate("visualiser"));
  container.querySelector("#dash-btn-compare").addEventListener("click", () => router.navigate("compare"));

  try {
    const summary = await API.getSummary();
    const d = summary.disk;
    const grid = container.querySelector("#dashboard-cards-grid");
    grid.innerHTML = "";

    const movementsSeries = Object.values(d.all_movements || {});
    const avgSeekSeries = Object.values(d.all_avg_seeks || {});
    const seekTimeSeries = Object.values(d.all_seek_times || {});
    const stepDistances = (d.steps || []).map((s) => s.distance);

    // Card 1: Best Algorithm
    const bestWrap = document.createElement("div");
    bestWrap.style.cursor = "pointer";
    bestWrap.title = "Click to compare all 6 algorithms";
    bestWrap.addEventListener("click", () => router.navigate("compare"));
    grid.appendChild(bestWrap);
    glowCards.push(
      createGlowCard({
        container: bestWrap,
        title: "BEST ALGORITHM",
        status: `Saves ${d.improvement_pct}% vs ${d.worst_algorithm}`,
        value: d.best_algorithm,
        unit: "",
        caption: `Lowest travel among 6 algorithms`,
        accent: "#2ec99a",
        width: 260,
        points: d.sequence,
        isStraight: true,
      })
    );

    // Card 2: Total Head Movement
    const moveWrap = document.createElement("div");
    moveWrap.style.cursor = "pointer";
    moveWrap.title = "Click to animate in Visualiser";
    moveWrap.addEventListener("click", () => {
      if (appState?.diskParams) appState.diskParams.algorithm = d.best_algorithm;
      router.navigate("visualiser");
    });
    grid.appendChild(moveWrap);
    glowCards.push(
      createGlowCard({
        container: moveWrap,
        title: "TOTAL HEAD MOVEMENT",
        status: `${d.best_algorithm} · Head ${d.head}`,
        value: d.total_movement,
        unit: "cyl",
        caption: `Across ${d.request_count} queued requests`,
        accent: "#4f8ef7",
        width: 260,
        points: movementsSeries.length ? movementsSeries : d.sequence,
      })
    );

    // Card 3: Average Seek
    const avgWrap = document.createElement("div");
    avgWrap.style.cursor = "pointer";
    avgWrap.title = "Click to inspect step seek distances";
    avgWrap.addEventListener("click", () => router.navigate("visualiser"));
    grid.appendChild(avgWrap);
    glowCards.push(
      createGlowCard({
        container: avgWrap,
        title: "AVERAGE SEEK",
        status: `${d.request_count} cylinder requests`,
        value: d.avg_seek,
        unit: "cyl",
        caption: `Mean travel per I/O request`,
        accent: "#38bdf8",
        width: 260,
        points: stepDistances.length ? stepDistances : avgSeekSeries,
      })
    );

    // Card 4: Seek Time
    const timeWrap = document.createElement("div");
    timeWrap.style.cursor = "pointer";
    timeWrap.title = "Click to view timing comparison";
    timeWrap.addEventListener("click", () => router.navigate("compare"));
    grid.appendChild(timeWrap);
    glowCards.push(
      createGlowCard({
        container: timeWrap,
        title: "SEEK TIME",
        status: `Rate: ${d.ms_per_cyl} ms/cyl`,
        value: d.seek_time_ms,
        unit: "ms",
        caption: `Estimated actuator travel latency`,
        accent: "#f0a23a",
        width: 260,
        points: seekTimeSeries.length ? seekTimeSeries : d.sequence,
      })
    );

    // Populate Workload Meta
    const metaEl = container.querySelector("#dash-workload-meta");
    metaEl.innerHTML = `
      <div class="meta-row">
        <span style="color: var(--text-dim);">Request Queue</span>
        <span style="font-family: var(--font-mono); color: #fff;">[${d.requests.join(", ")}]</span>
      </div>
      <div class="meta-row">
        <span style="color: var(--text-dim);">Initial Head Position</span>
        <span style="font-family: var(--font-mono); color: #fff;">Cylinder ${d.head}</span>
      </div>
      <div class="meta-row">
        <span style="color: var(--text-dim);">Disk Size</span>
        <span style="font-family: var(--font-mono); color: #fff;">${d.size} cylinders (0–${d.size - 1})</span>
      </div>
      <div class="meta-row">
        <span style="color: var(--text-dim);">Initial Direction</span>
        <span style="font-family: var(--font-mono); color: #fff; text-transform: uppercase;">${d.direction}</span>
      </div>
    `;

    // Populate Mini Ranking
    const rankingEl = container.querySelector("#dash-ranking-mini");
    const sorted = Object.entries(d.all_movements).sort((a, b) => a[1] - b[1]);
    rankingEl.innerHTML = `
      <div style="font-size: 11px; text-transform: uppercase; letter-spacing: 0.6px; color: var(--text-mid); margin-bottom: 4px;">
        Algorithm Ranking (Cylinders)
      </div>
      ${sorted
        .map(([alg, mov], idx) => {
          const color = getAlgorithmColor(alg);
          const pct = Math.max(8, Math.round((mov / Math.max(d.worst_movement, 1)) * 100));
          return `
            <div style="display: flex; align-items: center; gap: 10px; font-size: 12px;">
              <span style="width: 62px; font-weight: 600; color: ${idx === 0 ? "#34d399" : "var(--text-main)"};">${alg}</span>
              <div style="flex: 1; height: 7px; border-radius: 4px; background: rgba(255,255,255,0.08); overflow: hidden;">
                <div style="width: ${pct}%; height: 100%; background: ${color}; border-radius: 4px; box-shadow: 0 0 8px ${color};"></div>
              </div>
              <span style="width: 56px; text-align: right; font-family: var(--font-mono); color: var(--text-mid);">${mov} cyl</span>
            </div>
          `;
        })
        .join("")}
    `;

    // Render Optimal Trajectory Preview Canvas
    const bestResult = d.results[d.best_algorithm];
    container.querySelector("#dash-best-pill").textContent = `★ ${d.best_algorithm} · ${d.total_movement} cyl`;
    container.querySelector("#dash-preview-subtitle").textContent =
      `Service sequence: ${d.sequence.join(" → ")}`;

    const previewCanvas = container.querySelector("#dash-preview-canvas");
    const drawPreview = () => {
      renderDiskHeadChart(previewCanvas, bestResult, d.size, bestResult.steps.length, {
        accent: getAlgorithmColor(d.best_algorithm),
      });
    };
    drawPreview();

    resizeHandler = () => drawPreview();
    window.addEventListener("resize", resizeHandler);
  } catch (err) {
    showToast("Failed to load disk scheduling summary.", "error");
  }

  return () => {
    glowCards.forEach((c) => c.destroy && c.destroy());
    if (resizeHandler) window.removeEventListener("resize", resizeHandler);
  };
}
