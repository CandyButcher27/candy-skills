# Feels

Each feel narrows the references to sites a person tagged, and sets defaults for the spec. The idea and the signature moment still come from the project.

| Feel | Defaults |
|---|---|
| **luxurious** | Large real or drawn images that carry whole sections. Much empty space. A muted, rich palette (tan, chocolate, stone, ink) with one restrained accent. Fine serif or light sans for display. Slow reveals, 1 to 1.5 s, `cubic-bezier(0.19, 1, 0.22, 1)`. Small idle motion. The signature moment is tactile and quiet. |
| **clean** | Light ground, strict grid, one accent kept for the action. Type does the work; drawings are precise lines. Motion only in the entrance and the signature moment. No decoration that is not data. |
| **animated** | Canvas or WebGL is the main surface: physics, particles, procedural drawing. Something always moves, and the page acts on its own. The signature moment is a simulation on the project's data. The reduced-motion version is designed with the same care. |
| **playful** | Saturated blocks of colour, illustration and characters, odd or oversized type, stickers and collage. Springs that overshoot. Jokes only where the project allows them. |

Clean, animated and playful also return pages from a public gallery whose `prompt` field holds the full build prompt. Read it as an example of a good spec.

On a fresh clone the tagged screenshots are missing, so `--feel` returns `[]`. Without `--feel` the script searches fresh pages, which needs scrappy keys (`scrappy setup`). To add or retag references: `build_feel_picker.py`, then save over `PIXI/scripts/feels.json`.
