const SCENARIOS = {
  crash: {
    modelTitle: "31B v0 Baseline",
    m1: "think: 3072 | skill ON",
    m2: "no call-10 edit gate",
    p1: "skill_calls: 0/80",
    p2: "legacy prompt path",
    gradeTitle: "TIMEOUT",
    gradeLine1: "0 B saved",
    gradeBadge: "0.00 SCORE",
    gradeColor: "#b91c1c",
    steps: [
      {
        pos: [114, 18],
        label: "READ",
        color: "#b83b14",
        step: "1 / 5",
        ctx: "31%",
        err: "0",
        diff: "0 B",
        terminal: "$ load_skill('sandhi_core') # IGNORED\n> 31B dumps full file reads (84s elapsed)...",
        explain: "Baseline spent 3,072 thinking tokens reading large files before planning any write."
      },
      {
        pos: [370, 18],
        label: "WRITE",
        color: "#b91c1c",
        step: "2 / 5",
        ctx: "54%",
        err: "12",
        diff: "0 B",
        terminal: "tool: write_file('/tmp/repro.py', code)\nERROR FileWriteError: path must stay inside /workspace!",
        explain: "Aha! 78 out of 96 baseline write_file calls crashed because Container A forbids write_file outside /workspace."
      },
      {
        pos: [631, 18],
        label: "RETRY",
        color: "#b91c1c",
        step: "3 / 5",
        ctx: "79%",
        err: "78",
        diff: "0 B",
        terminal: "tool: write_file('/tmp/repro_2.py') -> ERROR\n[303.3s avg per task -> projecting 12.89h @ 150t]",
        explain: "Retrying /tmp writes burned turns and pushed average per-task latency past Kaggle's 12-hour global ceiling."
      },
      {
        pos: [873, 18],
        label: "CUTOFF",
        color: "#b91c1c",
        step: "4 / 5",
        ctx: "100%",
        err: "78",
        diff: "0 B",
        terminal: "Submission ref=58959615 -> Notebook Timeout (total_bytes = 0)",
        explain: "Global 12-hour clock expired across hidden tasks. Entire 25-hour queue cycle yielded zero bytes."
      }
    ]
  },
  overscript: {
    modelTitle: "E4B v4 Trap",
    m1: "think: 768 | 2-stage",
    m2: "3 scripts forced",
    p1: "51% -> 39% edit err",
    p2: "390 shell errors!",
    gradeTitle: "REGRESSED",
    gradeLine1: "13.75% H40",
    gradeBadge: "-2.0 TASKS",
    gradeColor: "#9a5b13",
    steps: [
      {
        pos: [114, 18],
        label: "HEREDOC",
        color: "#0f5e9c",
        step: "1 / 4",
        ctx: "38%",
        err: "1",
        diff: "0 B",
        terminal: "cat << 'EOF' > /tmp/repro.py ...\nOK (wrote repro in /tmp cleanly)",
        explain: "E4B followed the /tmp heredoc fix cleanly on Step 1."
      },
      {
        pos: [370, 18],
        label: "PARSE ERR",
        color: "#9a5b13",
        step: "2 / 4",
        ctx: "62%",
        err: "3",
        diff: "0 B",
        terminal: "edit_file(old_string=...) -> M08 tool_parser swallowed quote token!\nSwitching to /tmp/apply_fix.py + /tmp/cand_a.patch...",
        explain: "Under vLLM 0.19.1, small models frequently mis-close quote tokens in edit_file arguments (M08)."
      },
      {
        pos: [631, 18],
        label: "LOOP",
        color: "#b91c1c",
        step: "3 / 4",
        ctx: "88%",
        err: "390",
        diff: "120 B",
        terminal: "1,153 shell commands across 80 runs | 390 syntax/patch shell errors\n4B model stalled debugging its own bash scripts",
        explain: "Forcing 3 multi-script workflows onto a 4B model overloaded its reasoning budget, dropping Holdout-40 from 18.75% back to 13.75%."
      },
      {
        pos: [873, 18],
        label: "REJECTED",
        color: "#9a5b13",
        step: "4 / 4",
        ctx: "88%",
        err: "390",
        diff: "REJECTED",
        terminal: "Holdout-40 gate: E4B v4 (13.75%) REJECTED vs E4B v2 (18.75%)",
        explain: "2-draw Holdout-40 saved us from shipping this trap to Kaggle LB!"
      }
    ]
  },
  sandhi: {
    modelTitle: "Sandhi v5 / v2",
    m1: "think: 2560 (31B)",
    m2: "6 clean tools",
    p1: "M08 dormant fallback",
    p2: "pure LF validated",
    gradeTitle: "PASS",
    gradeLine1: "0 timeouts",
    gradeBadge: "104.8 KB",
    gradeColor: "#15803d",
    steps: [
      {
        pos: [114, 18],
        label: "LOCATE",
        color: "#0f5e9c",
        step: "1 / 4",
        ctx: "18%",
        err: "0",
        diff: "0 B",
        terminal: "$ git grep -nE 'get_dependant|solve_params' -- '*.py' | head -30\nCalls 1-4 locate exact file + line span (Call-10 edit gate armed)",
        explain: "Combined grep + targeted 60-120 line reads eliminate context bloat before ADK compacts history at 14k tokens."
      },
      {
        pos: [370, 18],
        label: "PATCH",
        color: "#b83b14",
        step: "2 / 4",
        ctx: "44%",
        err: "0",
        diff: "412 B",
        terminal: "Call 7: edit_file -> status: ok (or dormant /tmp/apply_fix.py if 1 fail)\n$ python3 -m py_compile $(git diff --name-only -- '*.py') -> PASS",
        explain: "By Call 10, real source code is patched and syntax-verified cleanly; zero test files touched (M14 guarded)."
      },
      {
        pos: [631, 18],
        label: "VERIFY",
        color: "#15803d",
        step: "3 / 4",
        ctx: "21%",
        err: "0",
        diff: "412 B",
        terminal: "E4B v2 Stage 2 (include_contents: none) / 31B v5 targeted pytest:\n$ pytest tests/test_target.py -k issue_case -> 1 passed (2.1s)",
        explain: "On E4B v2, Stage 2 starts with fresh context (21% pressure). On 31B v5, 3/3 Sanity-3 tasks hit explicit submit_patch."
      },
      {
        pos: [873, 18],
        label: "SUBMIT",
        color: "#15803d",
        step: "4 / 4",
        ctx: "24%",
        err: "0",
        diff: "104.8 KB",
        terminal: "submit_patch() -> patch_size=412 B -> Done\nFinal LB: 31B v5 = 0.13 Priv (Slot 1) | E4B v2 = 0.06 Priv (Slot 2)",
        explain: "Zero timeouts across E4B v2 (0/80) and healthy 104.8 KB output on 31B v5 matching EUR 4,500 LoRA on Private LB."
      }
    ]
  }
};

