"""Deterministic Holdout-40 split and offline Kaggle 4xL4 notebook generator.

Builds self-contained, zero-internet Kaggle 4xL4 evaluation notebooks that:
1. Validate every embedded Sandhi submission directory via `validate_submission_dir`
   before notebook generation (enforcing INV-1, INV-2, INV-3).
2. Replicate Kaggle's official Phase 1/Phase 2 scorer environment (`cp313` clean
   venv, official wheels, shims, and per-task calibration pins, mounting
   community datasets `zbigniewkirchner/gemma-4-agent-local-eval-wheels` &
   `zbigniewkirchner/gemma-4-agent-local-eval-pythons` and matching local
   calibration patterns) so 100% of our 114 doubly-verified sound tasks are
   genuinely gradable offline.
3. Checkpoint per-task outcomes, traces diagnostics, and comparative summaries
   into `/kaggle/working/` (keeping temporary runtime/venv files in `/tmp/` to
   stay well below Kaggle's 500-output-file cap).
"""
from __future__ import annotations

import base64
import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

from sandhi.validator import ValidationReport, validate_submission_dir

KAGGLE_KERNELS_PUSH_URL = "https://www.kaggle.com/api/v1/kernels/push"
TEXT_EXTENSIONS = frozenset({".yaml", ".yml", ".md", ".txt", ".py", ".json"})

# 3-task sanity split spanning 3 distinct repos (all doubly-verified sound).
SANITY_3_TASK_IDS: tuple[str, ...] = (
    "fastapi_11194",
    "rich_2725",
    "httpx_3672",
)

# Canonical 40-task deterministic stratified split sampled (seed=42) from the
# 114 doubly-verified sound public tasks (Docker empty-fail + gold-pass AND
# Kaggle scorer-like sandbox gold-pass):
#   16 fastapi/fastapi + 16 Textualize/rich + 7 psf/requests + 1 encode/httpx = 40.
# Interleaved by repository with SANITY_3_TASK_IDS first so partial checkpoints
# remain stratified and directly comparable to 3-task sanity runs.
HOLDOUT_40_TASK_IDS: tuple[str, ...] = (
    "fastapi_11194",
    "rich_2725",
    "httpx_3672",
    "fastapi_12942",
    "rich_3006",
    "requests_6644",
    "fastapi_13786",
    "rich_3043",
    "fastapi_13920",
    "rich_3063",
    "requests_7205",
    "fastapi_14099",
    "rich_3105",
    "fastapi_14246",
    "rich_3296",
    "requests_7309",
    "fastapi_14303",
    "rich_3454",
    "fastapi_14306",
    "rich_3468",
    "requests_7315",
    "fastapi_14360",
    "rich_3472",
    "fastapi_14583",
    "rich_3718",
    "requests_7328",
    "fastapi_14616",
    "rich_3777",
    "fastapi_14794",
    "rich_3782",
    "requests_7427",
    "fastapi_14962",
    "rich_3882",
    "fastapi_15023",
    "rich_3934",
    "requests_7505",
    "fastapi_15661",
    "rich_3953",
    "fastapi_5624",
    "rich_4076",
)

HOLDOUT_40_REPO_COUNTS: dict[str, int] = {
    "fastapi/fastapi": 16,
    "Textualize/rich": 16,
    "psf/requests": 7,
    "encode/httpx": 1,
}

KAGGLE_BYOD_DOCKER_IMAGE = (
    "gcr.io/kaggle-private-byod/python@sha256:"
    "37c64f7dd9c54116ecd1bcc88817c5469b88387388fade02bfa8bf3fc647d461"
)
KAGGLE_MACHINE_SHAPE_L4X4 = "NvidiaL4"
KAGGLE_COMPETITION_SLUG = "gemma-4-developer-agent"
KAGGLE_EVAL_DATASETS: tuple[str, ...] = (
    "metric/gemma-4-developer-agent-wheelhouse",
    "zbigniewkirchner/gemma-4-agent-local-eval-wheels",
    "zbigniewkirchner/gemma-4-agent-local-eval-pythons",
)
MODEL_DATA_SOURCES: dict[str, str] = {
    "gemma-4-31b-it-qat-w4a16-ct": "google/gemma-4/Other/gemma-4-31b-it-qat-w4a16-ct/2",
    "gemma-4-12b-it-qat-w4a16-ct": "google/gemma-4/Other/gemma-4-12b-it-qat-w4a16-ct/2",
    "gemma-4-e4b-it-qat-w4a16-ct": "google/gemma-4/Other/gemma-4-e4b-it-qat-w4a16-ct/2",
    "gemma-4-e2b-it-qat-w4a16-ct": "google/gemma-4/Other/gemma-4-e2b-it-qat-w4a16-ct/2",
}


def task_id_to_repo(task_id: str) -> str:
    prefix = task_id.split("_", 1)[0]
    mapping = {
        "fastapi": "fastapi/fastapi",
        "rich": "Textualize/rich",
        "requests": "psf/requests",
        "httpx": "encode/httpx",
    }
    if prefix not in mapping:
        raise ValueError(f"Unknown task_id repo prefix: {task_id!r}")
    return mapping[prefix]


@dataclass(frozen=True)
class EmbeddedProfile:
    name: str
    model: str
    bundle_digest: str
    total_bytes: int
    file_count: int
    files_utf8: dict[str, str]
    files_b64: dict[str, str]


def _embed_validated_profile(submission_dir: Path) -> tuple[EmbeddedProfile, ValidationReport]:
    report = validate_submission_dir(submission_dir)
    if not report.ok:
        err_summary = "; ".join(f"[{e.code}] {e.path}: {e.message}" for e in report.errors)
        raise ValueError(f"Submission {submission_dir} failed validation: {err_summary}")
    root_dir = submission_dir.resolve()
    files_utf8: dict[str, str] = {}
    files_b64: dict[str, str] = {}
    for p in sorted(
        (q for q in root_dir.rglob("*") if q.is_file()),
        key=lambda q: q.relative_to(root_dir).as_posix(),
    ):
        rel = p.relative_to(root_dir).as_posix()
        raw = p.read_bytes()
        if p.suffix.lower() in TEXT_EXTENSIONS:
            files_utf8[rel] = raw.decode("utf-8")
        else:
            files_b64[rel] = base64.b64encode(raw).decode("ascii")
    model = next(iter(report.models))
    profile = EmbeddedProfile(
        name=root_dir.name,
        model=model,
        bundle_digest=report.bundle_digest,
        total_bytes=report.total_bytes,
        file_count=report.file_count,
        files_utf8=files_utf8,
        files_b64=files_b64,
    )
    return profile, report


def _md_cell(cell_id: str, text: str) -> dict[str, Any]:
    return {
        "id": cell_id,
        "cell_type": "markdown",
        "metadata": {},
        "source": text,
    }


def _code_cell(cell_id: str, code: str) -> dict[str, Any]:
    return {
        "id": cell_id,
        "cell_type": "code",
        "metadata": {"trusted": True},
        "outputs": [],
        "execution_count": None,
        "source": code,
    }


