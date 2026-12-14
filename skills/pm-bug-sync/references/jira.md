# Jira

Load for `pm-bug-sync pull`, `jira` and `jira deployed`. Owns the config, both flows, the channels, the REST v2
calls and the transition with resolution; the plan, the comment body and the sync log are computed by
`<script>` = `scripts/export_bugs.py` (`--jira-plan`, `--sync-log`).

## Config — `.howl/config.yaml`

```yaml
jira:
  channel: browser            # browser (default) | mcp | rest
  base_url: https://jira.example.local
  jql: project = ABC AND issuetype = Bug AND status in (Open, Reopened)
  status_map:                 # state -> Jira target
    fixed:    {status: Fixed}
    wontdo:   {status: Resolved, resolution: "Won't Do"}
    deployed: {status: Resolved, resolution: Done}
```

- Missing keys fall back to these defaults; `base_url` has no default (missing → ask the user, then suggest adding it).
- A row's state (`wontdo` · `fixed` · a `status_map` key equal to the bug `Status` · else no change) and the
  `deployed` state of `jira deployed` are computed by `--jira-plan`; pass a non-default `status_map` in the
  states file.

## Jira flow (`jira`, `jira deployed`)

1. Keys: `python3 <script> --root . --json`, keep `Source` = `jira:<KEY>`; none → print
   `jira: no Jira-sourced bugs` and stop.
2. Log in (Channels), read each key (status + resolution, transitions, latest comment; REST calls below) and write
   `.howl/pm/exports/jira-states-<yyyy-mm-dd>.json`:
   `{"status_map": {…only when config overrides…}, "issues": {"KEY": {"status": "…", "resolution": "…" | null,
   "transitions": [{"id": "…", "to": "<to.name>"}], "latest_comment": "<body>"}}}` (Jira's `{name}` objects and ADF
   bodies are accepted as they come).
3. `python3 <script> --root . --jira-plan <states.json> [--deployed] [--keys K1,K2] [--slug <slug>]` prints the
   `### Jira plan — <command> · <scope>` block (`KEY · current → target (resolution) · <comment>` or
   `KEY · skip · <reason>`) and `plan: n transition · n resolution · n comment · n skip`. It owns the state mapping,
   the transition pick, idempotence (target + marker → skip) and the comment text. Show the block as is.
4. `--dry-run` → stop here. Otherwise ask the user once to confirm the whole plan; no → write nothing.
5. Re-run step 3 with `--json > .howl/pm/exports/jira-plan-<yyyy-mm-dd>.json`. Apply each action whose `result` is
   `null`: `transition` → POST `transition_id` (with `resolution`, below); `resolution` → PUT it; then POST
   `comment` when not `null`. Set `result` (`ok | fail`) and `reason` (`<current> → <target>, commented`, or the
   error) on that action in the file.
6. `python3 <script> --root . --sync-log <that file>` appends the run to the sync log; exit 1 = some `fail`.

## Channels

### `browser` (default; Jira Server / Data Center behind SSO + OTP)

Orca's embedded browser first, when `orca status --json` reports `.result.runtime.reachable: true`; otherwise
Playwright MCP. Both use a persistent profile, so a login survives between runs.

Login (both): a login, SSO or OTP page → tell the user: "Log in to Jira in the opened browser window (password +
OTP), then tell me when done." Wait for the user's reply; never type, read, print or store a password, OTP, cookie or
token, never take a screenshot of the login form. Session check: `GET /rest/api/2/myself` → 200 continues; 401 →
login once more, then stop.

Every REST call runs inside the page as this async function:

```js
async () => {
  const r = await fetch('/rest/api/2/<path>', {method: 'GET', credentials: 'include',
    headers: {'X-Atlassian-Token': 'no-check', 'Content-Type': 'application/json'}, body: undefined});
  return {status: r.status, body: await r.text()};
}
```

- A 401 mid-run → stop the whole run, ask the user to log in again in the window, record the rest as not run.
- Read only `status` and the fields you need from `body`; never return `document.cookie` or headers.

#### Orca

