# Implementation Plan: Create New League

**Backlog ID**: `FEAT-002` (see `BACKLOG.md`)  
**Location**: `features/create_new_league/implementationplan.md`  
**Status**: Proposed (Awaiting User Review: PRD decisions D1, D3 and D4 still open)  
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
  - `hasSeasonStarted(seasonId)`: true if any active, subscribed league has an entry under `leagues/<id>/seasons/<seasonId>/scoredEpisodes`. No league is singled out (D5).
  - `createLeague({ name, seasonId, teams })`: refuses a season that has started, then claims `leagueDirectory/<id>` with a transaction, which fails if it already exists. Nothing else is written. It returns the share link.
  - If D3 is yes: `updateLeague(id, changes)` (rename always; team changes refused once that season's `draftState.status` isn't `closed` or any pick exists in `teams`) and `setLeagueArchived(id, archived)`. For a league defined in code, both write only the overlay fields (`name`, `status`, `scoring`).
  - `isCurrentUserAdmin()`: the signed-in account's `admins/<uid>`, or false when signed out or when `firebase.auth` isn't loaded (as on `draft.html`). How sign-in works beyond that waits on D1.
  - **No league-specific exceptions** (PRD R11):
    - The two leagues in `AVAILABLE_LEAGUES` get `status: 'active'` and `scoring: 'subscribed'` written in.
    - `getActiveLeagueId()` falls back to the last league used, else the first league in the list, instead of `DEFAULT_LEAGUE_ID`.
    - `getActiveSeasonId()` falls back to the league's own season with status `current`, else its first season, instead of `DEFAULT_SEASON_ID`.
    - `getActiveLeagueConfig()` is a new helper that every page uses in place of `LEAGUES_DATA[activeLeagueId] || LEAGUES_DATA['jackson-ryan-league']`.
- **`index.html`**
  - **Side menu** (around line 4693): hide archived leagues. "+ Create league" at the bottom for admins. If D3 is yes, a small menu on every league's card (created or in code) for Edit and Archive, and an "Archived leagues" list with Restore, admins only. Listen for `leaguedirectorychange` and re-render.
  - **`CreateLeagueSheet`** component: the four steps in PRD R4. It lists the seasons in `AVAILABLE_LEAGUES` that haven't started (`hasSeasonStarted`), or shows the "New leagues open before a season starts" message when none qualify. It reads the chosen season's castaway count from `seasons/<id>.json`. After creating, it goes to `?league=<id>&season=<seasonId>&created=1`, which shows a share banner with **Copy link** and then removes `created=1` from the address with `history.replaceState`. If D4 says to design the season-setup step with FEAT-005, the teams step becomes that shared component.
  - **Exceptions removed**: the fallback copy of the Jackson / Ryan League (around line 501) and the fallback at line 2165 give way to `getActiveLeagueConfig()`.
  - **Add Points** (around lines 2372, 2381 and 4138): the picker defaults to active, subscribed leagues and doesn't list archived ones.
  - **Other loops over all leagues** (around lines 2999 and 3684): review each `Object.keys(LEAGUES_DATA)` and decide whether archived leagues are included. Deleting a score should still reach every league that has it.
- **`draft.html`**: side menu hides archived leagues and re-renders on `leaguedirectorychange`. The fallback copy (around line 327) and the fallback at line 439 give way to `getActiveLeagueConfig()`. `hasPrevSeason` (line 2366) loses `|| activeLeagueId === 'jackson-ryan-league'`. Each league already has its own draft, and a league without history already gets the random order.
- **`chat.html`**: line 148's fallback to `'jackson-ryan-league'` goes. It reads the active league through `getActiveLeagueId()`, which now knows created leagues.
- **Left alone on purpose**: the Season 50 legacy reads and writes (`index.html` around 3092–3150, `draft.html` around 1400–1426). They point at where old Season 50 data is stored, not at how a league behaves.
- **`service-worker.js`**: `CACHE_NAME` `survivor-51-v12` → `survivor-51-v13`, so phones pick up the new `config.js`.
- **New test files**: `features/create_new_league/tests/seed_dev.js`, `mark_season_started.js`, `reset_dev.js` and `test_league_directory.js` (pure-function checks: slugs, ID availability, the merge shape, color expansion, the division hint). They run with Node, or pasted into the browser console when Node isn't installed (it isn't on Ryan's Mac today).

