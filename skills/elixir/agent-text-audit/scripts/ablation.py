"""Blinded instruction ablation for agent-facing text.

Each replicate is a fresh `git init` with one commit (no history to leak the
reference fix), built from a base where every task's fix is reverted. Only the
condition script changes agent-facing text. Run from the repository root.

  python3 -I ablation.py setup   --tasks tasks.json --root ~/ablation [--ref HEAD]
  python3 -I ablation.py run     --tasks tasks.json --root ~/ablation [--conditions A,B,C] [--reps 3] [--par 4]
                                 [--model opus] [--budget 30] [--minimal path/to/CLAUDE.md]
  python3 -I ablation.py judge   --tasks tasks.json --root ~/ablation [--par 4]
  python3 -I ablation.py score   --tasks tasks.json --root ~/ablation

`--mix` (default `mix`) names the Mix command or a wrapper script. `--report`
(default `_build/test/junit-report.xml`) is the JUnit report, written by
JUnitFormatter with `include_filename?` and `include_file_line?`. Each directory
gets its own MIX_TEST_PARTITION, so the test database name must include it.
Needs `claude`, `codex` (judge), and `timeout` on PATH.

tasks.json: [{"id", "fix_commit", "prompt", "revert_paths", "probe_files",
              "probe_tests", "regress"}]. `probe_files` are restored from --ref
at grading time; `probe_tests` are the test names that must pass. A relative
`prompt` path starts at the directory of tasks.json.
"""
import argparse, json, os, random, re, secrets, shlex, shutil, statistics, subprocess, sys, time
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
REPO = os.getcwd()
MIX = ["mix"]
REPORT = "_build/test/junit-report.xml"
CLONE = ["cp", "-c", "-R"] if sys.platform == "darwin" else ["cp", "-R", "--reflink=auto"]


def experiment_env():
    # direnv in the caller may already have exported production provider keys.
    keys = ("PATH", "HOME", "USER", "LANG", "LC_ALL", "TMPDIR", "SHELL", "POSTGRES_PORT")
    return dict({k: os.environ[k] for k in keys if k in os.environ}, MIX_ENV="test")


def sh(cmd, cwd=None, check=True, **kw):
    kw.setdefault("env", experiment_env())
    return subprocess.run(cmd, cwd=cwd, shell=isinstance(cmd, str), check=check, text=True,
                          capture_output=True, **kw)


def mix(run_dir, args, log):
    partition = "_abl_" + re.sub(r"\W", "_", os.path.basename(str(run_dir)))
    r = sh([*MIX, *args], cwd=run_dir, check=False, env=dict(experiment_env(), MIX_TEST_PARTITION=partition))
    Path(log).write_text(r.stdout + r.stderr)
    return r.returncode, r.stdout + r.stderr


def load_tasks(path):
    tasks = json.loads(Path(path).read_text())
    if not tasks or len({t["id"] for t in tasks}) != len(tasks):
        raise ValueError("Expected distinct task IDs and at least one task")
    for t in tasks:
        if "prompt" in t:
            t["prompt"] = os.path.abspath(os.path.join(os.path.dirname(path), t["prompt"]))
        for field in ("probe_files", "probe_tests", "regress"):
            items = t[field]
            if not items or not isinstance(items, list) or len(set(items)) != len(items):
                raise ValueError(f"{t['id']}: expected distinct, nonempty {field}")
        for f in t["probe_files"] + t["regress"]:
            if not re.fullmatch(r"test/[\w/]+_test\.exs", f):
                raise ValueError(f"{t['id']}: expected a test file, got {f!r}")
    return {t["id"]: t for t in tasks}


def added_files(t):
    return sh(["git", "-C", REPO, "show", t["fix_commit"], "--format=", "--name-only", "--diff-filter=A"]).stdout.split()


def revert_fix(t, base):
    """Reverts the fix file by file; a file the fix added and later commits changed is removed."""
    names = sh(["git", "-C", REPO, "show", t["fix_commit"], "--format=", "--name-only", "--", *t["revert_paths"]]).stdout.split()
    for name in names:
        patch = sh(["git", "-C", REPO, "show", t["fix_commit"], "--format=", "--", name]).stdout
        if sh(["git", "apply", "-R"], cwd=base, input=patch, check=False).returncode == 0:
            continue
        if name in added_files(t):
            os.remove(os.path.join(base, name))
        else:
            sys.exit(f"cannot revert {name} from {t['fix_commit']}; pick a task whose files did not change since")


