const EXPERIMENTS = [
  {
    profile: "31B v5 (Selected Slot 1)",
    track: "31B",
    mode: "LB",
    digest: "1f958ed889d7",
    arch: "Lean 6-tool single LlmAgent (28 calls, 6.5m, think=2560, max_out=8192)",
    offlineScore: "3/3 sanity3 (100%)",
    offlineSort: 50,
    lbPublic: "0.15 (9/58)",
    lbPrivate: "0.13 (8/58)",
    privateSort: 0.13,
    runtime: "233.6s (104.8 KB)",
    runtimeSort: 233.6,
    editErr: "18.2% (2/11)",
    verdict: "Selected Slot 1; tied EUR 4,500 LoRA on Private LB",
    statusClass: "badge-ok"
  },
  {
    profile: "31B v3 (Champion H40)",
    track: "31B",
    mode: "Both",
    digest: "50546dddc5a2",
    arch: "2-stage SequentialAgent (think=1024, 4.5m cap, 20s Fast-Submit gate)",
    offlineScore: "20.5 +/- 0.5 / 40 (51.25%)",
    offlineSort: 51.25,
    lbPublic: "0.13 (8/58)",
    lbPrivate: "0.13 (8/58)",
    privateSort: 0.13,
    runtime: "245.7s (72.1 KB)",
    runtimeSort: 245.7,
    editErr: "5.06% (8/158)",
    verdict: "0.00 Public-to-Private drift; 14/14 requests",
    statusClass: "badge-ok"
  },
  {
    profile: "E4B v2 (Selected Slot 2)",
    track: "E4B",
    mode: "Both",
    digest: "459798db7d0c",
    arch: "2-stage SequentialAgent (Solver think=768 -> Fresh Verifier think=1024)",
    offlineScore: "7.5 +/- 1.5 / 40 (18.75%)",
    offlineSort: 18.75,
    lbPublic: "0.06 (4/58)",
    lbPrivate: "0.06 (4/58)",
    privateSort: 0.06,
    runtime: "111.8s (119.1 KB)",
    runtimeSort: 111.8,
    editErr: "50.96% (133/261)",
    verdict: "Selected Slot 2; 0/80 timeouts, 0.00 LB drift",
    statusClass: "badge-ok"
  },
  {
    profile: "31B v0 (Baseline)",
    track: "31B",
    mode: "Both",
    digest: "0657e72e2feb",
    arch: "Single LlmAgent + sandhi-core skill (think=3072, 36 calls, 8.0m cap)",
    offlineScore: "19.0 +/- 0.0 / 40 (47.5%)",
    offlineSort: 47.5,
    lbPublic: "Timeout",
    lbPrivate: "Timeout",
    privateSort: -1,
    runtime: "303.3s (>12h LB)",
    runtimeSort: 303.3,
    editErr: "8.21% (16/195)",
    verdict: "Exposed 12h timeout & 78/96 /tmp write_file bug",
    statusClass: "badge-danger"
  },
  {
    profile: "31B v4 (think=768)",
    track: "31B",
    mode: "Offline",
    digest: "9d0819f23bf5",
    arch: "2-stage SequentialAgent (think=768, 4.3m cap, max 1 pre-edit repro)",
    offlineScore: "17.0 +/- 1.0 / 40 (42.5%)",
    offlineSort: 42.5,
    lbPublic: "--",
    lbPrivate: "--",
    privateSort: -2,
    runtime: "232.3s (H40 x2)",
    runtimeSort: 232.3,
    editErr: "4.40% (7/159)",
    verdict: "Rejected: 0 gains / 6 losses vs v3 (proves 1024 floor)",
    statusClass: "badge-warn"
  },
  {
    profile: "E4B v6 (Single Lean)",
    track: "E4B",
    mode: "LB",
    digest: "1629c2735293",
    arch: "Lean 6-tool single LlmAgent (36 calls, 6.0m, 44 turns, think=512)",
    offlineScore: "--",
    offlineSort: -1,
    lbPublic: "0.05 (3/58)",
    lbPrivate: "0.03 (2/58)",
    privateSort: 0.03,
    runtime: "~22h queue (97.8 KB)",
    runtimeSort: 140,
    editErr: "--",
    verdict: "Beaten by Holdout-40 champion E4B v2 (0.06)",
    statusClass: "badge-warn"
  },
  {
    profile: "E4B v4 (Heavy Shell)",
    track: "E4B",
    mode: "Offline",
    digest: "7c5ed1535576",
    arch: "Hybrid 2-stage with /tmp/apply_fix.py + /tmp/cand_a.patch + repro",
    offlineScore: "5.5 +/- 0.5 / 40 (13.75%)",
    offlineSort: 13.75,
    lbPublic: "--",
    lbPrivate: "--",
    privateSort: -2,
    runtime: "125.8s (H40 x2)",
    runtimeSort: 125.8,
    editErr: "39.13% (90/230)",
    verdict: "Rejected: 390 shell errors overloaded 4B reasoning",
    statusClass: "badge-warn"
  },
  {
    profile: "E4B v1 (Baseline)",
    track: "E4B",
    mode: "Offline",
    digest: "7a4fe54a041b",
    arch: "Single LlmAgent + sandhi-core skill (think=512, 36 calls, 6.0m)",
    offlineScore: "5.5 +/- 0.5 / 40 (13.75%)",
    offlineSort: 13.75,
    lbPublic: "--",
    lbPrivate: "--",
    privateSort: -2,
    runtime: "81.9s (H40 x2)",
    runtimeSort: 81.9,
    editErr: "51.97% (132/254)",
    verdict: "Baseline: 71% skipped pytest; high edit error rate",
    statusClass: "badge-warn"
  },
  {
    profile: "31B v6 (Dec 2 Queue)",
    track: "31B",
    mode: "LB",
    digest: "f816bd7d40c7",
    arch: "Crisp single LlmAgent (32 calls, 6m, 80 turns, think=1536)",
    offlineScore: "--",
    offlineSort: -1,
    lbPublic: "Cutoff",
    lbPrivate: "Cutoff",
    privateSort: -1,
    runtime: "Unscored (24h+ queue)",
    runtimeSort: 999,
    editErr: "--",
    verdict: "Final Dec 2 upside ticket; missed 23:59 UTC window",
    statusClass: "badge-warn"
  }
];

