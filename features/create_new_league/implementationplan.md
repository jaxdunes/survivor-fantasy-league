# Implementation Plan: Create New League

**Backlog ID**: `FEAT-002` (see `BACKLOG.md`)  
**Location**: `features/create_new_league/implementationplan.md`  
**Status**: Proposed (Awaiting User Review)  
**PRD Reference**: `features/create_new_league/prd.md`  

---

## 1. Safety & Data Isolation Directive

> [!CRITICAL]
> **Production Data Safety Directive**: All testing must be conducted strictly using isolated test datasets (`dev_testing/` database path under local dev server on `localhost`). Production database state must remain completely untouched.

- New code reaches Firebase only through `database.ref()`, so the `dev_testing/` wrapper in `js/config.js` covers `leagueDirectory/` and `admins/` with no extra work. No code calls an unwrapped ref.
- Firebase Authentication is shared between localhost and the live site: testing signs in with Ryan's existing account and creates none.
- Production Firebase rules and the production `admins/` entries are changed by Ryan in the console, and only at release time.

---

## 2. Proposed Architectural Changes & Affected Files

### Target Files
- **`js/config.js`**: the league directory.
  - `TEAM_COLOR_PRESETS`: the 11 color sets the site already uses, keyed `amber`, `purple`, `indigo`, `blue`, `sky`, `teal`, `emerald`, `jade`, `green`, `pink`, `red`. Each key expands to `color`, `bgColor` and `textColor` (e.g. `amber` → `from-amber-500 to-orange-600`, `bg-amber-50`, `text-amber-700`). Look-alike sets (indigo, blue, sky; emerald, jade, green) come last in the picker.
  - `mergeDirectoryLeagues(directory)`: turns directory records into the built-in league shape (`seasons` array, `teams` array for the current season, colors expanded, plus `status` and `scoring`) and merges them into the same `AVAILABLE_LEAGUES` object. It mutates in place, so `LEAGUES_DATA` in the pages stays the same object.
  - **Cache**: `localStorage['survivor_league_directory_v1']`, merged synchronously when `config.js` loads (wrapped in try/catch), so known leagues work before Firebase answers.
  - **Refresh**: `loadLeagueDirectory()` reads `leagueDirectory` once per page load, updates the cache, re-merges and fires a `leaguedirectorychange` event on `window` if anything changed. It's exposed as the promise `window.leagueDirectoryReady`, with a 5-second timeout that falls back to the cache.
  - **Unknown league in the link**: if `?league=X` isn't known after the cache merge, `config.js` hides `#root` (a style it injects: `html.league-loading #root { visibility: hidden }`) and waits for the directory. If X is there, it caches it and reloads once; otherwise it un-hides and carries on as today. This stops a first-time invite link from flashing the Jackson / Ryan League.
  - `slugify(name)`, `isLeagueIdAvailable(id)` (checks built-ins, the directory with archived leagues, and `dev_testing`), and `castawayDivision(castaways, teams, cap = 4)` for the form's hint line.
  - `createLeague({ name, seasonId, teams })`: claims `leagueDirectory/<id>` with a transaction, which fails if it already exists. It then makes one multi-path `update()` that copies `scores`, `scoredEpisodes`, `eliminationOrder` and `winner` from `leagues/<DEFAULT_LEAGUE_ID>/seasons/<seasonId>/` into the new league, so the catch-up lands whole or not at all. It returns the share link.
  - `updateLeague(id, changes)`: rename always; team changes refused once that season's `draftState.status` isn't `closed` or any pick exists in `teams`. `setLeagueArchived(id, archived)`.
  - `isCurrentUserAdmin()`: the signed-in account's `admins/<uid>`, or false when signed out or when `firebase.auth` isn't loaded (as on `draft.html`).
- **`index.html`**
  - **Side menu** (around line 4693): hide archived leagues. "+ Create league" at the bottom for admins. A small menu on each created league's card for Edit and Archive. An "Archived leagues" list with Restore, admins only. Listen for `leaguedirectorychange` and re-render.
  - **`CreateLeagueSheet`** component: the four steps in PRD R4. It reads the chosen season's castaway count from `seasons/<id>.json`. After creating, it goes to `?league=<id>&season=<seasonId>&created=1`, which shows a share banner with **Copy link** and then removes `created=1` from the address with `history.replaceState`.
  - **Add Points** (around lines 2372, 2381 and 4138): the picker defaults to active, subscribed leagues and doesn't list archived ones.
  - **Other loops over all leagues** (around lines 2999 and 3684): review each `Object.keys(LEAGUES_DATA)` and decide whether archived leagues are included. Deleting a score should still reach every league that has it.
