"""Fast (<2s) unit tests enforcing Sandhi CONTRACT.md invariants and eval IDs."""
from __future__ import annotations

import ast
import base64
import json
import shutil
import subprocess
import sys
import zipfile
from collections import Counter
from pathlib import Path

import pytest

from sandhi.holdout import (
    HOLDOUT_40_REPO_COUNTS,
    HOLDOUT_40_TASK_IDS,
    SANITY_3_TASK_IDS,
    _resolve_kaggle_auth_header,
    build_kaggle_eval_notebook,
    build_kaggle_rest_push_payload,
    build_kaggle_save_payload,
    push_kaggle_eval_notebook,
    task_id_to_repo,
)
from sandhi.validator import pack_submission, validate_submission_dir

REPO_ROOT = Path(__file__).resolve().parents[1]
FLAGSHIP_DIR = REPO_ROOT / "submissions" / "gemma4_31b_flagship"
EDGE_DIR = REPO_ROOT / "submissions" / "gemma4_e4b_edge"
LOCATE_SCRIPT = FLAGSHIP_DIR / "skills" / "sandhi_core" / "scripts" / "locate.py"
VERIFY_SCRIPT = FLAGSHIP_DIR / "skills" / "sandhi_core" / "scripts" / "verify_delta.py"


def _copy_profile(src: Path, dst: Path) -> Path:
    shutil.copytree(src, dst)
    return dst


def test_INV1_validator_rules(tmp_path: Path) -> None:
    """INV-1-T: single permitted model, allowed extensions, !include, token limits."""
    # Valid baseline profiles must pass cleanly
    r31 = validate_submission_dir(FLAGSHIP_DIR)
    assert r31.ok, r31.errors
    assert r31.models == {"gemma-4-31b-it-qat-w4a16-ct"}

    re4 = validate_submission_dir(EDGE_DIR)
    assert re4.ok, re4.errors
    assert re4.models == {"gemma-4-e4b-it-qat-w4a16-ct"}

    # Disallowed extension (.bin) fails
    bad_ext = _copy_profile(EDGE_DIR, tmp_path / "bad_ext")
    (bad_ext / "weights.bin").write_bytes(b"bad")
    r_ext = validate_submission_dir(bad_ext)
    assert not r_ext.ok
    assert any("Disallowed file extension" in e.message for e in r_ext.errors)

    # Mixed models across sub_agents fails single-model rule
    mixed = _copy_profile(EDGE_DIR, tmp_path / "mixed")
    (mixed / "sub_agents").mkdir()
    (mixed / "sub_agents" / "other.yaml").write_text(
        "name: other\nmodel: gemma-4-31b-it-qat-w4a16-ct\ninstruction: hi\n",
        encoding="utf-8",
    )
    (mixed / "agent.yaml").write_text(
        "name: root\nmodel: gemma-4-e4b-it-qat-w4a16-ct\ninstruction: !include prompts/system.md\n"
        "sub_agents:\n  - config_path: sub_agents/other.yaml\n",
        encoding="utf-8",
    )
    r_mix = validate_submission_dir(mixed)
    assert not r_mix.ok
    assert any("Single-model rule" in e.message for e in r_mix.errors)

    # max_output_tokens > 32768 fails
    bad_tok = _copy_profile(EDGE_DIR, tmp_path / "bad_tok")
    (bad_tok / "configs" / "sampling.yaml").write_text(
        "temperature: 0.2\nmax_output_tokens: 65536\n", encoding="utf-8"
    )
    assert not validate_submission_dir(bad_tok).ok


