"""Offline validator and deterministic packager for Kaggle Gemma 4 ADK submissions.

Enforces the hard rules documented in docs/HARNESS_REFERENCE.md and CONTRACT.md:
- INV-1: Root agent.yaml, single permitted base model, allowed extensions, <3 GiB,
  sandboxed !include resolution, context/output token ceilings <= 32768.
- INV-2: Safe ADK templating ({hints?} never bare {hints}), SequentialAgent
  submit_patch placement (final step only).
- INV-3: ADK skill manifest frontmatter & stdlib-only script checks.
"""
from __future__ import annotations

import hashlib
import json
import re
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

MAX_UNPACKED_BYTES = 3_221_225_472  # 3 GiB
VLLM_MAX_MODEL_LEN = 32_768
ROOT_CONFIG_NAMES = ("agent.yaml", "agent.yml", "root_agent.yaml", "root_agent.yml")
ALLOWED_MODELS = frozenset(
    {
        "gemma-4-31b-it-qat-w4a16-ct",
        "gemma-4-12b-it-qat-w4a16-ct",
        "gemma-4-e4b-it-qat-w4a16-ct",
        "gemma-4-e2b-it-qat-w4a16-ct",
    }
)
ALLOWED_EXTENSIONS = frozenset(
    {".yaml", ".yml", ".md", ".txt", ".py", ".json", ".safetensors"}
)
PROVIDER_PREFIXES = ("openai/", "google/", "hosted_vllm/", "custom/")
BARE_HINTS_RE = re.compile(r"\{hints\}")
ADK_SKILL_NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
FRONTMATTER_RE = re.compile(r"^---[ \t]*\r?\n(.*?)\r?\n---(?:[ \t]*\r?\n|$)", re.S)


@dataclass(frozen=True)
class ValidationIssue:
    severity: str  # "ERROR" | "WARNING"
    code: str
    path: str
    message: str


@dataclass
class ValidationReport:
    root_dir: Path
    models: set[str] = field(default_factory=set)
    total_bytes: int = 0
    file_count: int = 0
    bundle_digest: str = ""
    issues: list[ValidationIssue] = field(default_factory=list)

    @property
    def errors(self) -> list[ValidationIssue]:
        return [i for i in self.issues if i.severity == "ERROR"]

    @property
    def warnings(self) -> list[ValidationIssue]:
        return [i for i in self.issues if i.severity == "WARNING"]

    @property
    def ok(self) -> bool:
        return len(self.errors) == 0


def _normalize_model_name(raw: str) -> str:
    val = raw.strip()
    for prefix in PROVIDER_PREFIXES:
        if val.startswith(prefix):
            return val[len(prefix) :]
    return val


def _make_include_loader(
    base_dir: Path, root_dir: Path, visited: frozenset[Path], issues: list[ValidationIssue]
) -> type[yaml.SafeLoader]:
    class IncludeLoader(yaml.SafeLoader):
        pass

    def _construct_include(loader: yaml.SafeLoader, node: yaml.Node) -> Any:
        rel = loader.construct_scalar(node)
        if not isinstance(rel, str) or "\x00" in rel:
            issues.append(ValidationIssue("ERROR", "INV-1", str(base_dir), f"Invalid !include path: {rel!r}"))
            return ""
        rel_path = Path(rel)
        if rel_path.is_absolute() or ".." in rel_path.parts:
            issues.append(
                ValidationIssue("ERROR", "INV-1", rel, f"Path traversal blocked in !include: {rel}")
            )
            return ""
        target = (base_dir / rel_path).resolve()
        try:
            target.relative_to(root_dir.resolve())
        except ValueError:
            issues.append(
                ValidationIssue("ERROR", "INV-1", rel, f"!include escapes submission root: {rel}")
            )
            return ""
        if target.is_symlink():
            issues.append(ValidationIssue("ERROR", "INV-1", rel, f"Symlink blocked in !include: {rel}"))
            return ""
        if not target.is_file():
            issues.append(ValidationIssue("ERROR", "INV-1", rel, f"Missing !include target: {rel}"))
            return ""
        if target in visited:
            issues.append(ValidationIssue("ERROR", "INV-1", rel, f"Cyclic !include detected: {rel}"))
            return ""
        if target.suffix.lower() in {".md", ".txt"}:
            return target.read_text(encoding="utf-8")
        if target.suffix.lower() in {".yaml", ".yml"}:
            sub_loader = _make_include_loader(target.parent, root_dir, visited | {target}, issues)
            return yaml.load(target.read_text(encoding="utf-8"), Loader=sub_loader)
        issues.append(
            ValidationIssue("ERROR", "INV-1", rel, f"Unsupported !include extension: {target.suffix}")
        )
        return ""

    IncludeLoader.add_constructor("!include", _construct_include)
    return IncludeLoader


