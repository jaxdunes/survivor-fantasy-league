# Survivor Fantasy League: start here

The project rules live in `AGENTS.md`, shared with the other agents we use (Antigravity and others). They apply to Claude in full:

@AGENTS.md

For Claude Code specifically:
- **Before planning anything, read `BACKLOG.md`.** Every piece of work has a backlog ID there first (AGENTS.md, section 5).
- **For every feature, bug fix or optimization, follow the workflow skill** at `.agents/skills/survivor-workflow/SKILL.md`, with its templates in `.agents/skills/survivor-workflow/resources/`. Claude Code doesn't load `.agents/skills` on its own, so read the skill in full before starting. It sets the testing rules: localhost only, the `dev_testing/` Firebase guard and DEV MODE banner, seeded test data with a reset, and a `walkthrough.md`.
- **A push to `main` is a release:** GitHub Pages serves `main`. Ask before pushing.

## Planner

Ryan plans in the **Survivor League Planner**, a claude.ai artifact: https://claude.ai/artifact/5wjN8PHfhBioQ8p9MzdLwG (private to Ryan; he shares it from its Share menu). It is a snapshot of `BACKLOG.md`, so keep it current:
- **After any change to `BACKLOG.md`** (and after committing it, so the page names the right commit): run `python3 tools/planner/build_planner.py`, fix anything its health check reports, then publish `tools/planner/planner.html` to the artifact URL above (read the artifact first in a new conversation, then publish with that `url`).
- **The page's design** lives in `tools/planner/template.html`; the parsing and health checks in `tools/planner/build_planner.py` (standard-library Python). `planner.html` is generated and not committed.
- **GitHub links** point at the current branch if it's on GitHub, else `main`; `--branch main` forces it.
- If the backlog's format changes (a new column, status or entry line), update the script's lists and checks in the same change.
