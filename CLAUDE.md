# Survivor Fantasy League: start here

The project rules live in `AGENTS.md`, shared with the other agents we use (Antigravity and others). They apply to Claude in full:

@AGENTS.md

For Claude Code specifically:
- **Before planning anything, read `BACKLOG.md`.** Every piece of work has a backlog ID there first (AGENTS.md, section 5).
- **For every feature, bug fix or optimization, follow the workflow skill** at `.agents/skills/survivor-workflow/SKILL.md`, with its templates in `.agents/skills/survivor-workflow/resources/`. Claude Code doesn't load `.agents/skills` on its own, so read the skill in full before starting. It sets the testing rules: localhost only, the `dev_testing/` Firebase guard and DEV MODE banner, seeded test data with a reset, and a `walkthrough.md`.
- **A push to `main` is a release:** GitHub Pages serves `main`. Ask before pushing.
