/**
 * charts.js - Native Canvas 2D Disk Scheduling Visualisers
 * 100% handcrafted offline graphics with vivid accent colours and labelled axes.
 */

export const ALGORITHM_COLORS = {
  "FCFS": "#60a5fa",    // Electric Blue
  "SSTF": "#a78bfa",    // Vivid Violet
  "SCAN": "#38bdf8",    // Bright Cyan
  "C-SCAN": "#f472b6",  // Neon Rose
  "LOOK": "#34d399",    // Emerald Mint
  "C-LOOK": "#fbbf24",  // Warm Amber
};

const JUMP_COLOR = "#f97316"; // Bright Orange for C-SCAN / C-LOOK return jumps
const FONT_SANS = 'system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif';
const FONT_MONO = 'ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace';

export function getAlgorithmColor(algorithm) {
  return ALGORITHM_COLORS[algorithm] || "#60a5fa";
}

function hexToRgba(hex, alpha) {
  const clean = hex.replace("#", "");
  const num = parseInt(clean, 16);
  const r = (num >> 16) & 255;
  const g = (num >> 8) & 255;
  const b = num & 255;
  return `rgba(${r}, ${g}, ${b}, ${alpha})`;
}

/**
 * Draw an animated or static Disk Head Movement Graph with clearly labelled
 * Cylinder (X) and Service Step (Y) axes and bright accent lines.
 *
 * @param {HTMLCanvasElement} canvas
 * @param {Object} result - API response from /api/disk/run
 * @param {number} diskSize - Total cylinders (0 .. diskSize - 1)
 * @param {number} progress - Fractional step progress in [0, result.steps.length]
 * @param {Object} opts - Optional visual configuration
 */