def _load_yaml_with_includes(
    yaml_path: Path, root_dir: Path, issues: list[ValidationIssue], visited: frozenset[Path] | None = None
) -> Any:
    seen = (visited or frozenset()) | {yaml_path.resolve()}
    loader = _make_include_loader(yaml_path.parent, root_dir, seen, issues)
    try:
        return yaml.load(yaml_path.read_text(encoding="utf-8"), Loader=loader)
    except Exception as exc:
        issues.append(ValidationIssue("ERROR", "INV-1", str(yaml_path.relative_to(root_dir)), f"YAML error: {exc}"))
        return None


def _agent_tree_has_submit_patch(cfg: Any, base_dir: Path, root_dir: Path, issues: list[ValidationIssue]) -> bool:
    if not isinstance(cfg, dict):
        return False
    for tool in cfg.get("tools") or []:
        if tool == "submit_patch":
            return True
        if isinstance(tool, dict) and "agent_tool" in tool:
            sub_ref = tool["agent_tool"].get("config_path")
            if sub_ref:
                sub_path = (base_dir / sub_ref).resolve()
                if sub_path.is_file():
                    sub_cfg = _load_yaml_with_includes(sub_path, root_dir, issues)
                    if _agent_tree_has_submit_patch(sub_cfg, sub_path.parent, root_dir, issues):
                        return True
    for sub in cfg.get("sub_agents") or []:
        if isinstance(sub, dict) and "config_path" in sub:
            sub_path = (base_dir / sub["config_path"]).resolve()
            if sub_path.is_file():
                sub_cfg = _load_yaml_with_includes(sub_path, root_dir, issues)
                if _agent_tree_has_submit_patch(sub_cfg, sub_path.parent, root_dir, issues):
                    return True
        elif isinstance(sub, dict):
            if _agent_tree_has_submit_patch(sub, base_dir, root_dir, issues):
                return True
    return False


