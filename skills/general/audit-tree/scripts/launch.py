#!/usr/bin/env python3
"""Prepare a native Codex agent tree without changing user configuration."""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
import subprocess
import sys
import uuid

SKILL = Path(__file__).resolve().parents[1]


def repository_root():
    result = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    return Path(result.stdout.strip()) if result.returncode == 0 else Path.cwd()


ROOT = repository_root()


def find_skill(name):
    """Prefer the repository's copy, then the skills installed beside this one."""
    # Installed skills sit side by side; this repository groups them by folder.
    groups = [SKILL.parent.parent / group for group in ("general", "elixir")]
    folders = [ROOT / ".agents/skills", ROOT / ".claude/skills", SKILL.parent, *groups]
    for folder in folders:
        path = folder / name / "SKILL.md"
        if path.is_file():
            return path
    return None


def parser():
    result = argparse.ArgumentParser(description=__doc__)
    mode = result.add_mutually_exclusive_group()
    mode.add_argument("--apply", action="store_true", help="Implement confirmed in-scope findings")
    mode.add_argument("--audit-only", action="store_true", help="Report only (default)")
    result.add_argument("--scope", default="repository", help="Paths or domain to inspect")
    result.add_argument("--skills", default="all", help="Comma-separated skills or groups (general, elixir), or all")
    result.add_argument("--list", action="store_true", help="List the maintained engineering set and exit")
    result.add_argument("--coordinator-model", default="gpt-6-astra")
    result.add_argument("--auditor-model", default="gpt-6-astra")
    result.add_argument("--implementer-model", default="gpt-6-sol")
    result.add_argument("--reasoning", default="high", help="Coordinator and auditor effort")
    result.add_argument("--implementation-reasoning", default="high")
    result.add_argument("--fast", action="store_true", help="Request fast tier for the entire tree")
    result.add_argument("--max-agents", type=int, help="Total open child threads; default: skills + 4")
    result.add_argument("--max-implementers", type=int, default=4)
    result.add_argument("--dry-run", action="store_true", help="Validate and print plan; launch no agents")
    return result


def build_plan(args, groups):
    catalog = {name: lens for audits in groups.values() for name, lens in audits.items()}
    requested = [name.strip() for name in args.skills.split(",")]
    # A group name selects its installed skills; a skill named directly must be installed.
    explicit = {name for name in requested if name != "all" and name not in groups}
    names = []
    for name in requested:
        names += catalog if name == "all" else groups.get(name, [name])
    names = list(dict.fromkeys(names))
    unknown = set(names) - catalog.keys()
    if unknown:
        raise ValueError("Unknown engineering skills: " + ", ".join(sorted(unknown)))
    paths = {name: find_skill(name) for name in names}
    missing = [name for name in names if paths[name] is None]
    if explicit & set(missing):
        raise ValueError("Skills not installed: " + ", ".join(name for name in missing if name in explicit))
    names = [name for name in names if paths[name]]
    if not names:
        raise ValueError("No engineering skill is installed")
    limit = args.max_agents if args.max_agents is not None else len(names) + 4
    if limit < 1 or args.max_implementers < 1:
        raise ValueError("Agent limits must be positive")
    if args.apply and limit < 2:
        raise ValueError("Apply mode requires at least two child slots for an auditor and its implementer")
    return {
        "mode": "apply" if args.apply else "audit-only",
        "scope": args.scope,
        "skills": [
            {"name": name, "lens": catalog[name], "path": str(paths[name])} for name in names
        ],
        "not_installed": missing,
        "models": {
            "coordinator": args.coordinator_model,
            "auditor": args.auditor_model,
            "implementer": args.implementer_model,
        },
        "reasoning": {
            "coordinator": args.reasoning,
            "auditor": args.reasoning,
            "implementer": args.implementation_reasoning,
        },
        "service_tier": "fast" if args.fast else "inherit",
        "max_agents": limit,
        "max_implementers": min(args.max_implementers, limit - 1) if args.apply else 0,
    }