_CELL_1_SETUP = r'''import glob
import importlib
import logging
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

RUN_START_TS = time.time()

# Set critical vLLM (tp=4) and offline LiteLLM env vars BEFORE importing torch.
for _k, _v in {
    "TRANSFORMERS_NO_TF": "1",
    "TRANSFORMERS_NO_FLAX": "1",
    "TRANSFORMERS_OFFLINE": "1",
    "VLLM_NO_USAGE_STATS": "1",
    "VLLM_WORKER_MULTIPROC_METHOD": "spawn",
    "VLLM_ENGINE_READY_TIMEOUT_S": "1200",
    "VLLM_MEMORY_PROFILER_ESTIMATE_CUDAGRAPHS": "1",
    "NCCL_DEBUG": "WARN",
    "LITELLM_LOCAL_MODEL_COST_MAP": "True",
    "LITELLM_TELEMETRY": "False",
    "LITELLM_LOG": "WARNING",
    "OPENAI_API_KEY": "EMPTY",
    "LOCAL_API_KEY": "EMPTY",
    "PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True",
    "OTEL_SDK_DISABLED": "true",
    "OTEL_PYTHON_DISABLED": "true",
    "TOKENIZERS_PARALLELISM": "false",
}.items():
    os.environ.setdefault(_k, _v)


def _silence_loggers() -> None:
    for name in (
        "LiteLLM",
        "LiteLLM Router",
        "LiteLLM Proxy",
        "litellm",
        "httpx",
        "httpcore",
        "openai",
        "urllib3",
        "opentelemetry",
        "opentelemetry.context",
    ):
        lg = logging.getLogger(name)
        lg.setLevel(logging.WARNING)
        if "litellm" in name.lower():
            lg.propagate = False
            lg.handlers.clear()


_silence_loggers()

WORKING_DIR = Path("/kaggle/working")
WORKING_DIR.mkdir(parents=True, exist_ok=True)
RUNTIME_DIR = Path("/tmp/sandhi_runtime")
RUNTIME_DIR.mkdir(parents=True, exist_ok=True)


def _find_input_dir(pattern: str, label: str) -> Path:
    hits = sorted(glob.glob(f"/kaggle/input/**/{pattern}", recursive=True))
    assert hits, f"Missing required input {label} matching {pattern!r} under /kaggle/input"
    return Path(hits[0]).parent


COMP_DIR = _find_input_dir("tasks.jsonl", "competition data")
WHEELHOUSE_DIR = _find_input_dir("adk_submission-*.whl", "official wheelhouse")
EXTRA_WHEELS_DIR = _find_input_dir("inline_snapshot-*.whl", "local eval wheels")
PYTHONS_DIR = _find_input_dir("cpython-3.13-linux.tgz.bin", "local eval pythons")

print(f"COMP_DIR         : {COMP_DIR}")
print(f"WHEELHOUSE_DIR   : {WHEELHOUSE_DIR}")
print(f"EXTRA_WHEELS_DIR : {EXTRA_WHEELS_DIR}")
print(f"PYTHONS_DIR      : {PYTHONS_DIR}")

# Remove broken cutlass .pth hooks if present.
for pth_pattern in (
    "/usr/local/lib/python*/dist-packages/*cutlass*.pth",
    "/usr/local/lib/python*/site-packages/*cutlass*.pth",
):
    for pth in glob.glob(pth_pattern):
        try:
            os.unlink(pth)
        except OSError:
            pass

# Restore PEP 440 '+cu128' wheel filenames stripped by Kaggle uploads.
tmp_whl = RUNTIME_DIR / "wheelhouse"
tmp_whl.mkdir(parents=True, exist_ok=True)
for w in WHEELHOUSE_DIR.glob("*.whl"):
    if "cutlass" in w.name.lower():
        continue
    t_name = (
        w.name.replace("cu128", "+cu128")
        if ("cu128" in w.name and "+" not in w.name)
        else w.name
    )
    target = tmp_whl / t_name
    if not target.exists():
        try:
            os.symlink(w, target)
        except OSError:
            shutil.copyfile(w, target)

wheels = sorted(str(w) for w in tmp_whl.glob("*.whl"))
print(f"Installing {len(wheels)} official offline wheels...", flush=True)
subprocess.run(
    [sys.executable, "-m", "pip", "install", "-q", "--no-deps", "--force-reinstall", *wheels],
    check=True,
)
importlib.invalidate_caches()
_silence_loggers()

import torch

assert torch.cuda.is_available(), "CUDA GPU is required for Kaggle 4xL4 evaluation."
GPU_COUNT = torch.cuda.device_count()
total_vram_gb = sum(
    torch.cuda.get_device_properties(i).total_memory / (1024 ** 3) for i in range(GPU_COUNT)
)
print(
    f"GPU check OK: {GPU_COUNT}x {torch.cuda.get_device_properties(0).name} "
    f"({total_vram_gb:.1f} GiB total VRAM) | setup elapsed={time.time() - RUN_START_TS:.1f}s",
    flush=True,
)
'''

