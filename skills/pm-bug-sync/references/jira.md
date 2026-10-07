# Jira

Load for `pm-bug-sync jira`. Owns the Jira channel order, the REST v3 calls, the comment body and the sync log.

## Channel

1. **Atlassian MCP**: any available tool matching `mcp__*atlassian*` (get issue, get transitions, transition issue,
   add comment). Use it when it is listed and authenticated.
2. **REST v3 with curl**, when no Atlassian MCP is listed or it fails to authenticate. Needs `JIRA_BASE_URL`,
   `JIRA_EMAIL`, `JIRA_API_TOKEN` in the environment.
   - Check presence only: `test -n "$JIRA_BASE_URL" && test -n "$JIRA_EMAIL" && test -n "$JIRA_API_TOKEN"`.
   - Missing → ask the user to `export` them in their shell and stop. Never ask for the token value, never echo,
     print, log or write any of them, never run with `set -x`.

## Status map

`.howl/config.yaml`:

```yaml
jira:
  status_map:        # bug batch Status -> Jira target status name
    fixed: In Review
    verified: Done
    reopened: Reopened
```

Missing keys fall back to these defaults. `open` (and any status absent from the map) never changes Jira.

## REST v3 calls

Common flags (the token stays in the environment variable, expanded by the shell):

```bash
J=(-sS -u "$JIRA_EMAIL:$JIRA_API_TOKEN" -H "Accept: application/json" -H "Content-Type: application/json")
```

| Need | Call |
| --- | --- |
| Current status | `curl "${J[@]}" "$JIRA_BASE_URL/rest/api/3/issue/$KEY?fields=status"` → `.fields.status.name` |
| Transitions | `curl "${J[@]}" "$JIRA_BASE_URL/rest/api/3/issue/$KEY/transitions"` → `.transitions[] \| {id, to: .to.name}` |
| Apply transition | `curl "${J[@]}" -X POST -d '{"transition":{"id":"'"$TID"'"}}' "$JIRA_BASE_URL/rest/api/3/issue/$KEY/transitions"` → HTTP 204 |
| Latest comment | `curl "${J[@]}" "$JIRA_BASE_URL/rest/api/3/issue/$KEY/comment?orderBy=-created&maxResults=1"` |
| Add comment | `curl "${J[@]}" -X POST -d "$BODY" "$JIRA_BASE_URL/rest/api/3/issue/$KEY/comment"` → HTTP 201 |

- Choose the transition whose `to.name` equals the target status, case-insensitive. None → skip the row with
  `no transition to <target> from <current>`.
- Add `-w '%{http_code}'` to the write calls and record the code; any other code than 204 / 201 → `fail` with the
  code and the `errorMessages` of the response.
- 401 / 403 on the first call → stop the whole sync and tell the user the credentials or permissions failed.

## Comment

Plain lines, first line is the marker; no secrets, tokens, hostnames of internal systems or personal data.

```text
[pm-bug-sync batch bug-NN] <Testcase_ID>: <Status>
Root cause: <Root cause | n/a>
Fix files: <Fix files | n/a>
Regression test: <Regression test | n/a>
Evidence: <Evidence path>
```

ADF body, one paragraph per non-empty line:

```bash
BODY=$(jq -n --arg t "$TEXT" \
  '{body:{type:"doc",version:1,content:($t|split("\n")|map(select(length>0))
    |map({type:"paragraph",content:[{type:"text",text:.}]}))}}')
```

Idempotence: when the latest comment's text contains `[pm-bug-sync batch bug-NN] <Testcase_ID>` for this row, do
not comment again; when the current status already equals the target, do not transition. Both true → `skip` with
`already <target>`.

## Sync log — `.howl/pm/exports/jira-sync-<yyyy-mm-dd>.md`

Append one section per run (several runs a day share the file):

```markdown
## <hh:mm> — <slug | all>
| Key | Batch · Testcase_ID | Result | Reason |
| --- | --- | --- | --- |
| ABC-12 | bug-03 · TC-001 | ok | In Progress → In Review, commented |
| ABC-15 | bug-03 · TC-004 | skip | already Done |
```

`Result` ∈ `ok | skip | fail`. A `--dry-run` writes no log.
