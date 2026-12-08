---
version: 1
source: <brand-mcp | figma | images | propose>
ref: <brand name in the MCP, Figma link, image folder, or "proposed">
approved: <date, or "not yet">
colors:            # role → hex
  background: "#"
  foreground: "#"
  primary: "#"
  primary-foreground: "#"
  secondary: "#"
  muted: "#"
  muted-foreground: "#"
  accent: "#"
  border: "#"
  ring: "#"
  destructive: "#"
typography:
  display: { family: "", fallback: "", weights: [] }
  body: { family: "", fallback: "", weights: [] }
  scale:           # token: size / line height / weight / tracking
    display: ""
    h1: ""
    h2: ""
    body: ""
    small: ""
rounded: { sm: "", md: "", lg: "", xl: "", full: "9999px" }
elevation: { sm: "", md: "", lg: "" }
motion: { fast: "", normal: "", easing: "" }
dark_mode: false
---

# <project name> — theme

Written by `setup-project`, approved by the human. `nextjs-setup-app` applies it to the ui
package; every screen uses only these values (`tailwind-guidelines.md`).

## Overview
<The feel in two or three sentences, and why it fits the product and its users.>

## Colours
| Role | Hex | Used for | Contrast with its text |
| --- | --- | --- | --- |

## Typography
<Families, where each is used, the scale.>

## Shapes, depth, motion
<Radius steps, shadow tiers, animation speed — and where each is used.>

## Surfaces (per app)
| App | How it uses the theme |
| --- | --- |

## Do's and don'ts
- Do:
- Don't:

## Preview
`design-preview.html` · screenshots in `design-preview/` (390 px, 1280 px)

## Changelog
| Version | Date | Change |
| --- | --- | --- |
| 1 | | First theme |