function setupHeroToggle() {
  const buttons = document.querySelectorAll("[data-hero-mode]");
  const liveBtn = document.getElementById("mode-live");
  const h40Btn = document.getElementById("mode-h40");
  const m1Label = document.getElementById("metric-1-label");
  const m1Meta = document.getElementById("metric-1-meta");
  const m1Val = document.getElementById("metric-1-val");
  const m2Label = document.getElementById("metric-2-label");
  const m2Meta = document.getElementById("metric-2-meta");
  const m2Val = document.getElementById("metric-2-val");
  const note = document.getElementById("scorecard-note");

  function setMode(mode) {
    const isLive = mode === "live";
    liveBtn.setAttribute("aria-pressed", String(isLive));
    h40Btn.setAttribute("aria-pressed", String(!isLive));
    if (isLive) {
      m1Label.textContent = "Track 1 Main — 31B v5 (ref 59144087)";
      m1Meta.textContent = "Public 0.15 (9/58) -> Private 0.13 (8/58) | 104.8 KB";
      m1Val.textContent = "0.13";
      m2Label.textContent = "Track 2 Small — E4B v2 (ref 59050127)";
      m2Meta.textContent = "Public 0.06 (4/58) -> Private 0.06 (4/58) | 0.00 drift";
      m2Val.textContent = "0.06";
      note.textContent = "Verified Kaggle Selected Slots (7,238 teams, $0 compute spend).";
    } else {
      m1Label.textContent = "Track 1 Offline Champion — 31B v3";
      m1Meta.textContent = "2-draw Holdout-40 | Pass@2 57.5% | 14/14 requests";
      m1Val.textContent = "51.25%";
      m2Label.textContent = "Track 2 Offline Champion — E4B v2";
      m2Meta.textContent = "2-draw Holdout-40 | +36.4% vs v1 | 0/80 timeouts";
      m2Val.textContent = "18.75%";
      note.textContent = "550 live 4xL4 episodes executed offline with internet disabled.";
    }
  }

  buttons.forEach((btn) => {
    btn.addEventListener("click", () => setMode(btn.dataset.heroMode));
  });
}

function setupTabs() {
  const tablist = document.querySelector("[role='tablist']");
  if (!tablist) return;
  const tabs = Array.from(tablist.querySelectorAll("[role='tab']"));
  const panels = Array.from(document.querySelectorAll("[role='tabpanel']"));

  function activateTab(tab, moveFocus) {
    const targetId = tab.getAttribute("data-panel");
    tabs.forEach((t) => {
      const selected = t === tab;
      t.setAttribute("aria-selected", String(selected));
      t.tabIndex = selected ? 0 : -1;
    });
    panels.forEach((panel) => {
      const match = panel.id === targetId;
      panel.hidden = !match;
      if (match) {
        panel.tabIndex = 0;
      } else {
        panel.removeAttribute("tabindex");
      }
    });
    if (moveFocus) tab.focus();
    tab.scrollIntoView({ block: "nearest", inline: "nearest" });
  }

  tabs.forEach((tab, index) => {
    tab.addEventListener("click", () => activateTab(tab, false));
    tab.addEventListener("keydown", (event) => {
      let nextIndex = null;
      if (event.key === "ArrowRight") nextIndex = (index + 1) % tabs.length;
      if (event.key === "ArrowLeft") nextIndex = (index - 1 + tabs.length) % tabs.length;
      if (event.key === "Home") nextIndex = 0;
      if (event.key === "End") nextIndex = tabs.length - 1;
      if (nextIndex !== null) {
        event.preventDefault();
        activateTab(tabs[nextIndex], true);
      }
    });
  });
}