_CELL_2_SANDBOX = r'''import re
import tarfile
import tomllib
import zipfile

from packaging.requirements import Requirement
from packaging.version import Version
import swegemma.harness.agent_runner as agent_runner
import swegemma.harness.verification as verification

# Replicate docker/Dockerfile.sandbox (Python 3.13, pytest 8.4.2, competition
# wheels + shims) inside /tmp/sandhi_runtime so subprocess sandbox matches
# Phase 2 grading on 100% of our 114 doubly-verified sound tasks.
def _wheel_fits(wheel: Path, tag: str) -> bool:
    py, abi, plat = wheel.name[:-4].split("-")[-3:]
    if plat != "any" and "linux" not in plat:
        return False
    if abi == "abi3":
        return int(py.split(".")[0][2:]) <= int(tag[2:])
    return any(t.startswith("py3") for t in py.split(".")) or tag in py.split(".")


def _norm_pkg(name: str) -> str:
    return re.sub(r"[-_.]+", "_", name).lower()


WHEELS_INDEX: dict[str, list[tuple[Version, Path]]] = {}
for w in [
    *(COMP_DIR / "wheels").glob("*.whl"),
    *EXTRA_WHEELS_DIR.glob("*.whl"),
    *PYTHONS_DIR.glob("*.whl"),
]:
    parts = w.name.split("-")
    pkg_name, ver_str = parts[0], parts[1]
    WHEELS_INDEX.setdefault(_norm_pkg(pkg_name), []).append((Version(ver_str), w))

OWN_PKG = {
    "fastapi/fastapi": "fastapi",
    "Textualize/rich": "rich",
    "psf/requests": "requests",
    "encode/httpx": "httpx",
}
ONLY_FOR_REPO = {
    "pytest_httpbin": {"psf/requests"},
    "httpbin": {"psf/requests"},
    "flasgger": {"psf/requests"},
    "brotlicffi": {"psf/requests", "encode/httpx"},
    "brotli": {"encode/httpx"},
    "zstandard": {"encode/httpx"},
}

CALIBRATION = {
    "rich_3064": {"pygments": "2.15.1"},
    "rich_3130": {"pygments": "2.15.1"},
    "rich_3296": {"pygments": "2.16.1"},
    "rich_3469": {"pygments": "2.18.0"},
    "rich_3782": {"pygments": "2.19.2"},
    "rich_4070": {"pygments": "2.19.2"},
    "rich_4079": {"pygments": "2.20.0"},
    "requests_6589": {"werkzeug": "2.3.8", "flask": "2.3.3"},
    "requests_6592": {"werkzeug": "2.3.8", "flask": "2.3.3"},
    "requests_6629": {"werkzeug": "2.3.8", "flask": "2.3.3"},
}
TASK_PYTHON = {"requests_6757": "cp312", "rich_3472": "cp312"}
ASYNC_TESTS = {"fastapi_15745", "fastapi_15763", "fastapi_15785"}
NO_CERT_TIME = {"requests_6757"}

HOST_TAG = f"cp{sys.version_info.major}{sys.version_info.minor}"
PYTHONS: dict[str, Path] = {HOST_TAG: Path(sys.executable)}


def _python_exe(tag: str) -> Path:
    if tag not in PYTHONS:
        ver = f"{tag[2]}.{tag[3:]}"
        dest = RUNTIME_DIR / f"py_{tag}"
        exe = dest / "python" / "bin" / f"python{ver}"
        if not exe.exists():
            dest.mkdir(parents=True, exist_ok=True)
            with tarfile.open(PYTHONS_DIR / f"cpython-{ver}-linux.tgz.bin", "r:gz") as tf:
                tf.extractall(dest)
        PYTHONS[tag] = exe
    return PYTHONS[tag]


SHIMS_DIR = RUNTIME_DIR / "shims"
(SHIMS_DIR / "swe_async_shim-0.1.dist-info").mkdir(parents=True, exist_ok=True)
(SHIMS_DIR / "swe_async_shim-0.1.dist-info" / "METADATA").write_text(
    "Metadata-Version: 2.1\nName: swe-async-shim\nVersion: 0.1\n",
    encoding="utf-8",
)
(SHIMS_DIR / "swe_async_shim-0.1.dist-info" / "entry_points.txt").write_text(
    "[pytest11]\nswe_async_shim = swe_async_shim\n",
    encoding="utf-8",
)
(SHIMS_DIR / "swe_async_shim.py").write_text(
    "import asyncio, inspect\n"
    "import pytest\n\n"
    "@pytest.hookimpl(tryfirst=True)\n"
    "def pytest_pyfunc_call(pyfuncitem):\n"
    "    if inspect.iscoroutinefunction(pyfuncitem.obj):\n"
    "        asyncio.run(pyfuncitem.obj(**{a: pyfuncitem.funcargs[a] for a in pyfuncitem._fixtureinfo.argnames}))\n"
    "        return True\n",
    encoding="utf-8",
)
(SHIMS_DIR / "swe_no_cert_time.py").write_text(
    "import ssl\n"
    "_new = ssl.SSLContext.__new__\n\n"
    "def _new_no_time(cls, *args, **kwargs):\n"
    "    ctx = _new(cls, *args, **kwargs)\n"
    "    ctx.verify_flags |= 0x200000\n"
    "    return ctx\n\n"
    "ssl.SSLContext.__new__ = staticmethod(_new_no_time)\n",
    encoding="utf-8",
)

IMAGE_FOLDERS: dict[tuple[str, str], tuple[Path, dict[str, Path]]] = {}


def _image_folder(repo: str, tag: str) -> tuple[Path, dict[str, Path]]:
    key = (repo, tag)
    if key in IMAGE_FOLDERS:
        return IMAGE_FOLDERS[key]
    chosen: dict[str, Path] = {}
    for name, options in WHEELS_INDEX.items():
        opts = [(v, w) for v, w in options if _wheel_fits(w, tag)]
        if not opts or name == OWN_PKG[repo] or (name in ONLY_FOR_REPO and repo not in ONLY_FOR_REPO[name]):
            continue
        from_comp = [(v, w) for v, w in opts if w.parent == COMP_DIR / "wheels"]
        if name in ("pytest", "pytest_timeout"):
            chosen[name] = next(w for v, w in opts if str(v) in ("8.4.2", "2.1.0"))
        elif from_comp:
            chosen[name] = max(from_comp)[1]
        elif name != "pygments":
            chosen[name] = max(opts)[1]
    folder = RUNTIME_DIR / f"image_{OWN_PKG[repo]}_{tag}"
    shutil.rmtree(folder, ignore_errors=True)
    subprocess.run(
        [
            str(_python_exe(tag)),
            "-m",
            "pip",
            "install",
            "-q",
            "--no-index",
            "--no-deps",
            "--ignore-requires-python",
            "--target",
            str(folder),
            *map(str, chosen.values()),
        ],
        check=True,
    )
    for shim in ("imp.py", "telnetlib.py"):
        shutil.copy(COMP_DIR / "docker" / shim, folder / shim)
    IMAGE_FOLDERS[key] = (folder, chosen)
    return IMAGE_FOLDERS[key]


def _poetry_to_pep440(spec) -> str:
    spec_s = spec if isinstance(spec, str) else spec.get("version", "")
    m = re.fullmatch(r"\^(\d+)(\.\d+)?(\.\d+)?", spec_s.strip())
    if m:
        return f">={spec_s.strip()[1:]},<{int(m.group(1)) + 1}"
    return "" if spec_s.strip() == "*" else spec_s


def _snapshot_versions(workspace: str, repo: str, tag: str, chosen: dict[str, Path]) -> dict[str, Path]:
    try:
        data = tomllib.loads(Path(workspace, "pyproject.toml").read_text(encoding="utf-8"))
    except Exception:
        data = {}
    queue = list(data.get("project", {}).get("dependencies", []))
    queue += [
        n + _poetry_to_pep440(s)
        for n, s in data.get("tool", {}).get("poetry", {}).get("dependencies", {}).items()
        if n != "python"
    ]
    picks: dict[str, Path] = {}
    seen: set[str] = set()
    while queue:
        try:
            req = Requirement(queue.pop(0))
        except Exception:
            continue
        k = _norm_pkg(req.name)
        if k in seen or k == OWN_PKG.get(repo) or (req.marker and not req.marker.evaluate({"extra": ""})):
            continue
        seen.add(k)
        opts = [
            (v, w)
            for v, w in WHEELS_INDEX.get(k, [])
            if _wheel_fits(w, tag)
            and req.specifier.contains(v, prereleases=True)
            and not (k in ONLY_FOR_REPO and repo not in ONLY_FOR_REPO[k])
        ]
        if opts:
            best = max(opts)[1]
            if best != chosen.get(k):
                picks[k] = best
            with zipfile.ZipFile(best) as zf:
                meta = next(n for n in zf.namelist() if n.endswith(".dist-info/METADATA"))
                queue += [
                    ln.split(":", 1)[1].strip()
                    for ln in zf.read(meta).decode("utf-8", errors="ignore").splitlines()
                    if ln.startswith("Requires-Dist:")
                ]
    return picks


CURRENT_TASK_CTX = {"task_id": None}


def setup_scorer_like_sandbox(docker, sandbox_id, repo="", **kwargs):
    task_id = CURRENT_TASK_CTX["task_id"]
    tag = TASK_PYTHON.get(task_id, "cp313")
    site = Path(
        docker.exec(
            sandbox_id,
            'python -c "import site; print(site.getsitepackages()[0])"',
        ).stdout.strip()
    )
    if tag != HOST_TAG:
        venv_dir = site.parents[2]
        subprocess.run(
            [str(_python_exe(tag)), "-m", "venv", "--clear", "--without-pip", str(venv_dir)],
            check=True,
        )
        site = next(venv_dir.glob("lib/python3*/site-packages"))
    workspace = docker.exec(sandbox_id, "pwd").stdout.strip()
    folder, chosen = _image_folder(repo, tag)
    (site / "00_src.pth").write_text(f"{workspace}/src\n{workspace}\n", encoding="utf-8")
    (site / "01_image.pth").write_text(f"{folder}\n", encoding="utf-8")
    (site / "zz_workspace_paths.pth").write_text(
        "\n".join(
            str(p) for p in Path(workspace).iterdir() if p.is_dir() and not p.name.startswith(".")
        )
        + "\n",
        encoding="utf-8",
    )
    if task_id in ASYNC_TESTS:
        (site / "02_async.pth").write_text(f"{SHIMS_DIR}\n", encoding="utf-8")
    if task_id in NO_CERT_TIME:
        (site / "03_no_cert_time.pth").write_text(
            f"import sys; sys.path.insert(0, {str(SHIMS_DIR)!r}); import swe_no_cert_time\n",
            encoding="utf-8",
        )
    picks = _snapshot_versions(workspace, repo, tag, chosen)
    for pkg_name, ver_str in CALIBRATION.get(task_id, {}).items():
        picks[pkg_name] = next(
            w for v, w in WHEELS_INDEX[pkg_name] if str(v) == ver_str and _wheel_fits(w, tag)
        )
    if picks:
        subprocess.run(
            [
                str(_python_exe(tag)),
                "-m",
                "pip",
                "install",
                "-q",
                "--no-index",
                "--no-deps",
                "--upgrade",
                "--ignore-requires-python",
                "--target",
                str(site),
                *map(str, picks.values()),
            ],
            check=True,
        )


verification.install_test_dependencies = setup_scorer_like_sandbox
agent_runner.install_test_dependencies = setup_scorer_like_sandbox
print(f"Scorer-like sandbox ready ({len(WHEELS_INDEX)} wheel packages indexed).", flush=True)
'''