def test_INV2_prompt_and_termination_hygiene(tmp_path: Path) -> None:
    """INV-2-T: reject bare {hints} and reject submit_patch on non-final SequentialAgent."""
    bad_hints = _copy_profile(EDGE_DIR, tmp_path / "bad_hints")
    prompt = bad_hints / "prompts" / "system.md"
    prompt.write_text(prompt.read_text(encoding="utf-8").replace("{hints?}", "{hints}"), encoding="utf-8")
    r_hints = validate_submission_dir(bad_hints)
    assert not r_hints.ok
    assert any("{hints?}" in e.message for e in r_hints.errors)

    bad_seq = _copy_profile(EDGE_DIR, tmp_path / "bad_seq")
    (bad_seq / "sub_agents").mkdir()
    (bad_seq / "sub_agents" / "step1.yaml").write_text(
        "name: step1\nmodel: gemma-4-e4b-it-qat-w4a16-ct\ninstruction: fix\ntools:\n  - submit_patch\n",
        encoding="utf-8",
    )
    (bad_seq / "sub_agents" / "step2.yaml").write_text(
        "name: step2\nmodel: gemma-4-e4b-it-qat-w4a16-ct\ninstruction: review\ntools:\n  - submit_patch\n",
        encoding="utf-8",
    )
    (bad_seq / "agent.yaml").write_text(
        "name: seq\nagent_class: SequentialAgent\nsub_agents:\n"
        "  - config_path: sub_agents/step1.yaml\n"
        "  - config_path: sub_agents/step2.yaml\n",
        encoding="utf-8",
    )
    r_seq = validate_submission_dir(bad_seq)
    assert not r_seq.ok
    assert any("SequentialAgent" in e.message for e in r_seq.errors)


def test_INV3_locate_handles_async_and_stdlib(tmp_path: Path) -> None:
    """INV-3-T: locate.py finds async def, callers, and tests with stdlib only, stdout < 4500 chars."""
    (tmp_path / "pkg").mkdir()
    (tmp_path / "tests").mkdir()
    (tmp_path / "pkg" / "router.py").write_text(
        "class Router:\n"
        "    async def resolve_route(self, path: str) -> str:\n"
        "        return path.strip('/')\n\n"
        "def dispatch(r: Router):\n"
        "    return r.resolve_route('/a')\n",
        encoding="utf-8",
    )
    (tmp_path / "tests" / "test_router.py").write_text(
        "def test_resolve_route():\n    assert True\n", encoding="utf-8"
    )
    res = subprocess.run(
        [sys.executable, str(LOCATE_SCRIPT), "resolve_route"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=True,
    )
    assert "async def Router.resolve_route" in res.stdout
    assert "dispatch -> resolve_route()" in res.stdout
    assert "tests/test_router.py" in res.stdout
    assert len(res.stdout) < 4500


def test_INV4_holdout_policy_documented() -> None:
    """INV-4-T: evals.md and smoke.md enforce >= 2-draw Holdout-40 before LB submit."""
    evals_text = (REPO_ROOT / "spec" / "evals.md").read_text(encoding="utf-8")
    smoke_text = (REPO_ROOT / "spec" / "smoke.md").read_text(encoding="utf-8")
    assert "Holdout-40" in evals_text and "2 draws" in evals_text
    assert "Holdout-40" in smoke_text


def test_INV5_gitignore_protects_secrets_and_data() -> None:
    """INV-5-T: .gitignore covers secrets and competition data artifacts."""
    gi = (REPO_ROOT / ".gitignore").read_text(encoding="utf-8")
    for required in (".env", "*kaggle.json", "data/", "*.parquet", "*.tgz", "*.npz", "*.safetensors", "*.zip"):
        assert required in gi, f"Missing {required} in .gitignore"


def test_INV6_dual_track_and_apache_license() -> None:
    """INV-6-T: both 31B and E4B tracks exist, validate, and LICENSE is Apache 2.0."""
    assert validate_submission_dir(FLAGSHIP_DIR).models == {"gemma-4-31b-it-qat-w4a16-ct"}
    assert validate_submission_dir(EDGE_DIR).models == {"gemma-4-e4b-it-qat-w4a16-ct"}
    lic = (REPO_ROOT / "LICENSE").read_text(encoding="utf-8")
    assert "Apache License" in lic and "Version 2.0" in lic


def _init_temp_git_repo(repo: Path) -> None:
    subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
    subprocess.run(["git", "config", "user.name", "Test"], cwd=repo, check=True)
    subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=repo, check=True)
    (repo / "src.py").write_text("def add(a, b):\n    return a - b\n", encoding="utf-8")
    (repo / "tests").mkdir()
    (repo / "tests" / "test_src.py").write_text("def test_add():\n    assert True\n", encoding="utf-8")
    subprocess.run(["git", "add", "-A"], cwd=repo, check=True)
    subprocess.run(["git", "commit", "-q", "-m", "baseline"], cwd=repo, check=True)


