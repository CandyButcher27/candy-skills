# Motion

Decide first whether it should move. "No animation" is a good result.

| How often it is seen | Motion |
|---|---|
| 100 times a day, or started from the keyboard | none |
| Tens of times a day (hover, moving through a list) | almost invisible, under 150 ms |
| Sometimes (dialog, drawer, toast) | normal |
| Rarely (first run, success, a landing page) | here you may spend something |

Then name its purpose: feedback, where something came from, a change of state, avoiding a jump, explaining. No purpose, no motion. Data that people read does not move for style.

**How**
- Take the cheapest tool: a CSS transition; `@starting-style` for an entrance; CSS animation; `element.animate()`; a library only for springs, layout changes and gestures.
- Animate `transform` and `opacity`. Name the properties, never `all`. Exceptions: `clip-path` reveals and the height of an accordion.
- Enter with `cubic-bezier(0.23, 1, 0.32, 1)`; move on screen with `cubic-bezier(0.77, 0, 0.175, 1)`; hover with `ease`. An entrance with `ease-in` feels slow. Use the project's own curves if it has them.
- Press 100 to 160 ms, tooltip 125 to 200, menu 150 to 250, dialog 200 to 500. Leave a little faster than you enter, on the same path.
- Start at `scale(0.95)` with opacity 0, never at `scale(0)`. A menu grows from its trigger; a dialog from its centre.
- Use transitions, not keyframes, for anything a user can start twice in a second: they continue from where they are.
- Pressable things react: `scale(0.97)` on `:active`. Put hover motion behind `@media (hover: hover) and (pointer: fine)`.
- A closed element that stays in the page also gets `visibility: hidden`.

**Content is visible without the animation.** The page must be complete when the script fails, in print, and in a screenshot. Hide something for an entrance only from the script that shows it again.

**Reduced motion ships with it:** keep fades that explain, remove travel, stop loops. Pause loops when the page is hidden. Nothing flashes more than 3 times a second.

One planned moment beats an effect in every section.

Source: condensed from Emil Kowalski's `emil-design-eng` skill (MIT).
