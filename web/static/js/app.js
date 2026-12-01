/**
 * app.js - Application Orchestrator & Client-Side Route Dispatcher
 * Manages navigation between Dashboard, Visualiser, and Compare views
 * with shared disk workload state and clean view lifecycle teardown.
 */

import { renderDashboard } from "./views/dashboard.js";
import { renderVisualiser } from "./views/visualiser.js";
import { renderCompare } from "./views/compare.js";

// Shared Disk Workload State across views
export const appState = {
  diskParams: {
    requests: [98, 183, 37, 122, 14, 124, 65, 67],
    head: 53,
    size: 200,
    direction: "left",
    algorithm: "LOOK",
    count_jump: true,
    ms_per_cyl: 1.0,
  },
};

// Deterministic Mulberry32 PRNG for subtle backdrop grain synthesis
function createMulberry32(seed) {
  let s = seed | 0;
  return function () {
    s = (s + 0x6D2B79F5) | 0;
    let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function generateGrainTile() {
  const canvas = document.createElement("canvas");
  canvas.width = 160;
  canvas.height = 160;
  const ctx = canvas.getContext("2d");
  const imgData = ctx.createImageData(160, 160);
  const data = imgData.data;

  const rng = createMulberry32(424242);
  const amplitude = 1.7;

  for (let i = 0; i < data.length; i += 4) {
    const sample = (rng() + rng() + rng()) / 3.0;
    const noise = Math.round((sample - 0.5) * amplitude * 18);
    const val = Math.min(255, Math.max(0, 10 + noise));

    data[i] = val;
    data[i + 1] = val + 2;
    data[i + 2] = val + 8;
    data[i + 3] = 40;
  }

  ctx.putImageData(imgData, 0, 0);
  const dataUrl = canvas.toDataURL("image/png");
  document.body.style.backgroundImage = `url("${dataUrl}")`;
  document.body.style.backgroundRepeat = "repeat";
}

class AppRouter {
  constructor(viewportEl) {
    this.viewport = viewportEl;
    this.routes = {
      dashboard: renderDashboard,
      visualiser: renderVisualiser,
      compare: renderCompare,
    };
    this.currentRoute = null;
    this.currentCleanup = null;
  }

  init() {
    window.addEventListener("hashchange", () => this.handleHashChange());
    const rawHash = window.location.hash.replace("#", "").trim().toLowerCase();
    const initialRoute = this.routes[rawHash] ? rawHash : "dashboard";
    if (window.location.hash !== `#${initialRoute}`) {
      window.location.hash = `#${initialRoute}`;
    } else {
      this.handleHashChange();
    }
  }

  navigate(route) {
    const target = this.routes[route] ? route : "dashboard";
    if (window.location.hash === `#${target}`) {
      this.handleHashChange();
    } else {
      window.location.hash = `#${target}`;
    }
  }

  async handleHashChange() {
    let route = window.location.hash.replace("#", "").trim().toLowerCase() || "dashboard";
    if (route === "disk") route = "visualiser";
    if (!this.routes[route]) return this.navigate("dashboard");

    // Clean up previous view's animations / listeners
    if (typeof this.currentCleanup === "function") {
      try {
        this.currentCleanup();
      } catch (_) {
        // Ignore teardown errors
      }
      this.currentCleanup = null;
    }

    this.currentRoute = route;

    // Update active nav pill
    document.querySelectorAll(".nav-pill").forEach((pill) => {
      const target = pill.getAttribute("data-route");
      pill.classList.toggle("active", target === route);
    });

    // Render view
    this.viewport.innerHTML = "";
    const renderFn = this.routes[route];
    const cleanup = await renderFn(this.viewport, this, appState);
    if (typeof cleanup === "function") {
      this.currentCleanup = cleanup;
    }
  }
}

function initApp() {
  generateGrainTile();
  const viewport = document.getElementById("app-viewport");
  const router = new AppRouter(viewport);
  router.init();

  document.querySelectorAll(".nav-pill").forEach((pill) => {
    pill.addEventListener("click", (e) => {
      e.preventDefault();
      const route = pill.getAttribute("data-route");
      router.navigate(route);
    });
  });
}

if (document.readyState === "loading") {
  window.addEventListener("DOMContentLoaded", initApp);
} else {
  initApp();
}