def test_G01_verify_delta_hygiene(tmp_path: Path) -> None:
    """G-01: clean source edit passes verify_delta.py with JSON stdout < 4500 chars."""
    _init_temp_git_repo(tmp_path)
    (tmp_path / "src.py").write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")
    res = subprocess.run(
        [sys.executable, str(VERIFY_SCRIPT)],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )
    assert res.returncode == 0, res.stdout + res.stderr
    assert len(res.stdout) < 4500
    payload = json.loads(res.stdout)
    assert payload["syntax_ok"] is True
    assert payload["protected_violations"] == []
    assert payload["untracked_workspace_files"] == []


def test_G02_pack_submission_deterministic(tmp_path: Path) -> None:
    """G-02: sandhi pack outputs valid zip with agent.yaml at root and stable digest."""
    out_zip = tmp_path / "submission.zip"
    rep = pack_submission(FLAGSHIP_DIR, out_zip)
    assert rep.ok
    assert out_zip.is_file()
    with zipfile.ZipFile(out_zip) as zf:
        assert zf.testzip() is None
        assert "agent.yaml" in zf.namelist()
    assert len(rep.bundle_digest) == 12


def test_N01_verify_delta_rejects_syntax_error(tmp_path: Path) -> None:
    """N-01: verify_delta.py fails when edited Python file has a SyntaxError."""
    _init_temp_git_repo(tmp_path)
    (tmp_path / "src.py").write_text("def broken(:\n    pass\n", encoding="utf-8")
    res = subprocess.run(
        [sys.executable, str(VERIFY_SCRIPT)],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )
    assert res.returncode == 1
    payload = json.loads(res.stdout)
    assert payload["syntax_ok"] is False
    assert payload["syntax_errors"]


def test_N02_verify_delta_flags_protected_and_untracked(tmp_path: Path) -> None:
    """N-02: verify_delta.py flags test-file edits and untracked workspace clutter."""
    _init_temp_git_repo(tmp_path)
    (tmp_path / "tests" / "test_src.py").write_text("def test_add():\n    assert 1 == 1\n", encoding="utf-8")
    (tmp_path / "scratch_repro.py").write_text("print('hi')\n", encoding="utf-8")
    res = subprocess.run(
        [sys.executable, str(VERIFY_SCRIPT)],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )
    assert res.returncode == 1
    payload = json.loads(res.stdout)
    assert "tests/test_src.py" in payload["protected_violations"]
    assert "scratch_repro.py" in payload["untracked_workspace_files"]


def test_N03_validator_rejects_unlisted_model_and_traversal(tmp_path: Path) -> None:
    """N-03: validator rejects unpermitted model aliases and ../ path traversal."""
    bad_model = _copy_profile(EDGE_DIR, tmp_path / "bad_model")
    (bad_model / "agent.yaml").write_text(
        "name: bad\nmodel: gemma-4-27b-it\ninstruction: !include prompts/system.md\n",
        encoding="utf-8",
    )
    assert not validate_submission_dir(bad_model).ok

    bad_trav = _copy_profile(EDGE_DIR, tmp_path / "bad_trav")
    (bad_trav / "agent.yaml").write_text(
        "name: bad\nmodel: gemma-4-e4b-it-qat-w4a16-ct\ninstruction: !include ../secret.md\n",
        encoding="utf-8",
    )
    r_trav = validate_submission_dir(bad_trav)
    assert not r_trav.ok
    assert any("traversal" in e.message.lower() for e in r_trav.errors)