_CELL_4_EVAL_LOOP = r'''import asyncio
import concurrent.futures
import gc
import json
import tarfile
from collections import Counter, defaultdict

import litellm
import pandas as pd
import yaml
from adk_submission import VllmConfig, VllmServer, discover_adapters, validate_directory
from adk_submission.discovery import discover_declared_models
from google.adk.agents.context_cache_config import ContextCacheConfig
from google.adk.apps._configs import EventsCompactionConfig
from swegemma.config import ALLOWED_ADAPTER_EXTENSIONS, EvalConfig, build_submission_limits
from swegemma.evaluate import Evaluator
from swegemma.models import load_tasks
from swegemma.sandbox.subprocess import SubprocessManager

litellm.drop_params = True
logging.getLogger().setLevel(logging.ERROR)

# Match official Stage 1 LiteLLM reasoning patch if exposed by installed wheels.
for _mod_name in (
    "adk_submission",
    "adk_submission.litellm_patch",
    "adk_eval_core",
    "adk_eval_core.litellm_patch",
    "swegemma.harness.agent_runner",
    "swegemma.harness.litellm",
):
    try:
        _mod = importlib.import_module(_mod_name)
        _patch_fn = getattr(_mod, "install_litellm_reasoning_patch", None)
        if callable(_patch_fn):
            _patch_fn()
            print(f"[PARITY] Installed LiteLLM reasoning patch from {_mod_name}", flush=True)
            break
    except Exception:
        pass

MODEL_VLLM_EXTRA_ARGS = {
    "gemma-4-12b-it-qat-w4a16-ct": (
        "--hf-overrides",
        '{"architectures": ["Gemma4ForCausalLM"], "model_type": "gemma4"}',
    ),
}

# 1. Stage and validate every embedded Sandhi submission bundle on Kaggle
#    (including Google ADK load_skill_from_dir preflight BEFORE booting vLLM).
from google.adk.skills import load_skill_from_dir

LIMITS, GEN_CONSTRAINTS = build_submission_limits()
STAGED_BUNDLES: dict[str, dict] = {}
BUNDLES_ROOT = RUNTIME_DIR / "bundles"
shutil.rmtree(BUNDLES_ROOT, ignore_errors=True)

for prof in EVAL_SPEC["profiles"]:
    p_name = prof["name"]
    b_dir = BUNDLES_ROOT / p_name
    for rel_path, txt_data in sorted(prof.get("files_utf8", {}).items()):
        dst = b_dir / rel_path
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(txt_data.encode("utf-8"))
    for rel_path, b64_data in sorted(prof.get("files_b64", {}).items()):
        dst = b_dir / rel_path
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(base64.b64decode(b64_data))
    actual_digest = _bundle_digest(b_dir)
    if actual_digest != prof["bundle_digest"]:
        print(
            f"[WARN] Digest drift for {p_name}: actual={actual_digest} expected={prof['bundle_digest']}",
            flush=True,
        )
    validate_directory(b_dir, limits=LIMITS)
    if (b_dir / "skills").is_dir():
        for _sk_dir in sorted(p for p in (b_dir / "skills").iterdir() if p.is_dir()):
            _loaded_sk = load_skill_from_dir(_sk_dir)
            print(f"[PREFLIGHT] ADK skill loaded OK: {p_name}/skills/{_sk_dir.name} (name={_loaded_sk.name})", flush=True)
    declared = discover_declared_models(b_dir)
    assert declared == {prof["model"]}, f"Model mismatch for {p_name}: {declared}"
    adapters = discover_adapters(str(b_dir), adapter_extensions=ALLOWED_ADAPTER_EXTENSIONS)
    raw_ec = (
        yaml.safe_load((b_dir / "eval_config.yaml").read_text(encoding="utf-8")) or {}
        if (b_dir / "eval_config.yaml").is_file()
        else {}
    )
    eval_sec = raw_ec.get("evaluation", raw_ec)
    STAGED_BUNDLES[p_name] = {
        "name": p_name,
        "dir": b_dir,
        "model": prof["model"],
        "digest": actual_digest,
        "adapters": adapters,
        "budget": {
            "timeout_seconds": int(eval_sec.get("timeout_seconds", 300)),
            "verification_timeout_seconds": int(eval_sec.get("verification_timeout_seconds", 300)),
            "max_tool_calls": int(eval_sec.get("max_tool_calls", 100)),
            "max_time_minutes": float(eval_sec.get("max_time_minutes", 60.0)),
            "max_turns": int(eval_sec["max_turns"]) if eval_sec.get("max_turns") is not None else None,
        },
    }
    print(
        f"[VALIDATED] {p_name} | model={prof['model']} | digest={actual_digest} | "
        f"budget={STAGED_BUNDLES[p_name]['budget']}",
        flush=True,
    )

# 2. Load tasks and verify all requested task IDs exist.
TASKS_PATH = COMP_DIR / "tasks.jsonl"
ALL_TASKS = {t.instance_id: t for t in load_tasks(TASKS_PATH)}
TASK_IDS = list(EVAL_SPEC["task_ids"])
missing = [tid for tid in TASK_IDS if tid not in ALL_TASKS]
assert not missing, f"Requested task_ids not found in tasks.jsonl: {missing}"
print(
    f"Mode={EVAL_SPEC['mode']} | tasks={len(TASK_IDS)} | draws={EVAL_SPEC['draws']} | "
    f"profiles={[p['name'] for p in EVAL_SPEC['profiles']]}",
    flush=True,
)


def _run_sync(coro_fn):
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        loop = None
    if loop is not None and loop.is_running():
        with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
            return pool.submit(lambda: asyncio.run(coro_fn())).result()
    return asyncio.run(coro_fn())


def _inspect_trace(trace_path: Path) -> dict:
    info = {
        "tool_counts": {},
        "tool_errors": 0,
        "edit_calls": 0,
        "edit_errors": 0,
        "skill_calls": 0,
        "skill_errors": 0,
    }
    if not trace_path.is_file():
        return info
    try:
        raw = json.loads(trace_path.read_text(encoding="utf-8", errors="ignore"))
    except Exception:
        return info
    tc = Counter()
    steps = raw.get("steps") or raw.get("events") or []

    # Collect observations across ALL steps (supports same-step and next-step ATIF layouts).
    obs_by_id: dict[str, dict] = {}
    for st in steps:
        if not isinstance(st, dict):
            continue
        obs_list = (st.get("observation") or {}).get("results") or []
        for o in obs_list:
            if isinstance(o, dict) and o.get("source_call_id"):
                obs_by_id[str(o["source_call_id"])] = o

    def _obs_is_error(obs_obj) -> bool:
        if obs_obj is None:
            return False
        payload = obs_obj.get("content", obs_obj) if isinstance(obs_obj, dict) else obs_obj
        if isinstance(payload, str):
            try:
                parsed = json.loads(payload)
            except Exception:
                parsed = None
            if isinstance(parsed, dict):
                return parsed.get("status") == "error" or "error_type" in parsed
            return (
                '"status": "error"' in payload
                or '"status":"error"' in payload
                or '"error_type"' in payload
            )
        if isinstance(payload, dict):
            return payload.get("status") == "error" or "error_type" in payload
        return False

    for st in steps:
        if not isinstance(st, dict):
            continue
        calls = st.get("tool_calls") or []
        step_obs = st.get("observation")
        direct_obs = step_obs if (isinstance(step_obs, dict) and "content" in step_obs) else None
        direct_obs_tool = (
            str((direct_obs.get("extra") or {}).get("tool_name") or "")
            if isinstance(direct_obs, dict)
            else ""
        )
        for call in calls:
            if not isinstance(call, dict):
                continue
            fn = str(call.get("function_name") or call.get("name") or "unknown")
            tc[fn] += 1
            call_id = call.get("tool_call_id") or call.get("id")
            obs = obs_by_id.get(str(call_id)) if call_id is not None else None
            if obs is None and direct_obs is not None:
                if len(calls) == 1 or (direct_obs_tool and direct_obs_tool == fn):
                    obs = direct_obs
            is_err = _obs_is_error(obs)
            if is_err:
                info["tool_errors"] += 1
            if fn == "edit_file":
                info["edit_calls"] += 1
                if is_err:
                    info["edit_errors"] += 1
            if "skill" in fn:
                info["skill_calls"] += 1
                if is_err:
                    info["skill_errors"] += 1
    info["tool_counts"] = dict(tc)
    return info


def _find_model_path(model_name: str) -> Path:
    hits = sorted(glob.glob(f"/kaggle/input/**/{model_name}/**/config.json", recursive=True))
    assert hits, f"Model weights for {model_name!r} not found under /kaggle/input"
    return Path(hits[0]).parent


def _wait_gpu_free(min_free_gib: float = 16.0, timeout_s: int = 60) -> None:
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
            free_bytes = min(torch.cuda.mem_get_info(i)[0] for i in range(GPU_COUNT))
            if free_bytes >= min_free_gib * (1024 ** 3):
                return
        time.sleep(2.0)


def _write_checkpoints(rows: list[dict], diag_rows: list[dict]) -> dict:
    df = pd.DataFrame(rows)
    df.to_csv(WORKING_DIR / "eval_results.csv", index=False)

    summary_profiles: dict[str, dict] = {}
    if not df.empty:
        for p_name, grp in df.groupby("profile", sort=False):
            per_draw = []
            for d_id, d_grp in grp.groupby("draw", sort=True):
                solved = int(d_grp["resolved"].sum())
                n = int(len(d_grp))
                per_draw.append(
                    {
                        "draw": int(d_id),
                        "resolved": solved,
                        "total": n,
                        "rate": round(solved / max(1, n), 4),
                        "empty_patches": int(d_grp["empty_patch"].sum()),
                        "timeouts": int(d_grp["timed_out"].sum()),
                        "mean_seconds": round(float(d_grp["duration_seconds"].mean()), 1),
                        "p95_seconds": round(float(d_grp["duration_seconds"].quantile(0.95)), 1),
                        "mean_tool_calls": round(float(d_grp["tool_calls"].mean()), 1),
                    }
                )
            draw_solved = [x["resolved"] for x in per_draw]
            mean_s = float(grp["duration_seconds"].mean())
            per_repo = {}
            for repo_n, r_grp in grp.groupby("repo", sort=True):
                per_repo[repo_n] = {
                    "resolved": int(r_grp["resolved"].sum()),
                    "total_runs": int(len(r_grp)),
                    "rate": round(float(r_grp["resolved"].mean()), 4),
                }
            summary_profiles[p_name] = {
                "model": str(grp["model"].iloc[0]),
                "bundle_digest": str(grp["bundle_digest"].iloc[0]),
                "draws_completed": len(per_draw),
                "per_draw": per_draw,
                "mean_resolved": round(float(pd.Series(draw_solved).mean()), 2),
                "std_resolved": round(float(pd.Series(draw_solved).std(ddof=0)), 2),
                "mean_rate": round(float(grp["resolved"].mean()), 4),
                "empty_patch_rate": round(float(grp["empty_patch"].mean()), 4),
                "timeout_rate": round(float(grp["timed_out"].mean()), 4),
                "mean_seconds": round(mean_s, 1),
                "p95_seconds": round(float(grp["duration_seconds"].quantile(0.95)), 1),
                "projected_120_hours": round((900.0 + 120.0 * mean_s) / 3600.0, 2),
                "per_repo": per_repo,
            }

    summary = {
        "mode": EVAL_SPEC["mode"],
        "draws_requested": EVAL_SPEC["draws"],
        "task_count": len(TASK_IDS),
        "gpu_count": GPU_COUNT,
        "elapsed_minutes": round((time.time() - RUN_START_TS) / 60.0, 2),
        "profiles": summary_profiles,
    }
    (WORKING_DIR / "eval_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )

    diag_agg: dict[str, dict] = {}
    for rec in diag_rows:
        p = rec["profile"]
        bucket = diag_agg.setdefault(
            p,
            {
                "runs": 0,
                "tool_counts": Counter(),
                "tool_errors": 0,
                "edit_calls": 0,
                "edit_errors": 0,
                "skill_calls": 0,
                "skill_errors": 0,
                "errors": [],
            },
        )
        bucket["runs"] += 1
        bucket["tool_counts"].update(rec["tool_counts"])
        bucket["tool_errors"] += rec["tool_errors"]
        bucket["edit_calls"] += rec["edit_calls"]
        bucket["edit_errors"] += rec["edit_errors"]
        bucket["skill_calls"] += rec["skill_calls"]
        bucket["skill_errors"] += rec["skill_errors"]
        if rec.get("error"):
            bucket["errors"].append({"task_id": rec["task_id"], "draw": rec["draw"], "error": rec["error"][:200]})
    serializable_diag = {
        p: {
            **{k: v for k, v in b.items() if k != "tool_counts"},
            "tool_counts": dict(b["tool_counts"].most_common()),
            "edit_error_rate": round(b["edit_errors"] / max(1, b["edit_calls"]), 4),
        }
        for p, b in diag_agg.items()
    }
    (WORKING_DIR / "trace_diagnostics.json").write_text(
        json.dumps(serializable_diag, indent=2) + "\n", encoding="utf-8"
    )
    return summary


# 3. Group profiles by base model so vLLM boots only once per model.
profiles_by_model: dict[str, list[dict]] = defaultdict(list)
model_order: list[str] = []
for prof in EVAL_SPEC["profiles"]:
    m = prof["model"]
    if m not in profiles_by_model:
        model_order.append(m)
    profiles_by_model[m].append(STAGED_BUNDLES[prof["name"]])

ALL_ROWS: list[dict] = []
ALL_DIAG: list[dict] = []
RAW_EVAL_ROOT = RUNTIME_DIR / "eval_raw"
shutil.rmtree(RAW_EVAL_ROOT, ignore_errors=True)
RAW_EVAL_ROOT.mkdir(parents=True, exist_ok=True)

# Fail fast if a 31B profile is scheduled on a wrong GPU shape (e.g. 1xT4/1xL4 instead of 4xL4).
if any("31b" in m for m in model_order):
    _tot_vram = sum(torch.cuda.get_device_properties(i).total_memory / (1024 ** 3) for i in range(GPU_COUNT))
    assert GPU_COUNT >= 4 or _tot_vram >= 80.0, (
        f"31B evaluation requires 4xL4 (>=80 GiB VRAM), detected {GPU_COUNT} GPU(s) ({_tot_vram:.1f} GiB). "
        "Aborting fast to protect quota."
    )

tp_size = 4 if GPU_COUNT >= 4 else (2 if GPU_COUNT >= 2 else 1)

for model_idx, model_name in enumerate(model_order):
    model_profiles = profiles_by_model[model_name]
    model_path = _find_model_path(model_name)
    port = 8000 + model_idx
    print("=" * 80, flush=True)
    print(
        f"[MODEL {model_idx + 1}/{len(model_order)}] Starting vLLM for {model_name} "
        f"(tp={tp_size}, port={port}) from {model_path}",
        flush=True,
    )
    t_boot = time.time()

    # Use adapter manifest from the first profile for this base model (currently 0 adapters in M0;
    # extend to merge adapter manifests across profiles if comparing base vs LoRA on one model).
    first_adapters = model_profiles[0]["adapters"]
    adapter_map = getattr(first_adapters, "adapters", None) or {}
    detected_ranks = [
        r for info in adapter_map.values() if (r := getattr(info, "rank", None)) is not None and r > 0
    ]

    vllm_cfg = VllmConfig(
        model=str(model_path),
        port=port,
        host="127.0.0.1",
        tool_call_parser="gemma4",
        reasoning_parser="gemma4",
        max_model_len=32768,
        dtype="bfloat16" if torch.cuda.is_bf16_supported() else "auto",
        gpu_memory_utilization=0.90,
        enable_auto_tool_choice=True,
        enable_lora=bool(adapter_map),
        max_loras=max(1, len(adapter_map)),
        max_lora_rank=max(detected_ranks) if detected_ranks else 128,
        scheduler_reserve_full_isl=False,
        tensor_parallel_size=tp_size,
        startup_timeout=60 * 20,
        extra_args=MODEL_VLLM_EXTRA_ARGS.get(model_name, ()),
    )
    server = VllmServer(vllm_cfg, adapter_manifest=first_adapters)
    try:
        server.start()
        print(f"vLLM ready on {server.base_url} in {time.time() - t_boot:.1f}s", flush=True)
        models_reg = server.create_model_registry(
            aliases=[model_name],
            model_prefix="openai/",
            api_key="EMPTY",
        )
        for prof_meta in model_profiles:
            p_name = prof_meta["name"]
            budget = prof_meta["budget"]
            for draw_id in range(1, int(EVAL_SPEC["draws"]) + 1):
                res_dir = RAW_EVAL_ROOT / p_name / f"draw_{draw_id}"
                res_dir.mkdir(parents=True, exist_ok=True)
                eval_cfg = EvalConfig(
                    tasks_path=TASKS_PATH,
                    snapshots_dir=COMP_DIR / "snapshots",
                    results_dir=res_dir,
                    submission_dir=prof_meta["dir"],
                    models=models_reg,
                    sandbox="subprocess",
                    timeout_seconds=budget["timeout_seconds"],
                    verification_timeout_seconds=budget["verification_timeout_seconds"],
                    max_time_minutes=budget["max_time_minutes"],
                    max_tool_calls=budget["max_tool_calls"],
                    max_turns=budget["max_turns"],
                    limits=LIMITS,
                    generation_constraints=GEN_CONSTRAINTS,
                    adapter_manifest=prof_meta["adapters"],
                    context_cache_config=ContextCacheConfig(
                        min_tokens=2048, ttl_seconds=1800, cache_intervals=10
                    ),
                    events_compaction_config=EventsCompactionConfig(
                        compaction_interval=15,
                        overlap_size=2,
                        token_threshold=14336,
                        event_retention_size=5,
                    ),
                    graph_dir=str(COMP_DIR / "graphs"),
                    embeddings_dir=str(COMP_DIR / "embeddings"),
                    wheels_dir=COMP_DIR / "wheels",
                    display_mode="quiet",
                )
                evaluator = Evaluator(eval_cfg)
                evaluator.sandbox = evaluator.docker = SubprocessManager(
                    timeout_seconds=budget["timeout_seconds"],
                    system_site_packages=False,
                )

                draw_solved = 0
                print(
                    f"\n--- Running profile={p_name} (digest={prof_meta['digest']}) "
                    f"draw={draw_id}/{EVAL_SPEC['draws']} on {len(TASK_IDS)} tasks ---",
                    flush=True,
                )
                for idx, tid in enumerate(TASK_IDS, start=1):
                    task = ALL_TASKS[tid]
                    CURRENT_TASK_CTX["task_id"] = tid
                    t0 = time.time()
                    err_str = ""
                    try:
                        result = _run_sync(
                            lambda t=task, i=idx: evaluator.evaluate_task(
                                task=t, task_index=i, total_tasks=len(TASK_IDS)
                            )
                        )
                        resolved = bool(result.resolved)
                        patch_txt = (result.agent_patch or "").strip()
                        tool_calls = int(result.tool_calls or 0)
                        test_exit_code = int(result.test_exit_code) if result.test_exit_code is not None else -1
                        err_str = str(result.error or "")
                        if patch_txt:
                            p_file = res_dir / "patches" / f"{tid}.patch"
                            if not p_file.exists():
                                p_file.parent.mkdir(parents=True, exist_ok=True)
                                p_file.write_text(patch_txt + "\n", encoding="utf-8")
                        test_out = getattr(result, "test_output", None) or ""
                        if test_out:
                            t_file = res_dir / "test_outputs" / f"{tid}.log"
                            if not t_file.exists():
                                t_file.parent.mkdir(parents=True, exist_ok=True)
                                t_file.write_text(str(test_out), encoding="utf-8")
                    except Exception as exc:
                        resolved = False
                        patch_txt = ""
                        tool_calls = 0
                        test_exit_code = -99
                        err_str = f"{type(exc).__name__}: {exc}"

                    dur_s = round(time.time() - t0, 1)
                    timed_out = "timeout" in err_str.lower() or "time limit" in err_str.lower()
                    empty_patch = len(patch_txt) == 0
                    if resolved:
                        draw_solved += 1

                    trace_info = _inspect_trace(res_dir / "traces" / f"trace_{tid}.json")
                    row = {
                        "profile": p_name,
                        "model": model_name,
                        "bundle_digest": prof_meta["digest"],
                        "draw": draw_id,
                        "task_id": tid,
                        "repo": task.repo,
                        "resolved": resolved,
                        "test_exit_code": test_exit_code,
                        "tool_calls": tool_calls,
                        "patch_chars": len(patch_txt),
                        "empty_patch": empty_patch,
                        "timed_out": timed_out,
                        "duration_seconds": dur_s,
                        "edit_calls": trace_info["edit_calls"],
                        "edit_errors": trace_info["edit_errors"],
                        "skill_calls": trace_info["skill_calls"],
                        "skill_errors": trace_info["skill_errors"],
                        "error": err_str[:300],
                    }
                    ALL_ROWS.append(row)
                    ALL_DIAG.append(
                        {
                            "profile": p_name,
                            "draw": draw_id,
                            "task_id": tid,
                            "error": err_str[:300],
                            **trace_info,
                        }
                    )
                    _write_checkpoints(ALL_ROWS, ALL_DIAG)
                    print(
                        f"[{p_name} d{draw_id} {idx:02d}/{len(TASK_IDS)}] {tid:16s} "
                        f"resolved={str(resolved):5s} calls={tool_calls:2d} "
                        f"patch={len(patch_txt):5d}B edits={trace_info['edit_calls']}(err={trace_info['edit_errors']}) "
                        f"skills={trace_info['skill_calls']}(err={trace_info['skill_errors']}) "
                        f"{dur_s:5.1f}s | cum={draw_solved}/{idx} | elapsed={(time.time()-RUN_START_TS)/60:.1f}m",
                        flush=True,
                    )
    finally:
        print(f"Stopping vLLM server for {model_name}...", flush=True)
        try:
            server.stop()
        except Exception as stop_exc:
            print(f"Warning stopping vLLM: {stop_exc}", flush=True)
        del server
        _wait_gpu_free(min_free_gib=16.0, timeout_s=60)

# 4. Pack patches and test outputs into a single compact tarball (stays well under Kaggle 500-file limit).
archive_path = WORKING_DIR / "eval_artifacts.tar.gz"
with tarfile.open(archive_path, "w:gz") as tf:
    for sub in sorted(RAW_EVAL_ROOT.rglob("*")):
        if sub.is_file() and sub.parent.name in {"patches", "test_outputs", "traces"}:
            tf.add(sub, arcname=str(sub.relative_to(RAW_EVAL_ROOT)))

FINAL_SUMMARY = _write_checkpoints(ALL_ROWS, ALL_DIAG)
print(
    f"\nEvaluation complete in {(time.time() - RUN_START_TS) / 60:.1f} min. "
    f"Artifacts archive: {archive_path} ({archive_path.stat().st_size / 1024:.1f} KiB)",
    flush=True,
)
'''

