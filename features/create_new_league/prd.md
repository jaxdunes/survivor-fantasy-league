# Product Requirements Document (PRD): Create New League

**Version**: 0.1 (Draft)  
**Backlog ID**: `FEAT-002` (see `BACKLOG.md`)  
**Status**: Draft (Awaiting User Review)  
**Location**: `features/create_new_league/prd.md`  
**Target Files**: `js/config.js`, `index.html`, `draft.html`, `service-worker.js`  
**Git Branch**: `feat/create-new-league`  

---

## 1. Executive Summary & Problem Statement

- **Problem**: Leagues are written into the code. Both leagues live in `AVAILABLE_LEAGUES` in `js/config.js`, and adding the Jordan / Denver League took a code change and a push to `main` (commit `229c50c`, 2026-09-22). Getting new people into the game means someone edits code.
- **Solution / Goal**: Ryan or Jackson creates a league from the side menu by giving it a name, a season and its teams. The league shows up in the side menu on every page. It is subscribed to Ryan's scoring, so the next episode he scores lands in it, and it comes with a link to send to the new people. League settings live in Firebase, so creating a league needs no code change and no push.
- **What success looks like**: Ryan creates a league on his phone in a couple of minutes, sends the link, the new people open it and see their league, they run their draft, and Ryan's next scoring pass covers them with no extra steps.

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
- Create a league: name, season, teams.
- Created leagues in the side menu on `index.html` and `draft.html`, and reachable from a shared link.
- New leagues subscribed to Ryan's scoring.
- A catch-up copy of the season's scoring so far, so a league created mid-season starts level.
- Edit (rename, change teams before the draft) and archive.
- Only admins (Ryan, Jackson) can create, edit or archive.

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
  2. **Season**: which season the league plays. It offers the seasons the side menu knows with status current or upcoming (today only Season 51: Open Era) and shows the castaway count.
  3. **Teams**: 2–11 teams, each with a name and a color from the 11 existing color sets. Colors are picked automatically, one per team, and can be changed. A line shows how the castaways divide: "21 castaways ÷ 7 teams = 3 each", or "21 ÷ 5 = 4 each, 1 left for backfill" (the draft caps teams at 4 today; FEAT-005 revisits this).
  4. **Review**: name, season, teams, then **Create league**.
- **R5. On create**:
  - Write the league to `leagueDirectory/` with `scoring: "subscribed"`.
  - **Catch-up**: copy the season's scoring so far from the Jackson / Ryan League (`scores`, `scoredEpisodes`, `eliminationOrder`, `winner`) into the new league. These records are about castaways, not teams, so they're identical for every subscribed league. Team picks (`teams`) and the draft (`draftState`) start empty, and the draft starts Closed.
  - Switch to the new league and show its share link with a **Copy link** button.
- **R6. Scoring subscription**: the Add Points league picker starts with every active, subscribed league selected (the two built-in leagues count as subscribed) and doesn't list archived leagues. Ryan can still untick a league for one entry, as today.
- **R7. Edit**: an admin can rename a league at any time. Teams can be added, renamed, recolored or removed until that season's draft opens. After that, only names can change, because picks are tied to team IDs.
- **R8. Archive**: hides a league from the side menu and the scoring picker but keeps all its data. An admin can restore it from an "Archived leagues" list at the bottom of the side menu. The site never deletes a league outright.
- **R9. Admins**: `admins/<uid>: true` marks Ryan's and Jackson's accounts. `index.html` checks the signed-in account. You sign in on the chat page, and Firebase keeps you signed in on the other pages. Ryan adds the two entries in the Firebase console once.
- **R10. Share link**: `https://jaxdunes.github.io/survivor-fantasy-league/?league=<id>&season=<season>`. New members need no account to view their league.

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

**`admins/<uid>`** (new): `true` for Ryan and Jackson. Written by Ryan in the Firebase console; never written by the site.

**Catch-up copy** (existing paths): writes `leagues/<newId>/seasons/<season>/scores`, `scoredEpisodes`, `eliminationOrder` and `winner`.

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

## 7. Decisions for Ryan

Each has a recommendation written into this draft; change any of them.

- **D1. Who can create a league**: admins only (Ryan, Jackson), signed in with their accounts (**recommended**); anyone with the site link; or anyone who knows a shared passcode. A passcode is visible to anyone reading the public repo, so it only keeps out the honest.
- **D2. A league created mid-season**: copy the scoring so far from the Jackson / Ryan League so it starts level (**recommended**), or count only episodes scored after it's created.
- **D3. Edit and archive**: build them now (**recommended**: mistakes in names and teams are likely, and archive is how a league that fizzles gets tidied away), or ship create-only first.
- **D4. FEAT-005 (people and teams across seasons)**: build this first with teams stored as today, then design FEAT-005 next and add members to the directory (**recommended**: smaller steps, and the directory is in Firebase, so FEAT-005 can extend it), or design both together now.
- **D5. The two existing leagues**: stay in code for now (**recommended**: nothing about them changes, which keeps the risk low), or move into the directory in this feature.

---

## 8. Test Data State Initialization Plan

- **Server**: `http://localhost:8085/index.html?league=jackson-ryan-league&season=season-51`, DEV MODE banner on.
- **Seed** (a browser console snippet in `features/create_new_league/tests/seed_dev.js`, writing only under `dev_testing/`):
  - `dev_testing/admins/<Ryan's uid>: true`.
  - `dev_testing/leagues/jackson-ryan-league/seasons/season-51/`: scores for episodes 1–3 for several castaways, `scoredEpisodes` 1–3, and two castaways in `eliminationOrder`, as the catch-up source.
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
- [ ] Catch-up: the new league's castaway points match the Jackson / Ryan League's through the last scored episode, and team totals are 0 until the draft.
- [ ] The new league's draft opens Closed. Begin Draft (random order) works, and picks save to the new league only.
- [ ] Add Points lists the new league, already selected. One scoring entry updates both leagues.
- [ ] Rename works. Team changes are refused once the draft has opened.
- [ ] Archive hides the league from the side menu and the scoring picker, restore brings it back, and its data is intact.
- [ ] Checked on desktop and a phone.
- [ ] Test data segregated, reset instructions documented, and `walkthrough.md` written.
