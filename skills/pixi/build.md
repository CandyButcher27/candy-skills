# Build rules

- **Original illustration is a main surface.** Draw it in SVG or canvas, or use the project's real images. It carries whole sections, not a corner.
- **Everything inline** in the simple tier: no outside scripts, fonts or images.
- **Specific words** from the project: real names, numbers and features.
- **The page is alive, not only revealed.** The motion comes from the drawing and its mechanism, with `requestAnimationFrame`, springs and noise:
  - the signature moment works, on real data where there is any
  - an entrance draws the page in order
  - something keeps moving without input
  - the pointer is a tool in the page's world, and the same works with keyboard and touch
- Cap `devicePixelRatio` at 2 for canvas. Pause loops on `visibilitychange`. Build the spec's reduced-motion version under `prefers-reduced-motion: reduce`.
- No default template: no gradient backdrop, glass panel, pill buttons, or centred hero above three equal cards.