def test_G03_holdout_split_and_notebook_builder(tmp_path: Path) -> None:
    """G-03: stratified Holdout-40 split, syntactically valid notebook, digest parity, internet OFF."""
    assert len(SANITY_3_TASK_IDS) == 3
    assert len(set(task_id_to_repo(t) for t in SANITY_3_TASK_IDS)) == 3
    assert len(HOLDOUT_40_TASK_IDS) == 40
    assert len(set(HOLDOUT_40_TASK_IDS)) == 40
    assert HOLDOUT_40_TASK_IDS[:3] == SANITY_3_TASK_IDS
    repo_counts = Counter(task_id_to_repo(t) for t in HOLDOUT_40_TASK_IDS)
    assert dict(repo_counts) == HOLDOUT_40_REPO_COUNTS

    nb, embedded = build_kaggle_eval_notebook(
        [FLAGSHIP_DIR, EDGE_DIR],
        mode="holdout40",
        draws=2,
    )
    assert len(embedded) == 2
    assert [p.model for p in embedded] == [
        "gemma-4-31b-it-qat-w4a16-ct",
        "gemma-4-e4b-it-qat-w4a16-ct",
    ]
    # Every code cell must parse cleanly as valid Python 3.13 syntax.
    code_cells = [c for c in nb["cells"] if c["cell_type"] == "code"]
    assert len(code_cells) == 5
    for cell in code_cells:
        ast.parse(cell["source"])

    # Execute Cell 3 (bundle spec + _bundle_digest) and verify byte-exact reconstruction & validation.
    ns: dict = {"Path": Path}
    exec(compile(code_cells[2]["source"], "cell_3", "exec"), ns)
    spec = ns["EVAL_SPEC"]
    assert spec["mode"] == "holdout40"
    assert spec["draws"] == 2
    assert len(spec["task_ids"]) == 40
    for prof in spec["profiles"]:
        staged = tmp_path / "staged" / prof["name"]
        for rel, txt in prof.get("files_utf8", {}).items():
            dst = staged / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(txt.encode("utf-8"))
        for rel, b64 in prof.get("files_b64", {}).items():
            dst = staged / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(base64.b64decode(b64))
        assert ns["_bundle_digest"](staged) == prof["bundle_digest"]
        rep = validate_submission_dir(staged)
        assert rep.ok, rep.errors
        assert rep.bundle_digest == prof["bundle_digest"]

    # Kaggle MCP save payload must strictly enforce GPU L4x4, internet OFF, private notebook.
    payload = build_kaggle_save_payload(
        nb,
        embedded,
        slug="pushkarkumar0997/sandhi-holdout-eval",
        title="Sandhi Holdout-40 Eval",
    )
    assert payload["enableInternet"] is False
    assert payload["enableGpu"] is True
    assert payload["isPrivate"] is True
    assert payload["machineShape"] == "NvidiaL4"
    assert len(payload["modelDataSources"]) == 2
    assert "gemma-4-developer-agent" in payload["competitionDataSources"]


