# Survivor Fantasy League — Project Backlog

<!-- Links point at heading slugs (they work on GitHub and in the Claude Code document viewer; the <a id> anchors are kept for other viewers). If you rename a heading, update the links to it. -->

The one list of everything we want to add, fix or clean up on the site, with priorities, estimates and links to each item's docs. Same structure as the Spoilies and Readies backlogs. Ryan and Jackson both add to it; every item says who asked for it.

> **The site:** <https://jaxdunes.github.io/survivor-fantasy-league/?league=jackson-ryan-league&season=season-51>. GitHub Pages serves `main`, so a push to `main` is a release. The repo is public, and so is this file.

> **Planner:** a board view of this file (items by target season, open questions, a health check) is published as the Survivor League Planner on claude.ai; ask Ryan for access. It's built by `tools/planner/build_planner.py`, which also checks this file: run it with `--check` after any change.

> **How work gets done:** every item follows the workflow skill, [`.agents/skills/survivor-workflow/SKILL.md`](.agents/skills/survivor-workflow/SKILL.md), and the rules in [`AGENTS.md`](AGENTS.md). That means a PRD and implementation plan signed off before any code, testing only on localhost under `dev_testing/` (never live Firebase data), seeded test data with a reset, and a `walkthrough.md` at the end. This backlog says **what** to work on and **when**. The item's folder under `features/` or `bug_fixes/` holds **how**.

---

