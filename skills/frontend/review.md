# Review

Run `look.py`, open the screenshots, then go through this list with the code. Report `file:line - problem - fix`, worst first. When it is your own page, fix it.

**Can everyone use it?**
- Buttons are `<button>`, links are `<a>`, and headings follow an order. Icon buttons and fields have a label. Images have `alt`.
- Everything works with the keyboard, with visible focus that no sticky bar covers. Focus enters a dialog and returns.
- Contrast 4.5 to 1 for text, 3 to 1 for large text and controls. Touch targets of 40 pixels or more on phones. Zoom is not blocked.
- Changes that happen by themselves (toast, validation) are announced with `aria-live`.

**Does it survive real content?**
- Long names, empty lists, one item, 1,000 items, a slow or failed request. Flex children that must shrink have `min-width: 0`.
- No sideways scrolling at 390 pixels. Images have a width and a height. Text does not touch or cross an edge.
- Dates and numbers go through `Intl`. Inputs have the right `type`, `name` and `autocomplete`. Paste works.

**Is it finished?**
- Hover, focus, active, disabled and loading states exist. Every control does something. No dead links.
- Filters and tabs are in the URL. Dangerous actions can be undone or ask once.
- Dark mode sets `color-scheme`. Native controls are readable in it.

**Is it ours?**
- Go through "What gives a generated page away" in `direction.md`. Three hits on one page: change the idea, not the hits.
- Columns share edges and baselines. Things meant to be centred are centred. One light source.
- Read every text aloud once. It names the thing, says what a button does, and invents no number, quote or customer.

Source: rules condensed from Vercel's `web-interface-guidelines` (MIT). Fetch https://github.com/vercel-labs/web-interface-guidelines for the full list when a deep audit is asked for.
