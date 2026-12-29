---
name: frontend
description: Design layer for any interface, from a page or dashboard to a component or an artifact. Sets a direction of its own, builds, adds motion where it earns its place, and checks the result in a real browser. Use before writing or changing UI, and for "make this look better", "this looks AI-generated", "design this", "polish this", or "review the UI". For a landing page or marketing site use pixi.
---

# Frontend

One job for each file. Read only the ones your task needs. They are next to this file.

| Task | Read |
|---|---|
| A new screen, page or look | `direction.md`, then the kind of screen below |
| Landing page, marketing or portfolio site | the `pixi` skill (`../pixi/SKILL.md`), which calls back here for motion and review |
| Dashboard, tool, form, table, settings, an artifact with data | `product-ui.md` |
| An animation, a transition, a hover or press state | `motion.md` |
| "Review this", or your own page before you hand it over | `review.md` |
| A new look to choose, or the second "no, not like that" | `variants.md` |
| Many small corrections to a finished React page, or "that box there" | `point.md` |
| A menu, dialog, tooltip, carousel, scroll effect or page transition | `web-platform.md`, before you write JavaScript for it |
| One small change in an existing interface | none: match what is there, then **Check** |

## Order of work

1. **Look first.** Read `docs/DESIGN.md` when it exists, and the existing styles, tokens and components. An existing design wins over your taste: extend it, never add a second system beside it. The words of the brief win over everything here.
2. **Direction** (new looks only): five lines the user can reject cheaply. When the look matters to them, or they said "make it better" without saying how, show **looks side by side** instead: `variants.md`. Continue without waiting if they are away.
3. **Build** the main screen with its real content: real names, numbers and states. Then the rest.
4. **Check** in a browser, at 1440 and 390 pixels wide: take a screenshot, open it, and look at it. Click every control. Read the console. Fix, and look again. Without a browser say that nobody has seen it.
5. **Second round**, for work that other people will see (a landing page, a client's screen, a demo). What you have now is the first draft. Give a fresh agent only the screenshots, the address and the brief, and ask it to criticise like a picky designer: the five worst things, worst first. Fix those that are right, look again, and stop: one such round. Tell the user what is still weak. Skip it for internal tools and small changes, because it costs about half as much again.

```bash
uv run "${CLAUDE_SKILL_DIR}/look.py" <page.html or http://localhost:port> <output folder>
```

`look.py` takes the screenshots in light and dark and reports what a machine can find: console errors, sideways scrolling, text with weak contrast, small touch targets, missing labels, content that stays invisible, and motion that ignores the reduced-motion setting.

A page is done when `look.py` is clean, you looked at the screenshots, every control does something, and the design has one thing a person would remember.