const EXPERIMENTS = [
  { profile: "31B v5 (Slot 1)", track: "31B", mode: "LB", digest: "1f958ed889d7", arch: "Lean 6-tool single agent (28 calls, 6.5m, think=2560)", offlineScore: "3/3 sanity3", offlinePct: 100, lbPublic: "0.15", lbPrivate: "0.13", privSort: 0.13, errTime: "18.2% | 233.6s", runtimeSort: 233.6, verdict: "Slot 1 Final (ties LoRA)", statusClass: "badge-ok" },
  { profile: "31B v3 (Champion H40)", track: "31B", mode: "Both", digest: "50546dddc5a2", arch: "2-stage SequentialAgent (think=1024, 4.5m cap)", offlineScore: "20.5/40 (51.3%)", offlinePct: 51.3, lbPublic: "0.13", lbPrivate: "0.13", privSort: 0.13, errTime: "5.06% | 245.7s", runtimeSort: 245.7, verdict: "0.00 drift, 14/14 requests", statusClass: "badge-ok" },
  { profile: "E4B v2 (Slot 2)", track: "E4B", mode: "Both", digest: "459798db7d0c", arch: "2-stage SequentialAgent (think=768 -> 1024)", offlineScore: "7.5/40 (18.8%)", offlinePct: 18.8, lbPublic: "0.06", lbPrivate: "0.06", privSort: 0.06, errTime: "50.96% | 111.8s", runtimeSort: 111.8, verdict: "Slot 2 Final (0/80 TO)", statusClass: "badge-ok" },
  { profile: "31B v0 (Baseline)", track: "31B", mode: "Both", digest: "0657e72e2feb", arch: "Single LlmAgent + skill (think=3072, 8.0m)", offlineScore: "19.0/40 (47.5%)", offlinePct: 47.5, lbPublic: "TO", lbPrivate: "TO", privSort: -1, errTime: "8.21% | 303.3s", runtimeSort: 303.3, verdict: "Hit 12h timeout + /tmp trap", statusClass: "badge-danger" },
  { profile: "31B v4 (think=768)", track: "31B", mode: "Offline", digest: "9d0819f23bf5", arch: "2-stage (think=768, 4.3m cap)", offlineScore: "17.0/40 (42.5%)", offlinePct: 42.5, lbPublic: "--", lbPrivate: "--", privSort: -2, errTime: "4.40% | 232.3s", runtimeSort: 232.3, verdict: "Rejected (0-6 vs v3)", statusClass: "badge-warn" },
  { profile: "E4B v6 (Single Lean)", track: "E4B", mode: "LB", digest: "1629c2735293", arch: "Lean 6-tool single agent (think=512, 6.0m)", offlineScore: "--", offlinePct: 0, lbPublic: "0.05", lbPrivate: "0.03", privSort: 0.03, errTime: "-- | ~22h LB", runtimeSort: 140, verdict: "Beaten by E4B v2 (0.06)", statusClass: "badge-warn" },
  { profile: "E4B v4 (Heavy Shell)", track: "E4B", mode: "Offline", digest: "7c5ed1535576", arch: "3 shell helpers forced onto E4B", offlineScore: "5.5/40 (13.8%)", offlinePct: 13.8, lbPublic: "--", lbPrivate: "--", privSort: -2, errTime: "390 errs | 125.8s", runtimeSort: 125.8, verdict: "Rejected (shell overload)", statusClass: "badge-warn" },
  { profile: "E4B v1 (Baseline)", track: "E4B", mode: "Offline", digest: "7a4fe54a041b", arch: "Single LlmAgent + skill (think=512)", offlineScore: "5.5/40 (13.8%)", offlinePct: 13.8, lbPublic: "--", lbPrivate: "--", privSort: -2, errTime: "51.97% | 81.9s", runtimeSort: 81.9, verdict: "High edit error rate", statusClass: "badge-warn" },
  { profile: "31B v6 (Dec 2 Queue)", track: "31B", mode: "LB", digest: "f816bd7d40c7", arch: "Crisp single agent (32 calls, think=1536)", offlineScore: "--", offlinePct: 0, lbPublic: "Queue", lbPrivate: "Queue", privSort: -1, errTime: "-- | 24h+ cutoff", runtimeSort: 999, verdict: "Missed Dec 2 23:59Z cutoff", statusClass: "badge-warn" }
];

