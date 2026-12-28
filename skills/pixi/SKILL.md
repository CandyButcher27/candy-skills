---
name: pixi
description: Build a distinctive landing page, marketing site or portfolio page for the current project, starting from a screenshot of a real site instead of the default model look. Use for "/pixi", "make a landing page", "marketing site", "portfolio page". For dashboards, tools and components use frontend.
---

# pixi

A real reference, a written spec, then the page. In blind ratings by people, original illustration with a screenshot reference won 4 to 1 over illustration alone.

`PIXI` below is the folder in the `PIXI_HOME` environment variable, else `~/.pixi`. If that does not exist, clone it once: `git clone --depth 1 https://github.com/CandyButcher27/pixi ~/.pixi`. Run its scripts with `uv run --project PIXI python PIXI/scripts/<name>.py`.

## Steps

Read a step's file when you get there, not before.

1. **Brief.** Read the project: README, metadata, existing pages, copy, logo, colours. Write one line: "landing page for <what> for <whom>". Ask one question only if the purpose is unclear, and in it also:
   - **Tier:** *simple* (default), one `pixi/index.html` that opens with a double click; or *advanced*, a React app in `pixi-react/` around a working demo of the project.
   - **Feel:** luxurious, clean, animated or playful. `feels.md` says what each one sets.
2. **Reference.** `pick_reference.py "<brief>" -n 5 --feel <feel>`. Open the screenshots in order and take the first good one. Reject error pages, consent walls, blank screens and plain corporate pages. If the script returns nothing, let the `scrappy` tools find pages and their images. If none is good, build without one and say so. Take its type, colour, texture and mood. Never its layout, text, logo or brand.
3. **Spec.** Write `spec.md` beside the page, as `spec.md` in this skill's folder describes. Building from your own full spec is what avoids the default look.
4. **Build** from the spec. If they disagree, change the spec first. `build.md` has the rules; for the advanced tier also `react.md`.
5. **Check.** `pixi_check.py <path to index.html>`. Open the `pixi-shot.png` it writes. Then `uv run "${CLAUDE_SKILL_DIR}/../frontend/look.py" <page> <folder>` and `../frontend/review.md`. Fix, and check again. House style above 3 of 7: go further towards the reference. No motion counted: the signature moment does not run.
6. **Second round.** A landing page is for others to see, so do step 5 of `../frontend/SKILL.md` once. For a menu, dialog or scroll effect look at `../frontend/web-platform.md` first.

**Report:** the page, the spec, the reference's address or "none", the score, and what you could not check.

Rules for motion are in `../frontend/motion.md`. The page and its spec stay inside `pixi/` or `pixi-react/`.