function setupExperimentTable() {
  const tbody = document.getElementById("exp-tbody");
  const filterButtons = document.querySelectorAll("[data-filter]");
  const sortSelect = document.getElementById("exp-sort");
  const liveStatus = document.getElementById("table-live-status");

  let activeFilter = "ALL";
  let activeSort = "private";

  function render() {
    let rows = EXPERIMENTS.filter((row) => {
      if (activeFilter === "ALL") return true;
      if (activeFilter === "LB") return row.mode === "LB" || row.mode === "Both";
      return row.track === activeFilter;
    });

    rows = rows.slice().sort((a, b) => {
      if (activeSort === "private") return b.privateSort - a.privateSort || b.offlineSort - a.offlineSort;
      if (activeSort === "offline") return b.offlineSort - a.offlineSort;
      return a.runtimeSort - b.runtimeSort;
    });

    tbody.replaceChildren(
      ...rows.map((row) => {
        const tr = document.createElement("tr");

        const th = document.createElement("th");
        th.scope = "row";
        th.innerHTML = `${row.profile}<br><span class="num" style="font-size:0.74rem;color:var(--ink-muted)">${row.digest}</span>`;
        tr.appendChild(th);

        const cells = [
          ["Track", `<span class="badge ${row.track === "31B" ? "badge-31b" : "badge-e4b"}">${row.track}</span>`],
          ["Architecture", row.arch],
          ["Offline Eval", `<span class="num">${row.offlineScore}</span>`],
          ["Public -> Private LB", `<span class="num">${row.lbPublic} -> ${row.lbPrivate}</span>`],
          ["Edit Errors / Runtime", `<span class="num">${row.editErr} | ${row.runtime}</span>`],
          ["Outcome", `<span class="badge ${row.statusClass}">${row.verdict}</span>`]
        ];

        cells.forEach(([label, html]) => {
          const td = document.createElement("td");
          td.setAttribute("data-label", label);
          td.innerHTML = html;
          tr.appendChild(td);
        });
        return tr;
      })
    );

    liveStatus.textContent = `Showing ${rows.length} of ${EXPERIMENTS.length} audited Sandhi runs.`;
  }

  filterButtons.forEach((btn) => {
    btn.addEventListener("click", () => {
      activeFilter = btn.dataset.filter;
      filterButtons.forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
      render();
    });
  });

  sortSelect.addEventListener("change", () => {
    activeSort = sortSelect.value;
    render();
  });

  render();
}

function setupSelectionTrap() {
  const autoBtn = document.getElementById("sim-auto");
  const manualBtn = document.getElementById("sim-manual");
  const rows = [
    { id: "sim-v5", ref: "59144087", auto: true, manual: true },
    { id: "sim-v3", ref: "59112123", auto: true, manual: false },
    { id: "sim-e4b", ref: "59050127", auto: false, manual: true }
  ];
  const verdict = document.getElementById("sim-verdict");

  function setPolicy(isManual) {
    autoBtn.setAttribute("aria-pressed", String(!isManual));
    manualBtn.setAttribute("aria-pressed", String(isManual));

    rows.forEach((item) => {
      const el = document.getElementById(item.id);
      const badge = el.querySelector("[data-slot-badge]");
      const picked = isManual ? item.manual : item.auto;
      el.classList.toggle("is-selected", picked);
      el.classList.toggle("is-dropped", !picked);
      badge.textContent = picked ? "SELECTED" : "DROPPED";
      badge.className = picked ? "badge badge-ok" : "badge badge-danger";
    });

    if (isManual) {
      verdict.className = "callout-strip is-safe";
      verdict.innerHTML =
        "<strong>Result with Manual Lock:</strong> Both prize tracks protected. Slot 1 scored <strong>0.13 Private</strong> (31B v5) and Slot 2 held <strong>0.06 Private</strong> (E4B v2) with 0.00 Public-to-Private drift.";
    } else {
      verdict.className = "callout-strip";
      verdict.innerHTML =
        "<strong>Result with Kaggle Auto-Select:</strong> Kaggle selects top 2 Public LB scores (0.15 + 0.13 = both 31B), silently <strong>disqualifying the team from the $10,000 Small Model Bonus</strong>.";
    }
  }

  autoBtn.addEventListener("click", () => setPolicy(false));
  manualBtn.addEventListener("click", () => setPolicy(true));
  setPolicy(true);
}

function setupCopyButton() {
  const btn = document.getElementById("copy-cli-btn");
  const pre = document.getElementById("repro-cli-code");
  const status = document.getElementById("copy-status");
  if (!btn || !pre) return;

  btn.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(pre.textContent.trim());
      status.textContent = "Copied verification commands to clipboard.";
      btn.textContent = "Copied";
      setTimeout(() => {
        btn.textContent = "Copy CLI";
      }, 2200);
    } catch {
      status.textContent = "Copy failed; please select the command text manually.";
    }
  });
}

document.addEventListener("DOMContentLoaded", () => {
  setupHeroToggle();
  setupTabs();
  setupExperimentTable();
  setupSelectionTrap();
  setupCopyButton();
});
