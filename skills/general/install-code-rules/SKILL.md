---
name: install-code-rules
description: "Study a repository and write the few path-scoped code rules its agents need, based on its stack and real mistakes. Use to install, create, update or review agent code rules in any language."
---

# Install code rules

Write rules for this repository. Do not copy a fixed text. A good result is a few short rules, each loaded only when an agent works on the files it covers.

Every rule must pass three tests:

1. **Evidence:** the code, its history, or its docs show that the risk exists here.
2. **Not covered:** no lint, type check, test, or existing rule already prevents it.
3. **Scoped:** its `paths:` cover the files where the mistake is made, and little else.

If nothing passes, write nothing and say so.

## Authority

A request to install authorizes rule files and the lines that connect them in the named repository. It does not authorize product code changes, new dependencies, a push to the default branch, or a merge. Follow the repository's delivery rules. Keep uncommitted work of others intact.

## 1. Scan

Run the script from this skill's directory. It only reads.

```sh
python3 -I <skill-dir>/scripts/repo_rules.py scan <repo>
```

It lists languages, directories with their share of the code, manifests, existing checks, and existing agent instructions.

## 2. Understand the repository

1. Read `CLAUDE.md`, `AGENTS.md`, the existing rules, and the decision docs they link.
2. Read the manifests and the lint, type, and CI config. List what they already enforce.
3. Read `enabledPlugins` in `.claude/settings.json`. A plugin can already ship rules for the stack. Do not repeat them. Write only what is specific to this project.
4. For each main area, read two or three representative files and their tests. Note the local owner of each shared job: money, dates, data access, permissions, errors, UI components, copy.
5. Look for repeated mistakes in recent fixes: `git log --oneline -i --grep=fix -40`, then open the relevant diffs. Use merged PR reviews if you have access.
6. Compare sibling files. A convention that most follow and a few break is a candidate. One file alone is not a convention.

## 3. Choose the rules

Use this list as questions, not as content. Read the matching sections of [the criteria](references/criteria.md) and translate them to this stack. Skip what does not exist here.

| Question | Look at |
|---|---|
| Which decisions are copied in more than one place? | Plans, statuses, limits, formulas |
| Where does logic leak into the wrong layer? | Screens, controllers, resolvers, jobs |
| Which client input reaches data without a permission check? | Handlers, queries |
| How do money and dates go wrong? | Formatting, currency, time zone, periods |
| What breaks on a retry, a double tap, or two users at once? | Writes, jobs, webhooks, optimistic updates |
| What happens when a provider or the network fails? | Clients, timeouts, error states |
| What must old and new versions both read? | Stored data, public APIs, app releases |
| Which failures are hidden? | Empty catches, silent defaults |
| Which work repeats per item or per render? | Queries, effects, lists |
| Which shared UI, accessibility, or localization contract is bypassed? | Components, copy |
| Which tests pass without proving anything? | Mocks, snapshots, sleeps |

For each candidate record the evidence (files or commits), the owner, and what already covers it. If a lint or test can enforce it cheaply, recommend that check instead of a rule. Do not add the check unless asked.

Start with at most eight rules. Put money, permissions, and data loss first.

## 4. Find the paths

Do this for each rule, after you know what it says.

1. List the files where someone could make the mistake. Search for the risky operation, not only for the owner. Example: a rule on cache writes covers the hooks that write to the cache, not just the folder that owns the helpers.
2. Take the smallest globs that cover those files and the new files that will sit beside them.
3. Add the matching tests only if the rule changes how they are written.
4. Split a rule when two parts need different paths.

Limits:

- Never write a rule without `paths:`. It would load in every session.
- Do not use `**/*`, `src/**`, or `lib/**` when the files are in a few folders.
- If a rule seems to need every file, it is too general. Make it specific, or drop it.
- Write `*` for a folder with special characters, such as `(tabs)` or `[id]`.
- A scoped rule loads when the agent reads a matching file. Choose paths that people read before they make the change.

## 5. Write

Use the folder and format the repository already has. The default is `.claude/rules/<topic>.md`, one topic per file:

```markdown
---
paths:
  - "<narrowest glob>"
---

# <The rule as a statement>

<What to do, in one or two sentences.>

Why: <the failure it prevents here, with a commit or file when you have one>.

- <Specific instruction with the real local owner.>
- <The exception, if there is one.>

Reference: `<a real file that does it right>`.
```

- Name only owners, files, and commands that exist. Do not carry over a name from another project.
- Keep each file under about 40 lines. Do not repeat general language advice an agent already knows.
- If an existing rule covers the topic, improve that file instead of adding another.
- Match the language and style of the existing instructions.

## 6. Connect

- Claude Code loads `.claude/rules/` by path. If `CLAUDE.md` has a list of rules, add the new files.
- Cursor uses `.cursor/rules/*.mdc` with `globs:` and `alwaysApply: false`. Write that format only if the repository uses Cursor.
- Codex does not load these folders by path. If the repository uses it, `AGENTS.md` needs one line: read each rule whose `paths:` match the files you change.
- Do not paste rules into `CLAUDE.md` or `AGENTS.md`. Those load in every session.

## 7. Check

```sh
python3 -I <skill-dir>/scripts/repo_rules.py check <repo> <each new or changed rule>
python3 -I <skill-dir>/scripts/repo_rules.py match <repo> <a file in scope> <a file out of scope>
```

- `check` fails on missing paths, a dead glob, a broken file reference, or a rule that covers more than 35% of the code. Fix the rule first. In a very small repository, raise `--max-share` and say why.
- A note about a name that was not found is a lead: confirm the name or remove it.
- `match` shows which rules load for a file. Test one file inside and one outside each scope. If a typical file loads many rules, merge or narrow them.
- Run the repository's own checks for docs.
- Read `git diff`. Only rule files and their connection lines may change.

## 8. Report

Deliver as the repository requires, and show:

| Rule | Evidence | Paths | Share of the code |
|---|---|---|---|

Also list the candidates you dropped and why, and the rules a lint or test should own. Say that the effect on generated code is not measured, unless you measured it.

## Update an existing set

1. Run `check` on the current rules, then repeat steps 2 to 4 for what changed since they were written.
2. Keep edits made by people. Fix dead globs and missing references.
3. Narrow a rule that is too broad before you add a new one.
4. Propose the removal of a rule that lost its evidence or that a check now owns. Remove it only with the user's approval.
