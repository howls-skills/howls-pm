# Jira

Load for `pm-bug-sync pull`, `jira` and `jira deployed`. Owns the config, both flows, the channels, the REST v2
calls, the transition with resolution, the comment body and the sync log. `<script>` = `scripts/export_bugs.py`.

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
- A row's state: `wontdo` when its bug `Status` or `Fix status` is `wontdo`; `fixed` when the bug `Status` is
  `fixed` or `verified`, or the `Fix status` is `fixed`; anything else (`open`, `reopened`) never changes Jira,
  unless the user added a `status_map` key equal to that bug `Status`.
- `jira deployed` uses `deployed` for every selected row in state `fixed`.

## Jira flow (`jira`, `jira deployed`)

1. Rows: `python3 <script> --root . --json`, keep `Source` = `jira:<KEY>`; none → print
   `jira: no Jira-sourced bugs` and stop.
2. State and target per row (Config above); other rows → `skip`.
3. Log in (Channels), read each key: status, resolution, transitions, latest comment. No transition to the target →
   `skip` with the reason; already at target with the marker comment present → `skip`.
4. Print `### Jira plan — <command> · <slug|all|keys>`: one sub-bullet per key
   `KEY · current → target (resolution) · <comment, ≤60 chars>`.
5. `--dry-run` → stop here. Otherwise ask the user once to confirm the whole plan; no → write nothing.
6. Apply: transition (with resolution, below), then the comment; record each key `ok | skip | fail` with a reason in
   the sync log.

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

- Pick the transition whose `to.name` equals the target status, case-insensitive. None → `skip` with
  `no transition to <target> from <current>`.
- Any other code than the OK column → `fail` with the code and the response `errorMessages` / `errors`.
- 403 on the first call → stop: the user lacks permission.

### Transition with resolution

Target has `resolution: R`:

1. `POST /issue/KEY/transitions` `{"transition":{"id":TID},"fields":{"resolution":{"name":R}}}` → 204 done.
2. Rejected (400, the transition has no resolution screen) → `POST` again without `fields`, then
   `PUT /issue/KEY` `{"fields":{"resolution":{"name":R}}}`.
3. Still rejected → `fail` with `resolution <R> not settable: <errorMessages>`; the status change from step 2 stays,
   say so in the reason.

Idempotent: current status equals the target and (no resolution in the target, or `resolution.name` equals it) →
no transition.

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

Plain lines, first line is the marker; no secrets, tokens, internal hostnames or personal data.

```text
[pm-bug-sync batch bug-NN] <Testcase_ID>: <state>
Root cause: <Root cause | n/a>
Fix files: <Fix files | n/a>
Regression test: <Regression test | n/a>
Evidence: <Evidence path>
```

`deployed` uses the same lines with state `deployed`. Idempotence: when the latest comment contains
`[pm-bug-sync batch bug-NN] <Testcase_ID>: <state>`, do not comment again. Status at target and marker present →
`skip` with `already <target>`.

## Sync log — `.howl/pm/exports/jira-sync-<yyyy-mm-dd>.md`

Append one section per run (several runs a day share the file):

```markdown
## <hh:mm> — <jira | jira deployed | pull> · <slug | all | keys>
| Key | Batch · Testcase_ID | Result | Reason |
| --- | --- | --- | --- |
| ABC-12 | bug-03 · TC-001 | ok | In Progress → Fixed, commented |
| ABC-15 | bug-03 · TC-004 | ok | Fixed → Resolved (Won't Do), commented |
| ABC-17 | bug-04 · ABC-17 | skip | already Resolved (Done) |
```

`Result` ∈ `ok | skip | fail`. `--dry-run` writes no log; `pull` logs one line per new batch row with Result `ok`
and Reason `added to bug-NN`.