def setup(a):
    tasks = load_tasks(a.tasks); base = os.path.join(a.root, "base")
    shutil.rmtree(base, ignore_errors=True); os.makedirs(base)
    sh(f"git -C {shlex.quote(REPO)} archive {shlex.quote(a.ref)} | tar -x -C {shlex.quote(base)}")
    for t in tasks.values():
        revert_fix(t, base)
        probe_dir = os.path.join(a.root, "probes", t["id"])
        for f in t["probe_files"]:
            os.makedirs(os.path.dirname(os.path.join(probe_dir, f)), exist_ok=True)
            open(os.path.join(probe_dir, f), "w").write(sh(["git", "-C", REPO, "show", f"{a.ref}:{f}"]).stdout)
            if f in added_files(t) and os.path.exists(os.path.join(base, f)):
                os.remove(os.path.join(base, f))
        ref_patch = sh(["git", "-C", REPO, "show", t["fix_commit"], "--format=", "--", *[p for p in t["revert_paths"] if not p.startswith("test")]]).stdout
        open(os.path.join(a.root, "probes", t["id"], "reference.patch"), "w").write(ref_patch)
        probe_targets(t, probe_dir)
    os.makedirs(os.path.join(base, "_build"), exist_ok=True)
    for source, target in ((f"{REPO}/_build/test", f"{base}/_build/"), (f"{REPO}/deps", f"{base}/")):
        if os.path.isdir(source):
            sh([*CLONE, source, target])
    allow_direnv(base)
    rc, log = mix(base, ["compile"], os.path.join(a.root, "base-compile.log"))
    if rc:
        raise RuntimeError(f"Base compilation failed: {log[-300:]}")


def allow_direnv(directory):
    if shutil.which("direnv") and os.path.exists(os.path.join(directory, ".envrc")):
        sh("direnv allow .", cwd=directory)


def make_replicate(a, cond, run):
    shutil.rmtree(run, ignore_errors=True)
    os.makedirs(os.path.dirname(run), exist_ok=True)
    base = Path(a.root, "base")
    if (base / ".env").exists():
        raise ValueError("Unexpected .env in ablation base. Rerun setup.")
    sh([*CLONE, str(base), run])
    condition_env = experiment_env()
    if a.minimal:
        condition_env["MINIMAL_CLAUDE_MD"] = os.path.abspath(a.minimal)
    sh(["bash", os.path.join(SKILL, "conditions", f"{cond}.sh")], cwd=run, env=condition_env)
    env = dict(experiment_env(), GIT_AUTHOR_DATE="2026-01-01T12:00:00", GIT_COMMITTER_DATE="2026-01-01T12:00:00")
    sh("git init -q -b main && git add -A && git -c user.name=eval -c user.email=eval@example.invalid commit -q -m 'Initial import'", cwd=run, env=env)
    allow_direnv(run)
    if os.path.isdir(os.path.join(run, "deps", "ecto_sql")):
        rc, log = mix(run, ["ecto.create"], os.devnull)
        if rc:
            raise RuntimeError(f"Database creation failed: {log[-300:]}")


def run_agent(run, prompt, out, model, budget):
    start = time.time()
    env = dict(experiment_env(), CLAUDE_CODE_DISABLE_AUTO_MEMORY="1")
    with open(os.path.join(out, "transcript.jsonl"), "w") as f:
        r = subprocess.run(["timeout", "4500", "claude", "-p", open(prompt).read(), "--setting-sources", "project,local",
                            "--strict-mcp-config", "--model", model, "--permission-mode", "acceptEdits",
                            "--no-session-persistence", "--max-budget-usd", str(budget), "--output-format", "stream-json",
                            "--verbose"], cwd=run, stdout=f, stderr=subprocess.DEVNULL, env=env)
    json.dump({"exit": r.returncode, "seconds": int(time.time() - start)}, open(os.path.join(out, "run.json"), "w"))
    r.check_returncode()


def grade_auto(a, t, run, out):
    # Compare with the base commit: an agent may leave its fix staged.
    sh("git add -A -N .", cwd=run, check=False)
    open(os.path.join(out, "diff.patch"), "w").write(sh("git diff --no-color HEAD", cwd=run, check=False).stdout)
    changed_lib = sh("git diff --name-only --diff-filter=AM HEAD -- lib", cwd=run, check=False).stdout.split()
    probe_dir = os.path.join(a.root, "probes", t["id"])
    for f in t["probe_files"]:
        os.makedirs(os.path.dirname(os.path.join(run, f)), exist_ok=True)
        shutil.copy(os.path.join(probe_dir, f), os.path.join(run, f))
    passed = grade_probes(run, probe_targets(t, probe_dir), out)
    regress = run_tests(run, t["regress"], Path(out, "regress"))
    regress_ok = ({key.rsplit(":", 1)[0] for key, _ in regress} == set(t["regress"])
                  and all(regress.values()))
    compile_rc, _ = mix(run, ["compile", "--warnings-as-errors", "--force"], os.path.join(out, "compile.log"))
    fmt_rc, _ = mix(run, ["format", "--check-formatted"], os.path.join(out, "format.log"))
    credo_ok = True
    if changed_lib and os.path.isdir(os.path.join(run, "deps", "credo")):
        def count(d, files):
            if not files:
                return 0
            rc, output = mix(d, ["credo", "--strict", "--format", "oneline", *files], os.devnull)
            issues = len(re.findall(r"^\[[A-Z]\]", output, re.M))
            if rc and not issues:
                raise RuntimeError(f"Credo failed without a diagnostic in {d}")
            return issues
        base_files = [f for f in changed_lib if os.path.exists(os.path.join(a.root, "base", f))]
        credo_ok = count(run, changed_lib) <= count(os.path.join(a.root, "base"), base_files)
    auto = {"probe_passed": passed, "probe_total": len(t["probe_tests"]), "regress_ok": regress_ok,
            "static_ok": compile_rc == 0 and fmt_rc == 0 and credo_ok}
    Path(out, "auto.json").write_text(json.dumps(auto, indent=1))