## Table of Contents
- [Key](#key)
- [1. Known Bugs](#1-known-bugs)
- [2. Optimizations & Cleanup](#2-optimizations--cleanup)
- [3. Future Features](#3-future-features)
- [4. Shipped Before the Backlog](#4-shipped-before-the-backlog)
- [How to Add an Item](#how-to-add-an-item)

---

## Key

**IDs:** `BUG-###`, `OPT-###` and `FEAT-###`, numbered in order and never reused. A dropped item stays in its table as **Closed**, with the reason.

**Priority:**
- **Critical:** wrong points or standings, or live data at risk. Fix before the next episode is scored.
- **High:** something the league uses every week is broken or missing.
- **Medium:** worth doing this season.
- **Low:** nice to have.

**Status:**
- **Idea:** logged, nothing decided yet.
- **Designing:** PRD and implementation plan being written or discussed (skill Phase 1).
- **Ready:** PRD and plan signed off (Design Closed); not started.
- **Building:** code in progress on a branch, tested on localhost (skill Phase 2).
- **Built:** done and checked on localhost under `dev_testing/`, and `walkthrough.md` written; not on `main` yet.
- **Live:** pushed to `main`, so it's on the site (with the date and commit).
- **Verified:** checked on the live site after the push.
- **Closed:** won't do, or replaced by another item (with the reason).

**Target** (when it should ship):
- **S51:** during the current season.
- **Off-season:** after the Season 51 finale, before the Season 52 draft. The safer time for scoring-rule and draft changes, which can move the standings mid-season.
- **S52:** next season.
- **Unplanned:** not scheduled yet.

**Estimated effort** (estimates; revise as the design firms up):
- **Build:** **S** ≈ a few hours · **M** ≈ 1–2 days · **L** ≈ 3–5 days · **XL** ≈ 1–2+ weeks. "—" = done, or nothing to build.
- **Testing** (always on localhost under `dev_testing/`, per the skill): **S** = a few checks with little or no seeded data · **M** = a full pass on desktop and a phone, with a seed script for the test state · **L** = several scenarios, each with its own seeded state (league stages, seasons, tribes), plus a reset · **XL** = needs real conditions over time (a live episode being scored, a draft, push notifications on several phones).

**Design:** **Closed** = PRD and plan signed off, ready to build · **Open** = decisions still open.

**Entry lines** (every entry has them in this order; see the template under [How to Add an Item](#how-to-add-an-item)):
- **Date Logged** and who asked for it (Ryan, Jackson, or Claude when it found the item).
- **Priority**, **Target**, and the **Design / Estimated effort** line ("**Design:** Open · **Estimated effort:** Build M · Testing M"). Change it together with the table row. Under it, **Build** and **Testing** say what makes each estimate that size.
- **Bugs only:** **Observed**, **Expected**, and **Cause:** **Known** (proven by a repro or logs) · **Likely** (the code points to it) · **Unknown**.
- **Area:** pages and files it touches.
- **Why:** the problem or the idea.
- **Remaining design:** for an Open-design item, what's still undecided; "- [ ]" lines are open questions. Removed when the design closes.
- **Docs:** the item's folder (`features/<name>/` or `bug_fixes/<name>/`) once planning starts.
- **Depends on:** other backlog IDs: **must ship first**, **easier after**, or **pair** (ship together).
- **As built:** once built: the date, the commit, what was checked, and what wasn't.

---

<a id="known-bugs"></a>
## 1. Known Bugs

Things that are wrong on the site. Sorted by priority.

| Bug ID | Title / Area | Priority | Status | Target | Est. build effort | Est. testing effort | Design | From |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |

_No open bugs logged yet._

---

<a id="optimizations"></a>
## 2. Optimizations & Cleanup

Speed, reliability, housekeeping and tooling. Sorted by priority.

| Opt ID | Title / Area | Priority | Status | Target | Est. build effort | Est. testing effort | Design | From |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| [**OPT-001**](#opt-001-remove-leftover-backup-and-test-files-the-site-still-serves) | Remove leftover backup and test files the site still serves · *repo root* | Low | Idea | Unplanned | S | S | Open | Claude |
| [**OPT-002**](#opt-002-one-file-name-for-implementation-plans) | One file name for implementation plans · *workflow docs* | Low | Idea | Unplanned | S | S | Open | Claude |

<a id="opt-001"></a>
### [OPT-001] Remove leftover backup and test files the site still serves
- **Date Logged:** 2026-11-27 (Claude, while setting up the backlog)
- **Priority:** Low
- **Target:** Unplanned
- **Design:** Open · **Estimated effort:** Build S · Testing S
  - **Build (S):** delete or move a few files; git keeps their history.
  - **Testing (S):** on localhost, every page and the installed app still load, and the service worker still installs (its cache list doesn't name any of these files).
- **Area:** `chat.html.bak`, `service-worker.js.bak`, `FINAL-FIX-ALL-PATHS.md`, `firebase-test.html`
- **Why:** GitHub Pages serves every file in the repo, so each of these is public at its own URL. `chat.html.bak` is an older copy of the chat page. `service-worker.js.bak` is an older service worker. `FINAL-FIX-ALL-PATHS.md` is notes on a path bug from when the site lived at `survivor-50-fantasy-league`. `firebase-test.html` is a "Survivor 50" Firebase connection test page. No page or script links to any of them.
- **Remaining design:**
  - [ ] Is `firebase-test.html` still useful for debugging, or can it go?
  - [ ] Delete `FINAL-FIX-ALL-PATHS.md`, or move it into `bug_fixes/` as history?
- **Docs:** none yet.
- **Depends on:** none.

[↑ Back to Optimizations Table](#2-optimizations--cleanup)

---

<a id="opt-002"></a>
### [OPT-002] One file name for implementation plans
- **Date Logged:** 2026-11-27 (Claude, while setting up the backlog)
- **Priority:** Low
- **Target:** Unplanned
- **Design:** Open · **Estimated effort:** Build S · Testing S
  - **Build (S):** one name in `AGENTS.md`, the workflow skill and its plan template; optionally rename the existing files with `git mv`.
  - **Testing (S):** links in PRDs and walkthroughs still resolve.
- **Area:** `AGENTS.md`, `.agents/skills/survivor-workflow/SKILL.md`, `.agents/skills/survivor-workflow/resources/implementation_plan_template.md`, `features/`, `bug_fixes/`
- **Why:** `AGENTS.md` and the plan template say `implementationplan.md`, but the skill says `implementation_plan.md`. The folders use both (13 `implementation_plan.md`, 9 `implementationplan.md`), and the oldest ones use prefixed names such as `draft_implementation_plan.md`. One name makes every plan easy to find and link from here.
- **Remaining design:**
  - [ ] Which name: `implementation_plan.md` (most folders, the skill) or `implementationplan.md` (`AGENTS.md`, the newest folders)?
  - [ ] Rename the existing files, or use the one name only from now on?
- **Docs:** none yet.
- **Depends on:** none.

[↑ Back to Optimizations Table](#2-optimizations--cleanup)

---

<a id="future-features"></a>
## 3. Future Features

New things for the site. Sorted by group, then priority.

**Groups:** *Scoring* · *Leagues* · *Accounts* · *Episodes* · *Leaderboard & graphs* · *Draft* · *Tribes* · *Notifications* · *Chat* · *Mobile & install* · *Seasons & setup* · *Look* · *Tooling*. Put the group after the title in the table ("Title · *Scoring group*").

| Feature ID | Title / Area | Priority | Status | Target | Est. build effort | Est. testing effort | Design | From |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| [**FEAT-001**](#feat-001-points-re-tooling-for-season-52) | Points re-tooling for Season 52 · *Scoring group* | High | Idea | Off-season | M | M | Open | Ryan |
| [**FEAT-002**](#feat-002-create-new-league-set-up-a-league-from-the-site) | Create New League: set up a league from the site · *Leagues group* | High | Designing | Off-season | L | L | Open | Ryan |
| [**FEAT-005**](#feat-005-teams-that-change-between-seasons-and-people-joining-and-leaving) | Teams that change between seasons, and people joining and leaving · *Leagues group* | Medium | Idea | Off-season | L | L | Open | Ryan |
| [**FEAT-003**](#feat-003-accounts-locked-down-scoring-and-commissioners) | Accounts, locked-down scoring and commissioners · *Accounts group* | Low | Idea | Unplanned | L | L | Open | Ryan |
| [**FEAT-004**](#feat-004-re-think-the-draft-board-now-that-the-draft-is-online) | Re-think the Draft Board now that the draft is online · *Draft group* | Medium | Idea | Off-season | L | M | Open | Ryan |

<a id="feat-001"></a>
### [FEAT-001] Points re-tooling for Season 52
- **Date Logged:** 2026-11-27 (Ryan)
- **Priority:** High
- **Target:** Off-season (Ryan). New rules start with Season 52, so Season 51's standings don't move mid-season.
- **Design:** Open · **Estimated effort:** Build M · Testing M
  - **Build (M):** scoring is set per season, so changed values and new categories go in a new `seasons/season-52.json`. New kinds of points (counted per vote or per confessional, say) may also need `js/scoring-engine.js` and the Add Points screen changed. Only S if it ends up being new point values.
  - **Testing (M):** a seeded `dev_testing/` league with scored episodes under the new rules: leaderboard, episode breakdown and graphs on desktop and a phone. Season 50 and 51 totals must not change.
- **Area:** `seasons/season-52.json` (new, starting from `seasons/season-51.json`), `js/scoring-engine.js`, the Add Points screen in `index.html`
- **Why:** Ryan: competitions and immunity are a heavy source of points, so the game can come down to drafting the best challenge competitor. Challenges should stay a big part of the game, but are they too big? And should anything from recent seasons become a new source of points?
  - Season 51 uses the same 47 categories as Season 50; the only change is "Gets votes and survives", from 0.5 to 1 point per vote.
  - Challenge points today: solo immunity 25, tribe immunity 15 (second place 10), solo reward 15, tribe reward 10 (second place 5), chosen to go on reward 3, and 20 at the end of the season for the most individual immunities.
  - For scale: four solo immunity wins plus that bonus is 120 points, more than winning the season (Sole Survivor 75). Being voted out costs 25.
- **Remaining design:** everything; nothing is decided yet.
  - [ ] Measure it first: how much of each team's Season 50 total came from challenges? That needs a look at live scores, which the testing rules forbid, so Ryan exports them or OKs a read-only look.
  - [ ] Are challenge points too big? Options include lower immunity values, a cap on how many immunity wins score, or dropping the end-of-season "most immunities" bonus.
  - [ ] Which new sources of points? Candidates: going on a journey, voting with the majority, confessional counts, surviving Tribal Council. Today's categories already cover idols, advantages, Shot in the Dark and fire-making.
  - [ ] An older, different set of point values sits in `js/scoring-engine.js` (`DEFAULT_SCORING_RULES`) and `seasons/season-51.json` (`defaultScoringRules`): solo immunity 15, surviving Tribal 2, 1 per confessional. Nothing on the site appears to use it. Delete it, or use it as a starting point?
  - [ ] The season files file immunity, reward and the merge under the group "First to Drop". Give challenges their own group name while we're in there?
- **Docs:** none yet.
- **Depends on:** none.

[↑ Back to Features Table](#3-future-features)

---

<a id="feat-002"></a>
### [FEAT-002] Create New League: set up a league from the site
- **Date Logged:** 2026-11-27 (Ryan)
- **Priority:** High
- **Target:** Off-season (Claude's pick, so new people can join before the Season 52 draft; Ryan didn't name a target).
- **Design:** Open · **Estimated effort:** Build L · Testing L
  - **Build (L):** leagues are written into the code today, so making one from the site means moving league settings into Firebase (under `leagues/<id>/`) and reading them in `js/config.js`. Then comes a create form, and the side menu and the Add Points league picker read the new list.
  - **Testing (L):** on localhost, create a second league under `dev_testing/`, then check the side menu, its draft, Add Points into both leagues at once, and each league's leaderboard and chat. The existing league must come through unchanged.
- **Area:** `js/config.js` (`AVAILABLE_LEAGUES`), `index.html` (side menu, Add Points), `draft.html`, `chat.html`, `admin-setup.html`, Firebase `leagues/`
- **Why:** Ryan: make it easy to start a new league and get new people into the game. A new league should show up in the side menu and in the scoring menu, so we can score it along with ours.
  - Today a league is a block of code in `js/config.js` (`AVAILABLE_LEAGUES`: name, teams and their colors, seasons), so adding one means editing code and pushing to `main`. `index.html` and `draft.html` each carry a fallback copy of the Jackson / Ryan League.
  - The Add Points screen already scores several leagues at once. Its league picker defaults to every league in that list, and it writes each league's points under `leagues/<id>/seasons/<season>/`. So a new league in the list gets scored with ours.
  - Member accounts are made in `admin-setup.html` ("Create New User Account").
- **Decided:**
  - A new league subscribes to Ryan's scoring by default, as every league is today (Ryan, 2026-11-27). Opting out comes much later, with commissioners (FEAT-003).
  - Leagues can be created only at the start of a season, for now: before its first scored episode (Ryan, 2026-12-10). So nothing needs copying into a new league.
  - The two existing leagues stay in `js/config.js` for now, but every league works the same, with no special exceptions (Ryan, 2026-12-10). The PRD lists the spots in the code that name the Jackson / Ryan League and how each goes.
- **Remaining design:** (details in the PRD, section 7)
  - [ ] D1: accounts for admins only, or for everyone? Ryan and Jackson decide together (FEAT-003).
  - [ ] D3: build edit (rename, change teams before the draft) and archive now, or create-only first?
  - [ ] D4: design the season-setup step (a season's teams) once, together with FEAT-005, or build create-only teams now and redo them in FEAT-005?
  - [ ] Ryan shares the current Firebase rules before building.
- **Docs:** `features/create_new_league/` (PRD and implementation plan drafted 2026-12-10, awaiting Ryan's review).
- **Depends on:** FEAT-005 (pair: both move league setup out of `js/config.js` into Firebase).

[↑ Back to Features Table](#3-future-features)

---

<a id="feat-003"></a>
### [FEAT-003] Accounts, locked-down scoring and commissioners
- **Date Logged:** 2026-11-27 (Ryan: "more just a future question than anything else")
- **Priority:** Low
- **Target:** Unplanned
- **Design:** Open · **Estimated effort:** Build L · Testing L
  - **Build (L):** a guess until the scope is known. Locking scoring to signed-in scorers alone is about M: Firebase database rules, plus hiding Add Points from everyone else. Per-league commissioners and sign-in to view are what make it L.
  - **Testing (L):** each kind of person (visitor, member, scorer, commissioner) in two leagues on localhost under `dev_testing/`. Someone who isn't allowed to score must be refused by Firebase itself, not only by a hidden button.
- **Area:** `index.html` (Add Points), `chat.html` and `notifications.html` (sign-in today), `admin-setup.html`, Firebase Authentication and database rules
- **Why:** Ryan: this runs among friends for now, and it's not clear everyone should need an account just to view their own league yet. As the game opens up, scoring should be locked down. If self-run leagues come later (FEAT-002), a commissioner setting could let each league do its own scoring. Today Ryan does the scoring and applies it to every league at once.
  - Today, viewing a league needs no account. Chat and notifications use email sign-in (`chat.html` can also create an account), and `admin-setup.html` makes accounts for league members.
  - In the code, the Add Points button shows for anyone viewing an active season, with no sign-in or admin check before points are written. The Firebase database rules may still block strangers, but they live in the Firebase console, not in this repo. Check them before the site is shared more widely.
- **Decided (Ryan, 2026-11-27):** leagues **subscribe** to Ryan's scoring, and that's the default. As today, when Ryan scores an episode it applies to every subscribed league. Much later, if leagues have commissioners, a commissioner can unsubscribe their league and score it themselves.
  - Today's Add Points league picker already starts with every league selected. Subscription would turn that into a setting each league keeps.
- **Remaining design:**
  - [ ] Accounts for admins only, or for everyone? Ryan and Jackson decide together. Create New League (FEAT-002, decision D1) needs at least admin accounts.
  - [ ] Viewing: open to anyone with the link, as today, or sign-in per league?
  - [ ] Who can score: only Ryan (and Jackson?), enforced by Firebase rules rather than only by hiding the button?
  - [ ] (Later, with commissioners) When a league unsubscribes, does it keep the points already scored and score from then on? Can it subscribe again?
- **Docs:** none yet.
- **Depends on:** FEAT-002 (easier after: commissioners only matter once leagues can run themselves).

[↑ Back to Features Table](#3-future-features)

---

<a id="feat-004"></a>
### [FEAT-004] Re-think the Draft Board now that the draft is online
- **Date Logged:** 2026-11-27 (Ryan)
- **Priority:** Medium
- **Target:** Off-season (Ryan)
- **Design:** Open · **Estimated effort:** Build L · Testing M
  - **Build (L):** a re-arrangement of `draft.html` (about 235 KB, the site's second-biggest page) and the side menu. It's mostly moving and removing, but across a big page.
  - **Testing (M):** on localhost under `dev_testing/`, the draft in each state (Closed, Open, Finalized) and every page the side menu reaches, on desktop and a phone.
- **Area:** `draft.html`, the side menu in `index.html`, `features/draft_system_upgrade/`
- **Why:** Ryan: the Draft Board started as a way to run the draft offline. Now that there's an online draft, much of the board's design is redundant. Ryan has made some changes, but the page isn't coherent yet. Revisit how the site is arranged in the off-season.
  - Today `draft.html` (titled "Draft Board") holds both the original board and the online draft from `features/draft_system_upgrade/`. The online draft has a live order and turn tracker with a pick timer, synced through Firebase, and moves from Closed to Open to Finalized.
- **Remaining design:**
  - [ ] Walk through the page together first: which of Ryan's recent changes stay?
  - [ ] What is the Draft Board page for once the draft is done: rosters, players, tribes? Or does what's left move into the leaderboard?
  - [ ] Does the online draft get its own page, used once a season, apart from the everyday pages?
  - [ ] Is anything from the offline board still needed, say as a fallback if the online draft fails on draft night?
  - [ ] What should the side menu list, and in what order?
  - [ ] Do this together with Create New League (FEAT-002)? Both change the side menu, and every new league runs a draft.
- **Docs:** none yet.
- **Depends on:** none.

[↑ Back to Features Table](#3-future-features)

---

<a id="feat-005"></a>
### [FEAT-005] Teams that change between seasons, and people joining and leaving
- **Date Logged:** 2026-11-27 (Ryan)
- **Priority:** Medium
- **Target:** Off-season (Claude's pick: teams are re-formed before each draft; Ryan didn't name a target).
- **Design:** Open · **Estimated effort:** Build L · Testing L
  - **Build (L):** a change to how leagues store people and teams, read by `js/config.js`, `draft.html` and the leaderboard. Existing seasons only gain a list of members per team; team IDs and scores stay as they are.
  - **Testing (L):** on localhost under `dev_testing/`, two seeded seasons where teams merge and split, someone new joins and someone leaves. Check the draft order, the draft itself and both seasons' leaderboards, which must come out unchanged.
- **Area:** `js/config.js` (`AVAILABLE_LEAGUES` teams and seasons), `draft.html` (`calculatePreviousSeasonOrder`, team size), the leaderboard in `index.html`, Firebase `leagues/`
- **Why:** Ryan: the number of castaways changes every season, so teams get combined or broken up to divide evenly. Some draft features depend on tracking teams between seasons, which doesn't really work; we just manage it by hand. People also join and leave leagues often, and that needs to be more robust.
  - Teams are re-made each season in `js/config.js` and named after their people. Season 50 had 6 teams for 24 castaways (`jackson-ray`, `ryan-jordan`, …); Season 51 has 7 for 21 (`jackson`, `ray`, `maura-will`, …). Ashlynn moved from this league to the Jordan / Denver League, and Ryan is in both.
  - The "Based on Previous Season (Reverse Standings)" draft order (`calculatePreviousSeasonOrder` in `draft.html`) looks teams up by ID in a table of Season 50 points and immunities typed into the code, not the saved standings. A team that split or merged has a new ID, so it counts as a new manager and is shuffled to the end.
  - The draft caps every team at 4 castaways in the code; Season 51's 21 castaways over 7 teams is 3 each.
- **Proposed (Claude, 2026-11-27):** keep people and teams apart.
  - **People** are lasting league members, each with a join date and, when they leave, a leave date. Leaving never deletes anything, so past seasons stay intact.
  - **Teams** belong to one season and list their members: one person, or two or more for a combined team. They're formed fresh each season from the people still in the league.
  - **Draft order comes from people:** a team's spot comes from where its members finished last season. New people go after returning teams, shuffled as today.
  - **When a season ends,** save its final standings (team, members, points, rank, immunities), and have the draft read those instead of a table in the code.
  - **A season setup step** takes the castaway count and suggests team counts that divide evenly (21 → 7 teams of 3; 24 → 6 of 4, 8 of 3 or 12 of 2). Roster size follows from that, replacing the fixed 4.
- **Remaining design:**
  - [ ] Draft spot for a combined team: from its best-placed member, its members' average, or its worst?
  - [ ] Uneven numbers: always choose a team count that divides evenly, or let leftover castaways sit in the backfill pool the draft already uses?
  - [ ] Someone leaves mid-season: does their team carry on with whoever is left, or freeze with the points it has?
  - [ ] One person in two leagues (Ryan is in both): one identity across leagues, or one per league? Ties into accounts (FEAT-003).
  - [ ] Are the Season 50 numbers typed into `draft.html` the real final standings? Checking needs a look at live scores.
- **Docs:** none yet.
- **Depends on:** FEAT-002 (pair: both move league setup out of `js/config.js` into Firebase).

[↑ Back to Features Table](#3-future-features)

---

<a id="shipped"></a>
## 4. Shipped Before the Backlog

Work done before this backlog existed (2026-09-23 to 2026-10-15), from the `features/` and `bug_fixes/` folders. These items have no IDs; new work starts at `BUG-001`, `OPT-001` and `FEAT-001`. Dates are when each folder was first committed.

| Date | Kind | What | Docs |
| :--- | :--- | :--- | :--- |
| 2026-09-23 | Feature | Draft system upgrade | [`features/draft_system_upgrade/`](features/draft_system_upgrade/) |
| 2026-09-23 | Fix | Player photos flashing on mobile | [`bug_fixes/mobile_photo_flashing/`](bug_fixes/mobile_photo_flashing/) |
| 2026-09-23 | Fix | Tribal Council theme for the add-points screen | [`bug_fixes/points_screen_tribal_theme/`](bug_fixes/points_screen_tribal_theme/) |
| 2026-09-24 | Feature | Episode memory and the "Episodes scored" tracker | [`features/episode_scoring_tracker/`](features/episode_scoring_tracker/) |
| 2026-09-25 | Feature | Season 51 starting tribes and tribe sorting | [`features/season_51_starting_tribes/`](features/season_51_starting_tribes/) |
| 2026-09-26 | Feature | "Episode scored" push notifications | [`features/episode_scored_notifications/`](features/episode_scored_notifications/) |
| 2026-09-26 | Feature | Install-the-app guide and shareable link | [`features/mobile_app_install_instructions/`](features/mobile_app_install_instructions/) |
| 2026-09-26 | Fix | Backfilled player points scoped to the right episode | [`bug_fixes/backfilled_player_points_scoping/`](bug_fixes/backfilled_player_points_scoping/) |
| 2026-09-26 | Fix | Local dev guard: Firebase isolated under `dev_testing/` | [`bug_fixes/dev_environment_database_guard/`](bug_fixes/dev_environment_database_guard/) |
| 2026-09-26 | Fix | Same-episode scoring and the elimination category | [`bug_fixes/same_episode_eliminated_scoring/`](bug_fixes/same_episode_eliminated_scoring/) |
| 2026-09-30 | Fix | Push notification error when adding points | [`bug_fixes/push_notification_add_points_error/`](bug_fixes/push_notification_add_points_error/) |
| 2026-10-08 | Feature | Leaderboard graphs and parchment roster cards | [`features/leaderboard_visualizations/`](features/leaderboard_visualizations/) |
| 2026-10-08 | Feature | Tribe swap, merge and custom tribes | [`features/tribe_swap_and_merge/`](features/tribe_swap_and_merge/) |
| 2026-10-08 | Fix | Episode breakdown and roster contribution tweaks (mobile) | [`bug_fixes/mobile_episode_breakdown_and_roster_tweaks/`](bug_fixes/mobile_episode_breakdown_and_roster_tweaks/) |
| 2026-10-08 | Fix | Graph rendering and touch on mobile | [`bug_fixes/mobile_graph_rendering_and_interaction/`](bug_fixes/mobile_graph_rendering_and_interaction/) |
| 2026-10-12 | Feature | Episode catch-up, live scoring in progress and the site-wide spoiler filter | [`features/episode_catchup_spoiler_filter/`](features/episode_catchup_spoiler_filter/) |
| 2026-10-12 | Feature | Episode and player event breakdown, rebuilt | [`features/episode_player_event_breakdown/`](features/episode_player_event_breakdown/) |
| 2026-10-12 | Fix | Sticky team selection and taps on the mobile graph | [`bug_fixes/mobile_graph_sticky_team_selection/`](bug_fixes/mobile_graph_sticky_team_selection/) |
| 2026-10-12 | Fix | White bars and the status bar on mobile | [`bug_fixes/mobile_white_bars_and_status_bar_fix/`](bug_fixes/mobile_white_bars_and_status_bar_fix/) |
| 2026-10-14 | Fix | Episode breakdown UI and backfill scoring | [`bug_fixes/episode_breakdown_and_backfill_fixes/`](bug_fixes/episode_breakdown_and_backfill_fixes/) |
| 2026-10-14 | Fix | Custom tribe colors and the bulk edit order | [`bug_fixes/tribe_color_selection_and_bulk_edit_reorder/`](bug_fixes/tribe_color_selection_and_bulk_edit_reorder/) |
| 2026-10-15 | Feature | Bulk tribe visualizer redesign | [`features/bulk_tribe_visualizer_redesign/`](features/bulk_tribe_visualizer_redesign/) |
| 2026-10-15 | Feature | Delete a tribe from the Edit Tribe menu | [`features/delete_tribe_from_edit_menu/`](features/delete_tribe_from_edit_menu/) |
| 2026-10-15 | Feature | Season-aware scoring and "Gets votes and survives" | [`features/gets_votes_and_survives_scoring/`](features/gets_votes_and_survives_scoring/) |
| 2026-10-15 | Fix | Edit castaway event notes in an open team card | [`bug_fixes/castaway_event_notes/`](bug_fixes/castaway_event_notes/) |
| 2026-10-15 | Fix | Draft card elimination badge and UI polish | [`bug_fixes/draft_card_and_ui_fixes/`](bug_fixes/draft_card_and_ui_fixes/) |
| 2026-10-15 | Fix | Zoom toggle on the mobile graph | [`bug_fixes/mobile_graph_view_toggle/`](bug_fixes/mobile_graph_view_toggle/) |
| 2026-10-15 | Fix | Season 50 name ("In the Hands of the Fans") | [`bug_fixes/season_50_name_correction/`](bug_fixes/season_50_name_correction/) |
| 2026-10-15 | Fix | Website load time | [`bug_fixes/website_load_time_optimization/`](bug_fixes/website_load_time_optimization/) |

---

## How to Add an Item

**With an agent** (Claude, Antigravity or another): say "log a feature: …" (or a bug, or an optimization). It takes the next free ID in that series and adds the table row and the entry. Logging an item never starts the work; the workflow skill's sign-off gate still applies.

**By hand:**
1. Take the next free ID in the series (`BUG-`, `OPT-` or `FEAT-`).
2. Add a row to that section's table, in priority order. The link is the entry heading's GitHub slug: lowercase, punctuation dropped, spaces turned into hyphens (`### [FEAT-001] Show a "points this week" chip` → `#feat-001-show-a-points-this-week-chip`).
3. Add the entry under the table with the template below. Leave out lines that don't apply yet.

```markdown
<a id="feat-000"></a>
### [FEAT-000] Short title in plain words
- **Date Logged:** YYYY-MM-DD (Ryan / Jackson / Claude)
- **Priority:** Critical / High / Medium / Low
- **Target:** S51 / Off-season / S52 / Unplanned
- **Design:** Open · **Estimated effort:** Build M · Testing M
  - **Build (M):** what makes it that size.
  - **Testing (M):** what testing it on localhost under `dev_testing/` takes (seeded state, desktop and phone).
- **Observed:** (bugs only) what happens.
- **Expected:** (bugs only) what should happen.
- **Cause:** (bugs only) Known / Likely / Unknown · what we know.
- **Area:** pages and files, e.g. `index.html`, `js/scoring-engine.js`, `seasons/season-51.json`
- **Why:** the problem or the idea.
- **Remaining design:**
  - [ ] an open question
- **Docs:** `features/<name>/` once planning starts.
- **Depends on:** FEAT-000 (must ship first / easier after / pair), or none.
- **As built:** YYYY-MM-DD, commit `abc1234`: what shipped, what was checked, what wasn't.

[↑ Back to Features Table](#3-future-features)

---
```

When an item moves on, change its table row **and** its entry together, as [`AGENTS.md`](AGENTS.md) section 5 says.