def _validate_agent_cfg(
    cfg: Any,
    yaml_path: Path,
    root_dir: Path,
    report: ValidationReport,
    is_root: bool = False,
) -> None:
    rel = str(yaml_path.relative_to(root_dir)).replace("\\", "/")
    if not isinstance(cfg, dict):
        report.issues.append(ValidationIssue("ERROR", "INV-1", rel, "Agent YAML must parse to a mapping"))
        return

    agent_class = cfg.get("agent_class", "LlmAgent")
    if "model" in cfg and cfg["model"]:
        model_norm = _normalize_model_name(str(cfg["model"]))
        report.models.add(model_norm)
        if model_norm not in ALLOWED_MODELS:
            report.issues.append(
                ValidationIssue(
                    "ERROR",
                    "INV-1",
                    rel,
                    f"Model {model_norm!r} is not in Kaggle ALLOWED_MODELS ({sorted(ALLOWED_MODELS)})",
                )
            )

    instruction = cfg.get("instruction")
    if isinstance(instruction, str):
        if BARE_HINTS_RE.search(instruction):
            report.issues.append(
                ValidationIssue(
                    "ERROR",
                    "INV-2",
                    rel,
                    "Prompt uses bare {hints}; must use optional {hints?} to prevent KeyError on hintless tasks",
                )
            )
        if is_root and "{problem_description}" not in instruction:
            report.issues.append(
                ValidationIssue(
                    "WARNING",
                    "INV-2",
                    rel,
                    "Root instruction does not pin {problem_description}; compaction may drop task details",
                )
            )

    gen = cfg.get("generate_content_config")
    if isinstance(gen, dict):
        max_out = gen.get("max_output_tokens")
        if max_out is not None and (not isinstance(max_out, int) or max_out < 1 or max_out > VLLM_MAX_MODEL_LEN):
            report.issues.append(
                ValidationIssue(
                    "ERROR", "INV-1", rel, f"max_output_tokens={max_out!r} outside 1..{VLLM_MAX_MODEL_LEN}"
                )
            )
        thinking = gen.get("thinking_config")
        if isinstance(thinking, dict):
            tb = thinking.get("thinking_budget")
            if tb is not None and (not isinstance(tb, int) or tb < 0 or tb > VLLM_MAX_MODEL_LEN):
                report.issues.append(
                    ValidationIssue(
                        "ERROR", "INV-1", rel, f"thinking_budget={tb!r} outside 0..{VLLM_MAX_MODEL_LEN}"
                    )
                )
            if "thinking_level" in thinking:
                report.issues.append(
                    ValidationIssue(
                        "WARNING",
                        "INV-1",
                        rel,
                        "Omit thinking_level on vLLM; use thinking_budget + include_thoughts instead",
                    )
                )

    for skill_rel in cfg.get("skills") or []:
        skill_dir = (yaml_path.parent / skill_rel).resolve()
        try:
            skill_dir.relative_to(root_dir.resolve())
        except ValueError:
            report.issues.append(
                ValidationIssue("ERROR", "INV-1", rel, f"Skill path escapes root: {skill_rel}")
            )
            continue
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.is_file():
            report.issues.append(
                ValidationIssue("ERROR", "INV-3", str(skill_rel), "Skill directory missing SKILL.md")
            )
        else:
            sm_text = skill_md.read_text(encoding="utf-8")
            fm_match = FRONTMATTER_RE.match(sm_text)
            if not fm_match:
                report.issues.append(
                    ValidationIssue(
                        "ERROR", "INV-3", str(skill_rel), "SKILL.md missing YAML frontmatter delimited by ---"
                    )
                )
                continue
            try:
                fm_data = yaml.safe_load(fm_match.group(1))
            except Exception as exc:
                report.issues.append(
                    ValidationIssue(
                        "ERROR", "INV-3", str(skill_rel), f"SKILL.md invalid YAML frontmatter: {exc}"
                    )
                )
                continue
            if not isinstance(fm_data, dict):
                report.issues.append(
                    ValidationIssue(
                        "ERROR", "INV-3", str(skill_rel), "SKILL.md frontmatter must parse to a YAML mapping"
                    )
                )
                continue
            sk_name = fm_data.get("name")
            if (
                not isinstance(sk_name, str)
                or not sk_name
                or len(sk_name) > 64
                or not ADK_SKILL_NAME_RE.fullmatch(sk_name)
            ):
                report.issues.append(
                    ValidationIssue(
                        "ERROR",
                        "INV-3",
                        str(skill_rel),
                        f"SKILL.md frontmatter name {sk_name!r} must be lowercase kebab-case "
                        "(a-z, 0-9, hyphens; <=64 chars) for Google ADK Frontmatter validation",
                    )
                )
            elif sk_name != skill_dir.name:
                report.issues.append(
                    ValidationIssue(
                        "ERROR",
                        "INV-3",
                        str(skill_rel),
                        f"SKILL.md frontmatter name {sk_name!r} must match skill directory name {skill_dir.name!r}",
                    )
                )
            sk_desc = fm_data.get("description")
            if not isinstance(sk_desc, str) or not sk_desc.strip() or len(sk_desc) > 1024:
                report.issues.append(
                    ValidationIssue(
                        "ERROR",
                        "INV-3",
                        str(skill_rel),
                        "SKILL.md frontmatter requires non-empty 'description' string (<=1024 chars)",
                    )
                )

    # Validate sub_agents & SequentialAgent submit_patch placement
    sub_agents = cfg.get("sub_agents") or []
    for idx, sub in enumerate(sub_agents):
        if isinstance(sub, dict) and "config_path" in sub:
            ref = sub["config_path"]
            sub_path = (yaml_path.parent / ref).resolve()
            if ".." in Path(ref).parts or Path(ref).is_absolute():
                report.issues.append(
                    ValidationIssue("ERROR", "INV-1", rel, f"Path traversal in sub_agent config_path: {ref}")
                )
                continue
            if not sub_path.is_file():
                report.issues.append(
                    ValidationIssue("ERROR", "INV-1", rel, f"Missing sub_agent config: {ref}")
                )
                continue
            sub_cfg = _load_yaml_with_includes(sub_path, root_dir, report.issues)
            _validate_agent_cfg(sub_cfg, sub_path, root_dir, report, is_root=False)
            if agent_class == "SequentialAgent" and idx < len(sub_agents) - 1:
                if _agent_tree_has_submit_patch(sub_cfg, sub_path.parent, root_dir, report.issues):
                    report.issues.append(
                        ValidationIssue(
                            "ERROR",
                            "INV-2",
                            rel,
                            f"Non-final SequentialAgent step {idx} ({ref}) declares submit_patch; "
                            "submit_patch terminates the entire run",
                        )
                    )
        elif isinstance(sub, dict):
            _validate_agent_cfg(sub, yaml_path, root_dir, report, is_root=False)
            if agent_class == "SequentialAgent" and idx < len(sub_agents) - 1:
                if _agent_tree_has_submit_patch(sub, yaml_path.parent, root_dir, report.issues):
                    report.issues.append(
                        ValidationIssue(
                            "ERROR",
                            "INV-2",
                            rel,
                            f"Non-final inline SequentialAgent step {idx} declares submit_patch",
                        )
                    )

    for tool in cfg.get("tools") or []:
        if isinstance(tool, dict) and "agent_tool" in tool:
            ref = tool["agent_tool"].get("config_path")
            if ref:
                sub_path = (yaml_path.parent / ref).resolve()
                if not sub_path.is_file():
                    report.issues.append(
                        ValidationIssue("ERROR", "INV-1", rel, f"Missing agent_tool config: {ref}")
                    )
                else:
                    sub_cfg = _load_yaml_with_includes(sub_path, root_dir, report.issues)
                    _validate_agent_cfg(sub_cfg, sub_path, root_dir, report, is_root=False)


