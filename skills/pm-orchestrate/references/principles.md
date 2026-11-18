# Principles

Loaded for every design or implementation decision. Each principle is one check; name the step you stopped at.

## YAGNI ladder (stop at the first rung that answers)

1. Does it need to exist at all? Not in the SRS acceptance rows or the task plan → don't build it.
2. Already in the repo? Check the `dev-codemap` map (or the plan's code map) before writing a new helper or component.
3. In the language's standard library or the platform? Use it.
4. In an installed dependency? Use it; never add a dependency for one call site.
5. One line? Write the line, not a helper.
6. Otherwise: the minimal code that turns the failing test green.

## KISS
One obvious path through each function. No flag, option, abstraction or extension point without a second caller
that exists today.

## DRY
A rule is owned once (one skill file); code is owned once (one location in the project map). A copied block is a
finding for the reviewer, not a solution. Link to the owner; never restate.