const AST_BUGS = {
  fastapi: {
    c1t: "CALLER 1", c1n: "solve_dependencies()",
    c2t: "ASYNC HANDLER", c2n: "async get_body()",
    tgtt: "ASYNC TARGET", tgtn: "get_dependant():412",
    testn: "test_async_dep.py",
    sandhiOut: `$ python3 locate.py get_dependant
{
  "definitions": ["fastapi/dependencies/utils.py:412 (async=False)"],
  "callers": ["solve_dependencies:519", "RequestHandler:88"],
  "candidate_tests": ["tests/test_async_dep.py"],
  "elapsed_ms": 340
}
# verify_delta.py check: 1 file modified, tests/ untouched -> OK`,
    grepOut: `Call 1: get_code_subgraph('get_dependant') -> M09 INFINITE LOOP!
Call 2: git grep -n get_dependant -> 184 lines (truncated >5,000 chars!)
Call 3: read_file('utils.py', 1, 150) -> wrong helper lines
Call 4: find tests -name '*dep*.py' -> 23 files
... 6+ calls wasted before any source edit happens.`
  },
  rich: {
    c1t: "CALLER 1", c1n: "Console.print()",
    c2t: "MEASURER", c2n: "__rich_measure__()",
    tgtt: "TARGET CLASS", tgtn: "MarkupText:194",
    testn: "test_markup.py",
    sandhiOut: `$ python3 locate.py MarkupText
{
  "definitions": ["rich/markup.py:194 (class MarkupText)"],
  "callers": ["Console.render_str:902", "Text.from_markup:158"],
  "candidate_tests": ["tests/test_markup.py"],
  "elapsed_ms": 210
}
# Sanity-3 rich_2725 solved in 141.7s (12 calls total, 0 errors).`,
    grepOut: `Call 1: git grep -n markup -> 410 matches!
Call 2: pytest tests/ -> RUNNING FULL SUITE (timed out >180s!)
... Running bare pytest instead of targeted test burns budget fast.`
  },
  requests: {
    c1t: "CALLER 1", c1n: "Session.send()",
    c2t: "REDIRECT MIXIN", c2n: "rebuild_auth()",
    tgtt: "TARGET METHOD", tgtn: "resolve_redirects:142",
    testn: "test_requests.py",
    sandhiOut: `$ python3 locate.py resolve_redirects
{
  "definitions": ["requests/sessions.py:142"],
  "callers": ["Session.send:688", "rebuild_method:254"],
  "candidate_tests": ["tests/test_requests.py"],
  "elapsed_ms": 180
}
# Holdout-40 result: 31B v3 solved 14/14 (100%) on psf/requests!`,
    grepOut: `Call 1: write_file('/tmp/check_redirect.py') -> FileWriteError!
Call 2: edited tests/test_requests.py -> Stripped & Reset in Container B!
# Touching any tests/* file wastes turns because Container B resets tests/.`
  }
};