export function renderDiskHeadChart(canvas, result, diskSize, progress = null, opts = {}) {
  if (!canvas || !result || !result.steps || result.steps.length === 0) return;

  const ctx = canvas.getContext("2d");
  const dpr = Math.min(window.devicePixelRatio || 1, 2);

  const rect = canvas.getBoundingClientRect();
  const width = Math.max(rect.width || canvas.clientWidth || 720, 320);
  const height = Math.max(rect.height || canvas.clientHeight || 380, 240);

  if (canvas.width !== Math.round(width * dpr) || canvas.height !== Math.round(height * dpr)) {
    canvas.width = Math.round(width * dpr);
    canvas.height = Math.round(height * dpr);
  }

  ctx.save();
  ctx.scale(dpr, dpr);
  ctx.clearRect(0, 0, width, height);

  const steps = result.steps;
  const totalSteps = steps.length;
  const maxCyl = Math.max(diskSize - 1, 1);
  const effectiveProgress = progress === null
    ? totalSteps
    : Math.max(0, Math.min(totalSteps, progress));

  const accent = opts.accent || getAlgorithmColor(result.algorithm);
  const padLeft = 72;
  const padRight = 34;
  const padTop = 58;
  const padBottom = 52;

  const plotW = width - padLeft - padRight;
  const plotH = height - padTop - padBottom;

  const xForCyl = (cyl) => padLeft + (cyl / maxCyl) * plotW;
  const yForStep = (stepIdx) => padTop + (stepIdx / Math.max(totalSteps, 1)) * plotH;

  // Plot area backdrop
  ctx.fillStyle = "rgba(8, 16, 30, 0.72)";
  ctx.beginPath();
  ctx.roundRect(padLeft, padTop, plotW, plotH, 10);
  ctx.fill();
  ctx.strokeStyle = "rgba(148, 184, 245, 0.22)";
  ctx.lineWidth = 1;
  ctx.stroke();

  // Compute clean Cylinder X-axis ticks (5 to 8 ticks)
  const tickCountX = Math.min(8, Math.max(4, Math.floor(plotW / 105)));
  const xTicks = [];
  for (let i = 0; i <= tickCountX; i++) {
    const val = i === tickCountX ? maxCyl : Math.round((i / tickCountX) * maxCyl);
    if (xTicks.length === 0 || xTicks[xTicks.length - 1] !== val) {
      xTicks.push(val);
    }
  }

  // Vertical gridlines & Cylinder X-axis ticks (top & bottom)
  ctx.font = `11px ${FONT_MONO}`;
  ctx.textBaseline = "middle";
  xTicks.forEach((cyl) => {
    const x = xForCyl(cyl);
    ctx.beginPath();
    ctx.strokeStyle = "rgba(120, 165, 240, 0.14)";
    ctx.lineWidth = 1;
    ctx.setLineDash([4, 4]);
    ctx.moveTo(x, padTop);
    ctx.lineTo(x, padTop + plotH);
    ctx.stroke();
    ctx.setLineDash([]);

    // Top tick label
    ctx.fillStyle = "#acc1e7";
    ctx.textAlign = "center";
    ctx.fillText(String(cyl), x, padTop - 14);

    // Bottom tick label
    ctx.fillStyle = "#8aa2cb";
    ctx.fillText(String(cyl), x, padTop + plotH + 16);
  });

  // Horizontal gridlines & Step Y-axis ticks
  const yTickStep = totalSteps > 12 ? Math.ceil(totalSteps / 10) : 1;
  for (let s = 0; s <= totalSteps; s++) {
    const y = yForStep(s);
    ctx.beginPath();
    ctx.strokeStyle = s === 0 ? "rgba(148, 184, 245, 0.25)" : "rgba(120, 165, 240, 0.12)";
    ctx.lineWidth = 1;
    ctx.moveTo(padLeft, y);
    ctx.lineTo(padLeft + plotW, y);
    ctx.stroke();

    if (s === 0 || s === totalSteps || s % yTickStep === 0) {
      ctx.fillStyle = s === 0 ? "#e2ecff" : "#9db6de";
      ctx.font = `11px ${FONT_MONO}`;
      ctx.textAlign = "right";
      ctx.textBaseline = "middle";
      ctx.fillText(s === 0 ? "Start" : `S${s}`, padLeft - 10, y);
    }
  }

  // Axis Titles
  ctx.fillStyle = "#d9e6ff";
  ctx.font = `600 12px ${FONT_SANS}`;
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(`Cylinder Position (0 – ${maxCyl})`, padLeft + plotW / 2, padTop + plotH + 37);

  ctx.save();
  ctx.translate(20, padTop + plotH / 2);
  ctx.rotate(-Math.PI / 2);
  ctx.fillStyle = "#d9e6ff";
  ctx.font = `600 12px ${FONT_SANS}`;
  ctx.textAlign = "center";
  ctx.fillText("Service Step", 0, 0);
  ctx.restore();

  // Legend (Top Right)
  const hasJump = steps.some((st) => st.is_jump);
  ctx.save();
  const legendY = 18;
  let legendRight = width - padRight;

  if (hasJump) {
    ctx.font = `500 11px ${FONT_SANS}`;
    const lbl = "Return Jump";
    const lblW = ctx.measureText(lbl).width;
    ctx.fillStyle = "#fdba74";
    ctx.textAlign = "right";
    ctx.fillText(lbl, legendRight, legendY);

    ctx.strokeStyle = JUMP_COLOR;
    ctx.lineWidth = 2.5;
    ctx.setLineDash([5, 4]);
    ctx.beginPath();
    ctx.moveTo(legendRight - lblW - 28, legendY);
    ctx.lineTo(legendRight - lblW - 8, legendY);
    ctx.stroke();
    ctx.setLineDash([]);
    legendRight -= lblW + 46;
  }

  ctx.font = `600 11px ${FONT_SANS}`;
  const algLbl = `${result.algorithm} Path`;
  const algLblW = ctx.measureText(algLbl).width;
  ctx.fillStyle = accent;
  ctx.textAlign = "right";
  ctx.fillText(algLbl, legendRight, legendY);

  ctx.strokeStyle = accent;
  ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.moveTo(legendRight - algLblW - 28, legendY);
  ctx.lineTo(legendRight - algLblW - 8, legendY);
  ctx.stroke();
  ctx.restore();

  // Top-left title inside canvas
  ctx.fillStyle = "#f0f4fc";
  ctx.font = `600 12px ${FONT_SANS}`;
  ctx.textAlign = "left";
  ctx.textBaseline = "middle";
  ctx.fillText(`Head Trajectory · ${result.algorithm}`, padLeft, 18);

  // Build ordered node points: [initial head, step1.to_cyl, step2.to_cyl, ...]
  const nodes = [
    { cyl: steps[0].from_cyl, stepIdx: 0, isJump: false, distance: 0, cumulative: 0 },
    ...steps.map((st, idx) => ({
      cyl: st.to_cyl,
      stepIdx: idx + 1,
      isJump: Boolean(st.is_jump),
      distance: st.distance,
      cumulative: st.cumulative,
    })),
  ];

  // Draw ghost guide path for upcoming steps so users see full context during playback
  if (effectiveProgress < totalSteps) {
    ctx.save();
    ctx.strokeStyle = hexToRgba(accent, 0.18);
    ctx.lineWidth = 1.5;
    ctx.setLineDash([4, 5]);
    ctx.beginPath();
    nodes.forEach((n, idx) => {
      const nx = xForCyl(n.cyl);
      const ny = yForStep(n.stepIdx);
      if (idx === 0) ctx.moveTo(nx, ny);
      else ctx.lineTo(nx, ny);
    });
    ctx.stroke();
    ctx.setLineDash([]);
    ctx.restore();
  }

  // Draw active animated segments with bright accent glow
  const fullSteps = Math.floor(effectiveProgress);
  const partialFrac = effectiveProgress - fullSteps;

  ctx.save();
  ctx.lineCap = "round";
  ctx.lineJoin = "round";

  for (let i = 0; i < fullSteps; i++) {
    const p1 = nodes[i];
    const p2 = nodes[i + 1];
    const x1 = xForCyl(p1.cyl);
    const y1 = yForStep(p1.stepIdx);
    const x2 = xForCyl(p2.cyl);
    const y2 = yForStep(p2.stepIdx);

    ctx.beginPath();
    ctx.moveTo(x1, y1);
    ctx.lineTo(x2, y2);

    if (p2.isJump) {
      ctx.strokeStyle = JUMP_COLOR;
      ctx.shadowColor = hexToRgba(JUMP_COLOR, 0.75);
      ctx.shadowBlur = 10;
      ctx.lineWidth = 2.8;
      ctx.setLineDash([7, 5]);
    } else {
      ctx.strokeStyle = accent;
      ctx.shadowColor = hexToRgba(accent, 0.85);
      ctx.shadowBlur = 12;
      ctx.lineWidth = 3.2;
      ctx.setLineDash([]);
    }
    ctx.stroke();
  }

  // Partial animated segment (smooth head movement)
  let tipX = xForCyl(nodes[0].cyl);
  let tipY = yForStep(0);
  let tipCyl = nodes[0].cyl;
  let tipIsJump = false;

  if (fullSteps < totalSteps && partialFrac > 0) {
    const p1 = nodes[fullSteps];
    const p2 = nodes[fullSteps + 1];
    const x1 = xForCyl(p1.cyl);
    const y1 = yForStep(p1.stepIdx);
    const x2 = xForCyl(p2.cyl);
    const y2 = yForStep(p2.stepIdx);

    tipX = x1 + (x2 - x1) * partialFrac;
    tipY = y1 + (y2 - y1) * partialFrac;
    tipCyl = Math.round(p1.cyl + (p2.cyl - p1.cyl) * partialFrac);
    tipIsJump = p2.isJump;

    ctx.beginPath();
    ctx.moveTo(x1, y1);
    ctx.lineTo(tipX, tipY);

    if (p2.isJump) {
      ctx.strokeStyle = JUMP_COLOR;
      ctx.shadowColor = hexToRgba(JUMP_COLOR, 0.85);
      ctx.shadowBlur = 12;
      ctx.lineWidth = 3;
      ctx.setLineDash([7, 5]);
    } else {
      ctx.strokeStyle = accent;
      ctx.shadowColor = hexToRgba(accent, 0.9);
      ctx.shadowBlur = 14;
      ctx.lineWidth = 3.4;
      ctx.setLineDash([]);
    }
    ctx.stroke();
  } else if (fullSteps > 0) {
    const last = nodes[fullSteps];
    tipX = xForCyl(last.cyl);
    tipY = yForStep(last.stepIdx);
    tipCyl = last.cyl;
    tipIsJump = last.isJump;
  }
  ctx.restore();

  // Draw visited nodes and cylinder labels
  const visibleNodeCount = Math.min(nodes.length, fullSteps + 1);
  for (let i = 0; i < visibleNodeCount; i++) {
    const node = nodes[i];
    const nx = xForCyl(node.cyl);
    const ny = yForStep(node.stepIdx);
    const isStart = i === 0;
    const nodeColor = isStart ? "#ffffff" : node.isJump ? JUMP_COLOR : accent;

    // Outer ring
    ctx.save();
    ctx.fillStyle = nodeColor;
    ctx.shadowColor = hexToRgba(nodeColor, 0.8);
    ctx.shadowBlur = isStart ? 10 : 8;
    ctx.beginPath();
    ctx.arc(nx, ny, isStart ? 6 : 4.8, 0, Math.PI * 2);
    ctx.fill();

    ctx.strokeStyle = "#08101a";
    ctx.lineWidth = 1.6;
    ctx.stroke();
    ctx.restore();

    // Cylinder number label near node (avoid edge clipping)
    if (!opts.compact || i === 0 || i === visibleNodeCount - 1 || visibleNodeCount <= 12) {
      ctx.font = `600 11px ${FONT_MONO}`;
      ctx.fillStyle = isStart ? "#ffffff" : node.isJump ? "#fdba74" : "#e2ecff";
      const nearRight = nx > padLeft + plotW - 44;
      ctx.textAlign = nearRight ? "right" : "left";
      ctx.textBaseline = "middle";
      const offsetX = nearRight ? -10 : 10;
      const offsetY = isStart ? 12 : -2;
      ctx.fillText(String(node.cyl), nx + offsetX, ny + offsetY);
    }
  }

  // Draw glowing active head indicator at the current tip
  const activeTipColor = tipIsJump ? JUMP_COLOR : accent;
  ctx.save();
  const halo = ctx.createRadialGradient(tipX, tipY, 0, tipX, tipY, 20);
  halo.addColorStop(0, hexToRgba(activeTipColor, 0.85));
  halo.addColorStop(1, hexToRgba(activeTipColor, 0));
  ctx.fillStyle = halo;
  ctx.beginPath();
  ctx.arc(tipX, tipY, 20, 0, Math.PI * 2);
  ctx.fill();

  ctx.fillStyle = "#ffffff";
  ctx.beginPath();
  ctx.arc(tipX, tipY, 5.5, 0, Math.PI * 2);
  ctx.fill();
  ctx.strokeStyle = activeTipColor;
  ctx.lineWidth = 2.5;
  ctx.stroke();
  ctx.restore();

  ctx.restore();
}