---

## 3. Test Data State Initialization Strategy

- **Serve**: `python3 -m http.server 8085` from the repo root, then open `http://localhost:8085/index.html?league=jackson-ryan-league&season=season-51` and confirm the DEV MODE banner.
- **Sign in**: on `http://localhost:8085/chat.html` with Ryan's account. Note its uid (the seed snippet prints it).
- **Seed**: paste `tests/seed_dev.js` into the console on the localhost page. It writes only through the wrapped `database.ref()`, so everything lands under `dev_testing/`:
  - `admins/<uid>: true`
  - `leagueDirectory/test-archived-league` with `status: "archived"`
  - Nothing scored for Season 51, so on localhost it counts as not started and the form offers it. `tests/mark_season_started.js` then writes `scoredEpisodes/1` for Season 51 in one league, to check the form refuses it.
- **Reset**: paste `tests/reset_dev.js`. It removes `dev_testing/leagueDirectory`, `dev_testing/admins`, every `dev_testing/leagues/<id>` listed in the directory, and the `scoredEpisodes` entry the second snippet wrote. It also clears `survivor_league_directory_v1` from localStorage.

---

## 4. Phased Implementation Steps

### Phase 0: Before building (Ryan)
- [ ] Open decisions settled: D1 (accounts, with Jackson), D3 (edit and archive), D4 (season setup with FEAT-005).
- [ ] Paste the current Firebase Realtime Database rules (console → Realtime Database → Rules) so the directory rules fit around them. If they block writes under `dev_testing/` for new nodes, add the `dev_testing` pair from PRD §6 for testing.

### Phase 1: Test Data & Setup
- [ ] Local server on `localhost:8085`; DEV MODE banner confirmed.
- [ ] Write `seed_dev.js` and `reset_dev.js`; seed and confirm the data under `dev_testing/` in the Firebase console.

### Phase 2: League directory (`js/config.js`, `service-worker.js`)
- [ ] Color presets, slug and ID helpers, `mergeDirectoryLeagues`, cache, refresh, `leagueDirectoryReady`, the unknown-league wait.
- [ ] Remove the league-specific exceptions (`getActiveLeagueConfig`, the new fallback rules, the fallback copies, `hasPrevSeason`, chat's fallback).
- [ ] `test_league_directory.js` passes.
- [ ] Check: with a directory league added by hand under `dev_testing/`, it shows in the side menu on `index.html` and `draft.html` and opens from its link in a fresh private window. The two leagues in code look and add up exactly as before.
- [ ] Bump `CACHE_NAME`.

### Phase 3: Create League (`js/config.js`, `index.html`)
- [ ] `isCurrentUserAdmin`, `hasSeasonStarted`, the side menu button, `CreateLeagueSheet`, `createLeague`, the share banner.
- [ ] Check: create a league end to end; its draft opens Closed and runs. After `mark_season_started.js`, the form refuses Season 51.

### Phase 4: Edit & Archive, if D3 is yes (`index.html`, `draft.html`)
- [ ] Edit sheet (rename; teams until the draft opens), Archive and Restore for every league (the overlay record for the two in code), archived leagues hidden from both side menus.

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
- **No season to create a league in yet**: Season 51 is under way, so on the live site the form has nothing to offer until Season 52 is added (a season file plus Season 52 for the existing leagues). That's expected, since leagues open at the start of a season (D2), but it means the first real use waits for Season 52.