def _sorted_files(root_dir: Path) -> list[Path]:
    """Return all regular files under root_dir sorted by canonical POSIX relative path (OS-independent)."""
    return sorted(
        (p for p in root_dir.rglob("*") if p.is_file()),
        key=lambda p: p.relative_to(root_dir).as_posix(),
    )


def compute_bundle_digest(submission_dir: Path) -> str:
    h = hashlib.sha256()
    for p in _sorted_files(submission_dir):
        rel = p.relative_to(submission_dir).as_posix()
        h.update(rel.encode("utf-8"))
        h.update(b"\x00")
        h.update(p.read_bytes())
        h.update(b"\x00")
    return h.hexdigest()[:12]


def validate_submission_dir(submission_dir: Path) -> ValidationReport:
    root_dir = submission_dir.resolve()
    report = ValidationReport(root_dir=root_dir)

    if not root_dir.is_dir():
        report.issues.append(ValidationIssue("ERROR", "INV-1", str(submission_dir), "Submission directory not found"))
        return report

    root_configs = [root_dir / n for n in ROOT_CONFIG_NAMES if (root_dir / n).is_file()]
    if len(root_configs) == 0:
        report.issues.append(
            ValidationIssue("ERROR", "INV-1", ".", "Missing root agent.yaml (or root_agent.yaml)")
        )
        return report
    if len(root_configs) > 1:
        report.issues.append(
            ValidationIssue(
                "ERROR", "INV-1", ".", f"Multiple root configs found: {[p.name for p in root_configs]}"
            )
        )

    for p in sorted(root_dir.rglob("*")):
        rel = str(p.relative_to(root_dir)).replace("\\", "/")
        if p.is_symlink():
            report.issues.append(ValidationIssue("ERROR", "INV-1", rel, "Symlinks are forbidden in submissions"))
            continue
        if not p.is_file():
            continue
        report.file_count += 1
        report.total_bytes += p.stat().st_size
        ext = p.suffix.lower()
        if ext not in ALLOWED_EXTENSIONS:
            report.issues.append(
                ValidationIssue("ERROR", "INV-1", rel, f"Disallowed file extension {ext!r}")
            )
        if ext == ".py":
            parts = p.relative_to(root_dir).parts
            if len(parts) < 4 or parts[0] != "skills" or parts[2] != "scripts":
                report.issues.append(
                    ValidationIssue(
                        "ERROR",
                        "INV-1",
                        rel,
                        ".py files are only allowed inside skills/<skill_name>/scripts/",
                    )
                )

    if report.total_bytes >= MAX_UNPACKED_BYTES:
        report.issues.append(
            ValidationIssue(
                "ERROR",
                "INV-1",
                ".",
                f"Unpacked size {report.total_bytes} bytes exceeds 3 GiB limit ({MAX_UNPACKED_BYTES})",
            )
        )

    root_cfg = _load_yaml_with_includes(root_configs[0], root_dir, report.issues)
    _validate_agent_cfg(root_cfg, root_configs[0], root_dir, report, is_root=True)

    eval_cfg_path = root_dir / "eval_config.yaml"
    if eval_cfg_path.is_file():
        ec = _load_yaml_with_includes(eval_cfg_path, root_dir, report.issues)
        if not isinstance(ec, dict) or not isinstance(ec.get("evaluation"), dict):
            report.issues.append(
                ValidationIssue("ERROR", "INV-1", "eval_config.yaml", "Must contain top-level 'evaluation:' mapping")
            )

    if len(report.models) == 0:
        report.issues.append(ValidationIssue("ERROR", "INV-1", root_configs[0].name, "No base model declared"))
    elif len(report.models) > 1:
        report.issues.append(
            ValidationIssue(
                "ERROR",
                "INV-1",
                ".",
                f"Single-model rule violated: found multiple base models {sorted(report.models)}",
            )
        )

    report.bundle_digest = compute_bundle_digest(root_dir)
    return report


def pack_submission(submission_dir: Path, output_zip: Path) -> ValidationReport:
    report = validate_submission_dir(submission_dir)
    if not report.ok:
        return report
    output_zip.parent.mkdir(parents=True, exist_ok=True)
    root_dir = submission_dir.resolve()
    with zipfile.ZipFile(output_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in _sorted_files(root_dir):
            arcname = p.relative_to(root_dir).as_posix()
            zf.write(p, arcname=arcname)
    with zipfile.ZipFile(output_zip, "r") as zf:
        bad = zf.testzip()
        if bad is not None:
            report.issues.append(ValidationIssue("ERROR", "INV-1", bad, f"Corrupt zip member: {bad}"))
    return report