_CELL_5_REPORT = r'''import json
import pandas as pd

summary = json.loads((WORKING_DIR / "eval_summary.json").read_text(encoding="utf-8"))
diag = json.loads((WORKING_DIR / "trace_diagnostics.json").read_text(encoding="utf-8"))
df = pd.read_csv(WORKING_DIR / "eval_results.csv")

print("=== SANDHI HOLDOUT SUMMARY ===")
print(json.dumps(summary, indent=2))

print("\n=== TRACE & TOOL DIAGNOSTICS ===")
print(json.dumps(diag, indent=2))

if not df.empty:
    print("\n=== PER-PROFILE SCOREBOARD ===")
    sb = (
        df.groupby(["profile", "model", "bundle_digest", "draw"])
        .agg(
            solved=("resolved", "sum"),
            tasks=("resolved", "size"),
            empty=("empty_patch", "sum"),
            timeouts=("timed_out", "sum"),
            mean_s=("duration_seconds", "mean"),
            mean_calls=("tool_calls", "mean"),
            edit_err=("edit_errors", "sum"),
            edit_calls=("edit_calls", "sum"),
            skill_calls=("skill_calls", "sum"),
        )
        .round(2)
    )
    sb["rate"] = (sb["solved"] / sb["tasks"]).round(4)
    sb["proj_120_h"] = ((900.0 + 120.0 * sb["mean_s"]) / 3600.0).round(2)
    print(sb.to_string())

    profiles_seen = list(df["profile"].unique())
    if len(profiles_seen) >= 2:
        p_a, p_b = profiles_seen[0], profiles_seen[1]
        piv = df.pivot_table(index="task_id", columns="profile", values="resolved", aggfunc="mean")
        only_a = int(((piv[p_a] > 0) & (piv[p_b] == 0)).sum())
        only_b = int(((piv[p_b] > 0) & (piv[p_a] == 0)).sum())
        both_ok = int(((piv[p_a] > 0) & (piv[p_b] > 0)).sum())
        print(f"\nPaired task overlap ({p_a} vs {p_b}): both={both_ok}, only_{p_a}={only_a}, only_{p_b}={only_b}")
'''


