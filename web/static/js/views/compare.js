/**
 * views/compare.js - All 6 Disk Scheduling Algorithms Comparison View
 * Compares FCFS, SSTF, SCAN, C-SCAN, LOOK, and C-LOOK in a Canvas 2D Bar Chart
 * and a detailed interactive Comparison Table.
 */

import { API } from "../api.js";
import { getAlgorithmColor, renderDiskCompareBarChart } from "../charts.js";
import { createSegmentedControl, showToast } from "../ui.js";

export async function renderCompare(container, router, appState) {
  const params = appState.diskParams;
  let cleanupChart = null;

  container.innerHTML = `
    <div class="compare-view" style="display: flex; flex-direction: column; gap: 20px;">
      <!-- Page Header -->
      <div style="display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-end; gap: 12px;">
        <div>
          <h1 style="font-size: 24px; font-weight: 600; color: #fff;">Algorithm Comparison</h1>
          <p style="color: var(--text-mid); font-size: 13px; margin-top: 4px;">
            Side-by-side benchmark of FCFS, SSTF, SCAN, C-SCAN, LOOK, and C-LOOK on the same disk workload.
          </p>
        </div>
        <span id="compare-best-badge" class="brand-badge" style="font-size: 12.5px; padding: 5px 14px; color: #34d399; border-color: rgba(52, 211, 153, 0.4); background: rgba(52, 211, 153, 0.14);">
          Calculating...
        </span>
      </div>

      <!-- Shared Workload Bar -->
      <div class="glass-panel" style="display: flex; flex-direction: column; gap: 12px; padding: 16px 20px;">
        <div style="display: grid; grid-template-columns: minmax(200px, 2.2fr) minmax(85px, 0.7fr) minmax(85px, 0.7fr) auto auto; gap: 12px; align-items: end;">
          <div class="form-group" style="margin-bottom: 0;">
            <label class="form-label" for="cmp-queue">Request Queue</label>
            <input id="cmp-queue" class="glass-input" type="text" value="${params.requests.join(", ")}">
          </div>
          <div class="form-group" style="margin-bottom: 0;">
            <label class="form-label" for="cmp-head">Initial Head</label>
            <input id="cmp-head" class="glass-input" type="number" min="0" value="${params.head}">
          </div>
          <div class="form-group" style="margin-bottom: 0;">
            <label class="form-label" for="cmp-size">Disk Size</label>
            <input id="cmp-size" class="glass-input" type="number" min="2" value="${params.size}">
          </div>
          <div class="form-group" style="margin-bottom: 0;">
            <label class="form-label">Direction</label>
            <div id="cmp-dir-segmented"></div>
          </div>
          <div style="display: flex; gap: 8px;">
            <button id="btn-cmp-run" class="glass-btn glass-btn-primary">📊 Compare</button>
            <button id="btn-cmp-sample" class="glass-btn glass-btn-sm">Sample</button>
            <button id="btn-cmp-large" class="glass-btn glass-btn-sm">Large</button>
          </div>
        </div>
      </div>

      <!-- Bar Chart Panel -->
      <div class="glass-panel" style="display: flex; flex-direction: column; gap: 12px;">
        <div style="display: flex; justify-content: space-between; align-items: center;">
          <h2 style="font-size: 16px; font-weight: 600; color: #fff;">Total Head Movement Bar Chart</h2>
          <span style="font-size: 12px; color: var(--text-dim);">Hover over bars for full metrics · Lower is better</span>
        </div>
        <div style="position: relative; width: 100%; height: 340px;">
          <canvas id="disk-compare-bar-canvas" style="width: 100%; height: 100%; display: block;"></canvas>
        </div>
      </div>

      <!-- Comparison Table Panel -->
      <div class="glass-panel" style="display: flex; flex-direction: column; gap: 14px;">
        <h2 style="font-size: 16px; font-weight: 600; color: #fff;">Algorithm Performance Table</h2>
        <div class="glass-table-wrapper">
          <table class="glass-table">
            <thead>
              <tr>
                <th>Algorithm</th>
                <th>Total Head Movement</th>
                <th>Average Seek</th>
                <th>Seek Time</th>
                <th>Service Sequence</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody id="cmp-table-tbody">
              <tr><td colspan="6" style="text-align: center; color: var(--text-dim);">Running comparison...</td></tr>
            </tbody>
          </table>
        </div>

        <!-- Qualitative Analysis -->
        <div id="cmp-analysis-box" class="glass-panel-elevated" style="font-size: 13px; line-height: 1.65; color: var(--text-main);">
        </div>
      </div>
    </div>
  `;

  function mountDirection() {
    const dirEl = container.querySelector("#cmp-dir-segmented");
    dirEl.innerHTML = "";
    createSegmentedControl({
      container: dirEl,
      options: [
        { label: "Left ←", value: "left" },
        { label: "Right →", value: "right" },
      ],
      selected: params.direction,
      onSelect: (val) => {
        params.direction = val;
      },
    });
  }
  mountDirection();

  function syncInputs() {
    const qStr = container.querySelector("#cmp-queue").value;
    const hVal = parseInt(container.querySelector("#cmp-head").value, 10);
    const sVal = parseInt(container.querySelector("#cmp-size").value, 10);
    const reqs = qStr
      .split(/[\s,]+/)
      .map((x) => parseInt(x.trim(), 10))
      .filter((x) => !Number.isNaN(x));

    params.requests = reqs;
    params.head = hVal;
    params.size = sVal;
  }

  async function executeCompare() {
    syncInputs();
    try {
      const comp = await API.compareDisk(params);

      // Update optimal badge
      const badge = container.querySelector("#compare-best-badge");
      badge.textContent = `★ Optimal: ${comp.best_algorithms.join(", ")} (${comp.best_movement} cyl)`;

      // Render Canvas Bar Chart
      if (typeof cleanupChart === "function") cleanupChart();
      const canvas = container.querySelector("#disk-compare-bar-canvas");
      cleanupChart = renderDiskCompareBarChart(canvas, comp);

      // Render Comparison Table (preserve canonical algorithm order)
      const tbody = container.querySelector("#cmp-table-tbody");
      tbody.innerHTML = "";

      Object.entries(comp.results).forEach(([alg, res]) => {
        const isBest = comp.best_algorithms.includes(alg);
        const color = getAlgorithmColor(alg);
        const tr = document.createElement("tr");
        if (isBest) {
          tr.style.background = "rgba(52, 211, 153, 0.10)";
        }

        const bestTag = isBest
          ? `<span class="brand-badge" style="margin-left: 8px; color: #34d399; border-color: rgba(52, 211, 153, 0.45); background: rgba(52, 211, 153, 0.16);">★ BEST</span>`
          : "";

        tr.innerHTML = `
          <td style="white-space: nowrap; font-weight: 600;">
            <span class="algo-dot" style="background: ${color}; box-shadow: 0 0 8px ${color}; display: inline-block; vertical-align: middle; margin-right: 8px;"></span>
            <span>${alg}</span>${bestTag}
          </td>
          <td style="font-family: var(--font-mono); font-weight: 700; color: ${isBest ? "#34d399" : "#fff"};">${res.total_movement} cyl</td>
          <td style="font-family: var(--font-mono);">${res.avg_seek} cyl</td>
          <td style="font-family: var(--font-mono);">${res.seek_time_ms} ms</td>
          <td style="font-family: var(--font-mono); font-size: 12px; color: var(--text-mid);">${res.sequence.join(" → ")}</td>
          <td>
            <button class="glass-btn glass-btn-sm btn-open-vis" data-alg="${alg}">Visualise →</button>
          </td>
        `;
        tbody.appendChild(tr);
      });

      tbody.querySelectorAll(".btn-open-vis").forEach((btn) => {
        btn.addEventListener("click", () => {
          params.algorithm = btn.getAttribute("data-alg");
          router.navigate("visualiser");
        });
      });

      // Render Analysis
      const analysisEl = container.querySelector("#cmp-analysis-box");
      analysisEl.innerHTML = comp.analysis
        .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
        .replace(/\n/g, "<br>");
    } catch (_) {
      // Error toast handled by API
    }
  }

  container.querySelector("#btn-cmp-run").addEventListener("click", executeCompare);

  container.querySelector("#btn-cmp-sample").addEventListener("click", async () => {
    const s = await API.getSamples("disk");
    params.requests = s.sample.requests;
    params.head = s.sample.head;
    params.size = s.sample.size;
    params.direction = s.sample.direction || "left";
    params.ms_per_cyl = s.sample.ms_per_cyl || 1.0;

    container.querySelector("#cmp-queue").value = params.requests.join(", ");
    container.querySelector("#cmp-head").value = params.head;
    container.querySelector("#cmp-size").value = params.size;
    mountDirection();
    showToast("Loaded sample dataset (8 requests)", "info");
    await executeCompare();
  });

  container.querySelector("#btn-cmp-large").addEventListener("click", async () => {
    const s = await API.getSamples("disk");
    params.requests = s.large.requests;
    params.head = s.large.head;
    params.size = s.large.size;
    params.direction = s.large.direction || "right";
    params.ms_per_cyl = s.large.ms_per_cyl || 0.8;

    container.querySelector("#cmp-queue").value = params.requests.join(", ");
    container.querySelector("#cmp-head").value = params.head;
    container.querySelector("#cmp-size").value = params.size;
    mountDirection();
    showToast("Loaded large dataset (16 requests)", "info");
    await executeCompare();
  });

  await executeCompare();

  return () => {
    if (typeof cleanupChart === "function") cleanupChart();
  };
}
