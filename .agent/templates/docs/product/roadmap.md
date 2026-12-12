# Roadmap

One row per iteration, by version id (`<CODE>-<MAJOR>.<MINOR>.<PATCH>-<slug>`): MINOR is the
feature number, PATCH the iteration of that feature. Plan future iterations here (status `planned`); `/run` creates the
iteration folder and keeps status and stage current.

| Version id | Feature | Title | Workflow | Status | Stage | Notes |
| --- | --- | --- | --- | --- | --- | --- |

Notes format (read by `/run next`): `<release> · size: lite|full · Stitch: <screen folders> ·
sheet: <feature-sheet rows> · decide in grill: <open choices> · in batch <id>` — any part may be
left out. `in batch <id>`: this row is delivered inside that iteration (`/run next --batch`,
lean-delivery §3); its status and stage follow that iteration.
`(_mobile)` = both versions.

**Row size** (lean-delivery §2, lean-delivery §10): one row = one outcome usable on its own, titled by that
outcome. A medium feature stays one row. Several outcomes, each worth an iteration → several
rows, sliced vertically, core path first: the same feature takes the next PATCH ids
(`0.1.0-sign-in-password`, `0.1.1-sign-in-google`). No row for a small piece (a field, a
counter, a checklist): it goes in the row of the feature it belongs to.

Status: planned · in progress · waiting on human · blocked · done · cancelled