def validate_models(plan, models):
    available = {model["slug"]: model for model in models}
    roles = ["coordinator", "auditor"]
    if plan["mode"] == "apply":
        roles.append("implementer")
    for role in roles:
        name = plan["models"][role]
        if name not in available:
            raise ValueError(f"{role} model is not in the installed catalog: {name}")
        model = available[name]
        efforts = {entry["effort"] for entry in model.get("supported_reasoning_levels", [])}
        if plan["reasoning"][role] not in efforts:
            raise ValueError(f"Unsupported {role} reasoning for {name}: {plan['reasoning'][role]}")
        tiers = {entry["id"] for entry in model.get("service_tiers", [])}
        if plan["service_tier"] == "fast" and not (
            tiers & {"fast", "priority"} or "fast" in model.get("additional_speed_tiers", [])
        ):
            raise ValueError(f"Fast tier is not advertised for {role} model {name}")


def config_args(plan):
    settings = {
        "model_reasoning_effort": plan["reasoning"]["coordinator"],
        "agents.enabled": True,
        "agents.max_concurrent_threads_per_session": plan["max_agents"],
        "agents.default_subagent_model": plan["models"]["auditor"],
        "agents.default_subagent_reasoning_effort": plan["reasoning"]["auditor"],
    }
    if plan["service_tier"] == "fast":
        settings["service_tier"] = "fast"
    return [arg for key, value in settings.items() for arg in ("-c", f"{key}={json.dumps(value)}")]


def main(argv=None):
    cli = parser()
    args = cli.parse_args(argv)
    groups = json.loads((SKILL / "references/audits.json").read_text())
    if args.list:
        for group, audits in groups.items():
            print(f"[{group}]")
            for name, lens in audits.items():
                print(f"{name}: {lens}")
        return 0
    try:
        plan = build_plan(args, groups)
        codex = shutil.which("codex")
        if not codex:
            raise ValueError("Install Codex CLI and sign in before running audit-tree")
        result = subprocess.run(
            [codex, "debug", "models"], cwd=ROOT, check=True, capture_output=True, text=True
        )
        validate_models(plan, json.loads(result.stdout)["models"])
        command = [codex, "-C", str(ROOT), "--model", plan["models"]["coordinator"]]
        command += config_args(plan)
        if args.dry_run:
            print(json.dumps({"plan": plan, "command_prefix": command}, indent=2))
            return 0
        branch = subprocess.run(
            ["git", "branch", "--show-current"], cwd=ROOT, check=True, capture_output=True, text=True
        ).stdout.strip()
        if args.apply and (not branch or branch in {"main", "master"}):
            raise ValueError("Apply mode requires an existing feature branch")
        run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid.uuid4().hex[:8]
        run_dir = ROOT / ".context/audit-tree" / run_id
        run_dir.mkdir(parents=True)
        # Keep run evidence out of the audited repository's status and commits.
        (run_dir.parent / ".gitignore").write_text("*\n")
        plan.update({"run_id": run_id, "workspace": str(ROOT), "branch": branch})
        (run_dir / "manifest.json").write_text(json.dumps(plan, indent=2) + "\n")
        status = subprocess.run(
            ["git", "status", "--porcelain=v1", "-uall"], cwd=ROOT, check=True, capture_output=True, text=True
        ).stdout
        (run_dir / "initial-status.txt").write_text(status)
        prompt = (
            f"Use $audit-tree at {SKILL / 'SKILL.md'}. "
            f"You are the root coordinator. Read {run_dir / 'manifest.json'} for the selected "
            "models, reasoning, scope, mode and concurrency. This invocation explicitly authorizes "
            "native child agents and, only in apply mode, implementation of confirmed in-scope findings. "
            f"Keep run evidence under {run_dir}. Preserve the branch and unrelated edits recorded in "
            f"{run_dir / 'initial-status.txt'}. Follow the skill through its completion boundary."
        )
        (run_dir / "prompt.txt").write_text(prompt + "\n")
        print(json.dumps(plan, indent=2), flush=True)
        print(f"Run artifacts: {run_dir}", flush=True)
        # Native interactive Codex retains steering, agent navigation and approvals.
        # Do not launch a detached shell tree or override the user's permission policy.
        return subprocess.call(command + [prompt], cwd=ROOT)
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as error:
        cli.exit(2, f"audit-tree: {error}\n")


if __name__ == "__main__":
    sys.exit(main())
