---
id: <area>-<slug>
type: bug | gotcha | lesson | pattern | decision
area: backend | frontend | ui | api | db | build | infra | test | process
stack: <language, framework or tool> | any
scope: project | stack
tags: [<error fragment>, <file type>, <command or symbol>]
confidence: 0.3
recurrence: 1
first_seen: <yyyy-mm-dd>
last_seen: <yyyy-mm-dd>
source: [<srs <slug> §n | plan <slug> task n | commit <sha> | finding <file:line> | run <slug> | case <id> | user <yyyy-mm-dd>>]
status: open
supersedes:
---
**Trigger**: <exact error line or symptom, file types, symbols — written to be matched by grep>
**Root cause**: <the mechanism, one complete sentence>
**Fix**: <command, code pointer or config key, ≤5 lines>
**Sweep**: <grep/SQL command finding the same mechanism elsewhere> | none
**Rule**: <one imperative sentence that names the alternative>
**Evidence**: <commit / test name / finding; `see <id>` for related cases; ≤3 refs>