/**
 * Draw a high-contrast Canvas 2D Bar Chart comparing all 6 disk scheduling algorithms
 * with clearly labelled axes, vibrant accent colours, and hover tooltips.
 *
 * @param {HTMLCanvasElement} canvas
 * @param {Object} compareData - API response from /api/disk/compare
 * @returns {Function} cleanup function removing hover listeners
 */
export function renderDiskCompareBarChart(canvas, compareData) {
  if (!canvas || !compareData || !compareData.results) return () => {};

  const algorithms = Object.keys(compareData.results);
  const bestList = compareData.best_algorithms || [];
  let hoveredIdx = -1;
  let barRects = [];

  function draw() {
    const ctx = canvas.getContext("2d");
    const dpr = Math.min(window.devicePixelRatio || 1, 2);

    const rect = canvas.getBoundingClientRect();
    const width = Math.max(rect.width || canvas.clientWidth || 720, 320);
    const height = Math.max(rect.height || canvas.clientHeight || 340, 240);

    if (canvas.width !== Math.round(width * dpr) || canvas.height !== Math.round(height * dpr)) {
      canvas.width = Math.round(width * dpr);
      canvas.height = Math.round(height * dpr);
    }

    ctx.save();
    ctx.scale(dpr, dpr);
    ctx.clearRect(0, 0, width, height);

    const padLeft = 74;
    const padRight = 28;
    const padTop = 44;
    const padBottom = 58;
    const plotW = width - padLeft - padRight;
    const plotH = height - padTop - padBottom;

    const values = algorithms.map((alg) => compareData.results[alg].total_movement);
    const maxVal = Math.max(...values, 10);
    const yCeil = Math.ceil((maxVal * 1.16) / 20) * 20;

    // Plot backdrop
    ctx.fillStyle = "rgba(8, 16, 30, 0.72)";
    ctx.beginPath();
    ctx.roundRect(padLeft, padTop, plotW, plotH, 10);
    ctx.fill();
    ctx.strokeStyle = "rgba(148, 184, 245, 0.22)";
    ctx.lineWidth = 1;
    ctx.stroke();

    // Horizontal gridlines & Y ticks
    const tickCountY = 5;
    for (let i = 0; i <= tickCountY; i++) {
      const val = Math.round((yCeil / tickCountY) * i);
      const y = padTop + plotH - (val / yCeil) * plotH;

      ctx.beginPath();
      ctx.strokeStyle = i === 0 ? "rgba(148, 184, 245, 0.35)" : "rgba(120, 165, 240, 0.14)";
      ctx.lineWidth = 1;
      if (i > 0) ctx.setLineDash([4, 4]);
      ctx.moveTo(padLeft, y);
      ctx.lineTo(padLeft + plotW, y);
      ctx.stroke();
      ctx.setLineDash([]);

      ctx.fillStyle = "#acc1e7";
      ctx.font = `11px ${FONT_MONO}`;
      ctx.textAlign = "right";
      ctx.textBaseline = "middle";
      ctx.fillText(String(val), padLeft - 10, y);
    }

    // Y-axis Title
    ctx.save();
    ctx.translate(20, padTop + plotH / 2);
    ctx.rotate(-Math.PI / 2);
    ctx.fillStyle = "#d9e6ff";
    ctx.font = `600 12px ${FONT_SANS}`;
    ctx.textAlign = "center";
    ctx.fillText("Total Head Movement (Cylinders)", 0, 0);
    ctx.restore();

    // X-axis Title
    ctx.fillStyle = "#d9e6ff";
    ctx.font = `600 12px ${FONT_SANS}`;
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText("Disk Scheduling Algorithm", padLeft + plotW / 2, padTop + plotH + 42);

    // Bars
    const slotW = plotW / algorithms.length;
    const barW = Math.min(72, slotW * 0.56);
    barRects = [];

    algorithms.forEach((alg, idx) => {
      const res = compareData.results[alg];
      const val = res.total_movement;
      const isBest = bestList.includes(alg);
      const isHovered = idx === hoveredIdx;
      const color = getAlgorithmColor(alg);

      const barH = Math.max(4, (val / yCeil) * plotH);
      const barX = padLeft + idx * slotW + (slotW - barW) / 2;
      const barY = padTop + plotH - barH;

      barRects.push({ x: barX, y: barY, w: barW, h: barH, alg, res });

      // Gradient fill
      const grad = ctx.createLinearGradient(0, barY, 0, padTop + plotH);
      grad.addColorStop(0, hexToRgba(color, isHovered ? 1.0 : 0.92));
      grad.addColorStop(1, hexToRgba(color, 0.28));

      ctx.save();
      ctx.fillStyle = grad;
      if (isBest || isHovered) {
        ctx.shadowColor = hexToRgba(color, 0.85);
        ctx.shadowBlur = isHovered ? 20 : 14;
      }
      ctx.beginPath();
      ctx.roundRect(barX, barY, barW, barH, [8, 8, 2, 2]);
      ctx.fill();

      // Crisp accent border
      ctx.strokeStyle = isHovered ? "#ffffff" : color;
      ctx.lineWidth = isBest || isHovered ? 2.2 : 1.4;
      ctx.stroke();
      ctx.restore();

      // Value label above bar
      ctx.fillStyle = "#ffffff";
      ctx.font = `700 12px ${FONT_MONO}`;
      ctx.textAlign = "center";
      ctx.textBaseline = "bottom";
      ctx.fillText(`${val}`, barX + barW / 2, barY - 6);

      if (isBest) {
        ctx.fillStyle = "#34d399";
        ctx.font = `700 10px ${FONT_SANS}`;
        ctx.fillText("★ BEST", barX + barW / 2, barY - 22);
      }

      // X-axis algorithm label
      ctx.fillStyle = isHovered ? "#ffffff" : "#d9e6ff";
      ctx.font = `600 12px ${FONT_SANS}`;
      ctx.textAlign = "center";
      ctx.textBaseline = "top";
      ctx.fillText(alg, barX + barW / 2, padTop + plotH + 10);
    });

    // Hover Tooltip
    if (hoveredIdx >= 0 && barRects[hoveredIdx]) {
      const b = barRects[hoveredIdx];
      const lines = [
        `${b.alg}${bestList.includes(b.alg) ? " (Optimal)" : ""}`,
        `Total Movement: ${b.res.total_movement} cyl`,
        `Average Seek: ${b.res.avg_seek} cyl`,
        `Seek Time: ${b.res.seek_time_ms} ms`,
      ];

      ctx.save();
      ctx.font = `12px ${FONT_SANS}`;
      const maxLineW = Math.max(...lines.map((l) => ctx.measureText(l).width));
      const boxW = maxLineW + 24;
      const boxH = lines.length * 18 + 16;

      let boxX = b.x + b.w / 2 - boxW / 2;
      boxX = Math.max(padLeft + 6, Math.min(padLeft + plotW - boxW - 6, boxX));
      let boxY = Math.max(8, b.y - boxH - 12);

      ctx.fillStyle = "rgba(12, 22, 44, 0.96)";
      ctx.strokeStyle = getAlgorithmColor(b.alg);
      ctx.lineWidth = 1.5;
      ctx.shadowColor = "rgba(0, 0, 0, 0.65)";
      ctx.shadowBlur = 14;
      ctx.beginPath();
      ctx.roundRect(boxX, boxY, boxW, boxH, 10);
      ctx.fill();
      ctx.stroke();

      ctx.shadowBlur = 0;
      ctx.textAlign = "left";
      ctx.textBaseline = "top";
      lines.forEach((line, i) => {
        ctx.fillStyle = i === 0 ? getAlgorithmColor(b.alg) : "#e2ecff";
        ctx.font = i === 0 ? `700 12px ${FONT_SANS}` : `11.5px ${FONT_MONO}`;
        ctx.fillText(line, boxX + 12, boxY + 9 + i * 18);
      });
      ctx.restore();
    }

    ctx.restore();
  }

  function handleMouseMove(e) {
    const rect = canvas.getBoundingClientRect();
    const mx = e.clientX - rect.left;
    const my = e.clientY - rect.top;
    const prev = hoveredIdx;
    hoveredIdx = barRects.findIndex(
      (b) => mx >= b.x - 6 && mx <= b.x + b.w + 6 && my >= b.y - 24 && my <= b.y + b.h + 24
    );
    canvas.style.cursor = hoveredIdx >= 0 ? "pointer" : "default";
    if (prev !== hoveredIdx) draw();
  }

  function handleMouseLeave() {
    if (hoveredIdx !== -1) {
      hoveredIdx = -1;
      canvas.style.cursor = "default";
      draw();
    }
  }

  canvas.addEventListener("mousemove", handleMouseMove);
  canvas.addEventListener("mouseleave", handleMouseLeave);
  window.addEventListener("resize", draw);

  draw();

  return () => {
    canvas.removeEventListener("mousemove", handleMouseMove);
    canvas.removeEventListener("mouseleave", handleMouseLeave);
    window.removeEventListener("resize", draw);
  };
}