def test_N04_notebook_builder_rejects_invalid_bundle(tmp_path: Path) -> None:
    """N-04: notebook builder refuses to embed a bundle violating INV-1 or INV-2."""
    bad_hints = _copy_profile(EDGE_DIR, tmp_path / "bad_hints_nb")
    prompt = bad_hints / "prompts" / "system.md"
    prompt.write_text(prompt.read_text(encoding="utf-8").replace("{hints?}", "{hints}"), encoding="utf-8")
    with pytest.raises(ValueError, match="failed validation"):
        build_kaggle_eval_notebook([bad_hints], mode="sanity3", draws=1)

    bad_model = _copy_profile(EDGE_DIR, tmp_path / "bad_model_nb")
    (bad_model / "agent.yaml").write_text(
        "name: bad\nmodel: gemma-4-27b-it\ninstruction: !include prompts/system.md\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="failed validation"):
        build_kaggle_eval_notebook([bad_model], mode="sanity3", draws=1)


def test_G04_kaggle_rest_push_payload_and_dry_run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """G-04: REST push builder attaches all 6 sources, enforces internet OFF + private, and works via mocked POST."""
    dry = push_kaggle_eval_notebook(
        [FLAGSHIP_DIR, EDGE_DIR],
        slug="pushkarkumar0997/sandhi-sanity3-eval",
        title="Sandhi Sanity3 Eval",
        mode="sanity3",
        draws=1,
        dry_run=True,
    )
    assert dry["dry_run"] is True
    assert dry["enable_internet"] is False
    assert dry["enable_gpu"] is True
    assert dry["is_private"] is True
    assert dry["machine_shape"] == "NvidiaL4"
    assert dry["competition_data_sources"] == ["gemma-4-developer-agent"]
    assert len(dry["dataset_data_sources"]) == 3
    assert len(dry["model_data_sources"]) == 2

    captured: dict = {}

    class _FakeResp:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self) -> bytes:
            return json.dumps(
                {
                    "ref": "/code/pushkarkumar0997/sandhi-sanity3-eval",
                    "versionNumber": 9,
                    "invalidCompetitionSources": [],
                    "invalidDatasetSources": [],
                    "invalidModelSources": [],
                }
            ).encode("utf-8")

    def _fake_urlopen(req, timeout=60):
        captured["url"] = req.full_url
        captured["auth"] = req.get_header("Authorization")
        captured["body"] = json.loads(req.data.decode("utf-8"))
        return _FakeResp()

    monkeypatch.setenv("KAGGLE_API_TOKEN", "TEST_FAKE_TOKEN_VALUE")
    res = push_kaggle_eval_notebook(
        [FLAGSHIP_DIR, EDGE_DIR],
        slug="pushkarkumar0997/sandhi-sanity3-eval",
        title="Sandhi Sanity3 Eval",
        mode="sanity3",
        draws=1,
        dry_run=False,
        urlopen_fn=_fake_urlopen,
    )
    assert res["versionNumber"] == 9
    assert captured["url"] == "https://www.kaggle.com/api/v1/kernels/push"
    assert captured["auth"] == "Bearer TEST_FAKE_TOKEN_VALUE"
    assert captured["body"]["enableInternet"] is False
    assert captured["body"]["isPrivate"] is True
    assert captured["body"]["competitionDataSources"] == ["gemma-4-developer-agent"]
    assert len(captured["body"]["datasetDataSources"]) == 3
    assert len(captured["body"]["modelDataSources"]) == 2


def test_N05_kaggle_rest_push_rejects_missing_creds_and_invalid_sources(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """N-05: REST push fails cleanly without creds and rejects invalid Kaggle data sources."""
    with pytest.raises(RuntimeError, match="credentials not found"):
        _resolve_kaggle_auth_header(environ={}, home_dir=tmp_path)

    class _BadSourceResp:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self) -> bytes:
            return json.dumps({"invalidDatasetSources": ["bad/slug"]}).encode("utf-8")

    monkeypatch.setenv("KAGGLE_API_TOKEN", "TEST_FAKE_TOKEN_VALUE")
    with pytest.raises(RuntimeError, match="invalidDatasetSources"):
        push_kaggle_eval_notebook(
            [EDGE_DIR],
            slug="pushkarkumar0997/sandhi-sanity3-eval",
            title="Sandhi Sanity3 Eval",
            mode="sanity3",
            draws=1,
            urlopen_fn=lambda req, timeout=60: _BadSourceResp(),
        )