def build_kaggle_eval_notebook(
    profile_dirs: list[Path],
    *,
    mode: str = "sanity3",
    draws: int = 1,
    task_ids: list[str] | None = None,
    seed: int = 42,
) -> tuple[dict[str, Any], list[EmbeddedProfile]]:
    """Validate profiles and construct a self-contained Kaggle 4xL4 .ipynb dict."""
    if not profile_dirs:
        raise ValueError("At least one submission profile directory is required")
    if draws < 1 or draws > 5:
        raise ValueError(f"draws must be in 1..5, got {draws}")

    if task_ids is not None:
        resolved_tasks = list(task_ids)
        if not resolved_tasks:
            raise ValueError("task_ids must be non-empty when explicitly provided")
    elif mode == "sanity3":
        resolved_tasks = list(SANITY_3_TASK_IDS)
    elif mode == "holdout40":
        resolved_tasks = list(HOLDOUT_40_TASK_IDS)
    else:
        raise ValueError(f"Unsupported mode {mode!r}; expected 'sanity3' or 'holdout40'")

    embedded: list[EmbeddedProfile] = []
    seen_names: set[str] = set()
    for p_dir in profile_dirs:
        prof, _ = _embed_validated_profile(p_dir)
        if prof.name in seen_names:
            raise ValueError(f"Duplicate profile name: {prof.name}")
        seen_names.add(prof.name)
        embedded.append(prof)

    eval_spec = {
        "mode": mode,
        "draws": draws,
        "seed": seed,
        "task_ids": resolved_tasks,
        "profiles": [
            {
                "name": p.name,
                "model": p.model,
                "bundle_digest": p.bundle_digest,
                "total_bytes": p.total_bytes,
                "file_count": p.file_count,
                "files_utf8": p.files_utf8,
                "files_b64": p.files_b64,
            }
            for p in embedded
        ],
    }

    profile_summary_lines = "\n".join(
        f"- `{p.name}` — model `{p.model}`, digest `{p.bundle_digest}`, {p.file_count} files ({p.total_bytes} bytes)"
        for p in embedded
    )
    cell_0_md = (
        f"# Sandhi Offline Holdout Evaluation (`{mode}`, {len(resolved_tasks)} tasks × {draws} draw(s))\n\n"
        "**Environment:** Kaggle 4× NVIDIA L4 (`NvidiaL4`), **Internet OFF**, scorer-like Python 3.13 sandbox "
        "(114/114 doubly-verified sound tasks).\n"
        "**Policy:** Offline holdout measurement only — never auto-submits to Kaggle LB.\n\n"
        "## Embedded Validated Submission Profiles\n"
        f"{profile_summary_lines}\n"
    )

    cell_3_code = (
        "import base64\n"
        "import hashlib\n"
        "import json\n\n"
        "def _bundle_digest(submission_dir: Path) -> str:\n"
        "    h = hashlib.sha256()\n"
        '    files = sorted((p for p in submission_dir.rglob("*") if p.is_file()), key=lambda p: p.relative_to(submission_dir).as_posix())\n'
        "    for p in files:\n"
        "        rel = p.relative_to(submission_dir).as_posix()\n"
        '        h.update(rel.encode("utf-8"))\n'
        '        h.update(b"\\x00")\n'
        "        h.update(p.read_bytes())\n"
        '        h.update(b"\\x00")\n'
        "    return h.hexdigest()[:12]\n\n"
        f"EVAL_SPEC = {repr(eval_spec)}\n"
        'print("Loaded EVAL_SPEC:", EVAL_SPEC["mode"], len(EVAL_SPEC["task_ids"]), "tasks,", '
        'EVAL_SPEC["draws"], "draw(s), profiles:", [p["name"] for p in EVAL_SPEC["profiles"]])\n'
    )

    notebook = {
        "nbformat": 4,
        "nbformat_minor": 4,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3",
            },
            "language_info": {
                "name": "python",
                "version": "3.12",
            },
        },
        "cells": [
            _md_cell("sandhi-eval-00-header", cell_0_md),
            _code_cell("sandhi-eval-01-setup", _CELL_1_SETUP),
            _code_cell("sandhi-eval-02-sandbox", _CELL_2_SANDBOX),
            _code_cell("sandhi-eval-03-bundles", cell_3_code),
            _code_cell("sandhi-eval-04-eval", _CELL_4_EVAL_LOOP),
            _code_cell("sandhi-eval-05-report", _CELL_5_REPORT),
        ],
    }
    return notebook, embedded