function setupHeroToggle() {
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
      note.textContent = "Manually selected finals; matches EUR 4,500 / 26k-attempt LoRA on Private LB.";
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

  liveBtn.addEventListener("click", () => setMode("live"));
  h40Btn.addEventListener("click", () => setMode("h40"));
}

function setupTrajectoryLab() {
  const scenarioBtns = document.querySelectorAll("[data-scenario]");
  const playBtn = document.getElementById("traj-play-btn");
  const stepBtn = document.getElementById("traj-step-btn");
  const resetBtn = document.getElementById("traj-reset-btn");

  const pktGroup = document.getElementById("packet-group");
  const pktRect = pktGroup.querySelector("rect");
  const pktText = document.getElementById("packet-text");

  const els = {
    mTitle: document.getElementById("svg-model-title"),
    m1: document.getElementById("svg-model-line1"),
    m2: document.getElementById("svg-model-line2"),
    p1: document.getElementById("svg-parser-line1"),
    p2: document.getElementById("svg-parser-line2"),
    gTitle: document.getElementById("svg-grade-title"),
    g1: document.getElementById("svg-grade-line1"),
    gBadge: document.getElementById("svg-grade-badge"),
    nGrade: document.getElementById("node-ctnb"),
    tStep: document.getElementById("tele-step"),
    tCtx: document.getElementById("tele-ctx"),
    tErr: document.getElementById("tele-err"),
    tDiff: document.getElementById("tele-diff"),
    term: document.getElementById("trace-terminal"),
    expl: document.getElementById("trace-explain")
  };

  let currentKey = "sandhi";
  let stepIdx = 0;
  let playing = !window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  let timerId = null;

  function render() {
    const sc = SCENARIOS[currentKey];
    const st = sc.steps[stepIdx];

    els.mTitle.textContent = sc.modelTitle;
    els.m1.textContent = sc.m1;
    els.m2.textContent = sc.m2;
    els.p1.textContent = sc.p1;
    els.p2.textContent = sc.p2;
    els.gTitle.textContent = sc.gradeTitle;
    els.g1.textContent = sc.gradeLine1;
    els.gBadge.textContent = sc.gradeBadge;
    els.gBadge.setAttribute("fill", sc.gradeColor);
    els.nGrade.setAttribute("stroke", sc.gradeColor);

    pktGroup.style.transform = `translate(${st.pos[0]}px, ${st.pos[1]}px)`;
    pktRect.setAttribute("fill", st.color);
    pktText.textContent = st.label;

    els.tStep.textContent = st.step;
    els.tCtx.textContent = st.ctx;
    els.tErr.textContent = st.err;
    els.tDiff.textContent = st.diff;
    els.term.textContent = st.terminal;
    els.expl.textContent = st.explain;
    playBtn.textContent = playing ? "Pause" : "Play";
  }

  function advance() {
    const steps = SCENARIOS[currentKey].steps;
    stepIdx = (stepIdx + 1) % steps.length;
    render();
  }

  function syncTimer() {
    if (timerId) clearInterval(timerId);
    timerId = playing ? setInterval(advance, 2400) : null;
  }

  scenarioBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      currentKey = btn.dataset.scenario;
      stepIdx = 0;
      scenarioBtns.forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
      render();
    });
  });

  playBtn.addEventListener("click", () => {
    playing = !playing;
    render();
    syncTimer();
  });

  stepBtn.addEventListener("click", () => {
    playing = false;
    advance();
    syncTimer();
  });

  resetBtn.addEventListener("click", () => {
    stepIdx = 0;
    render();
  });

  render();
  syncTimer();
}

