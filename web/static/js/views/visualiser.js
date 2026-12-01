/**
 * views/visualiser.js - Interactive Animated Disk Head Movement Visualiser
 * Inputs: Request Queue, Initial Head, Disk Size, Direction, Algorithm
 * Features: Labelled Canvas 2D animated head movement graph with Play, Pause,
 * Step, and Reset controls, accent-coloured lines, and synced step trace table.
 */

import { API } from "../api.js";
import { getAlgorithmColor, renderDiskHeadChart } from "../charts.js";
import { createSegmentedControl, showToast } from "../ui.js";

export async function renderVisualiser(container, router, appState) {
  let algorithms = ["FCFS", "SSTF", "SCAN", "C-SCAN", "LOOK", "C-LOOK"];
  try {
    const meta = await API.getMeta();
    if (meta?.modules?.disk?.algorithms?.length) {
      algorithms = meta.modules.disk.algorithms;
    }
  } catch (_) {
    // Fallback to default algorithm list
  }

  const params = appState.diskParams;
  let activeResult = null;
  let animProgress = 0; // fractional step [0 .. steps.length]
  let isPlaying = false;
  let animSpeed = 1.0; // steps per second multiplier
  let rafId = null;
  let lastFrameTime = 0;
  let resizeHandler = null;
  let directionControlWrap = null;

  container.innerHTML = `
    <div class="visualiser-view" style="display: flex; flex-direction: column; gap: 20px;">
      <!-- Main Studio Grid: Controls | Animated Graph -->
      <div class="visualiser-grid">

        <!-- Left Column: Input Controls -->
        <div class="glass-panel" style="display: flex; flex-direction: column; gap: 14px;">
          <div style="display: flex; justify-content: space-between; align-items: center;">
            <h2 style="font-size: 16px; font-weight: 600; color: #fff;">Simulation Inputs</h2>
            <span class="brand-badge" id="vis-alg-badge">${params.algorithm}</span>
          </div>

          <!-- Algorithm Selector Pills -->
          <div class="form-group" style="margin-bottom: 4px;">
            <label class="form-label">Scheduling Algorithm</label>
            <div id="vis-alg-pills" style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px;"></div>
          </div>

          <div class="form-group" style="margin-bottom: 4px;">
            <label class="form-label" for="input-disk-queue">Request Queue (comma-separated)</label>
            <input id="input-disk-queue" class="glass-input" type="text" value="${params.requests.join(", ")}">
          </div>

          <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px;">
            <div class="form-group" style="margin-bottom: 4px;">
              <label class="form-label" for="input-disk-head">Initial Head</label>
              <input id="input-disk-head" class="glass-input" type="number" min="0" value="${params.head}">
            </div>
            <div class="form-group" style="margin-bottom: 4px;">
              <label class="form-label" for="input-disk-size">Disk Size</label>
              <input id="input-disk-size" class="glass-input" type="number" min="2" value="${params.size}">
            </div>
          </div>

          <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px; align-items: end;">
            <div class="form-group" style="margin-bottom: 4px;">
              <label class="form-label">Direction</label>
              <div id="vis-dir-segmented"></div>
            </div>
            <div class="form-group" style="margin-bottom: 4px;">
              <label class="form-label" for="input-disk-rate">Seek Delay (ms/cyl)</label>
              <input id="input-disk-rate" class="glass-input" type="number" step="0.1" min="0.1" value="${params.ms_per_cyl}">
            </div>
          </div>

          <label style="display: flex; align-items: center; justify-content: space-between; padding: 4px 0; cursor: pointer;">
            <span style="font-size: 12.5px; color: var(--text-mid);">Count Return Jump (C-SCAN / C-LOOK)</span>
            <input id="input-disk-count-jump" type="checkbox" ${params.count_jump ? "checked" : ""} style="cursor: pointer; width: 17px; height: 17px;">
          </label>

          <button id="btn-vis-run" class="glass-btn glass-btn-primary" style="width: 100%; padding: 10px;">
            ⚡ Visualise Head Movement
          </button>

          <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px;">
            <button id="btn-vis-sample" class="glass-btn glass-btn-sm">Sample</button>
            <button id="btn-vis-large" class="glass-btn glass-btn-sm">Large (16)</button>
            <button id="btn-vis-random" class="glass-btn glass-btn-sm">🎲 Random</button>
          </div>
        </div>

        <!-- Right Column: Animated Head Movement Graph & Playback Controls -->
        <div class="glass-panel" style="display: flex; flex-direction: column; gap: 14px;">
          <!-- Graph Header & Playback Bar -->
          <div style="display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px;">
            <div>
              <h2 style="font-size: 16px; font-weight: 600; color: #fff;">Animated Head Movement Graph</h2>
              <div id="vis-step-status" style="font-size: 12.5px; color: var(--text-mid); margin-top: 2px; font-family: var(--font-mono);">
                Ready to animate...
              </div>
            </div>

            <!-- Play / Pause / Step / Reset Controls -->
            <div style="display: flex; flex-wrap: wrap; align-items: center; gap: 8px;">
              <button id="btn-vis-play" class="glass-btn glass-btn-primary glass-btn-sm">▶ Play</button>
              <button id="btn-vis-pause" class="glass-btn glass-btn-sm">⏸ Pause</button>
              <button id="btn-vis-step" class="glass-btn glass-btn-sm">⏭ Step</button>
              <button id="btn-vis-reset" class="glass-btn glass-btn-sm">↺ Reset</button>
              <select id="vis-speed-select" class="glass-select" style="width: auto; padding: 4px 10px; font-size: 12px;" aria-label="Playback Speed">
                <option value="0.6">0.5x</option>
                <option value="1.2" selected>1x</option>
                <option value="2.4">2x</option>
              </select>
            </div>
          </div>

          <!-- Canvas Stage -->
          <div style="position: relative; width: 100%; height: 400px;">
            <canvas id="disk-visualiser-canvas" style="width: 100%; height: 100%; display: block;"></canvas>
          </div>

          <!-- Live Metric Chips -->
          <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 10px;">
            <div class="stat-chip">
              <span class="stat-chip-label">Total Movement</span>
              <span id="vis-stat-movement" class="stat-chip-value">0 cyl</span>
            </div>
            <div class="stat-chip">
              <span class="stat-chip-label">Average Seek</span>
              <span id="vis-stat-avg" class="stat-chip-value">0.0 cyl</span>
            </div>
            <div class="stat-chip">
              <span class="stat-chip-label">Seek Time</span>
              <span id="vis-stat-time" class="stat-chip-value">0.0 ms</span>
            </div>
            <div class="stat-chip">
              <span class="stat-chip-label">Progress</span>
              <span id="vis-stat-progress" class="stat-chip-value">0 / 0</span>
            </div>
          </div>
        </div>

      </div>

      <!-- Step-by-Step Head Movement Trace Table -->
      <div class="glass-panel" style="display: flex; flex-direction: column; gap: 12px;">
        <div style="display: flex; justify-content: space-between; align-items: center;">
          <div>
            <h3 style="font-size: 15px; font-weight: 600; color: #fff;">Step-by-Step Head Movement Trace</h3>
            <span style="font-size: 12px; color: var(--text-dim);">Click any step row to jump the graph directly to that position</span>
          </div>
          <span id="vis-trace-summary" class="brand-badge">0 steps</span>
        </div>
        <div class="glass-table-wrapper" style="max-height: 280px; overflow-y: auto;">
          <table class="glass-table">
            <thead>
              <tr>
                <th>Step</th>
                <th>Transition</th>
                <th>Seek Distance</th>
                <th>Cumulative Travel</th>
                <th>Note</th>
              </tr>
            </thead>
            <tbody id="vis-trace-tbody">
              <tr><td colspan="5" style="text-align: center; color: var(--text-dim);">Run simulation to view trace steps.</td></tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  `;

  // Render Algorithm Pills
  const pillsContainer = container.querySelector("#vis-alg-pills");
  function renderAlgorithmPills() {
    pillsContainer.innerHTML = "";
    algorithms.forEach((alg) => {
      const color = getAlgorithmColor(alg);
      const isSelected = params.algorithm === alg;
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = `algo-pill ${isSelected ? "active" : ""}`;
      btn.style.setProperty("--pill-accent", color);
      btn.innerHTML = `<span class="algo-dot" style="background: ${color}; box-shadow: 0 0 8px ${color};"></span><span>${alg}</span>`;
      btn.addEventListener("click", async () => {
        params.algorithm = alg;
        renderAlgorithmPills();
        await executeRun(true);
      });
      pillsContainer.appendChild(btn);
    });
    const badge = container.querySelector("#vis-alg-badge");
    const color = getAlgorithmColor(params.algorithm);
    badge.textContent = params.algorithm;
    badge.style.color = color;
    badge.style.borderColor = `${color}66`;
    badge.style.background = `${color}22`;
  }
  renderAlgorithmPills();

  // Setup Direction Segmented Control
  function mountDirectionControl() {
    const dirEl = container.querySelector("#vis-dir-segmented");
    dirEl.innerHTML = "";
    directionControlWrap = createSegmentedControl({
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
  mountDirectionControl();

  const canvas = container.querySelector("#disk-visualiser-canvas");

  function stopPlayback() {
    isPlaying = false;
    if (rafId !== null) {
      cancelAnimationFrame(rafId);
      rafId = null;
    }
    updatePlaybackButtons();
  }

  function updatePlaybackButtons() {
    const playBtn = container.querySelector("#btn-vis-play");
    const pauseBtn = container.querySelector("#btn-vis-pause");
    if (!playBtn || !pauseBtn) return;
    playBtn.disabled = isPlaying;
    pauseBtn.disabled = !isPlaying;
    playBtn.style.opacity = isPlaying ? "0.55" : "1";
    pauseBtn.style.opacity = isPlaying ? "1" : "0.65";
  }

  function updateStepIndicators() {
    if (!activeResult || !activeResult.steps.length) return;
    const total = activeResult.steps.length;
    const completedIdx = Math.floor(animProgress);
    const activeStepIdx = Math.min(total - 1, Math.max(0, Math.ceil(animProgress) - 1));

    const progressEl = container.querySelector("#vis-stat-progress");
    const statusEl = container.querySelector("#vis-step-status");

    if (animProgress <= 0) {
      progressEl.textContent = `0 / ${total}`;
      statusEl.textContent = `Start Position: Cylinder ${activeResult.steps[0].from_cyl} · Press Play or Step`;
    } else {
      const shownStep = Math.min(total, Math.ceil(animProgress));
      const st = activeResult.steps[activeStepIdx];
      progressEl.textContent = `${completedIdx} / ${total}`;
      const jumpLabel = st.is_jump ? " [RETURN JUMP]" : "";
      statusEl.textContent = `Step ${shownStep}/${total}: ${st.from_cyl} → ${st.to_cyl} (+${st.distance} cyl, total ${st.cumulative} cyl)${jumpLabel}`;
    }

    // Highlight corresponding trace table row
    container.querySelectorAll("#vis-trace-tbody tr").forEach((tr, idx) => {
      if (animProgress > 0 && idx === activeStepIdx) {
        tr.style.background = "rgba(79, 142, 247, 0.22)";
      } else if (idx < completedIdx) {
        tr.style.background = "rgba(52, 211, 153, 0.06)";
      } else {
        tr.style.background = "transparent";
      }
    });
  }

  function redrawCanvas() {
    if (!activeResult) return;
    renderDiskHeadChart(canvas, activeResult, params.size, animProgress, {
      accent: getAlgorithmColor(activeResult.algorithm),
    });
    updateStepIndicators();
  }

  function animationLoop(now) {
    if (!isPlaying || !activeResult) return;
    if (!lastFrameTime) lastFrameTime = now;
    const dtSec = Math.min(0.1, (now - lastFrameTime) / 1000);
    lastFrameTime = now;

    animProgress += dtSec * animSpeed;
    const total = activeResult.steps.length;

    if (animProgress >= total) {
      animProgress = total;
      redrawCanvas();
      stopPlayback();
      return;
    }

    redrawCanvas();
    rafId = requestAnimationFrame(animationLoop);
  }

  function startPlayback() {
    if (!activeResult || !activeResult.steps.length) return;
    if (animProgress >= activeResult.steps.length) {
      animProgress = 0;
    }
    isPlaying = true;
    lastFrameTime = 0;
    updatePlaybackButtons();
    rafId = requestAnimationFrame(animationLoop);
  }

  function stepOnce() {
    if (!activeResult || !activeResult.steps.length) return;
    stopPlayback();
    const total = activeResult.steps.length;
    const nextStep = Math.floor(animProgress) + 1;
    animProgress = nextStep > total ? 0 : nextStep;
    redrawCanvas();

    const activeIdx = Math.max(0, Math.min(total - 1, Math.floor(animProgress) - 1));
    const row = container.querySelector(`#vis-trace-row-${activeIdx}`);
    if (row && animProgress > 0) {
      row.scrollIntoView({ behavior: "smooth", block: "nearest" });
    }
  }

  function resetAnimation() {
    if (!activeResult) return;
    stopPlayback();
    animProgress = 0;
    redrawCanvas();
  }

  function populateTraceTable(steps) {
    const tbody = container.querySelector("#vis-trace-tbody");
    tbody.innerHTML = "";
    container.querySelector("#vis-trace-summary").textContent = `${steps.length} steps`;

    steps.forEach((st, idx) => {
      const tr = document.createElement("tr");
      tr.id = `vis-trace-row-${idx}`;
      tr.style.cursor = "pointer";
      const note = st.is_jump
        ? `<span style="color: #f97316; font-weight: 600;">Return Jump</span>`
        : `<span style="color: var(--text-dim);">Service Request</span>`;
      tr.innerHTML = `
        <td style="font-weight: 600;">#${st.step}</td>
        <td style="font-family: var(--font-mono);">${st.from_cyl} → ${st.to_cyl}</td>
        <td style="font-family: var(--font-mono);">${st.distance} cyl</td>
        <td style="font-family: var(--font-mono); color: var(--text-mid);">${st.cumulative} cyl</td>
        <td>${note}</td>
      `;
      tr.addEventListener("click", () => {
        stopPlayback();
        animProgress = idx + 1;
        redrawCanvas();
      });
      tbody.appendChild(tr);
    });
  }

  function syncInputs() {
    const qStr = container.querySelector("#input-disk-queue").value;
    const hVal = parseInt(container.querySelector("#input-disk-head").value, 10);
    const sVal = parseInt(container.querySelector("#input-disk-size").value, 10);
    const msVal = parseFloat(container.querySelector("#input-disk-rate").value);
    const jVal = container.querySelector("#input-disk-count-jump").checked;

    const reqs = qStr
      .split(/[\s,]+/)
      .map((x) => parseInt(x.trim(), 10))
      .filter((x) => !Number.isNaN(x));

    params.requests = reqs;
    params.head = hVal;
    params.size = sVal;
    params.ms_per_cyl = msVal;
    params.count_jump = jVal;
  }

  async function executeRun(autoPlay = true) {
    stopPlayback();
    syncInputs();
    try {
      const res = await API.runDisk(params);
      activeResult = res;

      container.querySelector("#vis-stat-movement").textContent = `${res.total_movement} cyl`;
      container.querySelector("#vis-stat-avg").textContent = `${res.avg_seek} cyl`;
      container.querySelector("#vis-stat-time").textContent = `${res.seek_time_ms} ms`;

      populateTraceTable(res.steps);

      if (autoPlay) {
        animProgress = 0;
        redrawCanvas();
        startPlayback();
      } else {
        animProgress = res.steps.length;
        redrawCanvas();
      }
    } catch (_) {
      // Validation error toast already shown by API helper
    }
  }

  // Hook Buttons
  container.querySelector("#btn-vis-run").addEventListener("click", () => executeRun(true));
  container.querySelector("#btn-vis-play").addEventListener("click", startPlayback);
  container.querySelector("#btn-vis-pause").addEventListener("click", stopPlayback);
  container.querySelector("#btn-vis-step").addEventListener("click", stepOnce);
  container.querySelector("#btn-vis-reset").addEventListener("click", resetAnimation);

  container.querySelector("#vis-speed-select").addEventListener("change", (e) => {
    animSpeed = parseFloat(e.target.value) || 1.2;
  });

  container.querySelector("#btn-vis-sample").addEventListener("click", async () => {
    const s = await API.getSamples("disk");
    params.requests = s.sample.requests;
    params.head = s.sample.head;
    params.size = s.sample.size;
    params.direction = s.sample.direction || "left";
    params.ms_per_cyl = s.sample.ms_per_cyl || 1.0;

    container.querySelector("#input-disk-queue").value = params.requests.join(", ");
    container.querySelector("#input-disk-head").value = params.head;
    container.querySelector("#input-disk-size").value = params.size;
    container.querySelector("#input-disk-rate").value = params.ms_per_cyl;
    mountDirectionControl();
    showToast("Loaded sample dataset (8 requests)", "info");
    await executeRun(true);
  });

  container.querySelector("#btn-vis-large").addEventListener("click", async () => {
    const s = await API.getSamples("disk");
    params.requests = s.large.requests;
    params.head = s.large.head;
    params.size = s.large.size;
    params.direction = s.large.direction || "right";
    params.ms_per_cyl = s.large.ms_per_cyl || 0.8;

    container.querySelector("#input-disk-queue").value = params.requests.join(", ");
    container.querySelector("#input-disk-head").value = params.head;
    container.querySelector("#input-disk-size").value = params.size;
    container.querySelector("#input-disk-rate").value = params.ms_per_cyl;
    mountDirectionControl();
    showToast("Loaded large dataset (16 requests)", "info");
    await executeRun(true);
  });

  container.querySelector("#btn-vis-random").addEventListener("click", async () => {
    const size = parseInt(container.querySelector("#input-disk-size").value, 10) || 200;
    const len = 8 + Math.floor(Math.random() * 6);
    const randReqs = Array.from({ length: len }, () => Math.floor(Math.random() * size));
    const randHead = Math.floor(Math.random() * size);

    container.querySelector("#input-disk-queue").value = randReqs.join(", ");
    container.querySelector("#input-disk-head").value = randHead;
    showToast("Generated random cylinder workload", "info");
    await executeRun(true);
  });

  resizeHandler = () => redrawCanvas();
  window.addEventListener("resize", resizeHandler);

  // Initial execution on load
  updatePlaybackButtons();
  await executeRun(true);

  return () => {
    stopPlayback();
    if (resizeHandler) window.removeEventListener("resize", resizeHandler);
  };
}