def build_kaggle_save_payload(
    notebook: dict[str, Any],
    embedded_profiles: list[EmbeddedProfile],
    *,
    slug: str,
    title: str,
    execution_type: str = "SaveAndRunAll",
    is_private: bool = True,
) -> dict[str, Any]:
    """Return the exact Kaggle MCP `save_notebook` request dict (internet strictly OFF)."""
    models_needed: list[str] = []
    for prof in embedded_profiles:
        src = MODEL_DATA_SOURCES.get(prof.model)
        if not src:
            raise ValueError(f"Unsupported model for Kaggle modelDataSources: {prof.model!r}")
        if src not in models_needed:
            models_needed.append(src)

    return {
        "slug": slug,
        "hasSlug": True,
        "newTitle": title,
        "hasNewTitle": True,
        "text": json.dumps(notebook, indent=1),
        "hasText": True,
        "language": "python",
        "hasLanguage": True,
        "kernelType": "notebook",
        "hasKernelType": True,
        "kernelExecutionType": execution_type,
        "hasKernelExecutionType": True,
        "isPrivate": is_private,
        "hasIsPrivate": True,
        "enableGpu": True,
        "hasEnableGpu": True,
        "enableInternet": False,
        "hasEnableInternet": True,
        "enableTpu": False,
        "hasEnableTpu": True,
        "machineShape": KAGGLE_MACHINE_SHAPE_L4X4,
        "hasMachineShape": True,
        "dockerImage": KAGGLE_BYOD_DOCKER_IMAGE,
        "hasDockerImage": True,
        "competitionDataSources": [KAGGLE_COMPETITION_SLUG],
        "datasetDataSources": list(KAGGLE_EVAL_DATASETS),
        "modelDataSources": models_needed,
    }


