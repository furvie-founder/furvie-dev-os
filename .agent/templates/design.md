# Design — <version-id>

<!--
Only when the human gives pictures (`--design <folder>` or the Design field of input.md).
The run copies them into this folder; write-intake opens each picture ONCE and fills this file.
Spec and plan read only this text. Builders open the pictures their task lists; the reviewer
opens them only for `exact`.
-->

## Pictures

| File | What | Use | Crop | For | Source / notes |
| --- | --- | --- | --- | --- | --- |
| login.png | screen | exact | — | AC-01 | Figma page "Auth" |
| delete-pet.png | modal | layout | 30,25,70,60 | AC-07 | |
| card-idea.jpg | component | reference | — | pet card | like this, our colours |

- **What:** screen · modal · component · section · flow (name flow pictures `flow-1-…`, `flow-2-…`).
- **Use:**
  - `exact` — build it to look like this (very close; sizes are estimated from the picture).
  - `layout` — same structure and order; colours and details come from the theme.
  - `reference` — the idea or mood only; designed inside the theme.
- **Crop:** only when one part of a bigger picture matters — `left,top,right,bottom` in percent
  of the picture. The orchestrator saves it as `<name>.crop.png`; builders open the crop.
- **For:** the AC ids (after the spec) or the part of the feature it shows.
- **HTML:** when the design tool exported HTML (e.g. Stitch `code.html`), the `.html` file is
  kept next to its PNGs. It is the most exact source for words, order, spacing and sizes — but
  it is a reference, never pasted into the app: build with theme tokens and ui-package
  components only, and ignore its CDN scripts, inline config and any colour not in theme.md.

## Descriptions

One section per picture, written by looking at it once. Enough for spec, plan and review to
work without opening it again.

### login.png — screen — exact
- Layout, top to bottom: …
- Parts: …
- Text (exact words): …
- Colours and fonts → theme roles: … (anything not in theme.md → listed under "Not in theme")
- States shown: … · states missing: …

## Not in theme

Colours, fonts or sizes an `exact` picture uses that `theme.md` does not have. Each needs the
human's choice: **add to theme** (theme.md change, approved) or **one-off** (this iteration only).

| Picture | Value | Decision |
| --- | --- | --- |
