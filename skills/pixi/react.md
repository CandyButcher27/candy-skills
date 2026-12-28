# Advanced tier: React and Astryx

- `pixi-react/` with Vite, `react` and `react-dom` 19, `@astryxdesign/core`, `@astryxdesign/theme-neutral`, `@stylexjs/stylex`, and as dev packages `@astryxdesign/cli` and `@vitejs/plugin-react`. Set `base: './'` in `vite.config.js`.
- Import `reset.css`, `astryx.css` and the theme's `theme.css`, in that order. Wrap the app in `<Theme theme={neutralTheme}>`.
- Look components up with `npx @astryxdesign/cli component <Name>` (`--list` for all) and tokens with `npx @astryxdesign/cli docs tokens`. Never guess props.
- Change the look by overriding the tokens (`--color-background-body`, `--color-text-primary`, `--color-accent`, `--font-family-body`) on the app's root element, not on `:root`: the Theme wrapper sits closer.
- Feed the demo with real data: run the project's own code and write its output to `src/*.json`. Show disagreements in the data.
- `npx vite build`, then check `pixi-react/dist/index.html`. Tell the user how to run it: `npm run dev`, or `npm run preview` after a build.