function setupClockRace() {
  const slider = document.getElementById("task-slider");
  const countEl = document.getElementById("slider-task-count");
  const replayBtn = document.getElementById("run-race-btn");

  const runners = [
    { key: "v0", sec: 303.3, suffix: "TIMEOUT (>12h)", bar: document.getElementById("race-v0-bar"), lbl: document.getElementById("race-v0-label") },
    { key: "v3", sec: 225.0, suffix: "72.1 KB", bar: document.getElementById("race-v3-bar"), lbl: document.getElementById("race-v3-label") },
    { key: "v5", sec: 233.6, suffix: "0.15->0.13", bar: document.getElementById("race-v5-bar"), lbl: document.getElementById("race-v5-label") },
    { key: "e4b", sec: 111.8, suffix: "0.06->0.06", bar: document.getElementById("race-e4b-bar"), lbl: document.getElementById("race-e4b-label") }
  ];

  function updateBars(animateReset) {
    const tasks = Number(slider.value);
    countEl.textContent = `${tasks} tasks`;

    if (animateReset) {
      runners.forEach((r) => { r.bar.style.width = "0%"; });
      requestAnimationFrame(() => requestAnimationFrame(() => updateBars(false)));
      return;
    }

    runners.forEach((r) => {
      const hours = (tasks * r.sec) / 3600 + 0.25; // +15m vLLM cold start
      const pct = Math.min(100, (hours / 16) * 100);
      const hitCliff = hours > 12.0;
      r.bar.style.width = `${pct.toFixed(1)}%`;
      r.lbl.textContent = hitCliff
        ? `${hours.toFixed(2)}h — CRASHES (>12h Wall!)`
        : `${hours.toFixed(2)}h (${r.suffix})`;
    });
  }

  slider.addEventListener("input", () => updateBars(false));
  replayBtn.addEventListener("click", () => updateBars(true));
  updateBars(false);
}

function setupAstLab() {
  const bugBtns = document.querySelectorAll("[data-ast-bug]");
  const modeBtns = document.querySelectorAll("[data-ast-mode]");
  let activeBug = "fastapi";
  let activeMode = "sandhi";

  const outPre = document.getElementById("ast-output-pre");
  const c1t = document.getElementById("ast-c1-t");
  const c1n = document.getElementById("ast-c1-n");
  const c2t = document.getElementById("ast-c2-t");
  const c2n = document.getElementById("ast-c2-n");
  const tgtt = document.getElementById("ast-tgt-t");
  const tgtn = document.getElementById("ast-tgt-n");
  const testn = document.getElementById("ast-test-n");
  const callers = ["ast-n-caller1", "ast-n-caller2", "ast-n-test", "ast-n-guard"].map((id) => document.getElementById(id));

  function render() {
    const b = AST_BUGS[activeBug];
    c1t.textContent = b.c1t;
    c1n.textContent = b.c1n;
    c2t.textContent = b.c2t;
    c2n.textContent = b.c2n;
    tgtt.textContent = b.tgtt;
    tgtn.textContent = b.tgtn;
    testn.textContent = b.testn;
    outPre.textContent = activeMode === "sandhi" ? b.sandhiOut : b.grepOut;
    callers.forEach((el) => {
      el.style.opacity = activeMode === "sandhi" ? "1" : "0.42";
    });
  }

  bugBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      activeBug = btn.dataset.astBug;
      bugBtns.forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
      render();
    });
  });

  modeBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      activeMode = btn.dataset.astMode;
      modeBtns.forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
      render();
    });
  });

  render();
}