- **`draft.html`**: side menu hides archived leagues and re-renders on `leaguedirectorychange`. Nothing else: each league already has its own draft, and a league without history already gets the random order.
- **`chat.html`**: no change. It reads the active league through `getActiveLeagueId()`, which now knows created leagues.
- **`service-worker.js`**: `CACHE_NAME` `survivor-51-v12` → `survivor-51-v13`, so phones pick up the new `config.js`.
- **New test files**: `features/create_new_league/tests/seed_dev.js`, `reset_dev.js` and `test_league_directory.js` (pure-function checks: slugs, ID availability, the merge shape, color expansion, the division hint). They run with Node, or pasted into the browser console when Node isn't installed (it isn't on Ryan's Mac today).

---

## 3. Test Data State Initialization Strategy

- **Serve**: `python3 -m http.server 8085` from the repo root, then open `http://localhost:8085/index.html?league=jackson-ryan-league&season=season-51` and confirm the DEV MODE banner.
- **Sign in**: on `http://localhost:8085/chat.html` with Ryan's account. Note its uid (the seed snippet prints it).
- **Seed**: paste `tests/seed_dev.js` into the console on the localhost page. It writes only through the wrapped `database.ref()`, so everything lands under `dev_testing/`:
  - `admins/<uid>: true`
  - `leagues/jackson-ryan-league/seasons/season-51/`: `scores` for episodes 1–3 across about six castaways, `scoredEpisodes` 1–3, two castaways in `eliminationOrder`
  - `leagueDirectory/test-archived-league` with `status: "archived"`
- **Reset**: paste `tests/reset_dev.js`. It removes `dev_testing/leagueDirectory`, `dev_testing/admins`, every `dev_testing/leagues/<id>` listed in the directory, and the seeded season node. It also clears `survivor_league_directory_v1` from localStorage.

---

## 4. Phased Implementation Steps

### Phase 0: Before building (Ryan)
- [ ] Decisions D1–D5 in the PRD confirmed or changed.
- [ ] Paste the current Firebase Realtime Database rules (console → Realtime Database → Rules) so the directory rules fit around them. If they block writes under `dev_testing/` for new nodes, add the `dev_testing` pair from PRD §6 for testing.

### Phase 1: Test Data & Setup
- [ ] Local server on `localhost:8085`; DEV MODE banner confirmed.
- [ ] Write `seed_dev.js` and `reset_dev.js`; seed and confirm the data under `dev_testing/` in the Firebase console.

### Phase 2: League directory (`js/config.js`, `service-worker.js`)
- [ ] Color presets, slug and ID helpers, `mergeDirectoryLeagues`, cache, refresh, `leagueDirectoryReady`, the unknown-league wait.
- [ ] `test_league_directory.js` passes.
- [ ] Check: with a directory league added by hand under `dev_testing/`, it shows in the side menu on `index.html` and `draft.html`, opens from its link in a fresh private window, and the two built-in leagues are unchanged.
- [ ] Bump `CACHE_NAME`.

### Phase 3: Create League (`js/config.js`, `index.html`)
- [ ] `isCurrentUserAdmin`, the side menu button, `CreateLeagueSheet`, `createLeague` with the catch-up copy, the share banner.
- [ ] Check: create a league end to end; its points match the source league through episode 3; its draft opens Closed and runs.

### Phase 4: Edit & Archive (`index.html`, `draft.html`)
- [ ] Edit sheet (rename; teams until the draft opens), Archive and Restore, archived leagues hidden from both side menus.

### Phase 5: Scoring picker (`index.html`)
- [ ] Picker defaults to active subscribed leagues and hides archived ones; the all-league loops reviewed.
- [ ] Check: one Add Points entry for episode 4 lands in both leagues.

### Phase 6: Verification & Walkthrough
- [ ] Every PRD §9 check on desktop and a phone.
- [ ] Verify zero mutations to live production paths: no `leagueDirectory` or `admins` at the database root.
- [ ] Reset the test data.
- [ ] `walkthrough.md`: what changed, how it was checked, what wasn't, how test data was kept apart and reset.
- [ ] `BACKLOG.md`: FEAT-002 → Built with an As built line; rebuild and republish the planner.

### Release (after Ryan's go-ahead to push)
- [ ] Ryan adds the production rules from PRD §6 and `admins/<uid>: true` for himself and Jackson in the Firebase console.
- [ ] Push to `main` (a release). FEAT-002 → Live with the date and commit.
- [ ] Ryan creates the first real league on the live site; FEAT-002 → Verified.

---

## 5. Risks

- **Firebase rules unknown**: if they're stricter than expected, writes to the new nodes fail. Phase 0 reads them first.
- **Pages decide the league before rendering**: the unknown-league wait (Phase 2) is the riskiest change, because every page goes through it. It's tested first, on its own, before any UI exists.
- **Phones with the old offline cache**: until the service worker updates, a phone may run the old `config.js` and not see created leagues. The cache bump handles it after one reload.
- **Same team ID in two leagues** (both leagues have `ryan` today): picks and scores are stored per league, so they can't collide. Chat accounts carry one `teamId` with no league, which stays a known limit (FEAT-003, FEAT-005).
