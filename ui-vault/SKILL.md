---
name: ui-vault
description: Query the local UI Vault CLI for curated Design DNA and clean-room interactive UI recipes when designing, styling, or prototyping web pages, layouts, motion, shaders, or 3D showcases. Use only for UI and frontend design/implementation tasks; skip for backend, ops, or non-UI work.
---

# UI Vault

Use the local `ui-vault` CLI (`~/.local/bin/ui-vault`) to pull structured Design DNA and clean-room runnable UI recipes into frontend work without loading raw archived site bundles or brand media.

## When to use

- Designing a landing page, marketing site, portfolio, dashboard, or interactive showcase and looking for proven layout, typography, motion, or shader references.
- Reusing a tested interaction pattern (e.g., scroll-scrub sequence, Bento grid, floating HUD, 3D product stage, command palette, kinetic hero typography) in React, Next.js, or vanilla HTML/CSS/JS.
- Adding a new clean-room recipe or validating the vault index.

## Core workflow

1. **Discover clean-room recipes first** (preferred for implementation):
   ```sh
   ~/.local/bin/ui-vault recipes --json
   ~/.local/bin/ui-vault recipes --category motion --json
   ~/.local/bin/ui-vault recipe <slug>
   ```
   Read the recipe's `recipe.json`, `demo.html`, and `README.md`, then re-implement cleanly in the target project's stack and design tokens.

2. **Search site Design DNA** (for visual direction, palettes, typography scales, motion curves, and section rhythm):
   ```sh
   ~/.local/bin/ui-vault search "<query>" --limit 5 --json
   ~/.local/bin/ui-vault search --pattern scroll-storytelling --motion high --json
   ~/.local/bin/ui-vault show <id-or-slug>
   ~/.local/bin/ui-vault prompt <id-or-slug> --goal "<target page goal>"
   ```

3. **Optional local gallery preview**:
   If the user asks to browse visually or inspect live demos, the local gallery serves `/api/vault`, `/api/recipes`, and `/recipes/<slug>/demo.html` when running on localhost.

4. **Rebuild index after adding DNA or recipes**:
   ```sh
   ~/.local/bin/ui-vault build --strict
   ```

## Whole-page design and redesign

- Choose one primary reference for its composition and interaction. Inspect the actual hero, content and mobile keyframes listed by `show` before implementation. If unavailable, use an appropriate accessible reference or disclose the missing comparison. Never treat a file path or a pattern list as a visual review.
- Define how the focal subject, reading sequence and one signature interaction serve the real content. Use recipes for supporting mechanics. For a redesign, capture the starting page at desktop and phone widths before changing it.
- Prototype the first screen with real content. Inspect it alongside the reference, then check a deeper state and the primary interaction. Compare before and after at matching widths. If the goal is structural change and only colors, type or controls changed, revise the composition before delivery.
- Check touch, keyboard, reduced motion and the static fallback. Verify important content remains accessible and distinguish simulated checks from real devices. Show the result and any remaining limits.

## Clean-room guardrails

- **Remix from Design DNA and recipes only:** Never copy proprietary source bundles, brand names, logos, fonts, or copyrighted media from raw archived sites (`mirror/` / `src/`).
- **Adapt to target constraints:** Match the target repository's framework, theme variables (light + dark), mobile breakpoints, and `prefers-reduced-motion` accessibility behavior.
- **No silent dependency bloat:** Prefer zero-dependency CSS/Canvas/WebGL2/View Transitions patterns from recipes before adding heavy animation libraries.