function setupNoiseAndTrap() {
  const rerollBtn = document.getElementById("reroll-btn");
  const dot = document.getElementById("reroll-group");
  const rerollStatus = document.getElementById("reroll-status");
  const samples = [
    { pub: "0.15", priv: "0.15" },
    { pub: "0.20", priv: "0.13" },
    { pub: "0.13", priv: "0.18" },
    { pub: "0.17", priv: "0.12" },
    { pub: "0.18", priv: "0.13" },
    { pub: "0.15", priv: "0.17" }
  ];
  let idx = 0;

  rerollBtn.addEventListener("click", () => {
    idx = (idx + 1) % samples.length;
    const s = samples[idx];
    const x = 56 + (Number(s.pub) / 0.26) * 364;
    const y = 226 - (Number(s.priv) / 0.36) * 204;
    dot.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px)`;
    rerollStatus.textContent = `Simulated identical-zip seed #${idx + 1}: Public ${s.pub} -> Private ${s.priv} (+-0.055 continuous-batching jitter).`;
  });

  const autoBtn = document.getElementById("sim-auto");
  const manualBtn = document.getElementById("sim-manual");
  const verdict = document.getElementById("sim-verdict");
  const rows = [
    { id: "sim-v5", auto: true, manual: true },
    { id: "sim-v3", auto: true, manual: false },
    { id: "sim-e4b", auto: false, manual: true }
  ];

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
    verdict.className = isManual ? "callout-strip is-safe" : "callout-strip";
    verdict.innerHTML = isManual
      ? "<strong>Manual Lock:</strong> Both prize tracks protected. Slot 1 scored <strong>0.13 Private</strong> (31B v5) and Slot 2 held <strong>0.06 Private</strong> (E4B v2)."
      : "<strong>Kaggle Auto-Select:</strong> Top 2 Public scores (0.15 + 0.13 = both 31B) silently <strong>disqualify the team from the $10,000 Small Model Bonus</strong>.";
  }

  autoBtn.addEventListener("click", () => setPolicy(false));
  manualBtn.addEventListener("click", () => setPolicy(true));
  setPolicy(true);
}

function setupExperimentTable() {
  const tbody = document.getElementById("exp-tbody");
  const filterBtns = document.querySelectorAll("[data-filter]");
  const sortSelect = document.getElementById("exp-sort");
  const liveStatus = document.getElementById("table-live-status");
  let activeFilter = "ALL";
  let activeSort = "private";

  function render() {
    let rows = EXPERIMENTS.filter((r) => {
      if (activeFilter === "ALL") return true;
      if (activeFilter === "LB") return r.mode === "LB" || r.mode === "Both";
      return r.track === activeFilter;
    }).sort((a, b) => {
      if (activeSort === "private") return b.privSort - a.privSort || b.offlinePct - a.offlinePct;
      if (activeSort === "offline") return b.offlinePct - a.offlinePct;
      return a.runtimeSort - b.runtimeSort;
    });

    tbody.replaceChildren(
      ...rows.map((r) => {
        const tr = document.createElement("tr");
        const th = document.createElement("th");
        th.scope = "row";
        th.innerHTML = `${r.profile}<br><span class="num" style="font-size:0.74rem;color:var(--ink-muted)">${r.digest}</span>`;
        tr.appendChild(th);

        const cells = [
          ["Track", `<span class="badge ${r.track === "31B" ? "badge-31b" : "badge-e4b"}">${r.track}</span>`],
          ["Architecture", r.arch],
          ["Offline Eval", `<div class="mini-bar-wrap"><div class="mini-bar"><span class="${r.track === "E4B" ? "is-e4b" : ""}" style="width:${r.offlinePct}%"></span></div><span class="num">${r.offlineScore}</span></div>`],
          ["Public -> Private", `<span class="num">${r.lbPublic} -&gt; ${r.lbPrivate}</span>`],
          ["Edit Errs / Time", `<span class="num">${r.errTime}</span>`],
          ["Outcome", `<span class="badge ${r.statusClass}">${r.verdict}</span>`]
        ];
        cells.forEach(([lbl, html]) => {
          const td = document.createElement("td");
          td.setAttribute("data-label", lbl);
          td.innerHTML = html;
          tr.appendChild(td);
        });
        return tr;
      })
    );
    liveStatus.textContent = `Showing ${rows.length} of ${EXPERIMENTS.length} runs.`;
  }

  filterBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      activeFilter = btn.dataset.filter;
      filterBtns.forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
      render();
    });
  });
  sortSelect.addEventListener("change", () => {
    activeSort = sortSelect.value;
    render();
  });
  render();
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
      setTimeout(() => { btn.textContent = "Copy CLI"; }, 2200);
    } catch {
      status.textContent = "Copy failed; please select text manually.";
    }
  });
}

document.addEventListener("DOMContentLoaded", () => {
  setupHeroToggle();
  setupTrajectoryLab();
  setupClockRace();
  setupAstLab();
  setupNoiseAndTrap();
  setupExperimentTable();
  setupCopyButton();
});