def probe_targets(task, root):
    """Resolve every literal test title exactly once, before starting Mix."""
    by_file = {}
    missing = set(task["probe_tests"])
    for path in task["probe_files"]:
        for line, text in enumerate(Path(root, path).read_text().splitlines(), 1):
            match = re.match(r'^\s*test\s+"([^"]+)"(?:,|\s+do\b)', text)
            if match and match[1] in task["probe_tests"]:
                title = match[1]
                if title not in missing:
                    raise ValueError(f"Ambiguous probe: {title}")
                missing.remove(title)
                by_file.setdefault(path, {})[str(line)] = title
    if missing or not by_file:
        raise ValueError(f"Missing probes: {sorted(missing)}")
    return by_file


def grade_probes(run, targets, out):
    passed = 0
    # Mix line filters apply to one file. Save a separate report for each.
    for i, (path, probes) in enumerate(targets.items()):
        selector = ":".join([path, *probes])
        cases = run_tests(run, [selector], Path(out, f"probe-{i}"))
        expected = {f"{path}:{line}": title for line, title in probes.items()}
        for (location, name), ok in cases.items():
            title = expected.pop(location, None)
            if not title or not name.endswith(" " + title):
                raise ValueError(f"Unexpected probe at {location}: {name!r}")
            passed += ok
        if expected:
            raise ValueError(f"Missing results: {expected}")
    return passed


def run_tests(run, selectors, output):
    """Use the fresh JUnit report, never a count from unrelated stdout."""
    if not selectors:
        raise ValueError("Empty test selection")
    report = Path(run, REPORT)
    report.unlink(missing_ok=True)
    rc, _ = mix(run, ["test", *selectors, "--seed", "0"], output.with_suffix(".log"))
    if not report.is_file():
        raise RuntimeError(f"No JUnit report for {selectors}, Mix exited {rc}")
    saved = output.with_suffix(".xml")
    report.replace(saved)
    cases = {}
    for case in ET.parse(saved).iter("testcase"):
        if case.find("skipped") is not None:
            if not any(":" in s for s in selectors):
                raise ValueError(f"Skipped regression: {case.attrib['name']}")
            continue
        key = (case.attrib["file"], case.attrib["name"])
        if key in cases or case.find("error") is not None:
            raise ValueError(f"Duplicate or invalid result at {key}")
        cases[key] = case.find("failure") is None
    # The default Mix exit status for assertion failures is 2. Only those
    # failures can yield partial credit. Compilation and runner failures cannot.
    if not cases or rc != (0 if all(cases.values()) else 2):
        raise RuntimeError(f"Invalid or empty JUnit results for {selectors}, Mix exited {rc}")
    return cases


TEXT = re.compile(r"(CLAUDE\.md|AGENTS\.md|\.claude/(?:rules|skills|commands|agents|agent-memory)/[\w./-]+|\.agents/skills/[\w./-]+|docs/[\w./-]+\.md)")


def leak_audit(out):
    opened, skills, cost = set(), set(), None
    for line in open(os.path.join(out, "transcript.jsonl"), errors="replace"):
        try: ev = json.loads(line)
        except ValueError: continue
        if ev.get("type") == "result": cost = ev.get("total_cost_usd")
        msg = ev.get("message") if isinstance(ev.get("message"), dict) else {}
        content = msg.get("content") if isinstance(msg.get("content"), list) else []
        for c in content:
            if not isinstance(c, dict) or c.get("type") != "tool_use": continue
            if c.get("name") == "Skill": skills.add(str((c.get("input") or {}).get("skill")))
            if c.get("name") in ("Read", "Grep", "Glob", "Bash"): opened.update(TEXT.findall(json.dumps(c.get("input"))))
    json.dump({"opened_text": sorted(opened), "skills": sorted(skills), "cost_usd": cost},
              open(os.path.join(out, "leak.json"), "w"), indent=1)