1. Profile: never `default` (it is imported from the machine's real Chrome). `orca tab profile list --json`; no
   profile labelled `howl-<project>` → create it once with `orca tab profile create --label howl-<project> --scope
   isolated --json`. Keep its id.
2. `orca tab create --url <jira.base_url> --profile <id> --json`; keep the returned `browserPageId` and pass it as
   `--page <browserPageId>` to every later command.
3. `orca snapshot --page <browserPageId>`; a login page → the user logs in in that visible Orca tab (Login above).
4. Each call: `orca eval --page <browserPageId> --expression '(<the function above>)()' --json`. The result is not
   the resolved `{status, body}` object (the promise was not awaited) → switch to Playwright MCP for the rest of the
   run and tell the user.

#### Playwright MCP (fallback)

The project wrapper `.howl/bin/playwright-mcp.sh` (installed by `pm-init`; tools missing → tell the user to run
`pm-init` and restart Claude, then stop).

1. `browser_navigate` to `jira.base_url`; `browser_snapshot`; a login page → Login above.
2. Each call: `browser_evaluate` with the function above.

### `mcp` (Jira Cloud)

Any tool matching `mcp__*atlassian*` (search, get issue, transitions, transition, edit issue, add comment), when
listed and authenticated.

### `rest` (Jira Cloud, API token)

curl with `JIRA_BASE_URL`, `JIRA_EMAIL`, `JIRA_API_TOKEN` from the environment. Check presence only
(`test -n "$JIRA_API_TOKEN"` …); missing → ask the user to `export` them and stop. Never ask for, echo, log or write
a token; never `set -x`. Same paths as below with `/rest/api/3`; comment bodies are ADF:

```bash
J=(-sS -u "$JIRA_EMAIL:$JIRA_API_TOKEN" -H "Accept: application/json" -H "Content-Type: application/json")
BODY=$(jq -n --arg t "$TEXT" '{body:{type:"doc",version:1,content:($t|split("\n")|map(select(length>0))
  |map({type:"paragraph",content:[{type:"text",text:.}]}))}}')
```

## REST v2 calls (browser channel)

| Need | Call | OK |
| --- | --- | --- |
| Search (pull) | `POST /search` `{"jql":J,"startAt":S,"maxResults":50,"fields":["summary","priority","description","status","attachment"]}` | 200 |
| Status + resolution | `GET /issue/KEY?fields=status,resolution` | 200 |
| Transitions | `GET /issue/KEY/transitions?expand=transitions.fields` → `{id, to.name, fields.resolution?}` | 200 |
| Transition | `POST /issue/KEY/transitions` `{"transition":{"id":TID}}` (+ `fields`, below) | 204 |
| Set resolution | `PUT /issue/KEY` `{"fields":{"resolution":{"name":R}}}` | 204 |
| Latest comment | `GET /issue/KEY/comment?orderBy=-created&maxResults=1` | 200 |
| Add comment | `POST /issue/KEY/comment` `{"body":"<plain text>"}` | 201 |

- The transition (`to.name` = target, case-insensitive) is picked by `--jira-plan`.
- Any other code than the OK column → `fail` with the code and the response `errorMessages` / `errors`.
- 403 on the first call → stop: the user lacks permission.

### Transition with resolution

Target has `resolution: R`:

1. `POST /issue/KEY/transitions` `{"transition":{"id":TID},"fields":{"resolution":{"name":R}}}` → 204 done.
2. Rejected (400, the transition has no resolution screen) → `POST` again without `fields`, then
   `PUT /issue/KEY` `{"fields":{"resolution":{"name":R}}}`.
3. Still rejected → `fail` with `resolution <R> not settable: <errorMessages>`; the status change from step 2 stays,
   say so in the reason.

Idempotence (status and resolution already at target → no transition; right status, wrong resolution → action
`resolution`) is decided by `--jira-plan`.

## Pull

1. JQL = the argument, else `jira.jql`; neither → ask the user.
2. Page `POST /search` with `startAt` 0, 50, 100 … until `startAt + maxResults >= total`; keep the raw `issues`
   arrays (`key`, `self`, `fields`). `mcp`: the search tool with the same fields; `rest`: `POST /rest/api/3/search/jql`
   paged by `nextPageToken`.
3. Write `{"issues":[…all pages…]}` to `.howl/pm/exports/jira-issues-<yyyy-mm-dd>.json`.
4. `python3 <script> --root . --from-jira <that json>` → `.howl/pm/exports/jira-bugs-<yyyy-mm-dd>.xlsx` (every
   pulled issue) and a new `.howl/tester/batches/bug-NN.md` (NN = highest existing + 1) holding only keys not in any
   batch yet: `Testcase_ID` = key, Title = summary, Severity from priority (Blocker/Highest/Critical `block`,
   High/Major `major`, else `minor`), Steps / Expected / Actual from description headings (no heading → all in
   Steps), Evidence = browse link + attachment links, Status `open`, Source `jira:<KEY>`.
5. No new key → no batch; report `pull: n issues, all already batched`.
6. Print `### Pull — <n> issues`: new batch path, `new n · already batched n`, xlsx path; tell the user the batch is
   ready to route to a dev (`pm-orchestrate` or `dev-bugfix batch bug-NN`).

## Comment

Built by `--jira-plan` (`comment` of each action): the marker line `[pm-bug-sync batch bug-NN] <Testcase_ID>: <state>`
(`deployed` for `jira deployed`), then `Root cause`, `Fix files`, `Regression test`, `Evidence` (`n/a` when empty).
Post it as is; never add secrets, tokens, internal hostnames or personal data. `null` = the marker is already the
latest comment.

## Sync log — `.howl/pm/exports/jira-sync-<yyyy-mm-dd>.md`

Written by `--sync-log`: one `## <hh:mm> — <command> · <scope>` section per run with a `| Key | Batch · Testcase_ID |
Result | Reason |` table, appended (several runs a day share the file; the previous file is kept as `.bak`). `Result`
∈ `ok | skip | fail`; any other value → exit 2, nothing written. `--dry-run` writes no log. `pull` logs one action per
new batch row (`{"key", "batch", "testcase_id", "result": "ok", "reason": "added to bug-NN"}`, `"command": "pull"`).