def build_kaggle_rest_push_payload(
    notebook: dict[str, Any],
    embedded_profiles: list[EmbeddedProfile],
    *,
    slug: str,
    title: str,
    execution_type: str = "SaveAndRunAll",
    is_private: bool = True,
) -> dict[str, Any]:
    """Return payload for Kaggle REST `POST /api/v1/kernels/push` (works around Kaggle/kaggle-cli#1140).

    Note: Kaggle's hosted MCP `save_notebook` currently silently drops all `*DataSources`
    fields (upstream issue Kaggle/kaggle-cli#1140). The public REST endpoint accepts the
    exact same fields and attaches competition, dataset, and model sources properly.
    """
    models_needed: list[str] = []
    for prof in embedded_profiles:
        src = MODEL_DATA_SOURCES.get(prof.model)
        if not src:
            raise ValueError(f"Unsupported model for Kaggle modelDataSources: {prof.model!r}")
        if src not in models_needed:
            models_needed.append(src)

    return {
        "slug": slug,
        "newTitle": title,
        "text": json.dumps(notebook, separators=(",", ":")),
        "language": "python",
        "kernelType": "notebook",
        "kernelExecutionType": execution_type,
        "isPrivate": is_private,
        "enableGpu": True,
        "enableInternet": False,
        "enableTpu": False,
        "machineShape": KAGGLE_MACHINE_SHAPE_L4X4,
        "dockerImage": KAGGLE_BYOD_DOCKER_IMAGE,
        "competitionDataSources": [KAGGLE_COMPETITION_SLUG],
        "datasetDataSources": list(KAGGLE_EVAL_DATASETS),
        "modelDataSources": models_needed,
    }


def _resolve_kaggle_auth_header(
    environ: dict[str, str] | None = None,
    home_dir: Path | None = None,
) -> str:
    """Resolve standard Kaggle API Authorization header without ever printing secrets."""
    env = os.environ if environ is None else environ
    home = Path.home() if home_dir is None else home_dir

    token = (env.get("KAGGLE_API_TOKEN") or "").strip()
    if not token:
        token_file = home / ".kaggle" / "access_token"
        if token_file.is_file():
            token = token_file.read_text(encoding="utf-8").strip()
    if token:
        return f"Bearer {token}"

    user = (env.get("KAGGLE_USERNAME") or "").strip()
    key = (env.get("KAGGLE_KEY") or "").strip()
    if not (user and key):
        kaggle_json = home / ".kaggle" / "kaggle.json"
        if kaggle_json.is_file():
            creds = json.loads(kaggle_json.read_text(encoding="utf-8"))
            user = str(creds.get("username") or "").strip()
            key = str(creds.get("key") or "").strip()
    if user and key:
        basic = base64.b64encode(f"{user}:{key}".encode("utf-8")).decode("ascii")
        return f"Basic {basic}"

    raise RuntimeError(
        "Kaggle REST credentials not found. Set KAGGLE_API_TOKEN (or ~/.kaggle/access_token "
        "or ~/.kaggle/kaggle.json) to push notebooks with attached competition/dataset/model inputs."
    )


def push_kaggle_eval_notebook(
    profile_dirs: list[Path],
    *,
    slug: str,
    title: str,
    mode: str = "sanity3",
    draws: int = 1,
    task_ids: list[str] | None = None,
    execution_type: str = "SaveAndRunAll",
    dry_run: bool = False,
    urlopen_fn: Callable[..., Any] | None = None,
) -> dict[str, Any]:
    """Validate profiles, build notebook, and push via Kaggle REST `/api/v1/kernels/push`."""
    notebook, embedded = build_kaggle_eval_notebook(
        profile_dirs,
        mode=mode,
        draws=draws,
        task_ids=task_ids,
    )
    payload = build_kaggle_rest_push_payload(
        notebook,
        embedded,
        slug=slug,
        title=title,
        execution_type=execution_type,
        is_private=True,
    )
    if payload["enableInternet"] is not False:
        raise ValueError("Refusing to push Kaggle 4xL4 notebook with enableInternet=True")
    if payload["isPrivate"] is not True:
        raise ValueError("Refusing to push non-private competition notebook during sprint (INV-5)")

    if dry_run:
        return {
            "dry_run": True,
            "endpoint": KAGGLE_KERNELS_PUSH_URL,
            "slug": payload["slug"],
            "title": payload["newTitle"],
            "execution_type": payload["kernelExecutionType"],
            "machine_shape": payload["machineShape"],
            "enable_gpu": payload["enableGpu"],
            "enable_internet": payload["enableInternet"],
            "is_private": payload["isPrivate"],
            "competition_data_sources": payload["competitionDataSources"],
            "dataset_data_sources": payload["datasetDataSources"],
            "model_data_sources": payload["modelDataSources"],
            "notebook_bytes": len(payload["text"].encode("utf-8")),
            "profiles": [
                {"name": p.name, "model": p.model, "bundle_digest": p.bundle_digest}
                for p in embedded
            ],
        }

    auth_header = _resolve_kaggle_auth_header()
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        KAGGLE_KERNELS_PUSH_URL,
        data=body,
        headers={
            "Authorization": auth_header,
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        method="POST",
    )
    opener = urllib.request.urlopen if urlopen_fn is None else urlopen_fn
    try:
        with opener(req, timeout=60) as resp:
            raw_resp = resp.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        err_body = ""
        try:
            err_body = exc.read().decode("utf-8", errors="replace")[:1000]
        except Exception:
            pass
        raise RuntimeError(
            f"Kaggle REST push failed with HTTP {exc.code} {exc.reason}: {err_body}"
        ) from exc
    parsed = json.loads(raw_resp)
    for invalid_key in ("invalidCompetitionSources", "invalidDatasetSources", "invalidModelSources"):
        bad = parsed.get(invalid_key)
        if bad:
            raise RuntimeError(f"Kaggle rejected {invalid_key}: {bad}")
    return parsed


def write_kaggle_eval_notebook(
    profile_dirs: list[Path],
    output_path: Path,
    *,
    mode: str = "sanity3",
    draws: int = 1,
    task_ids: list[str] | None = None,
    seed: int = 42,
) -> list[EmbeddedProfile]:
    notebook, embedded = build_kaggle_eval_notebook(
        profile_dirs,
        mode=mode,
        draws=draws,
        task_ids=task_ids,
        seed=seed,
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes((json.dumps(notebook, indent=1) + "\n").encode("utf-8"))
    return embedded