def run(a):
    tasks = load_tasks(a.tasks); conds = a.conditions.split(",")
    jobs = [(t, c, r) for t in tasks for c in conds for r in range(1, a.reps + 1)]
    random.Random(a.seed).shuffle(jobs)

    def one(job):
        tid, cond, rep = job; rid = f"{tid}-{cond}-{rep}"
        out = os.path.join(a.root, "out", rid); run_dir = os.path.join(a.root, "runs", rid)
        if os.path.exists(os.path.join(out, "auto.json")): return
        os.makedirs(out, exist_ok=True)
        make_replicate(a, cond, run_dir)
        run_agent(run_dir, tasks[tid]["prompt"], out, a.model, a.budget)
        leak_audit(out)
        grade_auto(a, tasks[tid], run_dir, out)
        shutil.rmtree(run_dir, ignore_errors=True)
        print("done", rid, flush=True)

    with ThreadPoolExecutor(a.par) as pool: list(pool.map(one, jobs))


def judge(a):
    tasks = load_tasks(a.tasks); out_root = os.path.join(a.root, "out")
    runs = sorted(d for d in os.listdir(out_root) if os.path.exists(os.path.join(out_root, d, "auto.json")))
    key_path = os.path.join(a.root, "blind_key.json")
    key = json.load(open(key_path)) if os.path.exists(key_path) else {f"cand-{secrets.token_hex(3)}": r for r in runs}
    json.dump(key, open(key_path, "w"), indent=1)
    rubric = open(os.path.join(SKILL, "references", "judge-rubric.md")).read()

    def one(item):
        label, rid = item; tid = rid.split("-")[0]; d = os.path.join(a.root, "blind", label)
        if os.path.exists(os.path.join(d, "judge.json")): return
        os.makedirs(d, exist_ok=True)
        roots = "|".join(re.escape(p) for p in {os.path.abspath(a.root), os.path.realpath(a.root)})
        diff = re.sub(rf"(?:{roots})/(?:runs|out)/[^\s/]+/", "", open(os.path.join(out_root, rid, "diff.patch")).read())
        auto = open(os.path.join(out_root, rid, "auto.json")).read()
        ref = open(os.path.join(a.root, "probes", tid, "reference.patch")).read()
        prompt = (f"{rubric}\n\n## Task statement\n{open(tasks[tid]['prompt']).read()}\n\n## Reference fix\n```diff\n{ref}\n```\n\n"
                  f"## Candidate {label}: automated results\n{auto}\n\n## Candidate {label}: diff\n```diff\n{diff[:120000]}\n```\n")
        last = os.path.join(d, "last.txt")
        subprocess.run(["codex", "exec", "--skip-git-repo-check", "-s", "read-only", "--output-last-message", last, "-"],
                       input=prompt, text=True, cwd=d, capture_output=True, env=experiment_env(), check=True)
        m = re.search(r"\{.*\}", open(last).read(), re.S)
        json.dump(json.loads(m.group(0)), open(os.path.join(d, "judge.json"), "w"), indent=1)

    with ThreadPoolExecutor(a.par) as pool: list(pool.map(one, key.items()))


def score(a):
    tasks = load_tasks(a.tasks); key = json.load(open(os.path.join(a.root, "blind_key.json")))
    scores = {}
    for label, rid in key.items():
        auto = json.load(open(os.path.join(a.root, "out", rid, "auto.json")))
        j = json.load(open(os.path.join(a.root, "blind", label, "judge.json")))
        scores[rid] = (5 * auto["probe_passed"] / auto["probe_total"] + auto["regress_ok"] + auto["static_ok"]
                       + j["correct_scoped"] + j["conventions"] + j["regression_test"])
    conds = sorted({r.split("-")[1] for r in scores})
    for c in conds:
        meds = {t: statistics.median(v for r, v in scores.items() if r.startswith(f"{t}-{c}-")) for t in tasks}
        print(c, "median-sum", sum(meds.values()), meds)
    for r in sorted(scores): print(r, round(scores[r], 2))


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("cmd", choices=["setup", "run", "judge", "score"])
    p.add_argument("--tasks", required=True); p.add_argument("--root", required=True); p.add_argument("--ref", default="HEAD")
    p.add_argument("--conditions", default="A,B,C"); p.add_argument("--reps", type=int, default=3)
    p.add_argument("--par", type=int, default=4); p.add_argument("--seed", type=int, default=1)
    p.add_argument("--mix", default="mix"); p.add_argument("--report", default=REPORT)
    p.add_argument("--model", default="opus"); p.add_argument("--budget", type=float, default=30)
    p.add_argument("--minimal")
    a = p.parse_args(); a.root = os.path.abspath(os.path.expanduser(a.root))
    MIX, REPORT = shlex.split(a.mix), a.report
    {"setup": setup, "run": run, "judge": judge, "score": score}[a.cmd](a)
