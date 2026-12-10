# Product Requirements Document (PRD): Create New League

**Version**: 0.2 (Draft, after Ryan's first review on 2026-12-10)  
**Backlog ID**: `FEAT-002` (see `BACKLOG.md`)  
**Status**: Draft (Awaiting User Review: D1, D3 and D4 still open)  
**Location**: `features/create_new_league/prd.md`  
**Target Files**: `js/config.js`, `index.html`, `draft.html`, `service-worker.js`  
**Git Branch**: `feat/create-new-league`  

---

## 1. Executive Summary & Problem Statement

- **Problem**: Leagues are written into the code. Both leagues live in `AVAILABLE_LEAGUES` in `js/config.js`, and adding the Jordan / Denver League took a code change and a push to `main` (commit `229c50c`, 2026-09-22). Getting new people into the game means someone edits code.
- **Solution / Goal**: Ryan or Jackson creates a league from the side menu by giving it a name, a season and its teams. The league shows up in the side menu on every page. It is subscribed to Ryan's scoring, so the next episode he scores lands in it, and it comes with a link to send to the new people. League settings live in Firebase, so creating a league needs no code change and no push.
- **What success looks like**: before a season starts, Ryan creates a league on his phone in a couple of minutes and sends the link. The new people open it and see their league, they run their draft, and Ryan's scoring covers them from the first episode with no extra steps. A created league works exactly like the leagues that exist today.

---

## 2. Safety & Data Isolation Directive

> [!IMPORTANT]
> **Live Production Data Protection**: All development, automated checks, and manual verification MUST run in an isolated test environment using the `dev_testing/` Firebase namespace under `localhost`. Live production Firebase nodes (`leagues/`, `seasons/`, and the new `leagueDirectory/` and `admins/`) must remain strictly untouched.

- **Dev/Test Environment Guard**: every Firebase Realtime Database read and write on `localhost` goes under `dev_testing/` (managed by `wrapDatabaseInstance` in `js/config.js`). The new nodes (`leagueDirectory/`, `admins/`) go through the same wrapper, so on localhost they live at `dev_testing/leagueDirectory/` and `dev_testing/admins/`.
- **Production Guard Banner**: `🧪 DEV MODE | Firebase Path: dev_testing/` must be visible during local testing.
- **Firebase Authentication is not namespaced**: sign-in accounts are shared between localhost and the live site. Testing uses Ryan's existing account and creates no new accounts.
- **Data Segregation**: test data stays within `dev_testing/` and is never merged into live nodes.

---

## 3. How Leagues Work Today

| Piece | Today |
| :--- | :--- |
| The list of leagues | `AVAILABLE_LEAGUES` in `js/config.js`: the Jackson / Ryan League and the Jordan / Denver League, each with its teams and seasons. `index.html` and `draft.html` each carry a fallback copy of the Jackson / Ryan League. |
| Which league a page shows | `getActiveLeagueId()` checks `?league=`, then the last league used (localStorage), then falls back to the Jackson / Ryan League. Pages decide this before they render, so an unknown league ID silently shows the Jackson / Ryan League. |
| Side menu | "Leagues & Seasons" in `index.html` and `draft.html` lists every league in that list with its seasons. Chat has no side menu. |
| A league's season data | `leagues/<league>/seasons/<season>/`: `teams` (which team each castaway is on), `scores`, `scoredEpisodes`, `eliminationOrder`, `winner`, `draftState`. Chat is `leagues/<league>/chat/episode-<n>`. |
| Castaways and point values | One file per season (`seasons/season-51.json`), shared by every league. |
| Scoring | Add Points writes each selected league's copy of the scores. Its league picker starts with every league selected, which is the "subscribed to Ryan's scoring" behaviour FEAT-003 records. |
| Team colors | Tailwind class sets (`from-amber-500 to-orange-600`, …). The site's CSS is precompiled (`css/tailwind.min.css`), so only class sets already in it render. All 11 sets used today are in it. |
| Accounts | Viewing a league needs no account. Chat sign-up stores one `teamId` per account and no league. `index.html` and `chat.html` load Firebase Auth; `draft.html` doesn't. Nothing on the site checks for an admin. |
| Draft | One per league per season (`draftState`). "Based on Previous Season" only works for leagues with history; others get a random order. Teams are capped at 4 castaways in the code. |
| Offline cache | The service worker caches `js/config.js` (cache `survivor-51-v12`), so changing it needs a cache bump. |

---

## 4. Scope

**In scope**
- Create a league (name, season, teams), only before that season starts, for now (D2).
- Created leagues in the side menu on `index.html` and `draft.html`, and reachable from a shared link.
- New leagues subscribed to Ryan's scoring.
- Every league works the same, with no league-specific exceptions (D5, R11). The two existing leagues stay defined in `js/config.js` for now.
- Edit and archive, if D3 says so.
- Only admins can create a league. Whose accounts, and whether everyone else needs one too, waits on D1.

**Out of scope** (and where it goes)
- People as lasting league members, teams that change between seasons, people joining and leaving: **FEAT-005**.
- Sign-in to view, locking down who can score, commissioners, unsubscribing: **FEAT-003**.
- Moving the two existing leagues out of `js/config.js`: later, most likely with FEAT-005.
- Starting a league in a season that has no `seasons/season-NN.json` yet: adding a season is its own work.
- Team colors beyond the 11 existing sets.
- Chat accounts: unchanged. Known limit: an account has one team and no league, so the same person in two leagues shares one chat identity.

---

## 5. Functional Requirements

- **R1. League directory**: created leagues are stored in a new, small Firebase node, `leagueDirectory/<leagueId>`. It's separate from `leagues/` because reading `leagues/` would download every league's scores and chat. The two existing leagues stay in code. Directory leagues are merged into `AVAILABLE_LEAGUES` in the same shape, so every page sees one list and reads a created league exactly like a built-in one.
- **R2. Loading**: each page shows directory leagues from a cache on the device immediately, then refreshes the directory from Firebase. If a page is opened with `?league=` naming a league the device hasn't seen yet (someone opening their invite link for the first time), it waits for the directory and then shows that league. It must not fall back to the Jackson / Ryan League.
- **R3. Entry point**: a "+ Create league" button at the bottom of the "Leagues & Seasons" list in `index.html`'s side menu, shown only to admins.
- **R4. Create form**: one sheet, four steps, usable on a phone.
  1. **Name**: 2–40 characters. It shows the league's web address as you type (`?league=smith-family-league`), which must not match any existing league, archived ones included.
  2. **Season**: which season the league plays. It offers only seasons that **haven't started**, meaning no subscribed league has a scored episode of it yet (D2), and shows the castaway count. Season 51 is already under way, so until Season 52 is added the form says: "New leagues open before a season starts. The next one is Season 52."
  3. **Teams**: 2–11 teams, each with a name and a color from the 11 existing color sets. Colors are picked automatically, one per team, and can be changed. A line shows how the castaways divide: "21 castaways ÷ 7 teams = 3 each", or "21 ÷ 5 = 4 each, 1 left for backfill" (the draft caps teams at 4 today; FEAT-005 revisits this).
  4. **Review**: name, season, teams, then **Create league**.
- **R5. On create**:
  - Write the league to `leagueDirectory/` with `status: "active"` and `scoring: "subscribed"`.
  - Nothing else is copied. The season hasn't started, so there are no scores to catch up on. Team picks (`teams`) and the draft (`draftState`) start empty, and the draft starts Closed.
  - Switch to the new league and show its share link with a **Copy link** button.
- **R6. Scoring subscription**: the Add Points league picker starts with every active, subscribed league selected and doesn't list archived leagues. Ryan can still untick a league for one entry, as today.
- **R7. Edit** (if D3 is yes): an admin can rename a league at any time. Teams can be added, renamed, recolored or removed until that season's draft opens. After that, only names can change, because picks are tied to team IDs.
- **R8. Archive** (if D3 is yes): hides a league from the side menu and the scoring picker but keeps all its data. An admin can restore it from an "Archived leagues" list at the bottom of the side menu. The site never deletes a league outright.
- **R9. Admins**: `admins/<uid>: true` marks the admins' accounts. `index.html` checks the signed-in account. Today you sign in on the chat page, and Firebase keeps you signed in on the other pages. Ryan adds the entries in the Firebase console once. How accounts work beyond admins waits on D1.
- **R10. Share link**: `https://jaxdunes.github.io/survivor-fantasy-league/?league=<id>&season=<season>`. Whether members need an account to view their league waits on D1; today they don't.
- **R11. Every league works the same** (D5): a created league and the two leagues in `js/config.js` get the same features, with nothing switched on or off by league name.
  - Every league carries the same `status` and `scoring` fields; the two in code get them written in (`active`, `subscribed`).
  - **Unknown or missing league in the link**: every page uses one rule, the last league you used, else the first league in the list. This replaces the fallbacks that name the Jackson / Ryan League (`js/config.js` lines 168 and 192, `index.html` 2165, `draft.html` 439, `chat.html` 148) and the fallback copies of that league in `index.html` (around line 501) and `draft.html` (around line 327). Today the first league in the list is the Jackson / Ryan League, so what people see doesn't change.
  - **Missing season in the link**: a league opens on its own current season, not on Season 51 for everyone (`DEFAULT_SEASON_ID`).
  - **Draft order**: "Based on Previous Season" is offered to a league because it has a previous season, never by name. The name check in `draft.html` (line 2366) goes. It changes nothing today, because the Jackson / Ryan League has two seasons. The typed-in Season 50 table behind that option is FEAT-005's to replace.
  - **Rename and archive** (if D3 is yes) work on the two leagues in code too: a small `leagueDirectory/<id>` record holding only `name`, `status` or `scoring` is laid over the code's values. Their teams stay in code until they move (FEAT-005).
  - **Not exceptions**: the reads and writes of old Season 50 data at older Firebase paths (`index.html` around 3092–3150, `draft.html` around 1400–1426) stay. They're about where old data is stored, not how the league behaves.

---

## 6. Data Schema

**`leagueDirectory/<leagueId>`** (new)

```json
{
  "id": "smith-family-league",
  "name": "Smith Family League",
  "status": "active",
  "scoring": "subscribed",
  "order": 3,
  "createdAt": 1796000000000,
  "createdBy": "<admin uid>",
  "updatedAt": 1796000000000,
  "seasons": {
    "season-51": {
      "id": "season-51",
      "name": "Season 51: Open Era",
      "label": "Season 51",
      "status": "current",
      "teams": {
        "pat": { "id": "pat", "name": "Pat", "order": 1, "color": "amber" },
        "sam-and-lee": { "id": "sam-and-lee", "name": "Sam & Lee", "order": 2, "color": "purple" }
      }
    }
  }
}
```

- `status`: `active` or `archived`. `scoring`: `subscribed`; `own` is reserved for commissioners (FEAT-003).
- Teams store a color **key** (`amber`, `purple`, …), not Tailwind classes. `js/config.js` holds the 11 presets and expands a key into `color`, `bgColor` and `textColor` when merging, so presets change in one place.
- Teams and seasons are keyed by ID with an `order` field, because Firebase stores arrays awkwardly. The merge turns them into the arrays the pages expect (`seasons: [...]`, and `teams: [...]` for the current season).
- League and team IDs are made from their names (lowercase, hyphens). League IDs can't reuse a built-in ID, an existing directory ID (archived included) or `dev_testing`.

**Overlay for a league defined in code** (if D3 is yes): `leagueDirectory/jackson-ryan-league` may hold only `name`, `status` and `scoring`. These replace the code's values when merging; everything else still comes from `js/config.js`.

**`admins/<uid>`** (new): `true` for each admin. Written by Ryan in the Firebase console; never written by the site.

**Has a season started?** (read only): any subscribed league has an entry under `leagues/<id>/seasons/<season>/scoredEpisodes`.

**Firebase rules** (Ryan, in the console): the rules aren't in this repo, so Ryan pastes the current ones before building. The recommended addition:

```json
"leagueDirectory": {
  ".read": true,
  ".write": "auth != null && root.child('admins').child(auth.uid).val() === true"
},
"admins": {
  ".read": "auth != null",
  ".write": false
}
```

The same pair is needed under `dev_testing/` for local testing, pointing at `dev_testing/admins`. If today's rules let anyone write anywhere, this protects the directory but not the scores. Locking those down is FEAT-003.

---

## 7. Decisions

- **D1. Who can create a league, and accounts**: **open, for Ryan and Jackson to decide together.** Limiting creation to admins means at least Ryan and Jackson need accounts. The choice is between accounts for admins only (members still view with just the link) and accounts for everyone, which is FEAT-003's question. A shared passcode was the other option, but it's readable by anyone in the public repo. This feature needs only the admin part; the rest is FEAT-003.
- **D2. When a league can be created**: **decided (Ryan, 2026-12-10): only at the start of a season, for now.** This draft reads "start" as before the season's first scored episode. No catch-up copy is needed.
- **D3. Edit and archive**: **open.** Should the first version also let an admin rename a league, change its teams before the draft, and archive (hide) a league nobody uses? The other choice is create-only first, with fixes done by hand in Firebase until edit and archive come later. Recommended: build them now, because typos in names and teams are likely and a league that fizzles needs somewhere to go.
- **D4. Designing this alongside FEAT-005**: **open.** FEAT-005 (teams that change between seasons, people joining and leaving) also decides how a league stores its teams. Since D2, creating a league is "set up a season's teams for a brand-new league", and starting Season 52 is "set up a season's teams for an existing league". Both are the same step, and with D5 they should be. The choice is to design that shared season-setup step once, here and in FEAT-005 together, or to build create-only teams now (as `js/config.js` stores them today) and redo the step in FEAT-005. Recommended: design the season-setup step together and build it once. People and membership can still come in FEAT-005.
- **D5. The two existing leagues**: **decided (Ryan, 2026-12-10): stay in `js/config.js` for now, but every league works the same with no special exceptions.** See R11.

---

## 8. Test Data State Initialization Plan

- **Server**: `http://localhost:8085/index.html?league=jackson-ryan-league&season=season-51`, DEV MODE banner on.
- **Seed** (a browser console snippet in `features/create_new_league/tests/seed_dev.js`, writing only under `dev_testing/`):
  - `dev_testing/admins/<Ryan's uid>: true`.
  - Nothing scored for Season 51 under `dev_testing/`, so on localhost Season 51 counts as not started and the form offers it. A second snippet marks episode 1 scored, to check the form then refuses Season 51.
  - `dev_testing/leagueDirectory/test-archived-league`: an archived league, to check it stays hidden.
- **Accounts**: Ryan's existing account, signed in on `chat.html` on localhost. No new sign-in accounts.
- **Reset** (`features/create_new_league/tests/reset_dev.js`): removes `dev_testing/leagueDirectory`, `dev_testing/admins`, every `dev_testing/leagues/<id>` the test created, and the seeded season node.

---

## 9. Verification Plan & Acceptance Criteria

- [ ] Local dev environment runs on `localhost` under the `dev_testing/` namespace, with the DEV MODE banner showing.
- [ ] Zero live production data modified: no `leagueDirectory` or `admins` at the database root after testing.
- [ ] The two existing leagues are unchanged: side menu, leaderboard totals, draft and chat look and add up as before.
- [ ] Signed in as an admin, "+ Create league" shows; signed out, it doesn't.
- [ ] The form refuses an empty name, a name whose web address is taken, fewer than 2 or more than 11 teams, and blank team names. Every color renders on the leaderboard and the draft board.
- [ ] A created league appears in the side menu on `index.html` and `draft.html`, including on a second browser.
- [ ] The share link opened in a fresh private window goes straight to the new league.
- [ ] The form offers only seasons with no scored episode. Once episode 1 is scored, it refuses that season and shows the "New leagues open before a season starts" message.
- [ ] The new league's draft opens Closed. Begin Draft (random order) works, and picks save to the new league only.
- [ ] Add Points lists the new league, already selected. One scoring entry updates every subscribed league.
- [ ] No league-specific exceptions: a link with an unknown league and no last-used league opens the first league in the list on every page. A league opens on its own current season. "Based on Previous Season" is offered by season count alone.
- [ ] If D3 is yes: rename works for created leagues and for the two leagues in code, and team changes are refused once the draft has opened. Archive hides a league from the side menu and the scoring picker, restore brings it back, and its data is intact.
- [ ] Checked on desktop and a phone.
- [ ] Test data segregated, reset instructions documented, and `walkthrough.md` written.
