"""Count, per inventory file, how many historical sessions opened it (Read/Bash/Grep path hit, or Skill invocation).

Usage: python3 -I mine_transcripts.py <inventory.json> <out.json>   (run from the repository root)

Reads the Claude Code transcripts of this repository and its git worktrees. Add
`--match REGEX` for the transcript directories of deleted or moved checkouts,
and `--exclude REGEX` to drop other projects that the match catches.
"""
import argparse, json, os, re, subprocess, glob, time
from collections import defaultdict
parser = argparse.ArgumentParser()
parser.add_argument("inventory"); parser.add_argument("out")
parser.add_argument("--match"); parser.add_argument("--exclude")
parser.add_argument("--projects-dir", default="~/.claude/projects")
args = parser.parse_args()
inv = json.load(open(args.inventory))
paths = [r["path"] for r in inv]
# skill name -> SKILL.md paths
skill_paths = defaultdict(list)
for p in paths:
    m = re.match(r'^\.(claude|agents)/skills/([^/]+)/SKILL\.md$', p)
    if m: skill_paths[m.group(2)].append(p)
cmd_paths = {os.path.basename(p)[:-3]: p for p in paths if p.startswith('.claude/commands/')}
# match by unique tail path (from first dir of repo)
pat = re.compile(r'((?:\.claude|\.agents|docs|plans|design)/[A-Za-z0-9_\-./]+?\.mdc?|(?<![A-Za-z0-9_/.-])(?:CLAUDE|AGENTS)\.md)')
pathset = set(paths)
def encoded(path):
    return re.sub(r'[^A-Za-z0-9]', '-', path)
git = subprocess.run(['git', 'worktree', 'list', '--porcelain'], capture_output=True, text=True)
checkouts = [l.split(' ', 1)[1] for l in git.stdout.splitlines() if l.startswith('worktree ')] or [os.getcwd()]
names = {encoded(c) for c in checkouts}
roots = []
for d in glob.glob(os.path.join(os.path.expanduser(args.projects_dir), '*')):
    name = os.path.basename(d)
    if args.exclude and re.search(args.exclude, name): continue
    if name in names or (args.match and re.search(args.match, name)): roots.append(d)
print("transcript directories", len(roots), *sorted(os.path.basename(r) for r in roots), sep="\n  ")
since = time.time() - 60*86400
opened = defaultdict(set); opened60 = defaultdict(set)
sessions = 0; sessions60 = 0
def norm(s, cwd):
    for c in sorted({cwd, *checkouts} - {''}, key=len, reverse=True):
        if s.startswith(c + '/'):
            s = s[len(c) + 1:]
            break
    m = re.search(r'((?:\.claude|\.agents|docs|plans|design)/.*)$', s)
    return m.group(1) if m else os.path.basename(s) if os.path.basename(s) in ('CLAUDE.md','AGENTS.md') else s
for root in roots:
    for f in glob.glob(root + '/*.jsonl'):
        try: mt = os.path.getmtime(f)
        except OSError: continue
        sid = f; recent = mt >= since
        sessions += 1; sessions60 += recent
        try: fh = open(f, errors='replace')
        except OSError: continue
        hits = set()
        for line in fh:
            if '"tool_use"' not in line and 'command-name' not in line: continue
            try: ev = json.loads(line)
            except Exception: continue
            msg = ev.get('message') or {}
            cwd = str(ev.get('cwd') or '')
            content = msg.get('content')
            if isinstance(content, str):
                for m in re.finditer(r'<command-name>/?([\w:-]+)</command-name>', content):
                    n = m.group(1).split(':')[-1]
                    hits.update(skill_paths.get(n, [])); 
                    if n in cmd_paths: hits.add(cmd_paths[n])
                continue
            if not isinstance(content, list): continue
            for c in content:
                if not isinstance(c, dict) or c.get('type') != 'tool_use': continue
                name = c.get('name'); inp = c.get('input') or {}
                if name == 'Skill':
                    n = str(inp.get('skill','')).split(':')[-1]
                    hits.update(skill_paths.get(n, []))
                    if n in cmd_paths: hits.add(cmd_paths[n])
                    continue
                blob = ' '.join(str(v) for v in inp.values()) if name in ('Read','Bash','Grep','Glob','Edit','Write') else ''
                if name == 'Read':
                    p = norm(str(inp.get('file_path','')), cwd)
                    if p in pathset: hits.add(p)
                    continue
                if name == 'Bash':
                    cmd = str(inp.get('command',''))
                    if not re.search(r'\b(cat|sed|head|tail|less|grep|rg|awk|bat|wc)\b', cmd): continue
                    for m in pat.finditer(cmd):
                        p = norm(m.group(1), cwd)
                        if p in pathset: hits.add(p)
        for h in hits:
            opened[h].add(sid)
            if recent: opened60[h].add(sid)
out = {"sessions": sessions, "sessions_60d": sessions60,
       "files": {p: {"sessions": len(opened.get(p, ())), "sessions_60d": len(opened60.get(p, ()))} for p in paths}}
os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
json.dump(out, open(args.out, 'w'), indent=1)
print("sessions", sessions, "recent", sessions60)
