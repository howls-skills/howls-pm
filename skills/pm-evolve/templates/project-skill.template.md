---
name: <core>-x-<slug> | <role>-x-<slug>
description: '<symptoms and exact error fragments from the member cases> — <context markers: file types, commands, symbols>. Use when <the one question a run asks that this skill answers>. Not for: <the owning core skill>.'  # ≤450 chars, constitution §A
supersedes:                 # override only; omit for a custom skill
  - rule <n>: "<verbatim ≤80-char fragment of the core rule this replaces>"
core_version: <x.y.z>       # override only; the core plugin version at creation
---
# <Question this skill answers>

Project skill drafted by the <role> role through `pm-evolve override|custom` from <n> cases (see Cases). Cite a
core rule by skill name and rule number (`dev-implement rule 4`); never restate it.

## Trigger
- <Trigger line of member case 1>
- <Trigger line of member case 2>

## Problem
<Shared root cause, ≤3 lines.>

## Solution
1. <Step covering the Fix of a member case; command verbatim>
2. <Step>

## Verification
- `<command>` → exit 0 · <what output proves the fix held>

## Examples
<Before / after for one member, ≤6 lines.>

## Cases
| id | confidence | rule |
| --- | --- | --- |
| <area>-<slug> | 0.7 | <Rule line> |

<!-- --from brief: replace ## Cases with ## Source and paste the brief verbatim. -->
